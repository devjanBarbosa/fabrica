"""Render the approved VSL transcription; semantic editing belongs to Skill03."""
import math, re, subprocess, hashlib, json, copy, unicodedata
from pathlib import Path

def editorial_text(text, unfinished=()):
    """Typography only; contextual word corrections remain the reviewer's decision.

    unfinished contains zero-based paragraph indices identified during review.
    Do not infer a missing word, a proper name or a pause from an ASR timestamp.
    """
    paragraphs=re.split(r'\n\s*\n',text.strip()) if text.strip() else []
    if not isinstance(unfinished,(list,tuple)) or any(type(i) is not int or not 0<=i<len(paragraphs) for i in unfinished):
        raise ValueError('Parágrafo inconcluso inexistente')
    for i,para in enumerate(paragraphs):
        para=re.sub(r'[ \t]+',' ',para).strip()
        para=re.sub(r'\.{3,}', '…',para)
        para=re.sub(r' +([,;!?])',r'\1',para)
        para=re.sub(r'^([^\w]*)([^\W\d_])',lambda m:m[1]+m[2].upper(),para)
        if i in unfinished or para.endswith((',', ';')):
            para=para.rstrip('.,;!?… ')+ '…'
        paragraphs[i]=para
    return '\n\n'.join(paragraphs)

def prepare_blocks(blocks):
    if not isinstance(blocks,list) or not blocks: raise ValueError('Informe a lista de blocos da transcrição')
    result=copy.deepcopy(blocks)
    for block in result:
        if not isinstance(block,dict) or not isinstance(block.get('falas'),list): raise ValueError('Bloco sem lista de falas')
        for turn in block['falas']:
            if not isinstance(turn,dict) or not isinstance(turn.get('texto'),str): raise ValueError('Fala sem texto')
            turn['texto']=editorial_text(turn['texto'],turn.get('paragrafos_inconclusos',[]))
    return result


def stamp(t):
    return f"{int(t)//60:02d}:{t%60:05.2f}"

def source_parts(raw, turn):
    """Integers cover a whole segment; slices split a sentence across a block boundary."""
    for ref in turn['segmentos']:
        if type(ref) is not int and not isinstance(ref,dict): raise ValueError('Referência de segmento inválida')
        i=ref if type(ref) is int else ref.get('indice')
        if type(i) is not int or not 0<=i<len(raw): raise ValueError('Segmento inexistente')
        tokens=re.findall(r"\S+",raw[i]['texto'])
        start,end=(0,len(tokens)) if type(ref) is int else (ref.get('de'),ref.get('ate'))
        if type(start) is not int or type(end) is not int or not 0<=start<end<=len(tokens):
            raise ValueError('Recorte de segmento inválido')
        yield i,start,end,tokens

def turn_time(raw, turn):
    i,start,end,tokens=next(source_parts(raw,turn))
    return raw[i]['inicio'] if start==0 else raw[i]['inicio']+(raw[i]['fim']-raw[i]['inicio'])*start/len(tokens)

class ValidationIssue(ValueError):
    """Actionable, bounded feedback; never send the full transcript back on failure."""
    def __init__(self, code, message, *, block=None, **details):
        self.message=message
        self.retry_fingerprint=f'{code}:{block}'
        self.details={'codigo':code,'bloco_indice':block,**details}
        super().__init__(message+' '+json.dumps(self.details,ensure_ascii=False))


# --- a escrita do idioma (1.0.54, conferencias_da_dissecacao) --------------------------------------------------------------
# Na VSL do Wedrop (português), o Whisper devolveu os últimos 5 minutos em chinês (476 caracteres, C518–C539). A conferência
# conta as letras de cada trecho por escrita (latina, CJK, cirílica…): a escrita que não é a do idioma é alucinação, não fala.
# A escrita latina vale em todo idioma (nomes de marca, siglas). Idioma sem escrita conhecida aqui: não se confere.
ESCRITAS_DO_IDIOMA={'zh':{'CJK'},'ja':{'CJK','HIRAGANA','KATAKANA'},'ko':{'HANGUL','CJK'},'ru':{'CYRILLIC'},'uk':{'CYRILLIC'},
                    'bg':{'CYRILLIC'},'sr':{'CYRILLIC'},'ar':{'ARABIC'},'fa':{'ARABIC'},'ur':{'ARABIC'},'he':{'HEBREW'},
                    'el':{'GREEK'},'th':{'THAI'},'hi':{'DEVANAGARI'}}
IDIOMAS_LATINOS={'pt','en','es','fr','de','it','nl','pl','tr','sv','da','no','fi','ro','cs','hu','id','ms','vi','ca','gl','sk',
                 'hr','sl','lt','lv','et','tl','sw','af'}

def _escrita(ch):
    palavra=unicodedata.name(ch,'').split(' ',1)[0]
    return 'CJK' if palavra.startswith('CJK') else palavra

def letras_fora_da_escrita(texto, idioma):
    """(letras fora da escrita do idioma, letras no total), ou None quando o idioma não tem escrita conhecida aqui."""
    codigo=str(idioma or '').strip().lower().replace('_','-').split('-')[0]
    esperadas=ESCRITAS_DO_IDIOMA.get(codigo) or ({'LATIN'} if codigo in IDIOMAS_LATINOS else None)
    if esperadas is None:return None
    permitidas=esperadas|{'LATIN'}
    fora=total=0
    for ch in texto or '':
        if ch.isalpha():
            total+=1
            fora+=_escrita(ch) not in permitidas
    return fora,total

fracao_minima=.3

def fora_do_idioma(texto, idioma, minimo=5, fracao=fracao_minima):
    """O trecho está em outra escrita: pelo menos `minimo` letras de fora e `fracao` das letras. Uma palavra estrangeira
    citada numa frase não conta."""
    r=letras_fora_da_escrita(texto,idioma)
    return bool(r) and r[0]>=minimo and r[0]>=fracao*r[1]

def trechos_fora_do_idioma(segmentos, idioma):
    """Os trechos seguidos de segmentos ({inicio, fim, texto}) em outra escrita: [{inicio, fim, segmentos: [de, até], letras}]."""
    trechos=[]
    for i,s in enumerate(segmentos or []):
        texto=s.get('texto') if isinstance(s,dict) else None
        r=letras_fora_da_escrita(texto,idioma) if isinstance(texto,str) else None
        if not r or not r[0]:continue
        letras=r[0]
        # O segmento curto (um "没有.") só continua um trecho já aberto; sozinho, não abre.
        curto_seguido=trechos and trechos[-1]['segmentos'][1]==i-1 and letras>=fracao_minima*r[1]
        if not fora_do_idioma(texto,idioma) and not curto_seguido:continue
        if trechos and trechos[-1]['segmentos'][1]>=i-2:  # um segmento curto no meio não parte o trecho
            t=trechos[-1];t['segmentos'][1]=i;t['fim']=s.get('fim');t['letras']+=letras
        else:trechos.append({'inicio':s.get('inicio'),'fim':s.get('fim'),'segmentos':[i,i],'letras':letras})
    return trechos


def probe_duration(video):
    result=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(video)],check=True,capture_output=True,text=True,timeout=30)
    duration=float(json.loads(result.stdout)['format']['duration'])
    if not math.isfinite(duration) or duration<=0:raise ValueError('Duração da mídia indisponível; não estime os limites dos blocos.')
    return duration


def validate(raw, blocks, duration):
    if not isinstance(raw,list) or not raw or not isinstance(blocks,list) or not blocks: raise ValueError("Informe a fonte e os blocos identificados nela.")
    if type(duration) not in (int,float) or not math.isfinite(duration) or duration<=0: raise ValueError('Duração do vídeo inválida')
    for segment in raw:
        if not isinstance(segment,dict) or not isinstance(segment.get('texto'),str): raise ValueError('Fonte de transcrição inválida')
        if segment.get('falante') is not None and not isinstance(segment['falante'],str): raise ValueError('Identificador de voz da fonte inválido')
        a,b=segment.get('inicio'),segment.get('fim')
        if not all(type(v) in (int,float) and math.isfinite(v) for v in (a,b)) or a<0 or b<a or b>duration+.1:
            raise ValueError('Tempo da fonte inválido')
    seen=[]; previous=0;label_voices={}
    for block_index,block in enumerate(blocks):
        if not isinstance(block,dict): raise ValidationIssue('estrutura_do_bloco','Bloco inválido',block=block_index)
        a,b=block.get('inicio'),block.get('fim')
        if not all(type(v) in (int,float) and math.isfinite(v) for v in (a,b)): raise ValidationIssue('tempo_invalido','Tempo inválido',block=block_index)
        timing={'duracao_video_segundos':duration,'inicio_recebido':a,'fim_recebido':b,'inicio_esperado':previous,'tolerancia_segundos':.1}
        if abs(a-previous)>.1:raise ValidationIssue('fronteira_descontinua','Blocos com lacuna ou sobreposição: o início deve coincidir com o fim do bloco anterior.',block=block_index,**timing)
        if b<=a:raise ValidationIssue('intervalo_invalido','O fim do bloco precisa ser posterior ao início.',block=block_index,**timing)
        if b>duration+.1:raise ValidationIssue('fim_fora_video','Tempo fora do vídeo: use a duração medida, sem adivinhar.',block=block_index,fim_maximo=duration,**timing)
        previous=b
        if not isinstance(block.get('titulo'),str) or not block['titulo'].strip() or '\n' in block['titulo'] or '\r' in block['titulo']: raise ValidationIssue('estrutura_do_bloco','Título de bloco inválido',block=block_index)
        if not isinstance(block.get('falas'),list) or not block['falas']: raise ValidationIssue('estrutura_do_bloco','Bloco sem falas',block=block_index)
        for turn_index,turn in enumerate(block['falas']):
            def editorial_issue(message):
                return ValidationIssue('revisao_editorial',message,block=block_index,fala_indice=turn_index)
            if not isinstance(turn,dict): raise editorial_issue('Fala inválida')
            refs=turn.get('segmentos'); text=turn.get('texto'); speaker=turn.get('falante')
            if not isinstance(refs,list) or not refs or not isinstance(text,str) or not isinstance(speaker,str) or not speaker.strip() or '\n' in speaker or '\r' in speaker: raise editorial_issue("Fala sem fonte/texto/falante válido")
            pieces=[];source_voices=set()
            try:parts=list(source_parts(raw,turn))
            except (ValueError,KeyError,TypeError) as exc:raise editorial_issue(str(exc)) from exc
            for i,start,end,tokens in parts:
                if end-start==len(tokens):
                    if not a-.1<=raw[i]['inicio']<b+.1 or raw[i]['fim']>b+.1: raise editorial_issue("Fala atravessa a fronteira do bloco; use recortes de palavras para separar a transição")
                elif raw[i]['fim']<a-.1 or raw[i]['inicio']>=b+.1: raise editorial_issue('Recorte fora do bloco')
                pieces.append(' '.join(tokens[start:end]));seen.extend((i,k) for k in range(start,end))
                if raw[i].get('falante'): source_voices.add(raw[i]['falante'])
            reason=turn.get('motivo_falante')
            prior_voices=label_voices.get(speaker.strip(),set())
            merges_voices=len(source_voices)>1 or (prior_voices and source_voices-prior_voices)
            if merges_voices and (not isinstance(reason,str) or not reason.strip()):
                raise editorial_issue('Fala reúne identificadores de voz diferentes. Separe as intervenções; para corrigir a identificação, registre motivo_falante com a evidência observada.')
            label_voices.setdefault(speaker.strip(),set()).update(source_voices)
            if not text.strip() and not turn.get('motivo_correcao'): raise editorial_issue("Exclusão sem justificativa")
            norm=lambda value: re.findall(r"\w+",value.casefold())
            if norm(' '.join(pieces))!=norm(text) and not str(turn.get('motivo_correcao','')).strip(): raise editorial_issue("Mudança de palavras sem justificativa")
            if re.search(r'(?m)^\s*\[\d+(?:\.\d+)?[–-]\d',text): raise editorial_issue('Remova os marcadores técnicos e organize as unidades de fala em parágrafos')
            if any(len(re.findall(r"\w+",para))>100 for para in text.split('\n\n')):
                raise editorial_issue('Parágrafo longo: organize as unidades de fala segundo o Programa Ative, sem resumir')
    if abs(previous-duration)>.1:raise ValidationIssue('fim_incompleto','Mapa não cobre o vídeo completo. O último bloco deve terminar na duração medida, incluindo o trecho final sem fala.',block=len(blocks)-1,fim_recebido=previous,fim_esperado=duration,duracao_video_segundos=duration,tolerancia_segundos=.1)
    expected=[(i,k) for i,segment in enumerate(raw) for k in range(len(re.findall(r"\S+",segment['texto'])))]
    if seen!=expected:
        from collections import Counter
        counts=Counter(seen)
        missing=sorted({i for i,k in expected if (i,k) not in counts})
        repeated=sorted({i for (i,k),n in counts.items() if n>1})
        raise ValidationIssue('cobertura_da_fonte','Segmentos omitidos, duplicados ou reordenados',
                              segmentos_ausentes=missing[:20],segmentos_repetidos=repeated[:20],
                              orientacao='Corrija as referências dos blocos envolvidos; preserve cada palavra uma vez em ordem.')


def normalize_timing(raw, blocks, duration):
    """Repair mechanical limits only. Never repartition words or infer a block type.

    Retain a valid existing shared boundary. At a gap/overlap prefer the previous
    end only if both assigned sets of speech still fit; otherwise try the next
    start. If neither fits, leave it for localized editorial review. Word-slice
    timing is approximate: never derive new timestamps by interpolating words.
    """
    result=copy.deepcopy(blocks)
    if not result or type(duration) not in (int,float) or not math.isfinite(duration) or duration<=0:
        return result,[]
    # Corrupt source data is not a reason to fabricate corrected limits.
    try:
        for seg in raw:
            a,b=seg['inicio'],seg['fim']
            if not all(type(v) in (int,float) and math.isfinite(v) for v in (a,b)) or not 0<=a<=b<=duration+.1:
                return result,[]
        if not all(isinstance(b,dict) for b in result):return result,[]
        def fits(block,a,b):
            if not all(type(v) in (int,float) and math.isfinite(v) for v in (a,b)) or not 0<=a<b<=duration:return False
            if not block.get('falas'):return False
            for turn in block['falas']:
                parts=list(source_parts(raw,turn))
                if not parts:return False
                for i,start,end,tokens in parts:
                    if end-start==len(tokens):
                        if not a-.1<=raw[i]['inicio']<b+.1 or raw[i]['fim']>b+.1:return False
                    elif raw[i]['fim']<a-.1 or raw[i]['inicio']>=b+.1:return False
            return True
        result[0]['inicio']=0
        result[-1]['fim']=duration
        for i in range(1,len(result)):
            left,right=result[i-1],result[i]
            if left.get('fim')==right.get('inicio'):continue
            # Slice boundaries require editorial judgment; preserve the chosen cut.
            sliced=any(isinstance(ref,dict) for block in (left,right) for turn in block.get('falas',[]) for ref in turn.get('segmentos',[]))
            if sliced:continue
            for boundary in (left.get('fim'),right.get('inicio')):
                if fits(left,left.get('inicio'),boundary) and fits(right,boundary,right.get('fim')):
                    left['fim']=right['inicio']=boundary
                    break
    except (ValueError,KeyError,TypeError,AttributeError):
        return copy.deepcopy(blocks),[]
    changes=[{'bloco_indice':i,'campo':field,'antes':old.get(field),'depois':new.get(field)}
             for i,(old,new) in enumerate(zip(blocks,result)) for field in ('inicio','fim') if old.get(field)!=new.get(field)]
    return result,changes


def revision_of(blocks):
    return hashlib.sha256(json.dumps(blocks,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def patch_blocks(attempt, corrections, revision):
    """Optimistic replacement of selected blocks; untouched editorial work survives."""
    blocks=attempt.get('blocos')
    if not blocks or revision!=revision_of(blocks):raise ValueError('Organização mudou. Consulte novamente a base antes de aplicar correções.')
    if not isinstance(corrections,list) or not corrections:raise ValueError('Informe os blocos a corrigir')
    result=copy.deepcopy(blocks);seen=set()
    for item in corrections:
        if not isinstance(item,dict):raise ValueError('Correção inválida')
        index=item.get('indice')
        if type(index) is not int or not 0<=index<len(result) or index in seen or not isinstance(item.get('bloco'),dict):
            raise ValueError('Informe índice único e bloco completo para cada correção')
        seen.add(index);result[index]=copy.deepcopy(item['bloco'])
    return result

def navigation_blocks(markdown,blocks):
    sections=re.split(r'(?m)^## ',markdown)[1:]
    if len(sections)!=len(blocks): raise ValueError('Mapa divergente do documento')
    return [{'titulo':b['titulo'],'bloco':b['titulo'],'inicio':b['inicio'],'fim':b['fim'],
             'texto':section.partition('\n')[2].strip()} for b,section in zip(blocks,sections)]

def render(video, raw, blocks, duration, output, prefix):
    validate(raw,blocks,duration)
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    lines=['# Transcrição da VSL','', 'Texto organizado para leitura. Pontuação e parágrafos são edição; não recuperam o roteiro original. Falantes sem identificação comprovada permanecem numerados ou marcados como incertos.','']
    frames=[]
    for n,b in enumerate(blocks,1):
        paths=[]
        for suffix,t in [('inicio',b['inicio']),('leitura',b['inicio']+min(1.5,(b['fim']-b['inicio'])/2))]:
            target=output/f'{prefix}-{n:02d}-{suffix}.jpg'
            subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-ss',str(t),'-i',str(video),'-frames:v','1','-vf','scale=540:-2',str(target)],check=True,capture_output=True,timeout=60)
            if not target.exists() or target.stat().st_size==0: raise ValueError('Quadro não extraído')
            paths.append((target,t));frames.append({'bloco':n,'arquivo':target.name,'tempo':t})
        lines += [f"## {b['titulo']} — {stamp(b['inicio'])} a {stamp(b['fim'])}",'',f"![Abertura do bloco](/media/{paths[1][0].name})",'',f"*Quadro em {stamp(paths[1][1])}. [Quadro do início](/media/{paths[0][0].name}).*",'']
        last_speaker=None
        for turn in b['falas']:
            if turn['texto'].strip():
                t=turn_time(raw,turn)
                if turn['falante']!=last_speaker:
                    lines += [f"**{turn['falante']} · {stamp(t)}{' (aprox.)' if type(turn['segmentos'][0]) is dict else ''}**",'']
                lines += [turn['texto'].strip(),'']
                last_speaker=turn['falante']
    return '\n'.join(lines),frames
