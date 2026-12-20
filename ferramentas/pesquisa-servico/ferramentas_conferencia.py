"""A conferência "esta página de destino é VSL?" numa chamada só: ferramenta do ScaleBrain (não vem do DerickAI), para a etapa das
fontes da trilha Pesquisa de anúncios de VSL (skill fabrica/skills/anuncios-vsl-fontes).

Por que existe (defeitos D-1 e D-3 da execução de 04/12, no laboratório: Desenvolvimento/garybot/materiais/defeitos-execucao-2026-12-04.md):
a régua validada pede, por página, o player e a configuração (inventariar_variantes_vsl), a duração (medir_duracao_playlist) e, quando
o player não aparece ou o tipo não está claro, a página aberta no navegador (abrir_pagina_pesquisa, ver_captura_pesquisa,
verificar_visibilidade_vsl). Eram cinco ferramentas por página, e o Brain decidiu com um script próprio. Derick (04/12): uma ferramenta
própria do ScaleBrain, com o código e as regras que funcionaram, sem entupir o contexto e sem o navegador da máquina do usuário.

O que ela usa do que já funcionava (sem mudar nenhum desses arquivos):
- research_inspection (DerickAI 2.0.1): PublicFetcher (só endereço público, limite de bytes e de tempo), LiteralParser e hls_duration
  (soma dos EXTINF com ENDLIST, sem baixar segmento; playlist mestra resolve a 1ª variante);
- visual_probe (DerickAI 2.0.1): DOM_PROBE (os botões de compra e os players, com a visibilidade de verdade, inclusive no shadow DOM),
  public_url e a mesma regra do estado da compra (compra_visivel, compra_oculta, compra_nao_localizada, inconclusivo);
- navegador.py (serviço, Etapa C): o Chromium do serviço (o canal e os argumentos) e as vagas da visibilidade, somadas com a
  verificar_visibilidade_vsl no serviço inteiro.

O que ela acrescenta, porque a execução de 04/12 mostrou que faltava:
- o cabeçalho de navegador na leitura da página (com só "Mozilla/5.0", a Kênia respondeu 406 e o Dailton, 403);
- a configuração do player v4 do VTurb (o script traz template com crase, que o LiteralParser recusava: 0 players no FCC, no Rafael
  Bem e no Cresça). O leitor tolerante aceita a crase e pula o que não é literal; o que ele não entende vira vazio, nunca valor;
- os players que só aparecem depois do JavaScript (página em Next.js, como a do Venda Todo Santo Dia): o script do player é lido do
  DOM renderizado e medido do mesmo jeito;
- o vídeo do Cloudflare Stream (iframe): a playlist HLS pública dele, somada do mesmo jeito.

A régua, em código, é a da Etapa A da mineração validada (fabrica/skills/encontrar-qualificar-campanhas, references/
metodo-mineracao-e-escala.md, A4 e A5, e references/pesquisa-operacional.md, "Elegibilidade verificável"). Nada dela muda aqui.

Recursos (D-2, o serviço esgotou o teto de processos em 04/12): um Chromium por página, aberto e fechado na mesma página (o
`async with` do Playwright e o `browser.close()` no finally), dentro das vagas da visibilidade (PESQUISA_NAVEGADOR_VISIBILIDADE, 2) e
com teto de tempo por página. Nenhuma sessão fica aberta depois da chamada.
"""
import asyncio
import contextvars
import math
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from core import dados, safe_part, uid
from local_tools import mcp, logged, _cid
from research_inspection import LiteralParser, PublicFetcher, hls_duration
import navegador
from connectors import visual_probe

# ---------------------------------------------------------------- a régua (A4 e A5; nada aqui muda a régua)
LONGA_S = 900            # 900 s ou mais = VSL longa; menos = mini-VSL
PREVIA_S = 30            # vídeo protegido: a playlist entrega só a prévia; menos de 30 s não conta
MAX_URLS = 30
PARALELO = 4             # páginas lidas ao mesmo tempo (o navegador continua nas vagas da visibilidade)
ESPERA_VAGA_S = 120      # quanto uma página espera por uma vaga do navegador
TETO_NAVEGADOR_S = 70    # o teto de uma página no navegador (abrir, esperar o player, rolar, capturar)
ALTURA_CAPTURA = 7200    # a mesma do visual_probe: acima disso, a captura é só do topo

CABECALHOS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
}

CLASSES_QUE_FICAM = ('VSL longa', 'mini-VSL', 'VSL?')

# Os tipos que saem (A5: quiz, captura, aula ou evento, loja, app). Só decidem sem vídeo de venda na página (A5, item 4; Derick,
# 04/12: a Thaize Tavares, "Aula Gratuita Fechamento" com o vídeo de 3416 s, é VSL longa). Lidos da URL, do título e do h1, nunca do
# corpo do texto (VSL fala "aula" e "evento" no meio da copy).
AULA = re.compile(r'\baul[aã]o\b|\baulas?\b|masterclass|webin[aá]rio|webinar|workshop|\bevento\b|\bao[ -]vivo\b|\bimers[aã]o\b', re.I)
LOJA_URL = re.compile(r'/(?:produto|produtos|product|products|collections|loja|shop|cart|carrinho)(?:/|$)', re.I)
LOJA_TEXTO = re.compile(r'adicionar ao carrinho|add to cart|comprar agora e receba em casa', re.I)
# "Frete grátis" só diz loja sem vídeo: a VSL de produto físico costuma ter a faixa de frete grátis no topo (revisão de 04/12).
FRETE = re.compile(r'frete gr[aá]tis', re.I)
APP_HOST = re.compile(r'(?:^|\.)(?:apps\.apple\.com|play\.google\.com|itunes\.apple\.com)$', re.I)
QUIZ_URL = re.compile(r'quiz|/q/', re.I)

# Página centrada no vídeo (pesquisa-operacional: "Página de artigo/loja não vira VSL pela presença de um vídeo"). Uma página de
# vendas longa, com a oferta escrita, tem muito texto visível desde o início; a VSL tem headline, o player e, no máximo, comentários.
TEXTO_PAGINA_LONGA = 6000      # caracteres visíveis na página inteira, antes da liberação do botão
TELAS_PAGINA_LONGA = 6         # altura da página em telas (900 px)

PLAYER_SCRIPT = re.compile(r'(?:https:)?//scripts\.(?:converteai\.net|vturb\.[a-z.]+)/[0-9a-f-]{20,}/(?:players|ab-test)/[0-9a-f]{24}/(?:v\d+/)?player\.js', re.I)
CLOUDFLARE = re.compile(r'https://(customer-[a-z0-9]+\.cloudflarestream\.com)/([0-9a-f]{32})/', re.I)


# ---------------------------------------------------------------- a configuração do player
class LeitorTolerante(LiteralParser):
    """O LiteralParser da origem, que também aceita template com crase (sem ${}) e pula o valor que não é literal (uma função, uma
    variável), devolvendo vazio. Não executa nada: só lê texto."""

    def _template(self):
        self.i += 1
        ini = self.i
        while self.i < len(self.s):
            c = self.s[self.i]
            if c == '\\':
                self.i += 2
                continue
            if c == '`':
                t = self.s[ini:self.i]
                self.i += 1
                return None if '${' in t else t
            self.i += 1
        raise ValueError('Template incompleto')

    def _pular(self):
        prof, ini = 0, self.i
        while self.i < len(self.s):
            c = self.s[self.i]
            if c in '"\'':
                self.string()
                continue
            if c == '`':
                self._template()
                continue
            if c in '([{':
                prof += 1
            elif c in ')]}':
                if prof == 0:
                    break
                prof -= 1
            elif c == ',' and prof == 0:
                break
            self.i += 1
            if self.i - ini > 20000:
                raise ValueError('Expressão longa demais')
        if self.i == ini:
            raise ValueError('Expressão vazia')
        return None

    def value(self, depth=0):
        self.ws()
        if self.i < len(self.s) and self.s[self.i] == '`':
            return self._template()
        ini = self.i
        try:
            return super().value(depth)
        except ValueError:
            if self.s[ini] in '{[':
                raise
            self.i = ini
            return self._pular()


def configuracoes(script):
    """As configurações do player num script: primeiro o leitor da origem (player_configs); se ele recusa, o tolerante."""
    achadas, coberto = [], -1
    for m in re.finditer(r'\bconfig\s*:\s*(?=\{)', script):
        if m.start() < coberto:
            continue
        for leitor in (LiteralParser, LeitorTolerante):
            try:
                p = leitor(script[m.end():])
                v = p.value()
            except (ValueError, IndexError):
                continue
            if isinstance(v, dict) and ('children' in v or 'video' in v or 'config' in v):
                achadas.append(v)
                coberto = m.end() + p.i
            break
    return achadas


def players_v1(script, fonte):
    """O player antigo do VTurb (version "v1": `var vTurbOriginalPlayer={…}`, sem `config:`), que a origem também não lia: o vídeo
    em `video_id`, a conta em `org_id` e os botões em `options.callAction`."""
    saida = []
    for m in re.finditer(r'vTurb(?:Original|Alternative)Player\s*=\s*(?=\{)', script):
        try:
            v = LeitorTolerante(script[m.end():]).value()
        except (ValueError, IndexError):
            continue
        if not isinstance(v, dict) or not v.get('video_id'):
            continue
        op = v.get('options') if isinstance(v.get('options'), dict) else {}
        botoes = [{'onde': 'callAction', 'inicio_s': _inicio_do_botao(it), 'texto': str(it.get('btnText') or it.get('text') or '')[:120]}
                  for it in (op.get('callAction') or []) if isinstance(it, dict) and _inicio_do_botao(it) is not None]
        conta, vid = str(v.get('org_id') or ''), str(v['video_id'])
        saida.append({'player_id': str(v.get('id') or ''), 'video_id': vid, 'conta_vturb': conta, 'fonte': fonte, 'caminho_config': 'v1',
                      'pitch_s': _num(op.get('pitch_time') or v.get('pitchTime')), 'protegido': op.get('secure') is True, 'botoes': botoes,
                      'headline_imagens': [], 'playlist': f'https://cdn.converteai.net/{conta}/{vid}/main.m3u8' if conta else ''})
    return saida


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) and f >= 0 else None


def _inicio_do_botao(item):
    if not isinstance(item, dict) or item.get('active') is False:
        return None
    for chave in ('range', 'time', 'timing'):
        r = item.get(chave)
        if isinstance(r, dict) and _num(r.get('start')) is not None:
            return _num(r.get('start'))
    for chave in ('start', 'startTime', 'time', 'showAt', 'delay'):
        if not isinstance(item.get(chave), bool) and _num(item.get(chave)) is not None:
            return _num(item.get(chave))
    return None


def _nos(x, caminho='', id_de_cima=''):
    """Os dicionários da configuração, com o id do player mais próximo acima (no v4, o id fica no nó de fora: {id, step, config})."""
    if isinstance(x, dict):
        yield caminho, x, id_de_cima
        meu = str(x.get('id') or '') if re.fullmatch(r'[0-9a-f]{24}', str(x.get('id') or '')) else id_de_cima
        for k, v in x.items():
            yield from _nos(v, caminho + '/' + k, meu)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _nos(v, caminho + '/' + str(i), id_de_cima)


def players_da_config(config, fonte):
    """Cada player (nó com `video.id`) da configuração: o vídeo, o pitchTime, o vídeo protegido, os botões com o início e a headline.
    Os botões são os de callActions, delayCTAs, outsideCTAs e insideCTAs (A4)."""
    conta = urlsplit(fonte if fonte.startswith('http') else 'https:' + fonte).path.split('/')[1] if fonte else ''
    saida = []
    for caminho, no, id_de_cima in _nos(config):
        if not isinstance(no.get('video'), dict) or not no['video'].get('id'):
            continue
        botoes = []
        for chave in ('callActions', 'delayCTAs', 'outsideCTAs', 'insideCTAs'):
            sec = no.get(chave)
            itens = sec.get('items') if isinstance(sec, dict) else sec if isinstance(sec, list) else []
            if isinstance(sec, dict) and sec.get('active') is False:
                continue
            for it in itens or []:
                ini = _inicio_do_botao(it)
                if ini is not None:
                    botoes.append({'onde': chave, 'inicio_s': ini, 'texto': str(it.get('content') or it.get('text') or '')[:120]})
        heads = []
        for it in ((no.get('headlines') or {}).get('items') or []) if isinstance(no.get('headlines'), dict) else []:
            if isinstance(it, dict):
                heads += [u for u in (it.get('urlDesktop'), it.get('urlMobile')) if isinstance(u, str) and u.startswith('http')]
        vid = str(no['video']['id'])
        saida.append({'player_id': str(no.get('id') or id_de_cima or ''), 'video_id': vid, 'conta_vturb': conta, 'fonte': fonte, 'caminho_config': caminho,
                      'pitch_s': _num(no.get('pitchTime')), 'protegido': no.get('secure') is True, 'botoes': botoes,
                      'headline_imagens': list(dict.fromkeys(heads))[:2],
                      'playlist': f'https://cdn.converteai.net/{conta}/{vid}/main.m3u8' if conta else ''})
    return saida


# ---------------------------------------------------------------- a leitura sem navegador
def _buscar(fetcher, url):
    return fetcher.get(url, headers=CABECALHOS)


def _scripts_do_player(texto, base):
    texto = texto.replace('\\/', '/')
    return list(dict.fromkeys(urljoin(base, s if not s.startswith('//') else 'https:' + s) for s in PLAYER_SCRIPT.findall(texto)))


def _medir(fetcher, url):
    try:
        return hls_duration(url, lambda u: _buscar(fetcher, u))
    except Exception as e:
        return {'estado': 'pendente', 'erro': str(e)[:180], 'fonte': url}


def ler_players(fetcher, scripts, iframes=()):
    """Os players dos scripts (VTurb/Converteai) e dos iframes do Cloudflare Stream, com a duração medida de cada vídeo."""
    players, falhas = [], []
    for src in scripts:
        try:
            s, _ = _buscar(fetcher, src)
            achados = [p for c in configuracoes(s) for p in players_da_config(c, src)] or players_v1(s, src)
            if not achados:
                falhas.append({'fonte': src, 'erro': 'configuração do player não reconhecida'})
            players += achados
        except Exception as e:
            falhas.append({'fonte': src, 'erro': str(e)[:180]})
    vistos = set()
    for p in players:
        if p['video_id'] in vistos:
            p['repetido'] = True
            continue
        vistos.add(p['video_id'])
        p['medida'] = _medir(fetcher, p['playlist']) if p['playlist'] else {'estado': 'pendente', 'erro': 'sem conta do player'}
    for src in iframes:
        m = CLOUDFLARE.search(src or '')
        if m and m.group(2) not in vistos:
            vistos.add(m.group(2))
            url = f'https://{m.group(1)}/{m.group(2)}/manifest/video.m3u8'
            players.append({'player_id': '', 'video_id': m.group(2), 'fornecedor': 'cloudflare_stream', 'fonte': src, 'pitch_s': None,
                            'protegido': False, 'botoes': [], 'headline_imagens': [], 'playlist': url, 'medida': _medir(fetcher, url)})
    return [p for p in players if not p.get('repetido')], falhas


def leitura_estatica(url):
    """O HTML da página e os players que ele já traz (o caminho da inventariar_variantes_vsl, com o cabeçalho de navegador)."""
    f = PublicFetcher()
    try:
        html, final = _buscar(f, url)
    except Exception as e:
        return {'erro': type(e).__name__ + ': ' + str(e)[:180], 'players': [], 'falhas': [], 'scripts': []}
    scripts = _scripts_do_player(html, final)
    iframes = re.findall(r'<iframe[^>]+src="([^"]+)"', html, re.I)
    players, falhas = ler_players(f, scripts, iframes)
    titulo = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    return {'url_final': final, 'scripts': scripts, 'players': players, 'falhas': falhas,
            'titulo': re.sub(r'\s+', ' ', titulo.group(1)).strip()[:200] if titulo else '',
            'converteai_no_html': 'converteai' in html.lower() or 'vturb' in html.lower(), 'fetcher': f}


# ---------------------------------------------------------------- o navegador do serviço
EXTRA = r'''() => {
 const all=[];const visit=r=>{for(const e of r.querySelectorAll('*')){all.push(e);if(e.shadowRoot)visit(e.shadowRoot)}};visit(document);
 const vis=e=>{let n=e;while(n){const s=getComputedStyle(n);if(s.clipPath==='inset(100%)'||s.display==='none'||s.visibility==='hidden'||s.visibility==='collapse'||Number(s.opacity)===0||n.hidden)return false;n=n.parentElement||(n.getRootNode().host||null)}const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&e.getClientRects().length>0};
 const players=all.filter(e=>/SMARTPLAYER/.test(e.tagName)||e.tagName==='VIDEO'||e.tagName==='IFRAME'&&/converteai|vturb|wistia|vidalytics|cloudflarestream|youtube|vimeo|panda/i.test(e.src||'')).map(e=>{const r=e.getBoundingClientRect();return {tag:e.tagName.toLowerCase(),id:e.id||null,src:(e.src||e.currentSrc||'').slice(0,400)||null,duracao:e.tagName==='VIDEO'&&Number.isFinite(e.duration)?e.duration:null,visivel:vis(e),topo:Math.round(r.top+scrollY),largura:Math.round(r.width),altura:Math.round(r.height)}});
 const entradas=all.filter(e=>e.tagName==='INPUT'&&(/^(email|tel)$/i.test(e.type||'')||/e-?mail|whats|telefone|celular/i.test((e.name||'')+' '+(e.placeholder||'')))&&vis(e)).length;
 const escolhas=all.filter(e=>(e.tagName==='BUTTON'||e.getAttribute('role')==='button'||e.tagName==='LABEL')&&vis(e)).map(e=>(e.innerText||'').trim()).filter(t=>t&&t.length<=60).slice(0,40);
 return {titulo:(document.title||'').slice(0,200),h1:[...document.querySelectorAll('h1')].filter(vis).map(e=>(e.innerText||'').trim().slice(0,200)).slice(0,3),
  scripts:[...document.scripts].map(s=>s.src).filter(s=>/converteai|vturb/i.test(s)).slice(0,20),players,entradas,escolhas,
  texto_chars:(document.body&&document.body.innerText||'').length,altura:document.documentElement.scrollHeight,tela:innerHeight};
}'''


def estado_da_compra(primeiro, ultimo, frames, frame_falhou, bloqueado):
    """A mesma regra do visual_probe.inspect (DerickAI 2.0.1), separada para a conferência usar sem abrir um segundo navegador."""
    ctas = primeiro['ctas'] + ultimo['ctas'] + [c for f in frames for c in f['ctas']]
    if not bloqueado and (primeiro['player_visivel'] or ultimo['player_visivel']) and (any(c['visivel'] for c in ctas) or (not frame_falhou and ultimo['altura'] <= ALTURA_CAPTURA)):
        return ('compra_visivel' if any(c['visivel'] for c in ctas) else 'compra_oculta' if ctas else 'compra_nao_localizada'), ctas
    return 'inconclusivo', ctas


async def _observar(url, destino):
    """Uma página no Chromium do serviço: contexto novo, só endereço público, sem download, sem service worker e sem websocket;
    o estado inicial (sem tocar o vídeo), depois a rolagem; a captura da página inteira em PNG. Fecha o navegador no fim."""
    r = {'estado': 'inconclusivo'}
    await visual_probe.public_url(url)
    from playwright.async_api import async_playwright
    async with asyncio.timeout(TETO_NAVEGADOR_S):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True, channel=navegador.CANAL, args=['--disable-dev-shm-usage', '--disable-quic'])
            try:
                context = await browser.new_context(viewport={'width': 1366, 'height': 900}, service_workers='block', accept_downloads=False, locale='pt-BR')

                async def rota(req):
                    try:
                        await visual_probe.public_url(req.request.url)
                    except Exception:
                        await req.abort()
                        return
                    await req.continue_()
                await context.route('**/*', rota)

                async def fechar_ws(ws):
                    await ws.close()
                await context.route_web_socket('**/*', fechar_ws)
                page = await context.new_page()
                resp = await page.goto(url, wait_until='domcontentloaded', timeout=25000)
                r.update(url_final=page.url, http_status=resp.status if resp else None)
                if not resp or resp.status >= 400:
                    r['erro'] = f'HTTP {resp.status if resp else "sem resposta"}'
                    return r
                await page.wait_for_timeout(3000)
                extra = await page.evaluate(EXTRA)
                if not extra['players']:
                    # Player montado pelo JavaScript da página (Next.js, construtores): mais um tempo antes de concluir que não há.
                    await page.wait_for_timeout(3000)
                    extra = await page.evaluate(EXTRA)
                primeiro = await page.evaluate(visual_probe.DOM_PROBE)
                for _ in range(8):
                    await page.mouse.wheel(0, 800)
                    await page.wait_for_timeout(150)
                ultimo = await page.evaluate(visual_probe.DOM_PROBE)
                frames, frame_falhou = [], False
                for frame in page.frames[1:]:
                    try:
                        el = await frame.frame_element()
                        if await el.is_visible():
                            frames.append(await frame.evaluate(visual_probe.DOM_PROBE))
                    except Exception:
                        frame_falhou = True
                bloqueado = any(t in ultimo['texto_visivel'].lower() for t in ('verify you are human', 'access denied', 'just a moment', 'verifique se você é humano'))
                estado, ctas = estado_da_compra(primeiro, ultimo, frames, frame_falhou, bloqueado)
                await page.mouse.wheel(0, -15000)
                await page.wait_for_timeout(200)
                destino.parent.mkdir(parents=True, exist_ok=True)
                await page.screenshot(path=str(destino), full_page=ultimo['altura'] <= ALTURA_CAPTURA, type='png')
                r.update(estado=estado, bloqueado=bloqueado, extra=extra, ctas=ctas, players_dom=max(primeiro['players'], ultimo['players']),
                         player_visivel=primeiro['player_visivel'] or ultimo['player_visivel'], altura=ultimo['altura'],
                         texto_visivel_inicio=primeiro['texto_visivel'][:600], frames_inacessiveis=frame_falhou, captura=str(destino))
            finally:
                await browser.close()
    return r


def observar(url, destino):
    """Na vaga da visibilidade (as mesmas 2 da verificar_visibilidade_vsl, no serviço inteiro)."""
    if not navegador._VAGAS_VISIBILIDADE.acquire(timeout=ESPERA_VAGA_S):
        return {'estado': 'inconclusivo', 'erro': 'Navegador do serviço ocupado'}
    try:
        return asyncio.run(_observar(url, destino))
    except Exception as e:
        return {'estado': 'inconclusivo', 'erro': type(e).__name__ + ': ' + str(e)[:200]}
    finally:
        navegador._VAGAS_VISIBILIDADE.release()


# ---------------------------------------------------------------- a decisão (a régua em código)
def duracao_do_player(p):
    """Tamanho = o maior entre a duração real e o pitchTime; a duração real abaixo de 30 s num player protegido (ou com pitch) é a
    prévia e não conta."""
    m = p.get('medida') or {}
    real = _num(m.get('segundos'))
    previa = real is not None and real < PREVIA_S and (p.get('protegido') or (p.get('pitch_s') or 0) > real)
    real_vale = None if previa else real
    pitch = p.get('pitch_s') or None
    candidatos = [(real_vale, m.get('metodo') == 'soma_EXTINF_com_ENDLIST' and 'playlist HLS (soma dos EXTINF, ENDLIST)' or 'playlist HLS'),
                  (pitch, 'pitchTime do player')]
    validos = [(v, f) for v, f in candidatos if v]
    if not validos:
        return None, None, real, previa
    v, f = max(validos, key=lambda x: x[0])
    return round(v, 1), f, real, previa


def momento_do_botao(p):
    """O menor início entre os botões do player; sem botões lidos, o pitchTime ("os botões aparecem no pitch")."""
    inicios = [b['inicio_s'] for b in p.get('botoes') or [] if b.get('inicio_s') is not None]
    if inicios:
        return min(inicios), 'botões do player'
    if p.get('pitch_s'):
        return p['pitch_s'], 'pitchTime do player'
    return None, None


def _loja(url, texto, tem_video=False):
    """Loja de produtos ou de aplicativos: a página não é centrada no vídeo, com ou sem vídeo (régua, item 4)."""
    if APP_HOST.search((urlsplit(url).hostname or '').lower()):
        return 'app', 'O destino é uma loja de aplicativos.'
    if LOJA_URL.search(urlsplit(url).path) or LOJA_TEXTO.search(texto or '') or not tem_video and FRETE.search(texto or ''):
        return 'loja', 'A página é de loja (produto, carrinho), não uma VSL.'
    return None, None


def _tipo_sem_video(url, titulo, h1, extra):
    """O tipo de uma página sem vídeo de venda (A5, item 4). Com vídeo, o endereço e o título não decidem nada."""
    caminho = urlsplit(url).path
    rotulo = ' '.join([caminho.replace('-', ' ').replace('_', ' '), titulo or '', ' '.join(h1 or [])])
    if AULA.search(rotulo):
        achado = AULA.search(rotulo).group(0)
        return 'aula ou evento', f'Sem vídeo de venda, a página se apresenta como aula ou evento ("{achado}" no endereço, no título ou na headline).'
    if (extra or {}).get('entradas'):
        return 'captura', 'Sem vídeo de venda, a página pede e-mail ou telefone logo no início: é captura de lead.'
    return None, None


def classificar(pag):
    """A classe de uma página pela régua A5, a partir das provas (sem rede: os testes chamam direto).

    pag: {url, estatico: leitura_estatica(), navegador: observar() ou None}. Devolve {classe, fica, motivo, provas, pendencias}."""
    url = pag['url']
    est = pag.get('estatico') or {}
    nav = pag.get('navegador') or {}
    extra = nav.get('extra') or {}
    pend = []
    players = [p for p in est.get('players') or [] if p.get('video_id')]
    medidos = []
    for p in players:
        tam, fonte, real, previa = duracao_do_player(p)
        medidos.append((tam, fonte, real, previa, p))
    com_tamanho = [m for m in medidos if m[0]]
    # O vídeo HTML5 que o navegador leu com duração (sem player conhecido).
    html5 = [x for x in extra.get('players') or [] if x.get('tag') == 'video' and _num(x.get('duracao')) and x['duracao'] >= PREVIA_S]
    # Vídeo é o player lido da configuração ou um player visível na página (o VTurb deixa um <video> escondido de 0,1 s, que não conta).
    tem_video = bool(players) or bool(html5) or bool(nav.get('player_visivel')) or any(x.get('visivel') for x in extra.get('players') or [])
    # O vídeo da página é o do player que o navegador mostrou visível (a página pode trocar, pelo JavaScript, o player que vem no
    # HTML); sem essa prova, o mais longo (A/B: a classe usa a variante mais longa e avisa quando os formatos diferem).
    na_tela = {str(x.get('id') or '')[4:] for x in extra.get('players') or [] if 'smartplayer' in str(x.get('tag')) and x.get('visivel')
               and re.match(r'vid[-_][0-9a-f]{24}$', str(x.get('id') or ''))}
    vistos_na_tela = [m for m in com_tamanho if m[4].get('player_id') in na_tela]
    principal = (max(vistos_na_tela, key=lambda m: m[0]) if vistos_na_tela else max(com_tamanho, key=lambda m: m[0]) if com_tamanho
                 else (medidos[0] if medidos else None))
    duracao, fonte = (principal[0], principal[1]) if principal and principal[0] else (None, None)
    if not duracao and html5:
        duracao, fonte = round(max(x['duracao'] for x in html5), 1), 'vídeo HTML5 lido no navegador'
    botao, fonte_botao = momento_do_botao(principal[4]) if principal else (None, None)
    provas = {
        'duracao_s': duracao, 'fonte_duracao': fonte,
        'duracao_real_s': round(principal[2], 1) if principal and principal[2] is not None else None,
        'pitch_s': principal[4].get('pitch_s') if principal else None,
        'protegido': principal[4].get('protegido') if principal else None,
        'previa_descartada': bool(principal and principal[3]),
        'momento_botao_s': botao, 'fonte_botao': fonte_botao,
        'compra': nav.get('estado') if nav else 'não conferida',
        'captura': nav.get('captura'),
        'player': ({'video_id': principal[4]['video_id'], 'player_id': principal[4].get('player_id'), 'playlist': principal[4].get('playlist'),
                    'fornecedor': principal[4].get('fornecedor', 'vturb')} if principal else None),
        'variantes': len(players),
        'player_visto_no_navegador': bool(vistos_na_tela),
        'pagina': {'telas': round((nav.get('altura') or 0) / max(1, extra.get('tela') or 900), 1) if nav.get('altura') else None,
                   'texto_chars': extra.get('texto_chars')},
    }
    if len({(m[0] or 0) >= LONGA_S for m in com_tamanho}) > 1:
        provas['outros_videos'] = [{'video_id': m[4]['video_id'], 'player_id': m[4].get('player_id'), 'duracao_s': m[0]} for m in com_tamanho if m is not principal]
        if not vistos_na_tela:
            pend.append('As variantes do teste A/B têm formatos diferentes (longa e mini); a classe usa a mais longa.')
    if principal and principal[4].get('headline_imagens'):
        provas['headline_imagem'] = principal[4]['headline_imagens'][0]
    titulo = extra.get('titulo') or est.get('titulo') or ''

    def saida(classe, motivo):
        return {'url': url, 'classe': classe, 'fica': classe in CLASSES_QUE_FICAM, 'motivo': motivo, 'provas': provas, 'pendencias': pend,
                'titulo': titulo}

    # 1. Página que não abriu de jeito nenhum.
    if est.get('erro') and (not nav or nav.get('erro')):
        return saida('erro ao abrir', f"A página não abriu (leitura: {est.get('erro')}; navegador: {nav.get('erro') or 'não aberto'}).")
    # A ordem é a da A5 (o vídeo decide primeiro) com a elegibilidade verificável. Aula, evento e captura só decidem sem vídeo de venda.
    # 2. Loja de produtos ou de aplicativos: não é centrada no vídeo, com ou sem ele.
    classe, motivo = _loja(url, nav.get('texto_visivel_inicio', ''), tem_video)
    if classe:
        return saida(classe, motivo)
    # 3. Compra visível no estado inicial, inclusive abaixo da dobra = rejeitado.
    if nav.get('estado') == 'compra_visivel':
        vis = [c for c in nav.get('ctas') or [] if c.get('visivel')]
        txt = f' ("{vis[0]["texto"][:60]}")' if vis and vis[0].get('texto') else ''
        return saida('compra visível', f'O botão de compra já está visível no estado inicial, sem tocar o vídeo{txt}: rejeitado pela régua.')
    # 4. Página centrada no vídeo: página de vendas longa com a oferta escrita não vira VSL pela presença de um vídeo.
    telas = (nav.get('altura') or 0) / max(1, extra.get('tela') or 900)
    if tem_video and extra.get('texto_chars', 0) >= TEXTO_PAGINA_LONGA and telas >= TELAS_PAGINA_LONGA:
        return saida('página longa', f"O vídeo está numa página longa ({telas:.0f} telas, {extra['texto_chars']} caracteres de texto à vista), com a oferta escrita: a página não é centrada no vídeo.")
    # 5. Tem vídeo: a duração decide.
    if tem_video:
        if not duracao:
            motivo = 'Há vídeo, mas a duração não foi medida'
            if principal and (principal[4].get('medida') or {}).get('erro'):
                motivo += f" ({principal[4]['medida']['erro'][:120]})"
            elif not players:
                motivo += ' (player sem leitor de duração)'
            return saida('vídeo sem duração', motivo + ': sai pela régua.')
        if extra.get('entradas'):
            pend.append('A página também pede e-mail ou telefone no início; pela régua, o vídeo decide.')
        if nav.get('estado') in (None, 'inconclusivo') or not nav:
            pend.append('A visibilidade da compra não foi concluída no navegador' + (f" ({nav.get('erro')})" if nav and nav.get('erro') else '') + '.')
        elif nav.get('estado') == 'compra_nao_localizada' and botao is None:
            pend.append('Nenhum botão de compra localizado, nem na página nem no player.')
        if duracao >= LONGA_S:
            return saida('VSL longa', f'Vídeo de {duracao:.0f} s ({fonte}), 900 s ou mais, com a compra escondida no início.')
        return saida('mini-VSL', f'Vídeo de {duracao:.0f} s ({fonte}), abaixo de 900 s, com a compra escondida no início.')
    # 5b. O navegador não concluiu (vaga ocupada, tempo esgotado, bloqueio) e a leitura do código não achou vídeo: sem ver a página, não
    # dá para dizer que não há vídeo de venda. Fora o quiz pelo endereço, ela fica como "VSL?" para o usuário conferir, em vez de sair
    # calada como "outro" ou "aula ou evento" (revisão de 04/12: duas contas conferindo ao mesmo tempo disputam as 2 vagas).
    if not nav or nav.get('erro'):
        if QUIZ_URL.search(url):
            return saida('quiz', 'Sem vídeo, a página é um quiz (pelo endereço).')
        pend.append(f"O navegador do serviço não concluiu a página ({(nav or {}).get('erro') or 'não aberto'}): confira a página ou rode a conferência de novo para ela.")
        return saida('VSL?', 'O navegador do serviço não concluiu a página e a leitura do código não achou o player: sem ver a página, ela não sai pela régua.')
    # 6. Sem vídeo: quiz; a página que se lê como VSL (curta, sem compra à vista, sem formulário) = VSL?; aula, evento ou captura; outro.
    if QUIZ_URL.search(url) or len(extra.get('escolhas') or []) >= 2 and extra.get('texto_chars', 0) < 1500:
        return saida('quiz', 'Sem vídeo, a página é um quiz (escolhas para avançar).')
    if extra.get('entradas'):
        return saida(*_tipo_sem_video(url, titulo, extra.get('h1'), extra))
    if nav and not nav.get('erro') and nav.get('estado') != 'compra_visivel' and telas <= 3 and extra.get('texto_chars', 0) < 2500 and est.get('converteai_no_html', False) | bool(extra.get('scripts')):
        pend.append('O player não foi achado: o usuário confere pela captura.')
        return saida('VSL?', 'A página se lê como VSL (curta, com o player do VTurb no código, sem compra à vista), mas o player não foi achado.')
    if nav and not nav.get('erro') and nav.get('estado') != 'compra_visivel' and telas <= 2 and extra.get('texto_chars', 0) < 1500:
        pend.append('O player não foi achado: o usuário confere pela captura.')
        return saida('VSL?', 'A página se lê como VSL (curta, só headline, sem compra à vista), mas o player não foi achado.')
    classe, motivo = _tipo_sem_video(url, titulo, extra.get('h1'), extra)
    if classe:
        return saida(classe, motivo)
    return saida('outro', 'Sem vídeo de venda na página: não é VSL.')


# ---------------------------------------------------------------- a ferramenta
def conferir_uma(url, pasta_capturas):
    t0 = time.monotonic()
    est = leitura_estatica(url)
    destino = pasta_capturas / f'conferencia-{uid()[:12]}.png'
    nav = observar(url, destino)
    # O player que só existe depois do JavaScript: os scripts do DOM renderizado, lidos e medidos do mesmo jeito.
    extra = nav.get('extra') or {}
    novos = [s for s in _scripts_do_player(' '.join(extra.get('scripts') or []), url) if s not in (est.get('scripts') or [])]
    iframes = [x['src'] for x in extra.get('players') or [] if x.get('tag') == 'iframe' and x.get('src')]
    conhecidos = {p['video_id'] for p in est.get('players') or []}
    if novos or any(CLOUDFLARE.search(s) and CLOUDFLARE.search(s).group(2) not in conhecidos for s in iframes):
        # Um leitor novo: o da leitura estática tem o prazo de 90 s contado desde o começo, e a espera pela vaga mais a página já o
        # gastam; com ele, a playlist do player montado pelo JavaScript dava "Limite de inspeção atingido" (revisão de 04/12).
        mais, falhas = ler_players(PublicFetcher(), novos, iframes)
        est['players'] = (est.get('players') or []) + [p for p in mais if p['video_id'] not in conhecidos]
        est['falhas'] = (est.get('falhas') or []) + falhas
        est['scripts'] = (est.get('scripts') or []) + novos
        est['players_do_navegador'] = True
    est.pop('fetcher', None)
    r = classificar({'url': url, 'estatico': est, 'navegador': nav})
    r['segundos'] = round(time.monotonic() - t0, 1)
    if est.get('falhas'):
        r['falhas_leitura'] = est['falhas'][:4]
    if nav.get('erro'):
        r['erro_navegador'] = nav['erro']
    return r


def _validar(urls):
    if not isinstance(urls, list) or not 1 <= len(urls) <= MAX_URLS:
        raise ValueError(f'Envie de 1 a {MAX_URLS} URLs de página de destino.')
    saida = []
    for u in urls:
        u = str(u or '').strip()
        p = urlsplit(u)
        if p.scheme not in ('http', 'https') or not p.hostname:
            raise ValueError(f'URL inválida: {u[:200]}. Envie a página de destino completa (https://…), com o caminho.')
        if u not in saida:
            saida.append(u)
    return saida


@mcp.tool()
def conferir_paginas_vsl(urls: list[str]) -> dict:
    """Confere numa chamada se cada página de destino é VSL, pela régua validada da mineração (A4 e A5): lê o player e a configuração (VTurb, inclusive v4 e teste A/B; Cloudflare Stream), mede a duração (playlist HLS; vídeo protegido = o maior entre a duração real e o pitchTime), abre a página no navegador do serviço para ver se a compra está visível no estado inicial e para achar o player que só aparece com JavaScript, e captura a página. Classe por página: VSL longa (900 s ou mais), mini-VSL, VSL? (parece VSL, player não achado) ficam; saem vídeo sem duração, compra visível, página longa (não centrada no vídeo), aula ou evento, captura, quiz, loja, app, outro e erro ao abrir. Aula, evento e captura só saem sem vídeo de venda: o endereço e o título não decidem sozinhos. Devolve, por página, a classe, o motivo e as provas (duração e fonte, momento do botão, estado da compra, captura), as que ficam separadas das desclassificadas, e o total de desclassificados. Até 30 URLs; use o destino exato do anúncio."""
    lista = _validar(urls)

    def run():
        pasta = dados() / 'research-captures' / safe_part(_cid())
        pasta.mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(max_workers=min(PARALELO, len(lista)), thread_name_prefix='conferencia-vsl') as ex:
            futuros = [ex.submit(contextvars.copy_context().run, conferir_uma, u, pasta) for u in lista]
            resultados = []
            for u, fut in zip(lista, futuros):
                try:
                    resultados.append(fut.result())
                except Exception as e:  # uma página com falha não derruba as outras
                    resultados.append({'url': u, 'classe': 'erro ao abrir', 'fica': False, 'motivo': type(e).__name__ + ': ' + str(e)[:200], 'provas': {}, 'pendencias': []})
        ficam = [r for r in resultados if r['fica']]
        saem = [{k: r[k] for k in ('url', 'classe', 'motivo', 'provas') if k in r} for r in resultados if not r['fica']]
        contagem = {}
        for r in resultados:
            contagem[r['classe']] = contagem.get(r['classe'], 0) + 1
        return {'paginas': ficam, 'desclassificadas': saem, 'total': len(resultados), 'ficam': len(ficam), 'total_desclassificados': len(saem),
                'por_classe': contagem,
                'regua': 'fabrica/skills/encontrar-qualificar-campanhas/references/metodo-mineracao-e-escala.md (A4 e A5) e references/pesquisa-operacional.md (Elegibilidade verificável)',
                'instrucao': 'Na entrega, as desclassificadas não voltam: diga só quantas foram. "VSL?" vai para o julgamento do usuário, com a captura. '
                             'Use as provas como estão (duração, fonte, momento do botão); não meça de novo por outro caminho.'}
    return logged('conferir_paginas_vsl', {'urls': lista}, run)
