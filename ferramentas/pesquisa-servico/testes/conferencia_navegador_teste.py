"""Testes de conferir_paginas_vsl com o navegador de verdade (o Chromium do serviço; neste Mac, o canal "chrome", sem perfil), em
páginas locais de mentira: o player que só aparece com o JavaScript, a compra à vista, a página de vendas longa, a captura e a
página sem player que se lê como VSL. Confere também que nenhum processo do navegador fica aberto depois da chamada (D-2, 04/12: o
serviço esgotou o teto de processos).

Não é pego pelo "unittest discover" padrão (o nome não começa por test): roda à parte, pelo test/pesquisa-navegador.test.ts ou
  python -m unittest discover -s testes -p conferencia_navegador_teste.py
Sem Chromium, os testes são pulados com o motivo.
"""
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))
os.environ.setdefault('PESQUISA_DADOS', tempfile.mkdtemp(prefix='pesquisa-conferencia-'))

from navegador_teste import CANAL  # noqa: E402  o canal que abre aqui (ou None), e o serviço montado como nos testes do navegador
import contexto  # noqa: E402
import ferramentas_conferencia as fc  # noqa: E402
from connectors import visual_probe  # noqa: E402
from research_inspection import PublicFetcher  # noqa: E402

ACCT = 'cde4e4d9-49ea-4202-93af-e634d4b80118'
PLAYER, VIDEO = '6af3603ca831da582568f0f3', '6af35fe365d0f88b356bc470'
SCRIPT_URL = f'https://scripts.converteai.net/{ACCT}/players/{PLAYER}/v4/player.js'
SCRIPT = ('var e={config:{id:"' + PLAYER + '",config:{pitchTime:500,secure:!1,video:{id:"' + VIDEO + '"},'
          'callActions:{active:!0,items:[{active:!0,content:"QUERO",range:{start:500,finish:null},customHtml:`x`}]}}}};')
PLAYLIST = '#EXTM3U\n#EXTINF:520.8,\na.ts\n#EXT-X-ENDLIST\n'
PLAYER_TAG = '<vturb-smartplayer id="vid-' + PLAYER + '" style="display:block;width:640px;height:360px;background:#000"></vturb-smartplayer>'
TEXTO_LONGO = ''.join(f'<p>Parágrafo {i} da oferta escrita, com benefícios, depoimentos e garantia explicados em detalhe.</p>' for i in range(250))

PAGINAS = {
    # O player só entra pelo JavaScript (como no Next.js do Venda Todo Santo Dia): o HTML não traz o script do player.
    '/js': ('<html><head><title>Oferta</title></head><body><h1>Assista até o final</h1><div id="lugar"></div><script>'
            'setTimeout(()=>{document.getElementById("lugar").innerHTML=\'' + PLAYER_TAG + '\';'
            'const s=document.createElement("script");s.src="' + SCRIPT_URL + '";document.head.appendChild(s);},300);</script></body></html>'),
    '/visivel': ('<html><body><h1>Oferta</h1><video style="display:block;width:640px;height:360px;background:#000"></video>'
                 '<a href="https://pay.hotmart.com/X1">Comprar agora</a></body></html>'),
    '/longa': f'<html><body><h1>Oferta</h1>{PLAYER_TAG}{TEXTO_LONGO}</body></html>',
    # Aula com formulário de captura e sem vídeo de venda: sai (com vídeo de venda, o vídeo decidiria).
    '/captura': ('<html><head><title>Aula gratuita</title></head><body><h1>Inscreva-se na aula gratuita</h1>'
                 '<input type="email" placeholder="Seu e-mail"><button>Quero</button></body></html>'),
    '/duvida': ('<html><body style="text-align:center"><h1>O segredo que ninguém te contou</h1>'
                '<link rel="preconnect" href="https://scripts.converteai.net"><div style="width:640px;height:360px;margin:auto"></div></body></html>'),
}


class Paginas(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        corpo = PAGINAS.get(urlsplit(self.path).path)
        corpo_b = (corpo or 'não').encode()
        self.send_response(200 if corpo else 404); self.send_header('content-type', 'text/html; charset=utf-8')
        self.send_header('content-length', str(len(corpo_b))); self.end_headers(); self.wfile.write(corpo_b)


SITE = ThreadingHTTPServer(('127.0.0.1', 0), Paginas)
threading.Thread(target=SITE.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{SITE.server_address[1]}'


class LeitorLocal(PublicFetcher):
    """O PublicFetcher, lendo este 127.0.0.1 de verdade e o script e a playlist do player do dicionário (sem rede de fora)."""
    def get(self, url, headers=None):
        self.count += 1
        if url == SCRIPT_URL:
            return SCRIPT, url
        if url == f'https://cdn.converteai.net/{ACCT}/{VIDEO}/main.m3u8':
            return PLAYLIST, url
        if url.startswith(BASE):
            corpo = PAGINAS.get(urlsplit(url).path)
            if corpo is None:
                raise ValueError('404')
            return corpo, url
        raise ValueError(f'fora do teste: {url}')


_PUBLIC = visual_probe.public_url


async def _publica_ou_local(url):
    """Só este 127.0.0.1 passa (os testes); o resto continua com a regra de verdade, e o navegador não sai para a internet."""
    if urlsplit(url).hostname == '127.0.0.1':
        return
    raise ValueError('fora do teste')


def processos_filhos():
    r = subprocess.run(['pgrep', '-P', str(os.getpid())], capture_output=True, text=True)
    return [p for p in r.stdout.split() if p.strip()]


@unittest.skipIf(CANAL is None, 'sem Chromium para o Playwright neste ambiente (nem o do Playwright nem o canal PESQUISA_NAVEGADOR_CANAL)')
class ConferenciaNoNavegador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.marca = contexto.definir(contexto.Chamada('conta-conf', 'proj-1', 'run-conf-1'))
        cls.pasta = Path(tempfile.mkdtemp(prefix='capturas-'))
        cls.patches = [mock.patch.object(fc, 'PublicFetcher', LeitorLocal), mock.patch.object(visual_probe, 'public_url', _publica_ou_local)]
        for p in cls.patches:
            p.start()

    @classmethod
    def tearDownClass(cls):
        for p in cls.patches:
            p.stop()
        contexto.voltar(cls.marca)

    def conferir(self, caminho):
        return fc.conferir_uma(BASE + caminho, self.pasta)

    def test_player_que_so_aparece_com_javascript(self):
        r = self.conferir('/js')
        self.assertEqual((r['classe'], r['provas']['duracao_s'], r['provas']['momento_botao_s']), ('mini-VSL', 520.8, 500), r)
        self.assertTrue(r['provas']['player_visto_no_navegador'])
        self.assertIn(r['provas']['compra'], ('compra_nao_localizada', 'compra_oculta'))
        self.assertTrue(Path(r['provas']['captura']).is_file(), 'a captura da página fica na pasta da conversa')

    def test_compra_visivel(self):
        r = self.conferir('/visivel')
        self.assertEqual((r['classe'], r['provas']['compra']), ('compra visível', 'compra_visivel'), r)

    def test_pagina_longa(self):
        self.assertEqual(self.conferir('/longa')['classe'], 'página longa')

    def test_aula_com_captura_sem_video(self):
        r = self.conferir('/captura')
        self.assertEqual((r['classe'], r['fica']), ('aula ou evento', False), r)

    def test_sem_player_que_parece_vsl(self):
        r = self.conferir('/duvida')
        self.assertEqual((r['classe'], r['fica']), ('VSL?', True), r)

    def test_nenhum_navegador_fica_aberto(self):
        antes = processos_filhos()
        threads = threading.active_count()
        self.conferir('/visivel')
        self.assertEqual(processos_filhos(), antes, 'o Chromium e o driver do Playwright fecham no fim de cada página')
        self.assertLessEqual(threading.active_count(), threads, 'nenhuma thread fica para trás')


if __name__ == '__main__':
    unittest.main()
