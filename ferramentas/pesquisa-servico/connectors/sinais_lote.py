"""Sinais de escala em lote (1.0.52; recurso `sinais_em_lote`).

Uma chamada mede os sinais de uma lista de campanhas e já devolve a classe de cada uma, pela mesma regra de
`classificar_campanha_pesquisa` (`research_rules.qualify`). Antes, o modelo fazia isso em dezenas de voltas: o tráfego voltava com
`coleta_id` e era consultado de novo (9 consultas numa pesquisa de 14/10), as variantes iam uma URL por chamada e a classificação
uma campanha por chamada.

As regras são as da skill encontrar-qualificar-campanhas 1.4.0 (passos 7, 9 e 12) e do recurso operacional:
- **os sinais só depois da elegibilidade.** Primeiro, as conferências sem custo (variantes e duração, em paralelo); só a campanha
  elegível (nenhum critério reprovado nem faltando) entra nas medições pagas (Similarweb e Trends, também em paralelo);
- **sinal de domínio** (anúncios por domínio, Similarweb) só conta com `identidade_atual_confirmada`; sem ela, o Similarweb nem é
  pago;
- **ausência não vale zero:** domínio que o Similarweb não devolveu, coleta que não terminou no teto de espera, Trends sem dados ou
  playlist que não abriu ficam como pendência, com o motivo, e nunca entram como valor zero;
- **o Trends nunca vira sinal sozinho:** o detector só aponta pico candidato (com as pesquisas relacionadas do último mês, para a
  conferência do contexto). O sinal de Trends entra quando o modelo confirma a associação e o passa em `sinais`;
- **consultas distintas do mesmo tipo contam um sinal** (o `qualify` guarda um por tipo).

Cada resposta paga vai ao disco assim que chega (`gravar`), e a mesma lista pode ser retomada com o `lote_id`: o que já foi medido é
reaproveitado e a coleta do Similarweb em andamento é consultada de novo, sem nova coleta paga. Os provedores são injetados
(`Provedores`), para os testes rodarem sem rede.
"""
import math
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

from research_rules import analyze_timeline, domain, norm, qualify

MAX_CAMPANHAS = 30
MAX_TERMOS = 3                 # termos do Trends por campanha (produto, expert, nome chiclete)
DOMINIOS_POR_COLETA = 10       # o limite do servidor por coleta do Similarweb
ESPERA_PADRAO_S = 240          # as duas coletas reais de 14/10 levaram ~2 e ~3,5 min
ESPERA_MAXIMA_S = 480          # abaixo do limite de 600 s das ferramentas no executor do ChatGPT
INTERVALO_S = 10
TRENDS_SIMULTANEOS = 3        # o servidor aceita 4 chamadas de provedor ao mesmo tempo por membro (gateway/main.py)
JANELA_TRENDS_DIAS = 30        # a janela atual do recurso operacional; a série de 12 meses é o contexto
MES_SIMILARWEB_DIAS = 92       # mês do Similarweb mais antigo que isso não vale como sinal atual
TERMINAIS = ('SUCCEEDED', 'FAILED', 'ABORTED', 'TIMED-OUT')
CHAVES_ELEGIBILIDADE = ('pais_correto', 'mercado_correto', 'player_aceito', 'compra_oculta', 'e_vsl', 'duracao_segundos', 'pais')


class Parar(Exception):
    """Erro de acesso, crédito ou limite (401, 402, 403, 429): nenhuma chamada paga nova começa depois dele."""


class Provedores:
    """As chamadas de fora. Cada uma devolve o dado bruto ou levanta exceção; `Parar` interrompe as pagas."""

    def __init__(self, trafego_iniciar, trafego_consultar, trends, relacionadas, inventario, duracao, dormir=time.sleep,
                 relogio=time.monotonic):
        self.trafego_iniciar = trafego_iniciar        # (dominios) -> {'coleta_id', 'estado'}
        self.trafego_consultar = trafego_consultar    # (coleta_id, inicio) -> {'estado', 'itens', 'proximo_inicio'}
        self.trends = trends                          # (termo, geo) -> recibo com dados.timeline_data e id
        self.relacionadas = relacionadas              # (termo, geo) -> recibo com dados (RELATED_QUERIES do último mês)
        self.inventario = inventario                  # (url) -> o retorno de inventariar_variantes_vsl
        self.duracao = duracao                        # (url_m3u8) -> o retorno de medir_duracao_playlist
        self.dormir = dormir
        self.relogio = relogio


# --- entrada -------------------------------------------------------------------------------------------------------------

def validar(campanhas):
    if not isinstance(campanhas, list) or not 1 <= len(campanhas) <= MAX_CAMPANHAS:
        raise ValueError(f'Envie de 1 a {MAX_CAMPANHAS} campanhas.')
    saida, vistas = [], set()
    for i, c in enumerate(campanhas):
        if not isinstance(c, dict):
            raise ValueError(f'A campanha {i + 1} precisa ser um objeto.')
        url = c.get('url') if isinstance(c.get('url'), str) and c.get('url').strip() else ''
        dom = c.get('dominio') if isinstance(c.get('dominio'), str) and c.get('dominio').strip() else ''
        if url:
            url = url.strip()
            domain(url)  # URL completa obrigatória
        if dom:
            dom = dom.strip().lower().removeprefix('https://').removeprefix('http://').split('/')[0].removeprefix('www.')
            if not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+', dom):
                raise ValueError(f'Domínio inválido na campanha {i + 1}.')
        elif url:
            dom = dominio_raiz(domain(url))
        if not url and not dom:
            raise ValueError(f'A campanha {i + 1} precisa da url da VSL ou do dominio.')
        ident = str(c.get('id') or c.get('nome') or url or dom).strip()[:200]
        if ident in vistas:
            raise ValueError(f'Campanha repetida: {ident}. Dê um id diferente a cada uma.')
        vistas.add(ident)
        eleg = c.get('elegibilidade')
        if not isinstance(eleg, dict):
            raise ValueError(f'A campanha {ident} precisa de elegibilidade (as chaves de classificar_campanha_pesquisa).')
        termos = c.get('termos_trends') or []
        if not isinstance(termos, list) or any(not isinstance(t, str) or not 1 <= len(t.strip()) <= 100 for t in termos):
            raise ValueError(f'termos_trends da campanha {ident}: lista de textos de até 100 caracteres.')
        sinais = c.get('sinais') or []
        if not isinstance(sinais, list) or any(not isinstance(s, dict) for s in sinais):
            raise ValueError(f'sinais da campanha {ident}: lista de objetos no formato de classificar_campanha_pesquisa.')
        anuncios = c.get('anuncios')
        if anuncios is not None and (type(anuncios) is not int or anuncios < 0):
            raise ValueError(f'anuncios da campanha {ident}: o número de anúncios ativos do domínio (inteiro).')
        m3u8 = c.get('url_m3u8') if isinstance(c.get('url_m3u8'), str) and c.get('url_m3u8').strip() else ''
        if m3u8:
            domain(m3u8.strip())
        geo = str(c.get('geo') or eleg.get('pais') or 'BR').upper()
        if not re.fullmatch(r'[A-Z]{2}', geo):
            raise ValueError(f'geo inválido na campanha {ident}.')
        saida.append({'id': ident, 'url': url, 'dominio': dom, 'elegibilidade': dict(eleg), 'url_m3u8': m3u8.strip(),
                      'termos_trends': list(dict.fromkeys(t.strip() for t in termos))[:MAX_TERMOS], 'sinais': list(sinais),
                      'anuncios': anuncios, 'fonte_anuncios': str(c.get('fonte_anuncios') or '').strip()[:300],
                      'identidade_atual_confirmada': c.get('identidade_atual_confirmada') is True, 'geo': geo})
    return saida


def dominio_raiz(host):
    """O domínio registrável, que é o que o Similarweb mede: oficialbarrigazero.protocolocarlos.com.br → protocolocarlos.com.br,
    pilates.laystrancoso.com → laystrancoso.com. Sufixo de dois níveis comum (com.br, co.uk) conta como um."""
    partes = host.lower().removeprefix('www.').split('.')
    n = 3 if len(partes) >= 3 and len(partes[-1]) == 2 and partes[-2] in SEGUNDO_NIVEL else 2
    return '.'.join(partes[-n:])


SEGUNDO_NIVEL = {'com', 'net', 'org', 'gov', 'edu', 'co', 'ind', 'art', 'blog', 'app', 'adv', 'med', 'eco', 'nom', 'ltd', 'plc', 'ac'}


# --- o lote ----------------------------------------------------------------------------------------------------------------

def estado_vazio(lote_id):
    return {'lote_id': lote_id, 'inventario': {}, 'duracao': {}, 'trafego': {'coletas': {}, 'dominios': {}}, 'trends': {},
            'custo': {'coletas_similarweb': 0, 'dominios_similarweb': 0, 'consultas_trends': 0}, 'parada': None}


class _Lote:
    def __init__(self, estado, gravar, aviso):
        self.estado = estado
        self._gravar = gravar
        self._aviso = aviso or (lambda texto: None)
        self.lock = threading.RLock()

    def mudar(self, fn):
        """Muda o estado e grava em disco na hora (cada resposta paga fica salva assim que chega)."""
        with self.lock:
            fn(self.estado)
            self._gravar(self.estado)

    def aviso(self, texto):
        try:
            self._aviso(texto)
        except Exception:
            pass

    def parado(self):
        return bool(self.estado.get('parada'))


def _erro(exc):
    return str(exc)[:240] or exc.__class__.__name__


def _eleg_medida(c, estado):
    """A elegibilidade com a duração medida pelo lote, quando o modelo não a informou."""
    eleg = dict(c['elegibilidade'])
    if eleg.get('duracao_segundos') is None:
        medida = _duracao_da_campanha(c, estado)
        if medida.get('segundos') is not None:
            eleg['duracao_segundos'] = medida['segundos']
    return eleg


def _duracao_da_campanha(c, estado):
    """A duração do vídeo principal: a playlist informada; senão, o único vídeo que o inventário mediu. Vários vídeos com
    durações diferentes não decidem sozinhos qual é o principal."""
    if c['elegibilidade'].get('duracao_segundos') is not None:
        return {'segundos': c['elegibilidade']['duracao_segundos'], 'fonte': 'informada'}
    if c['url_m3u8']:
        d = estado['duracao'].get(c['url_m3u8']) or {}
        if d.get('segundos') is not None:
            return {'segundos': d['segundos'], 'fonte': d.get('fonte') or c['url_m3u8']}
        return {'pendencia': 'duração não medida: ' + (d.get('erro') or 'playlist não lida')}
    inv = estado['inventario'].get(c['url']) or {}
    medidas = [d for d in inv.get('duracoes') or [] if isinstance(d.get('segundos'), (int, float))]
    distintas = {round(d['segundos']) for d in medidas}
    if len(distintas) == 1:
        return {'segundos': medidas[0]['segundos'], 'fonte': medidas[0].get('fonte') or 'inventário do player'}
    if len(distintas) > 1:
        return {'pendencia': f'{len(distintas)} vídeos com durações diferentes no player; informe a duração do vídeo principal '
                             '(ou url_m3u8)'}
    if inv.get('erro'):
        return {'pendencia': 'inventário não lido: ' + inv['erro']}
    return {'pendencia': 'duração não encontrada no player; informe url_m3u8 ou a duração'}


def _conferencias(lote, campanhas, prov):
    """Fase 1, sem custo: inventário de variantes e duração, em paralelo, para as campanhas que não estão reprovadas."""
    urls, playlists = set(), set()
    for c in campanhas:
        if qualify(c['elegibilidade'], [], 'x')['rejeicoes']:
            continue
        if c['url'] and (c['url'] not in lote.estado['inventario'] or lote.estado['inventario'][c['url']].get('erro')):
            urls.add(c['url'])
        if c['url_m3u8'] and c['elegibilidade'].get('duracao_segundos') is None and \
                lote.estado['duracao'].get(c['url_m3u8'], {}).get('segundos') is None:
            playlists.add(c['url_m3u8'])

    def inventariar(url):
        try:
            r = prov.inventario(url)
            linha = {'resumo': _resumo_inventario(r), 'duracoes': r.get('duracoes') or [], 'em': _agora()}
        except Exception as exc:
            linha = {'erro': _erro(exc), 'em': _agora()}
        lote.mudar(lambda e: e['inventario'].__setitem__(url, linha))

    def medir(url):
        try:
            r = prov.duracao(url)
            linha = {'segundos': r.get('segundos'), 'fonte': r.get('fonte'), 'formato': r.get('formato'), 'em': _agora()}
        except Exception as exc:
            linha = {'erro': _erro(exc), 'em': _agora()}
        lote.mudar(lambda e: e['duracao'].__setitem__(url, linha))

    tarefas = [(inventariar, u) for u in sorted(urls)] + [(medir, u) for u in sorted(playlists)]
    if tarefas:
        lote.aviso(f'Conferindo player e duração de {len(urls) + len(playlists)} página(s) ao mesmo tempo')
        with ThreadPoolExecutor(max_workers=min(8, len(tarefas))) as ex:
            list(ex.map(lambda t: t[0](t[1]), tarefas))


def _resumo_inventario(r):
    variantes = r.get('variantes') or []
    contar = lambda tipo: sum(1 for v in variantes if v.get('tipo') == tipo)
    return {'scripts': len(r.get('scripts') or []), 'videos': contar('video'), 'headlines': contar('headline'),
            'ramos_teste': contar('ramo_teste'), 'ctas': contar('cta'), 'falhas': len(r.get('falhas') or []),
            'url_final': r.get('url_final')}


def _elegiveis(campanhas, estado):
    saida = []
    for c in campanhas:
        r = qualify(_eleg_medida(c, estado), [], 'x')
        if not r['rejeicoes'] and not r['faltantes']:
            saida.append(c)
    return saida


# --- Similarweb ------------------------------------------------------------------------------------------------------------

def _similarweb(lote, campanhas, prov, prazo):
    """Começa as coletas que faltam (até 10 domínios cada), espera todas por dentro até o prazo e guarda as visitas por domínio."""
    est = lote.estado['trafego']
    # Novo, ou parado antes por erro de acesso ou crédito; o que deu erro na coleta paga não é pago de novo sozinho.
    novos = sorted({c['dominio'] for c in campanhas if c['identidade_atual_confirmada']
                    and est['dominios'].get(c['dominio'], {}).get('estado', 'nao_medido') == 'nao_medido'})
    for i in range(0, len(novos), DOMINIOS_POR_COLETA):
        grupo = novos[i:i + DOMINIOS_POR_COLETA]
        if lote.parado():
            lote.mudar(lambda e: e['trafego']['dominios'].update({d: {'estado': 'nao_medido', 'erro': e['parada']} for d in grupo}))
            continue
        try:
            r = prov.trafego_iniciar(grupo)
            coleta = str(r.get('coleta_id') or '')
            if not coleta:
                raise ValueError(r.get('erro') or r.get('detail') or 'a coleta não começou')
        except Parar as exc:
            lote.mudar(lambda e: (e.__setitem__('parada', 'Similarweb: ' + _erro(exc)),
                                  e['trafego']['dominios'].update({d: {'estado': 'nao_medido', 'erro': _erro(exc)} for d in grupo})))
            continue
        except Exception as exc:
            lote.mudar(lambda e: e['trafego']['dominios'].update({d: {'estado': 'erro', 'erro': _erro(exc)} for d in grupo}))
            continue

        def registrar(e, coleta=coleta, grupo=grupo, r=r):
            e['trafego']['coletas'][coleta] = {'dominios': grupo, 'estado': r.get('estado'), 'em': _agora()}
            e['trafego']['dominios'].update({d: {'estado': 'pendente', 'coleta_id': coleta} for d in grupo})
            e['custo']['coletas_similarweb'] += 1
            e['custo']['dominios_similarweb'] += len(grupo)
        lote.mudar(registrar)

    abertas = lambda: [k for k, v in est['coletas'].items() if v.get('estado') not in TERMINAIS and not v.get('lida')]
    if abertas():
        lote.aviso(f'Esperando o tráfego de {sum(len(est["coletas"][k]["dominios"]) for k in abertas())} domínio(s)')
    while abertas():
        for coleta in abertas():
            try:
                r = prov.trafego_consultar(coleta, 0)
            except Parar as exc:
                lote.mudar(lambda e: e.__setitem__('parada', 'Similarweb: ' + _erro(exc)))
                return
            except Exception as exc:
                r = {'estado': 'ERRO_CONSULTA', 'erro': _erro(exc)}
            if r.get('estado') in TERMINAIS:
                itens = list(r.get('itens') or [])
                inicio = r.get('proximo_inicio')
                while inicio:
                    try:
                        pagina = prov.trafego_consultar(coleta, inicio)
                    except Exception:
                        break
                    itens += pagina.get('itens') or []
                    inicio = pagina.get('proximo_inicio')
                lote.mudar(lambda e, coleta=coleta, r=r, itens=itens: _guardar_trafego(e, coleta, r, itens))
            else:
                lote.mudar(lambda e, coleta=coleta, r=r: e['trafego']['coletas'][coleta].update(
                    estado=r.get('estado'), ultima_consulta=_agora(), **({'erro': r['erro']} if r.get('erro') else {})))
        if not abertas() or prov.relogio() >= prazo:
            break
        prov.dormir(min(INTERVALO_S, max(0.0, prazo - prov.relogio())))


def _guardar_trafego(e, coleta, r, itens):
    info = e['trafego']['coletas'][coleta]
    info.update(estado=r.get('estado'), lida=True, itens=len(itens), terminou=_agora())
    por_dominio = {}
    for item in itens:
        if not isinstance(item, dict):
            continue
        nome = str(item.get('name') or item.get('domain') or '').lower().removeprefix('www.')
        if nome:
            por_dominio[nome] = item
    for d in info['dominios']:
        item = por_dominio.get(d)
        visitas = item.get('totalVisits') if item else None
        if item and type(visitas) in (int, float) and math.isfinite(visitas):
            e['trafego']['dominios'][d] = {'estado': 'medido', 'visitas': visitas, 'mes': str(item.get('snapshotDate') or '')[:7],
                                           'coleta_id': coleta, 'coletado_em': item.get('scrapedAt')}
        else:
            motivo = 'a coleta terminou sem dado deste domínio' if r.get('estado') == 'SUCCEEDED' else f'coleta {r.get("estado")}'
            e['trafego']['dominios'][d] = {'estado': 'sem_dado', 'erro': motivo, 'coleta_id': coleta}


# --- Trends ----------------------------------------------------------------------------------------------------------------

def _trends(lote, campanhas, prov, hoje):
    """Uma série de 12 meses por termo (cada termo na própria escala) e o detector de pico na janela dos últimos 30 dias. Termo
    com pico candidato ganha as pesquisas relacionadas do último mês, para a conferência do contexto."""
    termos = {}
    for c in campanhas:
        for t in c['termos_trends']:
            chave = norm(t) + '|' + c['geo']
            linha = lote.estado['trends'].get(chave, {})
            # Novo ou parado antes; ou pico candidato que ficou sem as pesquisas relacionadas (só elas são consultadas).
            if linha.get('estado', 'nao_medido') == 'nao_medido' or \
                    (linha.get('estado') == 'pico_candidato' and 'relacionadas' not in linha and 'relacionadas_erro' not in linha):
                termos[chave] = (t, c['geo'])
    if not termos:
        return
    inicio, fim = str(hoje - timedelta(days=JANELA_TRENDS_DIAS)), str(hoje)

    def medir(item):
        chave, (termo, geo) = item
        if lote.parado():
            lote.mudar(lambda e: e['trends'].__setitem__(chave, {'termo': termo, 'geo': geo, 'estado': 'nao_medido', 'erro': e['parada']}))
            return
        anterior = lote.estado['trends'].get(chave, {})
        try:
            if anterior.get('estado') == 'pico_candidato':
                raise _JaMedido
            recibo = prov.trends(termo, geo)
            lote.mudar(lambda e: e['custo'].__setitem__('consultas_trends', e['custo']['consultas_trends'] + 1))
            serie = (recibo.get('dados') or {}).get('timeline_data') or []
            analise = analyze_timeline(serie, inicio, fim)
            linha = {'termo': termo, 'geo': geo, 'estado': analise['estado'], 'picos': analise.get('picos', []),
                     'base_mediana': analise.get('base_mediana'), 'ultimo_indice': analise.get('ultimo_indice'),
                     'serie_recente': _serie_recente(serie), 'janela': [inicio, fim], 'recibo_id': recibo.get('id')}
        except Parar as exc:
            lote.mudar(lambda e: (e.__setitem__('parada', 'Trends: ' + _erro(exc)),
                                  e['trends'].__setitem__(chave, {'termo': termo, 'geo': geo, 'estado': 'nao_medido', 'erro': _erro(exc)})))
            return
        except _JaMedido:
            linha = dict(anterior)
        except Exception as exc:
            # O Trends sem resultado para o termo é falta de dado, e não interesse zero.
            sem = 'returned any results' in str(exc) or 'não equivale a interesse zero' in str(exc)
            linha = {'termo': termo, 'geo': geo, 'estado': 'sem_dados' if sem else 'erro', 'erro': _erro(exc)}
        if linha['estado'] == 'pico_candidato' and not lote.parado():
            try:
                rel = prov.relacionadas(termo, geo)
                lote.mudar(lambda e: e['custo'].__setitem__('consultas_trends', e['custo']['consultas_trends'] + 1))
                linha['relacionadas'] = _relacionadas(rel)
                linha['recibo_relacionadas'] = rel.get('id')
            except Parar as exc:
                lote.mudar(lambda e: e.__setitem__('parada', 'Trends: ' + _erro(exc)))
            except Exception as exc:
                linha['relacionadas_erro'] = _erro(exc)
        lote.mudar(lambda e: e['trends'].__setitem__(chave, linha))

    lote.aviso(f'Consultando o Trends de {len(termos)} termo(s) ao mesmo tempo')
    with ThreadPoolExecutor(max_workers=min(TRENDS_SIMULTANEOS, len(termos))) as ex:
        list(ex.map(medir, sorted(termos.items())))


def _serie_recente(serie, semanas=10):
    """As últimas semanas da série (data e índice; parcial marcado), para o modelo conferir o contexto sem consultar de novo."""
    saida = []
    for row in serie[-semanas:]:
        vals = row.get('values') or [{}]
        try:
            dia = str(datetime.fromtimestamp(int(row['timestamp']), timezone.utc).date()) if row.get('timestamp') else str(row.get('date'))[:10]
        except (ValueError, TypeError):
            dia = str(row.get('date'))
        item = [dia, vals[0].get('extracted_value')]
        if row.get('partial_data') or row.get('is_partial') or vals[0].get('is_partial'):
            item.append('parcial')
        saida.append(item)
    return saida


class _JaMedido(Exception):
    pass


def _relacionadas(recibo, quantas=8):
    dados = recibo.get('dados') or {}
    saida = {}
    for grupo in ('rising', 'top'):
        itens = dados.get(grupo) or []
        saida[grupo] = [{'consulta': i.get('query'), 'valor': i.get('value') or i.get('extracted_value')} for i in itens[:quantas]
                        if isinstance(i, dict)]
    return saida


# --- a classificação ---------------------------------------------------------------------------------------------------------

def _sinais_medidos(c, estado, periodo, hoje):
    sinais, notas = [], []
    if c['anuncios'] is not None:
        sinais.append({'tipo': 'anuncios', 'valor': c['anuncios'], 'periodo': periodo, 'confirmado': True, 'escopo': 'dominio',
                       'fonte': c['fonte_anuncios'] or f'anúncios ativos do domínio {c["dominio"]} (coleta em lote)'})
    sw = estado['trafego']['dominios'].get(c['dominio'])
    if sw and sw.get('estado') == 'medido':
        mes = sw.get('mes') or ''
        try:
            atual = (hoje - date.fromisoformat(mes + '-01')).days <= MES_SIMILARWEB_DIAS
        except ValueError:
            atual = False
        if atual:
            sinais.append({'tipo': 'similarweb', 'valor': sw['visitas'], 'periodo': periodo, 'confirmado': True, 'escopo': 'dominio',
                           'fonte': f'Similarweb, visitas de {c["dominio"]} no mês {mes} (coleta {sw.get("coleta_id")})', 'mes': mes})
        else:
            notas.append(f'Similarweb: o último mês disponível ({mes or "sem data"}) não é atual; não conta')
    return sinais, notas


def medidos_da_campanha(c, estado, periodo, hoje):
    return [s for s in _sinais_medidos(c, estado, periodo, hoje)[0] if c['identidade_atual_confirmada']]


def classificar(c, estado, periodo, hoje):
    """A classe pela mesma regra de classificar_campanha_pesquisa, com a duração e os sinais medidos aqui mais os informados."""
    eleg = _eleg_medida(c, estado)
    medidos, notas = _sinais_medidos(c, estado, periodo, hoje)
    # Os informados vêm depois: o mesmo tipo informado pelo modelo vale sobre o medido (um sinal por tipo, como no qualify).
    resultado = qualify(eleg, medidos + c['sinais'], periodo, c['identidade_atual_confirmada'])
    return eleg, resultado, notas


def _pendencias(c, estado, resultado, elegivel):
    """Curtas, uma por motivo; o que fazer com cada uma vai uma vez só em `como_seguir` (a tabela de 30 campanhas cabe na resposta)."""
    p = []
    if not c['identidade_atual_confirmada']:
        p.append('identidade atual não confirmada: sinais de domínio não contam')
    if not elegivel:
        if resultado['rejeicoes']:
            p.append('reprovada (' + ', '.join(resultado['rejeicoes']) + '): sinais não medidos')
        else:
            p.append('elegibilidade incompleta (' + ', '.join(resultado['faltantes']) + '): sinais não medidos')
            d = _duracao_da_campanha(c, estado)
            if d.get('pendencia'):
                p.append(d['pendencia'])
        return p
    sw = estado['trafego']['dominios'].get(c['dominio'])
    if c['identidade_atual_confirmada'] and sw and sw.get('estado') != 'medido':
        p.append('Similarweb ' + {'pendente': 'ainda coletando (não é zero)',
                                  'sem_dado': 'sem dado (' + str(sw.get('erro')) + '; não é zero)'}.get(sw['estado'], 'não medido: ' + str(sw.get('erro'))))
    if c['anuncios'] is None and not any(s.get('tipo') == 'anuncios' for s in c['sinais']):
        p.append('anúncios do domínio não informados')
    for t in c['termos_trends']:
        linha = estado['trends'].get(norm(t) + '|' + c['geo']) or {}
        if linha.get('estado') == 'pico_candidato' and not any(s.get('tipo') == 'trends' for s in c['sinais']):
            p.append(f'Trends: pico candidato em "{t}" (confirmar)')
        elif linha.get('estado') in ('erro', 'nao_medido', 'dados_insuficientes', 'sem_dados'):
            p.append(f'Trends "{t}": ' + {'dados_insuficientes': 'dados insuficientes (não é zero)', 'sem_dados': 'sem dados (não é zero)'}
                     .get(linha['estado'], 'não medido: ' + str(linha.get('erro'))))
    if not c['termos_trends'] and not any(s.get('tipo') == 'trends' for s in c['sinais']):
        p.append('Trends não consultado (sem termos_trends)')
    return p


COMO_SEGUIR = ('Pendência não é zero. "Trends: pico candidato": confira as pesquisas relacionadas (trends da linha, ou o recibo da série); '
               'se ligadas à oferta, passe {tipo:"trends", valor, periodo, fonte, confirmado:true} em sinais e chame de novo com o lote_id. '
               '"Similarweb ainda coletando": chame de novo com o lote_id (a mesma coleta, sem nova coleta paga). "anúncios do domínio não '
               'informados": passe anuncios com a contagem do coletar_anuncios_lote. "elegibilidade incompleta" ou duração pendente: '
               'confira a página e informe o que falta. Na retomada, nada já medido é pago de novo.')


def _linha(c, estado, periodo, hoje, elegiveis):
    eleg, r, notas = classificar(c, estado, periodo, hoje)
    elegivel = c['id'] in elegiveis
    sinais = [{'tipo': s['tipo'], 'valor': s.get('valor'), 'fonte': s.get('fonte'),
               'data': s.get('mes') or s.get('data') or s.get('periodo')} for s in r['sinais']]
    trends = []
    for t in c['termos_trends']:
        linha = estado['trends'].get(norm(t) + '|' + c['geo']) or {}
        if linha.get('estado') == 'pico_candidato':  # sem pico e erros já estão nas pendências; a série inteira, no recibo
            rel = {k: [x['consulta'] for x in v[:5]] for k, v in (linha.get('relacionadas') or {}).items()}
            if 'relacionadas_erro' in linha:
                rel = 'sem dados no último mês' if 'returned any results' in linha['relacionadas_erro'] else 'não consultadas: ' + linha['relacionadas_erro']
            trends.append({'termo': t, 'picos': (linha.get('picos') or [])[:3], 'base_mediana': linha.get('base_mediana'),
                           'serie_recente': linha.get('serie_recente'), 'relacionadas': rel, 'recibo_id': linha.get('recibo_id')})
    dur = _duracao_da_campanha(c, estado)
    inv = (estado['inventario'].get(c['url']) or {})
    aceitos = {s['tipo'] for s in r['sinais']}
    for s in medidos_da_campanha(c, estado, periodo, hoje):
        if s['tipo'] not in aceitos:
            limite = {'similarweb': 'até 10.000 visitas', 'anuncios': 'até 10 anúncios'}.get(s['tipo'], 'fora da regra')
            notas.append(f"{s['tipo']} medido: {s['valor']}" + (f" em {s['mes']}" if s.get('mes') else '') + f' ({limite}; não conta)')
    return {'campanha': c['id'], 'classe': r['classificacao'], 'quantidade_sinais': r['quantidade_sinais'], 'sinais': sinais,
            'faltantes': r['faltantes'], 'rejeicoes': r['rejeicoes'], 'pendencias': _pendencias(c, estado, r, elegivel) + notas,
            'duracao': {k: dur[k] for k in ('segundos', 'fonte') if k in dur} or None,
            'variantes': inv.get('resumo') or ({'erro': inv['erro']} if inv.get('erro') else None),
            **({'trends': trends} if trends else {}),
            'elegibilidade_usada': {k: eleg.get(k) for k in CHAVES_ELEGIBILIDADE if k in eleg}}


def medir(campanhas, periodo, prov, gravar, estado=None, aviso=None, espera_s=ESPERA_PADRAO_S, hoje=None, lote_id=''):
    """Mede e classifica. `estado` é o de um lote anterior (retomada); `gravar(estado)` é chamado a cada resposta."""
    if not isinstance(periodo, str) or not periodo.strip():
        raise ValueError('Informe o periodo da avaliação atual (o mesmo rótulo usado nos sinais).')
    hoje = hoje or datetime.now(timezone.utc).date()
    espera_s = max(0, min(int(espera_s), ESPERA_MAXIMA_S))
    lote = _Lote(estado or estado_vazio(lote_id), gravar, aviso)
    lote.mudar(lambda e: e.update(periodo=periodo, campanhas=[c['id'] for c in campanhas], parada=None))
    prazo = prov.relogio() + espera_s

    _conferencias(lote, campanhas, prov)
    elegiveis = _elegiveis(campanhas, lote.estado)
    if elegiveis:
        with ThreadPoolExecutor(max_workers=2) as ex:
            tarefas = [ex.submit(_similarweb, lote, elegiveis, prov, prazo), ex.submit(_trends, lote, elegiveis, prov, hoje)]
            for t in tarefas:
                t.result()

    ids = {c['id'] for c in elegiveis}
    tabela = [_linha(c, lote.estado, periodo, hoje, ids) for c in campanhas]
    pendente_trafego = any(v.get('estado') == 'pendente' for v in lote.estado['trafego']['dominios'].values())
    lote.mudar(lambda e: e.update(tabela=tabela, terminou=_agora()))
    contagem = {}
    for linha in tabela:
        contagem[linha['classe']] = contagem.get(linha['classe'], 0) + 1
    return {'lote_id': lote.estado['lote_id'], 'periodo': periodo, 'estado': 'parcial' if pendente_trafego or lote.parado() else 'completo',
            'classes': contagem, 'tabela': tabela, 'custo': dict(lote.estado['custo']),
            **({'parada': lote.estado['parada']} if lote.parado() else {}),
            **({'continuar': 'O Similarweb não terminou no teto de espera. Chame de novo com as mesmas campanhas e este lote_id: a coleta em '
                             'andamento é consultada de novo, sem nova coleta paga.'} if pendente_trafego else {}),
            'como_seguir': COMO_SEGUIR,
            'aviso': 'Estimativa baseada em sinais, não comprovação de faturamento. Ausência de sinal não vale zero. O Trends só conta '
                     'depois de você confirmar a associação com a oferta.'}


def para_resposta(resultado, limite):
    """A resposta ao modelo: a tabela inteira, sem virar recibo opaco. Passando do limite, os detalhes longos saem por etapas (ficam no
    recibo do lote): primeiro as fontes dos sinais e as pesquisas relacionadas, depois o Trends, as variantes e a fonte da duração."""
    import json
    r = json.loads(json.dumps(resultado))
    for linha in r['tabela']:
        linha.pop('elegibilidade_usada', None)
    tamanho = lambda: len(json.dumps(r, ensure_ascii=False))
    etapas = [lambda l: ([s.pop('fonte', None) for s in l['sinais']], [t.pop(k, None) for t in l.get('trends', []) for k in ('relacionadas', 'recibo_id', 'serie_recente')]),
              lambda l: (l.pop('trends', None), l.pop('variantes', None), (l.get('duracao') or {}).pop('fonte', None))]
    for etapa in etapas:
        if tamanho() <= limite:
            break
        for linha in r['tabela']:
            etapa(linha)
        r['detalhe_no_recibo'] = 'Parte do detalhe (fontes, Trends, variantes) está só no recibo: ler_resultado_ferramenta com o lote_id.'
    return r


def _agora():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')
