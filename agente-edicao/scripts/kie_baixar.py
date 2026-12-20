"""Baixa pelo ID as tarefas da Kie.ai que já foram enviadas, para retomar depois de uma queda sem gerar de novo.

Uso: python3 kie_baixar.py <jobs-*.json> <pasta>
- <jobs-*.json>: o arquivo que o --jobs dos scripts da Kie.ai grava, {"<nome do arquivo>": {"taskId": "...", "modelo": "..."}}.
- Consulta o recordInfo de cada taskId. A que terminou é baixada em <pasta>/<nome> (os resultados seguintes em <nome>-2, -3...)
  pelo baixar.py, que pula o que já existe e tenta de novo em internet instável.
- A que ainda está gerando ou falhou é listada, e a ferramenta termina com erro.
É o equivalente, na Kie.ai, do baixar.py com os IDs do Higgsfield (anuncio-ia:26) e do baixar_jobs.py.
Código novo do ScaleBrain (28/11), não cópia do validado: a origem e o motivo estão em fabrica/ORIGEM.md, "agente-edicao (28/11)".
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "legado"))
sys.path.insert(0, str(Path(__file__).parent))
from kie import _req  # noqa: E402
from kie_tarefa import nome_da_versao, urls_do_resultado  # noqa: E402


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    jobs, pasta = Path(sys.argv[1]), Path(sys.argv[2])
    if not jobs.is_file():
        sys.exit(f"O arquivo de jobs {jobs} não existe.")
    tarefas = json.loads(jobs.read_text() or "{}")
    linhas, pendentes = [], []
    for nome, job in tarefas.items():
        task_id = job.get("taskId") if isinstance(job, dict) else str(job).split()[0]
        data = _req("GET", f"/jobs/recordInfo?taskId={task_id}").get("data") or {}
        estado = data.get("state")
        if estado == "success":
            rj = data.get("resultJson")
            urls = urls_do_resultado(json.loads(rj) if isinstance(rj, str) and rj else rj)
            if not urls:
                pendentes.append(f"{nome}: terminou sem link de resultado")
            for k, u in enumerate(urls):
                linhas.append(f"{nome_da_versao(nome, k)} {u}")
        elif estado == "fail":
            pendentes.append(f"{nome}: falhou na Kie.ai ({data.get('failMsg') or 'sem motivo'})")
        else:
            pendentes.append(f"{nome}: ainda não terminou (estado {estado or 'desconhecido'})")
    codigo = 0
    if linhas:
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lista:
            lista.write("\n".join(linhas) + "\n")
        try:
            codigo = subprocess.run([sys.executable, str(Path(__file__).parent / "baixar.py"), lista.name, str(pasta)]).returncode
        finally:
            Path(lista.name).unlink(missing_ok=True)
    for p in pendentes:
        print(p)
    sys.exit(1 if (codigo or pendentes) else 0)


if __name__ == "__main__":
    main()
