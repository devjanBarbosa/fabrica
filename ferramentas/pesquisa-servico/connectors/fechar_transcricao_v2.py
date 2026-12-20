"""Fecha a transcrição da VSL no formato da 1.0.49 sem o modelo (1.0.50, contrato seção 5.2).

Entrada: o resultado do motor (`GET /motor/jobs/{id}` → `resultado`): as palavras com tempo do Whisper, a transcrição
organizada (no idioma original), a traduzida (mesmas linhas, ou nula) e a dividida (o texto final com os títulos dos blocos).

- Cada linha da organizada recebe início e fim pelas palavras com tempo. A organização não muda palavras (só pontuação e quebras;
  as poucas correções de grafia são toleradas pelo alinhamento por sequência). Na tradução, cada linha usa o tempo da linha
  original de mesmo número.
- Os blocos da divisão (V3j) viram os blocos da transcrição fechada; cada linha de fala é uma unidade da fonte, e as falas
  seguem quem fala. O documento sai pelo mesmo `vsl_transcription.render` da 1.0.49 (com os quadros), e por isso passa pela
  mesma validação e é aceito pelo repertório como transcrição aprovada.
- O esqueleto (construções C001…) segue `esqueleto_da_ficha.py` do vault, com o tempo de cada construção.
"""
import difflib
import re
import unicodedata

# ---------------------------------------------------------------------------------------------------------------------
# Leitura do texto no formato de copy (porte de derick-ai-mcp/system/tools/esqueleto_da_ficha.py)

SPK = [re.compile(r"^\*\*\\?\[(Speaker \d+)\\?\]\s*[一—-]\s*(.+?):\*\*\s*$"),        # **\[Speaker 1\] 一 Nome:**
       re.compile(r"^\*\*(Speaker \d+)\s*\\?\[(.+?)\\?\]\s*:?\s*\*\*\s*:?\s*$"),     # **Speaker 1 \[Apresentadora\] **
       re.compile(r"^\*\*\\?\[\s*([^\]\\]+?)\s*\\?\]\*\*\s*$"),                 # **\[Juliana\]**
       re.compile(r"^\*\*([A-ZÁÉÍÓÚÂÊÔÃÕÇ][^*\[\]:]{1,40}):\*\*\s*$")]           # **Médico:**
NOTA = re.compile(r"foto|inserir|colocar|print|v[ií]deo|cumprimentam|^headline|^fonte|^c$|^\?$", re.I)
DEP = re.compile(r"^(depoimento|dep\.?\s*\d*)", re.I)
H1 = re.compile(r"^#\s+(.*)$")
H2 = re.compile(r"^(?:\d+\.\s*)?##+\s+(.*)$")


def limpa(s):
    return re.sub(r"\\([!$\[\]&*_#().+-])", r"\1", s).strip()


def titulo_limpo(s):
    """'**01\\. Leads**' → 'Leads'; '**5.1. Discovery Story of Solution**' → 'Discovery Story of Solution'."""
    t = limpa(re.sub(r"\*", "", s))
    return re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", t).strip() or t


def marca_de_falante(s):
    """(id, papel) quando a linha inteira é a marca de quem fala; ('nota', None) para nota de produção; None se é fala."""
    for rx in SPK:
        m = rx.match(s)
        if m:
            if m.lastindex == 2:
                ident, papel = limpa(m.group(1)), limpa(m.group(2))
            else:
                ident, papel = limpa(m.group(1)), None
            alvo = ident + ' ' + (papel or '')
            if NOTA.search(alvo.strip()):
                return ('nota', None)
            if DEP.match(ident):
                return ('depoimento', ident)
            return (ident, papel)
    return None


def linhas_nao_vazias(texto):
    return [l.strip() for l in (texto or '').split('\n') if l.strip() and l.strip() != '---']


# ---------------------------------------------------------------------------------------------------------------------
# Tempo de cada linha pelas palavras do Whisper

def _tokens(texto):
    return re.findall(r"\w+", unicodedata.normalize('NFKC', texto or '').casefold())


def palavras_dos_segmentos(segmentos):
    """Sem palavras com tempo, reparte o tempo de cada segmento entre as palavras pelo tamanho (aproximado)."""
    saida = []
    for s in segmentos or []:
        toks = str(s.get('texto') or s.get('text') or '').split()
        a, b = float(s.get('inicio', s.get('start', 0)) or 0), float(s.get('fim', s.get('end', 0)) or 0)
        if not toks or b < a:
            continue
        total = sum(len(t) for t in toks) or 1
        acc = 0
        for tok in toks:
            ini = a + (b - a) * acc / total
            acc += len(tok)
            saida.append({'inicio': round(ini, 3), 'fim': round(a + (b - a) * acc / total, 3), 'palavra': tok})
    return saida


def _palavras_validas(palavras):
    out = []
    for p in palavras or []:
        if not isinstance(p, dict):
            continue
        texto = p.get('palavra', p.get('word'))
        a, b = p.get('inicio', p.get('start')), p.get('fim', p.get('end'))
        if isinstance(texto, str) and isinstance(a, (int, float)) and isinstance(b, (int, float)) and b >= a >= 0:
            out.append({'inicio': float(a), 'fim': float(b), 'palavra': texto})
    return out


def alinhar(linhas, palavras, duracao):
    """[(inicio, fim)] para cada linha. As linhas sem fala (marcas de quem fala) recebem o início da fala seguinte.
    Devolve também a fração de palavras das linhas que casaram com o áudio (para o aviso de qualidade)."""
    a_tok, a_pal = [], []
    for i, p in enumerate(palavras):
        for t in _tokens(p['palavra']):
            a_tok.append(t)
            a_pal.append(i)
    b_tok, faixas = [], []
    for l in linhas:
        toks = [] if marca_de_falante(l) else _tokens(l)
        faixas.append((len(b_tok), len(b_tok) + len(toks)))
        b_tok.extend(toks)
    mapa = [-1] * len(b_tok)
    if a_tok and b_tok:
        for i, j, n in difflib.SequenceMatcher(None, a_tok, b_tok, autojunk=False).get_matching_blocks():
            for k in range(n):
                mapa[j + k] = i + k
    casadas = sum(1 for x in mapa if x >= 0)
    tempos = []
    for j0, j1 in faixas:
        par = [(j, mapa[j]) for j in range(j0, j1) if mapa[j] >= 0]
        if not par:
            tempos.append(None)
            continue
        (jf, af), (jl, al) = par[0], par[-1]
        a0 = max(0, af - (jf - j0))
        a1 = min(len(a_tok) - 1, al + (j1 - 1 - jl))
        tempos.append([palavras[a_pal[a0]]['inicio'], palavras[a_pal[a1]]['fim']])
    # Linhas sem casamento: reparte o intervalo entre as vizinhas conhecidas pelo número de palavras.
    pesos = [j1 - j0 for j0, j1 in faixas]
    i = 0
    while i < len(tempos):
        if tempos[i] is not None:
            i += 1
            continue
        k = i
        while k < len(tempos) and tempos[k] is None:
            k += 1
        ini = tempos[i - 1][1] if i > 0 else 0.0
        fim = tempos[k][0] if k < len(tempos) else duracao
        fim = max(fim, ini)
        total = sum(pesos[i:k])
        acc = 0
        for m in range(i, k):
            a = ini + (fim - ini) * (acc / total if total else 0)
            acc += pesos[m]
            b = ini + (fim - ini) * (acc / total if total else 0)
            tempos[m] = [a, b]
        i = k
    # Ordem: nenhuma linha começa antes da anterior nem termina depois da seguinte começar.
    anterior = 0.0
    for t in tempos:
        t[0] = min(max(t[0], anterior, 0.0), duracao)
        t[1] = min(max(t[1], t[0]), duracao)
        anterior = t[0]
    for n in range(len(tempos) - 1):
        tempos[n][1] = min(tempos[n][1], max(tempos[n + 1][0], tempos[n][0]))
    return [tuple(round(x, 3) for x in t) for t in tempos], (casadas / len(b_tok) if b_tok else 0.0)


# ---------------------------------------------------------------------------------------------------------------------
# A dividida: blocos, falantes e construções

def ler_dividida(dividida):
    """Percorre a dividida (o texto final com os títulos dos blocos). Devolve:
    - linhas: cada linha não vazia de conteúdo, em ordem: {n (linha da dividida), texto, marca (id,papel)|None, bloco_idx}
    - blocos: cada título, em ordem: {n, h1, sub, titulo}
    """
    linhas, blocos = [], []
    h1 = sub = None
    for n, l in enumerate((dividida or '').split('\n'), 1):
        s = l.strip()
        if not s or s == '---':
            continue
        m = H1.match(s)
        if m:
            t = limpa(re.sub(r"\*", "", m.group(1)))
            if t:
                h1, sub = t, None
                blocos.append({'n': n, 'h1': h1, 'sub': None})
            continue
        m = H2.match(s)
        if m:
            sub = limpa(re.sub(r"\*", "", m.group(1))) or sub
            blocos.append({'n': n, 'h1': h1, 'sub': sub})
            continue
        linhas.append({'n': n, 'texto': s, 'marca': marca_de_falante(s), 'bloco_idx': len(blocos) - 1})
    for b in blocos:
        t1 = titulo_limpo(b['h1'] or '') if b['h1'] else ''
        if b['sub']:
            t2 = titulo_limpo(b['sub'])
            b['titulo'] = t2 if (not t1 or t1.casefold() in ('leads', 'lead') or t2.casefold().startswith(t1.casefold())) else f'{t1} · {t2}'
        else:
            b['titulo'] = t1 or 'Bloco'
    return linhas, blocos


def esqueleto(dividida):
    """Porte fiel de esqueleto_da_ficha.py: construções C001… (bloco, sub, speaker, texto, linhas da dividida)."""
    L = (dividida or '').split('\n')
    bloco = sub = None
    spk = None
    uma_vez = None
    cs = []
    for i, l in enumerate(L, 1):
        s = l.strip()
        if not s or s == '---':
            continue
        m = re.match(r"^#\s+(.*)$", s)
        if m:
            t_ = limpa(re.sub(r"\*", "", m.group(1)))
            if t_:
                bloco, sub = t_, None
            continue
        m = re.match(r"^(?:\d+\.\s*)?##+\s+(.*)$", s)
        if m:
            sub = limpa(re.sub(r"\*", "", m.group(1))) or sub
            continue
        if re.match(r"^\*\*(headline \d+|fonte)\b", s, re.I):
            continue
        hit = None
        for rx in SPK:
            mm = rx.match(s)
            if mm:
                hit = (mm.group(1) + " · " + mm.group(2)) if mm.lastindex == 2 else mm.group(1)
                break
        if hit:
            hit = limpa(hit)
            if NOTA.search(hit):
                continue
            if DEP.match(hit):
                uma_vez = hit
                continue
            spk = hit
            continue
        if "data:image" in s or "base64," in s or re.search(r"[A-Za-z0-9+/]{200,}", s):
            continue
        s = re.sub(r"\*\*\\?\[C\\?\]\*\*|\\?\[C\\?\]", "", s).strip()
        if not s:
            continue
        texto = limpa(s)
        quem = uma_vez or spk
        if cs and (texto.startswith("…") or texto.startswith("...")) and cs[-1]["speaker"] == quem and cs[-1]["bloco"] == bloco:
            cs[-1]["texto"] += " " + texto
            cs[-1]["linhas"][1] = i
        else:
            cs.append({"id": f"C{len(cs) + 1:03d}", "bloco": bloco, "sub": sub, "speaker": quem, "texto": texto, "linhas": [i, i]})
            uma_vez = None
    return cs


def esqueleto_markdown(cs):
    out = []
    ult = None
    for c in cs:
        cab = f"{c['bloco']}" + (f" / {c['sub']}" if c["sub"] else "")
        if cab != ult:
            out += ["", f"## {cab}"]
            ult = cab
        out.append(f"{c['id']} [{c['speaker'] or '?'}] (l.{c['linhas'][0]}) {c['texto']}")
    return "\n".join(out).strip() + "\n"


def ler_esqueleto_markdown(texto):
    """O inverso de esqueleto_markdown (sem os tempos), para quando o registro do esqueleto não está disponível."""
    cs = []
    bloco = sub = None
    for l in (texto or '').split('\n'):
        m = re.match(r'^## (.+)$', l.strip())
        if m:
            bloco, _, sub = m.group(1).partition(' / ')
            sub = sub or None
            continue
        m = re.match(r'^(C\d{3,})\s+\[(.*?)\]\s+\(l\.(\d+)\)\s+(.*)$', l.strip())
        if m:
            cs.append({'id': m.group(1), 'bloco': bloco, 'sub': sub, 'speaker': None if m.group(2) == '?' else m.group(2),
                       'texto': m.group(4), 'linhas': [int(m.group(3)), int(m.group(3))]})
    return cs


# ---------------------------------------------------------------------------------------------------------------------
# O fechamento

def _rotulos(linhas):
    """Um rótulo por voz: o papel, numerado quando duas vozes têm o mesmo papel ('Depoente 1', 'Depoente 2')."""
    ordem, papel = [], {}
    for l in linhas:
        marca = l['marca']
        if marca and marca[0] not in ('nota', 'depoimento') and marca[0] not in papel:
            ordem.append(marca[0])
            papel[marca[0]] = (marca[1] or marca[0]).replace('\n', ' ').strip() or marca[0]
    contagem = {}
    for ident in ordem:
        contagem[papel[ident].casefold()] = contagem.get(papel[ident].casefold(), 0) + 1
    vistos, rotulo = {}, {}
    for ident in ordem:
        chave = papel[ident].casefold()
        if contagem[chave] > 1:
            vistos[chave] = vistos.get(chave, 0) + 1
            rotulo[ident] = f'{papel[ident]} {vistos[chave]}'
        else:
            rotulo[ident] = papel[ident]
    return rotulo


def _paragrafos(texto, limite=100):
    """Uma linha da copy é um parágrafo; linha com mais de `limite` palavras é quebrada nas palavras, sem mudar nenhuma."""
    palavras = texto.split()
    if len(re.findall(r"\w+", texto)) <= limite:
        return [texto]
    partes, atual = [], []
    for p in palavras:
        atual.append(p)
        if len(re.findall(r"\w+", ' '.join(atual))) >= limite - 5:
            partes.append(' '.join(atual))
            atual = []
    if atual:
        partes.append(' '.join(atual))
    return partes


def _chave_bloco(blocos_motor, inicio, fim, titulo):
    escolhido = None
    for b in blocos_motor or []:
        n = b.get('linha_saida') if isinstance(b, dict) else None
        if isinstance(n, int) and inicio < n <= fim:
            escolhido = b
    if escolhido and isinstance(escolhido.get('bloco'), str) and escolhido['bloco'].strip():
        return escolhido['bloco'].strip()
    return re.sub(r'[^a-z0-9]+', '_', unicodedata.normalize('NFKD', titulo).encode('ascii', 'ignore').decode().lower()).strip('_') or 'bloco'


def montar(resultado, duracao, idioma=None):
    """Do resultado do motor ao material da transcrição fechada (sem o modelo).

    Devolve um dicionário com: `fonte` (as linhas de fala, como segmentos da fonte, com início, fim e voz), `blocos` (no
    formato que `finalizar_ficha_transcricao_vsl` aceita: título, início, fim e falas com os segmentos), `construcoes`
    (o esqueleto, com o tempo de cada construção), `resumo` (por bloco: chave, título, de, até, início e fim) e `pendencias`.
    Com `idioma` (1.0.54, conferencias_da_dissecacao), também `fora_do_idioma`: as construções em outra escrita.
    """
    if not isinstance(resultado, dict):
        raise ValueError('Resultado do preparo inválido.')
    if not isinstance(duracao, (int, float)) or duracao <= 0:
        raise ValueError('Duração do vídeo inválida.')
    pendencias = []
    organizada = resultado.get('organizada') or ''
    dividida = resultado.get('dividida') or resultado.get('traduzida') or organizada
    if not organizada.strip() or not dividida.strip():
        raise ValueError('O preparo não devolveu o texto organizado.')
    transcricao = resultado.get('transcricao') or {}
    palavras = _palavras_validas(transcricao.get('palavras'))
    if not palavras:
        palavras = palavras_dos_segmentos(transcricao.get('segmentos'))
        if palavras:
            pendencias.append('As palavras vieram sem tempo próprio; o tempo de cada linha foi estimado dentro do trecho do áudio.')
    if not palavras:
        raise ValueError('O preparo não devolveu as palavras com tempo.')
    originais = linhas_nao_vazias(organizada)
    tempos, casamento = alinhar(originais, palavras, float(duracao))
    if casamento < 0.85:
        pendencias.append(f'Só {round(casamento * 100)}% das palavras do texto organizado casaram com o áudio; confira os tempos.')
    linhas, titulos = ler_dividida(dividida)
    if len(linhas) == len(originais):
        tempo_da = lambda k: tempos[k]
    else:
        pendencias.append('A tradução não tem o mesmo número de linhas da transcrição original; os tempos foram aproximados pela posição.')
        ultimo = max(1, len(linhas) - 1)
        tempo_da = lambda k: tempos[min(len(tempos) - 1, round(k * (len(tempos) - 1) / ultimo))]
    # Linhas de fala por bloco, com quem fala.
    rotulos = _rotulos(linhas)
    atual = None
    uma_vez = None
    fonte, grupos = [], {}
    for k, l in enumerate(linhas):
        marca = l['marca']
        if marca:
            if marca[0] == 'depoimento':
                uma_vez = marca[1]
            elif marca[0] != 'nota':
                atual = marca[0]
            continue
        texto = limpa(re.sub(r"\*\*\\?\[C\\?\]\*\*|\\?\[C\\?\]", "", l['texto']))
        if not texto or "data:image" in texto or "base64," in texto:
            continue
        if re.match(r'^\s*\[\d', texto):
            texto = '\\' + texto  # nunca confundir a fala com um marcador técnico de tempo
        a, b = tempo_da(k)
        voz = uma_vez or atual
        uma_vez = None
        fonte.append({'inicio': a, 'fim': b, 'texto': texto, 'falante': voz, 'linha_dividida': l['n']})
        grupos.setdefault(l['bloco_idx'], []).append(len(fonte) - 1)
    if not fonte:
        raise ValueError('O texto dividido não tem falas.')
    # Blocos não vazios, em ordem; o primeiro começa no zero e o último termina na duração medida.
    ordem = [i for i in sorted(grupos) if grupos[i]]
    inicios = []
    for pos, i in enumerate(ordem):
        primeira = grupos[i][0]
        if pos == 0:
            inicios.append(0.0)
            continue
        a = fonte[primeira]['inicio']
        if a <= inicios[-1]:
            a = round(min(inicios[-1] + 0.01, float(duracao) - 0.01 * (len(ordem) - pos)), 3)
            for j in range(primeira, len(fonte)):
                if fonte[j]['inicio'] >= a:
                    break
                fonte[j]['inicio'] = a
        inicios.append(a)
    for pos, i in enumerate(ordem):
        limite = inicios[pos + 1] if pos + 1 < len(ordem) else float(duracao)
        for j in grupos[i]:
            fonte[j]['fim'] = round(min(max(fonte[j]['fim'], fonte[j]['inicio']), limite), 3)
            fonte[j]['inicio'] = round(min(fonte[j]['inicio'], fonte[j]['fim']), 3)
    blocos, resumo = [], []
    cs = esqueleto(dividida)
    por_linha = {}
    for j, seg in enumerate(fonte):
        por_linha[seg['linha_dividida']] = seg
    for c in cs:
        segs = [por_linha[n] for n in range(c['linhas'][0], c['linhas'][1] + 1) if n in por_linha]
        c['inicio_s'] = segs[0]['inicio'] if segs else None
        c['fim_s'] = segs[-1]['fim'] if segs else None
    for pos, i in enumerate(ordem):
        b = titulos[i] if i >= 0 else {'n': 0, 'titulo': 'Lead', 'h1': None, 'sub': None}
        inicio = inicios[pos]
        fim = inicios[pos + 1] if pos + 1 < len(ordem) else float(duracao)
        falas = []
        for j in grupos[i]:
            seg = fonte[j]
            rotulo = rotulos.get(seg['falante']) or seg['falante'] or 'Falante 1'
            if falas and falas[-1]['_voz'] == seg['falante']:
                falas[-1]['segmentos'].append(j)
                falas[-1]['_paragrafos'] += _paragrafos(seg['texto'])
            else:
                falas.append({'segmentos': [j], 'falante': rotulo.replace('\n', ' '), '_voz': seg['falante'],
                              '_paragrafos': _paragrafos(seg['texto'])})
        for f in falas:
            f['texto'] = '\n\n'.join(f.pop('_paragrafos'))
            f.pop('_voz')
        blocos.append({'titulo': b['titulo'], 'inicio': round(inicio, 3), 'fim': round(fim, 3), 'falas': falas})
        n0 = titulos[ordem[pos - 1]]['n'] if pos > 0 and ordem[pos - 1] >= 0 else 0
        primeira_linha = fonte[grupos[i][0]]['linha_dividida']
        ultima_linha = fonte[grupos[i][-1]]['linha_dividida']
        dentro = [c for c in cs if primeira_linha <= c['linhas'][0] <= ultima_linha]
        resumo.append({'bloco': _chave_bloco(resultado.get('blocos'), n0, b['n'], b['titulo']), 'titulo': b['titulo'],
                       'de': dentro[0]['id'] if dentro else None, 'ate': dentro[-1]['id'] if dentro else None,
                       'inicio_s': round(inicio, 3), 'fim_s': round(fim, 3)})
    for seg in fonte:
        seg.pop('linha_dividida', None)
    fora = construcoes_fora_do_idioma(cs, idioma) if idioma else []
    for t in fora:
        pendencias.append(f"{t['de']}–{t['ate']} ({_mmss(t['inicio_s'])}–{_mmss(t['fim_s'])}) saiu em outra escrita, e não em {idioma} "
                          f"({t['letras']} letras): é erro da transcrição, não fala da VSL.")
    return {'fonte': fonte, 'blocos': blocos, 'construcoes': cs, 'resumo': resumo, 'pendencias': pendencias,
            'casamento_palavras': round(casamento, 4), **({'fora_do_idioma': fora} if idioma else {})}


def _mmss(t):
    return '--:--' if not isinstance(t, (int, float)) else f'{int(t) // 60:02d}:{int(t) % 60:02d}'


def construcoes_fora_do_idioma(cs, idioma):
    """1.0.54: os trechos do esqueleto em outra escrita (o Whisper que trocou de idioma), por construção: [{de, ate, inicio_s,
    fim_s, letras}]. A conferência é a de `vsl_transcription.trechos_fora_do_idioma`."""
    from vsl_transcription import trechos_fora_do_idioma
    trechos = trechos_fora_do_idioma([{'inicio': c.get('inicio_s'), 'fim': c.get('fim_s'), 'texto': c.get('texto')} for c in cs], idioma)
    return [{'de': cs[t['segmentos'][0]]['id'], 'ate': cs[t['segmentos'][1]]['id'], 'inicio_s': t['inicio'], 'fim_s': t['fim'],
             'letras': t['letras']} for t in trechos]


def montar_sem_tempo(resultado):
    """Peça recebida em texto (sem vídeo): os mesmos blocos, falas e esqueleto, sem tempos e sem quadros."""
    if not isinstance(resultado, dict):
        raise ValueError('Resultado do preparo inválido.')
    dividida = resultado.get('dividida') or resultado.get('traduzida') or resultado.get('organizada') or ''
    if not dividida.strip():
        raise ValueError('O preparo não devolveu o texto organizado.')
    linhas, titulos = ler_dividida(dividida)
    rotulos = _rotulos(linhas)
    atual = uma_vez = None
    grupos = {}
    for l in linhas:
        marca = l['marca']
        if marca:
            if marca[0] == 'depoimento':
                uma_vez = marca[1]
            elif marca[0] != 'nota':
                atual = marca[0]
            continue
        texto = limpa(re.sub(r"\*\*\\?\[C\\?\]\*\*|\\?\[C\\?\]", "", l['texto']))
        if not texto or "data:image" in texto or "base64," in texto:
            continue
        voz = uma_vez or atual
        uma_vez = None
        grupos.setdefault(l['bloco_idx'], []).append((voz, texto, l['n']))
    if not grupos:
        raise ValueError('O texto dividido não tem falas.')
    cs = esqueleto(dividida)
    for c in cs:
        c['inicio_s'] = c['fim_s'] = None
    ordem = [i for i in sorted(grupos) if grupos[i]]
    blocos, resumo = [], []
    for pos, i in enumerate(ordem):
        b = titulos[i] if i >= 0 else {'n': 0, 'titulo': 'Lead'}
        falas = []
        for voz, texto, _ in grupos[i]:
            rotulo = (rotulos.get(voz) or voz or 'Falante 1').replace('\n', ' ')
            if falas and falas[-1]['_voz'] == voz:
                falas[-1]['_p'] += _paragrafos(texto)
            else:
                falas.append({'falante': rotulo, '_voz': voz, '_p': _paragrafos(texto)})
        for f in falas:
            f['texto'] = '\n\n'.join(f.pop('_p'))
            f.pop('_voz')
        blocos.append({'titulo': b['titulo'], 'inicio': None, 'fim': None, 'falas': falas})
        n0 = titulos[ordem[pos - 1]]['n'] if pos > 0 and ordem[pos - 1] >= 0 else 0
        primeira, ultima = grupos[i][0][2], grupos[i][-1][2]
        dentro = [c for c in cs if primeira <= c['linhas'][0] <= ultima]
        resumo.append({'bloco': _chave_bloco(resultado.get('blocos'), n0, b['n'], b['titulo']), 'titulo': b['titulo'],
                       'de': dentro[0]['id'] if dentro else None, 'ate': dentro[-1]['id'] if dentro else None,
                       'inicio_s': None, 'fim_s': None})
    return {'fonte': [], 'blocos': blocos, 'construcoes': cs, 'resumo': resumo, 'casamento_palavras': None,
            'pendencias': ['Peça recebida em texto: sem vídeo, sem tempos e sem quadros.']}


def fechar_texto(resultado):
    """A transcrição fechada de uma peça em texto: mesmo documento por blocos e falantes, sem tempos e sem quadros."""
    from vsl_transcription import navigation_blocks
    material = montar_sem_tempo(resultado)
    linhas = ['# Transcrição da VSL', '',
              'Peça recebida em texto: sem vídeo, sem tempos e sem quadros. Pontuação e parágrafos seguem o texto organizado. '
              'Falantes sem identificação comprovada permanecem numerados ou marcados como incertos.', '']
    for b in material['blocos']:
        linhas += [f"## {b['titulo']}", '']
        ultimo = None
        for f in b['falas']:
            if f['falante'] != ultimo:
                linhas += [f"**{f['falante']}**", '']
                ultimo = f['falante']
            linhas += [f['texto'].strip(), '']
    texto = '\n'.join(linhas)
    material.update(texto=texto, quadros=[], navegacao=navigation_blocks(texto, material['blocos']))
    return material


def fechar(video, resultado, duracao, pasta_media, prefixo, idioma=None):
    """Monta e renderiza a transcrição fechada (com os quadros), pela mesma função da 1.0.49."""
    from vsl_transcription import render, navigation_blocks
    material = montar(resultado, duracao, idioma)
    texto, quadros = render(video, material['fonte'], material['blocos'], float(duracao), pasta_media, prefixo)
    material.update(texto=texto, quadros=quadros, navegacao=navigation_blocks(texto, material['blocos']))
    return material


# ---------------------------------------------------------------------------------------------------------------------
# salvamento_por_partes: todos os problemas da ficha de uma vez (espelha vsl_transcription.validate, que para no primeiro)

def todos_os_problemas(raw, blocks, duration):
    """Cada problema com o bloco e a fala. A conferência final continua sendo `vsl_transcription.validate`."""
    import math
    from collections import Counter
    from vsl_transcription import source_parts, validate
    problemas = []

    def add(codigo, mensagem, bloco=None, fala=None, **extra):
        problemas.append({'codigo': codigo, 'mensagem': mensagem, 'bloco_indice': bloco, 'fala_indice': fala, **extra})

    if not isinstance(raw, list) or not raw:
        return [{'codigo': 'fonte', 'mensagem': 'Informe a fonte e os blocos identificados nela.', 'bloco_indice': None, 'fala_indice': None}]
    if type(duration) not in (int, float) or not math.isfinite(duration) or duration <= 0:
        return [{'codigo': 'fonte', 'mensagem': 'Duração do vídeo inválida', 'bloco_indice': None, 'fala_indice': None}]
    for segment in raw:
        ok = isinstance(segment, dict) and isinstance(segment.get('texto'), str) and (segment.get('falante') is None or isinstance(segment['falante'], str))
        x, y = (segment.get('inicio'), segment.get('fim')) if isinstance(segment, dict) else (None, None)
        if not ok or not all(type(v) in (int, float) and math.isfinite(v) for v in (x, y)) or x < 0 or y < x or y > duration + .1:
            return [{'codigo': 'fonte', 'mensagem': 'Fonte de transcrição inválida', 'bloco_indice': None, 'fala_indice': None}]
    if not isinstance(blocks, list) or not blocks:
        return [{'codigo': 'estrutura_do_bloco', 'mensagem': 'Informe os blocos identificados na fonte.', 'bloco_indice': None, 'fala_indice': None}]
    seen = []
    previous = 0
    label_voices = {}
    norm = lambda value: re.findall(r"\w+", value.casefold())
    for bi, block in enumerate(blocks):
        if not isinstance(block, dict):
            add('estrutura_do_bloco', 'Bloco inválido', bi)
            continue
        a, b = block.get('inicio'), block.get('fim')
        if not all(type(v) in (int, float) and math.isfinite(v) for v in (a, b)):
            add('tempo_invalido', 'Tempo inválido', bi)
            a = b = None
        else:
            if abs(a - previous) > .1:
                add('fronteira_descontinua', 'Blocos com lacuna ou sobreposição: o início deve coincidir com o fim do bloco anterior.', bi,
                    inicio_recebido=a, inicio_esperado=previous)
            if b <= a:
                add('intervalo_invalido', 'O fim do bloco precisa ser posterior ao início.', bi, inicio_recebido=a, fim_recebido=b)
            if b > duration + .1:
                add('fim_fora_video', 'Tempo fora do vídeo: use a duração medida, sem adivinhar.', bi, fim_maximo=duration, fim_recebido=b)
            previous = b
        if not isinstance(block.get('titulo'), str) or not block['titulo'].strip() or '\n' in block['titulo'] or '\r' in block['titulo']:
            add('estrutura_do_bloco', 'Título de bloco inválido', bi)
        if not isinstance(block.get('falas'), list) or not block['falas']:
            add('estrutura_do_bloco', 'Bloco sem falas', bi)
            continue
        for ti, turn in enumerate(block['falas']):
            if not isinstance(turn, dict):
                add('revisao_editorial', 'Fala inválida', bi, ti)
                continue
            refs, text, speaker = turn.get('segmentos'), turn.get('texto'), turn.get('falante')
            valida = isinstance(refs, list) and refs and isinstance(text, str) and isinstance(speaker, str) and speaker.strip() and '\n' not in speaker and '\r' not in speaker
            if not valida:
                add('revisao_editorial', 'Fala sem fonte/texto/falante válido', bi, ti)
                if not isinstance(refs, list) or not refs:
                    continue
                text = text if isinstance(text, str) else ''
                speaker = speaker if isinstance(speaker, str) else ''
            try:
                parts = list(source_parts(raw, turn))
            except (ValueError, KeyError, TypeError) as exc:
                add('revisao_editorial', str(exc), bi, ti)
                continue
            pieces = []
            voices = set()
            for i, start, end, tokens in parts:
                if a is not None:
                    if end - start == len(tokens):
                        if not a - .1 <= raw[i]['inicio'] < b + .1 or raw[i]['fim'] > b + .1:
                            add('revisao_editorial', 'Fala atravessa a fronteira do bloco; use recortes de palavras para separar a transição', bi, ti, segmento=i)
                    elif raw[i]['fim'] < a - .1 or raw[i]['inicio'] >= b + .1:
                        add('revisao_editorial', 'Recorte fora do bloco', bi, ti, segmento=i)
                pieces.append(' '.join(tokens[start:end]))
                seen.extend((i, k) for k in range(start, end))
                if raw[i].get('falante'):
                    voices.add(raw[i]['falante'])
            if not valida:
                continue  # as fontes contam para a cobertura; o resto da fala espera a correção
            prior = label_voices.get(speaker.strip(), set())
            if (len(voices) > 1 or (prior and voices - prior)) and not str(turn.get('motivo_falante') or '').strip():
                add('revisao_editorial', 'Fala reúne identificadores de voz diferentes. Separe as intervenções; para corrigir a identificação, registre motivo_falante com a evidência observada.', bi, ti)
            label_voices.setdefault(speaker.strip(), set()).update(voices)
            if not text.strip() and not turn.get('motivo_correcao'):
                add('revisao_editorial', 'Exclusão sem justificativa', bi, ti)
            if norm(' '.join(pieces)) != norm(text) and not str(turn.get('motivo_correcao', '')).strip():
                add('revisao_editorial', 'Mudança de palavras sem justificativa', bi, ti)
            if re.search(r'(?m)^\s*\[\d+(?:\.\d+)?[–-]\d', text):
                add('revisao_editorial', 'Remova os marcadores técnicos e organize as unidades de fala em parágrafos', bi, ti)
            longos = [n for n, para in enumerate(text.split('\n\n')) if len(re.findall(r"\w+", para)) > 100]
            if longos:
                add('revisao_editorial', 'Parágrafo longo: organize as unidades de fala segundo o Programa Ative, sem resumir', bi, ti, paragrafos=longos)
    if abs(previous - duration) > .1:
        add('fim_incompleto', 'Mapa não cobre o vídeo completo. O último bloco deve terminar na duração medida, incluindo o trecho final sem fala.',
            len(blocks) - 1, fim_recebido=previous, fim_esperado=duration)
    expected = [(i, k) for i, segment in enumerate(raw) for k in range(len(re.findall(r"\S+", segment['texto'])))]
    if seen != expected:
        counts = Counter(seen)
        add('cobertura_da_fonte', 'Segmentos omitidos, duplicados ou reordenados',
            segmentos_ausentes=sorted({i for i, k in expected if (i, k) not in counts}),
            segmentos_repetidos=sorted({i for (i, k), n in counts.items() if n > 1}))
    if not problemas:
        try:
            validate(raw, blocks, duration)
        except ValueError as exc:
            details = getattr(exc, 'details', {})
            add(details.get('codigo', 'revisao_da_ficha'), getattr(exc, 'message', str(exc)), details.get('bloco_indice'), details.get('fala_indice'))
    return problemas


def corrigir_por_fala(attempt, corrections, revision):
    """Correções sobre a última organização: bloco inteiro ({indice, bloco}) ou uma fala ({indice, fala_indice, fala})."""
    import copy
    from vsl_transcription import revision_of
    blocks = attempt.get('blocos')
    if not blocks or revision != revision_of(blocks):
        raise ValueError('Organização mudou. Consulte novamente a base antes de aplicar correções.')
    if not isinstance(corrections, list) or not corrections:
        raise ValueError('Informe os blocos ou as falas a corrigir')
    result = copy.deepcopy(blocks)
    seen = set()
    for item in corrections:
        if not isinstance(item, dict):
            raise ValueError('Correção inválida')
        index = item.get('indice')
        if type(index) is not int or not 0 <= index < len(result):
            raise ValueError('Informe o índice do bloco em cada correção')
        if 'fala_indice' in item:
            turn = item.get('fala_indice')
            falas = result[index].get('falas') if isinstance(result[index], dict) else None
            if type(turn) is not int or not isinstance(falas, list) or not 0 <= turn < len(falas) or not isinstance(item.get('fala'), dict):
                raise ValueError('Informe fala_indice existente e a fala completa ({segmentos, falante, texto})')
            if (index, turn) in seen or index in seen:
                raise ValueError('Cada fala ou bloco só pode ser corrigido uma vez por envio')
            seen.add((index, turn))
            falas[turn] = copy.deepcopy(item['fala'])
            continue
        if index in seen or any(isinstance(x, tuple) and x[0] == index for x in seen) or not isinstance(item.get('bloco'), dict):
            raise ValueError('Informe índice único e bloco completo para cada correção')
        seen.add(index)
        result[index] = copy.deepcopy(item['bloco'])
    return result
