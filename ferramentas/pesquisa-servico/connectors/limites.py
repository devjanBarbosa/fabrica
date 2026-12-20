"""O limite do servidor (HTTP 429) chega ao modelo com o motivo e a instrução de parar (1.0.54, `conferencias_da_dissecacao`).

Nas 5 VSLs em paralelo (15/10/2026), a cota diária de consultas ao método acabou no meio. O modelo recebia só "Limite diário…
Tente de novo amanhã." e o painel mostrava "A ação não foi concluída"; sem a instrução de parar, o agente tentou ler o método no
disco, carregou skills sem relação com a tarefa e chamou carregar_skill_v2("03"). Aqui:
- o limite diário (método, preparos de VSL, coletas) vira a mensagem real + "pare e avise o usuário";
- a fila de preparos simultâneos ("Já há 2 preparos em andamento") é espera: `preparar_vsl` aguarda a vez por dentro e só depois
  de `ESPERA_FILA_S` devolve a mesma instrução de parar e avisar.
"""
import re
import time

ESPERA_FILA_S = 900
INTERVALO_FILA_S = 30
_FILA = re.compile(r'preparos em andamento', re.I)


def status(exc):
    codigo = getattr(exc, 'status_code', None)
    if codigo is None and (m := re.search(r'HTTP (\d{3})', str(exc))):
        codigo = int(m.group(1))
    return codigo


def eh_limite(exc):
    """O 429 do servidor de acesso. O "Aguarde as operações em andamento" das medições em lote tem a própria espera."""
    return status(exc) == 429 and 'operações em andamento' not in str(exc)


def eh_fila(exc):
    return eh_limite(exc) and bool(_FILA.search(str(exc)))


def para_o_modelo(detalhe):
    """O texto que vai ao modelo: o motivo do servidor e o que fazer (e o que não fazer) com ele."""
    detalhe = str(detalhe or '').strip() or 'O servidor recusou a chamada por limite de uso.'
    if _FILA.search(detalhe):
        return (f'FILA DO SERVIDOR: {detalhe} O app já esperou a vez por {ESPERA_FILA_S // 60} minutos. Pare esta tarefa aqui: não '
                'repita a chamada agora e não tente transcrever por outra ferramenta. Avise o usuário que o servidor prepara poucas VSLs '
                'por vez neste acesso e que esta fica para quando ele pedir de novo; diga o que já ficou salvo.')
    return (f'LIMITE DO SERVIDOR: {detalhe} Pare esta tarefa aqui. Não repita a chamada, não procure o mesmo conteúdo por outro '
            'caminho (ler_arquivo, carregar_skill_v2, arquivos no disco ou outras skills) e não continue sem ele. Responda ao usuário '
            'com esta mensagem, diga o que já ficou salvo e encerre.')


def esperar_a_vez(fn, avisar=lambda texto: None, dormir=time.sleep, relogio=time.monotonic, espera_s=None, intervalo_s=None):
    """Chama `fn` e, enquanto o servidor responder que a fila de preparos está cheia, espera e tenta de novo até `espera_s`."""
    espera_s = ESPERA_FILA_S if espera_s is None else espera_s
    intervalo_s = INTERVALO_FILA_S if intervalo_s is None else intervalo_s
    inicio = relogio()
    avisado = False
    while True:
        try:
            return fn()
        except Exception as exc:
            if not eh_fila(exc) or relogio() - inicio >= espera_s:
                raise
            if not avisado:
                avisar('Na fila do servidor: outro preparo deste acesso está em andamento. Esta VSL começa assim que ele terminar.')
                avisado = True
            dormir(intervalo_s)
