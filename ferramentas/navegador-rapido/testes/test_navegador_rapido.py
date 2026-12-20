"""Testes do navegador rápido, sem serviço pago: o Jev e o modelo de texto são servidores de mentira nesta máquina.

python -m unittest discover -s fabrica/ferramentas/navegador-rapido/testes

Os de navegador de verdade rodam quando há um Chromium (NAVEGADOR_TESTE_CHROMIUM ou /usr/bin/chromium); o da convivência
com o playwright, quando há também o playwright-mcp (NAVEGADOR_TESTE_PLAYWRIGHT_MCP ou ~/.npm-global/bin/playwright-mcp).
"""

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler, SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "jev-ultrafast"))

import perfil as perfis  # noqa: E402
import tarefa  # noqa: E402

CHROMIUM = next((c for c in [os.environ.get("NAVEGADOR_TESTE_CHROMIUM"), "/usr/bin/chromium"] if c and Path(c).exists()), None)
PLAYWRIGHT_MCP = next((c for c in [os.environ.get("NAVEGADOR_TESTE_PLAYWRIGHT_MCP"),
                                   str(Path.home() / ".npm-global" / "bin" / "playwright-mcp")] if c and Path(c).exists()), None)
TOKEN = "gbm_token_de_teste_123"


def servir(handler):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


# ---------- o central de mentira: o repasse do Jev e do OpenRouter ----------

def escolha(ids, escolhido):
    return {"choice": escolhido, "confidence": 0.99, "probabilities": {i: float(i == escolhido) for i in ids}}


def politica(corpo):
    """Um Jev de mentira para o site de teste: digita a busca, clica em Buscar, abre o artigo dos gatos, termina."""
    pagina = corpo["state"]["page"]
    elementos = corpo["state"]["elements"]
    perguntas = corpo["questions"]
    operacoes = list(perguntas["operation"]["criteria"])

    def indice(rotulo):
        return next(e["index"] for e in elementos if e["label"] == rotulo)

    alvo = None
    if pagina["title"] == "Busca":
        campo = next(e for e in elementos if e["label"] == "Pesquisar")
        operacao, alvo = ("TYPE_TEXT", campo["index"]) if not campo.get("value") else ("CLICK", indice("Buscar"))
    elif pagina["title"] == "Resultados":
        operacao, alvo = "CLICK", indice("Artigo sobre gatos")
    elif pagina["title"] == "Artigo":
        operacao = "DONE"
    else:
        operacao = "BLOCKED"
    respostas = {"operation": escolha(operacoes, operacao)}
    for nome, pergunta in perguntas.items():
        if nome == "operation":
            continue
        ids = list(pergunta["criteria"])
        respostas[nome] = escolha(ids, alvo if (alvo in ids and nome == operacao.lower() + "_target") else ids[0])
    return {"answers": respostas, "model": "jev-falso", "usage": {"input_tokens": 100, "output_tokens": 5}}


class Central(BaseHTTPRequestHandler):
    pedidos = []

    def log_message(self, *_):
        pass

    def do_POST(self):
        corpo = json.loads(self.rfile.read(int(self.headers.get("content-length") or 0)) or b"{}")
        Central.pedidos.append({"caminho": self.path, "autorizacao": self.headers.get("authorization"), "corpo": corpo})
        if self.headers.get("authorization") != f"Bearer {TOKEN}":
            resposta, status = {"error": "sem token"}, 401
        elif self.path == "/api/maquina/servico/jev":
            resposta, status = politica(corpo), 200
        elif self.path == "/api/maquina/servico/openrouter/chat/completions":
            resposta = {"choices": [{"message": {"content": json.dumps({"text": "gatos"})}}], "usage": {"total_tokens": 42}}
            status = 200
        else:
            resposta, status = {"error": "caminho"}, 404
        dados = json.dumps(resposta).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)


PAGINAS = {
    "busca.html": '<title>Busca</title><form action="resultado.html"><input name="q" aria-label="Pesquisar">'
                  '<button type="submit">Buscar</button></form>',
    "resultado.html": '<title>Resultados</title><p>Resultados da busca</p><a href="artigo.html">Artigo sobre gatos</a> '
                      '<a href="caes.html">Artigo sobre cães</a>',
    "artigo.html": "<title>Artigo</title><h1>Gatos</h1><p>Os gatos são felinos domésticos.</p>",
    "caes.html": "<title>Cães</title><h1>Cães</h1>",
}


class AmbienteDeTeste(unittest.TestCase):
    """Site de teste, central de mentira e o ambiente do processo ligado a ele (como na máquina)."""

    @classmethod
    def setUpClass(cls):
        cls.pasta = tempfile.mkdtemp(prefix="navrapido-")
        site = Path(cls.pasta) / "site"
        site.mkdir()
        for nome, html in PAGINAS.items():
            (site / nome).write_text(f"<!doctype html><meta charset=utf-8>{html}", encoding="utf-8")

        class Site(SimpleHTTPRequestHandler):
            def __init__(self, *a, **k):
                super().__init__(*a, directory=str(site), **k)

            def log_message(self, *_):
                pass

        cls.site, cls.url_site = servir(Site)
        cls.central, cls.url_central = servir(Central)
        cls.env = mock.patch.dict(os.environ, {"GARYBOT_CENTRAL": cls.url_central + "/", "GARYBOT_MAQUINA_TOKEN": TOKEN})
        cls.env.start()

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.site.shutdown()
        cls.central.shutdown()
        shutil.rmtree(cls.pasta, ignore_errors=True)

    def setUp(self):
        Central.pedidos.clear()

    def perfil_novo(self):
        return tempfile.mkdtemp(prefix="perfil-", dir=self.pasta)


# ---------- sem navegador ----------

class Servicos(unittest.TestCase):
    def test_ligada_ao_central_vai_pelo_repasse_com_o_token_da_maquina(self):
        s = tarefa.servicos({"GARYBOT_CENTRAL": "https://central.exemplo/", "GARYBOT_MAQUINA_TOKEN": TOKEN,
                             "TYPESAFE_API_KEY": "chave-local", "OPENROUTER_API_KEY": "outra"})
        self.assertEqual(s["PESQUISA_JEV_API"], "https://central.exemplo/api/maquina/servico/jev")
        self.assertEqual(s["TEXT_MODEL_BASE_URL"], "https://central.exemplo/api/maquina/servico/openrouter")
        self.assertEqual((s["TYPESAFE_API_KEY"], s["TEXT_MODEL_API_KEY"]), (TOKEN, TOKEN))
        self.assertEqual((s["TEXT_MODEL"], s["TEXT_MODEL_REASONING"], s["TYPESAFE_MODEL"]),
                         ("mistralai/mistral-small-2603", "none", "jev-latest"))

    def test_sem_central_usa_as_chaves_e_os_enderecos_oficiais(self):
        s = tarefa.servicos({"TYPESAFE_API_KEY": "k1", "OPENROUTER_API_KEY": "k2"})
        self.assertEqual(s["PESQUISA_JEV_API"], "https://api.typesafe.ai/v1/systemone")
        self.assertEqual(s["TEXT_MODEL_BASE_URL"], "https://openrouter.ai/api/v1")
        self.assertEqual((s["TYPESAFE_API_KEY"], s["TEXT_MODEL_API_KEY"]), ("k1", "k2"))
        self.assertEqual(tarefa.servicos({})["TYPESAFE_API_KEY"], "")


class EnderecoDoTypeSafe(unittest.TestCase):
    """Mudança no jev-ultrafast (model.py): o endereço do TypeSafe vem de PESQUISA_JEV_API; sem ela, o oficial."""

    def chamar(self, env):
        from jev_ultrafast import model

        visto = {}

        def post(url, chave, corpo):
            visto.update(url=url, chave=chave)
            return {"answers": {"operation": escolha(["WAIT", "DONE", "BLOCKED"], "DONE")}, "model": "m"}

        pagina = {"url": "https://x.test/", "title": "t", "text": "", "actions": [{"id": "wait", "kind": "wait", "label": "Wait"}]}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(model, "post_json", post):
            model.choose(pagina, "objetivo", [])
        return visto

    def test_endereco_configuravel(self):
        visto = self.chamar({"TYPESAFE_API_KEY": "k", "PESQUISA_JEV_API": "https://central.exemplo/api/maquina/servico/jev"})
        self.assertEqual(visto, {"url": "https://central.exemplo/api/maquina/servico/jev", "chave": "k"})

    def test_padrao_oficial(self):
        self.assertEqual(self.chamar({"TYPESAFE_API_KEY": "k"})["url"], "https://api.typesafe.ai/v1/systemone")


class LigacaoCDP(unittest.TestCase):
    """O cdp.py que substitui o browser-harness: um websocket, id por pedido, eventos ignorados, erro e prazo viram RuntimeError."""

    def setUp(self):
        from websockets.sync.server import serve

        self.vistos = []

        def atender(conexao):
            for bruto in conexao:
                m = json.loads(bruto)
                self.vistos.append(m)
                if m["method"] == "Mudo.metodo":
                    continue
                conexao.send(json.dumps({"method": "Target.algumEvento", "params": {}}))
                if m["method"] == "Erro.metodo":
                    conexao.send(json.dumps({"id": m["id"], "error": {"message": "não pode"}}))
                else:
                    conexao.send(json.dumps({"id": m["id"], "result": {"eco": m["params"]}}))

        self.servidor = serve(atender, "127.0.0.1", 0)
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()
        self.url = f"ws://127.0.0.1:{self.servidor.socket.getsockname()[1]}/devtools/browser/x"

    def tearDown(self):
        from jev_ultrafast import cdp

        cdp.desligar()
        self.servidor.shutdown()

    def test_contrato(self):
        from jev_ultrafast import cdp

        with self.assertRaises(RuntimeError):
            cdp.cdp("Runtime.evaluate")  # sem ligar antes
        cdp.ligar(self.url, prazo=0.5)
        self.assertEqual(cdp.cdp("Runtime.evaluate", session_id="S1", expression="1"), {"eco": {"expression": "1"}})
        self.assertEqual(self.vistos[-1]["sessionId"], "S1")
        self.assertNotIn("sessionId", (cdp.cdp("Target.getTargets"), self.vistos[-1])[1])
        with self.assertRaisesRegex(RuntimeError, "não pode"):
            cdp.cdp("Erro.metodo")
        inicio = time.monotonic()
        with self.assertRaisesRegex(RuntimeError, "não respondeu"):
            cdp.cdp("Mudo.metodo")
        self.assertLess(time.monotonic() - inicio, 3)
        self.assertEqual(cdp.cdp("Depois.do.prazo")["eco"], {})
        self.assertEqual(len({m["id"] for m in self.vistos}), len(self.vistos))


class Perfil(unittest.TestCase):
    def setUp(self):
        self.perfil = tempfile.mkdtemp(prefix="perfil-")

    def tearDown(self):
        shutil.rmtree(self.perfil, ignore_errors=True)

    def escrever_porta(self, porta, caminho):
        (Path(self.perfil) / "DevToolsActivePort").write_text(f"{porta}\n{caminho}\n")

    def test_porta_viva_so_vale_se_for_a_mesma_abertura(self):
        id_atual = {"v": "/devtools/browser/aaa"}

        class Versao(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                porta = self.server.server_address[1]
                dados = json.dumps({"webSocketDebuggerUrl": f"ws://127.0.0.1:{porta}{id_atual['v']}"}).encode()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(dados)

        srv, _ = servir(Versao)
        porta = srv.server_address[1]
        try:
            self.assertIsNone(perfis.navegador_vivo(self.perfil))  # sem arquivo
            self.escrever_porta(porta, "/devtools/browser/aaa")
            self.assertEqual(perfis.navegador_vivo(self.perfil), f"ws://127.0.0.1:{porta}/devtools/browser/aaa")
            id_atual["v"] = "/devtools/browser/bbb"  # outra abertura respondendo na mesma porta
            self.assertIsNone(perfis.navegador_vivo(self.perfil))
            self.escrever_porta("abc", "/devtools/browser/aaa")
            self.assertIsNone(perfis.navegador_vivo(self.perfil))
        finally:
            srv.shutdown()
        self.escrever_porta(porta, "/devtools/browser/aaa")  # a porta não responde mais (o navegador saiu)
        self.assertIsNone(perfis.navegador_vivo(self.perfil, prazo=0.5))

    def test_trava_do_perfil(self):
        trava = Path(self.perfil) / "SingletonLock"
        self.assertFalse(perfis.travado_por_outro(self.perfil))
        os.symlink(f"{socket.gethostname()}-{os.getpid()}", trava)
        self.assertTrue(perfis.travado_por_outro(self.perfil))
        trava.unlink()
        morto = subprocess.Popen([sys.executable, "-c", "pass"])
        morto.wait()
        os.symlink(f"{socket.gethostname()}-{morto.pid}", trava)
        self.assertFalse(perfis.travado_por_outro(self.perfil))

    def test_chromium_que_sai_sem_abrir_a_porta(self):
        falso = Path(self.perfil).parent / f"chromium-que-sai-{os.getpid()}"
        falso.write_text("#!/bin/sh\nexit 3\n")
        falso.chmod(0o755)
        nascidos = []
        try:
            # Saiu e ninguém está com o perfil: o Chromium falhou (não é "perfil ocupado").
            with self.assertRaisesRegex(RuntimeError, "fechou logo ao abrir") as erro:
                perfis.abrir(self.perfil, str(falso), prazo=5, ao_abrir=nascidos.append)
            self.assertNotIsInstance(erro.exception, perfis.PerfilOcupado)
            self.assertEqual(len(nascidos), 1, "ao_abrir recebe o processo assim que ele nasce")
            # Saiu porque outro processo vivo está com o perfil: perfil ocupado.
            os.symlink(f"{socket.gethostname()}-{os.getpid()}", Path(self.perfil) / "SingletonLock")
            with self.assertRaises(perfis.PerfilOcupado):
                perfis.abrir(self.perfil, str(falso), prazo=5)
        finally:
            falso.unlink()

    def test_o_chromium_nao_recebe_chave_nem_token(self):
        env = perfis.ambiente(":99", {"PATH": "/bin", "TYPESAFE_API_KEY": "k", "TEXT_MODEL_API_KEY": "t",
                                      "GARYBOT_MAQUINA_TOKEN": "gbm", "OPENROUTER_API_KEY": "o", "HOME": "/h"})
        self.assertEqual(env, {"PATH": "/bin", "HOME": "/h", "DISPLAY": ":99"})

    def test_saida_do_servidor_fecha_o_chromium_que_abriu_e_para_a_navegacao(self):
        filho = subprocess.Popen(["sleep", "30"], start_new_session=True)
        tarefa._aberto["processo"] = filho
        try:
            inicio = time.monotonic()
            tarefa.fechar_o_que_abriu()
            self.assertIsNotNone(filho.poll())
            self.assertLess(time.monotonic() - inicio, 2.5, "fecha na hora, sem esperar")
            self.assertTrue(tarefa._parar.is_set())
        finally:
            tarefa._parar.clear()
            if filho.poll() is None:
                filho.kill()


class Tarefa(unittest.TestCase):
    def test_url_valida(self):
        for ruim in ["", "file:///etc/passwd", "javascript:alert(1)", "chrome://settings", "about:blank", "exemplo.com"]:
            self.assertFalse(tarefa.url_valida(ruim), ruim)
        self.assertTrue(tarefa.url_valida("https://pt.wikipedia.org/wiki/Gato"))

    def test_recusas_antes_de_abrir_qualquer_navegador(self):
        with mock.patch.object(perfis, "abrir", side_effect=AssertionError("não devia abrir")):
            self.assertEqual(tarefa.executar("file:///etc/passwd", "x", perfil="/tmp/p", chromium="")["status"], "erro")
            self.assertEqual(tarefa.executar("https://a.test", "  ", perfil="/tmp/p", chromium="")["status"], "erro")
            with mock.patch.dict(os.environ, {}, clear=True):
                r = tarefa.executar("https://a.test", "objetivo", perfil="/tmp/p", chromium="")
            self.assertEqual(r["status"], "erro")
            self.assertIn("Jev", r["erro"])

    def test_perfil_aberto_por_outro_sem_porta_nao_abre_outro_chromium(self):
        p = tempfile.mkdtemp(prefix="perfil-")
        os.symlink(f"{socket.gethostname()}-{os.getpid()}", Path(p) / "SingletonLock")
        with mock.patch.dict(os.environ, {"TYPESAFE_API_KEY": "k"}), \
                mock.patch.object(perfis, "abrir", side_effect=AssertionError("não devia abrir")):
            r = tarefa.executar("https://a.test", "objetivo", perfil=p, chromium="/nao/existe")
        shutil.rmtree(p, ignore_errors=True)
        self.assertEqual(r["status"], "erro")
        self.assertIn("playwright", r["erro"])

    def test_uma_navegacao_por_vez(self):
        self.assertTrue(tarefa._trava.acquire(blocking=False))
        try:
            r = tarefa.executar("https://a.test", "objetivo", perfil="/tmp/p", chromium="")
        finally:
            tarefa._trava.release()
        self.assertIn("em andamento", r["erro"])

    def test_resultado_resumido(self):
        estado = {
            "status": "done",
            "elapsed_ms": 900,
            "page": {"url": "https://a.test/f", "title": "Fim", "text": "x" * 7000},
            "history": [{"step": 1, "operation": "TYPE_TEXT", "action": "Busca", "text": "gatos", "url": "https://a.test/",
                         "page_changed": True}],
            "decisions": [{"usage": {"input_tokens": 100, "output_tokens": 4}}, {"usage": {"input_tokens": 50, "output_tokens": 1}}],
            "text_calls": [{"usage": {"total_tokens": 42}}],
        }
        r = tarefa.resultado(estado, inicio=time.perf_counter(), max_texto=6000)
        self.assertEqual((r["status"], r["url"], r["titulo"], r["passos"], r["chamadas_jev"], r["chamadas_texto"]),
                         ("done", "https://a.test/f", "Fim", 1, 2, 1))
        self.assertEqual(r["tokens"], {"jev_entrada": 150, "jev_saida": 5, "texto": 42})
        self.assertEqual((len(r["texto_da_pagina"]), r["texto_cortado"]), (6000, True))
        self.assertEqual(r["acoes"][0]["texto_digitado"], "gatos")


class ServidorMCP(unittest.TestCase):
    """O servidor stdio: lista a ferramenta com a descrição de quando usar e recusa url inválida sem abrir navegador."""

    def test_lista_e_chama(self):
        proc = subprocess.Popen([sys.executable, str(AQUI / "servidor.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True,
                                env={**os.environ, "NAVEGADOR_RAPIDO_PERFIL": tempfile.mkdtemp(prefix="perfil-")})

        def pedir(i, metodo, params):
            proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": i, "method": metodo, "params": params}) + "\n")
            proc.stdin.flush()
            while True:
                m = json.loads(proc.stdout.readline())
                if m.get("id") == i:
                    return m

        try:
            pedir(1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}})
            proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
            proc.stdin.flush()
            ferramentas = pedir(2, "tools/list", {})["result"]["tools"]
            self.assertEqual([f["name"] for f in ferramentas], ["navegar_rapido"])
            f = ferramentas[0]
            self.assertIn("playwright", f["description"])
            self.assertIn("upload", f["description"])
            self.assertEqual(set(f["inputSchema"]["properties"]), {"url", "objetivo", "manter_aberta"})
            self.assertEqual(set(f["inputSchema"]["required"]), {"url", "objetivo"})
            r = pedir(3, "tools/call", {"name": "navegar_rapido", "arguments": {"url": "file:///etc/passwd", "objetivo": "x"}})
            corpo = json.loads(r["result"]["content"][0]["text"])
            self.assertEqual(corpo["status"], "erro")
        finally:
            proc.stdin.close()
            proc.wait(timeout=10)


# ---------- com navegador de verdade ----------

def vivo(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


@unittest.skipUnless(CHROMIUM, "sem Chromium nesta máquina (NAVEGADOR_TESTE_CHROMIUM)")
class NavegacaoDeVerdade(AmbienteDeTeste):
    def executar(self, perfil, **k):
        return tarefa.executar(self.url_site + "/busca.html", "Busque gatos e abra o artigo sobre gatos.",
                               perfil=perfil, chromium=CHROMIUM, headless=True, **k)

    def test_abre_o_proprio_chromium_navega_em_varios_passos_e_fecha_no_fim(self):
        from jev_ultrafast import browser, cdp

        p = self.perfil_novo()
        original, metodos = cdp.cdp, []

        def espiao(metodo, session_id=None, **params):
            resposta = original(metodo, session_id=session_id, **params)
            metodos.append((metodo, params, resposta))
            return resposta

        with mock.patch.object(cdp, "cdp", espiao), mock.patch.object(browser, "cdp", espiao):
            r = self.executar(p)
        aba = next(m[2]["targetId"] for m in metodos if m[0] == "Target.createTarget")
        self.assertIn(("Target.activateTarget", {"targetId": aba}), [m[:2] for m in metodos],
                      "a aba do navegador rápido vem para a frente da tela")
        self.assertEqual(r["status"], "done", r)
        self.assertTrue(r["url"].endswith("/artigo.html"), r["url"])
        self.assertIn("felinos", r["texto_da_pagina"])
        self.assertEqual([a["operacao"] for a in r["acoes"]], ["TYPE_TEXT", "CLICK", "CLICK"])
        self.assertEqual(r["acoes"][0]["texto_digitado"], "gatos")
        self.assertEqual((r["chamadas_jev"], r["chamadas_texto"]), (4, 1))
        self.assertEqual(r["tokens"], {"jev_entrada": 400, "jev_saida": 20, "texto": 42})
        self.assertIn("fechado no fim", r["navegador"])
        self.assertFalse(r["aba_aberta"])
        # Tudo pelo repasse do central, com o token da máquina; o texto com o modelo pequeno, sem raciocínio e sem fluxo.
        self.assertEqual({x["caminho"] for x in Central.pedidos},
                         {"/api/maquina/servico/jev", "/api/maquina/servico/openrouter/chat/completions"})
        self.assertTrue(all(x["autorizacao"] == f"Bearer {TOKEN}" for x in Central.pedidos))
        texto = next(x["corpo"] for x in Central.pedidos if "chat" in x["caminho"])
        self.assertEqual((texto["model"], texto["reasoning"], texto.get("stream")), ("mistralai/mistral-small-2603", {"enabled": False}, None))
        # O perfil ficou livre: o Chromium saiu.
        self.assertIsNone(perfis.navegador_vivo(p))
        self.assertFalse(perfis.travado_por_outro(p))

    def test_liga_no_navegador_ja_aberto_do_perfil_sem_abrir_outro(self):
        p = self.perfil_novo()
        ws, processo = perfis.abrir(p, CHROMIUM, headless=True)  # como o playwright abre (com a porta)
        try:
            porta = perfis.ler_porta(p)[0]

            def abas():
                with urllib.request.urlopen(f"http://127.0.0.1:{porta}/json/list", timeout=5) as resposta:
                    return [a["url"] for a in json.load(resposta) if a["type"] == "page"]

            with mock.patch.object(perfis, "abrir", side_effect=AssertionError("não devia abrir outro")):
                r = self.executar(p)
                self.assertEqual(r["status"], "done", r)
                self.assertIn("mesmo do playwright", r["navegador"])
                self.assertTrue(vivo(processo.pid))
                self.assertFalse(any(u.endswith("/artigo.html") for u in abas()), "a aba do navegador rápido fechou")
                r = self.executar(p, manter_aberta=True)
                self.assertTrue(r["aba_aberta"])
                self.assertTrue(any(u.endswith("/artigo.html") for u in abas()), "com manter_aberta, a aba fica")
            self.assertEqual(perfis.navegador_vivo(p), ws)
        finally:
            processo.terminate()
            perfis.encerrar(processo, prazo=3)


@unittest.skipUnless(CHROMIUM and PLAYWRIGHT_MCP, "sem Chromium ou sem playwright-mcp (NAVEGADOR_TESTE_PLAYWRIGHT_MCP)")
class ConvivenciaComOPlaywright(AmbienteDeTeste):
    """O playwright-mcp com os argumentos do turno (src/claude.ts) e o navegador rápido no mesmo perfil, nas duas ordens."""

    def playwright(self, perfil):
        config = Path(perfil).parent / f"{Path(perfil).name}-playwright.json"
        config.write_text(json.dumps({"browser": {"launchOptions": {"args": ["--remote-debugging-port=0"]}}}))
        proc = subprocess.Popen([PLAYWRIGHT_MCP, "--browser", "chromium", "--executable-path", CHROMIUM, "--user-data-dir", perfil,
                                 "--viewport-size", "1280x800", "--output-dir", self.pasta, "--config", str(config), "--headless"],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        contador = iter(range(1, 1000))

        def pedir(metodo, params):
            i = next(contador)
            proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": i, "method": metodo, "params": params}) + "\n")
            proc.stdin.flush()
            while True:
                m = json.loads(proc.stdout.readline())
                if m.get("id") == i:
                    return m

        pedir("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}})
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.flush()

        def ferramenta(nome, args):
            r = pedir("tools/call", {"name": nome, "arguments": args})
            texto = "".join(c.get("text", "") for c in r["result"]["content"])
            return texto, bool(r["result"].get("isError"))

        return proc, ferramenta

    def fechar(self, proc):
        proc.stdin.close()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()

    def test_playwright_primeiro_e_o_navegador_rapido_entra_no_mesmo_navegador(self):
        p = self.perfil_novo()
        proc, ferramenta = self.playwright(p)
        try:
            texto, erro = ferramenta("browser_navigate", {"url": self.url_site + "/caes.html"})
            self.assertFalse(erro, texto)
            with mock.patch.object(perfis, "abrir", side_effect=AssertionError("não devia abrir outro")):
                r = tarefa.executar(self.url_site + "/busca.html", "Busque gatos e abra o artigo sobre gatos.",
                                    manter_aberta=True, perfil=p, chromium=CHROMIUM, headless=True)
            self.assertEqual(r["status"], "done", r)
            self.assertIn("mesmo do playwright", r["navegador"])
            texto, erro = ferramenta("browser_tabs", {"action": "list"})
            self.assertFalse(erro, texto)
            self.assertIn("artigo.html", texto, "a aba do navegador rápido aparece para o playwright")
            texto, erro = ferramenta("browser_snapshot", {})
            self.assertFalse(erro, texto)
            self.assertIn("Cães", texto, "a aba do playwright continua a dele")
        finally:
            self.fechar(proc)

    def test_navegador_rapido_primeiro_e_o_playwright_abre_o_perfil_depois(self):
        p = self.perfil_novo()
        r = tarefa.executar(self.url_site + "/busca.html", "Busque gatos e abra o artigo sobre gatos.",
                            perfil=p, chromium=CHROMIUM, headless=True)
        self.assertEqual(r["status"], "done", r)
        proc, ferramenta = self.playwright(p)
        try:
            texto, erro = ferramenta("browser_navigate", {"url": self.url_site + "/artigo.html"})
            self.assertFalse(erro, texto)
            self.assertIn("Page Title: Artigo", texto)
        finally:
            self.fechar(proc)


if __name__ == "__main__":
    unittest.main()
