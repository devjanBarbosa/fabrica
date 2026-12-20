"""Divide a VSL organizada nos blocos de construção: o pipeline V3j (skill `extrair-blocos-vsl`), portado para o servidor.

Fonte: `derick-ai-mcp/system/skills/extrair-blocos-vsl/scripts/extrair_blocos.py` (aprovado pelo Derick em 02/10/2026).
Mesmas etapas, perguntas, cortes, regras de ordem e prompt do revisor (`references/prompt-luna.md`, copiado do vault):
1. Jev em lote: janelas de 4 linhas, programação dinâmica com as regras de ordem, candidatos de fronteira, tipo da discovery e
   frase cortada (3 rodadas com média).
2. Luna, uma chamada, com a ficha da VSL e as fichas dos blocos: a divisão final, conferida pelo código.
3. Jev confere a frase cortada nas fronteiras que o Luna mudou.
4. O fechamento começa logo depois do primeiro CTA de compra.
O que mudou para o servidor:
- a ontologia vem da cópia congelada em `gateway/motor/ontologia/` (`ontologia_congelada.py`), e não do vault;
- as chamadas passam pelo `Contexto` do job (resposta em disco na hora, teto de custo, parar em 401/402/403);
- a entrada e a saída são texto (sem arquivos); o relatório fala em "classificador" e "revisor", sem nome de modelo.
"""
import concurrent.futures as cf, json, math, os, re, statistics, time
from . import ontologia_congelada as O
from .chamadas import FalhaDeChamada, Parar, estimar_chat, estimar_jev

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'references')
LUNA_MODELO = 'openai/gpt-6-luna'
LUNA_PARAMS = {'reasoning': {'effort': 'medium'}, 'provider': {'sort': 'throughput'}, 'response_format': {'type': 'json_object'}}

RUNS, MAXQ, MAXQ_CTA = 3, 25, 60  # rodadas do Jev (média) e perguntas por requisição
W, RAIO, LAMBDA = 4, 8, 1.0  # linhas por janela, raio dos candidatos de cada fronteira, penalidade por troca de bloco
CORTE_PRECO, CORTE_CTA = 0.5, 0.7  # com 0,7 no CTA, o teste isolado acertou as 12 execuções
GRUPO_JEV, GRUPO_LUNA = 'blocos-classificador', 'blocos-revisao'

# ---------------- blocos e ordem ----------------
B = ['micro_lead', 'lead', 'background_story', 'emotional_story', 'discovery_story', 'marketing_thesis',
     'product_build_up', 'big_offer', 'close', 'qa']
MEIO = {'background_story', 'emotional_story', 'discovery_story', 'marketing_thesis'}
RANK = {'micro_lead': 0, 'lead': 1, 'background_story': 2, 'emotional_story': 2, 'discovery_story': 2,
        'marketing_thesis': 2, 'disc_sol_tese': 2, 'tese_cont': 2, 'product_build_up': 3, 'big_offer': 4, 'close': 5, 'qa': 6}
FICHA = {'micro_lead': '018-microlead', 'lead': '017-lead', 'background_story': '019-background-story', 'emotional_story': '020-emotional-story',
         'discovery_story': '021-discovery-story', 'marketing_thesis': '022-marketing-thesis', 'product_build_up': '023-product-build-up',
         'big_offer': '024-big-offer', 'close': '025-close', 'qa': '056-qa', 'disc_sol_tese': '021-discovery-story', 'tese_cont': '022-marketing-thesis'}
NOME = {'micro_lead': 'Micro-lead', 'lead': 'Lead', 'background_story': 'Background Story', 'emotional_story': 'Emotional Story',
        'discovery_story': 'Discovery Story', 'marketing_thesis': 'Marketing Thesis', 'product_build_up': 'Product Build-Up',
        'big_offer': 'Big Offer', 'close': 'Close', 'qa': 'Q\\&A', 'disc_sol_tese': 'Discovery Story of Solution',
        'tese_cont': 'Marketing Thesis (continuação)'}


def pode(a, b, vis):
    """a -> b (a != b) é permitido, dado o conjunto de blocos já visitados (inclui a). São as regras de ordem que o Luna também recebe."""
    if a == 'micro_lead':
        return b == 'lead'
    if b in ('micro_lead', 'lead'):
        return False
    if b == 'disc_sol_tese':
        return a == 'marketing_thesis' and 'disc_sol_tese' not in vis
    if a == 'disc_sol_tese':
        return b == 'tese_cont'
    if b == 'tese_cont':
        return False
    if b in MEIO:
        return RANK[a] <= 2 and b not in vis
    if b == 'product_build_up':
        return RANK[a] == 2 and 'marketing_thesis' in vis
    if b == 'big_offer':
        return RANK[a] in (2, 3) and 'marketing_thesis' in vis
    if b == 'close':
        return a == 'big_offer'
    if b == 'qa':
        return a == 'close'
    return False


# ---------------- chamadas ----------------
def _espera(t, e):
    return (2 * 2 ** t) if getattr(e, 'code', None) in (429, 529) else (1 + 2 * t)


def post(ctx, tipo, corpo, etapa):
    """tipo 'jev': direto na TypeSafe ou, sem a chave dela, pelo OpenRouter; tipo 'luna': OpenRouter. Repete até 5 vezes."""
    if tipo == 'jev':
        return ctx.chamar('jev', corpo, etapa, tentativas=5, estimativa=estimar_jev(corpo), espera=_espera)
    return ctx.chamar('chat', corpo, etapa, tentativas=5, estimativa=estimar_chat(corpo), espera=_espera)


def fanout1(ctx, state, qs, etapa, maxq, conta):
    keys = list(qs)
    chunks = [keys[i:i + maxq] for i in range(0, len(keys), maxq)]

    def one(ch):
        d = post(ctx, 'jev', {'state': state, 'questions': {k: qs[k] for k in ch}}, etapa)
        u = d.get('usage') or {}
        with ctx.lock:
            conta['jev_req'] += 1
            conta['jev_tokens'] += u.get('input_tokens') or u.get('prompt_tokens') or 0
        return d['answers']
    out = {}
    with cf.ThreadPoolExecutor(len(chunks)) as ex:
        for a in ex.map(one, chunks):
            out.update(a)
    return out


def fanout(ctx, state, qs, etapa, conta, maxq=MAXQ):
    """Todas as perguntas com o mesmo estado, em requisições de `maxq` perguntas; RUNS rodadas em paralelo, com a média."""
    if not qs:
        return {}
    ctx.grupo = GRUPO_JEV
    with cf.ThreadPoolExecutor(RUNS) as ex:
        rs = list(ex.map(lambda r: fanout1(ctx, state, qs, f'{etapa} r{r}', maxq, conta), range(RUNS)))
    out = {}
    for k in qs:
        if qs[k]['type'] == 'noul':
            out[k] = {'noul': sum(r[k]['noul'] for r in rs) / RUNS}
        else:
            pr = {o: sum(r[k]['probabilities'].get(o, 0) for r in rs) / RUNS for o in rs[0][k]['probabilities']}
            out[k] = {'probabilities': pr, 'choice': max(pr, key=pr.get), 'confidence': sum(r[k]['confidence'] for r in rs) / RUNS}
    return out


# ---------------- ontologia ----------------
def descricoes():
    """As descrições dos blocos que o Jev recebe: a `definition` de cada ficha, sem edição (CRIT), e a primeira frase dela (DESC)."""
    crit = {b: ' '.join(O.definicao(f'03-copywriting/{FICHA[b]}.md').split()) for b in B}
    desc = {b: v.split('. ')[0].rstrip('.') for b, v in crit.items()}
    desc.update({'disc_sol_tese': desc['discovery_story'], 'tese_cont': desc['marketing_thesis']})
    return crit, desc


def prompt_luna():
    with open(os.path.join(REF, 'prompt-luna.md'), encoding='utf-8') as f:
        t = f.read()
    return t.split('<!-- PROMPT -->\n', 1)[1].rsplit('\n<!-- FIM -->', 1)[0]


# ---------------- entrada ----------------
def carregar(texto):
    raw = texto.split('\n')
    idx = [i for i, l in enumerate(raw) if l.strip()]
    return raw, idx, [raw[i].strip() for i in idx]


def num(L, a, b):
    return '\n'.join(f'[{i + 1}] {L[i]}' for i in range(max(0, a), min(len(L), b)))


def conferir_entrada(L):
    """A entrada precisa estar organizada (uma frase por linha) e sem títulos de blocos."""
    if len(L) < 20:
        return 'a VSL tem menos de 20 linhas com texto'
    mediana = statistics.median(len(l.split()) for l in L)
    if mediana > 30:
        return f'as linhas têm em média {mediana:.0f} palavras: a VSL parece estar em parágrafos, e não uma frase por linha'
    tit = [l for l in L if re.match(r'^#{1,2} \*\*\d', l)]
    if tit:
        return f'a VSL já tem títulos de blocos (por exemplo, "{tit[0]}")'
    return None


# ---------------- 1) Jev ----------------
def emis(p, lab):
    base = {'disc_sol_tese': 'discovery_story', 'tese_cont': 'marketing_thesis'}.get(lab, lab)
    return math.log(max(p['bloco'].get(base, 0), 1e-4))


def dp(P_):
    labs = B + ['disc_sol_tese', 'tese_cont']
    best = {}  # (bloco, visitados) -> (pontuação, caminho)
    for l0 in ('micro_lead', 'lead'):
        best[(l0, frozenset())] = (emis(P_[0], l0), [l0])
    for t in range(1, len(P_)):
        nb = {}
        for (a, vis), (sc, path) in best.items():
            for b in labs:
                if b == a:
                    cand = ((b, vis), sc + emis(P_[t], b), path + [b])
                elif pode(a, b, vis):
                    v2 = vis | ({b} if b in MEIO or b == 'disc_sol_tese' else set())
                    cand = ((b, frozenset(v2)), sc - LAMBDA + emis(P_[t], b), path + [b])
                else:
                    continue
                if cand[0] not in nb or cand[1] > nb[cand[0]][0]:
                    nb[cand[0]] = (cand[1], cand[2])
        best = nb
    fins = [(v, k) for k, v in best.items() if k[0] in ('close', 'qa') and 'marketing_thesis' in k[1]]
    return max(fins, key=lambda x: x[0][0])[0][1]


def segmentos(starts, path, n):
    S = []
    for s, lab in zip(starts, path):
        if not S or S[-1]['bloco'] != lab:
            S.append({'bloco': lab, 'inicio': s})
    for i, x in enumerate(S):
        x['fim'] = (S[i + 1]['inicio'] if i + 1 < len(S) else n) - 1
    return S


def jev(ctx, L, crit, desc, conta, progresso):
    state = {'definicoes': crit, 'vsl': num(L, 0, len(L))}
    starts = list(range(0, len(L), W))
    qs = {}
    for s in starts:
        e = min(s + W, len(L))
        qs[f'b{s}'] = {'type': 'choice', 'criteria': crit, 'instructions': f'A que bloco de construção pertencem as linhas [{s+1}] a [{e}] de `vsl`, olhando a função do trecho inteiro em volta, e não sinais isolados? Depois que um bloco começa, a VSL não volta para um anterior.'}
        qs[f'p{s}'] = {'type': 'noul', 'instructions': f'As linhas [{s+1}] a [{e}] de `vsl` apresentam o produto que a pessoa vai poder ter ou comprar (o nome dele dito como algo que ela pode receber)?'}
    progresso('Dividindo a VSL nos blocos: classificando os trechos')
    A = fanout(ctx, state, qs, 'blocos janelas', conta)
    P_ = [{'bloco': A[f'b{s}']['probabilities'], 'conf': A[f'b{s}']['confidence'], 'apresenta_produto': A[f'p{s}']['noul']} for s in starts]
    S = segmentos(starts, dp(P_), len(L))
    # fronteiras: todos os candidatos de todas as fronteiras numa leva só
    prod = next((s for s, p in zip(starts, P_) if p['apresenta_produto'] >= 0.8), None)
    qs, meta = {}, {}
    for i in range(1, len(S)):
        A_, B_ = S[i - 1], S[i]
        lo, hi = A_['inicio'] + 1, B_['fim']
        cands = [c for c in range(B_['inicio'] - RAIO, B_['inicio'] + RAIO + 1) if lo <= c <= hi]
        if B_['bloco'] == 'big_offer' and prod is not None:  # a primeira apresentação do produto entra como candidata
            cands += [c for c in range(prod - 2, prod + W + 2) if lo <= c <= hi and c not in cands]
        for c in cands:
            qs[f'f{i}_{c}'] = {'type': 'noul', 'instructions': {
                'pergunta': f'O trecho_antes ainda pertence ao bloco "{NOME[A_["bloco"]]}" e o trecho_depois já começa o bloco "{NOME[B_["bloco"]]}"? Responda sim só se a virada acontece exatamente na primeira linha do trecho_depois.',
                'bloco_antes': desc[A_['bloco']], 'bloco_depois': desc[B_['bloco']],
                'trecho_antes': num(L, c - 10, c), 'trecho_depois': num(L, c, c + 10)}}
        meta[i] = cands
    progresso('Dividindo a VSL nos blocos: conferindo as fronteiras')
    A = fanout(ctx, state, qs, 'blocos fronteiras', conta)
    ev = []
    for i, cands in meta.items():
        sc = {c: A[f'f{i}_{c}']['noul'] for c in cands}
        new = max(sc, key=sc.get)
        ev.append({'i': i, 'de': S[i - 1]['bloco'], 'para': S[i]['bloco'], 'dp': S[i]['inicio'] + 1, 'refinado': new + 1,
                   'scores': {c + 1: round(v, 3) for c, v in sc.items()}, 'prod': (prod + 1) if (prod is not None and S[i]['bloco'] == 'big_offer') else None})
        S[i]['inicio'] = new; S[i - 1]['fim'] = new - 1
    # tipo da discovery + frase cortada, numa leva só
    qs = {}
    for j, x in enumerate(S):
        if x['bloco'] in ('discovery_story', 'disc_sol_tese'):
            qs[f'd{j}'] = {'type': 'choice', 'instructions': f'A discovery story das linhas [{x["inicio"] + 1}] a [{x["fim"] + 1}] de `vsl` conta a descoberta de quê?',
                           'criteria': {'problem': 'Da causa do problema; leva ao mecanismo do problema.', 'solution': 'Da solução; leva ao mecanismo da solução.'}}
        for back in range(3):
            c = x['inicio'] - back
            if j and c > S[j - 1]['inicio'] + 1:
                qs[f'c{j}_{c}'] = {'type': 'noul', 'instructions': f'Em `vsl`, a linha [{c + 1}] continua a frase da linha [{c}], de forma que separar as duas cortaria a frase no meio?'}
    A = fanout(ctx, state, qs, 'blocos discovery e frase cortada', conta)
    for j, x in enumerate(S):
        if f'd{j}' in A:
            x['descobre'] = A[f'd{j}']['choice']
        if j:
            ini = x['inicio']
            while ini > S[j - 1]['inicio'] + 1 and f'c{j}_{ini}' in A and ((L[ini].startswith('… ') and L[ini][2:3].islower()) or A[f'c{j}_{ini}']['noul'] > 0.5):
                ini -= 1
            x['inicio'] = ini; S[j - 1]['fim'] = ini - 1
    return S, ev


# ---------------- 2) Luna ----------------
def nota(e):
    return max(e['scores'].values())


def normalizar_divisao(D):
    """O primeiro bloco começa na linha 1 (a linha 1 pode ser uma marcação de falante)."""
    D = [dict(x) for x in D if isinstance(x, dict)]
    norm = []
    if D and D[0].get('bloco') in ('micro_lead', 'lead') and str(D[0].get('inicio')) != '1':
        norm.append(f"primeiro bloco: linha {D[0].get('inicio')} → 1"); D[0]['inicio'] = 1
    return D, norm


def divisao_valida(L, D):
    """Chaves conhecidas, começa na linha 1 com micro-lead ou lead, começos em ordem e transições permitidas (pode)."""
    if not D or any(x.get('bloco') not in RANK for x in D):
        return False, 'chave de bloco desconhecida'
    try:
        ini = [int(x['inicio']) for x in D]
    except Exception:
        return False, 'linha inválida'
    if D[0]['bloco'] not in ('micro_lead', 'lead') or ini[0] != 1:
        return False, 'não começa com micro-lead ou lead na linha 1'
    if any(ini[i] <= ini[i - 1] for i in range(1, len(ini))) or ini[-1] > len(L):
        return False, 'começos fora de ordem'
    vis = {D[0]['bloco']}
    for a, b in zip(D, D[1:]):
        if not pode(a['bloco'], b['bloco'], vis):
            return False, f"transição não permitida: {a['bloco']} → {b['bloco']}"
        vis.add(b['bloco'])
    return True, ''


def aplicar_luna(L, S, R, evi):
    """Volta às regras quando a divisão do Luna não vale: os blocos do Jev, com os começos que o Luna deu a eles.
    A proposta é conferida inteira (cada começo depois do anterior); se quebra a ordem, cada fronteira é conferida contra os vizinhos do Jev."""
    prop, rotulo = [], []
    for i, x in enumerate(S):
        r = R[i] if i < len(R) else {}
        rotulo.append(r.get('bloco') == x['bloco'])
        n_l = int(r.get('inicio') or x['inicio'] + 1) if rotulo[-1] else x['inicio'] + 1
        prop.append(n_l if i else 1)
    inteira = all(prop[i] > prop[i - 1] for i in range(1, len(prop))) and prop[-1] <= len(L)
    S2, dec = json.loads(json.dumps(S)), []
    for i, x in enumerate(S):
        r = R[i] if i < len(R) else {}
        n_l = prop[i]
        if inteira:
            ok = rotulo[i]
        else:
            ok = rotulo[i] and (i == 0 or n_l > S[i - 1]['inicio'] + 1) and n_l <= (S[i + 1]['inicio'] if i + 1 < len(S) else len(L))
        if i and ok:
            S2[i]['inicio'] = n_l - 1
        dec.append({'bloco': x['bloco'], 'jev': x['inicio'] + 1, 'luna': int(r.get('inicio') or x['inicio'] + 1), 'aceito': ok})
    for i in range(len(S2) - 1):
        S2[i]['fim'] = S2[i + 1]['inicio'] - 1
    return S2, dec


def luna(ctx, L, S, ev, conta):
    """Uma chamada: o Luna escreve a divisão final com a ontologia; o código confere as regras."""
    evi = {e['i']: e for e in ev}
    docs, vistos = ['06-vsl/001-vsl.md'], set()
    for b in B:
        if FICHA[b] not in vistos:
            vistos.add(FICHA[b]); docs.append(f'03-copywriting/{FICHA[b]}.md')
    sys_ = prompt_luna() + '\n\n# Ontologia\n\n' + '\n\n'.join(f'## Documento: {rel}\n\n{O.documento(rel)}' for rel in docs)
    div = [{'bloco': x['bloco'], 'nome': NOME[x['bloco']], 'inicio': x['inicio'] + 1, **({'nota': round(nota(evi[i]), 2)} if i else {})} for i, x in enumerate(S)]
    user = json.dumps({'divisao_do_classificador': div, 'vsl': num(L, 0, len(L))}, ensure_ascii=False)
    t = time.time()
    ctx.grupo = GRUPO_LUNA
    try:
        d = post(ctx, 'luna', {'model': LUNA_MODELO, 'messages': [{'role': 'system', 'content': sys_}, {'role': 'user', 'content': user}], **LUNA_PARAMS}, 'blocos revisao')
        u = d.get('usage') or {}
        conta['luna_chamadas'] += 1
        conta['luna_tokens_entrada'] += u.get('prompt_tokens') or 0; conta['luna_tokens_saida'] += u.get('completion_tokens') or 0
        R = json.loads(d['choices'][0]['message']['content'])
        if not isinstance(R, dict):
            raise ValueError('resposta não é um objeto JSON')
    except Parar:
        raise
    except Exception as e:
        return S, {'chamou': False, 'falhou': str(e)[:300], 'tempo_s': round(time.time() - t, 1)}
    D, norm = normalizar_divisao(R.get('divisao') or [])
    ok, erro = divisao_valida(L, D)
    if ok:
        S2 = []
        for j, x in enumerate(D):
            fim = (int(D[j + 1]['inicio']) - 2) if j + 1 < len(D) else len(L) - 1
            y = {'bloco': x['bloco'], 'inicio': int(x['inicio']) - 1, 'fim': fim}
            if x['bloco'] in ('discovery_story', 'disc_sol_tese') and x.get('descobre') in ('problem', 'solution'):
                y['descobre'] = x['descobre']
            S2.append(y)
        dec = [{'bloco': x['bloco'], 'luna': int(x['inicio']), 'funcao': x.get('funcao'), 'motivo': x.get('motivo')} for x in D]
    else:
        Rk = []
        for x in S:
            m = next((y for y in D if y.get('bloco') == x['bloco']), {})
            Rk.append({'bloco': x['bloco'], 'inicio': m.get('inicio', x['inicio'] + 1)})
        S2, dec = aplicar_luna(L, S, Rk, evi)
    return S2, {'chamou': True, 'tempo_s': round(time.time() - t, 1), 'divisao_valida': ok, 'erro': erro, 'normalizacoes': norm,
                'mudancas': R.get('mudancas'), 'decisoes': dec, 'resposta': R, 'documentos': docs}


# ---------------- 3) frase cortada nas fronteiras do Luna ----------------
def corta_frase(ctx, L, S, idxs, conta):
    state = {'vsl': num(L, 0, len(L))}
    qs = {}
    for j in idxs:
        for back in range(3):
            c = S[j]['inicio'] - back
            if c > S[j - 1]['inicio'] + 1:
                qs[f'c{j}_{c}'] = {'type': 'noul', 'instructions': f'Em `vsl`, a linha [{c + 1}] continua a frase da linha [{c}], de forma que separar as duas cortaria a frase no meio?'}
    if not qs:
        return S
    A = fanout(ctx, state, qs, 'blocos frase cortada nas fronteiras revistas', conta)
    for j in idxs:
        ini = S[j]['inicio']
        while ini > S[j - 1]['inicio'] + 1 and f'c{j}_{ini}' in A and ((L[ini].startswith('… ') and L[ini][2:3].islower()) or A[f'c{j}_{ini}']['noul'] > 0.5):
            ini -= 1
        S[j]['inicio'] = ini; S[j - 1]['fim'] = ini - 1
    return S


# ---------------- 4) o fechamento começa logo depois do primeiro CTA de compra ----------------
CRIT_CTA = {
    'pede_compra': 'A linha pede para a pessoa fazer agora a ação de compra: clicar no botão, escolher o pacote, fazer o pedido, garantir a vaga ou fazer a inscrição.',
    'descreve': 'A linha fala do botão, do clique, da escolha do pacote ou da compra, mas não pede para a pessoa fazer isso agora (descreve o que acontece quando ela clicar, conta o que outras pessoas escolhem, explica a página de pagamento).',
    'outro_cta': 'A linha pede uma ação que não é a compra (assistir até o fim, prestar atenção, salvar, comentar).',
    'nada': 'Nenhuma das anteriores.'}


def pergunta_preco(L, n):
    return {'type': 'noul', 'instructions': {
        'pergunta': 'A linha_alvo revela o preço que a pessoa vai pagar pelo produto, ou seja, quanto vai ser cobrado (à vista, parcelado, por unidade ou por pacote)? '
                    'Valores de referência e de âncora ("deveria valer…", "não vou cobrar nem…", o preço de outros produtos ou tratamentos) não são o preço. '
                    'Leia a linha_alvo dentro da `vsl`: a frase pode começar na linha anterior ou continuar na seguinte.',
        'definicao_de_preco': O.definicao('03-copywriting/047-price.md').strip(),
        'linha_alvo': f'[{n + 1}] {L[n]}'}}


def pergunta_cta(L, n):
    return {'type': 'choice', 'criteria': CRIT_CTA, 'instructions': {
        'pergunta': 'O que a linha_alvo faz em relação à compra? Leia a linha_alvo dentro da `vsl`: a frase pode começar na linha anterior ou continuar na seguinte.',
        'definicao_de_cta': O.definicao('03-copywriting/016-cta.md').strip(),
        'linha_alvo': f'[{n + 1}] {L[n]}'}}


def fim_da_frase(L, c):
    """O índice da linha seguinte ao fim da frase que passa pela linha de índice c (linhas com "… " + minúscula continuam a frase)."""
    n = c + 1
    while n < len(L) and L[n].startswith('… ') and L[n][2:3].islower():
        n += 1
    return n


def fechamento_pelo_cta(ctx, L, S, conta):
    ib = next((i for i, x in enumerate(S) if x['bloco'] == 'big_offer'), None)
    ic = next((i for i, x in enumerate(S) if x['bloco'] == 'close'), None)
    if ib is None or ic is None:
        return S, {'chamou': False, 'motivo': 'sem Big Offer ou sem fechamento na divisão'}
    state = {'vsl': num(L, 0, len(L))}
    linhas = range(S[ib]['inicio'], len(L))
    A = fanout(ctx, state, {f'p{n}': pergunta_preco(L, n) for n in linhas}, 'blocos preco', conta, MAXQ_CTA)
    preco = {n + 1: round(A[f'p{n}']['noul'], 3) for n in linhas}
    P = next((n for n in preco if preco[n] >= CORTE_PRECO), None)
    C = None
    if P:
        busca = range(P - 1, len(L))
        A = fanout(ctx, state, {f'c{n}': pergunta_cta(L, n) for n in busca}, 'blocos primeiro cta', conta, MAXQ_CTA)
        cta = {n + 1: round(A[f'c{n}']['probabilities'].get('pede_compra', 0), 3) for n in busca}
        C = next((n for n in cta if cta[n] >= CORTE_CTA), None)
    f = fim_da_frase(L, C - 1) + 1 if C else None
    antes = S[ic]['inicio'] + 1
    limite = S[ic + 1]['inicio'] + 1 if ic + 1 < len(S) else len(L) + 1
    r = {'chamou': True, 'primeiro_preco': P, 'primeiro_cta': C, 'fechamento': f, 'fechamento_antes': antes,
         'aplicado': bool(f and S[ib]['inicio'] + 1 < f < limite)}
    if r['aplicado']:
        S[ic]['inicio'] = f - 1; S[ic - 1]['fim'] = f - 2
    return S, r


# ---------------- saída ----------------
def titulos(S):
    H, top, sub = {}, 0, 0
    for i, x in enumerate(S):
        b = x['bloco']
        if b in ('micro_lead', 'lead'):
            if not any(y['bloco'] in ('micro_lead', 'lead') for y in S[:i]):
                top += 1; sub = 0
                H.setdefault(x['inicio'], []).append(f'# **{top:02d}\\. Leads**')
            sub += 1
            H.setdefault(x['inicio'], []).append(f'## **{top}.{sub}. {NOME[b]}**')
        elif b in ('disc_sol_tese', 'tese_cont'):
            sub += 1
            H.setdefault(x['inicio'], []).append(f'## **{top}.{sub}. {NOME[b]}**')
        else:
            top += 1; sub = 0
            nm = NOME[b]
            if b == 'discovery_story':
                nm += ' Of Problem' if x.get('descobre') == 'problem' else ' Of Solution'
            H.setdefault(x['inicio'], []).append(f'# **{top:02d}\\. {nm}**')
    return H


def renderizar(raw, idx, L, S):
    """Insere os títulos antes das linhas, sem mexer no texto. Devolve o texto e a linha de cada título no texto de saída."""
    H = titulos(S)
    pos = {idx[i]: i for i in range(len(L))}
    out, onde = [], {}
    for j, l in enumerate(raw):
        if j in pos and pos[j] in H:
            onde[pos[j]] = len(out) + 1
            for h in H[pos[j]]:
                out += [h, '']
        out.append(l)
    return '\n'.join(out), onde


def titulo(x):
    """O nome do bloco como aparece no título (sem a numeração e sem o escape do Markdown)."""
    nm = NOME[x['bloco']].replace('\\', '')
    if x['bloco'] == 'discovery_story':
        nm += ' Of Problem' if x.get('descobre') == 'problem' else ' Of Solution'
    return nm


def relatorio(L, S, S_jev, lu, cta, onde, meta):
    jev_ini = {x['bloco']: x['inicio'] + 1 for x in S_jev}
    dec = {d['bloco']: d for d in lu.get('decisoes', []) if 'funcao' in d}
    r = ['# Blocos da VSL', '',
         f"{meta['linhas']} linhas com texto. Tempo: {meta['tempo_s']['total']} s. Custo: US$ {meta['custo_usd']['total']:.4f} "
         f"(classificador US$ {meta['custo_usd']['classificador']:.4f}, estimado pelos tokens; revisor US$ {meta['custo_usd']['revisor']:.4f}).", '',
         '| Bloco | Linha da VSL | Linha do título no texto dividido | Primeira frase | Classificador | O que o trecho faz (revisor) |',
         '| --- | --- | --- | --- | --- | --- |']
    for x in S:
        nm = NOME[x['bloco']].replace('\\', '') + ({'problem': ' (problema)', 'solution': ' (solução)'}.get(x.get('descobre'), '') if x['bloco'] == 'discovery_story' else '')
        j = jev_ini.get(x['bloco'])
        frase = L[x['inicio']][:100].replace('|', '\\|')
        r.append(f"| {nm} | {x['inicio'] + 1} | {onde.get(x['inicio'], 1)} | {frase} | {j if j else 'não marcou'} | {(dec.get(x['bloco'], {}).get('funcao') or '').replace('|', '/')} |")
    pend = []
    if not lu.get('chamou'):
        pend.append('**A revisão com a ontologia falhou.** A divisão é só a do classificador: confira com atenção ou rode de novo.')
    elif not lu.get('divisao_valida'):
        pend.append(f"A divisão do revisor quebrou as regras de ordem ({lu.get('erro')}). Ficaram os blocos do classificador, com os começos que o revisor deu a eles.")
    if lu.get('mudancas'):
        r += ['', f"**Blocos que o revisor tirou ou acrescentou em relação ao classificador:** {lu['mudancas']}"]
    if cta.get('chamou'):
        if cta.get('aplicado'):
            c = cta['primeiro_cta']
            r += ['', f"**Fechamento:** começa na linha {cta['fechamento']}, logo depois do primeiro CTA de compra (linha {c}: \"{L[c - 1][:120]}\"). "
                      f"O primeiro preço apareceu na linha {cta['primeiro_preco']}."]
        else:
            pend.append(f"A regra do primeiro CTA não foi aplicada (preço na linha {cta.get('primeiro_preco')}, CTA na linha {cta.get('primeiro_cta')}). "
                        f"O fechamento ficou onde o revisor marcou (linha {cta.get('fechamento_antes')}).")
    else:
        pend.append(f"Sem a regra do primeiro CTA: {cta.get('motivo')}.")
    for x in S[1:]:  # a checagem de frase cortada pode não alcançar um começo colado no do bloco anterior
        l = L[x['inicio']]
        if l.startswith('… ') and l[2:3].islower():
            pend.append(f"{NOME[x['bloco']].replace(chr(92), '')} começa no meio de uma frase (a linha {x['inicio'] + 1} continua a anterior). "
                        f"Confira onde o bloco deve começar.")
    if lu.get('normalizacoes'):
        pend.append('Ajuste do código: ' + '; '.join(lu['normalizacoes']) + '.')
    r += ['', '## Para conferir', ''] + ([f'- {p}' for p in pend] if pend else ['- Nada fora do normal.'])
    return '\n'.join(r) + '\n'


def dividir(ctx, texto, progresso=lambda texto: None):
    """Divide o texto organizado. Devolve {'dividida', 'blocos', 'relatorio', 'meta'}; sem divisão possível, 'dividida' é o texto sem títulos."""
    raw, idx, L = carregar(texto)
    problema = conferir_entrada(L)
    if problema:
        return {'dividida': texto, 'blocos': [], 'relatorio': f'# Blocos da VSL\n\nA divisão em blocos não foi feita: {problema}.\n',
                'meta': {'recusada': problema, 'linhas': len(L)}}
    conta = {'jev_req': 0, 'jev_tokens': 0, 'luna_chamadas': 0, 'luna_tokens_entrada': 0, 'luna_tokens_saida': 0}
    antes = dict(ctx.custos)
    crit, desc = descricoes()
    t0 = time.time()
    S, ev = jev(ctx, L, crit, desc, conta, progresso)
    S_jev = json.loads(json.dumps(S))
    t1 = time.time()
    progresso('Dividindo a VSL nos blocos: revisando a divisão com a ontologia')
    S, lu = luna(ctx, L, S, ev, conta)
    t2 = time.time()
    ini_jev = {x['inicio'] for x in S_jev}
    progresso('Dividindo a VSL nos blocos: marcando onde começa o fechamento')
    S = corta_frase(ctx, L, S, [i for i in range(1, len(S)) if S[i]['inicio'] not in ini_jev], conta)
    S, cta = fechamento_pelo_cta(ctx, L, S, conta)
    t3 = time.time()
    dividida, onde = renderizar(raw, idx, L, S)
    gasto = {g: ctx.custos.get(g, 0.0) - antes.get(g, 0.0) for g in (GRUPO_JEV, GRUPO_LUNA)}
    meta = {'pipeline': 'V3j', 'linhas': len(L), 'ontologia': O.origem().get('commit_do_vault'),
            'tempo_s': {'classificador': round(t1 - t0, 1), 'revisor': round(t2 - t1, 1), 'frase_e_cta': round(t3 - t2, 1), 'total': round(t3 - t0, 1)},
            'custo_usd': {'classificador': round(gasto[GRUPO_JEV], 4), 'revisor': round(gasto[GRUPO_LUNA], 4), 'total': round(sum(gasto.values()), 4)},
            'chamadas': conta, 'divisao_classificador': [(x['bloco'], x['inicio'] + 1) for x in S_jev],
            'divisao_final': [{'bloco': x['bloco'], 'linha_vsl': x['inicio'] + 1, 'linha_saida': onde.get(x['inicio']), 'descobre': x.get('descobre')} for x in S],
            'revisao': lu, 'fechamento_pelo_cta': cta, 'fronteiras_classificador': ev}
    blocos = [{'bloco': x['bloco'], 'titulo': titulo(x), 'linha': x['inicio'] + 1, 'linha_saida': onde.get(x['inicio'])} for x in S]
    return {'dividida': dividida, 'blocos': blocos, 'relatorio': relatorio(L, S, S_jev, lu, cta, onde, meta), 'meta': meta}
