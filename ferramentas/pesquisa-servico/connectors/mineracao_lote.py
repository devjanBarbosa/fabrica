"""Mineração em lote da biblioteca de anúncios (1.0.50, plano seção 5d; recurso `mineracao_lote`).

Uma chamada para o plano de buscas inteiro: o servidor dispara as buscas ao mesmo tempo, junta e tira as repetições. O app
acompanha sem o modelo, mostra os anúncios de cada busca no painel e devolve ao modelo só a tabela consolidada curta, com o
detalhe num recibo. O contrato é o do servidor (`gateway/motor/mineracao.py`; DIARIO, seção S, 17:35):

- começar: `POST /research/meta/lote` `{"consultas": [{"q": "termo ou link da biblioteca", "pais": "BR"}],
  "limite_por_consulta": 100}`. O servidor espera até 150 s e devolve o estado (abaixo);
- acompanhar: `GET /research/meta/lote/{lote_id}` → o mesmo estado;
- estado: `{"lote_id", "estado": "rodando|pronto|erro", "andamento", "buscas" (quantas), "terminadas", "erro",
  "por_busca": [{"consulta", "pais", "estado": "na_fila|rodando|pronta|incompleta|sem_resposta|erro", "coletados",
  "coleta_id", "erro", "avisos"}]}` e, pronto, `"anuncios_coletados", "anuncios_unicos", "tabela", "detalhe", "observacao"`.
  `detalhe` são os anúncios únicos, cada um com `consultas` (os rótulos `"<q> (<PAÍS>)"` das buscas que o acharam).

A busca que termina enquanto o lote ainda roda é lida pela rota de sempre (`POST /research/meta` com `coleta_id`, que não
gasta cota), para aparecer no painel na hora e não se perder se o lote parar. O app manda `url` (o link da biblioteca, como o
`planejar_buscas_vsl` devolve) ou `consulta` (um termo), e o `rotulo`; para o servidor, os dois viram `q`, e o rótulo fica no
app. A mesma busca duas vezes (mesmo `q`, sem diferença de maiúsculas, e mesmo país) vira uma só, como no servidor, para os
índices das buscas baterem com `por_busca`.
"""
import re
import time
from urllib.parse import quote, urlsplit

# Serviço de pesquisa (Etapa B): a metade do servidor roda no mesmo processo (mineracao_servidor.py); o despacho dela faz o papel do
# transporte assinado, com a mesma parada em 401/402/403. É a única linha mudada deste arquivo.
from mineracao_servidor import chamar as _chamar, MotorBloqueado  # noqa: F401

INTERVALO_S = 3
PRAZO_S = 900
MAX_BUSCAS = 30
ESPERA_DO_POST_S = 200  # o servidor segura o POST até 150 s
TERMINADAS = ('pronta', 'incompleta', 'sem_resposta', 'erro')
COM_ITENS = ('pronta', 'incompleta', 'sem_resposta')


def validar(consultas, limite):
    """As buscas no formato do app ({url|consulta, pais, rotulo}) → [{q, pais, rotulo, url|consulta}], sem repetir busca."""
    if not isinstance(consultas, list) or not 1 <= len(consultas) <= MAX_BUSCAS:
        raise ValueError(f'Envie de 1 a {MAX_BUSCAS} buscas em consultas.')
    if type(limite) is not int or not 1 <= limite <= 2000:
        raise ValueError('limite_por_consulta deve ficar entre 1 e 2000.')
    saida, vistas = [], set()
    for i, c in enumerate(consultas):
        if not isinstance(c, dict):
            raise ValueError(f'A busca {i + 1} precisa ser um objeto com url ou consulta.')
        url, consulta = c.get('url'), c.get('consulta')
        # Correções de 04/12: espaços em volta saem e "ALL" (todos os países) vale, como na Biblioteca de Anúncios (country=ALL) e no
        # ator da Apify (o padrão dele é ALL); 5 falhas de 27/11 a 04/12 eram pais="ALL".
        pais = str(c.get('pais') or 'BR').strip().upper()
        if not re.fullmatch(r'[A-Z]{2}|ALL', pais):
            raise ValueError(f'País inválido na busca {i + 1} ({pais!r}): use o código de 2 letras (BR, US, MX…) ou ALL para todos os países.')
        if isinstance(url, str) and url.strip():
            p = urlsplit(url.strip())
            if p.scheme != 'https' or p.hostname not in ('www.facebook.com', 'facebook.com') or p.path.rstrip('/') != '/ads/library' \
                    or len(url.strip()) > 1000:
                raise ValueError(f'A busca {i + 1} precisa da URL da biblioteca de anúncios (https://www.facebook.com/ads/library/...).')
            item = {'q': url.strip(), 'url': url.strip(), 'pais': pais}
        elif isinstance(consulta, str) and 1 <= len(consulta.strip()) <= 200:
            item = {'q': consulta.strip(), 'consulta': consulta.strip(), 'pais': pais}
        else:
            raise ValueError(f'A busca {i + 1} precisa de url ou consulta.')
        if (item['q'].lower(), pais) in vistas:
            continue  # o servidor também junta: a mesma busca não paga duas vezes
        vistas.add((item['q'].lower(), pais))
        rotulo = c.get('rotulo') or c.get('keyword') or consulta or ''
        if isinstance(rotulo, str) and rotulo.strip():
            item['rotulo'] = rotulo.strip()[:120]
        saida.append(item)
    return saida


def corpo_do_servidor(consultas, limite):
    return {'consultas': [{'q': c['q'], 'pais': c['pais']} for c in consultas], 'limite_por_consulta': limite}


def rotulo_do_servidor(q, pais):
    return f'{q} ({pais})'  # o rótulo que o servidor põe em detalhe[].consultas e tabela[].consultas


def _conferir(dado):
    if not isinstance(dado, dict) or dado.get('estado') not in ('rodando', 'pronto', 'erro'):
        raise ValueError('Estado do lote inválido.')
    lote = dado.get('lote_id')
    if not isinstance(lote, str) or not re.fullmatch(r'[a-f0-9]{32}', lote):
        raise ValueError('O servidor não confirmou o lote de buscas.')
    return dado


def iniciar(consultas, limite):
    """POST no formato do servidor. Ele espera até 150 s e já devolve o estado (muitas vezes pronto)."""
    return _conferir(_chamar('POST', '/research/meta/lote', corpo_do_servidor(consultas, limite), timeout=ESPERA_DO_POST_S))


def estado(lote_id):
    return _conferir(_chamar('GET', '/research/meta/lote/' + quote(lote_id, safe=''), timeout=60))


def itens_da_coleta(coleta_id):
    """Os anúncios de uma busca pela rota de sempre (`/research/meta` com `coleta_id`; ler não gasta cota)."""
    itens, inicio = [], 0
    for _ in range(200):
        dado = _chamar('POST', '/research/meta', {'coleta_id': coleta_id, 'inicio': inicio}, timeout=60)
        itens += [x for x in dado.get('itens') or [] if isinstance(x, dict) and not x.get('error')]
        proximo = dado.get('proximo_inicio')
        if not isinstance(proximo, int) or proximo <= inicio:
            break
        inicio = proximo
    return itens


def buscas_do_estado(dado, consultas):
    """`por_busca` do servidor → [{indice, rotulo, consulta, pais, estado, coletados, coleta_id, erro, avisos}]."""
    saida = []
    for i, b in enumerate(dado.get('por_busca') or []):
        if not isinstance(b, dict):
            continue
        c = consultas[i] if i < len(consultas) else {}
        linha = {'indice': i, 'rotulo': c.get('rotulo') or c.get('consulta') or b.get('consulta')}
        linha.update({k: b[k] for k in ('consulta', 'pais', 'estado', 'coletados', 'coleta_id', 'erro', 'avisos') if b.get(k) is not None})
        saida.append(linha)
    return saida


def itens_do_detalhe(detalhe, consultas):
    """Os anúncios únicos do servidor, de volta a cada busca que os achou (pelo rótulo `"<q> (<PAÍS>)"`)."""
    indice = {rotulo_do_servidor(c['q'], c['pais']): i for i, c in enumerate(consultas)}
    por_busca = {i: [] for i in range(len(consultas))}
    for a in detalhe or []:
        if not isinstance(a, dict):
            continue
        limpo = {k: v for k, v in a.items() if k != 'consultas'}
        for r in a.get('consultas') or []:
            if r in indice:
                por_busca[indice[r]].append(limpo)
    return por_busca


def tabela_com_rotulos(tabela, consultas):
    """A tabela do servidor com os rótulos do app no lugar de `"<q> (<PAÍS>)"` (o link inteiro não vai para o modelo)."""
    nomes = {rotulo_do_servidor(c['q'], c['pais']): c.get('rotulo') or c['q'] for c in consultas}
    saida = []
    for linha in tabela or []:
        if isinstance(linha, dict):
            novas = {k: v for k, v in linha.items() if k != 'consultas'}
            novas['buscas'] = [nomes.get(r, r) for r in (linha.get('consultas') or [])]
            saida.append(novas)
    return saida


def coletar(consultas, limite, avisar=lambda texto: None, mostrar=lambda busca, itens: None, dormir=None, prazo_s=None, relogio=None,
            leitura_ate_s=None):
    """Começa o lote (POST) e acompanha (GET) até o fim, sem o modelo. `consultas` já validadas (`validar`).
    Devolve (estado final, itens por índice da busca); o estado final traz `buscas` como lista (`buscas_do_estado`), `total`,
    `prontas` e, pronto, a `tabela` do servidor com os rótulos do app."""
    dormir = dormir or time.sleep
    relogio = relogio or time.monotonic
    prazo_s = PRAZO_S if prazo_s is None else prazo_s
    comeco = relogio()
    atual = iniciar(consultas, limite)
    lote = atual['lote_id']
    itens, mostradas, ultimo, falhas = {}, set(), None, 0

    def ler(b):
        if b['indice'] in itens:
            return
        # Serviço (correções de 30/11): depois de leitura_ate_s, as buscas prontas que faltam ler ficam para a próxima chamada (o mesmo
        # lote, sem pagar), para a resposta sair antes do corte do repasse.
        if leitura_ate_s is not None and relogio() - comeco >= leitura_ate_s:
            return
        if b.get('estado') in COM_ITENS and b.get('coleta_id'):
            try:
                itens[b['indice']] = itens_da_coleta(b['coleta_id'])
            except MotorBloqueado:
                raise
            except Exception:
                return  # tenta de novo na próxima volta; no fim, o detalhe do servidor cobre
        elif b.get('estado') == 'erro':
            itens[b['indice']] = []

    def mostrar_novas(buscas):
        for b in buscas:
            if b['indice'] in itens and b['indice'] not in mostradas and b.get('estado') in TERMINADAS:
                mostradas.add(b['indice'])
                if b.get('estado') != 'erro':
                    mostrar(b, itens[b['indice']])

    while True:
        buscas = buscas_do_estado(atual, consultas)
        terminadas = sum(1 for b in buscas if b.get('estado') in TERMINADAS)
        texto = atual.get('andamento') or f'{terminadas} de {len(consultas)} buscas terminadas'
        if texto != ultimo:
            avisar(texto)
            ultimo = texto
        fim = atual['estado'] in ('pronto', 'erro') or relogio() - comeco >= prazo_s
        if atual['estado'] == 'pronto':
            do_detalhe = itens_do_detalhe(atual.get('detalhe'), consultas)
            for b in buscas:
                if b['indice'] not in itens:
                    itens[b['indice']] = [] if b.get('estado') == 'erro' else do_detalhe.get(b['indice'], [])
        else:
            for b in buscas:
                if b.get('estado') in TERMINADAS:
                    ler(b)
        mostrar_novas(buscas)
        if fim:
            final = {k: v for k, v in atual.items() if k not in ('detalhe', 'por_busca')}
            final.update(lote_id=lote, buscas=buscas, total=len(consultas), prontas=terminadas)
            if isinstance(atual.get('tabela'), list):
                final['tabela'] = tabela_com_rotulos(atual['tabela'], consultas)
            return final, itens
        dormir(INTERVALO_S)
        try:
            atual = estado(lote)
            falhas = 0
        except MotorBloqueado:
            raise
        except Exception:
            falhas += 1
            if falhas >= 5:
                raise
            dormir(min(30, INTERVALO_S * falhas))


def tabela_local(itens_por_busca, rotulos):
    """A tabela consolidada quando o servidor não manda a dele: um anunciante e domínio por linha, sem repetir anúncio."""
    from research_rules import normalize_ads
    todos = []
    for indice, lista in itens_por_busca.items():
        for a in lista:
            todos.append({**a, '_origem': rotulos.get(indice) or f'busca {indice + 1}'})
    norm = normalize_ads(todos)
    grupos = {}
    for a in norm['anuncios']:
        chave = (a.get('pagina_nome') or 'Anunciante não informado', (a.get('dominios') or ['sem destino'])[0])
        g = grupos.setdefault(chave, {'anunciante': chave[0], 'dominio': chave[1], 'anuncios': 0, 'com_video': 0, 'buscas': [],
                                      'exemplo_ad_id': a['ad_id'], 'destino': (a.get('destinos_originais') or [None])[0]})
        g['anuncios'] += 1
        g['com_video'] += 1 if a.get('video') else 0
        for o in a.get('origens') or []:
            if o not in g['buscas']:
                g['buscas'].append(o)
    linhas = sorted(grupos.values(), key=lambda g: (-g['anuncios'], g['anunciante']))
    return linhas, norm['total_unicos'], norm['duplicados_removidos']
