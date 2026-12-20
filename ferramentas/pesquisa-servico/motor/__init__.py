"""O motor do preparo da VSL no serviço de pesquisa (Etapa B): o que era `POST /motor/vsl` e `GET /motor/jobs/{job_id}` no servidor
de acesso do DerickAI (gateway/motor/__init__.py), agora chamado no mesmo processo das ferramentas (connectors/motor_client.py).

Os outros arquivos deste pacote são os de gateway/motor/ da origem (a transcrição, a organização, a tradução, a divisão nos blocos,
a ontologia congelada e os prompts); a lista do que mudou está no ORIGEM.md. Aqui mudou:
- sem FastAPI: as rotas viraram as funções iniciar() e estado(); o HTTPException virou ErroDoMotor, com o mesmo código e a mesma
  mensagem, e o connectors/motor_client.py o trata como tratava a resposta do servidor;
- o áudio não atravessa a rede em base64: cada parte chega pelo caminho do arquivo na pasta da conversa (o preparar_vsl cortou);
- o membro da licença virou a conta do ScaleBrain (o dono do job); o banco (motor_jobs) virou arquivos: o dono fica no estado.json do
  job (como já ficava) e a chave de idempotência em <home>/_chaves/;
- sem teto de custo por preparo (MOTOR_TETO_USD), sem limite de preparos por dia (MOTOR_JOBS_POR_DIA) e sem limite de preparos ao
  mesmo tempo por conta (Derick, 30/11: "sem teto de gasto por enquanto"). Ficam as vagas do serviço inteiro (MOTOR_JOBS_SIMULTANEOS, 3)
  e a da divisão nos blocos (MOTOR_BLOCOS_SIMULTANEOS, 1: a vazão do Jev), em job.py, como no servidor; o job espera a vez na fila;
- o método (`/metodo`) não passa por aqui: o consultar_metodo lê as peças das cópias do ScaleBrain (ferramentas_base.py).
Os dados ficam em PESQUISA_DADOS/.motor/<job_id>/ (no DerickAI, gateway-data/motor/).
"""
import hashlib, json, math, os, re, threading, time, uuid
from pathlib import Path
from . import chamadas
from .job import Job, chaves_do_ambiente, executar, ler

MAX_PARTES = 60
MAX_BYTES_POR_PARTE = 4_000_000  # uma parte de 300 s a 32 kbps tem ~1,2 MB
MAX_CARACTERES_TEXTO = 2_000_000  # uma VSL de 3 h tem ~200 mil caracteres
FORMATOS = ('mp3',)
SEM_TETO = float('inf')
_TRAVA = threading.Lock()


class ErroDoMotor(ValueError):
    """O HTTPException do servidor de acesso, como o programa recebia (o GatewayError: a mensagem do servidor, e o código em
    status_code). Sem o prefixo "HTTP NNN:" desde 30/11, como na origem (auditoria, T2)."""
    def __init__(self, status_code, detail):
        super().__init__(str(detail))
        self.status_code = status_code
        self.detail = detail


def home_padrao():
    import contexto
    return contexto.raiz() / '.motor'


def validar(corpo):
    """O corpo do POST /motor/vsl (seção 5.1). Devolve (opções, partes com os bytes do áudio, texto), ou ErroDoMotor 400.
    Vem `partes` (áudio, cada uma com o `caminho` do MP3 na pasta da conversa) ou `texto` (a VSL já em texto), nunca os dois."""
    def ruim(msg):
        raise ErroDoMotor(400, msg)
    if not isinstance(corpo, dict):
        ruim('Corpo inválido: envie um objeto JSON')
    partes, texto = corpo.get('partes'), corpo.get('texto')
    if (partes is None) == (texto is None):
        ruim('Envie as partes de áudio ("partes") ou a VSL em texto ("texto"), uma das duas')
    if texto is not None:
        if not isinstance(texto, str) or not texto.strip() or len(texto) > MAX_CARACTERES_TEXTO:
            ruim(f'texto precisa ser a VSL em texto, com até {MAX_CARACTERES_TEXTO} caracteres')
        partes = []
    elif not isinstance(partes, list) or not 1 <= len(partes) <= MAX_PARTES:
        ruim(f'Envie de 1 a {MAX_PARTES} partes de áudio')
    destino = corpo.get('idioma_destino', 'pt')
    if not isinstance(destino, str) or destino.strip().lower() not in ('pt', 'pt-br', 'pt_br'):
        ruim('Por enquanto, o preparo traduz só para o português (idioma_destino "pt")')
    traduzir = corpo.get('traduzir', True)
    if type(traduzir) is not bool:
        ruim('traduzir precisa ser true ou false')
    nome = corpo.get('nome', '')
    if not isinstance(nome, str) or len(nome) > 200:
        ruim('nome precisa ser um texto de até 200 caracteres')
    informado = corpo.get('idioma_original', '')  # opcional, só com `texto`: sem ele, o idioma é detectado no texto
    if not isinstance(informado, str) or not re.fullmatch(r'([a-z]{2,3})?', informado.strip().lower()):
        ruim('idioma_original precisa ser um código como "en" ou "pt"')
    vistas, saida = set(), []
    for p in partes:
        if not isinstance(p, dict):
            ruim('Cada parte precisa ser um objeto')
        indice = p.get('indice')
        if type(indice) is not int or not 0 <= indice < 10_000 or indice in vistas:
            ruim('Cada parte precisa de um "indice" inteiro e único')
        vistas.add(indice)
        inicio = p.get('inicio_s', indice * 300.0)
        if type(inicio) not in (int, float) or not math.isfinite(inicio) or not 0 <= inicio <= 86_400:
            ruim('inicio_s precisa ser um número de segundos (0 ou mais)')
        formato = p.get('formato', 'mp3')
        if formato not in FORMATOS:
            ruim('Formato de áudio não aceito (envie MP3)')
        try:
            dados = Path(p.get('caminho') or '').read_bytes()
        except OSError:
            ruim('Parte de áudio não encontrada no disco')
        if not 0 < len(dados) <= MAX_BYTES_POR_PARTE:
            ruim('Parte de áudio vazia ou grande demais (corte em partes de até 300 s, MP3 32 kbps)')
        if not (dados[:3] == b'ID3' or (len(dados) > 1 and dados[0] == 0xFF and dados[1] & 0xE0 == 0xE0)):
            ruim('A parte não parece ser um MP3')
        saida.append({'indice': indice, 'inicio_s': float(inicio), 'formato': formato, 'dados': dados})
    saida.sort(key=lambda x: x['indice'])
    return {'idioma_destino': 'pt', 'traduzir': traduzir, 'nome': nome.strip(), 'idioma_original': informado.strip().lower()}, saida, texto


def iniciar(membro, corpo, chave='', home=None):
    """O POST /motor/vsl: começa o preparo numa thread e devolve {'job_id'}. A mesma chave da mesma conta devolve o mesmo job."""
    home = Path(home) if home else home_padrao()
    home.mkdir(parents=True, exist_ok=True)
    if chamadas.bloqueado(home):
        raise ErroDoMotor(503, 'O preparo de VSL está indisponível agora. Avise o suporte e tente de novo mais tarde.')
    if 'OPENROUTER_API_KEY' not in chaves_do_ambiente():
        raise ErroDoMotor(503, 'Preparo de VSL ainda não configurado pelo administrador')
    if chave and not re.fullmatch(r'[A-Za-z0-9_.:-]{1,120}', chave):
        raise ErroDoMotor(400, 'Idempotency-Key inválida')
    opcoes, partes, texto = validar(corpo)
    marca = hashlib.sha256((membro + '|' + chave).encode()).hexdigest() if chave else None
    arquivo_da_chave = home / '_chaves' / f'{marca}.json' if marca else None
    with _TRAVA:
        if arquivo_da_chave and arquivo_da_chave.is_file():  # o mesmo pedido de novo (a resposta anterior se perdeu): o mesmo job
            try:
                antigo = json.loads(arquivo_da_chave.read_text(encoding='utf-8'))
                if time.time() - float(antigo.get('criado') or 0) < 86400 and (home / antigo['job_id']).is_dir():
                    return {'job_id': antigo['job_id']}
            except (OSError, ValueError, KeyError, TypeError):
                pass
        jid = uuid.uuid4().hex
        job = Job.criar(home, jid, membro, opcoes, partes, texto)
        if arquivo_da_chave:
            arquivo_da_chave.parent.mkdir(parents=True, exist_ok=True)
            arquivo_da_chave.write_text(json.dumps({'job_id': jid, 'criado': time.time()}), encoding='utf-8')
    entrada = {'texto': texto} if texto is not None else {'partes': partes}
    threading.Thread(target=executar, args=(job, entrada, home, SEM_TETO), daemon=True, name='motor-' + jid).start()
    return {'job_id': jid}


def estado(membro, job_id, home=None):
    """O GET /motor/jobs/{job_id}: o estado para a conta dona do job."""
    home = Path(home) if home else home_padrao()
    if not re.fullmatch(r'[a-f0-9]{32}', str(job_id or '')):
        raise ErroDoMotor(404, 'Preparo não encontrado')
    e = ler(home, job_id, membro)
    if e is None:
        raise ErroDoMotor(404, 'Preparo não encontrado')
    return e
