"""A agregação dos recibos da mineração em código, sem o modelo (1.0.54, recurso `recibos_agregados`).

Na mineração de renda extra (15/10/2026, execução 05b13eee), 82% do texto escrito veio de subagentes do Opus lendo recibos em partes
para contar: os anúncios por domínio de destino (o recibo do consolidar_anuncios_pesquisa, 628 mil caracteres, ~40 leituras), as
ofertas do catálogo por idioma, nicho e número de anúncios (~22 leituras) e as visitas do Similarweb por domínio. É contagem: aqui
ela sai do recibo inteiro, em código, e o modelo recebe só a tabela.

Três tipos de recibo, reconhecidos pelo conteúdo:
- `anuncios` (consolidar_anuncios_pesquisa): um anúncio por ad_id, com os domínios de destino;
- `catalogo` (buscar_catalogo_anuncios): `items` com title, landing_url, provider_attributes e metrics.qtd_ads;
- `trafego` (medir_trafego): `amostra` com totalVisits, snapshotDate, topCountries e trafficSources.

O que é julgamento fica com o modelo: o tema do domínio (é renda extra?) e a escolha das campanhas. O código só tira as plataformas
(redes sociais, lojas de aplicativo, mensageiros, encurtadores), que nunca são página de venda, e mostra quantas tirou.
"""
import re
import unicodedata
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

# Destinos que são plataforma, e não página de venda: o domínio igual ou um subdomínio dele.
PLATAFORMAS = ('instagram.com', 'facebook.com', 'fb.me', 'fb.com', 'm.me', 'messenger.com', 'whatsapp.com', 'wa.me',
               'play.google.com', 'apps.apple.com', 'itunes.apple.com', 'youtube.com', 'youtu.be', 'tiktok.com', 'linktr.ee',
               't.me', 'telegram.me', 'bit.ly', 'tinyurl.com', 'shopee.com.br', 'shp.ee', 'x.com', 'twitter.com', 'threads.net')
PLAYERS_DE_VSL = ('vturb', 'converteai')
TIPOS = ('anuncios', 'catalogo', 'trafego')


def tipo_do_recibo(resultado):
    if not isinstance(resultado, dict):
        return None
    if isinstance(resultado.get('anuncios'), list):
        return 'anuncios'
    if isinstance(resultado.get('items'), list):
        return 'catalogo'
    amostra = resultado.get('amostra')
    if isinstance(amostra, list) and any(isinstance(x, dict) and ('totalVisits' in x or 'snapshotDate' in x) for x in amostra):
        return 'trafego'
    return None


def _sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', str(s or '')) if unicodedata.category(c) != 'Mn').casefold()


def dominio_limpo(d):
    d = str(d or '').strip().lower()
    if '://' in d:
        d = urlsplit(d).hostname or ''
    d = d.split('/')[0].split(':')[0]
    return d[4:] if d.startswith('www.') else d


def eh_plataforma(dominio):
    d = dominio_limpo(dominio)
    return any(d == p or d.endswith('.' + p) for p in PLATAFORMAS)


RASTREIO = re.compile(r'^(utm_.*|fbclid|gclid|gbraid|wbraid|ttclid|msclkid|_hs.*|mc_[ce]id|igshid|si)$', re.I)


def sem_rastreio(url):
    """A URL com o caminho e os parâmetros que mudam a página; os de rastreio (utm_*, fbclid, gclid…) saem."""
    if not url:
        return url
    try:
        p = urlsplit(str(url))
    except ValueError:
        return url
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not RASTREIO.match(k)]
    return urlunsplit((p.scheme, p.netloc, p.path, urlencode(q), ''))


def _numero(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str) and re.fullmatch(r'\s*-?\d+(\.\d+)?\s*', v):
        return float(v) if '.' in v else int(v)
    return None


def _topo(contagem, n=3):
    return [{'valor': k, 'anuncios': v} for k, v in sorted(contagem.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


def anuncios_por_dominio(resultados, dominios=None, minimo=1, incluir_inativos=False):
    """Os anúncios únicos (por ad_id) de cada domínio de destino, de um ou mais recibos do consolidar_anuncios_pesquisa. Por padrão,
    só os ativos e em vídeo (o que a coleta da VSL procura). Um anúncio com dois destinos no mesmo domínio conta uma vez."""
    vistos, por = set(), {}
    fora = {'inativos_ou_sem_video': 0, 'sem_destino': 0}
    plataformas = {}
    filtro = {dominio_limpo(d) for d in dominios or [] if dominio_limpo(d)}
    for r in resultados:
        for a in r.get('anuncios') or []:
            if not isinstance(a, dict):
                continue
            ident = str(a.get('ad_id') or '')
            if ident and ident in vistos:
                continue
            if ident:
                vistos.add(ident)
            if not incluir_inativos and (a.get('ativo') is False or a.get('video') is False):
                fora['inativos_ou_sem_video'] += 1
                continue
            doms = {dominio_limpo(d) for d in a.get('dominios') or [] if dominio_limpo(d)}
            if not doms:
                fora['sem_destino'] += 1
                continue
            for d in doms:
                if eh_plataforma(d):
                    plataformas[d] = plataformas.get(d, 0) + 1
                    continue
                if filtro and d not in filtro:
                    continue
                x = por.setdefault(d, {'anuncios': 0, 'paginas': {}, 'destinos': {}, 'coletas': set()})
                x['anuncios'] += 1
                nome = str(a.get('pagina_nome') or a.get('pagina_id') or 'sem nome')
                x['paginas'][nome] = x['paginas'].get(nome, 0) + 1
                for u in a.get('destinos_originais') or []:
                    if dominio_limpo(u) == d:
                        u = sem_rastreio(u)[:300]  # a mesma página com utm/fbclid diferentes conta junto
                        x['destinos'][u] = x['destinos'].get(u, 0) + 1
                for o in a.get('origens') or []:
                    if isinstance(o, dict) and o.get('coleta'):
                        x['coletas'].add(str(o['coleta']))
    linhas = [{'dominio': d, 'anuncios': x['anuncios'], 'anunciantes': len(x['paginas']),
               'principais_anunciantes': [{'nome': t['valor'], 'anuncios': t['anuncios']} for t in _topo(x['paginas'])],
               'principais_destinos': [{'url': t['valor'], 'anuncios': t['anuncios']} for t in _topo(x['destinos'])],
               'buscas': len(x['coletas'])}
              for d, x in por.items()]
    linhas.sort(key=lambda r: (-r['anuncios'], r['dominio']))
    abaixo = [r for r in linhas if r['anuncios'] < minimo and not filtro]
    linhas = [r for r in linhas if r['anuncios'] >= minimo or filtro]
    resumo = {'anuncios_unicos_lidos': len(vistos), 'dominios': len(por), **fora,
              'plataformas_fora': {'dominios': len(plataformas), 'anuncios': sum(plataformas.values()),
                                   'principais': _topo(plataformas, 8)},
              'abaixo_do_minimo': {'dominios': len(abaixo), 'anuncios': sum(r['anuncios'] for r in abaixo)}}
    if filtro:
        resumo['sem_anuncio_ativo'] = sorted(filtro - set(por))
    return linhas, resumo


def ofertas_do_catalogo(resultados, idioma='', nichos=None, minimo=0):
    """As ofertas do catálogo (buscar_catalogo_anuncios), sem repetir, com os filtros: idioma exato, nicho que contém algum dos
    termos (sem acento, sem maiúscula) e pelo menos `minimo` anúncios."""
    termos = [_sem_acento(n) for n in nichos or [] if str(n).strip()]
    vistos, linhas, lidos = set(), [], 0
    for r in resultados:
        for it in r.get('items') or []:
            if not isinstance(it, dict):
                continue
            chave = it.get('external_id') or it.get('landing_url') or it.get('title')
            if chave in vistos:
                continue
            vistos.add(chave)
            lidos += 1
            attrs = ((it.get('metadata') or {}).get('provider_attributes') or {})
            n = _numero(((it.get('metrics') or {}).get('qtd_ads') or {}).get('value'))
            if idioma and str(attrs.get('language') or '').lower() != idioma.lower():
                continue
            if termos and not any(t in _sem_acento(attrs.get('niche')) for t in termos):
                continue
            if minimo and (n is None or n < minimo):
                continue
            landing = it.get('landing_url') or it.get('final_landing_url')  # exata, como veio (a skill pede a URL completa)
            extras = []
            for u in attrs.get('extra_urls') or []:
                if u and u != landing and u not in extras and not eh_plataforma(u):
                    extras.append(u)
            player = attrs.get('player')
            linhas.append({'titulo': it.get('title'), 'anunciante': (it.get('advertiser') or {}).get('name'),
                           'nicho': attrs.get('niche'), 'idioma': attrs.get('language'), 'anuncios': n,
                           'player': player, 'player_de_vsl': any(p in _sem_acento(player) for p in PLAYERS_DE_VSL),
                           'checkout': attrs.get('checkout'), 'ticket': attrs.get('ticket'), 'data_da_oferta': attrs.get('offer_date'),
                           'landing_url': landing, 'outras_urls': extras[:6], 'dominio': dominio_limpo(it.get('search_domain') or landing)})
    linhas.sort(key=lambda r: (-(r['anuncios'] or 0), str(r['titulo'])))
    mais = any(((r.get('pagination') or {}).get('has_more')) for r in resultados)
    resumo = {'ofertas_lidas': lidos, 'mantidas': len(linhas),
              'filtros': {'idioma': idioma or None, 'nichos': list(nichos or []) or None, 'minimo_anuncios': minimo or None}}
    if mais:
        resumo['catalogo_tem_mais'] = 'O catálogo tem mais ofertas além destas páginas (has_more): a agregação cobre só as lidas.'
    return linhas, resumo


def visitas_por_dominio(resultados, dominios=None):
    """As visitas do Similarweb por domínio (medir_trafego): o total do mês, o mês, o país principal, a parte do Brasil e a fonte
    principal. O domínio pedido sem dado volta como ausente, que não é tráfego zero."""
    por = {}
    for r in resultados:
        for a in r.get('amostra') or []:
            if not isinstance(a, dict) or not a.get('name'):
                continue
            d = dominio_limpo(a['name'])
            paises = [c for c in a.get('topCountries') or [] if isinstance(c, dict)]
            br = next((c for c in paises if c.get('countryAlpha2Code') == 'BR'), None)
            fontes = [s for s in a.get('trafficSources') or [] if isinstance(s, dict) and isinstance(s.get('percentage'), (int, float))]
            fonte = max(fontes, key=lambda s: s['percentage'], default=None)
            por[d] = {'dominio': d, 'visitas': _numero(a.get('totalVisits')), 'mes': str(a.get('snapshotDate') or '')[:7] or None,
                      'pais_principal': paises[0].get('countryAlpha2Code') if paises else None,
                      'brasil_pct': round(br['visitsShare'] * 100, 1) if br and isinstance(br.get('visitsShare'), (int, float)) else None,
                      'fonte_principal': ({'fonte': fonte['source'], 'pct': round(fonte['percentage'] * 100, 1)} if fonte else None),
                      'rank_no_pais': a.get('countryRank')}
    linhas = sorted(por.values(), key=lambda r: (-(r['visitas'] or 0), r['dominio']))
    resumo = {'dominios_com_dado': len(linhas)}
    pedidos = [dominio_limpo(d) for d in dominios or [] if dominio_limpo(d)]
    if pedidos:
        linhas = [r for r in linhas if r['dominio'] in pedidos]
        resumo['ausentes'] = [d for d in pedidos if d not in por]
        if resumo['ausentes']:
            resumo['observacao'] = 'Ausente do retorno não é tráfego zero.'
    return linhas, resumo


def agregar(resultados, dominios=None, minimo_anuncios=None, idioma='', nichos=None, incluir_inativos=False, inicio=0, limite=80):
    """A tabela de um ou mais recibos do mesmo tipo, paginada (inicio, limite). Devolve o dicionário da resposta."""
    tipos = {tipo_do_recibo(r) for r in resultados}
    if None in tipos:
        raise ValueError('Recibo que não é de anúncios consolidados, catálogo de anúncios ou tráfego: leia-o com ler_resultado_ferramenta.')
    if len(tipos) != 1:
        raise ValueError('Os recibos precisam ser do mesmo tipo (anúncios, catálogo ou tráfego): agregue um tipo por chamada.')
    tipo = tipos.pop()
    if tipo == 'anuncios':
        linhas, resumo = anuncios_por_dominio(resultados, dominios, 2 if minimo_anuncios is None else minimo_anuncios, incluir_inativos)
    elif tipo == 'catalogo':
        linhas, resumo = ofertas_do_catalogo(resultados, idioma, nichos, minimo_anuncios or 0)
    else:
        linhas, resumo = visitas_por_dominio(resultados, dominios)
    inicio = max(0, int(inicio or 0))
    limite = max(1, min(int(limite or 80), 200))
    pagina = linhas[inicio:inicio + limite]
    fim = inicio + len(pagina)
    return {'tipo': tipo, 'resumo': resumo, 'linhas': pagina, 'total_linhas': len(linhas), 'inicio': inicio,
            'proximo_inicio': fim if fim < len(linhas) else None}
