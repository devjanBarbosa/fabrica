"""Montagem da dissecação final da 1.0.50 (`finalizar_dissecacao_vsl`, contrato seção 5.2), sem o modelo.

1. Confere os rótulos de cada seção da ficha contra a gramática fechada (`modelos/gramatica`, o `gramatica.yaml` do vault).
   A lógica é a de `derick-ai-mcp/system/tools/precisao/gramatica.py`: só o rótulo em negrito fora da gramática é problema;
   sem negrito, é texto comum. O apêndice de compatibilidade não entra na conferência (não é seção do modelo).
2. Embute o conteúdo dos documentos ligados no lugar de cada link `[[...]]` (os títulos de dentro descem três níveis).
3. Acrescenta o "Mapa dos blocos" (por código, do esqueleto) no apêndice "08 Compatibilidade 1.0.49" (08, e não 07: no vault e no briefing, "07" é a Linhagem;
   pontos de quebra, Q13). Um apêndice escrito ainda como "# 07 - Compatibilidade 1.0.49" é renumerado para 08.
   Com o recurso `ficha_sem_apendice` (1.0.54, Derick, 15/10), nada disso: a ficha segue só o molde aprovado, e as fronteiras dos
   blocos (`fronteiras_dos_blocos`, os mesmos dados do mapa) vão só para o registro da dissecação.
"""
import collections
import difflib
import re
import unicodedata

import yaml

SECAO = re.compile(r"^#{1,3} ((\d+(?:\.\d+)?)\.?|(\d\d) -)")
LINK = re.compile(r"\[\[([^\[\]\n]+?)\]\]")
COMPAT = re.compile(r"compatibilidade", re.I)
TITULO_COMPAT = '# 08 - Compatibilidade 1.0.49'
COMPAT_ANTIGO = re.compile(r'^#\s+07\s*[-–—]\s*compatibilidade\b.*$', re.I)  # o número de antes (colidia com a Linhagem)


# --- a gramática (porte de gramatica.py) ------------------------------------------------------------------------------

def chave(r):
    t = "".join(c for c in unicodedata.normalize("NFD", r or "") if unicodedata.category(c) != "Mn").lower()
    t = re.sub(r"^\d+\.\s*", "", t)
    t = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", t)
    t = re.sub(r"\b(n|\d+)\b", "#", t)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z#/ ]", " ", t)).strip()


def rotulo(linha):
    t = re.sub(r"^\s*(?:- |\d+\.\s)", "", linha).strip()
    t = re.sub(r"^#+\s*", "", t)
    m = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", t)
    if m:
        r = m.group(1).strip()
        return r[:-1].strip() if r.endswith(":") else (r if m.group(2).startswith(":") else None)
    m = re.match(r'^([^":“*\[\]]{1,60}?):(\s|$)', t)
    return m.group(1).strip() if m else None


def ler_gramatica(texto_yaml):
    dado = yaml.safe_load(texto_yaml or '') or {}
    secoes = dado.get('secoes') if isinstance(dado, dict) else None
    if not isinstance(secoes, dict) or not secoes:
        raise ValueError('Gramática da ficha indisponível ou vazia.')
    return {str(s): {str(k) for k in (v or {})} for s, v in secoes.items()}


def parecidos(k, opcoes, n=3):
    """Os rótulos permitidos mais perto: primeiro a mesma palavra inicial, depois as palavras em comum, depois a grafia."""
    palavras = set(k.split())

    def nota(o):
        ow = set(o.split())
        return (o.split()[:1] == k.split()[:1], len(palavras & ow) / (len(palavras | ow) or 1), difflib.SequenceMatcher(None, k, o).ratio())
    bons = [o for o in opcoes if o and (palavras & set(o.split()) or difflib.SequenceMatcher(None, k, o).ratio() >= 0.4)]
    return sorted(bons, key=nota, reverse=True)[:n]


def conferir_gramatica(ficha, gramatica):
    """Todos os rótulos em negrito fora da gramática, com a linha, a seção e o rótulo esperado mais próximo."""
    problemas = []
    secao = None
    for n, l in enumerate((ficha or '').split('\n'), 1):
        if re.match(r'^#{1,6}\s', l) and COMPAT.search(l):
            secao = None
            continue
        m = SECAO.match(l)
        if m:
            secao = m.group(2) or m.group(3)
            continue
        r = rotulo(l)
        if not r or secao not in gramatica:
            continue
        negrito = bool(re.match(r"^\s*(?:- |\d+\.\s)?(?:#+\s*)?\*\*", l))
        k = chave(r)
        if k in gramatica[secao] or not negrito:
            continue
        perto = parecidos(k, gramatica[secao])
        problemas.append({'linha': n, 'secao': secao, 'rotulo': r, 'rotulo_esperado': perto[0] if perto else None,
                          'alternativas': perto[1:], 'trecho': l.strip()[:160]})
    return problemas


# --- a correção dos rótulos sem o modelo (1.0.54, ficha_sem_apendice) ---------------------------------------------------

NEGRITO = re.compile(r"\*\*(.+?)\*\*")


def eh_campo_parecido(rotulo_, opcoes):
    """O rótulo parece um campo da seção (um erro de grafia que o modelo precisa trocar pelo rótulo certo): alguma opção começa
    com a mesma palavra ou tem semelhança de 0,6 ou mais. Senão, o negrito marca só um título de conteúdo."""
    k = chave(rotulo_)
    primeira = k.split()[:1]
    return any(o.split()[:1] == primeira or difflib.SequenceMatcher(None, k, o).ratio() >= 0.6 for o in opcoes if o)


def soltar_rotulos(ficha, problemas, gramatica):
    """A correção determinística dos rótulos: quando o rótulo em negrito não parece nenhum campo da seção, tira o negrito
    (o texto fica igual, e sem negrito ele é texto comum, como a gramática manda). Devolve (ficha, trocas, problemas que
    sobram). Rótulo parecido com um campo fica para o modelo (a gramática só tem os rótulos normalizados, sem acento)."""
    linhas = (ficha or '').split('\n')
    trocas, sobram = [], []
    for p in problemas:
        n = p.get('linha')
        if p.get('tipo', 'rotulo') != 'rotulo' or not isinstance(n, int) or not 1 <= n <= len(linhas) \
                or eh_campo_parecido(p.get('rotulo') or '', gramatica.get(p.get('secao'), ())):
            sobram.append(p)
            continue
        antes = linhas[n - 1]
        depois = NEGRITO.sub(lambda m: m.group(1), antes, count=1)
        if depois == antes:
            sobram.append(p)
            continue
        linhas[n - 1] = depois
        trocas.append({'linha': n, 'secao': p.get('secao'), 'rotulo': p.get('rotulo'), 'antes': antes.strip()[:160], 'depois': depois.strip()[:160]})
    return '\n'.join(linhas), trocas, sobram


def trecho_do_rotulo(linha):
    """O trecho exato do rótulo em negrito na linha (o `de` de uma troca), com os dois pontos quando estão dentro."""
    m = NEGRITO.search(linha or '')
    return m.group(0) if m else None


# --- os links ---------------------------------------------------------------------------------------------------------

def nome_do_link(alvo):
    alvo = alvo.split('|', 1)[0].split('#', 1)[0].strip().replace('\\', '/')
    nome = alvo.rsplit('/', 1)[-1]
    return nome[:-3] if nome.lower().endswith('.md') else nome


def descer_titulos(texto, niveis=3):
    return re.sub(r'(?m)^(#{1,6})(\s)', lambda m: '#' * min(6, len(m.group(1)) + niveis) + m.group(2), texto)


def embutir(ficha, resolver):
    """Troca cada link pelo nome e põe o conteúdo do documento logo depois da linha. `resolver(nome)` → (titulo, texto) ou
    None. Devolve (texto, nomes não encontrados, nomes usados)."""
    saida, faltando, usados = [], [], []
    for l in (ficha or '').split('\n'):
        alvos = LINK.findall(l)
        if not alvos:
            saida.append(l)
            continue
        depois = []
        for alvo in alvos:
            nome = nome_do_link(alvo)
            achado = resolver(nome)
            if not achado:
                if nome not in faltando:
                    faltando.append(nome)
                continue
            if nome in usados:
                l = l.replace('[[' + alvo + ']]', f'**{nome}** (conteúdo incorporado acima)', 1)
                continue
            usados.append(nome)
            l = l.replace('[[' + alvo + ']]', f'**{nome}** (conteúdo incorporado abaixo)', 1)
            depois += ['', f'<!-- início do conteúdo de {nome} -->', descer_titulos(achado[1].strip()),
                       f'<!-- fim do conteúdo de {nome} -->', '']
        saida.append(l)
        saida += depois
    return '\n'.join(saida), faltando, usados


# --- o mapa dos blocos --------------------------------------------------------------------------------------------------

def _tempo(t):
    if not isinstance(t, (int, float)):
        return ''
    return f"{int(t) // 60:02d}:{int(t) % 60:02d}"


def _celula(s):
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    return s.replace('|', '\\|')


def _grupos(construcoes, resumo=None):
    """Cada bloco: (título, primeira construção, última construção, início e fim em segundos). Pelo resumo (o plano do maestro
    ou a divisão), ou, sem ele, pela ordem das construções."""
    por_id = {c['id']: c for c in construcoes}
    grupos = []
    if resumo:
        for r in resumo:
            de, ate = por_id.get(r.get('de')), por_id.get(r.get('ate'))
            if de and ate:
                grupos.append((r.get('titulo') or r.get('bloco'), de, ate, r.get('inicio_s'), r.get('fim_s')))
    else:
        ordem = collections.OrderedDict()
        for c in construcoes:
            ordem.setdefault((c.get('bloco'), c.get('sub')), []).append(c)
        for (bloco, sub), cs in ordem.items():
            titulo = re.sub(r'^\d+(?:\.\d+)*\.?\s+', '', sub or bloco or 'Bloco')
            grupos.append((titulo, cs[0], cs[-1], cs[0].get('inicio_s'), cs[-1].get('fim_s')))
    return grupos


def fronteiras_dos_blocos(construcoes, resumo=None):
    """Os dados do Mapa dos blocos, sem a tabela: bloco, de, até, início e fim em segundos (para o registro da dissecação)."""
    return [{'bloco': titulo, 'de': de['id'], 'ate': ate['id'],
             'inicio_s': ini if isinstance(ini, (int, float)) else None, 'fim_s': fim if isinstance(fim, (int, float)) else None}
            for titulo, de, ate, ini, fim in _grupos(construcoes, resumo)]


def mapa_dos_blocos(construcoes, resumo=None):
    """Tabela no formato do molde da 1.0.49 (`Mapa dos blocos`): bloco, estado, primeira e última frase literal, fonte."""
    linhas = ['### Mapa dos blocos', '',
              'Gerado pelo app a partir do esqueleto da transcrição (as construções C001… e os tempos do áudio).', '',
              '| Bloco / tipo de descoberta | Estado | Primeira frase literal | Última frase literal | Fonte e localização |',
              '|---|---|---|---|---|']
    for titulo, de, ate, ini, fim in _grupos(construcoes, resumo):
        tempo = f" · {_tempo(ini)} a {_tempo(fim)}" if isinstance(ini, (int, float)) and isinstance(fim, (int, float)) else ''
        linhas.append(f"| {_celula(titulo)} | presente | {_celula(de['texto'])} | {_celula(ate['texto'])} | "
                      f"{de['id']}–{ate['id']}{tempo} (transcrição da VSL) |")
    return '\n'.join(linhas) + '\n'


def acrescentar_compatibilidade(texto, mapa):
    """Põe o mapa no apêndice de compatibilidade; troca um 'Mapa dos blocos' que já esteja lá. Sem apêndice, cria no fim."""
    linhas = texto.split('\n')
    inicio = next((i for i, l in enumerate(linhas) if re.match(r'^#{1,6}\s', l) and COMPAT.search(l)), None)
    if inicio is not None and COMPAT_ANTIGO.match(linhas[inicio]):
        linhas[inicio] = TITULO_COMPAT
    if inicio is None:
        return texto.rstrip('\n') + '\n\n' + TITULO_COMPAT + '\n\n' + mapa, True
    nivel = len(re.match(r'^(#+)', linhas[inicio]).group(1))
    fim = next((i for i in range(inicio + 1, len(linhas)) if re.match(r'^(#{1,%d})\s' % nivel, linhas[i])), len(linhas))
    mapa_i = next((i for i in range(inicio + 1, fim) if re.match(r'^#{1,6}\s+mapa dos blocos', linhas[i], re.I)), None)
    if mapa_i is not None:
        nivel_mapa = len(re.match(r'^(#+)', linhas[mapa_i]).group(1))
        mapa_fim = next((i for i in range(mapa_i + 1, fim) if re.match(r'^(#{1,%d})\s' % nivel_mapa, linhas[i])), fim)
        novas = linhas[:mapa_i] + mapa.rstrip('\n').split('\n') + [''] + linhas[mapa_fim:]
    else:
        novas = linhas[:inicio + 1] + [''] + mapa.rstrip('\n').split('\n') + [''] + linhas[inicio + 1:]
    return '\n'.join(novas), False


# --- os blocos montados por código a partir do plano (decisão do coordenador sobre a pergunta K1 → C, 14/10) ----------

def ler_plano(texto):
    """O plano do maestro, salvo como documento só com o JSON (aceita também o JSON entre cercas)."""
    import json
    t = (texto or '').strip()
    m = re.match(r'^```(?:json)?\s*\n(.*)\n```\s*$', t, re.S)
    if m:
        t = m.group(1)
    try:
        plano = json.loads(t)
    except ValueError:
        return None
    return plano if isinstance(plano, dict) and isinstance(plano.get('arquivos'), list) else None


def arquivo_do_plano(plano, nome):
    """A entrada de `arquivos[]` cujo `arquivo` (sem .md) é o nome do link."""
    if not plano:
        return None
    alvo = nome[:-3] if nome.lower().endswith('.md') else nome
    for a in plano.get('arquivos') or []:
        if not isinstance(a, dict) or not isinstance(a.get('arquivo'), str):
            continue
        arq = a['arquivo'][:-3] if a['arquivo'].lower().endswith('.md') else a['arquivo']
        if arq == alvo or arq.casefold() == alvo.casefold():
            return a
    return None


def _fala(c, plano):
    corrigidos = plano.get('speakers_corrigidos') if isinstance(plano.get('speakers_corrigidos'), dict) else {}
    if isinstance(corrigidos.get(c['id']), str) and corrigidos[c['id']].strip():
        return corrigidos[c['id']].strip()
    speakers = plano.get('speakers') if isinstance(plano.get('speakers'), dict) else {}
    bruto = c.get('speaker') or ''
    if isinstance(speakers.get(bruto), str) and speakers[bruto].strip():
        return speakers[bruto].strip()
    return bruto.split(' · ', 1)[-1] if bruto else 'Falante não identificado'


def bloco_do_plano(entrada, construcoes, plano):
    """O conteúdo do arquivo de bloco (modelo transcricao-blocos), sem o modelo: as construções de fases[0].de a
    fases[-1].ate, uma por item (Speaker e Texto literal), nas fases do plano. Devolve (texto, problema)."""
    fases = [f for f in entrada.get('fases') or [] if isinstance(f, dict)]
    ids = [c['id'] for c in construcoes]
    if not fases or fases[0].get('de') not in ids or fases[-1].get('ate') not in ids:
        return None, 'As fases do plano não apontam para construções do esqueleto (de e até).'
    inicio, fim = ids.index(fases[0]['de']), ids.index(fases[-1]['ate'])
    if fim < inicio:
        return None, 'No plano, a fase termina antes de começar.'
    linhas = ['## Estrutura']
    if entrada.get('familia_label') or entrada.get('familia'):
        linhas.append(f"- Família: {('HIPÓTESE: ' if entrada.get('familia_hipotese') else '')}{entrada.get('familia_label') or entrada.get('familia')}"
                      + (f" · `{entrada['familia']}`" if entrada.get('familia') else ''))
    if entrada.get('bloco'):
        linhas.append(f"- Bloco: {entrada['bloco']}")
    if entrada.get('variante'):
        linhas.append(f"- Variante: `{entrada['variante']}`")
    linhas.append('- Fases:')
    linhas += [f"\t{i}. {f.get('label') or f.get('id') or 'Fase'}" + (f" · `{f['id']}`" if f.get('id') else '') for i, f in enumerate(fases, 1)]
    linhas.append('## Copy')
    posicao = {c: i for i, c in enumerate(ids)}
    for n, f in enumerate(fases, 1):
        a, b = posicao.get(f.get('de')), posicao.get(f.get('ate'))
        if a is None or b is None or b < a:
            return None, f"A fase {n} do plano não aponta para construções do esqueleto."
        linhas.append(f"### Fase {n}: {f.get('label') or f.get('id') or 'Fase'}" + (f" · `{f['id']}`" if f.get('id') else ''))
        for c in construcoes[a:b + 1]:
            texto = c['texto'].replace('"', '“', 1).replace('"', '”', 1) if c['texto'].count('"') == 2 else c['texto'].replace('"', "'")
            linhas += [f"<!-- {c['id']} -->", '- Speaker:', f"\t- {_fala(c, plano)}", f'- Texto: "{texto}"']
    return '\n'.join(linhas) + '\n', None


TITULOS_DOS_BLOCOS = {'micro-lead': 'Micro-lead', 'lead': 'Lead', 'background-story': 'Background Story', 'emotional-story': 'Emotional Story',
                      'discovery-story': 'Discovery Story', 'transformation-story': 'Transformation Story', 'marketing-thesis': 'Marketing Thesis',
                      'argumento': 'Marketing Thesis', 'product-build-up': 'Product Build-Up', 'big-offer': 'Big Offer', 'close': 'Close', 'qa': 'Q&A'}


def resumo_do_plano(plano, construcoes):
    """O mapa dos blocos pelo plano do maestro (arquivos e fases, de/até), que corrige as fronteiras da divisão automática
    pelas regras aprovadas (decisão do coordenador, 14/10). Arquivo sem fases válidas fica fora (aviso)."""
    por_id = {c['id']: c for c in construcoes}
    saida, fora = [], []
    for a in (plano or {}).get('arquivos') or []:
        if not isinstance(a, dict):
            continue
        fases = [f for f in a.get('fases') or [] if isinstance(f, dict)]
        de, ate = (fases[0].get('de'), fases[-1].get('ate')) if fases else (None, None)
        nome = str(a.get('arquivo') or '')
        nome = nome[:-3] if nome.lower().endswith('.md') else nome
        if de not in por_id or ate not in por_id:
            fora.append(nome or '?')
            continue
        bloco = str(a.get('bloco') or '')
        titulo = TITULOS_DOS_BLOCOS.get(bloco, bloco.replace('-', ' ').title() or 'Bloco') + (f' ({nome})' if nome else '')
        saida.append({'bloco': bloco, 'titulo': titulo, 'de': de, 'ate': ate,
                      'inicio_s': por_id[de].get('inicio_s'), 'fim_s': por_id[ate].get('fim_s')})
    return saida, fora


# --- as conferências da 1.0.54 (conferencias_da_dissecacao; as 5 VSLs em paralelo, 15/10/2026) -------------------------

# Os títulos das seções no molde aprovado: as 19 fichas do vault e o exemplo-ficha da sem-apendice usam "# 01 - Venda do Conteúdo".
# Nas 5 VSLs, as fichas vieram em três formatos ("# 01 - …", "## 01. …" e os dois misturados na mesma ficha).
SECOES_DO_MOLDE = {'01': 'Venda do Conteúdo', '02': 'Venda da Confiança', '03': 'Venda da Esperança', '04': 'Venda do Valor',
                   '05': 'Venda do Impulso', '06': 'Pontos em Aberto'}
# Um título com o número da seção (1 a 9, com ou sem o zero) e o nome; "### 1.1. Big Idea" não entra (o número tem ponto e dígito).
TITULO_NUMERADO = re.compile(r'^(#{1,6})\s*(0?[1-9])(?!\.?\d)\s*[.)·:–—-]?\s*(.*?)\s*:?\s*$')


def titulo_da_secao(numero):
    return f'# {numero} - {SECOES_DO_MOLDE[numero]}'


def conferir_titulos(ficha):
    """Os títulos das seções 01 a 06 num formato só, o do molde (`# 01 - Venda do Conteúdo`). Devolve (ficha, trocas, problemas,
    avisos): o título com o nome certo em outro formato o app troca sozinho (a linha fica no lugar; o texto não muda); o número
    com o nome de outra seção é problema, para o modelo; seção que falta, repetida ou texto antes da 01 é aviso."""
    nomes = {chave(n): k for k, n in SECOES_DO_MOLDE.items()}
    linhas = (ficha or '').split('\n')
    trocas, problemas, avisos, vistas = [], [], [], collections.Counter()
    primeira = None
    for i, l in enumerate(linhas):
        m = TITULO_NUMERADO.match(l)
        if not m:
            continue
        numero = m.group(2).zfill(2)
        dono = nomes.get(chave(m.group(3)))
        if dono is None:
            continue  # um título numerado que não é seção do molde (07 Linhagem, 08 Compatibilidade, um título de conteúdo)
        if dono != numero:
            problemas.append({'tipo': 'titulo', 'linha': i + 1, 'trecho': l.strip()[:160], 'de': l,
                              'problema': f'O número {numero} não é o da seção "{SECOES_DO_MOLDE[dono]}" (no molde, {titulo_da_secao(dono)}).',
                              'titulo_esperado': titulo_da_secao(dono)})
            continue
        primeira = i if primeira is None else primeira
        vistas[numero] += 1
        certo = titulo_da_secao(numero)
        if l != certo:
            linhas[i] = certo
            trocas.append({'linha': i + 1, 'antes': l.strip()[:160], 'depois': certo})
    faltam = [titulo_da_secao(k) for k in SECOES_DO_MOLDE if not vistas[k]]
    if faltam:
        avisos.append('A ficha não tem as seções: ' + ', '.join(faltam) + '. Se a dissecação é inteira, elas faltam no molde.')
    repetidas = [titulo_da_secao(k) for k, n in vistas.items() if n > 1]
    if repetidas:
        avisos.append('Seções repetidas na ficha: ' + ', '.join(repetidas) + '.')
    antes = [l for l in linhas[:primeira or 0] if l.strip() and not re.match(r'^\s*<!--.*-->\s*$', l)]
    if primeira and antes:
        avisos.append(f'A ficha tem {len(antes)} linha(s) antes de "{titulo_da_secao("01")}" (como "{antes[0].strip()[:80]}"); '
                      'no molde, ela começa no título 01.')
    return '\n'.join(linhas), trocas, problemas, avisos


VERSAO_FICHA = re.compile(r'^\s*<!--\s*versao_ficha:\s*[^>]*?-->\s*$\n?', re.M)


def sem_versao_ficha(texto):
    """Tira os cabeçalhos `<!-- versao_ficha: N -->` que vieram na ficha: só o do app (a versão atual) fica na dissecação.
    Devolve (texto, cabeçalhos tirados)."""
    tirados = [m.group(0).strip() for m in VERSAO_FICHA.finditer(texto or '')]
    return VERSAO_FICHA.sub('', texto or ''), tirados


INICIO_DO_CONTEUDO = re.compile(r'<!-- início do conteúdo de (.+?) -->\n(.*?)<!-- fim do conteúdo de \1 -->', re.S)
SEM_CLASSIFICACAO = re.compile(r'Família:\s*A definir|`a-definir`|`fase-a-definir`')


def blocos_sem_classificacao(texto):
    """Os blocos embutidos na dissecação com família, variante ou fases "A definir" (o plano do maestro deixa assim: no app, ninguém
    classifica famílias e fases, porque o registro de famílias está só no vault). Devolve [{bloco, linhas}]."""
    saida = []
    for m in INICIO_DO_CONTEUDO.finditer(texto or ''):
        n = sum(1 for l in m.group(2).split('\n') if SEM_CLASSIFICACAO.search(l))
        if n:
            saida.append({'bloco': m.group(1), 'linhas': n})
    return saida
