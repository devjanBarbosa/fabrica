"""Cliente do motor do preparo da VSL (client/connectors/motor_client.py do DerickAI 2.0.1), no serviço de pesquisa (Etapa B).

No DerickAI, tudo passava por `founders_access.signed` até o servidor de acesso (POST /motor/vsl, GET /motor/jobs/<id>). Aqui o motor
roda no mesmo processo (o pacote motor/): iniciar() e estado() chamam motor.iniciar() e motor.estado() com a conta que está chamando,
sem licença nem assinatura. O resto é igual: o mesmo formato, a mesma parada em 401/402/403 (MotorBloqueado), o mesmo acompanhar().
O método (metodo(), GET /metodo) saiu daqui: o consultar_metodo lê as peças das cópias do ScaleBrain (ferramentas_base.py).
"""
import re
import time

BLOQUEIO = (401, 402, 403)
TERMINAIS = ('pronto', 'erro')


class MotorBloqueado(RuntimeError):
    """Acesso recusado pelo servidor: não repetir automaticamente."""
    def __init__(self, mensagem, status_code):
        super().__init__(mensagem)
        self.status_code = status_code


def _membro():
    import contexto
    return contexto.atual().conta


def _chamar(fn):
    """O que _chamar fazia com a resposta do servidor de acesso: 401/402/403 param; outro erro sobe com o código e a mensagem."""
    import motor
    try:
        return fn(motor)
    except motor.ErroDoMotor as exc:
        if exc.status_code == 403:
            # O mesmo texto da origem (o servidor responde 403 quando o recurso está desligado para o membro; aqui nada desliga).
            raise MotorBloqueado('Este recurso ainda não está liberado para a sua conta. Peça a liberação ao suporte; nada foi cobrado.', 403) from None
        if exc.status_code in BLOQUEIO:
            raise MotorBloqueado(str(exc.detail) or 'Acesso recusado pelo servidor.', exc.status_code) from None
        raise


def iniciar(partes=None, idioma_destino='pt', traduzir=True, nome='', chave_idempotencia='', texto=None):
    """POST /motor/vsl. `partes`: [{indice, inicio_s, formato, caminho}] (no DerickAI, `base64` no lugar de `caminho`); peça só em texto:
    `texto` no lugar das partes. Devolve o job_id."""
    corpo = {('texto' if texto is not None else 'partes'): (texto if texto is not None else partes),
             'idioma_destino': idioma_destino, 'traduzir': bool(traduzir), 'nome': nome}
    dado = _chamar(lambda motor: motor.iniciar(_membro(), corpo, chave_idempotencia or ''))
    job = dado.get('job_id') if isinstance(dado, dict) else None
    if not isinstance(job, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,120}', job):
        raise ValueError('O servidor não confirmou o preparo da VSL.')
    return job


def estado(job_id):
    """GET /motor/jobs/{job_id}."""
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,120}', str(job_id or '')):
        raise ValueError('Identificação do preparo inválida.')
    dado = _chamar(lambda motor: motor.estado(_membro(), job_id))
    if not isinstance(dado, dict) or dado.get('estado') not in ('rodando', 'pronto', 'erro'):
        raise ValueError('Estado do preparo inválido.')
    return dado


INTERVALO_S = 4
PRAZO_S = 1500


def acompanhar(job_id, avisar=lambda texto: None, dormir=None, prazo_s=None, intervalo_s=None, relogio=None):
    """Acompanha o job sem o modelo. Mostra o `andamento` quando muda. Devolve o último estado (terminal ou não,
    quando o prazo local acaba). Falhas de rede passageiras são repetidas; recusa de acesso para na hora."""
    dormir = dormir or time.sleep
    relogio = relogio or time.monotonic
    prazo_s = PRAZO_S if prazo_s is None else prazo_s
    intervalo_s = INTERVALO_S if intervalo_s is None else intervalo_s
    inicio = relogio()
    ultimo = None
    falhas = 0
    atual = {'estado': 'rodando'}
    while True:
        try:
            atual = estado(job_id)
            falhas = 0
        except MotorBloqueado:
            raise
        except Exception:
            falhas += 1
            if falhas >= 5:
                raise
            dormir(min(30, intervalo_s * falhas))
            continue
        texto = atual.get('andamento')
        if isinstance(texto, str) and texto.strip() and texto != ultimo:
            avisar(texto.strip()[:300])
            ultimo = texto
        if atual.get('estado') in TERMINAIS or relogio() - inicio >= prazo_s:
            return atual
        dormir(intervalo_s)


def nome_da_peca(peca):
    """As partes de uma peça grande vêm como "nome#2" no índice antigo; o servidor aceita "nome~2" (o "#" vira fragmento de URL)."""
    return peca.replace('#', '~') if isinstance(peca, str) else peca
