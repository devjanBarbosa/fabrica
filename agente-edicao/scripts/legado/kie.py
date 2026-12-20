"""Cliente mínimo do KieAI: cria uma tarefa, espera terminar e baixa o resultado.

Uso como módulo:
    from kie import run_task
    result = run_task("elevenlabs/text-to-speech-multilingual-v2", {...})
"""
import fcntl
import json
import os
import sys
import threading
import time
import urllib.request
from pathlib import Path

API = "https://api.kie.ai/api/v1"


def _load_key():
    # ScaleBrain (28/11): a chave vem só do ambiente, que o rodar_pesquisa preenche com o conector Kie.ai do Brain.
    # Sem .env das pastas-mãe (fabrica/ORIGEM.md, "agente-edicao (28/11)", troca 7).
    key = os.environ.get("KIE_API_KEY")
    if key:
        return key
    sys.exit("A chave KIE_API_KEY não está no ambiente desta ferramenta; ligue o conector ou peça ao usuário.")


_TRAVA_JOBS = threading.Lock()


def guardar_job(jobs, nome, task_id, model):
    """Grava o taskId no arquivo de jobs logo depois do envio, para retomar com kie_baixar sem gerar de novo.

    O arquivo é um JSON {"<nome do arquivo de saída>": {"taskId": "...", "modelo": "..."}}.
    """
    jobs = Path(jobs)
    jobs.parent.mkdir(parents=True, exist_ok=True)
    with _TRAVA_JOBS, open(jobs, "a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        texto = f.read()
        try:
            atual = json.loads(texto) if texto.strip() else {}
        except json.JSONDecodeError:
            atual = {}
        atual[nome or task_id] = {"taskId": task_id, "modelo": model}
        f.seek(0)
        f.truncate()
        f.write(json.dumps(atual, indent=1, ensure_ascii=False))


def _req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(
        API + path,
        data=data,
        method=method,
        headers={"Authorization": f"Bearer {_load_key()}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(r, timeout=120) as resp:
        return json.loads(resp.read())


def run_task(model, inp, poll=4, timeout=900, jobs=None, nome=None):
    created = _req("POST", "/jobs/createTask", {"model": model, "input": inp})
    if created.get("code") != 200:
        raise RuntimeError(f"createTask falhou: {created}")
    task_id = created["data"]["taskId"]
    if jobs:
        guardar_job(jobs, nome, task_id, model)
    start = time.time()
    while True:
        info = _req("GET", f"/jobs/recordInfo?taskId={task_id}")
        data = info.get("data") or {}
        state = data.get("state")
        if state == "success":
            data["taskId"] = task_id
            rj = data.get("resultJson")
            data["result"] = json.loads(rj) if isinstance(rj, str) and rj else rj
            return data
        if state == "fail":
            raise RuntimeError(f"tarefa {task_id} falhou: {data.get('failMsg') or data}")
        if time.time() - start > timeout:
            raise TimeoutError(f"tarefa {task_id} passou de {timeout}s")
        time.sleep(poll)


def download(url, dest):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=300) as resp:
        dest.write_bytes(resp.read())
    return dest
