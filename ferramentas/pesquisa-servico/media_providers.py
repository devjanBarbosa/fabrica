"""Provider clients; authentication never leaves the request headers.

Serviço de pesquisa (Etapa A): só a parte do YouTube (TranscriptAPI) do client/media_providers.py do DerickAI 2.0.1. A do Twelve Labs
saiu (decisão de Derick, 30/11). O endereço da TranscriptAPI vem de enderecos.py.
"""
import json
import math
import re
from urllib.parse import urlparse, parse_qs
import httpx
import enderecos


def request_json(method, url, key, *, provider, **kwargs):
    headers = {'Authorization': 'Bearer ' + key} if provider == 'transcript' else {'x-api-key': key}
    headers.update(kwargs.pop('headers', {}))
    try:
        r = httpx.request(method, url, headers=headers, timeout=kwargs.pop('timeout', enderecos.TEMPO_DO_SERVIDOR_S), **kwargs)  # o efetivo da origem (enderecos.py)
    except httpx.RequestError:
        raise ValueError('O serviço não confirmou a resposta. O estado salvo permite retomar sem declarar sucesso.') from None
    try:
        data = r.json()
    except ValueError:
        raise ValueError(f'O serviço retornou HTTP {r.status_code} sem JSON válido.') from None
    if r.status_code >= 400:
        reason = str(data.get('detail') or data.get('error') or data.get('message') or data.get('code') or 'requisição recusada') if isinstance(data, dict) else 'requisição recusada'
        raise ValueError(f'Serviço respondeu HTTP {r.status_code}: ' + reason.replace(key, '[redigido]')[:500])
    if not isinstance(data, dict):
        raise ValueError('O serviço retornou formato inesperado.')
    return data


def youtube_id(value):
    if re.fullmatch(r'[A-Za-z0-9_-]{11}', value):
        return value
    u = urlparse(value)
    host = (u.hostname or '').lower()
    if host in ('youtu.be', 'www.youtu.be'):
        value = u.path.strip('/').split('/')[0]
    elif host in ('youtube.com', 'www.youtube.com', 'm.youtube.com'):
        value = parse_qs(u.query).get('v', [''])[0] or u.path.strip('/').split('/')[-1]
    else:
        raise ValueError('Informe URL ou ID de um vídeo do YouTube.')
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}', value):
        raise ValueError('ID de vídeo YouTube inválido.')
    return value


def youtube_info(key, video):
    return request_json('GET', enderecos.url('transcriptapi', '/api/v2/youtube/info'), key,
                        provider='transcript', params={'video_url': youtube_id(video)})


def youtube_transcript(key, video, idioma=''):
    params = {'video_url': youtube_id(video), 'format': 'json', 'include_timestamp': 'true', 'send_metadata': 'true'}
    if idioma:
        params['language'] = idioma
    data = request_json('GET', enderecos.url('transcriptapi', '/api/v2/youtube/transcript'), key, provider='transcript', params=params)
    if not data.get('transcript'):
        raise ValueError('Nenhuma transcrição retornada. Não equivale a vídeo sem fala.')
    segments = []
    for s in data['transcript']:
        start, duration = s.get('start'), s.get('duration')
        if not isinstance(start, (int, float)) or not isinstance(duration, (int, float)) or not math.isfinite(start + duration) or start < 0 or duration < 0 or not isinstance(s.get('text'), str):
            raise ValueError('A transcrição contém segmentos sem texto ou minutagem válida; não inventar tempos.')
        segments.append({'inicio': start, 'fim': start + duration, 'texto': s['text'], 'visual': 'Não observado: fonte de legendas/transcrição.'})
    return {'original': data, 'segmentos': segments, 'idioma_retornado': data.get('language'), 'video_id': params['video_url']}
