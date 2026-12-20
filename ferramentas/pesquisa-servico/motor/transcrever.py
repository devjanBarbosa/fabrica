"""Transcrição: todas as partes de áudio ao Whisper large-v3-turbo ao mesmo tempo, com tempo por palavra e por segmento.

Portado de `derick-ai-mcp/system/releases/derickai-1.0.50/medicao/transcrever_rapido.py` (passo 3 e 4). O cliente já baixou,
extraiu o áudio (mono 16 kHz, MP3 32 kbps) e cortou as partes; o servidor só transcreve. Os tempos absolutos vêm da posição da
parte (`inicio_s`, que o cliente manda; sem ele, `indice × 300 s`, como no original).
"""
import base64, concurrent.futures as cf, threading
from collections import Counter
from .chamadas import AUDIO_USD_POR_PARTE

MODELO = 'openai/whisper-large-v3-turbo'
SEGUNDOS_POR_PARTE = 300
IDIOMAS = {'english': 'en', 'portuguese': 'pt', 'spanish': 'es', 'french': 'fr', 'german': 'de', 'italian': 'it',
           'dutch': 'nl', 'polish': 'pl', 'russian': 'ru', 'japanese': 'ja', 'chinese': 'zh', 'korean': 'ko', 'arabic': 'ar',
           'turkish': 'tr', 'hindi': 'hi', 'swedish': 'sv', 'danish': 'da', 'norwegian': 'no', 'finnish': 'fi', 'greek': 'el'}


def codigo_idioma(v):
    v = str(v or '').strip().lower()
    if not v:
        return ''
    if v in IDIOMAS:
        return IDIOMAS[v]
    return v.split('-')[0].split('_')[0][:3]


def idioma_principal(partes, res):
    """O idioma da maior parte do áudio (pela duração), como o Whisper o detectou em cada parte."""
    idiomas = Counter()
    for p, d in zip(partes, res):
        lang = codigo_idioma(d.get('language'))
        if lang:
            idiomas[lang] += float(d.get('duration') or 0) or 1
    return idiomas.most_common(1)[0][0] if idiomas else ''


def _refazer_partes_em_outro_idioma(ctx, partes, res, progresso):
    """O Whisper detecta o idioma parte a parte e, num trecho com música ou ruído, erra o idioma e escreve a fala traduzida (a VSL
    do Wedrop, 15/10/2026: a parte dos 35:00 em diante, em português, saiu em chinês, toda vez). A parte cujo idioma difere do
    idioma principal do áudio é transcrita de novo com o idioma principal informado. Se a nova chamada falhar, ou voltar de novo
    em outro idioma, fica a resposta original: a correção nunca derruba o preparo."""
    principal = idioma_principal(partes, res)
    divergentes = [i for i, d in enumerate(res) if principal and codigo_idioma(d.get('language')) not in ('', principal)]
    if not divergentes:
        return res
    progresso(f'Transcrevendo de novo {len(divergentes)} parte(s) que saíram em outro idioma')
    res = list(res)
    for i in divergentes:
        p = partes[i]
        corpo = {'model': MODELO, 'input_audio': {'data': base64.b64encode(p['dados']).decode(), 'format': p['formato']},
                 'response_format': 'verbose_json', 'timestamp_granularities': ['word', 'segment'], 'language': principal}
        try:
            d = ctx.chamar('audio', corpo, f"transcricao parte {p['indice']:02d} em {principal}", tentativas=2,
                           estimativa=AUDIO_USD_POR_PARTE, espera=lambda t, e: 2 * 2 ** t)
        except Exception as e:
            if e is getattr(ctx, 'parar', None):  # chave bloqueada ou teto de custo: o preparo para, como nas outras chamadas
                raise
            continue
        if codigo_idioma(d.get('language')) in ('', principal) and ((d.get('text') or '').strip() or d.get('segments')):
            res[i] = d
    return res


def transcrever(ctx, partes, progresso=lambda texto: None):
    """partes: [{'indice', 'inicio_s', 'formato', 'dados' (bytes)}], na ordem. Devolve a transcrição com tempos absolutos."""
    feitas, lock = [0], threading.Lock()
    progresso(f'Transcrevendo o áudio: {len(partes)} partes ao mesmo tempo')

    def uma(p):
        corpo = {'model': MODELO, 'input_audio': {'data': base64.b64encode(p['dados']).decode(), 'format': p['formato']},
                 'response_format': 'verbose_json', 'timestamp_granularities': ['word', 'segment']}
        d = ctx.chamar('audio', corpo, f"transcricao parte {p['indice']:02d}", tentativas=3,
                       estimativa=AUDIO_USD_POR_PARTE, espera=lambda t, e: 2 * 2 ** t)
        with lock:
            feitas[0] += 1
            n = feitas[0]
        progresso(f'Transcrevendo o áudio: {n} de {len(partes)} partes prontas')
        return d

    with cf.ThreadPoolExecutor(max(1, min(len(partes), 24))) as ex:
        res = list(ex.map(uma, partes))
    res = _refazer_partes_em_outro_idioma(ctx, partes, res, progresso)

    segmentos, palavras, idiomas, duracao = [], [], Counter(), 0.0
    for p, d in zip(partes, res):
        off = float(p['inicio_s'])
        dur = float(d.get('duration') or 0)
        duracao = max(duracao, off + dur)
        lang = codigo_idioma(d.get('language'))
        if lang:
            idiomas[lang] += dur or 1
        segs = d.get('segments') or []
        if segs:
            for s in segs:
                t = (s.get('text') or '').strip()
                if t:
                    segmentos.append({'inicio': round(off + float(s.get('start', 0) or 0), 2),
                                      'fim': round(off + float(s.get('end', 0) or 0), 2), 'texto': t})
        elif (d.get('text') or '').strip():
            segmentos.append({'inicio': round(off, 2), 'fim': round(off + dur, 2), 'texto': d['text'].strip()})
        for w in d.get('words') or []:
            palavra = (w.get('word') or '').strip()
            if palavra:
                palavras.append({'inicio': round(off + float(w.get('start', 0) or 0), 2),
                                 'fim': round(off + float(w.get('end', 0) or 0), 2), 'palavra': palavra})
    texto = '\n'.join(s['texto'] for s in segmentos)
    return {'segmentos': segmentos, 'palavras': palavras, 'texto': texto,
            'idioma': idiomas.most_common(1)[0][0] if idiomas else '', 'duracao_s': round(duracao, 1)}

