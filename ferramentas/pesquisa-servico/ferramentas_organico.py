"""O orgânico do nicho no Instagram: ferramentas do ScaleBrain (não vêm do DerickAI), para a etapa "Achar o orgânico do nicho" da trilha
Pesquisa de anúncios de VSL (skill fabrica/skills/organico-do-nicho; plano em docs/referencia/migracao-anuncios-derickai-v2.md).

Decisões de Derick (30/11; falas literais no arquivo de falas do laboratório):
- sem perfis do usuário, o GPT procura pela OpenRouter, com busca na web ("Procura 30 perfis no Instagram de criadores de conteúdo
  americanos que falam sobre disfunção erétil e tem vídeos virais"), e devolve a tabela: criador, link do perfil, país confirmado,
  seguidores e o resumo do conteúdo encontrado;
- o usuário não escolhe os vídeos: a IA decide. Do vídeo, só o começo ("os três primeiros frames de fala do vídeo"), para ver se é do nicho;
- a métrica do viral: as views do vídeo ÷ a mediana das views dos vídeos do próprio perfil no período (seção 6 do plano).

buscar_perfis_instagram   o pedido ao GPT (OpenRouter, busca na web) e a tabela dos perfis
ranquear_organico_instagram  as coletas do minerar_instagram, em código: o período, o dono do post, o múltiplo da mediana do perfil
inicio_do_video           só o começo de cada vídeo: os primeiros trechos de fala (Whisper) e os tempos dos quadros, para a triagem
"""
import concurrent.futures as cf
import hashlib
import json
import os
import re
import statistics
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx

import enderecos
from core import *  # noqa: F401,F403  dados, save_doc, event, get, put, safe_part
from local_tools import mcp, logged, _cid, _pid, _eid

MODELO_PERFIS = os.environ.get('PESQUISA_PERFIS_MODELO', 'openai/gpt-6.2-sol')
TEMPO_PERFIS_S = 230  # abaixo da rede de segurança do servidor.py (250 s)
GENTILICOS = {'US': 'americanos', 'BR': 'brasileiros', 'PT': 'portugueses', 'GB': 'britânicos', 'UK': 'britânicos', 'CA': 'canadenses',
              'AU': 'australianos', 'MX': 'mexicanos', 'ES': 'espanhóis', 'AR': 'argentinos', 'CO': 'colombianos', 'DE': 'alemães',
              'FR': 'franceses', 'IT': 'italianos'}
_USUARIO = re.compile(r'instagram\.com/([A-Za-z0-9._]{1,30})', re.I)
_RESERVADOS = {'p', 'reel', 'reels', 'explore', 'stories', 'tv', 'accounts', 'about', 'directory'}


def usuario_instagram(valor):
    """O @ do perfil, a partir de um link, de '@nome' ou de 'nome'. Link de post (/p/, /reel/) não é perfil."""
    v = str(valor or '').strip()
    m = _USUARIO.search(v)
    nome = m.group(1) if m else v.lstrip('@').strip('/')
    if not re.fullmatch(r'[A-Za-z0-9._]{1,30}', nome or '') or nome.lower() in _RESERVADOS:
        return ''
    return nome.lower()


# ------------------------------------------------------------------ 1. os perfis, pelo GPT

def pedido_dos_perfis(nicho, pais, quantidade, quem, gentilico):
    """O pedido de Derick (30/11), com o nicho, o país e a quantidade da execução, e a tabela que ele descreveu."""
    gent = gentilico or GENTILICOS.get(pais.upper(), f'do país {pais.upper()}')
    return (f'Procura {quantidade} perfis no Instagram de {quem} {gent} que falam sobre {nicho} e tem vídeos virais.\n\n'
            'Pode ser médico ou qualquer outro tipo de criador de conteúdo. Procure na web de verdade e traga só perfis que existem, '
            'com o link do perfil no Instagram (https://www.instagram.com/<usuario>/). Para cada perfil, confirme o país e diga como '
            'confirmou; traga a quantidade de seguidores (como encontrou) e um resumo do conteúdo encontrado (sobre o que ele posta e '
            'os vídeos virais que achou).\n\n'
            'Responda só com JSON, neste formato: {"perfis": [{"criador": "", "perfil_url": "", "pais_confirmado": "", '
            '"como_confirmou": "", "seguidores": "", "resumo_conteudo": ""}]}')


def _json_da_resposta(texto):
    texto = (texto or '').strip()
    m = re.search(r'```(?:json)?\s*(.*?)```', texto, re.S)
    if m:
        texto = m.group(1)
    ini, fim = texto.find('{'), texto.rfind('}')
    if ini < 0 or fim < ini:
        raise ValueError('O GPT não devolveu a tabela em JSON.')
    return json.loads(texto[ini:fim + 1])


def _tabela_dos_perfis(perfis):
    linhas = ['| # | Criador | Perfil | País confirmado | Seguidores | Conteúdo encontrado |', '|---|---|---|---|---|---|']
    for i, p in enumerate(perfis, 1):
        cel = lambda s: str(s or '—').replace('|', '/').replace('\n', ' ')
        linhas.append(f"| {i} | {cel(p['criador'])} | {p['perfil_url']} | {cel(p['pais_confirmado'])} | {cel(p['seguidores'])} | {cel(p['resumo_conteudo'])} |")
    return '\n'.join(linhas)


@mcp.tool()
def buscar_perfis_instagram(nicho: str, pais: str = 'US', quantidade: int = 20, quem: str = 'criadores de conteúdo', gentilico: str = '') -> dict:
    """Quando o usuário não tem os perfis do nicho: pede ao GPT (OpenRouter, com busca na web) os perfis do Instagram de criadores do país que falam do nicho e têm vídeos virais. Devolve a tabela (criador, link do perfil, país confirmado, seguidores, resumo do conteúdo) e salva o documento. nicho: o assunto, no idioma do pedido ("disfunção erétil"); pais: código de 2 letras; quantidade: 15 a 20 (até 30). O GPT pode errar: perfil que não existe volta vazio no minerar_instagram e sai da lista."""
    def run():
        if not isinstance(nicho, str) or not nicho.strip() or len(nicho) > 200:
            raise ValueError('Informe o nicho (até 200 caracteres).')
        if not re.fullmatch(r'[A-Za-z]{2}', pais or ''):
            raise ValueError('pais: o código de 2 letras (US, BR…).')
        if not 1 <= quantidade <= 30:
            raise ValueError('quantidade: de 1 a 30.')
        chave = os.getenv('OPENROUTER_API_KEY', '').strip()
        if not chave:
            raise ValueError('Ferramenta não configurada: falta a chave da OpenRouter no serviço.')
        pedido = pedido_dos_perfis(nicho.strip(), pais, quantidade, (quem or 'criadores de conteúdo').strip(), gentilico.strip())
        corpo = {'model': MODELO_PERFIS, 'messages': [{'role': 'user', 'content': pedido}], 'plugins': [{'id': 'web', 'max_results': 10}],
                 'response_format': {'type': 'json_object'}, 'usage': {'include': True}}
        try:
            r = httpx.post(enderecos.url('openrouter', '/api/v1/chat/completions'), headers={'Authorization': 'Bearer ' + chave}, json=corpo, timeout=TEMPO_PERFIS_S)
        except httpx.RequestError:
            raise ValueError('A OpenRouter não respondeu; nada foi confirmado. Tente de novo.') from None
        if r.status_code >= 400:
            raise ValueError(f'A OpenRouter respondeu HTTP {r.status_code}; não houve resultado confirmado.')
        resposta = r.json()
        texto = ((resposta.get('choices') or [{}])[0].get('message') or {}).get('content') or ''
        brutos = _json_da_resposta(texto).get('perfis') or []
        perfis, vistos, descartados = [], set(), []
        for p in brutos if isinstance(brutos, list) else []:
            if not isinstance(p, dict):
                continue
            u = usuario_instagram(p.get('perfil_url') or p.get('usuario') or '')
            if not u:
                descartados.append({'linha': p, 'motivo': 'sem link de perfil do Instagram'}); continue
            if u in vistos:
                continue
            vistos.add(u)
            perfis.append({'criador': str(p.get('criador') or '').strip(), 'usuario': u, 'perfil_url': f'https://www.instagram.com/{u}/',
                           'pais_confirmado': str(p.get('pais_confirmado') or '').strip(), 'como_confirmou': str(p.get('como_confirmou') or '').strip(),
                           'seguidores': str(p.get('seguidores') or '').strip(), 'resumo_conteudo': str(p.get('resumo_conteudo') or '').strip()})
        uso = resposta.get('usage') or {}
        custo = uso.get('cost')
        texto_doc = (f'# Perfis do Instagram: {nicho.strip()} ({pais.upper()})\n\n'
                     f'Pedido ao {MODELO_PERFIS} (OpenRouter, com busca na web):\n\n> ' + pedido.split('\n')[0] + '\n\n'
                     f'{len(perfis)} perfis. O GPT pode errar: o perfil que não existe volta vazio no minerar_instagram.\n\n' + _tabela_dos_perfis(perfis) + '\n')
        doc = save_doc(_cid(), _pid(), 'perfis-instagram-' + hashlib.sha256((nicho + pais).encode()).hexdigest()[:8] + '.md', texto_doc, 'Perfis do Instagram', 'concluido')
        event(_eid(), 'artefato', doc)
        out = {'perfis': perfis, 'total': len(perfis), 'pedido': pedido.split('\n')[0], 'modelo': resposta.get('model') or MODELO_PERFIS, 'documento': doc,
               'descartados': descartados,
               'proximo_passo': 'minerar_instagram de 5 em 5 perfis (janela_dias=30, limite=30), guardando cada coleta_id; depois ranquear_organico_instagram com todos os coleta_id e os perfis.'}
        if isinstance(custo, (int, float)) and custo > 0:
            out['custo_usd'] = round(float(custo), 6)
        return out
    return logged('buscar_perfis_instagram', {'nicho': nicho, 'pais': pais, 'quantidade': quantidade}, run)


# ------------------------------------------------------------------ 2. o ranking, em código

def _numero(v):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return None
    return n if n >= 0 else None  # curtidas ocultas vêm como -1


def _data(v):
    try:
        return datetime.fromisoformat(str(v).replace('Z', '+00:00')).astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def ranquear(posts, perfis=None, janela_dias=30, multiplo_minimo=2.0, agora=None):
    """O ranking, sem rede (os testes chamam direto). posts: os itens da Apify (instagram-scraper). Devolve (candidatos, por_perfil, fora)."""
    agora = agora or datetime.now(timezone.utc)
    limite_data = agora - timedelta(days=janela_dias)
    pedidos = {usuario_instagram(p) for p in (perfis or [])} - {''}
    fora = {'outro_perfil': 0, 'fora_do_periodo': 0, 'sem_video': 0, 'sem_data': 0}
    por_dono = {}
    for it in posts:
        if not isinstance(it, dict):
            continue
        dono = str(it.get('ownerUsername') or '').lower()
        if pedidos and dono not in pedidos:
            fora['outro_perfil'] += 1; continue  # colab assina com o coautor e traz perfil intruso
        if not (it.get('videoUrl') or str(it.get('type') or '').lower() == 'video'):
            fora['sem_video'] += 1; continue
        d = _data(it.get('timestamp'))
        if d is None:
            fora['sem_data'] += 1; continue
        if d < limite_data:
            fora['fora_do_periodo'] += 1; continue  # o parâmetro do ator vaza posts antigos
        por_dono.setdefault(dono, []).append((it, d))
    candidatos, por_perfil = [], {}
    for dono, itens in por_dono.items():
        views = [_numero(i.get('videoViewCount') if i.get('videoViewCount') is not None else i.get('videoPlayCount')) for i, _ in itens]
        curtidas = [_numero(i.get('likesCount')) for i, _ in itens]
        com_views = [v for v in views if v]
        metrica, valores = ('views', views) if len(com_views) >= max(1, len(itens) // 2) else ('curtidas', curtidas)
        base = [v for v in valores if v is not None]
        mediana = statistics.median(base) if base else None
        resumo = {'videos_no_periodo': len(itens), 'metrica': metrica, 'mediana': mediana, 'candidatos': 0,
                  'base_pequena': len(base) < 3}
        por_perfil[dono] = resumo
        if not mediana:
            continue
        for (it, d), v in zip(itens, valores):
            if v is None:
                continue
            multiplo = v / mediana
            if multiplo < multiplo_minimo:
                continue
            resumo['candidatos'] += 1
            candidatos.append({'perfil': dono, 'post_url': it.get('url') or '', 'video_url': it.get('videoUrl') or '', 'data': d.date().isoformat(),
                               'metrica': metrica, 'valor': int(v), 'mediana_do_perfil': mediana, 'multiplo': round(multiplo, 2),
                               'views': _numero(it.get('videoViewCount') if it.get('videoViewCount') is not None else it.get('videoPlayCount')),
                               'curtidas': _numero(it.get('likesCount')), 'comentarios': _numero(it.get('commentsCount')),
                               'duracao_s': _numero(it.get('videoDuration')), 'legenda': str(it.get('caption') or '')[:400]})
    candidatos.sort(key=lambda c: (-c['multiplo'], -c['valor']))
    for p in pedidos - set(por_dono):
        por_perfil[p] = {'videos_no_periodo': 0, 'metrica': None, 'mediana': None, 'candidatos': 0, 'base_pequena': True,
                         'aviso': 'Nenhum vídeo deste perfil no período: perfil que não existe, privado, sem vídeo recente ou fora da coleta.'}
    return candidatos, por_perfil, fora


def _itens_da_coleta(coleta_id):
    """Os itens de uma coleta do minerar_instagram desta conta, página a página (ler o dataset não roda o ator de novo)."""
    from pesquisa_gateway import pesquisar
    itens, inicio = [], 0
    while True:
        d = pesquisar('instagram', {'coleta_id': coleta_id, 'inicio': inicio})
        if d.get('estado') not in ('SUCCEEDED',) and not d.get('itens'):
            return None, d.get('estado')
        itens += d.get('itens') or []
        if d.get('proximo_inicio') is None or d.get('proximo_inicio') == inicio:
            return itens, d.get('estado')
        inicio = d['proximo_inicio']


@mcp.tool()
def ranquear_organico_instagram(coleta_ids: list[str], perfis: list[str] | None = None, janela_dias: int = 30, multiplo_minimo: float = 2.0, limite: int = 60) -> dict:
    """Ranqueia, em código, os posts das coletas do minerar_instagram: tira o post de outro perfil (colab), o que está fora do período e o que não é vídeo; mede cada vídeo pelo múltiplo da mediana do próprio perfil (views ÷ mediana das views dos vídeos do perfil no período; sem views, curtidas) e devolve os candidatos com múltiplo >= multiplo_minimo, do maior para o menor, com o link do vídeo para o inicio_do_video. Não decide o nicho: a triagem vem depois."""
    def run():
        if not coleta_ids or not isinstance(coleta_ids, list) or len(coleta_ids) > 20:
            raise ValueError('coleta_ids: de 1 a 20 coletas do minerar_instagram.')
        if not 1 <= janela_dias <= 90 or not 1 <= limite <= 200 or not 1.0 <= float(multiplo_minimo) <= 100:
            raise ValueError('janela_dias de 1 a 90; limite de 1 a 200; multiplo_minimo de 1 a 100.')
        posts, pendentes = [], []
        for cid in coleta_ids:
            itens, estado = _itens_da_coleta(str(cid))
            if itens is None:
                pendentes.append({'coleta_id': cid, 'estado': estado}); continue
            posts += itens
        if pendentes and not posts:
            return {'estado': 'aguardando', 'pendentes': pendentes,
                    'proximo_passo': 'As coletas ainda rodam na Apify. Chame ranquear_organico_instagram de novo com os mesmos coleta_ids, sem pagar de novo.'}
        candidatos, por_perfil, fora = ranquear(posts, perfis, janela_dias, float(multiplo_minimo))
        mostrados = candidatos[:limite]
        linhas = ['| # | Perfil | Múltiplo | Métrica | Valor | Mediana do perfil | Data | Post |', '|---|---|---|---|---|---|---|---|']
        linhas += [f"| {i} | @{c['perfil']} | {c['multiplo']}× | {c['metrica']} | {c['valor']} | {c['mediana_do_perfil']:g} | {c['data']} | {c['post_url']} |"
                   for i, c in enumerate(mostrados, 1)]
        texto = (f'# Orgânico do Instagram: ranking ({len(posts)} posts, {len(por_perfil)} perfis)\n\n'
                 f'Período: {janela_dias} dias. Corte: {multiplo_minimo:g}× a mediana do próprio perfil (views; sem views, curtidas). '
                 'O ranking não diz se o vídeo é do nicho: a triagem vem depois, pelo começo de cada vídeo.\n\n' + '\n'.join(linhas) + '\n')
        doc = save_doc(_cid(), _pid(), 'organico-ranking-' + hashlib.sha256(json.dumps(sorted(map(str, coleta_ids))).encode()).hexdigest()[:8] + '.md', texto, 'Orgânico: ranking', 'parcial')
        event(_eid(), 'artefato', doc)
        return {'candidatos': mostrados, 'total_candidatos': len(candidatos), 'por_perfil': por_perfil, 'fora': fora, 'posts_lidos': len(posts),
                'pendentes': pendentes, 'documento': doc,
                'regua': {'janela_dias': janela_dias, 'multiplo_minimo': float(multiplo_minimo), 'metrica': 'views ÷ mediana das views do perfil; sem views, curtidas'},
                'proximo_passo': 'inicio_do_video com os video_url dos candidatos, na ordem, para a triagem do nicho. O link do vídeo expira: faça a triagem agora.'}
    return logged('ranquear_organico_instagram', {'coletas': len(coleta_ids or [])}, run)


# ------------------------------------------------------------------ 3. só o começo do vídeo

def _rodar(cmd, timeout):
    return subprocess.run(cmd, capture_output=True, timeout=timeout)


def _inicio_de_um(v, segundos, trechos, idioma, chave):
    from ferramentas_vsl import _url_publica, _whisper, _ref
    url = str(v.get('video_url') or '').strip()
    out = {'post_url': v.get('post_url') or '', 'video_url': url, 'perfil': v.get('perfil') or ''}
    try:
        _url_publica(url)
        h = hashlib.sha256(url.split('?')[0].encode() if 'cdninstagram' in url or 'fbcdn' in url else url.encode()).hexdigest()[:20]
        recibo = get('receipts', f'inicio-{h}-{segundos}-{trechos}')
        if recibo and recibo.get('conversa_id') == _cid():
            return {**recibo['resultado'], 'reaproveitado': True}
        media = dados() / 'media'; media.mkdir(parents=True, exist_ok=True)
        clipe = media / f'inicio-{h}.mp4'
        if not clipe.exists():
            # Só o começo: o ffmpeg lê o link e para em `segundos` (não baixa o vídeo inteiro).
            p = _rodar(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-t', str(segundos), '-i', url, '-c', 'copy', str(clipe)], 90)
            if p.returncode or not clipe.exists() or clipe.stat().st_size == 0:
                clipe.unlink(missing_ok=True)
                p = _rodar(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-t', str(segundos), '-i', url, '-c:v', 'libx264', '-preset', 'veryfast', '-c:a', 'aac', str(clipe)], 120)
            if p.returncode or not clipe.exists():
                clipe.unlink(missing_ok=True)
                raise ValueError('Não deu para ler o começo do vídeo (o link do Instagram pode ter expirado: rode o minerar_instagram de novo).')
        ref = _ref(clipe)
        audio = clipe.with_suffix('.mp3')
        fala = []
        if not audio.exists():
            _rodar(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', str(clipe), '-vn', '-ac', '1', '-ar', '16000', '-b:a', '48k', str(audio)], 60)
        if audio.exists() and audio.stat().st_size > 0:
            r = _whisper(audio, idioma, False, chave)
            r.raise_for_status()
            for s in r.json().get('segments') or []:
                if s.get('text'):
                    fala.append({'inicio': round(float(s.get('start') or 0), 2), 'fim': round(float(s.get('end') or 0), 2), 'texto': s['text']})
                if len(fala) >= trechos:
                    break
        tempos = [x['inicio'] for x in fala] or [round(segundos * i / 3, 2) for i in range(3)]
        out.update({'inicio_ref': ref, 'fala': fala, 'sem_fala': not fala,
                    'quadros': [{'tempo': t, 'como_ver': {'ferramenta': 'ver_quadros_video', 'video': ref, 'inicio': t, 'intervalo': 1, 'quantidade': 1}} for t in tempos]})
        put('receipts', f'inicio-{h}-{segundos}-{trechos}', {'conversa_id': _cid(), 'resultado': out})
        return out
    except Exception as exc:  # um vídeo que falha não derruba os outros
        return {**out, 'erro': str(exc)[:300]}


@mcp.tool()
def inicio_do_video(videos: list[dict], segundos: int = 20, trechos: int = 3, idioma: str = '') -> dict:
    """Só o começo de cada vídeo, para a triagem do nicho, sem baixar o vídeo inteiro: lê os primeiros `segundos`, transcreve (Whisper) e devolve os `trechos` primeiros trechos de fala, com o tempo de cada um, e o quadro do começo de cada trecho (abra com ver_quadros_video, como diz como_ver). videos: [{video_url, post_url, perfil}], até 20 por chamada (os video_url do ranquear_organico_instagram). idioma: o da fala (en, pt…); vazio detecta. Um vídeo que falha volta com erro, e os outros seguem."""
    def run():
        if not isinstance(videos, list) or not 1 <= len(videos) <= 20 or not all(isinstance(v, dict) and v.get('video_url') for v in videos):
            raise ValueError('videos: de 1 a 20 itens, cada um com video_url.')
        if not 5 <= segundos <= 60 or not 1 <= trechos <= 6:
            raise ValueError('segundos de 5 a 60; trechos de 1 a 6.')
        chave = os.getenv('OPENROUTER_API_KEY', '').strip()
        if not chave:
            raise ValueError('Ferramenta não configurada: falta a chave da OpenRouter no serviço.')
        from ferramentas_lote import _com_a_chamada
        um = _com_a_chamada(lambda v: _inicio_de_um(v, segundos, trechos, idioma, chave))
        with cf.ThreadPoolExecutor(min(6, len(videos))) as pool:
            resultados = list(pool.map(um, videos))
        return {'videos': resultados, 'total': len(resultados), 'com_erro': sum(1 for r in resultados if r.get('erro')),
                'decisao': ('A triagem é sua, vídeo a vídeo: o começo fala de alguma coisa do nicho? Decida pela fala; sem fala (sem_fala), ou na dúvida, '
                            'abra os quadros com ver_quadros_video e leia a legenda do post. Diga o motivo de cada um. Só o que foi lido e visto conta.')}
    return logged('inicio_do_video', {'videos': len(videos or [])}, run)
