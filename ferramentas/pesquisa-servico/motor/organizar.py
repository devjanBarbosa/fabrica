"""Organiza a transcrição no formato de copy do Derick (a skill `organiza-transcricao` v1.3, portada para o servidor).

Fonte: `derick-ai-mcp/system/skills/organiza-transcricao/scripts/organizar.py`. Mesmos passos, prompts (`references/`, copiados
do vault) e conferência palavra por palavra (`conferir.py`, cópia exata). O que mudou para o servidor:
- as chamadas passam pelo `Contexto` do job (resposta em disco na hora, teto de custo, parar em 401/402/403);
- a entrada é o texto da transcrição (e não um arquivo), e o resultado volta como dicionário (sem gravar arquivos);
- as pendências não resolvidas voltam numa lista, sem travar (o relatório em Markdown com o nome do modelo não é gerado).
"""
import concurrent.futures as cf, json, os, re, threading, time
from . import conferir as C
from . import chamadas
from .chamadas import FalhaDeChamada, Parar, estimar_chat

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'references')
MODELO = 'openai/gpt-6-luna'
PARAMS = {'reasoning': {'effort': 'medium'}, 'provider': {'sort': 'throughput'}, 'response_format': {'type': 'json_object'}}
MAX_PENDENCIAS = 200


def _ler(nome):
    with open(os.path.join(REF, nome), encoding='utf-8') as f:
        return f.read()


def modelo_json(ctx, modelo, sistema, usuario, etapa, tentativas=5):
    """Uma chamada de chat que devolve JSON. Repete com espera crescente em 429, erro de servidor, tempo esgotado ou JSON inválido."""
    corpo = {'model': modelo, 'messages': [{'role': 'system', 'content': sistema}, {'role': 'user', 'content': usuario}], **PARAMS}
    erro = None
    for t in range(tentativas):
        try:
            d = ctx.chamar('chat', corpo, etapa, tentativas=1, estimativa=estimar_chat(corpo))
            return json.loads(d['choices'][0]['message']['content'])
        except Parar:
            raise
        except Exception as e:
            erro = e
            if t + 1 < tentativas:
                chamadas.dormir(2 * 2 ** t)
    raise FalhaDeChamada(etapa, erro)


# ---------------- 2. quem fala ----------------
def falantes(ctx, F, modelo):
    numeradas = '\n'.join(f'[{i + 1}] {f}' for i, f in enumerate(F))
    r = modelo_json(ctx, modelo, _ler('prompt-falantes.md'), numeradas, 'organizacao falantes')
    ids = {x['id']: x for x in r.get('falantes', []) if isinstance(x, dict) and 'id' in x}
    turnos, ultimo = [], 0
    for t in r.get('turnos', []):
        try:
            n = int(t.get('frase', 0)) - 1
        except (TypeError, ValueError, AttributeError):
            continue
        if t.get('falante') in ids and n >= ultimo and (n > ultimo or not turnos):
            turnos.append({'inicio': n, 'falante': t['falante'], 'certeza': t.get('certeza', 'alta'), 'motivo': t.get('motivo', '')}); ultimo = n
    if not turnos or turnos[0]['inicio'] != 0:
        turnos.insert(0, {'inicio': 0, 'falante': (turnos[0]['falante'] if turnos else 'Speaker 1'), 'certeza': 'baixa', 'motivo': 'início sem turno'})
    if not ids:
        ids = {'Speaker 1': {'id': 'Speaker 1', 'papel': 'Narrador', 'como_identifiquei': 'não identificado'}}
    juntos = []  # dois turnos seguidos da mesma pessoa viram um só (senão a marcação se repete)
    for t in turnos:
        if juntos and juntos[-1]['falante'] == t['falante']:
            continue
        juntos.append(t)
    return list(ids.values()), juntos, r.get('grafia_dos_nomes', [])


# ---------------- 3. pedaços ----------------
def segmentos(F, turnos, alvo):
    """Trechos de uma pessoa só; um turno longo vira vários trechos, cortados em fim de frase."""
    segs = []
    for k, t in enumerate(turnos):
        fim = turnos[k + 1]['inicio'] if k + 1 < len(turnos) else len(F)
        cur, primeiro = [], True
        for f in F[t['inicio']:fim]:
            cur.append(f)
            if sum(len(x.split()) for x in cur) >= alvo:
                segs.append({'turno': k, 'primeiro': primeiro, 'texto': ' '.join(cur)}); cur, primeiro = [], False
        if cur:
            segs.append({'turno': k, 'primeiro': primeiro, 'texto': ' '.join(cur)})
    for i, s in enumerate(segs):
        s['id'] = f't{i + 1}'
    return segs


def pedacos(segs, alvo):
    out, cur = [], []
    for s in segs:
        if cur and sum(len(x['texto'].split()) for x in cur) + len(s['texto'].split()) > alvo * 1.2:
            out.append(cur); cur = []
        cur.append(s)
    if cur:
        out.append(cur)
    return out


# ---------------- 4. organizar e conferir ----------------
def nota(L, difs):
    f = C.formato(L)
    fora = len(f['sem_pontuacao_no_fim']) + len(f['minuscula_sem_reticencias']) + len(f['longas'])  # "…" colado o código ajusta sozinho
    return 10 * len(difs) + fora, fora


def organizar_pedaco(ctx, i, ped, todos, sistema, nomes, modelo):
    anterior = ' '.join(' '.join(s['texto'] for s in todos[i - 1]).split()[-60:]) if i else '(início do vídeo)'
    base = {'contexto_anterior': anterior, 'trechos': [{'id': s['id'], 'texto': s['texto']} for s in ped]}
    if nomes:
        base['grafia_dos_nomes'] = nomes
    original = ' '.join(s['texto'] for s in ped)

    def tentar(aviso=None):
        u = dict(base, **({'aviso_sobre_sua_versao_anterior': aviso} if aviso else {}))
        r = modelo_json(ctx, modelo, sistema, json.dumps(u, ensure_ascii=False), f'organizacao pedaco {i + 1}' + (' nova versao' if aviso else ''))
        por_id = {t.get('id'): [l.strip() for l in t.get('linhas', []) if isinstance(l, str) and l.strip()]
                  for t in r.get('trechos', []) if isinstance(t, dict)}
        linhas = {s['id']: por_id.get(s['id'], []) for s in ped}
        todas = [l for s in ped for l in linhas[s['id']]]
        correcoes = [c for c in r.get('correcoes', []) if isinstance(c, dict)]
        difs, _ = C.diferencas(original, ' '.join(todas), correcoes)
        return {'linhas': linhas, 'correcoes': correcoes, 'difs': difs, 'nota': nota(todas, difs), 'n': len(todas)}

    v = [tentar()]
    pontos, fora = v[0]['nota']
    if v[0]['difs'] or fora > max(3, 0.02 * v[0]['n']):
        av = []
        if v[0]['difs']:
            av.append('Estas mudanças de palavra apareceram sem estar na lista de correções: '
                      + '; '.join(f'"{d[1] or "(nada)"}" virou "{d[2] or "(nada)"}"' for d in v[0]['difs'][:15])
                      + '. Mantenha o que foi dito; só corrija, e declare em "correcoes", o que for erro evidente de transcrição.')
        if fora:
            f = C.formato([l for s in ped for l in v[0]['linhas'][s['id']]])
            ex = (f['sem_pontuacao_no_fim'] + f['minuscula_sem_reticencias'] + f['longas'])[:4]
            av.append(f'{fora} linhas ficaram fora do formato (sem pontuação no fim, começando em minúscula sem "… " ou longas demais), '
                      f'por exemplo: {json.dumps(ex, ensure_ascii=False)}.')
        v.append(tentar(' '.join(av)))
    melhor = min(v, key=lambda x: x['nota'][0])
    melhor['versoes'] = [{'mudancas_nao_declaradas': len(x['difs']), 'linhas_fora_do_formato': x['nota'][1], 'escolhida': x is melhor} for x in v]
    return melhor


# ---------------- 5. montar ----------------
def pontuacao(linhas):
    """Só pontuação e caixa, nunca palavra: '...' vira '…', vírgula no fim vira '…', linha que continua a frase ganha '… ', linha depois de dois-pontos começa em maiúscula."""
    out = []
    for l in linhas:
        l = l.replace('...', '…')
        l = re.sub(r'^…(?=\S)', '… ', l)  # a continuação começa com "… ", com espaço
        if l.endswith(','):
            l = l[:-1] + '…'
        if out and l[:1].islower() and out[-1].endswith('…'):
            l = '… ' + l
        elif out and l[:1].islower() and out[-1].endswith(':'):  # depois de dois-pontos, a linha nova começa em maiúscula
            l = l[0].upper() + l[1:]
        out.append(l)
    return out


def negrito_uma_vez(blocos):
    vistos = set()

    def troca(m):
        k = m.group(1).strip().lower()
        if k in vistos:
            return m.group(1)
        vistos.add(k); return m.group(0)
    return [re.sub(r'\*\*(?!\\\[)(.+?)\*\*', troca, b) if not C.ROTULO.match(b) else b for b in blocos]


def pendencias(F, turnos, rel):
    """O que a conferência não resolveu, em frases curtas para quem vai conferir (não trava o preparo)."""
    out = [f"Mudança de palavra não declarada: …{ctx} [{de or '∅'}] → [{para or '∅'}]" for op, de, para, ctx in rel['mudancas_nao_declaradas']]
    nomes = (('sem_pontuacao_no_fim', 'Linha sem pontuação no fim'), ('minuscula_sem_reticencias', 'Linha em minúscula sem "… "'),
             ('reticencias_sem_espaco', 'Linha que começa com "…" colado na palavra'), ('longas', f'Linha com mais de {C.PALAVRAS_LONGA} palavras'))
    for k, nome in nomes:
        out += [f'{nome}: {l}' for l in rel['formato'][k]]
    out += [f"Falante incerto: {t['falante']}, a partir de \"{F[t['inicio']][:90]}\" ({t['motivo']})" for t in turnos if t['certeza'] == 'baixa']
    if len(out) > MAX_PENDENCIAS:
        out = out[:MAX_PENDENCIAS] + [f'… e mais {len(out) - MAX_PENDENCIAS} pendências do mesmo tipo.']
    return out


def run(ctx, bruto, modelo=MODELO, alvo=900, progresso=lambda texto: None):
    """Organiza o texto da transcrição. Devolve {'md', 'falantes', 'correcoes', 'pendencias', ...}."""
    t0 = time.time()
    texto = C.limpar(bruto)
    F = C.frases(texto)
    if not F:
        return {'md': '', 'falantes': [], 'turnos': [], 'grafia_dos_nomes': [], 'correcoes': [], 'pendencias': ['A transcrição veio vazia.'],
                'conferencia': None, 'frases': 0, 'pedacos': 0, 'tempo_s': {'total': 0}}
    progresso('Organizando a transcrição: identificando quem fala')
    elenco, turnos, nomes = falantes(ctx, F, modelo)
    t1 = time.time()
    varios = len({t['falante'] for t in turnos}) > 1
    papel = {x['id']: x.get('papel', '') for x in elenco}
    segs = segmentos(F, turnos, alvo)
    peds = pedacos(segs, alvo)
    sistema = _ler('prompt-organizar.md').replace('{{FORMATO}}', _ler('formato.md'))
    feitos, lock = [0], threading.Lock()
    progresso(f'Organizando a transcrição no formato de copy: 0 de {len(peds)} pedaços prontos')

    def um(i):
        r = organizar_pedaco(ctx, i, peds[i], peds, sistema, nomes, modelo)
        with lock:
            feitos[0] += 1
            n = feitos[0]
        progresso(f'Organizando a transcrição no formato de copy: {n} de {len(peds)} pedaços prontos')
        return r
    with cf.ThreadPoolExecutor(len(peds)) as ex:
        res = list(ex.map(um, range(len(peds))))
    t2 = time.time()
    blocos, correcoes = [], []
    for ped, r in zip(peds, res):
        correcoes += r['correcoes']
        for s in ped:
            L = pontuacao(r['linhas'][s['id']])
            if varios and s['primeiro'] and L:
                fal = turnos[s['turno']]['falante']
                blocos.append(f"**\\[{fal}\\] 一 {papel.get(fal, '')}:**  \n{L[0]}")
                L = L[1:]
            blocos += L
    blocos = negrito_uma_vez(blocos)
    md = '\n\n'.join(blocos) + '\n'
    rel = C.relatorio(texto, md, correcoes)
    return {'md': md, 'falantes': elenco, 'turnos': turnos, 'grafia_dos_nomes': nomes, 'correcoes': correcoes,
            'pendencias': pendencias(F, turnos, rel), 'conferencia': rel, 'frases': len(F), 'pedacos': len(peds),
            'versoes_por_pedaco': [r['versoes'] for r in res],
            'tempo_s': {'falantes': round(t1 - t0, 1), 'organizar': round(t2 - t1, 1), 'total': round(time.time() - t0, 1)}}
