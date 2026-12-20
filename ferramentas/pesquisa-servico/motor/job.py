"""O job de preparo de uma VSL: transcrever → organizar → traduzir (quando precisa) → dividir nos blocos.
Com a VSL já em texto (campo `texto` do POST, decisão do coordenador de 14/10), a transcrição é pulada.

Roda numa thread do servidor. Tudo fica em `gateway-data/motor/<job_id>/`:
- `estado.json`: estado, etapa, andamento (o texto que o membro vê), custo e erro, atualizado a cada passo;
- `resultado.json`: o resultado (quando pronto; parcial quando a divisão falha depois das outras etapas);
- `respostas/` e `chamadas.jsonl`: cada resposta paga, gravada assim que chega, e o registro de cada chamada;
- `erro.txt`: o detalhe técnico de um erro inesperado (sem chaves).
As mensagens para o membro não citam fornecedores.
"""
import json, os, threading, time, traceback
from pathlib import Path
from . import blocos, idioma, organizar, traduzir, transcrever
from .chamadas import Contexto, FalhaDeChamada, Parar

ETAPAS = ('transcrevendo', 'organizando', 'traduzindo', 'dividindo')
_VAGAS_JOBS = threading.BoundedSemaphore(int(os.getenv('MOTOR_JOBS_SIMULTANEOS', '3')))
_VAGAS_BLOCOS = threading.BoundedSemaphore(int(os.getenv('MOTOR_BLOCOS_SIMULTANEOS', '1')))  # várias VSLs juntas estouram o limite do classificador
SEM_SINAL_S = 600  # sem atualização nesse tempo, o job parou (o servidor reiniciou no meio)
FALHAS = {'transcrevendo': 'Não foi possível transcrever o áudio depois de várias tentativas. Tente de novo em alguns minutos.',
          'organizando': 'Não foi possível organizar a transcrição depois de várias tentativas. Tente de novo em alguns minutos.',
          'traduzindo': 'Não foi possível traduzir a VSL depois de várias tentativas. Tente de novo em alguns minutos.',
          'dividindo': 'Não foi possível dividir a VSL nos blocos depois de várias tentativas. A transcrição, a organização e a '
                       'tradução ficaram prontas no resultado; tente de novo em alguns minutos.'}


def _gravar_json(p, dados):
    tmp = Path(str(p) + '.tmp')
    tmp.write_text(json.dumps(dados, ensure_ascii=False), encoding='utf-8')
    os.replace(tmp, p)


def _ler_json(p):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


class Job:
    def __init__(self, home, job_id):
        self.pasta = Path(home) / job_id
        self.id = job_id
        self.lock = threading.Lock()
        self.estado = _ler_json(self.pasta / 'estado.json') or {}

    @classmethod
    def criar(cls, home, job_id, membro, opcoes, partes, texto=None):
        pasta = Path(home) / job_id
        pasta.mkdir(parents=True, exist_ok=False)
        j = cls(home, job_id)
        agora = time.time()
        j.estado = {'job_id': job_id, 'membro': membro, 'criado': agora, 'atualizado': agora, 'estado': 'rodando',
                    'etapa': 'transcrevendo', 'andamento': 'Na fila: o preparo vai começar em instantes', 'custo_usd': 0.0,
                    'erro': None, 'nome': opcoes.get('nome', ''), 'idioma_destino': opcoes['idioma_destino'],
                    'traduzir': opcoes['traduzir'], 'idioma_informado': opcoes.get('idioma_original') or None,
                    'entrada': 'texto' if texto is not None else 'audio', 'partes': len(partes),
                    'caracteres_de_texto': len(texto) if texto is not None else 0,
                    'segundos_de_audio_enviados': round(sum(len(p['dados']) for p in partes) * 8 / 32000, 1)}
        if texto is not None:
            j.estado['etapa'] = 'organizando'
        _gravar_json(pasta / 'estado.json', j.estado)
        return j

    def atualizar(self, **campos):
        with self.lock:
            self.estado.update(campos)
            self.estado['atualizado'] = time.time()
            _gravar_json(self.pasta / 'estado.json', self.estado)

    def andamento(self, texto):
        self.atualizar(andamento=texto)


def ler(home, job_id, membro):
    """O estado para o membro dono do job (None quando não existe ou é de outro membro)."""
    pasta = Path(home) / job_id
    e = _ler_json(pasta / 'estado.json')
    if not e or e.get('membro') != membro:
        return None
    if e.get('estado') == 'rodando' and time.time() - float(e.get('atualizado') or 0) > SEM_SINAL_S:
        e.update(estado='erro', erro='O preparo parou no meio (o servidor pode ter reiniciado). Envie a VSL de novo.', atualizado=time.time())
        _gravar_json(pasta / 'estado.json', e)
    resultado = _ler_json(pasta / 'resultado.json') if e.get('estado') in ('pronto', 'erro') else None
    return {'estado': e['estado'], 'etapa': e['etapa'], 'andamento': e['andamento'], 'custo_usd': round(float(e.get('custo_usd') or 0), 4),
            'erro': e.get('erro'), 'resultado': resultado}


def chaves_do_ambiente():
    return {k: os.environ[k].strip() for k in ('OPENROUTER_API_KEY', 'TYPESAFE_API_KEY') if os.environ.get(k, '').strip()}


def executar(job, entrada, home, teto_usd, ao_terminar=lambda job: None):
    """Corpo da thread: as quatro etapas, com o andamento legível e o custo atualizados a cada passo.
    `entrada` é {'partes': [...]} (o áudio sai da memória assim que a transcrição termina) ou {'texto': '...'} (sem transcrição)."""
    ctx = None
    parcial = {}
    batimento = threading.Event()

    def bater():  # mantém 'atualizado' vivo enquanto uma chamada longa roda
        while not batimento.wait(30):
            job.atualizar(custo_usd=round(ctx.custo, 6) if ctx else 0.0)
    threading.Thread(target=bater, daemon=True).start()
    try:
        _VAGAS_JOBS.acquire()
        try:
            ctx = Contexto(job.pasta, chaves_do_ambiente(), teto_usd=teto_usd, home=home)

            def progresso(texto):
                job.atualizar(andamento=texto, custo_usd=round(ctx.custo, 6))

            # 1. transcrever (ou a VSL já veio em texto)
            if 'texto' in entrada:
                texto = entrada.pop('texto')
                tr = {'texto': texto, 'idioma': job.estado.get('idioma_informado') or idioma.detectar(texto)}
                parcial.update(idioma_original=tr['idioma'] or None, transcricao=None)
            else:
                job.atualizar(etapa='transcrevendo')
                ctx.grupo = 'transcricao'
                tr = transcrever.transcrever(ctx, entrada['partes'], progresso)
                entrada.clear()  # o áudio sai da memória
                parcial.update(idioma_original=tr['idioma'] or None,
                               transcricao={'segmentos': tr['segmentos'], 'palavras': tr['palavras']})
            # 2. organizar (no idioma original)
            job.atualizar(etapa='organizando')
            ctx.grupo = 'organizacao'
            org = organizar.run(ctx, tr['texto'], progresso=progresso)
            parcial.update(organizada=org['md'], organizada_relatorio={
                'falantes': [f"{x.get('id')}: {x.get('papel', '')}" for x in org['falantes']],
                'correcoes': org['correcoes'], 'pendencias': org['pendencias']})
            texto_final = org['md']
            # 3. traduzir (quando o idioma original não é o de destino)
            parcial['traduzida'] = None
            destino = job.estado.get('idioma_destino', 'pt')
            if job.estado.get('traduzir') and tr['idioma'] and tr['idioma'] != destino and org['md'].strip():
                job.atualizar(etapa='traduzindo')
                ctx.grupo = 'traducao'
                parcial['traduzida'] = traduzir.traduzir(ctx, org['md'], tr['idioma'], progresso)
                texto_final = parcial['traduzida']
            # 4. dividir nos blocos (uma VSL por vez no servidor)
            job.atualizar(etapa='dividindo', andamento='Dividindo a VSL nos blocos: na fila')
            with _VAGAS_BLOCOS:
                div = blocos.dividir(ctx, texto_final, progresso)
            parcial.update(dividida=div['dividida'], blocos=div['blocos'], relatorios={'blocos': div['relatorio']})
            _gravar_json(job.pasta / 'blocos.meta.json', div['meta'])
            _gravar_json(job.pasta / 'resultado.json', _resultado(parcial))
            minutos = (time.time() - float(job.estado.get('criado') or time.time())) / 60
            job.atualizar(estado='pronto', andamento=f'Preparo concluído em {minutos:.1f} min', custo_usd=round(ctx.custo, 6),
                          custos_por_etapa={k: round(v, 6) for k, v in ctx.custos.items()})
        finally:
            _VAGAS_JOBS.release()
    except Parar as e:
        _falhar(job, ctx, parcial, e.mensagem, e)
    except FalhaDeChamada as e:
        _falhar(job, ctx, parcial, FALHAS.get(job.estado.get('etapa'), FALHAS['transcrevendo']), e)
    except Exception as e:
        _falhar(job, ctx, parcial, f'Erro inesperado no preparo (registro {job.id}). Tente de novo; se repetir, avise o suporte.', e)
    finally:
        batimento.set()
        try:
            ao_terminar(job)
        except Exception:
            pass


def _resultado(p):
    return {'idioma_original': p.get('idioma_original'), 'transcricao': p.get('transcricao'), 'organizada': p.get('organizada'),
            'organizada_relatorio': p.get('organizada_relatorio'), 'traduzida': p.get('traduzida'), 'dividida': p.get('dividida'),
            'blocos': p.get('blocos') or [], 'relatorios': p.get('relatorios') or {'blocos': ''}}


def _falhar(job, ctx, parcial, mensagem, exc):
    try:
        (job.pasta / 'erro.txt').write_text(f'{type(exc).__name__}: {exc}\n\n' + ''.join(traceback.format_exception(exc)), encoding='utf-8')
        if 'transcricao' in parcial:
            _gravar_json(job.pasta / 'resultado.json', _resultado(parcial))
    finally:
        job.atualizar(estado='erro', erro=mensagem, custo_usd=round(ctx.custo, 6) if ctx else 0.0,
                      custos_por_etapa={k: round(v, 6) for k, v in ctx.custos.items()} if ctx else {})
