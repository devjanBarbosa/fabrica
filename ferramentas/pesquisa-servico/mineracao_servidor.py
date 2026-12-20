"""Mineração em lote na Biblioteca de Anúncios da Meta: a metade do servidor (gateway/motor/mineracao.py do DerickAI 2.0.1), no serviço
de pesquisa (Etapa B), no mesmo processo da metade do programa (connectors/mineracao_lote.py).

O que mudou da origem (lista completa no ORIGEM.md):
- as rotas FastAPI `POST /research/meta/lote` e `GET /research/meta/lote/{lote_id}` viraram as funções iniciar(b) e estado(lote_id),
  chamadas pelo despacho chamar() abaixo, que faz o papel do `connectors.motor_client._chamar` (o transporte assinado da licença);
- o membro da licença virou a conta do ScaleBrain: o lote fica em PESQUISA_DADOS/<conta>/.lotes/<lote_id>/ (antes
  gateway-data/motor/lotes/), e só a mesma conta o acompanha; cada busca da Apify fica registrada como coleta da conta
  (pesquisa_gateway._registrar_coleta, antes a tabela resources), para o coletar_anuncios_meta com coleta_id continuar lendo cada uma;
- saíram o registro em `calls` (o uso fica no central, em public.uso) e a conferência do recurso `mineracao_lote` (todos ligados);
- as threads do lote rodam com a conta e a conversa de quem chamou (contexto.py);
- o mesmo lote pedido de novo na mesma conversa (as mesmas buscas e o mesmo limite) enquanto roda, ou até 2 horas depois de pronto, é
  retomado sem pagar de novo (o acompanhamento do lado do programa agora termina antes do corte de 5 minutos do central); depois de o
  serviço reiniciar, o lote em andamento continua das coletas já começadas, sem disparar de novo as buscas que já têm coleta;
- o endereço da Apify vem de enderecos.py; o HTTPException virou ErroDoServico, com o mesmo código e a mesma mensagem.

Texto da origem:
`POST /research/meta/lote` {"consultas": [{"q": "...", "pais": "BR"}], "limite_por_consulta": 100}: dispara todas as buscas na
coleta ao mesmo tempo, espera do lado do servidor, junta e tira as repetições (o mesmo anúncio achado por várias buscas vira um
só) e devolve uma tabela curta por anunciante e domínio de destino (anúncios, variações agrupadas pela Meta, data de início mais
antiga, ativos), com o detalhe (os anúncios únicos, íntegros) para o app guardar num recibo. O POST espera até
`MINERACAO_ESPERA_S` (150 s); se as buscas ainda não terminaram, devolve o andamento, e `GET /research/meta/lote/{lote_id}`
mostra quantas buscas terminaram e, no fim, o resultado.

Cada consulta fica registrada como 1 coleta do membro (`calls`, como `/research/{op}`); desde a 2.0.2 não há limite diário de
coletas. Cada busca fica registrada
como coleta do membro (`resources`), então `/research/meta` com `coleta_id` continua lendo cada uma. Cada resultado pago vai para o
disco assim que chega (`gateway-data/motor/lotes/<lote_id>/buscas/NN.json`). Erro 401, 402 ou 403 da coleta para o lote inteiro.
O POST exige o recurso `mineracao_lote` ligado para o membro no servidor (403 sem ele), como `/motor/vsl` e `/metodo`.
"""
import concurrent.futures as cf, json, os, re, threading, time, uuid
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode, urlsplit
import httpx
import contexto
import enderecos
from pesquisa_gateway import ACTORS, ErroDoServico, inputs, _registrar_coleta

HTTPException = ErroDoServico  # o mesmo código e a mesma mensagem que o programa recebia do servidor de acesso
MAX_CONSULTAS = 30
TERMINAIS = ('SUCCEEDED', 'FAILED', 'ABORTED', 'TIMED-OUT')
INTERVALO_S = 5
POR_PAGINA = 1000
OBSERVACAO = 'Total coletado pelas buscas, sem repetições; não é garantia do total da biblioteca.'
Cliente = httpx.Client  # os testes trocam por uma coleta simulada


def _apify():
    return enderecos.base('apify') + '/v2'


def dormir(segundos):
    time.sleep(segundos)


def _env(nome, padrao):
    try:
        return float(os.getenv(nome, '') or padrao)
    except ValueError:
        return float(padrao)


class AcessoRecusado(Exception):
    pass


def url_da_consulta(q, pais):
    if q.startswith('https://'):
        return q  # um link da biblioteca, como o coletar_anuncios_meta aceita (inputs() confere o domínio)
    return 'https://www.facebook.com/ads/library/?' + urlencode({'active_status': 'active', 'ad_type': 'all', 'country': pais,
                                                                  'q': q, 'search_type': 'keyword_unordered'})


def validar(b):
    if not isinstance(b, dict):
        raise HTTPException(400, 'Entrada inválida')
    consultas = b.get('consultas')
    if not isinstance(consultas, list) or not 1 <= len(consultas) <= MAX_CONSULTAS:
        raise HTTPException(400, f'Envie de 1 a {MAX_CONSULTAS} consultas')
    limite = b.get('limite_por_consulta', 100)
    if type(limite) is not int or not 1 <= limite <= 2000:
        raise HTTPException(400, 'limite_por_consulta precisa ser um inteiro de 1 a 2000')
    saida, vistas = [], set()
    for c in consultas:
        if not isinstance(c, dict) or not isinstance(c.get('q'), str) or not c['q'].strip() or len(c['q']) > 1000:
            raise HTTPException(400, 'Cada consulta precisa de "q" (o termo ou o link da biblioteca)')
        pais = c.get('pais', 'BR')
        # Correções de 04/12: "ALL" (todos os países) vale, como na Biblioteca de Anúncios e no ator da Apify.
        if not isinstance(pais, str) or not re.fullmatch('[A-Za-z]{2}|ALL', pais.strip(), re.I):
            raise HTTPException(400, 'pais precisa ser um código de 2 letras, como BR ou US, ou ALL para todos os países')
        q, pais = c['q'].strip(), pais.strip().upper()
        if (q.lower(), pais) in vistas:
            continue  # a mesma busca duas vezes no lote não paga duas vezes
        vistas.add((q.lower(), pais))
        try:
            payload = inputs('meta', {'url': url_da_consulta(q, pais), 'limite': limite, 'pais': pais})
        except ValueError:
            raise HTTPException(400, 'Consulta inválida: use um termo ou um link da Biblioteca de Anúncios')
        saida.append({'q': q, 'pais': pais, 'payload': payload})
    return saida, limite


# ---------------- juntar e tirar repetições ----------------
def _dominio(url):
    try:
        h = (urlsplit(url).hostname or '').lower()
    except ValueError:
        return ''
    return h[4:] if h.startswith('www.') else h


def _data(epoch):
    try:
        return time.strftime('%Y-%m-%d', time.gmtime(int(epoch)))
    except (TypeError, ValueError, OverflowError):
        return None


def juntar(resultados):
    """resultados: [(rótulo da consulta, itens)]. Devolve (anúncios únicos, tabela por anunciante e domínio)."""
    unicos = {}
    for rotulo, itens in resultados:
        for it in itens or []:
            if not isinstance(it, dict) or it.get('error'):
                continue
            aid = str(it.get('ad_archive_id') or it.get('adArchiveID') or '')
            if not aid:
                continue
            if aid in unicos:
                if rotulo not in unicos[aid]['consultas']:
                    unicos[aid]['consultas'].append(rotulo)
                continue
            unicos[aid] = {**it, 'consultas': [rotulo]}
    grupos = {}
    for aid, a in unicos.items():
        snap = a.get('snapshot') if isinstance(a.get('snapshot'), dict) else {}
        destino = snap.get('link_url') or a.get('link_url') or ''
        anunciante = str(a.get('page_name') or snap.get('page_name') or '').strip()
        chave = (str(a.get('page_id') or snap.get('page_id') or anunciante), _dominio(destino))
        g = grupos.setdefault(chave, {'anunciante': anunciante, 'dominio': chave[1], 'destinos': Counter(), 'anuncios': 0,
                                      'colecoes': {}, 'ativos': 0, 'inicio': None, 'consultas': set(), 'exemplo': None, '_maior': -1})
        g['anuncios'] += 1
        if destino:
            g['destinos'][destino] += 1
        n = a.get('collation_count') if isinstance(a.get('collation_count'), int) else 1
        colecao = str(a.get('collation_id') or aid)
        g['colecoes'][colecao] = max(g['colecoes'].get(colecao, 0), n or 1)
        if a.get('is_active'):
            g['ativos'] += 1
        ini = a.get('start_date')
        if isinstance(ini, (int, float)) and (g['inicio'] is None or ini < g['inicio']):
            g['inicio'] = ini
        g['consultas'].update(a['consultas'])
        if (n or 1) > g['_maior']:
            g['_maior'] = n or 1
            g['exemplo'] = a.get('ad_library_url') or f'https://www.facebook.com/ads/library/?id={aid}'
    tabela = [{'anunciante': g['anunciante'], 'dominio': g['dominio'],
               'destino': g['destinos'].most_common(1)[0][0] if g['destinos'] else '',
               'anuncios': g['anuncios'], 'variacoes': sum(g['colecoes'].values()), 'ativos': g['ativos'],
               'inicio': _data(g['inicio']), 'consultas': sorted(g['consultas']), 'exemplo': g['exemplo']} for g in grupos.values()]
    tabela.sort(key=lambda x: (-x['variacoes'], -x['anuncios'], x['inicio'] or '9999'))
    return list(unicos.values()), tabela


# ---------------- o lote ----------------
def _gravar(p, dados):
    tmp = Path(str(p) + '.tmp')
    tmp.write_text(json.dumps(dados, ensure_ascii=False), encoding='utf-8')
    os.replace(tmp, p)


def _ler(p):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


class Lote:
    def __init__(self, pasta, estado):
        self.pasta, self.estado, self.lock, self.fim = Path(pasta), estado, threading.Lock(), threading.Event()

    def salvar(self, **campos):
        with self.lock:
            self.estado.update(campos)
            self.estado['terminadas'] = sum(b['estado'] not in ('na_fila', 'rodando') for b in self.estado['por_busca'])
            self.estado['atualizado'] = time.time()
            _gravar(self.pasta / 'estado.json', self.estado)

    def busca(self, i, **campos):
        with self.lock:
            self.estado['por_busca'][i].update(campos)
        self.salvar(andamento=f"{sum(b['estado'] not in ('na_fila', 'rodando') for b in self.estado['por_busca'])} de "
                              f"{len(self.estado['por_busca'])} buscas terminadas")


def _pedir(cliente, metodo, url, token, **kw):
    r = cliente.request(metodo, url, headers={'Authorization': 'Bearer ' + token}, **kw)
    if r.status_code in (401, 402, 403):
        raise AcessoRecusado(r.status_code)
    if r.status_code >= 400:
        raise RuntimeError(f'HTTP {r.status_code}')
    return r.json()


def executar(lote, consultas, token, chamada):
    parar = threading.Event()
    prazo = _env('MINERACAO_PRAZO_S', 900)
    (lote.pasta / 'buscas').mkdir(exist_ok=True)

    def uma(i):
        c = consultas[i]
        marca = contexto.definir(chamada)  # a conta e a conversa de quem pediu o lote
        try:
            antes = lote.estado['por_busca'][i]
            salvo = _ler(lote.pasta / 'buscas' / f'{i:02d}.json')
            if antes.get('estado') not in ('na_fila', 'rodando') and salvo is not None:
                return salvo.get('itens') or []  # o serviço reiniciou depois desta busca: nada se pede de novo
            with Cliente(timeout=60) as cliente:
                if antes.get('coleta_id'):
                    # o serviço reiniciou com a busca em andamento: acompanha a mesma coleta, sem disparar outra
                    run = _pedir(cliente, 'GET', f"{_apify()}/actor-runs/{antes['coleta_id']}", token)['data']
                    run.setdefault('id', antes['coleta_id'])
                else:
                    run = _pedir(cliente, 'POST', f"{_apify()}/acts/{ACTORS['meta']}/runs", token,
                                 params={'maxItems': c['payload']['count']}, json=c['payload'])['data']
                    _registrar_coleta('meta', run['id'])
                lote.busca(i, estado='rodando', coleta_id=run['id'])
                inicio = time.time()
                while run.get('status') not in TERMINAIS and time.time() - inicio < prazo and not parar.is_set():
                    dormir(INTERVALO_S)
                    run = _pedir(cliente, 'GET', f"{_apify()}/actor-runs/{run['id']}", token)['data']
                itens, ds, offset = [], run.get('defaultDatasetId'), 0
                while ds and not parar.is_set():
                    pagina = _pedir(cliente, 'GET', f'{_apify()}/datasets/{ds}/items', token,
                                    params={'offset': offset, 'limit': POR_PAGINA, 'clean': 'true'})
                    if not isinstance(pagina, list) or not pagina:
                        break
                    itens += pagina
                    offset += len(pagina)
                    if len(pagina) < POR_PAGINA:
                        break
            _gravar(lote.pasta / 'buscas' / f'{i:02d}.json', {'consulta': c['q'], 'pais': c['pais'], 'status': run.get('status'), 'itens': itens})
            avisos = [str(x.get('error'))[:200] for x in itens if isinstance(x, dict) and x.get('error')][:3]
            estado = 'pronta' if run.get('status') == 'SUCCEEDED' else ('incompleta' if run.get('status') in TERMINAIS else 'sem_resposta')
            lote.busca(i, estado=estado, coletados=len(itens) - len(avisos), **({'avisos': avisos} if avisos else {}))
            return itens
        except AcessoRecusado:
            parar.set()
            lote.busca(i, estado='erro', erro='Coleta recusada pelo serviço (acesso ou crédito).')
            raise
        except Exception:
            lote.busca(i, estado='erro', erro='A busca não respondeu; as outras seguem.')
            return []
        finally:
            contexto.voltar(marca)

    try:
        with cf.ThreadPoolExecutor(len(consultas)) as ex:
            futuros = [ex.submit(uma, i) for i in range(len(consultas))]
            itens = [f.result() if not f.exception() else [] for f in futuros]
        if parar.is_set():
            lote.salvar(estado='erro', erro='A coleta de anúncios está indisponível agora (acesso ou crédito). Avise o suporte; as buscas que terminaram estão salvas.')
            return
        unicos, tabela = juntar([(f"{c['q']} ({c['pais']})", it) for c, it in zip(consultas, itens)])
        _gravar(lote.pasta / 'resultado.json', {'anuncios_coletados': sum(len(x) for x in itens), 'anuncios_unicos': len(unicos),
                                                 'tabela': tabela, 'detalhe': unicos, 'observacao': OBSERVACAO})
        lote.salvar(estado='pronto', andamento=f'{len(consultas)} buscas terminadas: {len(unicos)} anúncios únicos, {len(tabela)} anunciantes e destinos')
    except Exception:
        lote.salvar(estado='erro', erro='Erro inesperado ao juntar as buscas. Tente de novo.')
    finally:
        lote.fim.set()
        with _TRAVA:
            _VIVOS.pop(lote.estado['lote_id'], None)


def resposta(pasta):
    e = _ler(Path(pasta) / 'estado.json') or {}
    out = {k: e.get(k) for k in ('lote_id', 'estado', 'andamento', 'buscas', 'terminadas', 'erro')}
    out['por_busca'] = [{k: b.get(k) for k in ('consulta', 'pais', 'estado', 'coletados', 'coleta_id', 'erro', 'avisos') if b.get(k) is not None}
                        for b in e.get('por_busca', [])]
    if e.get('estado') == 'pronto':
        out.update(_ler(Path(pasta) / 'resultado.json') or {})
    return out


# ---------------- no serviço: as rotas viram funções, por conta ----------------
_VIVOS = {}  # lote_id → Lote em andamento neste processo
_TRAVA = threading.Lock()
# Correções de 30/11 (auditoria, coletar_anuncios_lote): o lote pronto só é reaproveitado até ser entregue uma vez a quem o acompanhava
# (marcar_entregue, chamado pelo coletar_anuncios_lote). Na origem a chamada esperava até o fim e entregava; o mesmo pedido depois
# disso era um lote novo, e continua sendo. Entre o fim do lote e a entrega (a chamada seguinte do Brain), no máximo 2 horas.
REUSO_S = 2 * 3600


def _pasta_lotes():
    p = contexto.pasta_da_conta() / '.lotes'
    p.mkdir(parents=True, exist_ok=True)
    return p


def _chave(consultas, limite):
    import hashlib
    corpo = json.dumps([[c['q'], c['pais']] for c in consultas] + [limite, contexto.atual().execucao], ensure_ascii=False)
    return hashlib.sha256(corpo.encode()).hexdigest()[:32]


def _correr(pasta, estado, consultas, token):
    lote = Lote(pasta, estado)
    with _TRAVA:
        _VIVOS[estado['lote_id']] = lote
    lote.salvar()
    threading.Thread(target=executar, args=(lote, consultas, token, contexto.atual()), daemon=True, name='lote-' + estado['lote_id']).start()
    return lote


def iniciar(b):
    """O que era `POST /research/meta/lote`: valida, começa (ou retoma) o lote e espera até MINERACAO_ESPERA_S (150 s)."""
    if not isinstance(b, dict):
        raise HTTPException(400, 'Entrada inválida')
    consultas, limite = validar(b)
    token = os.getenv('APIFY_TOKEN', '').strip()
    if not token:
        raise HTTPException(503, 'Ferramenta não configurada')
    lotes = _pasta_lotes(); chave = _chave(consultas, limite)
    marca = lotes / 'por-chave' / f'{chave}.json'
    anterior = _ler(marca)
    e = _ler(lotes / anterior['lote_id'] / 'estado.json') if anterior else None
    if e and (e.get('estado') == 'rodando' or (e.get('estado') == 'pronto' and not e.get('entregue') and time.time() - float(e.get('atualizado') or 0) < REUSO_S)):
        lid = e['lote_id']; pasta = lotes / lid
        with _TRAVA:
            lote = _VIVOS.get(lid)
        if e.get('estado') == 'rodando' and lote is None:
            lote = _correr(pasta, e, consultas, token)  # o serviço reiniciou no meio: continua das coletas já começadas
        if lote is not None:
            lote.fim.wait(_env('MINERACAO_ESPERA_S', 150))
        return resposta(pasta)
    agora, lid = time.time(), uuid.uuid4().hex
    pasta = lotes / lid
    pasta.mkdir()
    estado = {'lote_id': lid, 'membro': contexto.atual().conta, 'criado': agora, 'estado': 'rodando', 'buscas': len(consultas), 'terminadas': 0,
              'andamento': f'0 de {len(consultas)} buscas terminadas', 'erro': None, 'limite_por_consulta': limite,
              'por_busca': [{'consulta': x['q'], 'pais': x['pais'], 'estado': 'na_fila'} for x in consultas]}
    marca.parent.mkdir(parents=True, exist_ok=True)
    _gravar(marca, {'lote_id': lid})
    lote = _correr(pasta, estado, consultas, token)
    lote.fim.wait(_env('MINERACAO_ESPERA_S', 150))
    return resposta(pasta)


def marcar_entregue(lote_id):
    """O lote pronto foi entregue ao Brain (coletar_anuncios_lote): o mesmo pedido de novo passa a ser um lote novo, como na origem."""
    if not re.fullmatch(r'[a-f0-9]{32}', str(lote_id)):
        return
    p = _pasta_lotes() / lote_id / 'estado.json'
    with _TRAVA:
        e = _ler(p)
        if e and e.get('membro') == contexto.atual().conta and e.get('estado') == 'pronto' and not e.get('entregue'):
            e['entregue'] = time.time()
            _gravar(p, e)


def estado(lote_id):
    """O que era `GET /research/meta/lote/{lote_id}`: só a conta que começou o lote o acompanha."""
    if not re.fullmatch(r'[a-f0-9]{32}', str(lote_id)):
        raise HTTPException(404, 'Lote não encontrado')
    pasta = _pasta_lotes() / lote_id
    e = _ler(pasta / 'estado.json')
    if not e or e.get('membro') != contexto.atual().conta:
        raise HTTPException(404, 'Lote não encontrado')
    return resposta(pasta)


class MotorBloqueado(RuntimeError):
    """O de connectors/motor_client.py: acesso recusado, não repetir automaticamente."""
    def __init__(self, mensagem, status_code):
        super().__init__(mensagem)
        self.status_code = status_code


class ErroDoAcesso(Exception):
    """O GatewayError do founders_access: a mensagem do servidor (detail) e o código."""
    def __init__(self, detail, status_code):
        super().__init__(str(detail))
        self.status_code = status_code


def chamar(method, path, corpo=None, extra=None, timeout=250):
    """No DerickAI, connectors.motor_client._chamar: a chamada assinada ao servidor de acesso. Aqui, a função no mesmo processo, com a
    mesma parada em 401, 402 e 403 (MotorBloqueado) e o erro do servidor com a mensagem dele."""
    from pesquisa_gateway import pesquisar
    try:
        if method == 'POST' and path == '/research/meta/lote':
            return iniciar(corpo)
        if method == 'GET' and path.startswith('/research/meta/lote/'):
            from urllib.parse import unquote
            return estado(unquote(path[len('/research/meta/lote/'):]))
        if method == 'POST' and path == '/research/meta':
            return pesquisar('meta', corpo or {})
        raise ErroDoServico(404, 'Not Found')
    except ErroDoServico as exc:
        if exc.status_code == 403:
            raise MotorBloqueado('Este recurso ainda não está liberado para a sua conta. Peça a liberação ao suporte; nada foi cobrado.', 403) from None
        if exc.status_code in (401, 402):
            raise MotorBloqueado(str(exc.detail) or 'Acesso recusado pelo servidor.', exc.status_code) from None
        raise ErroDoAcesso(exc.detail, exc.status_code) from None
