"""Serviço do beat-video (Railway). A máquina do Brain manda um vídeo por pedido e recebe o job inteiro num zip.

POST /processar  (corpo: o mp4; cabeçalhos: authorization: Bearer <BEATVIDEO_TOKEN>, x-idioma: en, x-config: padrao|deepseek,
                  x-quadros: 1 para tirar também os quadros e as pranchas do pacote do swipe file, em _quadros/ dentro do zip)
  → 200 application/zip com a pasta do job (sem tmp/ e sem o report_bundle.zip), ou 4xx/5xx com JSON {"erro", "log"}.
  Código de saída do beat-video no cabeçalho x-codigo (0 completed, 3 needs_review, 1 failed).
  Se o Mercury barrar (content_filter) e x-config não for deepseek, continua do cache com a configuração do DeepSeek
  só neste vídeo (decisão de Derick no batch 4) e avisa em x-barrado-mercury: 1.
POST /quadros  (corpo: o mp4; mesmo token) → 200 application/zip com hook/, body/, hook-sheet.jpg e body-sheet.jpg, tirados
  com o video_pack.py (8 quadros do gancho, 12 do corpo), para a máquina não tirar (Derick, 30/11: "todas essas tarefas que
  envolvam processar em volume e mandar direto pro servidor"). Paralelo: QUADROS_PARALELO (padrão 8).
POST /render  (corpo: o zip da pasta do projeto HyperFrames, com index.html na raiz; cabeçalho x-render: JSON com fps, quality
  (draft|looks|delivery|standard|high), start, end e format (mp4|webm|mov)) → 200 com o vídeo, e x-segundos. Paralelo:
  RENDER_PARALELO (padrão 2; cada render usa os workers do HyperFrames).
POST /estilo  (corpo: zip com video.mp4 e, opcional, palavras.json; cabeçalho x-estilo: JSON com max_quadros) → 200 com o zip
  da ficha de estilo (estilo.json, ficha.md, quadros/), feita pelo estilo_video.py. Paralelo: ESTILO_PARALELO (padrão 3).
POST /trabalhos/tratar  (corpo: o vídeo ou a imagem; cabeçalho x-tratar: JSON com acao (recorte, rosto, estabilizar, limpar_audio,
  ampliar), nome (a extensão da entrada), saida (a extensão do resultado) e as opções modelo, fps, passo e altura) → o mesmo
  esquema da fila; o resultado é o arquivo tratado (WebM ou MOV com transparência, PNG, JSON do rosto, MP4), feito pelo
  tratar_midia.py (01/12, Derick: "Todas as ferramentas possíveis necessárias para edição ele tem que ter"). Paralelo: TRATAR_PARALELO (padrão 2).
POST /trabalhos/render, /trabalhos/estilo e /trabalhos/processar  (os mesmos corpos e cabeçalhos) → 202 {"id"} na hora; GET /trabalhos/<id> → o estado
  (na_fila, rodando, pronto, falhou) e os segundos; GET /trabalhos/<id>/resultado → o mesmo que a chamada direta devolveria.
  Com token. É o caminho das máquinas: a chamada direta passava dos 300 s do repasse (30/11, caso da Julia).
GET /saude → {"ok": true, "paralelo": N, "rodando": n, "quadros_rodando": n, "render_rodando": n, "estilo_rodando": n}

Chaves: OPENROUTER_API_KEY e INCEPTION_API_KEY nas variáveis do serviço. Paralelo: BEATVIDEO_PARALELO (padrão 8).
"""
import hmac
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import render_gpu_cliente
import render_trechos

TOKEN = os.environ.get("BEATVIDEO_TOKEN", "")
PARALELO = int(os.environ.get("BEATVIDEO_PARALELO", "8"))
VAGAS = threading.Semaphore(PARALELO)
QUADROS_PARALELO = int(os.environ.get("QUADROS_PARALELO", "8"))
QUADROS_VAGAS = threading.Semaphore(QUADROS_PARALELO)
QUADROS_RODANDO = [0]
RENDER_VAGAS = threading.Semaphore(int(os.environ.get("RENDER_PARALELO", "2")))
ESTILO_VAGAS = threading.Semaphore(int(os.environ.get("ESTILO_PARALELO", "3")))
TRATAR_VAGAS = threading.Semaphore(int(os.environ.get("TRATAR_PARALELO", "2")))
OCUPADOS = {"render": [0], "estilo": [0], "tratar": [0]}
ACOES_TRATAR = {"recorte", "rosto", "estabilizar", "limpar_audio", "ampliar"}
EXT_TRATAR = {".mp4", ".mov", ".webm", ".mkv", ".m4v", ".png", ".jpg", ".jpeg", ".webp", ".wav", ".m4a", ".mp3", ".json"}
HF_ENV = {**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1", "CI": "1"}
QUALIDADES = {"draft", "looks", "delivery", "standard", "high"}
FORMATOS = {"mp4", "webm", "mov"}


def hyperframes():
    exe = os.environ.get("GARYBOT_HYPERFRAMES") or shutil.which("hyperframes")
    return exe if exe and Path(exe).exists() else None


def extrair_zip(dados, destino):
    """Abre o zip recebido sem deixar caminho sair da pasta."""
    with zipfile.ZipFile(io.BytesIO(dados)) as z:
        for n in z.namelist():
            if n.startswith("/") or ".." in Path(n).parts:
                raise ValueError(f"caminho inválido no zip: {n}")
        z.extractall(destino)


def zipar(pasta):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in Path(pasta).rglob("*"):
            if p.is_file():
                z.write(p, p.relative_to(pasta))
    return buf.getvalue()
RODANDO = [0]
TRAVA = threading.Lock()
LIMITE = 400 * 1024 * 1024
DEEPSEEK = str(Path(__file__).with_name("deepseek.toml"))


def rodar(cmd, log):
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"\n$ {' '.join(cmd)}\n"); f.flush()
        return subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT).returncode


def resposta_json(codigo, dados):
    return codigo, json.dumps(dados, ensure_ascii=False).encode(), "application/json", {}


def fazer_render(dados, cabecalho):
    """O render do HyperFrames, fora da máquina do Brain (Derick, 30/11: render no servidor). Devolve (código, corpo, tipo, cabeçalhos)."""
    exe = hyperframes()
    if not exe:
        return resposta_json(503, {"erro": "o HyperFrames não está neste serviço"})
    try:
        pedido = json.loads(cabecalho or "{}")
    except json.JSONDecodeError:
        raise ValueError("x-render não é JSON")
    fmt = str(pedido.get("format") or "mp4")
    if fmt not in FORMATOS:
        raise ValueError(f"formato não liberado: {fmt}")
    args = []
    if pedido.get("fps") is not None:
        fps = str(pedido["fps"])  # inteiro, decimal ou fração (30000/1001), como o HyperFrames aceita
        if not re.fullmatch(r"\d{1,3}(\.\d{1,4})?|\d{1,6}/\d{1,5}", fps):
            raise ValueError(f"fps inválido: {fps[:20]}")
        args += ["--fps", fps]
    if pedido.get("quality"):
        if pedido["quality"] not in QUALIDADES:
            raise ValueError(f"qualidade não liberada: {pedido['quality']}")
        args += ["--quality", pedido["quality"]]
    for k in ("start", "end"):
        if pedido.get(k) is not None:
            args += [f"--{k}", str(float(pedido[k]))]
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); proj = d / "projeto"; proj.mkdir()
        extrair_zip(dados, proj)
        if not (proj / "index.html").exists():
            raise ValueError("o zip não tem index.html na raiz")
        saida = d / f"saida.{fmt}"; log = d / "log.txt"
        t0 = time.time()
        tipo = {"mp4": "video/mp4", "webm": "video/webm", "mov": "video/quicktime"}[fmt]
        onde = "servidor"
        html = (proj / "index.html").read_text(encoding="utf-8", errors="replace")
        if render_trechos.ligado():  # só no turbo: os trechos em paralelo, cada um numa placa; em qualquer problema, a placa única e depois daqui
            try:
                video, seg, n = render_trechos.renderizar(dados, pedido, html)
                print(f"render na GPU em {n} trechos em {seg} s", flush=True)
                return 200, video, tipo, {"x-segundos": f"{time.time() - t0:.1f}", "x-onde": "gpu", "x-trechos": str(n)}  # "gpu": o Brain que ainda não conhece os trechos diz "com GPU"
            except render_gpu_cliente.SemGpu as e:
                onde = "servidor-sem-gpu"
                print(f"render sem os trechos: {e}", flush=True)
            except Exception as e:  # noqa: BLE001 (os trechos nunca derrubam o render)
                onde = "servidor-sem-gpu"
                print(f"render sem os trechos: {type(e).__name__}: {str(e)[:200]}", flush=True)
        if render_gpu_cliente.ligado():  # só no turbo: o RunPod com GPU; em qualquer problema, o render sai daqui mesmo
            try:
                video, seg = render_gpu_cliente.renderizar(dados, pedido, html)
                print(f"render na GPU em {seg} s ({time.time() - t0:.1f} s com o envio)", flush=True)
                return 200, video, tipo, {"x-segundos": f"{time.time() - t0:.1f}", "x-onde": "gpu"}
            except render_gpu_cliente.SemGpu as e:
                onde = "servidor-sem-gpu"
                print(f"render sem a GPU: {e}", flush=True)
            except Exception as e:  # noqa: BLE001 (a GPU nunca derruba o render)
                onde = "servidor-sem-gpu"
                print(f"render sem a GPU: {type(e).__name__}", flush=True)
        with open(log, "w", encoding="utf-8") as f:
            codigo = subprocess.run([exe, "render", str(proj), "-o", str(saida), "--format", fmt, "--quiet", *args], cwd=proj, env=HF_ENV,
                                    stdout=f, stderr=subprocess.STDOUT, timeout=3 * 3600).returncode
        if codigo != 0 or not saida.exists():
            return resposta_json(500, {"erro": "o render falhou", "log": log.read_text(encoding="utf-8", errors="replace")[-3000:]})
        return 200, saida.read_bytes(), tipo, {"x-segundos": f"{time.time() - t0:.1f}", **({"x-onde": onde} if onde != "servidor" else {})}


def fazer_estilo(dados, cabecalho):
    """A ficha de estilo (estilo_video.py) fora da máquina do Brain. Devolve (código, corpo, tipo, cabeçalhos)."""
    try:
        pedido = json.loads(cabecalho or "{}")
    except json.JSONDecodeError:
        raise ValueError("x-estilo não é JSON")
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); ent = d / "entrada"; ent.mkdir(); ficha = d / "ficha"; log = d / "log.txt"
        extrair_zip(dados, ent)
        if not (ent / "video.mp4").exists():
            raise ValueError("o zip não tem video.mp4")
        script = Path(__file__).with_name("estilo_video.py")
        if not script.exists():  # fora da imagem (nos testes), o script fica em PESQUISA_DIR
            script = Path(os.environ.get("PESQUISA_DIR", ".")) / "estilo_video.py"
        cmd = [sys.executable, str(script), str(ent / "video.mp4"), "--saida", str(ficha), "--local",
               "--max-quadros", str(int(pedido.get("max_quadros") or 48))]
        if (ent / "palavras.json").exists():
            cmd += ["--palavras", str(ent / "palavras.json")]
        t0 = time.time()
        with open(log, "w", encoding="utf-8") as f:
            codigo = subprocess.run(cmd, env=HF_ENV, stdout=f, stderr=subprocess.STDOUT, timeout=3 * 3600).returncode
        if codigo != 0 or not (ficha / "estilo.json").exists():
            return resposta_json(500, {"erro": "a ficha de estilo falhou", "log": log.read_text(encoding="utf-8", errors="replace")[-3000:]})
        return 200, zipar(ficha), "application/zip", {"x-segundos": f"{time.time() - t0:.1f}"}


def fazer_tratar(dados, cabecalho):
    """O tratamento de mídia (tratar_midia.py): recorte da pessoa e do fundo, rosto, estabilização, áudio e ampliação."""
    try:
        pedido = json.loads(cabecalho or "{}")
    except json.JSONDecodeError:
        raise ValueError("x-tratar não é JSON")
    acao = str(pedido.get("acao") or "")
    if acao not in ACOES_TRATAR:
        raise ValueError(f"ação não liberada: {acao}")
    ext_e = Path(str(pedido.get("nome") or "entrada.mp4")).suffix.lower()
    ext_s = str(pedido.get("saida") or "").lower()
    if ext_e not in EXT_TRATAR or ext_s not in EXT_TRATAR:
        raise ValueError(f"extensão não liberada: {ext_e} → {ext_s}")
    script = Path(__file__).with_name("tratar_midia.py")
    if not script.exists():  # fora da imagem (nos testes), o script fica em PESQUISA_DIR
        script = Path(os.environ.get("PESQUISA_DIR", ".")) / "tratar_midia.py"
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); ent = d / f"entrada{ext_e}"; saida = d / f"saida{ext_s}"; log = d / "log.txt"
        ent.write_bytes(dados)
        cmd = [sys.executable, str(script), acao, str(ent), "--saida", str(saida), "--local"]
        if pedido.get("modelo"):
            cmd += ["--modelo", str(pedido["modelo"])[:40]]
        if acao == "recorte" and pedido.get("processos") is not None:
            cmd += ["--processos", str(max(1, min(12, int(pedido["processos"]))))]
        for k in ("fps", "passo", "altura"):
            if pedido.get(k) is not None:
                cmd += [f"--{k}", str(float(pedido[k]) if k != "altura" else int(pedido[k]))]
        t0 = time.time()
        with open(log, "w", encoding="utf-8") as f:
            codigo = subprocess.run(cmd, env=HF_ENV, stdout=f, stderr=subprocess.STDOUT, timeout=3 * 3600).returncode
        if codigo != 0 or not saida.exists():
            return resposta_json(500, {"erro": f"o {acao} falhou", "log": log.read_text(encoding="utf-8", errors="replace")[-3000:]})
        tipos = {".webm": "video/webm", ".mov": "video/quicktime", ".mp4": "video/mp4", ".png": "image/png", ".json": "application/json",
                 ".wav": "audio/wav", ".m4a": "audio/mp4", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
        return 200, saida.read_bytes(), tipos.get(ext_s, "application/octet-stream"), {"x-segundos": f"{time.time() - t0:.1f}"}


# A fila de trabalhos (30/11, caso da Julia): a ficha da ml4 passou dos 300 s em que o fetch do central desiste da resposta (e dos
# 5 min sem dados do proxy do Railway), e a máquina recebeu 502 com o trabalho pronto no serviço. Agora a máquina entrega
# (POST /trabalhos/<tipo> → 202 com o id), acompanha (GET /trabalhos/<id>) e busca (GET /trabalhos/<id>/resultado): nenhuma
# conexão fica parada esperando. O resultado fica em disco por 2 h.
def fazer_processar(dados, cabecalho):
    """O beat-video de um vídeo (process, e o resume com o DeepSeek se o Mercury barrar), com os quadros do pacote se pedidos.
    cabecalho: JSON com idioma, config (padrao|deepseek) e quadros (bool). Devolve (código, corpo, tipo, cabeçalhos)."""
    pedido = json.loads(cabecalho or "{}")
    idioma = str(pedido.get("idioma") or "en")[:8]; config = "deepseek" if pedido.get("config") == "deepseek" else "padrao"
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); video = d / "video.mp4"; job = d / "job"; log = d / "log.txt"
        video.write_bytes(dados)
        base = ["beat-video"] + (["--config", DEEPSEEK] if config == "deepseek" else [])
        codigo = rodar(base + ["process", str(video), "--output", str(job), "--language", idioma], log)
        barrado = False
        if codigo == 1 and config != "deepseek" and "content_filter" in log.read_text(encoding="utf-8", errors="replace").rsplit("\n$ ", 1)[-1]:
            barrado = True
            codigo = rodar(["beat-video", "--config", DEEPSEEK, "resume", str(job)], log)
        texto_log = log.read_text(encoding="utf-8", errors="replace")[-4000:]
        if not job.exists():
            return resposta_json(500, {"erro": "o beat-video não gerou o job", "log": texto_log})
        if pedido.get("quadros") and codigo in (0, 3):
            # Os mesmos quadros e pranchas do video_pack.py (8 do gancho, 12 do corpo), para a máquina não ter de tirar.
            import video_pack as vp
            q = job / "_quadros"; du = vp.dur(video)
            hook = vp.frames(video, [t for t in vp.GANCHO if t < du], q / "hook", "h")
            body = vp.frames(video, [round(du * (i + 0.5) / vp.CORPO, 1) for i in range(vp.CORPO)], q / "body", "b")
            vp.sheet(hook, q / "hook-sheet.jpg"); vp.sheet(body, q / "body-sheet.jpg")
        shutil.rmtree(job / "tmp", ignore_errors=True)
        (job / "report_bundle.zip").unlink(missing_ok=True)
        (job / "servico.log").write_text(texto_log, encoding="utf-8")
        return 200, zipar(job), "application/zip", {"x-codigo": str(codigo), "x-barrado-mercury": "1" if barrado else "0"}


# 04/12 (conta Julia, 114 vídeos com 12 ao mesmo tempo): o beat-video também passava dos 5 min sem dados do proxy do Railway, e a
# conexão caía com o vídeo ainda rodando aqui. Ele entra na fila como o render e a ficha de estilo (POST /trabalhos/processar, com os
# mesmos cabeçalhos x-idioma, x-config e x-quadros); o POST /processar direto continua para quem ainda chama assim.
FAZER = {"render": (fazer_render, "x-render"), "estilo": (fazer_estilo, "x-estilo"), "tratar": (fazer_tratar, "x-tratar"), "processar": (fazer_processar, None)}
VAGAS_DO_TIPO = {"render": RENDER_VAGAS, "estilo": ESTILO_VAGAS, "tratar": TRATAR_VAGAS, "processar": VAGAS}
OCUPADOS["processar"] = RODANDO
TRABALHOS = {}
PASTA_TRABALHOS = Path(tempfile.gettempdir()) / "trabalhos-processamento"
VALIDADE_S = 2 * 3600


def limpar_trabalhos():
    agora = time.time()
    with TRAVA:
        velhos = [i for i, t in TRABALHOS.items() if agora - t["criado"] > VALIDADE_S]
        for i in velhos:
            TRABALHOS.pop(i, None)
    for i in velhos:
        shutil.rmtree(PASTA_TRABALHOS / i, ignore_errors=True)


def rodar_trabalho(tid, tipo, dados, cabecalho):
    fazer, _ = FAZER[tipo]
    with VAGAS_DO_TIPO[tipo]:
        with TRAVA:
            TRABALHOS[tid]["estado"] = "rodando"; TRABALHOS[tid]["inicio"] = time.time()
            OCUPADOS[tipo][0] += 1
        try:
            codigo, corpo, ctipo, extra = fazer(dados, cabecalho)
        except ValueError as e:
            codigo, corpo, ctipo, extra = resposta_json(400, {"erro": str(e)})
        except Exception as e:  # noqa: BLE001
            codigo, corpo, ctipo, extra = resposta_json(500, {"erro": f"{type(e).__name__}: {str(e)[:300]}"})
        finally:
            with TRAVA:
                OCUPADOS[tipo][0] -= 1
    pasta = PASTA_TRABALHOS / tid
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "resultado").write_bytes(corpo)
    with TRAVA:
        t = TRABALHOS[tid]
        t.update(estado="pronto" if codigo == 200 else "falhou", codigo=codigo, tipo_conteudo=ctipo, cabecalhos=extra,
                 segundos=round(time.time() - t["inicio"], 1))
        if codigo != 200:
            try:
                t["erro"] = json.loads(corpo.decode("utf-8")).get("erro")
                t["log"] = json.loads(corpo.decode("utf-8")).get("log", "")[-1500:]
            except Exception:  # noqa: BLE001
                t["erro"] = f"código {codigo}"


class Pedido(BaseHTTPRequestHandler):
    def responder(self, codigo, corpo, tipo="application/json", extra=None):
        self.send_response(codigo)
        self.send_header("content-type", tipo)
        self.send_header("content-length", str(len(corpo)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(corpo)

    def json(self, codigo, dados):
        self.responder(codigo, json.dumps(dados, ensure_ascii=False).encode())

    def do_GET(self):
        if self.path == "/saude":
            return self.json(200, {"ok": True, "paralelo": PARALELO, "rodando": RODANDO[0], "quadros_rodando": QUADROS_RODANDO[0],
                                   "render_rodando": OCUPADOS["render"][0], "estilo_rodando": OCUPADOS["estilo"][0], "tratar_rodando": OCUPADOS["tratar"][0], "hyperframes": bool(hyperframes())})
        partes = self.path.strip("/").split("/")
        if partes[0] == "trabalhos" and len(partes) in (2, 3):
            if not self.autorizado():
                return self.json(401, {"erro": "sem autorização"})
            with TRAVA:
                t = dict(TRABALHOS.get(partes[1]) or {})
            if not t:
                return self.json(404, {"erro": "trabalho não encontrado (o resultado fica 2 h)"})
            if len(partes) == 2:
                return self.json(200, {k: v for k, v in t.items() if k in ("id", "tipo", "estado", "segundos", "erro", "log", "criado")})
            if partes[2] != "resultado":
                return self.json(404, {"erro": "não encontrado"})
            if t["estado"] not in ("pronto", "falhou"):
                return self.json(409, {"erro": f"o trabalho ainda está {t['estado']}"})
            corpo = (PASTA_TRABALHOS / partes[1] / "resultado").read_bytes()
            return self.responder(t["codigo"], corpo, t["tipo_conteudo"], t.get("cabecalhos") or {})
        self.json(404, {"erro": "não encontrado"})

    def autorizado(self):
        auth = self.headers.get("authorization", "")
        return bool(TOKEN) and hmac.compare_digest(auth, f"Bearer {TOKEN}")

    def do_POST(self):
        if self.path not in ("/processar", "/quadros", "/render", "/estilo", "/trabalhos/render", "/trabalhos/estilo", "/trabalhos/tratar", "/trabalhos/processar"):
            return self.json(404, {"erro": "não encontrado"})
        auth = self.headers.get("authorization", "")
        if not TOKEN or not hmac.compare_digest(auth, f"Bearer {TOKEN}"):
            return self.json(401, {"erro": "sem autorização"})
        n = int(self.headers.get("content-length") or 0)
        if n <= 0 or n > LIMITE:
            return self.json(413, {"erro": "vídeo vazio ou grande demais"})
        if self.path.startswith("/trabalhos/"):
            tipo = self.path.rsplit("/", 1)[1]
            dados = self.rfile.read(n)
            limpar_trabalhos()
            tid = uuid.uuid4().hex
            with TRAVA:
                TRABALHOS[tid] = {"id": tid, "tipo": tipo, "estado": "na_fila", "criado": time.time()}
            cab = (json.dumps({"idioma": (self.headers.get("x-idioma") or "en")[:8], "config": self.headers.get("x-config") or "padrao",
                              "quadros": self.headers.get("x-quadros") == "1"}) if tipo == "processar" else self.headers.get(FAZER[tipo][1]))
            threading.Thread(target=rodar_trabalho, args=(tid, tipo, dados, cab), daemon=True).start()
            return self.json(202, {"id": tid, "estado": "na_fila"})
        if self.path in ("/render", "/estilo"):
            dados = self.rfile.read(n)
            vagas = RENDER_VAGAS if self.path == "/render" else ESTILO_VAGAS
            nome = self.path.strip("/")
            fazer, cab = FAZER[nome]
            with vagas:
                with TRAVA:
                    OCUPADOS[nome][0] += 1
                try:
                    return self.responder(*fazer(dados, self.headers.get(cab)))
                except ValueError as e:
                    return self.json(400, {"erro": str(e)})
                finally:
                    with TRAVA:
                        OCUPADOS[nome][0] -= 1
        if self.path == "/quadros":
            dados = self.rfile.read(n)
            with QUADROS_VAGAS:
                with TRAVA:
                    QUADROS_RODANDO[0] += 1
                try:
                    return self.quadros(dados)
                finally:
                    with TRAVA:
                        QUADROS_RODANDO[0] -= 1
        idioma = (self.headers.get("x-idioma") or "en")[:8]
        config = self.headers.get("x-config") or "padrao"
        dados = self.rfile.read(n)
        with VAGAS:
            with TRAVA:
                RODANDO[0] += 1
            try:
                self.processar(dados, idioma, config)
            finally:
                with TRAVA:
                    RODANDO[0] -= 1

    def quadros(self, dados):
        import video_pack as vp
        with tempfile.TemporaryDirectory() as d:
            d = Path(d); video = d / "video.mp4"; q = d / "q"
            video.write_bytes(dados)
            du = vp.dur(video)
            if du <= 0:
                return self.json(422, {"erro": "o ffprobe não leu a duração do vídeo"})
            hook = vp.frames(video, [t for t in vp.GANCHO if t < du], q / "hook", "h")
            body = vp.frames(video, [round(du * (i + 0.5) / vp.CORPO, 1) for i in range(vp.CORPO)], q / "body", "b")
            if not vp.sheet(hook, q / "hook-sheet.jpg") or not vp.sheet(body, q / "body-sheet.jpg"):
                return self.json(500, {"erro": "as pranchas não saíram"})
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
                for p in q.rglob("*"):
                    if p.is_file():
                        z.write(p, p.relative_to(q))
            self.responder(200, buf.getvalue(), "application/zip", {"x-duracao": f"{du:.2f}"})

    def processar(self, dados, idioma, config):
        self.responder(*fazer_processar(dados, json.dumps({"idioma": idioma, "config": config, "quadros": self.headers.get("x-quadros") == "1"})))

    def log_message(self, fmt, *args):
        print(f"{self.address_string()} {fmt % args}", flush=True)


class Servidor(ThreadingHTTPServer):
    # Quantas ligações esperam para ser atendidas. O padrão do Python é 5, e as máquinas mandam 8 vídeos juntos cada uma: com o processador
    # ocupado, uma ligação era recusada e o vídeo caía na máquina (01/12, visto no teste da lista inteira).
    request_queue_size = 128


if __name__ == "__main__":
    porta = int(os.environ.get("PORT", "8080"))
    # Abre a porta antes de dizer que está nela: quem espera o aviso (o Railway, os testes) não fala com outro processo que já ocupava a porta.
    servidor = Servidor(("0.0.0.0", porta), Pedido)
    print(f"beat-video servico na porta {porta}, paralelo {PARALELO}", flush=True)
    servidor.serve_forever()
