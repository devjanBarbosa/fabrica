"""O apoio dos testes do serviço de pesquisa (Etapas A e B): os serviços pagos de mentira e o serviço rodando de verdade.

A Apify, a SerpAPI, a TranscriptAPI, a OpenRouter e as páginas de funil são servidores de mentira neste processo
(PESQUISA_SERVICO_<NOME>_BASE). O serviço roda de verdade (uvicorn, MCP por HTTP) e é chamado pelo cliente MCP oficial, como o Claude
Code chama um servidor HTTP. Cada arquivo de teste importa daqui; o servidor sobe uma vez só.

Outras rotas de mentira (de uma ferramenta nova): ROTAS_GET / ROTAS_POST, {prefixo do caminho: função(caminho, parâmetros, corpo)}
que devolve (dados, código, tipo) ou None para seguir adiante.
"""
import asyncio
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
from urllib.parse import parse_qs, urlsplit

AQUI = Path(__file__).resolve().parent
SERVICO = AQUI.parent
FABRICA_SKILLS = SERVICO.parent.parent / 'skills'
sys.path.insert(0, str(SERVICO))
sys.path.insert(0, str(AQUI))

TOKEN = 'token-do-servico-de-teste'
CONTA = '0a1b2c3d4e'
OUTRA = 'outra-conta'
EXECUCAO = 'run-teste-1'
ACCT = '0a1b2c3d-1111-2222-3333-444455556666'
PLAYER = 'a' * 24
VIDEO = 'b' * 24


def _porta():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


# ---------------------------------------------------------------- os serviços de mentira
PEDIDOS = []          # (caminho, parâmetros, autorização) de cada chamada paga recebida
ROTAS_GET = {}
ROTAS_POST = {}
ANUNCIOS = [{'ad_archive_id': str(10_000 + i), 'page_id': str(i % 40), 'page_name': f'Anunciante {i % 40}', 'is_active': True,
             'snapshot': {'videos': [{'video_hd_url': 'https://video.test/v.mp4'}], 'link_url': f'https://oferta{i % 30}.com.br/vsl?utm_source=fb&i={i}'}}
            for i in range(300)]
PAGINA = (f'<html><body><h1>Oferta secreta</h1><p>Texto da página.</p>'
          f'<script src="https://scripts.converteai.net/{ACCT}/players/{PLAYER}/player.js"></script>'
          f'<a href="/checkout">Comprar agora</a></body></html>')
SCRIPT = ('var s={config: {id:"' + PLAYER + '", video: {id: "' + VIDEO + '"}, headlines: {active: true, items: [{text: "Título A"}]}}};'
          'var x={video: {id: "' + VIDEO + '"}};')
MESTRA = '#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=1\n720/main.m3u8\n'
VARIANTE = '#EXTM3U\n#EXTINF:600.0,\na.ts\n#EXTINF:600.0,\nb.ts\n#EXTINF:334.5,\nc.ts\n#EXT-X-ENDLIST\n'


class Falso(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, dados, codigo=200, tipo='application/json'):
        corpo = (dados if isinstance(dados, str) else json.dumps(dados)).encode()
        self.send_response(codigo); self.send_header('content-type', tipo); self.send_header('content-length', str(len(corpo))); self.end_headers()
        self.wfile.write(corpo)

    def do_POST(self):
        n = int(self.headers.get('content-length') or 0); bruto = self.rfile.read(n) or b'{}'
        try:
            corpo = json.loads(bruto)
        except ValueError:
            corpo = bruto
        u = urlsplit(self.path); PEDIDOS.append((u.path, parse_qs(u.query), self.headers.get('authorization'), corpo))
        for prefixo, fn in ROTAS_POST.items():
            if u.path.startswith(prefixo):
                r = fn(u.path, parse_qs(u.query), corpo)
                if r is not None:
                    return self._json(*r)
        if u.path.endswith('/runs'):
            return self._json({'data': {'id': 'RUNTRAFEGO1' if 'similarweb' in u.path else 'RUNMETA1', 'status': 'RUNNING'}})
        if u.path.endswith('/run-sync-get-dataset-items'):
            return self._json(ANUNCIOS[:int(parse_qs(u.query).get('maxItems', ['12'])[0])])
        self._json({'erro': 'não encontrado'}, 404)

    def do_GET(self):
        u = urlsplit(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        p = u.path
        # As páginas "públicas" (o fetcher dos testes manda https://host/caminho para /pub/host/caminho).
        if p.startswith('/pub/'):
            resto = p[len('/pub/'):]
            if resto.startswith('funil.test/pagina'):
                return self._json(PAGINA, tipo='text/html')
            if resto.startswith('scripts.converteai.net/'):
                return self._json(SCRIPT, tipo='application/javascript')
            if resto.endswith(f'{VIDEO}/main.m3u8'):
                return self._json(MESTRA, tipo='application/vnd.apple.mpegurl')
            if resto.endswith(f'{VIDEO}/720/main.m3u8'):
                return self._json(VARIANTE, tipo='application/vnd.apple.mpegurl')
            return self._json('não', 404, 'text/plain')
        PEDIDOS.append((p, q, self.headers.get('authorization'), None))  # q: um valor por parâmetro
        for prefixo, fn in ROTAS_GET.items():
            if p.startswith(prefixo):
                r = fn(p, q, None)
                if r is not None:
                    return self._json(*r)
        if p == '/search.json':
            motor = q.get('engine')
            if motor == 'google' and 'reclameaqui' in q.get('q', ''):
                return self._json({'search_metadata': {'status': 'Success'}, 'organic_results': [
                    {'title': 'WeDrop - Não recebi o produto', 'link': 'https://www.reclameaqui.com.br/wedrop/nao-recebi-o-produto_AbC123xYz/', 'snippet': 'Comprei o WeDrop em março…', 'date': '12 de mar. de 2026'},
                    {'title': 'WeDrop - Reclame Aqui', 'link': 'https://www.reclameaqui.com.br/empresa/wedrop/', 'snippet': 'Reputação da empresa'},
                    {'title': 'Lista', 'link': 'https://www.reclameaqui.com.br/empresa/wedrop/lista-reclamacoes/', 'snippet': '…'},
                    {'title': 'Outro site', 'link': 'https://www.outro.com.br/wedrop', 'snippet': '…'}],
                    'serpapi_pagination': {'next': 'https://serpapi.com/search.json?start=10'}})
            if motor == 'google':
                return self._json({'search_metadata': {'status': 'Success'}, 'organic_results': [{'position': 1, 'title': 'Resultado', 'link': 'https://site.test/a', 'snippet': 'trecho'}]})
            if motor == 'google_news':
                return self._json({'news_results': [{'title': 'Notícia', 'link': 'https://news.test/1', 'date': 'há 2 dias'}]})
            if motor == 'google_trends':
                meta = {'search_metadata': {'id': 'x', 'status': 'Success', 'created_at': 'hoje', 'google_trends_url': 'https://trends.test'},
                        'search_parameters': {'engine': 'google_trends', 'q': q.get('q'), 'api_key': q.get('api_key')}}
                serie = [{'date': f'2026-{m:02d}-01', 'timestamp': str(int(time.mktime((2026, m, 1, 0, 0, 0, 0, 0, 0)))), 'values': [{'query': q.get('q'), 'extracted_value': v}]}
                         for m, v in zip(range(1, 12), [10, 11, 9, 10, 12, 10, 11, 10, 9, 60, 70])]
                return self._json({**meta, 'interest_over_time': {'timeline_data': serie}})
            if motor == 'google_trends_trending_now':
                return self._json({'search_metadata': {'status': 'Success'}, 'trending_searches': [{'query': f'termo {i}', 'search_volume': 1000 - i} for i in range(60)]})
            return self._json({'error': 'engine desconhecido'}, 400)
        if p == '/v2/actor-runs/RUNMETA1':
            return self._json({'data': {'status': 'SUCCEEDED', 'defaultDatasetId': 'DSMETA'}})
        if p == '/v2/actor-runs/RUNTRAFEGO1':
            return self._json({'data': {'status': 'SUCCEEDED', 'defaultDatasetId': 'DSTRAFEGO'}})
        if p == '/v2/datasets/DSMETA':
            return self._json({'data': {'itemCount': len(ANUNCIOS)}})
        if p == '/v2/datasets/DSMETA/items':
            i = int(q.get('offset', 0)); n = int(q.get('limit', 20)); return self._json(ANUNCIOS[i:i + n])
        if p == '/v2/datasets/DSTRAFEGO':
            return self._json({'data': {'itemCount': 1}})
        if p == '/v2/datasets/DSTRAFEGO/items':
            return self._json([{'name': 'oferta1.com.br', 'totalVisits': 123456, 'snapshotDate': '2026-10-01', 'topCountries': [{'countryAlpha2Code': 'BR', 'visitsShare': 0.9}], 'trafficSources': [{'source': 'Paid Social', 'percentage': 0.7}]}])
        if p == '/api/v2/youtube/info':
            return self._json({'video_id': q.get('video_url'), 'title': 'Vídeo', 'languages': ['pt']})
        if p == '/api/v2/youtube/transcript':
            return self._json({'language': 'pt', 'transcript': [{'start': 0.0, 'duration': 2.5, 'text': 'Olá, tudo bem?'}, {'start': 2.5, 'duration': 3.0, 'text': 'Hoje eu vou mostrar.'}]})
        self._json({'erro': 'não encontrado'}, 404)


FALSO = ThreadingHTTPServer(('127.0.0.1', 0), Falso)
threading.Thread(target=FALSO.serve_forever, daemon=True).start()
BASE_FALSA = f'http://127.0.0.1:{FALSO.server_address[1]}'

DADOS = tempfile.mkdtemp(prefix='pesquisa-teste-')
# As skills do método, montadas como no Dockerfile (skills_do_servico.py), numa pasta temporária.
SKILLS_RAIZ = tempfile.mkdtemp(prefix='pesquisa-skills-')
sys.path.insert(0, str(SERVICO))
import skills_do_servico  # noqa: E402
skills_do_servico.montar(FABRICA_SKILLS, SKILLS_RAIZ)
os.environ.update({'PESQUISA_SKILLS_RAIZ': SKILLS_RAIZ, 'OPENROUTER_API_KEY': 'chave-openrouter-do-servico', 'PESQUISA_SERVICO_OPENROUTER_BASE': BASE_FALSA,'PESQUISA_TOKEN': TOKEN, 'PESQUISA_DADOS': DADOS, 'SERPAPI_KEY': 'chave-serp-do-servico', 'APIFY_TOKEN': 'chave-apify-do-servico',
                   'TRANSCRIPTAPI_API_KEY': 'chave-transcript-do-servico', 'PESQUISA_SERVICO_SERPAPI_BASE': BASE_FALSA,
                   'PESQUISA_SERVICO_APIFY_BASE': BASE_FALSA, 'PESQUISA_SERVICO_TRANSCRIPTAPI_BASE': BASE_FALSA})

import httpx  # noqa: E402
import uvicorn  # noqa: E402
import servidor  # noqa: E402
import research_inspection  # noqa: E402
import media_extract  # noqa: E402
from connectors.runtime_modules import research_inspection as research_inspection_pacote  # noqa: E402

FetcherDeVerdade = research_inspection.PublicFetcher


class FetcherDeTeste(FetcherDeVerdade):
    """O mesmo fetcher, com os limites dele, mas que lê https://<host>/<caminho> do servidor de mentira (a trava de rede privada fica
    no teste dela, abaixo)."""
    def get(self, url, headers=None):
        self.count += 1
        p = urlsplit(url)
        r = httpx.get(f'{BASE_FALSA}/pub/{p.hostname}{p.path}', timeout=10)
        r.raise_for_status(); self.bytes += len(r.content)
        return r.text, url


PORTA = _porta()
URL = f'http://127.0.0.1:{PORTA}'
_uv = uvicorn.Server(uvicorn.Config(servidor.app, host='127.0.0.1', port=PORTA, log_level='warning'))
threading.Thread(target=_uv.run, daemon=True).start()
for _ in range(100):
    if _uv.started:
        break
    time.sleep(0.05)


def cabecalhos(conta=CONTA, execucao=EXECUCAO, token=TOKEN):
    h = {'authorization': f'Bearer {token}', 'x-scalebrain-conta': conta, 'x-scalebrain-projeto': 'proj-1', 'x-scalebrain-brain': 'pesquisador'}
    if execucao:
        h['x-scalebrain-execucao'] = execucao
    return h


async def _sessao(fn, **kw):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamablehttp_client
    async with streamablehttp_client(f'{URL}/mcp', headers=cabecalhos(**kw)) as (ler, escrever, _):
        async with ClientSession(ler, escrever) as s:
            await s.initialize()
            return await fn(s)


def chamar(nome, args=None, **kw):
    """Chama a ferramenta pelo cliente MCP e devolve (é_erro, resultado em dicionário ou texto)."""
    async def fn(s):
        r = await s.call_tool(nome, args or {})
        texto = r.content[0].text if r.content else ''
        try:
            return r.isError, json.loads(texto)
        except ValueError:
            return r.isError, texto
    return asyncio.run(_sessao(fn, **kw))


def listar():
    async def fn(s):
        return (await s.list_tools()).tools
    return asyncio.run(_sessao(fn))


def ok(test, nome, args=None, **kw):
    erro, r = chamar(nome, args, **kw)
    test.assertFalse(erro, f'{nome} deu erro: {r}')
    return r


