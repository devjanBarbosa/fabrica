"""Durable, conversation-scoped media operations for the local MCP bridge.

Serviço de pesquisa (Etapa A): só a transcrição do YouTube do client/media_workflows.py do DerickAI 2.0.1 (a análise audiovisual do
Twelve Labs saiu). `c.DATA` virou `c.dados()`, a pasta da conversa que está chamando.
"""
from contextlib import contextmanager
import portable_lock as fcntl
import hashlib
import json
import os
import core as c
import media_providers as p


@contextmanager
def operation_lock(identity):
    with (c.dados() / 'executions' / (identity + '.lock')).open('a', encoding='utf-8') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def identity(*parts):
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:40]


def credential(name):
    key = os.getenv(name)
    if not key:
        raise ValueError('Credencial da ferramenta não configurada no ambiente local.')
    return key


def transcribe(cid, pid, eid, video, idioma):
    vid = p.youtube_id(video)
    name = 'yt-' + identity(cid, vid, idioma)
    with operation_lock(name):
        record = c.get('receipts', name)
        if record is None:
            record = {'id': name, 'conversa_id': cid, 'em': c.now(), 'fonte': 'TranscriptAPI',
                      'url': 'https://www.youtube.com/watch?v=' + vid, 'idioma_solicitado': idioma,
                      **p.youtube_transcript(credential('TRANSCRIPTAPI_API_KEY'), vid, idioma)}
            c.put('receipts', name, record)
        segs = record['segmentos']
        text = '# Transcrição do vídeo\n\nFonte: ' + record['url'] + '\n\nIdioma retornado: ' + str(record['idioma_retornado'])
        text += '\n\nFonte de legendas/transcrição; sem observação visual.\n\n'
        text += '\n\n'.join(f"[{s['inicio']:.2f}–{s['fim']:.2f}] {s['texto']}" for s in segs)
        doc = c.save_doc(cid, pid, name + '.md', text, 'Transcrição do vídeo')
        c.event(eid, 'artefato', doc)
        return {'salvo': True, 'documento': doc, 'video_id': vid, 'idioma_retornado': record['idioma_retornado'],
                'total_segmentos': len(segs), 'visual_analisado': False, 'recibo_id': name,
                'observacao': 'Transcrição integral salva no documento. Leia com ler_arquivo até completo=true. A transcrição não é análise visual.'}
