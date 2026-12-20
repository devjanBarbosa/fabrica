"""Os vídeos únicos dos anúncios de VSL: ferramenta do ScaleBrain (não vem do DerickAI), para a etapa do pacote da trilha
Pesquisa de anúncios de VSL (skill fabrica/skills/anuncios-vsl-pacote; plano em docs/referencia/migracao-anuncios-derickai-v3.md,
seção 9.5).

Na biblioteca de anúncios da Meta, o mesmo vídeo costuma estar em vários anúncios do mesmo anunciante ("N anúncios usam este
criativo"); a coleta traz isso em collation_id e collation_count. A ferramenta lê as coletas desta conta (coletar_anuncios_meta
ou coletar_anuncios_lote, sem rodar o ator de novo), fica só com os anúncios ativos que têm vídeo e devolve um vídeo por
criativo, com quantos anúncios ativos o usam e há quantos dias ele está no ar. É o que se baixa e se transcreve: o mesmo arquivo
não é baixado várias vezes, e a repetição vira contagem (sinal de performance).
"""
import hashlib
import json
import re
from datetime import datetime, timezone
from urllib.parse import urlparse

from core import *  # noqa: F401,F403  save_doc, event
from local_tools import mcp, logged, _cid, _pid, _eid


def _video_url(snap):
    for v in (snap.get('videos') or []) + [c for c in (snap.get('cards') or []) if isinstance(c, dict)]:
        if isinstance(v, dict) and (v.get('video_hd_url') or v.get('video_sd_url')):
            return v.get('video_hd_url') or v.get('video_sd_url')
    return ''


def _texto(snap):
    b = snap.get('body')
    return str((b.get('text') if isinstance(b, dict) else b) or '').strip()


def _dominio(url):
    h = (urlparse(url).hostname or '').lower()
    return h[4:] if h.startswith('www.') else h


def videos_unicos(itens, agora=None):
    """Sem rede (os testes chamam direto). itens: os anúncios crus da coleta da Meta. Devolve (videos, operacoes)."""
    agora = agora or datetime.now(timezone.utc)
    por_video, ops = {}, {}
    for a in itens:
        if not isinstance(a, dict):
            continue
        snap = a.get('snapshot') if isinstance(a.get('snapshot'), dict) else {}
        page = str(a.get('page_id') or snap.get('page_id') or '')
        nome = str(a.get('page_name') or snap.get('page_name') or '').strip()
        op = ops.setdefault(page or nome, {'operacao': nome, 'page_id': page, 'anuncios_ativos': 0, 'com_video': 0, 'videos_unicos': 0})
        if not a.get('is_active'):
            continue
        op['anuncios_ativos'] += 1
        url = _video_url(snap)
        if not url:
            continue
        op['com_video'] += 1
        chave = str(a.get('collation_id') or '') or hashlib.sha256(url.split('?')[0].encode()).hexdigest()[:16]
        vid = re.sub(r'[^A-Za-z0-9_-]', '', chave)[:40]
        v = por_video.setdefault(vid, {'video_id': vid, 'operacao': nome, 'page_id': page, 'ad_ids': [], 'colecao': 0,
                                       'inicio': None, 'video_url': url, 'destino': '', 'texto_do_feed': ''})
        aid = str(a.get('ad_archive_id') or a.get('ad_id') or '')
        if aid and aid not in v['ad_ids']:
            v['ad_ids'].append(aid)
        n = a.get('collation_count')
        v['colecao'] = max(v['colecao'], n if isinstance(n, int) else 1)
        ini = a.get('start_date')
        if isinstance(ini, (int, float)) and (v['inicio'] is None or ini < v['inicio']):
            v['inicio'] = ini
        v['destino'] = v['destino'] or str(snap.get('link_url') or a.get('link_url') or '')
        v['texto_do_feed'] = v['texto_do_feed'] or _texto(snap)[:300]
    videos = []
    for v in por_video.values():
        ativos = max(v['colecao'], len(v['ad_ids']))
        dias = int((agora - datetime.fromtimestamp(v['inicio'], timezone.utc)).days) if v['inicio'] else None
        videos.append({'video_id': v['video_id'], 'operacao': v['operacao'], 'page_id': v['page_id'], 'funil': _dominio(v['destino']),
                       'anuncios_ativos': ativos, 'dias_no_ar': dias, 'ad_ids': v['ad_ids'][:10], 'video_url': v['video_url'],
                       'destino': v['destino'], 'texto_do_feed': v['texto_do_feed']})
        ops[v['page_id'] or v['operacao']]['videos_unicos'] += 1
    videos.sort(key=lambda x: (-x['anuncios_ativos'], -(x['dias_no_ar'] or 0)))
    return videos, sorted(ops.values(), key=lambda o: -o['anuncios_ativos'])


def _itens_da_coleta(coleta_id):
    from pesquisa_gateway import pesquisar
    itens, inicio = [], 0
    while True:
        d = pesquisar('meta', {'coleta_id': coleta_id, 'inicio': inicio})
        itens += d.get('itens') or []
        prox = d.get('proximo_inicio')
        if prox is None or prox == inicio or not d.get('itens'):
            return itens, d.get('estado'), bool(d.get('completo'))
        inicio = prox


@mcp.tool()
def videos_dos_anuncios(coleta_ids: list[str], page_ids: list[str] | None = None, max_por_operacao: int = 0) -> dict:
    """Um vídeo por criativo, a partir das coletas da biblioteca de anúncios desta conta (coletar_anuncios_meta ou coletar_anuncios_lote): só anúncios ativos com vídeo; cada vídeo com quantos anúncios ativos o usam (o "N anúncios usam este criativo" da Meta), há quantos dias está no ar, a operação, o funil (domínio do destino) e o link do vídeo. page_ids filtra os anunciantes; max_por_operacao (0 = todos) limita os vídeos de cada um, os mais usados primeiro. Devolve também as listas prontas para baixar_midia e beat_video. O link do vídeo expira: baixe logo."""
    def run():
        if not coleta_ids or not isinstance(coleta_ids, list) or len(coleta_ids) > 30:
            raise ValueError('coleta_ids: de 1 a 30 coletas da biblioteca de anúncios.')
        if not 0 <= max_por_operacao <= 200:
            raise ValueError('max_por_operacao: de 0 a 200.')
        itens, pendentes = [], []
        for cid in coleta_ids:
            got, estado, completo = _itens_da_coleta(str(cid))
            itens += got
            if not completo:
                pendentes.append({'coleta_id': cid, 'estado': estado})
        if page_ids:
            alvo = {str(p) for p in page_ids}
            itens = [a for a in itens if str(a.get('page_id') or (a.get('snapshot') or {}).get('page_id') or '') in alvo]
        videos, ops = videos_unicos(itens)
        if max_por_operacao:
            conta, ficam = {}, []
            for v in videos:  # já vêm do mais usado para o menos usado
                conta[v['page_id']] = conta.get(v['page_id'], 0) + 1
                if conta[v['page_id']] <= max_por_operacao:
                    ficam.append(v)
            videos = ficam
        linhas = ['| Operação | Anúncios ativos | Com vídeo | Vídeos únicos |', '|---|---|---|---|']
        linhas += [f"| {o['operacao']} | {o['anuncios_ativos']} | {o['com_video']} | {o['videos_unicos']} |" for o in ops]
        texto = (f'# Vídeos únicos dos anúncios ({len(videos)} vídeos, {len(itens)} anúncios lidos)\n\n' + '\n'.join(linhas) + '\n\n'
                 + '\n'.join(f"- {v['video_id']}: {v['operacao']}, {v['anuncios_ativos']} anúncios ativos, {v['dias_no_ar']} dias no ar, {v['funil']}" for v in videos) + '\n')
        estado_doc = 'parcial' if pendentes else 'concluido'
        sufixo = hashlib.sha256(json.dumps(sorted(map(str, coleta_ids))).encode()).hexdigest()[:8]
        doc = save_doc(_cid(), _pid(), 'videos-unicos-' + sufixo + '.md', texto, 'Vídeos únicos dos anúncios', estado_doc)
        event(_eid(), 'artefato', doc)
        lista_baixar = [{'ad_id': v['video_id'], 'url': v['video_url'], 'tipo': 'video', 'nome': 'video'} for v in videos]
        lista_beat = [{'ad_id': v['video_id'], 'video': f"{v['video_id']}/video.mp4"} for v in videos]
        # 04/12 (caso da conta Julia, 440 vídeos): com centenas de vídeos, o resultado passa de 900 mil caracteres e vira recibo, e o modelo
        # não consegue regravar as listas lendo o recibo em partes. As três listas vão também como documentos da conversa, em JSON puro, que a
        # máquina já recebe sozinha (trilhas.trazerDocsDoServico): lá, basta copiar. O documento leva .md no nome porque o save_doc e a
        # sincronização só aceitam .md; o conteúdo é o JSON exato.
        arquivos_json = {}
        for nome, alvo, dados_lista, titulo in (('lista-videos-unicos', 'videos-unicos.json', videos, 'Lista dos vídeos únicos (JSON)'),
                                                ('lista-baixar', 'baixar.json', lista_baixar, 'Lista para baixar_midia (JSON)'),
                                                ('lista-beat-video', 'beat-video-lista.json', lista_beat, 'Lista para beat_video (JSON)')):
            d = save_doc(_cid(), _pid(), f'{nome}-{sufixo}.md', json.dumps(dados_lista, ensure_ascii=False, indent=1), titulo, estado_doc)
            arquivos_json[alvo] = d['referencia']
        return {'videos': videos, 'operacoes': ops, 'total_videos': len(videos), 'anuncios_lidos': len(itens), 'pendentes': pendentes,
                'documento': doc, 'arquivos_json': arquivos_json,
                'lista_baixar_midia': lista_baixar,
                'lista_beat_video': lista_beat,
                'proximo_passo': ('As três listas já estão salvas em JSON puro como documentos desta conversa (arquivos_json: o nome do arquivo a gravar → '
                                  'o documento). Na máquina, os documentos ficam na pasta espelho do serviço (docs/<documento>): copie cada um para '
                                  'coletas/<nome> em vez de regravar o conteúdo. Depois baixe já (baixar_midia), e então beat_video, video_pack e familias_anuncios.')}
    return logged('videos_dos_anuncios', {'coletas': len(coleta_ids or [])}, run)
