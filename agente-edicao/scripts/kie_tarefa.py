"""Roda uma tarefa de qualquer modelo da Kie.ai (voz, música, efeito, imagem) e baixa o resultado.

Uso: python3 kie_tarefa.py <saida> <modelo> <input.json> [--jobs <arquivo>]
     python3 kie_tarefa.py --saldo
- <input.json>: o "input" da tarefa, com os campos que a documentação do modelo dá. Toda string que começa com "@"
  é um arquivo local, com o caminho relativo à pasta atual: ele sobe à Kie.ai com nome único, e a string vira o link.
- Espera até 1500 s, baixa o 1º resultado em <saida> e os seguintes, se houver, em <saida>-2, <saida>-3...
- Com --jobs, grava o taskId no arquivo logo depois do envio, para o kie_baixar retomar sem gerar de novo.
- Imprime os créditos de antes e de depois. Com --saldo, só imprime o saldo (/api/v1/chat/credit).
Código novo do ScaleBrain (28/11), não cópia do validado: a origem e o motivo estão em fabrica/ORIGEM.md, "agente-edicao (28/11)".
"""
import json
import mimetypes
import re
import sys
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "legado"))
from kie import _load_key, _req, download, run_task  # noqa: E402

UPLOAD = "https://kieai.redpandaai.co/api/file-stream-upload"
ESPERA_S = 1500


def criativo(f):
    # O prefixo do upload é o nome da pasta do criativo (a <NN-slug> de para-edicao/ ou a <slug> de criativos/).
    partes = Path(f).resolve().parts
    for marca in ("para-edicao", "criativos"):
        if marca in partes[:-1]:
            i = len(partes) - 2 - partes[:-1][::-1].index(marca)
            if i + 1 < len(partes) - 1:
                return re.sub(r"[^a-z0-9-]+", "-", partes[i + 1].lower()).strip("-") or "criativo"
    return re.sub(r"[^a-z0-9-]+", "-", Path(f).resolve().parent.name.lower()).strip("-") or "criativo"


def sobe(arquivo, pasta_kie):
    """Sobe um arquivo local com nome único e devolve o link (o mesmo upload do lipsync_trechos.py)."""
    arquivo = Path(arquivo)
    if not arquivo.is_file():
        sys.exit(f"O arquivo {arquivo} não existe.")
    nome = f"{pasta_kie}-{uuid.uuid4().hex[:8]}-{arquivo.name}"
    tipo = mimetypes.guess_type(arquivo.name)[0] or "application/octet-stream"
    limite = "----scalebrain" + uuid.uuid4().hex
    corpo = b"".join([
        f"--{limite}\r\nContent-Disposition: form-data; name=\"uploadPath\"\r\n\r\n{pasta_kie}\r\n".encode(),
        f"--{limite}\r\nContent-Disposition: form-data; name=\"fileName\"\r\n\r\n{nome}\r\n".encode(),
        f"--{limite}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{nome}\"\r\n"
        f"Content-Type: {tipo}\r\n\r\n".encode(), arquivo.read_bytes(), f"\r\n--{limite}--\r\n".encode()])
    req = urllib.request.Request(UPLOAD, data=corpo, method="POST", headers={
        "Authorization": f"Bearer {_load_key()}", "Content-Type": f"multipart/form-data; boundary={limite}"})
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.loads(r.read())
    url = (d.get("data") or {}).get("downloadUrl")
    if not url:
        raise RuntimeError(f"upload falhou: {d}")
    return url


def trocar_locais(valor, pasta_kie):
    """Troca cada "@<caminho>" do input pelo link do arquivo depois do upload."""
    if isinstance(valor, str) and valor.startswith("@"):
        return sobe(valor[1:], pasta_kie)
    if isinstance(valor, list):
        return [trocar_locais(v, pasta_kie) for v in valor]
    if isinstance(valor, dict):
        return {k: trocar_locais(v, pasta_kie) for k, v in valor.items()}
    return valor


def urls_do_resultado(resultado):
    """Os links do resultado: resultUrls (imagem, vídeo, voz) ou a lista data[] com audio_url/video_url/image_url (Suno)."""
    res = resultado or {}
    urls = list(res.get("resultUrls") or [])
    for item in res.get("data") or []:
        if isinstance(item, dict):
            u = item.get("audio_url") or item.get("video_url") or item.get("image_url") or item.get("url")
            if u:
                urls.append(u)
    return urls


def nome_da_versao(saida, k):
    saida = Path(saida)
    return saida if k == 0 else saida.with_name(f"{saida.stem}-{k + 1}{saida.suffix}")


def saldo():
    return _req("GET", "/chat/credit")["data"]


def main():
    args = sys.argv[1:]
    if args == ["--saldo"]:
        print(f"saldo KieAI: {saldo()}")
        return
    jobs = None
    if "--jobs" in args:
        i = args.index("--jobs")
        if i + 1 >= len(args):
            sys.exit("Falta o arquivo depois de --jobs.")
        jobs = args[i + 1]
        del args[i:i + 2]
    if len(args) != 3:
        sys.exit(__doc__)
    saida, modelo, entrada = Path(args[0]), args[1], Path(args[2])
    if not entrada.is_file():
        sys.exit(f"O input {entrada} não existe.")
    inp = trocar_locais(json.loads(entrada.read_text()), criativo(saida))
    antes = saldo()
    r = run_task(modelo, inp, poll=8, timeout=ESPERA_S, jobs=jobs, nome=saida.name)
    urls = urls_do_resultado(r.get("result"))
    if not urls:
        sys.exit(f"A tarefa {r.get('taskId')} terminou sem link de resultado: {str(r.get('result'))[:300]}")
    for k, u in enumerate(urls):
        alvo = nome_da_versao(saida, k)
        download(u, alvo)
        print("ok", alvo, flush=True)
    depois = saldo()
    print(f"créditos KieAI: {antes} -> {depois} (gasto {antes - depois:.1f})")


if __name__ == "__main__":
    main()
