"""Deterministic collection limits; relevance decisions require cited human/LLM review."""
from collections import defaultdict
from urllib.parse import urlsplit,parse_qs,urlencode


def normalize_comments(rows):
    """Apidojo response, preserving original IDs/text and relative publication labels."""
    normalized=[]
    for position,row in enumerate(rows):
        source=row.get('inputSource','')
        url=urlsplit(source)
        vid=parse_qs(url.query).get('v',[None])[0]
        if url.hostname=='youtu.be':vid=url.path.strip('/')
        if url.hostname in ('youtube.com','www.youtube.com') and url.path.startswith(('/shorts/','/live/')):vid=url.path.split('/')[2]
        if url.hostname not in ('youtube.com','www.youtube.com','youtu.be') or not vid or not row.get('id') or not row.get('text'):
            raise ValueError('Comentário sem identidade/fonte original: preservar bruto e declarar lacuna.')
        author=row.get('author') or {}
        normalized.append({'id':row['id'],'video_id':vid,'text':row['text'],
                           'author_id':author.get('id'),'author_name':author.get('name'),
                           'fonte':'https://www.youtube.com/watch?'+urlencode({'v':vid,'lc':row['id']}),
                           'published_label':row.get('publishedTime'),'position':position,
                           'likes_raw':row.get('likeCount'),'source_original':source})
    return normalized


def select_videos(searches):
    if len(searches) != 20 or len({s['keyword'] for s in searches}) != 20:
        raise ValueError('São necessárias 20 keywords distintas; falhas entram como buscas parciais.')
    eligible = []
    origins = defaultdict(list)
    for search in searches:
        rows = []
        for video in search.get('videos', []):
            vid = video.get('id')
            if not vid:
                continue
            if search['keyword'] not in origins[vid]:
                origins[vid].append(search['keyword'])
            # A native date filter alone does not excuse a known out-of-period row.
            if (video.get('pertinente') is True and video.get('periodo_valido') is True
                    and video.get('mercado_compativel') is True and video.get('motivo')
                    and isinstance(video.get('views'), (int, float))
                    and not isinstance(video['views'], bool)):
                rows.append(video)
        eligible.append(rows)
    any_normal = any(v['views'] >= 50000 for rows in eligible for v in rows)
    complete = all(s.get('esgotada') is True and s.get('estado') == 'SUCCEEDED' for s in searches)
    exception = complete and not any_normal
    floor = 5000 if exception else 50000
    selected, seen, coverage = [], set(), []
    for search, rows in zip(searches, eligible):
        new, duplicates = [], set()
        for video in sorted(rows, key=lambda v: (-v['views'], v['id'])):
            if video['views'] < floor:
                continue
            if video['id'] in seen:
                duplicates.add(video['id'])
                continue
            seen.add(video['id'])
            new.append(video['id'])
            selected.append({**video, 'keywords': origins[video['id']], 'keyword_selecao': search['keyword']})
            if len(new) == 6:
                break
        coverage.append({'keyword': search['keyword'], 'novos': new, 'duplicados': sorted(duplicates),
                         'faltam': 6-len(new), 'estado': search.get('estado'),
                         'busca_esgotada': search.get('esgotada') is True})
    return {'videos': selected, 'cobertura': coverage, 'piso_views': floor,
            'excecao_ativada': exception, 'buscas_esgotadas': complete,
            'observacao': 'Relevância, período e mercado são decisões com evidência; contagem não comprova avatar.'}


def select_comments(comments, reviews):
    """Comments arrive in source TOP_COMMENTS order. Never use likes to reorder them."""
    seen, texts, selected, rejected, pending = set(), set(), [], [], []
    for row in comments:
        cid, video = row.get('id'), row.get('video_id')
        if not cid or not video or not row.get('text'):
            pending.append({'id': cid, 'motivo': 'fonte ou texto ausente'})
            continue
        key = (video, cid)
        # Two different people can legitimately write the same wish. Only collapse
        # repeated wording from the same identifiable author (or the same source ID).
        text_key = (row.get('author_id') or cid, ' '.join(row['text'].casefold().split()))
        if key in seen or text_key in texts:
            continue
        seen.add(key)
        texts.add(text_key)
        review = reviews.get(cid, {})
        if not isinstance(review.get('util'), bool) or not review.get('motivo'):
            pending.append({'id': cid, 'motivo': 'revisão de conteúdo pendente'})
            continue
        if review['util'] is False:
            rejected.append({'id': cid, 'motivo': review['motivo']})
            continue
        if sum(r['video_id'] == video for r in selected) < 10:
            selected.append({**row, 'motivo': review['motivo']})
    counts = defaultdict(int)
    for row in selected:
        counts[row['video_id']] += 1
    return {'comentarios': selected, 'descartados': rejected, 'pendentes': pending,
            'contagens': dict(counts), 'observacao': 'Ausência de dez úteis exige ampliar coleta ou declarar limite; não preencher.'}


def summarize_groups(comments, groups):
    lookup = {r['id']: r for r in comments}
    result = []
    for group in groups:
        ids = list(dict.fromkeys(group['comentario_ids']))
        if any(cid not in lookup for cid in ids):
            raise ValueError('Grupo referencia comentário não coletado/aceito.')
        rows = [lookup[cid] for cid in ids]
        result.append({**group, 'comentario_ids': ids, 'ocorrencias': len(ids),
                       'autores_identificados': len({r['author_id'] for r in rows if r.get('author_id')}),
                       'autoria_desconhecida': sum(not r.get('author_id') for r in rows),
                       'videos': len({r['video_id'] for r in rows}),
                       'classificacao': 'padrao_na_amostra' if len(ids) >= 5 else 'isolado'})
    return result
