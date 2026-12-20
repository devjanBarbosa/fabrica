#!/usr/bin/env python3
"""Conferência por código do passe de congruência da revisao-vsl 1.3.0 (o que dá para contar sem modelo).

Lê o texto de uma VSL (ou de um bloco) no formato do repertório: uma batida por linha, os títulos dos blocos em linhas que começam
com "#" (`# **01\\. Leads**`, `## **1.1. Lead**`…), as falas de entrevista com `**\\[Speaker 1\\] 一 Nome:**`. Um documento da
escrita ("# Escrita — [Bloco] — …") também serve: as seções de metadados, pendências e próximo passo ficam de fora.

O que confere (o item do passe entre parênteses):
- loops abertos: as frases que prometem algo para depois, por bloco, e, com --loops, se cada loop listado é pago depois (1);
- "lembra que…" e afins, com os termos da frase que não aparecem antes no texto (3);
- a lead contra a lista do que a tese revela (--revelado-na-tese) (2);
- os valores em dinheiro de cada bloco e as somas ("total", "tudo isso", "ao todo"…) contra os valores listados antes (5);
- a contagem de bônus e presentes em cada bloco (6);
- as dores do banco (--dores) que se repetem em blocos vizinhos (7);
- a maior sequência de linhas com a mesma abertura (8);
- o nome chiclete por mil palavras, fora da primeira aparição (--nome-chiclete) e as medidas de estilo do guia (11).

Não decide nada sozinho: devolve evidência (bloco, linha, trecho) para o modelo conferir item a item. Não julga se um fato ou um
número é verdadeiro (R-THESIS-10).

Uso: python3 conferir_congruencia.py VSL.md [--nome-chiclete "Nome"]... [--revelado-na-tese "termo"]... [--dores dores.txt]
     [--loops loops.json] [--max-anafora 2] [--json]
loops.json: [{"abre": "trecho literal que abre", "paga": "trecho literal que paga"}]  (o "paga" pode faltar: loop sem pagamento)
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

IGNORAR = ('metadados', 'pendencias', 'pendências', 'proximo passo', 'próximo passo', 'ancora de fronteira', 'âncora de fronteira',
           'passe de congruencia', 'passe de congruência')
FALANTE = re.compile(r'^\*\*\\?\[[^\]]*\\?\][^*]*\*\*\s*')
DINHEIRO = re.compile(r'(?:R\$|US\$|U\$|\$|€|£)\s?(\d{1,3}(?:[.,\s]\d{3})+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)'
                      r'|(\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?|\d+)\s?(?:reais|dólares|dolares)\b', re.I)
PARCELA = re.compile(r'\b\d{1,2}\s?x\s?(?:de\s)?(?:R\$|US\$|\$)?\s?\d', re.I)
SOMA = re.compile(r'\b(total|soma|somando|somados|ao todo|no total|valor real|juntando|daria|valeria|seria de)\b', re.I)
PRECO_FINAL = re.compile(r'\b(por apenas|por só|por somente|só hoje|hoje por|apenas)\b', re.I)
NUMEROS_EXTENSO = {'dois': 2, 'duas': 2, 'três': 3, 'tres': 3, 'quatro': 4, 'cinco': 5, 'seis': 6, 'sete': 7, 'oito': 8, 'nove': 9,
                   'dez': 10, 'onze': 11, 'doze': 12, 'quinze': 15, 'vinte': 20, 'trinta': 30, 'quarenta': 40, 'cinquenta': 50,
                   'cem': 100, 'mil': 1000}
BONUS = re.compile(r'\b(\d+|' + '|'.join(NUMEROS_EXTENSO) + r')\s+(bônus|bonus|presentes|brindes|bônus exclusivos)\b', re.I)
UNIDADE_EXTENSO = re.compile(r'\b(' + '|'.join(NUMEROS_EXTENSO) + r')\s+(dias|semanas|meses|anos|vezes|horas|minutos|segundos|'
                             r'quilos|kg|reais|dólares|frascos|potes|passos|fases|ajustes|ingredientes|copos)\b', re.I)
LEMBRA = re.compile(r'\b(lembra (?:que|quando|do|da|daquel[ae])|lembre-se|como eu (?:te )?(?:falei|disse|mostrei|expliquei|contei)|'
                    r'eu (?:te )?(?:falei|disse|mostrei|contei) (?:que|antes|lá)|que eu (?:te )?(?:falei|mostrei|contei)|'
                    r'você (?:já )?viu (?:que|como)|como (?:a gente|nós) (?:viu|vimos))', re.I)
LOOP = re.compile(r"\b(vou (?:te |lhe )?(?:mostrar|revelar|contar|explicar|ensinar|apresentar|dar)|daqui a pouco|já já|"
                  r"mais (?:pra|para a) frente|mais adiante|no final (?:deste|desse|do) (?:vídeo|video)|até o final|"
                  r"você vai (?:descobrir|conhecer|ver|aprender)|ainda (?:neste|nesse) vídeo|o segredo|o verdadeiro (?:culpado|motivo)|"
                  r"o que ninguém|que ninguém te conta|em instantes|em alguns minutos)\b", re.I)
BORDOES = ['resumindo?', 'simples assim', 'o xis da questão', 'isso mesmo que você ouviu', 'entendeu o tamanho disso',
           'olha que loucura', 'eu sei que o nome pode parecer complicado', 'poucas pessoas sabem disso', 'pra você ter uma ideia',
           'para você ter uma ideia', 'agora, imagina', 'antes de continuar, deixa eu me apresentar']
PALAVRA = re.compile(r"[\wÀ-ÿ'-]+", re.U)
VAZIAS = set('a o as os um uma uns umas de da do das dos e é em no na nos nas que se por para pra pro com sem mas ou ao aos à às '
             'isso isto esse essa este esta eu você voce ele ela eles elas meu minha seu sua nosso nossa lhe te me mais muito '
             'já ja não nao sim foi era ser ter tem tinha está esta estão quando como onde porque então entao lá la aqui falei disse mostrei contei expliquei'.split())


def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    return ''.join(c for c in s if not unicodedata.combining(c))


def palavras(s):
    return PALAVRA.findall(s)


def limpar_titulo(linha):
    t = re.sub(r'^#+\s*', '', linha).replace('*', '').replace('\\', '')
    return re.sub(r'^\d+(?:\.\d+)*\.?\s*', '', t).strip() or 'Bloco'


def ler_blocos(texto):
    """[(bloco, numero_da_linha, fala)] só com as linhas de fala, sem títulos nem metadados."""
    linhas, bloco, ignorando = [], 'VSL', False
    for n, bruta in enumerate(texto.splitlines(), 1):
        s = bruta.strip()
        if not s:
            continue
        if s.startswith('#'):
            titulo = limpar_titulo(s)
            if titulo.lower().startswith('escrita —') or titulo.lower().startswith('escrita -'):
                partes = [p.strip() for p in re.split(r'—|-', titulo) if p.strip()]
                bloco, ignorando = (partes[1] if len(partes) > 1 else 'VSL'), False
                continue
            if titulo.lower() == 'copy':
                ignorando = False
                continue
            if any(norm(titulo).startswith(norm(i)) for i in IGNORAR):
                ignorando = True
                continue
            bloco, ignorando = titulo, False
            continue
        if ignorando or s.startswith('|') or s.startswith('---'):
            continue
        fala = FALANTE.sub('', s).strip()
        fala = re.sub(r'^[-*]\s+', '', fala)
        if fala:
            linhas.append((bloco, n, fala))
    return linhas


def ordem_dos_blocos(linhas):
    vistos = []
    for b, _, _ in linhas:
        if not vistos or vistos[-1] != b:
            vistos.append(b)
    return vistos


def valor(m):
    bruto = (m.group(1) or m.group(2) or '').replace(' ', '')
    if re.fullmatch(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?', bruto):      # 10,000 / 1,500.00 (formato americano)
        bruto = bruto.replace(',', '')
    elif re.fullmatch(r'\d{1,3}(?:\.\d{3})+(?:,\d+)?', bruto):     # 1.500 / 1.500,00 (formato brasileiro)
        bruto = bruto.replace('.', '').replace(',', '.')
    elif ',' in bruto:
        bruto = bruto.replace(',', '.')
    try:
        return float(bruto)
    except ValueError:
        return None


FRACAS = {'e', 'mas', 'entao', 'ou', 'porque', 'so', 'o', 'a', 'os', 'as', 'um', 'uma'}


def conferir_anafora(linhas, maximo):
    """A maior sequência de linhas seguidas com a mesma primeira palavra, no mesmo bloco. As linhas que continuam a frase de cima
    ("… ") não contam nem quebram a sequência. Conectivo ("E", "Mas", "Então") só conta acima de 4 (o limite do guia para listas)."""
    achados, seq, maior = [], [], 0

    def fechar():
        if not seq:
            return
        limite = 4 if seq[0][3] in FRACAS else maximo
        if len(seq) > limite:
            achados.append({'bloco': seq[0][0], 'de_linha': seq[0][1], 'ate_linha': seq[-1][1], 'linhas_seguidas': len(seq),
                            'abertura': seq[0][3], 'limite': limite, 'trechos': [x[2][:80] for x in seq]})

    for b, n, fala in linhas:
        if fala.startswith('…') or fala.startswith('...'):
            continue
        ws = palavras(fala)
        abertura = norm(ws[0]) if ws else ''
        if seq and abertura and abertura == seq[-1][3] and b == seq[-1][0]:
            seq.append((b, n, fala, abertura))
        else:
            fechar()
            seq = [(b, n, fala, abertura)] if abertura else []
        maior = max(maior, len(seq))
    fechar()
    return {'limite': maximo, 'limite_conectivos': 4, 'maior_sequencia': maior, 'falhas': achados}


def conferir_precos(linhas):
    """Os valores de cada bloco; as somas conferidas contra os valores listados logo antes (qualquer sequência final deles);
    e os valores que só aparecem depois da Big Offer (conferir se o preço e os valores são os mesmos: R-CLOSE-03)."""
    por_bloco, somas, desde = {}, [], []
    bloco_atual = None
    for b, n, fala in linhas:
        if b != bloco_atual:
            bloco_atual, desde = b, []
        valores = [v for v in (valor(m) for m in DINHEIRO.finditer(fala)) if v is not None]
        parcela = bool(PARCELA.search(fala))
        if valores:
            por_bloco.setdefault(b, []).append({'linha': n, 'valores': valores, 'parcela': parcela, 'trecho': fala[:120]})
        if SOMA.search(fala) and not PRECO_FINAL.search(fala) and valores and desde:
            listados = [v for x in desde for v in x[1]][-12:]
            sufixos = [round(sum(listados[i:]), 2) for i in range(len(listados))]
            bate = any(abs(s - v) < 0.01 for s in sufixos for v in valores)
            somas.append({'bloco': b, 'linha': n, 'valores_na_linha': valores, 'listados_antes': listados,
                          'soma_dos_listados': sufixos[0] if sufixos else 0, 'bate': bate, 'trecho': fala[:120]})
            desde = []
        elif valores and not parcela and not PRECO_FINAL.search(fala):
            desde.append((n, valores))
    blocos = list(por_bloco)
    oferta = next((i for i, b in enumerate(blocos) if 'big offer' in norm(b) or 'oferta' in norm(b)), None)
    novos = []
    if oferta is not None:
        vistos = {v for b in blocos[:oferta + 1] for it in por_bloco[b] for v in it['valores']}
        for b in blocos[oferta + 1:]:
            for it in por_bloco[b]:
                for v in it['valores']:
                    if v not in vistos:
                        novos.append({'bloco': b, 'linha': it['linha'], 'valor': v, 'trecho': it['trecho']})
    return {'por_bloco': por_bloco, 'somas': somas, 'valores_que_so_aparecem_depois_da_big_offer': novos}


def conferir_bonus(linhas):
    contagens = {}
    for b, n, fala in linhas:
        for m in BONUS.finditer(fala):
            q = m.group(1).lower()
            q = int(q) if q.isdigit() else NUMEROS_EXTENSO.get(q)
            contagens.setdefault(b, []).append({'linha': n, 'quantidade': q, 'trecho': fala[:100]})
    distintas = sorted({x['quantidade'] for v in contagens.values() for x in v if x['quantidade']})
    return {'por_bloco': contagens, 'quantidades_distintas': distintas, 'diverge': len(distintas) > 1}


def conferir_lembra(linhas):
    achados, antes = [], []
    for b, n, fala in linhas:
        m = LEMBRA.search(fala)
        if m:
            resto = fala[m.end():]
            termos = [w for w in palavras(resto) if len(w) >= 5 and norm(w) not in VAZIAS][:6]
            texto_antes = norm(' '.join(antes))
            sem_antes = [w for w in termos if norm(w)[:6] not in texto_antes]
            achados.append({'bloco': b, 'linha': n, 'trecho': fala[:140], 'termos_sem_ocorrencia_anterior': sem_antes})
        antes.append(fala)
    return achados


def conferir_loops(linhas, lista):
    candidatos = [{'bloco': b, 'linha': n, 'trecho': fala[:140]} for b, n, fala in linhas if LOOP.search(fala)]
    resultado = []
    if lista:
        corpo = [(n, norm(f)) for _, n, f in linhas]
        for item in lista:
            abre, paga = norm(item.get('abre', '')), norm(item.get('paga', '') or '')
            n_abre = next((n for n, f in corpo if abre and abre in f), None)
            n_paga = next((n for n, f in corpo if paga and paga in f and (n_abre is None or n > n_abre)), None)
            resultado.append({'abre': item.get('abre'), 'linha_abre': n_abre, 'paga': item.get('paga'), 'linha_paga': n_paga,
                              'estado': 'pago' if n_abre and n_paga else ('abertura não encontrada' if not n_abre else 'sem pagamento')})
    return {'candidatos': candidatos, 'listados': resultado}


def eh_lead(nome):
    n = norm(nome)
    return 'lead' in n or 'micro' in n


def conferir_revelado(linhas, termos):
    hits = []
    for b, n, fala in linhas:
        if not eh_lead(b):
            continue
        f = norm(fala)
        for t in termos:
            if norm(t) in f:
                hits.append({'bloco': b, 'linha': n, 'termo': t, 'trecho': fala[:140]})
    return hits


def conferir_dores(linhas, dores):
    ordem = ordem_dos_blocos(linhas)
    onde = {d: [] for d in dores}
    for b, n, fala in linhas:
        f = norm(fala)
        for d in dores:
            if norm(d) in f and b not in onde[d]:
                onde[d].append(b)
    vizinhas = []
    for d, bs in onde.items():
        for a, c in zip(ordem, ordem[1:]):
            if a in bs and c in bs:
                vizinhas.append({'dor': d, 'blocos': [a, c]})
    return {'por_dor': {d: bs for d, bs in onde.items() if bs}, 'repetidas_em_blocos_vizinhos': vizinhas}


def conferir_nome(linhas, nomes):
    total_palavras = sum(len(palavras(f)) for _, _, f in linhas) or 1
    out = []
    for nome in nomes:
        alvo = norm(nome)
        ocorrencias = [(b, n) for b, n, f in linhas for _ in range(norm(f).count(alvo))]
        fora_da_primeira = max(0, len(ocorrencias) - 1)
        por_mil = round(1000 * fora_da_primeira / total_palavras, 2)
        por_bloco = {}
        for b, _ in ocorrencias:
            por_bloco[b] = por_bloco.get(b, 0) + 1
        out.append({'nome': nome, 'ocorrencias': len(ocorrencias), 'por_mil_palavras_fora_da_primeira': por_mil,
                    'alvo': 'até 2 por 1.000', 'acima_do_alvo': por_mil > 2, 'por_bloco': por_bloco,
                    'primeira_linha': ocorrencias[0][1] if ocorrencias else None})
    return {'palavras_no_texto': total_palavras, 'nomes': out}


def medir_estilo(linhas):
    por_bloco = {}
    for b, n, fala in linhas:
        d = por_bloco.setdefault(b, {'linhas': 0, 'palavras': 0, 'frases': 0, 'curtas': 0, 'bordoes': [], 'extenso': []})
        ws = palavras(fala)
        d['linhas'] += 1
        d['palavras'] += len(ws)
        d['frases'] += max(1, len(re.findall(r'[.!?…]+(?:\s|$)', fala)))
        if len(ws) <= 3:
            d['curtas'] += 1
        f = norm(fala)
        for bd in BORDOES:
            if norm(bd).rstrip('?') in f:
                d['bordoes'].append({'linha': n, 'bordao': bd})
        for m in UNIDADE_EXTENSO.finditer(fala):
            d['extenso'].append({'linha': n, 'trecho': m.group(0)})
    out = {}
    for b, d in por_bloco.items():
        out[b] = {'palavras_por_frase': round(d['palavras'] / max(1, d['frases']), 1),
                  'pct_linhas_ate_3_palavras': round(100 * d['curtas'] / max(1, d['linhas']), 1),
                  'bordoes': d['bordoes'], 'bordoes_acima_de_1': len(d['bordoes']) > 1,
                  'numeros_por_extenso': d['extenso'], 'linhas': d['linhas'], 'palavras': d['palavras']}
    return {'alvos': {'palavras_por_frase_historia_e_tese': '12 a 16', 'linhas_ate_3_palavras': 'até 7%', 'bordoes': 'até 1 por bloco',
                      'numeros': 'em algarismos'}, 'por_bloco': out}


def conferir(texto, nomes=(), revelado=(), dores=(), loops=None, max_anafora=2):
    linhas = ler_blocos(texto)
    return {'blocos': ordem_dos_blocos(linhas), 'linhas_de_fala': len(linhas),
            'loops': conferir_loops(linhas, loops or []),
            'lead_revela_a_tese': conferir_revelado(linhas, list(revelado)),
            'lembra_que': conferir_lembra(linhas),
            'precos_e_somas': conferir_precos(linhas),
            'bonus': conferir_bonus(linhas),
            'dores': conferir_dores(linhas, list(dores)) if dores else None,
            'anafora': conferir_anafora(linhas, max_anafora),
            'nome_chiclete': conferir_nome(linhas, list(nomes)) if nomes else None,
            'estilo': medir_estilo(linhas)}


def em_markdown(r):
    out = [f"# Conferência por código — {len(r['blocos'])} blocos, {r['linhas_de_fala']} linhas de fala", '',
           'Evidência para o passe de congruência; o modelo confere cada caso.', '']
    lp = r['loops']
    out += ['## 1. Loops', f"- Frases que prometem algo para depois: {len(lp['candidatos'])}"]
    out += [f"  - {c['bloco']} · linha {c['linha']}: {c['trecho']}" for c in lp['candidatos']]
    out += [f"- Listado: \"{x['abre']}\" (linha {x['linha_abre']}) → {x['estado']}" + (f" (linha {x['linha_paga']})" if x['linha_paga'] else '')
            for x in lp['listados']]
    out += ['', '## 2. A lead e o que a tese revela']
    out += [f"- {h['bloco']} · linha {h['linha']}: \"{h['termo']}\" em: {h['trecho']}" for h in r['lead_revela_a_tese']] or ['- nada encontrado (ou lista não informada)']
    out += ['', '## 3. "Lembra que…"']
    out += [f"- {x['bloco']} · linha {x['linha']}: {x['trecho']}" + (f" · sem ocorrência anterior: {', '.join(x['termos_sem_ocorrencia_anterior'])}" if x['termos_sem_ocorrencia_anterior'] else '')
            for x in r['lembra_que']] or ['- nenhum']
    pr = r['precos_e_somas']
    out += ['', '## 5. Preços e somas']
    for b, itens in pr['por_bloco'].items():
        out.append(f"- {b}: " + '; '.join(f"linha {i['linha']}: {', '.join(str(v) for v in i['valores'])}" + (' (parcela)' if i['parcela'] else '') for i in itens))
    out += [f"- Soma na linha {s['linha']} ({s['bloco']}): listados {s['listados_antes']} = {s['soma_dos_listados']} · na linha {s['valores_na_linha']} → {'bate' if s['bate'] else 'NÃO BATE'}"
            for s in pr['somas']]
    novos = pr['valores_que_so_aparecem_depois_da_big_offer']
    out.append('- Valores que só aparecem depois da Big Offer (conferir se o preço, os kits e os bônus são os mesmos): ' +
               ('; '.join(f"{v:g} ({', '.join(sorted({x['bloco'] + ' ' + str(x['linha']) for x in novos if x['valor'] == v}))})"
                          for v in sorted({x['valor'] for x in novos})) if novos else 'nenhum'))
    bo = r['bonus']
    out += ['', '## 6. Bônus e presentes', f"- Quantidades citadas: {bo['quantidades_distintas'] or 'nenhuma'}" + (' → DIVERGEM' if bo['diverge'] else '')]
    if r['dores']:
        out += ['', '## 7. Dores em blocos vizinhos']
        out += [f"- \"{x['dor']}\": {x['blocos'][0]} e {x['blocos'][1]}" for x in r['dores']['repetidas_em_blocos_vizinhos']] or ['- nenhuma']
    an = r['anafora']
    out += ['', f"## 8. Anáfora (limite: {an['limite']} linhas seguidas; conectivos: {an['limite_conectivos']}; maior sequência: {an['maior_sequencia']})"]
    out += [f"- {a['bloco']} · linhas {a['de_linha']}–{a['ate_linha']}: {a['linhas_seguidas']} linhas abrindo com \"{a['abertura']}\"" for a in an['falhas']] or ['- nenhuma']
    if r['nome_chiclete']:
        out += ['', '## 11. Nome chiclete']
        out += [f"- {x['nome']}: {x['ocorrencias']} vezes; {x['por_mil_palavras_fora_da_primeira']} por 1.000 palavras fora da primeira (alvo: até 2)" + (' → ACIMA' if x['acima_do_alvo'] else '')
                for x in r['nome_chiclete']['nomes']]
    out += ['', '## 11. Estilo por bloco (alvos: 12 a 16 palavras por frase em história e tese; até 7% de linhas com até 3 palavras; até 1 bordão)']
    for b, e in r['estilo']['por_bloco'].items():
        extra = []
        if e['bordoes_acima_de_1']:
            extra.append('bordões: ' + ', '.join(x['bordao'] for x in e['bordoes']))
        if e['numeros_por_extenso']:
            extra.append('por extenso: ' + ', '.join(x['trecho'] for x in e['numeros_por_extenso'][:5]))
        out.append(f"- {b}: {e['palavras_por_frase']} palavras por frase · {e['pct_linhas_ate_3_palavras']}% de linhas curtas" + (' · ' + ' · '.join(extra) if extra else ''))
    return '\n'.join(out) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('arquivo')
    ap.add_argument('--nome-chiclete', action='append', default=[])
    ap.add_argument('--revelado-na-tese', action='append', default=[])
    ap.add_argument('--dores', help='arquivo com uma dor (termo literal) por linha')
    ap.add_argument('--loops', help='arquivo JSON com [{"abre": ..., "paga": ...}]')
    ap.add_argument('--max-anafora', type=int, default=2)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    texto = Path(a.arquivo).read_text(encoding='utf-8')
    dores = [l.strip() for l in Path(a.dores).read_text(encoding='utf-8').splitlines() if l.strip()] if a.dores else []
    loops = json.loads(Path(a.loops).read_text(encoding='utf-8')) if a.loops else []
    r = conferir(texto, a.nome_chiclete, a.revelado_na_tese, dores, loops, a.max_anafora)
    sys.stdout.write(json.dumps(r, ensure_ascii=False, indent=1) + '\n' if a.json else em_markdown(r))


if __name__ == '__main__':
    main()
