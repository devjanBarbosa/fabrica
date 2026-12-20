"""Serviço de pesquisa do ScaleBrain (Railway), Etapas A e B: as ferramentas do método do DerickAI como servidor MCP por HTTP.

A máquina do Brain abre o servidor "metodo" por HTTP no central (…/api/maquina/mcp/metodo, com o token da máquina). O central confere
a máquina, acha a conta, põe os cabeçalhos abaixo e repassa para cá. Nada chega aqui sem passar pelo central.

POST /mcp      o protocolo MCP por HTTP (o mesmo que o Claude Code usa para os conectores), sem sessão e com resposta em JSON.
               Cabeçalhos: authorization: Bearer <PESQUISA_TOKEN>; x-scalebrain-conta (obrigatório), x-scalebrain-projeto,
               x-scalebrain-execucao (a conversa do método: a execução da trilha) e x-scalebrain-brain.
GET  /saude → {"ok": true, "ferramentas": [...], "chaves": {"APIFY_TOKEN": true, ...}}  (só se a chave existe, nunca o valor)
Etapa B (com o mesmo token e os mesmos cabeçalhos, só pelo central):
GET  /docs        os documentos que as ferramentas salvaram na execução (os campos do documents/<id>.json do DerickAI), sem o texto
GET  /docs/<id>   o texto de um deles ({id, sha256, texto})
POST /leitura     a leitura de um arquivo de skill que o Brain fez com o Read na máquina ({skill_id, caminho, sha256, trechos}), para a
                  guarda da skill (guarda.py)
Correções de 30/11 (o mesmo caminho de volta dos documentos, para a imagem do gerar_imagem chegar à máquina):
GET  /midias          as mídias que as ferramentas guardaram na execução (o documento de mídia: arquivo, sha256, mime, tamanho)
GET  /midia/<arquivo> os bytes de uma delas, com o tipo dela

Os dados de cada conversa ficam em PESQUISA_DADOS/<conta>/<conversa>/ (padrão /data, o volume do serviço).
Chaves no ambiente do serviço: APIFY_TOKEN, SERPAPI_KEY, TRANSCRIPTAPI_API_KEY, OPENROUTER_API_KEY, TYPESAFE_API_KEY e XAI_API_KEY (a
imagem do gerar_imagem, como na origem). A máquina nunca vê chave nenhuma. PESQUISA_CENTRAL_URL é o endereço interno do central, para o
repertório do ScaleBrain (Etapa B).
Ferramentas ao mesmo tempo, no serviço inteiro: PESQUISA_PARALELO (padrão 64; era 16 até 30/11). Cada chamada ocupa uma thread enquanto
roda, e as longas (preparo, transcrição, lote, sinais, quiz) seguram a thread até ~240 s; com várias contas pesquisando juntas, 16
enchiam com 16 chamadas longas e o resto esperava na fila, com o relógio do central correndo. As vagas que limitam o custo e a memória
continuam à parte, cada uma com a sua variável: os preparos (MOTOR_JOBS_SIMULTANEOS, 3), as sessões do navegador
(PESQUISA_NAVEGADOR_SESSOES, 6) e a visibilidade (2). Sem teto de gasto (Derick, 30/11): o uso é registrado no central, por conta e por
ferramenta.
"""
import asyncio
import functools
import hmac
import json
import logging
import os
import threading
from concurrent.futures import ThreadPoolExecutor

import anyio
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import JSONResponse, Response

import contexto
import processos
from local_tools import mcp
# Etapa B: as outras ferramentas do método, cada grupo num arquivo, registradas no mesmo servidor (a ordem importa só para as
# descrições trocadas no fim de cada arquivo, como no fim do local_tools.py da origem).
import ferramentas_base  # noqa: E402,F401  skills, arquivos, documentos, método
import ferramentas_vsl  # noqa: E402,F401  VSL e vídeo (preparar_vsl, transcrição, quadros, dissecação)
import ferramentas_lote  # noqa: E402,F401  lote, escala e orgânico (coletar_anuncios_lote, medir_sinais_campanhas, mineradores)
import ferramentas_repertorio  # noqa: E402,F401  repertório do ScaleBrain, pelo central
import ferramentas_outras  # noqa: E402,F401  gerar_imagem, medir_escrita, vocabulario_do_nicho
# Do ScaleBrain (não do DerickAI): o orgânico do nicho no Instagram, para a trilha Pesquisa de anúncios de VSL (docs/referencia/migracao-anuncios-derickai-v2.md).
import ferramentas_organico  # noqa: E402,F401  buscar_perfis_instagram, ranquear_organico_instagram, inicio_do_video
import ferramentas_anuncios  # noqa: E402,F401  videos_dos_anuncios (um vídeo por criativo, trilha Pesquisa de anúncios de VSL)
# Do ScaleBrain (04/12): a conferência "é VSL?" numa chamada só, pela régua A4/A5 da mineração validada (defeitos D-1 e D-3).
import ferramentas_conferencia  # noqa: E402,F401  conferir_paginas_vsl

TOKEN = os.environ.get('PESQUISA_TOKEN', '')
PARALELO = int(os.environ.get('PESQUISA_PARALELO', '64'))
CHAVES = ('APIFY_TOKEN', 'SERPAPI_KEY', 'TRANSCRIPTAPI_API_KEY', 'OPENROUTER_API_KEY', 'TYPESAFE_API_KEY', 'XAI_API_KEY', 'PESQUISA_CENTRAL_URL')
# Os caminhos que só o central usa (o token do serviço e a conta em cabeçalho).
PROTEGIDOS = ('/mcp', '/docs', '/leitura', '/midias', '/midia')

# Sem sessão (o central e o serviço podem reiniciar sem a máquina perceber) e com a resposta inteira em JSON (o central lê o nome da
# ferramenta no pedido e o custo na resposta). Quem protege o endereço é o token: a conferência de Host do FastMCP é para servidor local.
mcp.settings.stateless_http = True
mcp.settings.json_response = True
mcp.settings.transport_security = TransportSecuritySettings(enable_dns_rebinding_protection=False)
# Uma linha por pedido ("Processing request…") não diz nada no registro do Railway.
logging.getLogger('mcp').setLevel(logging.WARNING)


def _chamada_do_pedido():
    h = mcp.get_context().request_context.request.headers
    return contexto.Chamada(h.get('x-scalebrain-conta', ''), h.get('x-scalebrain-projeto', ''), h.get('x-scalebrain-execucao', ''), h.get('x-scalebrain-brain', ''))


# Correções de 30/11: nenhuma chamada passa de PESQUISA_TETO_RESPOSTA_S (padrão 250 s) sem responder. A borda do Railway fecha o pedido
# da máquina ao central depois de 5 minutos sem nenhum byte, e o central só responde quando o serviço responde. As ferramentas longas já
# respondem antes, cada uma do seu jeito ("rodando" com o "continuar": o preparo, a transcrição, o lote, os sinais, o quiz). Esta é a
# rede para o resto (uma coleta ou uma página que demora além do normal): a ferramenta continua rodando aqui, e a resposta diz para
# chamar de novo com os mesmos parâmetros; a chamada igual (mesma conta, execução, ferramenta e parâmetros) recebe o resultado da que
# já roda, sem rodar nem pagar outra vez. Depois de entregue, a próxima chamada igual roda de novo, como sempre.
TETO_S = float(os.environ.get('PESQUISA_TETO_RESPOSTA_S', '250'))
_EXECUTOR = None
_PENDENTES = {}
_TRAVA_PENDENTES = threading.Lock()
AINDA_RODANDO = ('A ferramenta {nome} ainda está rodando no serviço de pesquisa: passou de {teto} s, e a resposta sai antes do corte '
                 'de 5 minutos do servidor. Nada se perdeu e nada foi cobrado de novo. Chame {nome} de novo com exatamente os mesmos '
                 'parâmetros para receber o resultado desta mesma execução (se ainda não acabou, a resposta volta igual a esta). Não '
                 'troque os parâmetros nem use outra ferramenta para o mesmo pedido enquanto isso.')


def _executor():
    global _EXECUTOR
    if _EXECUTOR is None:
        _EXECUTOR = ThreadPoolExecutor(max_workers=PARALELO, thread_name_prefix='ferramenta')
    return _EXECUTOR


def _na_thread(fn, nome, devolve_dict):
    """As ferramentas do DerickAI são síncronas (rede, disco). Cada uma roda numa thread (até PARALELO ao mesmo tempo), com a conta e
    a conversa de quem chamou, para uma coleta lenta de uma conta não parar as outras."""
    @functools.wraps(fn)
    async def rodar(**kwargs):
        chamada = _chamada_do_pedido()

        def dentro():
            marca = contexto.definir(chamada)
            try:
                return fn(**kwargs)
            finally:
                contexto.voltar(marca)
        chave = (chamada.conta, chamada.execucao, nome, json.dumps(kwargs, sort_keys=True, ensure_ascii=False, default=str))
        with _TRAVA_PENDENTES:
            fut = _PENDENTES.get(chave) or _executor().submit(dentro)
        try:
            resultado = await asyncio.wait_for(asyncio.shield(asyncio.wrap_future(fut)), TETO_S)
        except asyncio.TimeoutError:
            with _TRAVA_PENDENTES:
                _PENDENTES[chave] = fut
            aviso = AINDA_RODANDO.format(nome=nome, teto=int(TETO_S))
            if not devolve_dict:
                raise ValueError(aviso) from None
            return {'estado': 'rodando', 'ferramenta': nome, 'continuar': aviso}
        finally:
            if fut.done():
                with _TRAVA_PENDENTES:
                    if _PENDENTES.get(chave) is fut:
                        _PENDENTES.pop(chave)
        return resultado
    return rodar


for _ferramenta in mcp._tool_manager.list_tools():
    _ferramenta.fn = _na_thread(_ferramenta.fn, _ferramenta.name, getattr(_ferramenta.fn, '__annotations__', {}).get('return') is dict)
    _ferramenta.is_async = True


def _chamada_dos_cabecalhos(h):
    return contexto.Chamada(h.get('x-scalebrain-conta', ''), h.get('x-scalebrain-projeto', ''), h.get('x-scalebrain-execucao', ''), h.get('x-scalebrain-brain', ''))


async def _na_conversa(request, fn):
    """Roda fn na thread, com a conta e a conversa do pedido (o Porteiro já conferiu o token e o formato)."""
    chamada = _chamada_dos_cabecalhos(request.headers)
    if not chamada.execucao:
        return JSONResponse({'erro': 'Execução não informada.'}, status_code=400)

    def dentro():
        marca = contexto.definir(chamada)
        try:
            return fn()
        finally:
            contexto.voltar(marca)
    try:
        return JSONResponse(await anyio.to_thread.run_sync(dentro))
    except LookupError as e:
        return JSONResponse({'erro': str(e)}, status_code=404)
    except ValueError as e:
        return JSONResponse({'erro': str(e)}, status_code=400)


def _documentos():
    """Os documentos desta execução, como o central os lia do DerickAI na máquina (documents/<id>.json, sem os de mídia)."""
    from core import all_items, scope
    cid = scope()[0]
    return {'documentos': sorted((d for d in all_items('documents') if d.get('conversa_id') == cid and not d.get('media_only')),
                                 key=lambda d: d.get('atualizado_em', ''))}


def _documento(doc_id):
    from core import doc_text, get, scope
    if not contexto.ID_OK.match(doc_id or ''):
        raise LookupError('Documento não encontrado.')
    d = get('documents', doc_id)
    if not d or d.get('conversa_id') != scope()[0] or d.get('media_only'):
        raise LookupError('Documento não encontrado.')
    return {'id': d['id'], 'sha256': d.get('sha256'), 'version': d.get('version'), 'texto': doc_text(d)}


_ARQUIVO_DE_MIDIA = __import__('re').compile(r'^[A-Za-z0-9][A-Za-z0-9._-]{0,159}$')


def _midias():
    """As mídias desta execução (os documentos de mídia que o gerar_imagem e as outras ferramentas gravam, media_only)."""
    from core import all_items, scope
    cid = scope()[0]
    return {'midias': sorted(({k: d.get(k) for k in ('id', 'arquivo', 'sha256', 'mime', 'media_bytes', 'tipo', 'media_url', 'atualizado_em')}
                              for d in all_items('documents') if d.get('conversa_id') == cid and d.get('media_only')),
                             key=lambda d: d.get('atualizado_em') or '')}


def _midia(arquivo):
    """O arquivo de uma mídia desta execução: só o que tem documento de mídia nesta conversa, na pasta de mídia dela."""
    from core import all_items, dados, scope
    if not _ARQUIVO_DE_MIDIA.match(arquivo or '') or '..' in arquivo:
        raise LookupError('Mídia não encontrada.')
    cid = scope()[0]
    d = next((d for d in all_items('documents') if d.get('conversa_id') == cid and d.get('media_only') and d.get('arquivo') == arquivo), None)
    p = (dados() / 'media' / arquivo).resolve()
    if not d or not p.is_file() or p.parent != (dados() / 'media').resolve():
        raise LookupError('Mídia não encontrada.')
    return p.read_bytes(), d.get('mime') or 'application/octet-stream'


@mcp.custom_route('/midias', methods=['GET'])
async def midias(request):
    return await _na_conversa(request, _midias)


@mcp.custom_route('/midia/{arquivo}', methods=['GET'])
async def midia(request):
    chamada = _chamada_dos_cabecalhos(request.headers)
    if not chamada.execucao:
        return JSONResponse({'erro': 'Execução não informada.'}, status_code=400)

    def dentro():
        marca = contexto.definir(chamada)
        try:
            return _midia(request.path_params.get('arquivo', ''))
        finally:
            contexto.voltar(marca)
    try:
        corpo, tipo = await anyio.to_thread.run_sync(dentro)
    except LookupError as e:
        return JSONResponse({'erro': str(e)}, status_code=404)
    return Response(corpo, media_type=tipo, headers={'cache-control': 'no-store'})


@mcp.custom_route('/docs', methods=['GET'])
async def docs(request):
    return await _na_conversa(request, _documentos)


@mcp.custom_route('/docs/{doc_id}', methods=['GET'])
async def doc(request):
    return await _na_conversa(request, lambda: _documento(request.path_params.get('doc_id', '')))


@mcp.custom_route('/leitura', methods=['POST'])
async def leitura(request):
    try:
        b = await request.json()
    except ValueError:
        b = None
    if not isinstance(b, dict):
        return JSONResponse({'erro': 'Envie {skill_id, caminho, sha256, trechos}.'}, status_code=400)
    from guarda import leitura_da_maquina
    return await _na_conversa(request, lambda: leitura_da_maquina(str(b.get('skill_id', '')), str(b.get('caminho', '')), str(b.get('sha256', '')), b.get('trechos')))


def _faxina_agora():
    """Fecha já os navegadores parados (sem sessão e sem chamada), sem esperar o ocioso: o vigia chama perto do teto."""
    from navegador import NAVEGADORES
    return NAVEGADORES.faxina(ocioso=0)


VIGIA = processos.Vigia(_faxina_agora)


@mcp.custom_route('/saude', methods=['GET'])
async def saude(_request):
    # Correções de 04/12 (A1): a saúde mostra os processos do container (o teto, os zumbis, o Chromium vivo e o PID 1) e responde 503
    # perto do teto de processos, quando as ferramentas começam a falhar com "can't start new thread" (processos.py).
    proc = processos.estado()
    ok = proc['ok']
    return JSONResponse({'ok': ok, 'ferramentas': sorted(t.name for t in mcp._tool_manager.list_tools()),
                         'chaves': {k: bool(os.environ.get(k)) for k in CHAVES}, 'processos': proc},
                        status_code=200 if ok else 503)


class Porteiro:
    """Só o central entra em /mcp: o token do serviço e a conta em cabeçalho."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] == 'http' and any(scope['path'] == p or scope['path'].startswith(p + '/') for p in PROTEGIDOS):
            h = {k.decode('latin-1').lower(): v.decode('latin-1') for k, v in scope.get('headers', [])}
            if not TOKEN or not hmac.compare_digest(h.get('authorization', ''), f'Bearer {TOKEN}'):
                return await self._json(send, 401, {'erro': 'sem autorização'})
            try:
                _chamada_dos_cabecalhos(h)
            except ValueError as e:
                return await self._json(send, 400, {'erro': str(e)})
        await self.app(scope, receive, send)

    @staticmethod
    async def _json(send, codigo, dados):
        corpo = json.dumps(dados, ensure_ascii=False).encode()
        await send({'type': 'http.response.start', 'status': codigo, 'headers': [(b'content-type', b'application/json'), (b'content-length', str(len(corpo)).encode())]})
        await send({'type': 'http.response.body', 'body': corpo})


def criar_app():
    return Porteiro(mcp.streamable_http_app())


app = criar_app()

if __name__ == '__main__':
    import uvicorn
    porta = int(os.environ.get('PORT', '8080'))
    contexto.raiz().mkdir(parents=True, exist_ok=True)
    print(f'serviço de pesquisa na porta {porta}, {len(mcp._tool_manager.list_tools())} ferramentas, paralelo {PARALELO}', flush=True)
    vigia = VIGIA.iniciar()
    inicio = processos.estado()
    if inicio['pids'] is not None or inicio['pid1'] is not None:
        print(f"processos: PID 1 = {inicio['pid1']}, {inicio['pids']} de {inicio['pids_max']}; vigia {'ligado' if vigia else 'desligado'}"
              + ''.join(f'; AVISO: {a}' for a in inicio['avisos']), flush=True)
    uvicorn.run(app, host='0.0.0.0', port=porta, log_level='warning')
