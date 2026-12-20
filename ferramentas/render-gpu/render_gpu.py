"""O render com GPU, no RunPod (serviço por uso, do tipo load balancing). Só o turbo chama (beat-video-servico/servidor.py).

A porta de entrada é do RunPod, que confere a chave. Cada pedido tem no máximo 30 MB lá, e o projeto passa disso: ele vem em partes.
GET    /ping                     → 200 (o RunPod pergunta se o serviço está de pé)
PUT    /partes/<id>/<n>          → uma parte do zip do projeto
POST   /render/<id>              → corpo JSON {"partes", "sha256", "pedido": {fps, quality, start, end, format}}. Confere o projeto na hora
                                   (400 e 409 como antes: 409 é falta de parte, porque caiu em outra placa, ou soma que não bate) e devolve 202
                                   {"estado": "rodando"}: o render segue por trás. (04/12: o RunPod corta o pedido em 330 s, e o render de
                                   1min58 do anúncio 06 passou disso; com a resposta na hora, não há mais corte.)
GET    /estado/<id>              → {"estado": "rodando"} ou, no fim, {"estado": "pronto", "segundos", "bytes", "sha256", "partes", "gpu"}
                                   ou {"estado": "erro", "codigo", "erro", "log"} (503: o Chrome não achou a placa; 500: o render falhou;
                                   504: passou de LIMITE_S). Perguntar a cada poucos segundos também mantém a placa acordada.
GET    /resultado/<id>/<n>       → uma parte do vídeo
DELETE /trabalho/<id>            → apaga o projeto e o vídeo. O que sobrar é apagado depois de VALIDADE_S.

Modo fila (RENDER_GPU_MODO=fila; 04/12, Derick: "faz a parada com trechos em paralelo"): a mesma imagem num serviço por uso do tipo fila
do RunPod. Cada trabalho é um trecho do vídeo: entrada {"projeto": URL assinada do zip, "sha256", "pedido": {fps, quality, start, end,
format}, "saida": URL assinada para o PUT do vídeo}. A placa baixa o projeto uma vez por sha (os trechos seguintes na mesma placa usam
o que já baixou), renderiza o trecho e sobe o vídeo. Devolve {"segundos", "bytes", "sha256", "gpu"} ou {"codigo", "erro", "log"}.
"""
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PASTA = Path(os.environ.get("RENDER_GPU_PASTA") or Path(tempfile.gettempdir()) / "render-gpu")
PARTE = 20 * 1024 * 1024
MAX_PARTE, MAX_PARTES = 25 * 1024 * 1024, 20
LIMITE_S = int(os.environ.get("RENDER_GPU_LIMITE_S", "1800"))  # o render roda por trás; o corte de 330 s do RunPod é só por pedido
VALIDADE_S = max(15 * 60, LIMITE_S + 15 * 60)
ESTADOS = {}  # id → {"estado": "rodando" | "pronto" | "erro", ...}; o que roda não é apagado pela limpeza
TRAVA = threading.Lock()
FORMATOS = {"mp4", "webm", "mov"}
QUALIDADES = {"draft", "looks", "delivery", "standard", "high"}
VAGA = threading.Semaphore(1)  # uma placa, um render por vez


class Recusa(Exception):
    def __init__(self, codigo, erro, log=""):
        super().__init__(erro)
        self.codigo, self.erro, self.log = codigo, erro, log


def limpar():
    with TRAVA:
        rodando = {k for k, v in ESTADOS.items() if v.get("estado") == "rodando"}
        for k in [k for k, v in ESTADOS.items() if v.get("estado") != "rodando" and time.time() - v.get("em", 0) > VALIDADE_S]:
            ESTADOS.pop(k, None)
    for p in PASTA.glob("*"):
        if p.name in rodando:
            continue
        try:
            if time.time() - p.stat().st_mtime > VALIDADE_S:
                shutil.rmtree(p, ignore_errors=True)
        except OSError:
            pass


def argumentos(pedido):
    fmt = str(pedido.get("format") or "mp4")
    if fmt not in FORMATOS:
        raise Recusa(400, f"formato não liberado: {fmt[:20]}")
    args = ["--format", fmt]
    if pedido.get("fps") is not None:
        fps = str(pedido["fps"])
        if not re.fullmatch(r"\d{1,3}(\.\d{1,4})?|\d{1,6}/\d{1,5}", fps):
            raise Recusa(400, f"fps inválido: {fps[:20]}")
        args += ["--fps", fps]
    if pedido.get("quality"):
        if pedido["quality"] not in QUALIDADES:
            raise Recusa(400, "qualidade não liberada")
        args += ["--quality", pedido["quality"]]
    for k in ("start", "end"):
        if pedido.get(k) is not None:
            try:
                args += [f"--{k}", str(float(pedido[k]))]
            except (TypeError, ValueError):
                raise Recusa(400, f"{k} inválido")
    return fmt, args


def preparar(d: Path, corpo):
    """Confere e abre o projeto na hora (os erros voltam no próprio pedido). Devolve o que o render precisa."""
    exe = os.environ.get("GARYBOT_HYPERFRAMES") or shutil.which("hyperframes")
    if not exe:
        raise Recusa(503, "o HyperFrames não está nesta imagem")
    try:
        partes = int(corpo.get("partes") or 0)
    except (TypeError, ValueError):
        partes = 0
    if not 1 <= partes <= MAX_PARTES:
        raise Recusa(400, "quantidade de partes inválida")
    fmt, args = argumentos(corpo.get("pedido") or {})
    arquivos = [d / f"parte-{n}" for n in range(partes)]
    if not all(a.exists() for a in arquivos):
        raise Recusa(409, "faltam partes do projeto")
    dados = b"".join(a.read_bytes() for a in arquivos)
    if hashlib.sha256(dados).hexdigest() != corpo.get("sha256"):
        raise Recusa(409, "a soma do projeto não bate")
    proj = d / "projeto"
    abrir_zip(dados, proj)
    for a in arquivos:
        a.unlink(missing_ok=True)  # o projeto já está aberto; as partes não ficam ocupando o disco
    return exe, proj, fmt, args


def renderizar(d: Path, exe, proj, fmt, args):
    saida, log = d / f"saida.{fmt}", d / "log.txt"
    t0 = time.time()
    with VAGA, open(log, "w", encoding="utf-8") as f:
        try:
            codigo = subprocess.run([exe, "render", str(proj), "-o", str(saida), *args, "--browser-gpu"], cwd=proj,
                                    env={**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1", "CI": "1"},
                                    stdout=f, stderr=subprocess.STDOUT, timeout=LIMITE_S).returncode
        except subprocess.TimeoutExpired:
            raise Recusa(504, f"o render passou de {LIMITE_S} s")
    texto = log.read_text(encoding="utf-8", errors="replace")
    # O HyperFrames diz no fim como desenhou: "hardware gpu" ou "software gpu". Sem a placa, o turbo faz ele mesmo.
    if "software gpu" in texto and "hardware gpu" not in texto:
        raise Recusa(503, "o Chrome não achou a placa", texto[-1500:])
    if codigo != 0 or not saida.exists():
        raise Recusa(500, "o render falhou", texto[-3000:])
    video = saida.read_bytes()
    achado = re.search(r"hardware gpu[^\n]*", texto)
    return {"segundos": round(time.time() - t0, 1), "bytes": len(video), "sha256": hashlib.sha256(video).hexdigest(),
            "partes": max(1, -(-len(video) // PARTE)), "formato": fmt, "gpu": achado.group(0)[:300] if achado else ""}


def por_tras(tid, d, preparado):
    """O render numa linha de execução própria; o resultado fica em ESTADOS para o GET /estado."""
    try:
        r = {"estado": "pronto", **renderizar(d, *preparado)}
    except Recusa as e:
        r = {"estado": "erro", "codigo": e.codigo, "erro": e.erro, "log": e.log}
    except Exception as e:  # noqa: BLE001
        r = {"estado": "erro", "codigo": 500, "erro": f"{type(e).__name__}: {str(e)[:200]}", "log": ""}
    with TRAVA:
        if tid in ESTADOS:  # apagado no meio (DELETE): não volta
            ESTADOS[tid] = {**r, "em": time.time()}
    if tid not in ESTADOS:
        shutil.rmtree(d, ignore_errors=True)
    print(f"render {tid[:8]}: {r['estado']}" + (f" em {r.get('segundos')} s" if r["estado"] == "pronto" else f" ({r.get('codigo')} {r.get('erro')})"), flush=True)


class Pedido(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def responder(self, codigo, corpo, tipo="application/json"):
        self.send_response(codigo)
        self.send_header("content-type", tipo)
        self.send_header("content-length", str(len(corpo)))
        if self.close_connection:
            self.send_header("connection", "close")
        self.end_headers()
        self.wfile.write(corpo)

    def json(self, codigo, dados):
        self.responder(codigo, json.dumps(dados, ensure_ascii=False).encode())

    def ler(self, teto):
        n = int(self.headers.get("content-length") or 0)
        if n <= 0 or n > teto:
            raise Recusa(413, "corpo vazio ou grande demais")
        self.leu = True
        return self.rfile.read(n)

    def tratar(self, metodo):
        self.leu = False
        try:
            if metodo == "GET" and self.path == "/ping":
                return self.json(200, {"ok": True})
            m = re.fullmatch(r"/(partes|render|estado|resultado|trabalho)/([0-9a-f]{32})(?:/(\d{1,3}))?", self.path)
            if not m:
                raise Recusa(404, "não encontrado")
            acao, tid, n = m.group(1), m.group(2), m.group(3)
            d = PASTA / tid
            if metodo == "PUT" and acao == "partes" and n is not None and int(n) < MAX_PARTES:
                dados = self.ler(MAX_PARTE)
                limpar()
                d.mkdir(parents=True, exist_ok=True)
                (d / f"parte-{int(n)}").write_bytes(dados)
                return self.json(200, {"ok": True})
            if metodo == "POST" and acao == "render" and n is None:
                try:
                    corpo = json.loads(self.ler(64 * 1024))
                    assert isinstance(corpo, dict)
                except (ValueError, AssertionError):
                    raise Recusa(400, "o corpo não é JSON")
                if not d.is_dir():
                    raise Recusa(409, "faltam partes do projeto")
                with TRAVA:
                    if ESTADOS.get(tid, {}).get("estado") == "rodando":
                        raise Recusa(409, "este trabalho já está rodando")
                preparado = preparar(d, corpo)
                with TRAVA:
                    ESTADOS[tid] = {"estado": "rodando", "em": time.time()}
                threading.Thread(target=por_tras, args=(tid, d, preparado), daemon=True).start()
                return self.json(202, {"estado": "rodando"})
            if metodo == "GET" and acao == "estado" and n is None:
                with TRAVA:
                    e = dict(ESTADOS.get(tid) or {})
                if not e:
                    raise Recusa(404, "trabalho desconhecido")
                e.pop("em", None)
                return self.json(200, e)
            if metodo == "GET" and acao == "resultado" and n is not None:
                saida = next(iter(d.glob("saida.*")), None) if d.is_dir() else None
                if not saida:
                    raise Recusa(404, "sem resultado")
                with open(saida, "rb") as f:
                    f.seek(int(n) * PARTE)
                    pedaco = f.read(PARTE)
                if not pedaco:
                    raise Recusa(404, "sem essa parte")
                return self.responder(200, pedaco, "application/octet-stream")
            if metodo == "DELETE" and acao == "trabalho" and n is None:
                with TRAVA:
                    rodando = ESTADOS.pop(tid, {}).get("estado") == "rodando"
                if not rodando:  # o que ainda roda é apagado no fim dele
                    shutil.rmtree(d, ignore_errors=True)
                return self.json(200, {"ok": True})
            raise Recusa(404, "não encontrado")
        except Recusa as e:
            if not self.leu and int(self.headers.get("content-length") or 0):
                self.close_connection = True  # o corpo que ninguém leu viraria o próximo pedido da mesma conexão
            self.json(e.codigo, {"erro": e.erro, "log": e.log})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:  # noqa: BLE001
            self.json(500, {"erro": f"{type(e).__name__}: {str(e)[:200]}"})

    def do_GET(self):
        self.tratar("GET")

    def do_PUT(self):
        self.tratar("PUT")

    def do_POST(self):
        self.tratar("POST")

    def do_DELETE(self):
        self.tratar("DELETE")

    def log_message(self, fmt, *args):
        if self.path != "/ping" and not self.path.startswith("/estado/"):
            print(f"{fmt % args}", flush=True)


def abrir_zip(dados, proj: Path):
    shutil.rmtree(proj, ignore_errors=True)
    proj.mkdir(parents=True)
    try:
        with zipfile.ZipFile(io.BytesIO(dados)) as z:
            if any(n.startswith("/") or ".." in Path(n).parts for n in z.namelist()):
                raise Recusa(400, "caminho inválido no zip")
            z.extractall(proj)
    except zipfile.BadZipFile:
        raise Recusa(400, "o projeto não é um zip")
    if not (proj / "index.html").exists():
        raise Recusa(400, "o zip não tem index.html na raiz")


def projeto_do_trecho(url, sha):
    """O projeto aberto, por sha: baixado uma vez por placa. Os mais velhos que VALIDADE_S saem."""
    if not re.fullmatch(r"[0-9a-f]{64}", str(sha or "")):
        raise Recusa(400, "sha256 inválido")
    proj = PASTA / f"projeto-{sha}"
    if (proj / ".pronto").exists():
        os.utime(proj / ".pronto")
        return proj
    for p in PASTA.glob("projeto-*"):
        try:
            if time.time() - (p / ".pronto").stat().st_mtime > VALIDADE_S:
                shutil.rmtree(p, ignore_errors=True)
        except OSError:
            shutil.rmtree(p, ignore_errors=True)
    try:
        with urllib.request.urlopen(url, timeout=300) as r:
            dados = r.read()
    except OSError as e:
        raise Recusa(502, f"não baixou o projeto: {type(e).__name__} {str(e)[:150]}")
    if hashlib.sha256(dados).hexdigest() != sha:
        raise Recusa(409, "a soma do projeto não bate")
    novo = PASTA / f".abrindo-{os.getpid()}-{threading.get_ident()}-{time.time_ns()}"
    abrir_zip(dados, novo)
    (novo / ".pronto").write_text("ok")
    try:
        novo.rename(proj)  # de uma vez: outro trabalho na mesma pasta nunca vê o projeto pela metade
    except OSError:
        shutil.rmtree(novo, ignore_errors=True)
        if not (proj / ".pronto").exists():
            raise
    return proj


def trecho(entrada):
    """Um trabalho da fila: um trecho do vídeo, do projeto baixado ao vídeo enviado."""
    exe = os.environ.get("GARYBOT_HYPERFRAMES") or shutil.which("hyperframes")
    if not exe:
        raise Recusa(503, "o HyperFrames não está nesta imagem")
    if not str(entrada.get("projeto") or "").startswith("https://") or not str(entrada.get("saida") or "").startswith("https://"):
        if not os.environ.get("RENDER_GPU_TESTE"):
            raise Recusa(400, "projeto e saida precisam ser URLs https")
    fmt, args = argumentos(entrada.get("pedido") or {})
    PASTA.mkdir(parents=True, exist_ok=True)
    proj = projeto_do_trecho(entrada["projeto"], entrada.get("sha256"))
    d = Path(tempfile.mkdtemp(dir=PASTA, prefix="trecho-"))
    try:
        r = renderizar(d, exe, proj, fmt, args)
        video = (d / f"saida.{fmt}").read_bytes()
        req = urllib.request.Request(entrada["saida"], data=video, method="PUT", headers={"content-type": "application/octet-stream"})
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                resp.read()
        except OSError as e:
            raise Recusa(502, f"não subiu o vídeo: {type(e).__name__} {str(e)[:150]}")
        return {k: r[k] for k in ("segundos", "bytes", "sha256", "gpu")}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def na_fila(job):
    entrada = job.get("input") or {}
    try:
        r = trecho(entrada)
    except Recusa as e:
        r = {"codigo": e.codigo, "erro": e.erro, "log": e.log[-1500:]}
    except Exception as e:  # noqa: BLE001
        r = {"codigo": 500, "erro": f"{type(e).__name__}: {str(e)[:200]}", "log": ""}
    p = entrada.get("pedido") or {}
    print(f"trecho {p.get('start')}-{p.get('end')}: " + (f"{r['segundos']} s" if "segundos" in r else f"{r['codigo']} {r['erro']}"), flush=True)
    return r


if __name__ == "__main__" and os.environ.get("RENDER_GPU_MODO") == "fila":
    import runpod  # só na imagem; o serviço de pedidos (load balancing) não usa

    PASTA.mkdir(parents=True, exist_ok=True)
    print("render-gpu no modo fila", flush=True)
    runpod.serverless.start({"handler": na_fila})
elif __name__ == "__main__":
    porta = int(os.environ.get("PORT", "80"))
    PASTA.mkdir(parents=True, exist_ok=True)
    servidor = ThreadingHTTPServer(("0.0.0.0", porta), Pedido)  # abre a porta antes de dizer que está nela
    print(f"render-gpu na porta {porta}", flush=True)
    servidor.serve_forever()
