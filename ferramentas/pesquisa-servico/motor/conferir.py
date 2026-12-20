"""Confere uma transcrição organizada contra a original: fidelidade palavra por palavra e formato.

Fidelidade: as palavras da original, com as correções declaradas aplicadas, precisam ser as mesmas da organizada, na
mesma ordem. Pontuação, maiúsculas, "…", negrito e as marcações de falante não contam. O que sobrar é mudança não declarada.
Formato: linha sem pontuação no fim, linha que começa em minúscula sem "… " e linha longa demais.

Uso:  python3 conferir.py <transcricao-original> <organizada.md> [--correcoes <arquivo.json>]
      (--correcoes aceita uma lista [{"de", "para"}] ou o .meta.json que o organizar.py grava)
Saída: o relatório no terminal; termina com código 1 se houver mudança não declarada.
"""
import difflib, json, re, sys, unicodedata

ROTULO = re.compile(r'^\*\*\\?\[Speaker \d+\\?\] 一 .*:\*\*\s*$')
PALAVRAS_LONGA = 30
PARAGRAFO = '\u2029'  # separador de parágrafo (não é palavra; a conferência ignora)  # linha com mais palavras que isso é sinal de frase que não foi quebrada


def limpar(raw):
    """Texto corrido da transcrição: sem cabeçalho, sem marcas de falante e sem os escapes de Markdown da exportação."""
    linhas = raw.split('\n')
    for i, l in enumerate(linhas[:20]):
        if re.match(r'^\s*\\?-{3,}\s*$', l):  # cabeçalho da transcrição termina numa linha "---"
            linhas = linhas[i + 1:]
            break
    t = '\n'.join(linhas)
    t = re.sub(r'\\?\[(?:S|Speaker\s*)\d+\\?\]:?', ' ', t)
    t = re.sub(r'(?m)^\s*(?:Speaker|Falante|Locutor)\s+[A-Z0-9]{1,2}\s*:', ' ', t)  # outro formato de diarização: "Speaker A:" no começo da linha
    t = re.sub(r'\\([\\`*_{}\[\]()#+\-.!$|>~])', r'\1', t)
    t = re.sub(r'\n[ \t]*\n\s*', PARAGRAFO, t)  # a quebra de parágrafo da transcrição também separa frases (ver frases())
    return re.sub(r'[^\S\u2029]+', ' ', t).strip(' ' + PARAGRAFO)


def frases(texto):
    """Frases pela pontuação e pelas quebras de parágrafo (texto sem pontuação no fim, como depoimentos seguidos, ainda se separa)."""
    return [f.strip() for p in texto.split(PARAGRAFO) for f in re.split(r'(?<=[.!?…])\s+(?=["“(¿¡]?[A-ZÀ-Ý0-9])', p) if f.strip()]


def palavras(s):
    s = unicodedata.normalize('NFC', s.replace('**', '').lower())
    return re.findall(r'[\w$%]+', s)


def linhas_de_texto(md):
    """As linhas de fala de um arquivo organizado (sem linhas em branco e sem as marcações de falante)."""
    return [l.strip() for l in md.split('\n') if l.strip() and not ROTULO.match(l.strip())]


def aplicar_correcoes(ws, correcoes):
    for c in correcoes:
        de, para = palavras(c.get('de', '')), palavras(c.get('para', ''))
        if not de:
            continue
        out, i = [], 0
        while i < len(ws):
            if ws[i:i + len(de)] == de:
                out += para; i += len(de)
            else:
                out.append(ws[i]); i += 1
        ws = out
    return ws


def diferencas(original, organizada, correcoes=()):
    """Mudanças de palavra não declaradas: [(tipo, 'como estava', 'como ficou', 'contexto antes')]."""
    a = aplicar_correcoes(palavras(original), list(correcoes))
    b = palavras(organizada)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return [(op, ' '.join(a[i1:i2]), ' '.join(b[j1:j2]), ' '.join(a[max(0, i1 - 6):i1]))
            for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal'], sm.ratio()


def formato(linhas):
    sem_pontuacao = [l for l in linhas if not re.search(r'[…\.\?!:"”»)\]]\**$', l)]
    minuscula = [l for l in linhas if l[:1].islower()]
    reticencias_coladas = [l for l in linhas if re.match(r'^…\S', l)]  # a continuação começa com "… ", com espaço
    longas = [l for l in linhas if len(l.split()) > PALAVRAS_LONGA]
    return {'sem_pontuacao_no_fim': sem_pontuacao, 'minuscula_sem_reticencias': minuscula, 'reticencias_sem_espaco': reticencias_coladas, 'longas': longas}


def relatorio(original, md, correcoes=()):
    L = linhas_de_texto(md)
    difs, ratio = diferencas(original, ' '.join(L), correcoes)
    f = formato(L)
    return {'palavras_original': len(palavras(original)), 'palavras_organizada': len(palavras(' '.join(L))), 'linhas': len(L),
            'semelhanca': round(ratio, 4), 'mudancas_nao_declaradas': difs, 'formato': f}


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    orig = limpar(open(sys.argv[1], encoding='utf-8').read())
    md = open(sys.argv[2], encoding='utf-8').read()
    corr = []
    if '--correcoes' in sys.argv:
        c = json.load(open(sys.argv[sys.argv.index('--correcoes') + 1], encoding='utf-8'))
        corr = c.get('correcoes', []) if isinstance(c, dict) else c
    r = relatorio(orig, md, corr)
    print(f"Palavras: {r['palavras_original']} na original, {r['palavras_organizada']} na organizada ({r['linhas']} linhas). "
          f"Semelhança, com as correções declaradas aplicadas: {r['semelhanca']:.2%}.")
    print(f"Mudanças não declaradas: {len(r['mudancas_nao_declaradas'])}")
    for op, de, para, ctx in r['mudancas_nao_declaradas']:
        print(f'  - …{ctx} [{de or "∅"}] → [{para or "∅"}]')
    for k, v in r['formato'].items():
        print(f'{k}: {len(v)}')
        for l in v[:10]:
            print('  -', l[:140])
    sys.exit(1 if r['mudancas_nao_declaradas'] else 0)
