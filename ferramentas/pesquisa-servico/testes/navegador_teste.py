"""Testes das ferramentas do navegador do serviço de pesquisa (Etapa C), com páginas locais de mentira: um quiz de 3 telas que termina
numa VSL, uma página com o botão de compra escondido e outra com ele à vista. O serviço roda de verdade (uvicorn, MCP por HTTP) e é
chamado pelo cliente MCP oficial; o Chromium é o do Playwright ou, onde ele não estiver instalado, o canal PESQUISA_NAVEGADOR_CANAL
(neste Mac, "chrome").

Não é pego pelo "unittest discover" da Etapa A (o nome não começa por test): roda à parte, pelo test/pesquisa-navegador.test.ts ou
  python -m unittest discover -s testes -p navegador_teste.py
Sem Chromium, os testes do navegador são pulados com o motivo; a conferência dos nomes e descrições roda sempre.
"""
import asyncio
import base64
import json
import os
import socket
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

TOKEN = 'token-do-servico-de-teste'
CONTA = 'conta-nav'
EXECUCAO = 'run-nav-1'
DADOS = tempfile.mkdtemp(prefix='pesquisa-navegador-')
os.environ.update({'PESQUISA_TOKEN': TOKEN, 'PESQUISA_DADOS': DADOS})
for k in ('RESEARCH_NAME', 'RESEARCH_EMAIL', 'RESEARCH_PHONE'):
    os.environ.pop(k, None)


def _porta():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


# ---------------------------------------------------------------- as páginas de mentira
def tela(titulo, botoes, extra=''):
    b = ''.join(f'<button onclick="location.href=\'{destino}\'">{texto}</button>' for texto, destino in botoes)
    return f'<html><body style="font-family:sans-serif"><h1>{titulo}</h1>{b}{extra}</body></html>'


PAGINAS = {
    '/quiz': tela('Qual a sua idade?', [('30-39', '/quiz2?i=30'), ('40-49', '/quiz2?i=40')]),
    '/quiz2': tela('Onde mais incomoda?', [('braços', '/quiz3'), ('barriga', '/quiz3')]),
    '/quiz3': tela('Seu protocolo está pronto', [('Ver meu resultado', '/vsl')]),
    '/vsl': '<html><body><h1>Assista ao vídeo</h1><vturb-smartplayer id="vid-123" style="display:block;width:640px;height:360px;background:#000"></vturb-smartplayer></body></html>',
    '/contato': '<html><body><h1>Última etapa</h1><input type="email" placeholder="Seu e-mail"><button onclick="location.href=\'/vsl\'">Continuar</button></body></html>',
    '/oculto': ('<html><body><h1>Oferta</h1><video style="display:block;width:640px;height:360px;background:#000"></video>'
                '<a href="https://pay.hotmart.com/X1" style="display:none">Comprar agora</a></body></html>'),
    '/visivel': ('<html><body><h1>Oferta</h1><video style="display:block;width:640px;height:360px;background:#000"></video>'
                 '<a href="https://pay.hotmart.com/X1">Comprar agora</a></body></html>'),
}


class Paginas(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        corpo = PAGINAS.get(urlsplit(self.path).path)
        codigo = 200 if corpo else 404
        corpo = (corpo or 'não').encode()
        self.send_response(codigo); self.send_header('content-type', 'text/html; charset=utf-8'); self.send_header('content-length', str(len(corpo))); self.end_headers()
        self.wfile.write(corpo)


SITE = ThreadingHTTPServer(('127.0.0.1', 0), Paginas)
threading.Thread(target=SITE.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{SITE.server_address[1]}'


def chromium_disponivel():
    """O canal que abre (vazio = o Chromium do Playwright), ou None. Usa PESQUISA_NAVEGADOR_CANAL se vier no ambiente."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    pedido = os.environ.get('PESQUISA_NAVEGADOR_CANAL')
    with sync_playwright() as p:
        for canal in ([pedido] if pedido is not None else ['', 'chrome']):
            try:
                p.chromium.launch(headless=True, channel=canal or None).close()
                return canal
            except Exception:
                continue
    return None


CANAL = chromium_disponivel()
if CANAL is not None:
    os.environ['PESQUISA_NAVEGADOR_CANAL'] = CANAL

import httpx  # noqa: E402
import uvicorn  # noqa: E402
import servidor  # noqa: E402
import navegador  # noqa: E402
from connectors import visual_probe  # noqa: E402
from esquemas import ORIGEM_PADRAO, esquemas_da_origem  # noqa: E402
from esquemas_navegador import ETAPA_C, INSTANTANEO_NAVEGADOR  # noqa: E402

navegador.TESTE_LOCAL = True  # o allow_local_test da origem: só 127.0.0.1 e localhost

PORTA = _porta()
URL = f'http://127.0.0.1:{PORTA}'
_uv = uvicorn.Server(uvicorn.Config(servidor.app, host='127.0.0.1', port=PORTA, log_level='warning'))
threading.Thread(target=_uv.run, daemon=True).start()
for _ in range(100):
    if _uv.started:
        break
    time.sleep(0.05)


def cabecalhos(conta=CONTA, execucao=EXECUCAO):
    return {'authorization': f'Bearer {TOKEN}', 'x-scalebrain-conta': conta, 'x-scalebrain-execucao': execucao, 'x-scalebrain-projeto': 'proj-1'}


async def _sessao(fn, **kw):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamablehttp_client
    async with streamablehttp_client(f'{URL}/mcp', headers=cabecalhos(**kw), timeout=60, sse_read_timeout=600) as (ler, escrever, _):
        async with ClientSession(ler, escrever) as s:
            await s.initialize()
            return await fn(s)


def bruto(nome, args=None, **kw):
    async def fn(s):
        return await s.call_tool(nome, args or {})
    return asyncio.run(_sessao(fn, **kw))


def chamar(nome, args=None, **kw):
    r = bruto(nome, args, **kw)
    texto = r.content[0].text if r.content and r.content[0].type == 'text' else ''
    try:
        return r.isError, json.loads(texto)
    except ValueError:
        return r.isError, texto


def ok(test, nome, args=None, **kw):
    erro, r = chamar(nome, args, **kw)
    test.assertFalse(erro, f'{nome} deu erro: {r}')
    return r


def listar():
    async def fn(s):
        return (await s.list_tools()).tools
    return asyncio.run(_sessao(fn))


async def _publica_ou_local(url):
    """public_url da origem, aceitando só este 127.0.0.1 (os testes); o resto continua com a regra de verdade."""
    if urlsplit(url).hostname == '127.0.0.1':
        return
    return await _PUBLIC_URL_DE_VERDADE(url)

_PUBLIC_URL_DE_VERDADE = visual_probe.public_url


class MesmasFerramentasDoNavegador(unittest.TestCase):
    def test_nome_descricao_e_parametros_iguais_aos_do_derickai(self):
        instantaneo = json.loads(INSTANTANEO_NAVEGADOR.read_text(encoding='utf-8'))
        if ORIGEM_PADRAO.is_file():
            self.assertEqual(esquemas_da_origem(ORIGEM_PADRAO, ETAPA_C), instantaneo, 'a origem mudou: gere o instantâneo de novo')
        self.assertEqual(sorted(instantaneo), sorted(ETAPA_C))
        ferramentas = {t.name: t for t in listar()}
        for nome, esperado in instantaneo.items():
            self.assertIn(nome, ferramentas)
            self.assertEqual(ferramentas[nome].description, esperado['descricao'], nome)
            self.assertEqual(ferramentas[nome].inputSchema, esperado['parametros'], nome)

    def test_imagem_grande_vai_em_jpeg_ate_caber(self):
        from PIL import Image as Pil
        import random
        p = Path(DADOS) / 'ruido.png'
        random.seed(1)
        Pil.frombytes('RGB', (400, 400), bytes(random.getrandbits(8) for _ in range(400 * 400 * 3))).save(p)
        with mock.patch.object(navegador, 'IMAGEM_MAX', 60_000):
            img = navegador._imagem_que_cabe(p)
        self.assertEqual(img._format, 'jpeg'); self.assertLessEqual(len(img.data), 60_000)
        self.assertEqual(navegador._imagem_que_cabe(p)._format, 'png', 'abaixo do limite, a mesma PNG')

    def test_sem_chromium_o_servico_sobe_e_o_inspecionar_continua(self):
        # O navegador só é importado na primeira chamada: o serviço sobe sem o Playwright (o /saude/navegador responde).
        r = httpx.get(f'{URL}/saude/navegador').json()
        self.assertTrue(r['ok']); self.assertEqual(r['limite_sessoes'], navegador.SESSOES)


@unittest.skipIf(CANAL is None, 'sem Chromium para o Playwright neste ambiente (nem o do Playwright nem o canal PESQUISA_NAVEGADOR_CANAL)')
class Navegador(unittest.TestCase):
    def tearDown(self):
        navegador.NAVEGADORES.faxina(0)

    def test_abrir_percorrer_ver_captura_e_fechar(self):
        a = ok(self, 'abrir_pagina_pesquisa', {'url': f'{BASE}/quiz'})
        self.assertEqual({'sessao_id', 'url_atual', 'http_inicial', 'historico', 'acoes', 'frames', 'captura', 'captura_parcial', 'limites', 'observacao'} - set(a), set())
        self.assertEqual(a['http_inicial'], 200)
        self.assertEqual([x['texto'] for x in a['acoes']], ['30-39', '40-49'])
        captura = Path(a['captura'])
        self.assertTrue(captura.is_file()); self.assertTrue(captura.is_relative_to(Path(DADOS) / CONTA / EXECUCAO / 'research-captures' / EXECUCAO))
        # a captura volta ao Brain como imagem pela conexão MCP, e cabe no repasse do central (32 MB)
        r = bruto('ver_captura_pesquisa', {'caminho': a['captura']})
        self.assertFalse(r.isError); self.assertEqual((r.content[0].type, r.content[0].mimeType), ('image', 'image/png'))
        png = base64.b64decode(r.content[0].data)
        self.assertEqual(png[:8], b'\x89PNG\r\n\x1a\n'); self.assertEqual(png, captura.read_bytes())
        self.assertLess(len(r.model_dump_json()), 32 * 1024 * 1024)
        # outra conversa não vê a captura
        erro, msg = chamar('ver_captura_pesquisa', {'caminho': a['captura']}, execucao='run-outra')
        self.assertTrue(erro); self.assertIn('Captura não pertence a esta conversa', msg)
        # o percurso: a resposta que casa em cada tela, o avançar e a parada na VSL
        p = ok(self, 'percorrer_quiz_pesquisa', {'sessao_id': a['sessao_id'], 'respostas': ['40-49', 'barriga']})
        self.assertEqual(p['motivo_parada'], 'vsl_encontrada'); self.assertIn('vturb-smartplayer', p['vsl'])
        self.assertEqual([(x['escolha'], x['tipo']) for x in p['passos']], [('40-49', 'resposta'), ('barriga', 'resposta'), ('Ver meu resultado', 'avancar')])
        self.assertEqual(p['automaticas'], 0); self.assertTrue(p['estado_final']['url_atual'].endswith('/vsl'))
        self.assertTrue(Path(p['estado_final']['captura']).is_file())
        # a sessão vive entre as chamadas: atualizar a captura sem clicar
        u = ok(self, 'atualizar_captura_pesquisa', {'sessao_id': a['sessao_id']})
        self.assertTrue(u['url_atual'].endswith('/vsl')); self.assertNotEqual(u['captura'], a['captura'])
        self.assertEqual(ok(self, 'fechar_pagina_pesquisa', {'sessao_id': a['sessao_id']}), {'fechada': True})
        erro, msg = chamar('atualizar_captura_pesquisa', {'sessao_id': a['sessao_id']})
        self.assertTrue(erro); self.assertIn('Sessão ausente ou expirada', msg)
        self.assertEqual(navegador.VAGAS.em_uso, 0, 'a vaga voltou')

    def test_percurso_que_passa_do_prazo_devolve_o_feito_e_continua_na_mesma_sessao(self):
        """Correções de 30/11: o percurso para no prazo de uma chamada (abaixo do corte de ~5 minutos do repasse), devolve o que já
        percorreu com o "continuar", e a chamada seguinte com o mesmo sessao_id segue da mesma tela e devolve o percurso inteiro."""
        import research_quiz
        a = ok(self, 'abrir_pagina_pesquisa', {'url': f'{BASE}/quiz'})

        class Relogio:
            """O relógio do percurso: o 1º passo começa no tempo real; dali em diante, o prazo já passou."""
            def __init__(self):
                self.n = 0
            def monotonic(self):
                self.n += 1
                return time.monotonic() + (0 if self.n == 1 else 10_000)
            def __getattr__(self, nome):
                return getattr(time, nome)
        with mock.patch.object(research_quiz, 'time', Relogio()):
            p = ok(self, 'percorrer_quiz_pesquisa', {'sessao_id': a['sessao_id'], 'respostas': ['40-49', 'barriga']})
        self.assertEqual(p['motivo_parada'], 'prazo')
        self.assertEqual([x['escolha'] for x in p['passos']], ['40-49'])
        self.assertTrue(p['percurso_parcial']); self.assertEqual(p['passos_restantes'], 24)
        self.assertIn('mesmo sessao_id', p['continuar']); self.assertIn('/quiz2', p['estado_final']['url_atual'])
        # a chamada seguinte segue da mesma tela, na mesma sessão, e devolve o percurso inteiro
        p2 = ok(self, 'percorrer_quiz_pesquisa', {'sessao_id': a['sessao_id'], 'respostas': ['40-49', 'barriga']})
        self.assertEqual(p2['motivo_parada'], 'vsl_encontrada'); self.assertNotIn('continuar', p2)
        self.assertEqual([(x['n'], x['escolha']) for x in p2['passos']], [(1, '40-49'), (2, 'barriga'), (3, 'Ver meu resultado')])
        self.assertEqual((p2['total_passos'], p2['chamadas']), (3, 2))
        # e a seguinte, sem continuação pendente, é um percurso novo (como na origem)
        p3 = ok(self, 'percorrer_quiz_pesquisa', {'sessao_id': a['sessao_id'], 'respostas': []})
        self.assertNotIn('chamadas', p3)
        self.assertEqual(navegador.PRAZO_QUIZ, 220.0, 'o padrão fica abaixo do corte do repasse')
        ok(self, 'fechar_pagina_pesquisa', {'sessao_id': a['sessao_id']})

    def test_avancar_um_passo_e_contato_so_com_a_identidade_de_pesquisa(self):
        a = ok(self, 'abrir_pagina_pesquisa', {'url': f'{BASE}/quiz'})
        acao = next(x['id'] for x in a['acoes'] if x['texto'] == '30-39')
        v = ok(self, 'avancar_quiz_pesquisa', {'sessao_id': a['sessao_id'], 'acao_id': acao})
        self.assertIn('/quiz2', v['url_atual']); self.assertEqual(len(v['historico']), 2)
        erro, msg = chamar('avancar_quiz_pesquisa', {'sessao_id': a['sessao_id'], 'acao_id': acao})
        self.assertTrue(erro); self.assertIn('Ação obsoleta', msg)
        ok(self, 'fechar_pagina_pesquisa', {'sessao_id': a['sessao_id']})
        # contato: sem identidade configurada (como hoje), o percurso para em dado_necessario e o passo à mão recusa valor inventado
        c = ok(self, 'abrir_pagina_pesquisa', {'url': f'{BASE}/contato'})
        p = ok(self, 'percorrer_quiz_pesquisa', {'sessao_id': c['sessao_id'], 'respostas': []})
        self.assertEqual(p['motivo_parada'], 'dado_necessario')
        campo = next(x['id'] for x in p['estado_final']['acoes'] if x.get('tipo') == 'email')
        erro, msg = chamar('avancar_quiz_pesquisa', {'sessao_id': c['sessao_id'], 'acao_id': campo, 'valor': 'inventado@x.com'})
        self.assertTrue(erro); self.assertIn('Use somente identidade de pesquisa configurada', msg)
        # com a identidade no ambiente do serviço (RESEARCH_EMAIL, a mesma variável do DerickAI), o percurso passa
        with mock.patch.dict(os.environ, {'RESEARCH_EMAIL': 'pesquisa@exemplo.test'}):
            p = ok(self, 'percorrer_quiz_pesquisa', {'sessao_id': c['sessao_id'], 'respostas': []})
        self.assertEqual(p['motivo_parada'], 'vsl_encontrada')
        self.assertIn({'tipo': 'contato', 'escolha': 'Seu e-mail'}, [{k: x[k] for k in ('tipo', 'escolha')} for x in p['passos']])
        ok(self, 'fechar_pagina_pesquisa', {'sessao_id': c['sessao_id']})

    def test_limite_do_servico_inteiro_e_o_chromium_fechado_quando_parado(self):
        with mock.patch.object(navegador, 'VAGAS', navegador.Vagas(1)), mock.patch.object(navegador, 'ESPERA', 0.5):
            navegador.NAVEGADORES.faxina(0)  # os navegadores novos pegam as vagas de agora
            a = ok(self, 'abrir_pagina_pesquisa', {'url': f'{BASE}/quiz'}, conta='conta-a', execucao='run-a')
            erro, msg = chamar('abrir_pagina_pesquisa', {'url': f'{BASE}/quiz'}, conta='conta-b', execucao='run-b')
            self.assertTrue(erro); self.assertIn('sessões ocupadas', msg)
            ok(self, 'fechar_pagina_pesquisa', {'sessao_id': a['sessao_id']}, conta='conta-a', execucao='run-a')
            b = ok(self, 'abrir_pagina_pesquisa', {'url': f'{BASE}/quiz'}, conta='conta-b', execucao='run-b')
            # a sessão de uma conta não existe para outra
            erro, msg = chamar('atualizar_captura_pesquisa', {'sessao_id': b['sessao_id']}, conta='conta-a', execucao='run-a')
            self.assertTrue(erro); self.assertIn('Sessão ausente', msg)
            self.assertEqual(navegador.NAVEGADORES.faxina(0), 1, 'só a conversa sem sessão fecha o Chromium')
            ok(self, 'fechar_pagina_pesquisa', {'sessao_id': b['sessao_id']}, conta='conta-b', execucao='run-b')
            self.assertEqual(navegador.NAVEGADORES.faxina(0), 1)
            self.assertEqual(navegador.NAVEGADORES.estado()['conversas'], 0)

    def test_terceira_sessao_fecha_a_parada_ha_mais_tempo(self):
        # Correções de 04/12: no lugar do erro "Feche uma das duas sessões antes de abrir outra", a terceira fecha a mais parada e diz qual.
        # Só sai a sessão parada há mais de PESQUISA_SESSAO_PARADA_S; com as duas em uso, o erro lista as abertas.
        kw = {'conta': 'conta-tres', 'execucao': 'run-tres'}
        a = ok(self, 'abrir_pagina_pesquisa', {'url': f'{BASE}/quiz'}, **kw)
        b = ok(self, 'abrir_pagina_pesquisa', {'url': f'{BASE}/visivel'}, **kw)
        with mock.patch.dict(os.environ, {'PESQUISA_SESSAO_PARADA_S': '600'}):
            erro, msg = chamar('abrir_pagina_pesquisa', {'url': f'{BASE}/oculto'}, **kw)
        self.assertTrue(erro); self.assertIn('Feche uma das duas sessões', msg)
        self.assertIn(a['sessao_id'], msg); self.assertIn(b['sessao_id'], msg)
        ok(self, 'atualizar_captura_pesquisa', {'sessao_id': a['sessao_id']}, **kw)  # a fica mais recente que b
        with mock.patch.dict(os.environ, {'PESQUISA_SESSAO_PARADA_S': '0'}):
            c = ok(self, 'abrir_pagina_pesquisa', {'url': f'{BASE}/oculto'}, **kw)
        self.assertEqual([x['sessao_id'] for x in c['sessoes_fechadas']], [b['sessao_id']])
        self.assertIn('/visivel', c['sessoes_fechadas'][0]['url']); self.assertIn('no máximo 2 sessões', c['aviso_sessoes'])
        erro, msg = chamar('atualizar_captura_pesquisa', {'sessao_id': b['sessao_id']}, **kw)
        self.assertTrue(erro); self.assertIn('Sessão ausente', msg)
        ok(self, 'atualizar_captura_pesquisa', {'sessao_id': a['sessao_id']}, **kw)
        for s in (a, c):
            ok(self, 'fechar_pagina_pesquisa', {'sessao_id': s['sessao_id']}, **kw)

    def test_endereco_interno_e_recusado(self):
        erro, msg = chamar('abrir_pagina_pesquisa', {'url': 'http://10.0.0.1/admin'})
        self.assertTrue(erro); self.assertIn('Rede privada', msg)
        self.assertEqual(navegador.VAGAS.em_uso, 0)

    def test_visibilidade_e_a_conferencia_visual_do_inspecionar_funil(self):
        with mock.patch.object(visual_probe, 'public_url', _publica_ou_local):
            o = ok(self, 'verificar_visibilidade_vsl', {'url': f'{BASE}/oculto'})
            self.assertEqual(o['estado'], 'compra_oculta', o.get('erro'))
            self.assertEqual(o['origem'], 'servidor'); self.assertEqual(len(o['tentativas']), 1); self.assertNotIn('captura_base64', o)
            self.assertTrue((Path(DADOS) / CONTA / EXECUCAO / o['captura'].lstrip('/')).is_file())
            self.assertEqual(ok(self, 'verificar_visibilidade_vsl', {'url': f'{BASE}/visivel'})['estado'], 'compra_visivel')
            f = ok(self, 'inspecionar_funil', {'url': f'{BASE}/oculto'})
            self.assertEqual(f['verificacao_visual']['estado'], 'compra_oculta')
            self.assertIn('erro_html', f)  # o HTML vai pelo buscador público, que não abre 127.0.0.1 (como antes)
        # sem o desvio dos testes, endereço interno não é aberto
        self.assertEqual(ok(self, 'verificar_visibilidade_vsl', {'url': f'{BASE}/oculto'})['estado'], 'inconclusivo')


if __name__ == '__main__':
    unittest.main()
