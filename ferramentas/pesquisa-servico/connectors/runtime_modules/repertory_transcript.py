"""Require the reviewed transcript rather than silently indexing an ASR draft."""
import hashlib,re,json,logging
from pathlib import Path

def digest(text):return hashlib.sha256(text.encode()).hexdigest()

def _receipt(path):
    try:
        record=json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(record,dict):raise ValueError('Recibo não é um objeto')
        return record
    except (OSError,ValueError):
        logging.getLogger(__name__).warning('Recibo de transcrição ilegível: %s',path.name)
        return {}

def approved_transcript(data,text,allowed_conversations,existing=None):
    # Existing approved imports (including the user's Murcha-Barriga) remain editable.
    text_sha=digest(text)
    for path in (Path(data)/'transcriptions').glob('*-entrega.json'):
        record=_receipt(path)
        if record.get('conversa_id') in allowed_conversations and record.get('sha256')==text_sha:
            for frame in record['quadros']:
                image=Path(data)/'media'/frame['arquivo']
                if not image.is_file() or not image.stat().st_size:raise ValueError('Quadro da transcrição indisponível; refaça a finalização')
            return record
    if existing and text==existing.get('transcricao_markdown') and existing.get('blocos'):
        sections=re.split(r'(?m)^## ',text)[1:]
        if sections and all(re.search(r'!\[[^\]]*\]\((?:/media/|rgmedia:)[^)]+\)',part) for part in sections):
            return {'blocos':existing['blocos'],'video':existing.get('video') or existing.get('video_url'),'legado_preservado':True}
    sources=[]
    for path in (Path(data)/'transcriptions').glob('*.json'):
        record=_receipt(path)
        if record.get('conversa_id') in allowed_conversations and record.get('segmentos'):
            sources.append(path.stem)
    raise ValueError('Transcrição ainda não finalizada. Não indexar texto bruto ou somente trechos. '
        'Leia a Skill03, organize o texto integral como o Programa Ative e chame finalizar_ficha_transcricao_vsl '
        'com os blocos, falas e segmentos da fonte. Use o documento retornado em transcricao_documento_id. '
        'Fontes disponíveis: '+', '.join(sources))

def capture_cover(data,cid,url,browser_factory=None):
    # A cover must not consume one of the researcher's two interactive session slots.
    if browser_factory is None:
        from research_browser import ResearchBrowser
        browser_factory=ResearchBrowser
    browser=browser_factory(Path(data)/'research-captures'/cid)
    try:
        result=browser.call('open',url=url,locale='pt-BR')
        if result.get('http_inicial') and result['http_inicial']>=400:raise ValueError('Página não respondeu com sucesso')
        return result['captura']
    finally:browser.call('close_all')
