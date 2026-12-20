"""Stop a provider run after three repetitions of the same actionable validation error.

Scope is one execution, tool, source and validation location. A corrected result
resets the streak; unrelated tools do not erase it. No time limit on useful work.
"""
import hashlib
import json
import threading


def failure(state, tool, args, issue):
    fingerprint=getattr(issue,'retry_fingerprint',None)
    if not fingerprint:return state
    key=hashlib.sha256(json.dumps([tool,args,fingerprint],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    previous=state.get('validation_retry',{})
    count=previous.get('count',0)+1 if previous.get('key')==key else 1
    state['validation_retry']={'key':key,'count':count,'tool':tool,'details':issue.details}
    if count>=3:
        state['validation_stop']={'ferramenta':tool,'detalhes':issue.details,
          'mensagem':'A execução foi interrompida após repetir o mesmo erro de validação três vezes. A transcrição original e a organização em andamento foram preservadas. Nenhuma nova tentativa automática será feita nesta execução.'}
    return state


def success(state, tool):
    if state.get('validation_retry',{}).get('tool')==tool:state.pop('validation_retry',None)


def watch(read_state, proc, stop_process, interval=.25):
    """Independent of stdout: also interrupts a model that goes silent after failure."""
    done=threading.Event()
    def run():
        while not done.wait(interval):
            if proc.poll() is not None:return
            try:blocked=read_state().get('validation_stop')
            except (OSError,ValueError):continue
            if blocked:
                try:stop_process(proc)
                except ProcessLookupError:pass
                return
    thread=threading.Thread(target=run,daemon=True);thread.start()
    return done,thread
