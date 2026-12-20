"""O turbo manda o render ao serviço com GPU do RunPod (render-gpu/render_gpu.py) e, em qualquer problema, renderiza ele mesmo.

Liga quando RENDER_GPU_URL e RENDER_GPU_CHAVE existem no ambiente do serviço: só no turbo, que é de uma conta só (src/turbo.ts). Sem elas,
nada daqui roda. Derick, 01/12: "Vai direto pra GPU". O que não vai: vídeo acima de RENDER_GPU_MAX_S (padrão 1800 s) ou sem duração conhecida.
04/12 (o anúncio 06, 1min58, cortado aos 5 min na placa e feito em 28 min no turbo): o serviço da GPU responde ao pedido na hora e
renderiza por trás; o turbo pergunta o estado a cada RENDER_GPU_CONSULTA_S até RENDER_GPU_LIMITE_S. Com o serviço antigo, que devolve o
resultado no próprio pedido, segue como antes.
Depois de uma falha, os renders vão direto ao turbo por RENDER_GPU_PAUSA_S (padrão 600 s): sem isso, cada um pagaria a espera e a tentativa de
novo (01/12, uma 4090 que falhava em 5 s: 185 s no primeiro render). O motivo, com o fim do registro do HyperFrames, sai no registro do turbo.
"""
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
import uuid

PARTE = 20 * 1024 * 1024
MAX_PARTES = 20


PAUSA = {"ate": 0.0, "motivo": ""}


class SemGpu(Exception):
    """Não deu na GPU: quem chamou renderiza no próprio serviço. falhou: a GPU foi tentada e não fez (abre a pausa)."""

    def __init__(self, motivo, falhou=False):
        super().__init__(motivo)
        self.falhou = falhou


def motivo_do_erro(e):
    """O código, o erro e o fim do registro do HyperFrames, numa linha só, sem a chave."""
    try:
        d = json.loads(e.read().decode("utf-8", "replace"))
        texto = f"{e.code} {d.get('erro') or ''}"
        log = str(d.get("log") or "")[-500:]
    except (ValueError, AttributeError, OSError):
        texto, log = str(e.code), ""
    texto = " ".join(f"{texto} | {log}".split()) if log.strip() else texto.strip()
    chave = os.environ.get("RENDER_GPU_CHAVE") or ""
    return (texto.replace(chave, "***") if chave else texto)[:700]


def ligado():
    return bool(os.environ.get("RENDER_GPU_URL", "").startswith(("https://", "http://127.0.0.1:")) and os.environ.get("RENDER_GPU_CHAVE"))


def duracao(html, pedido):
    """Os segundos que serão renderizados: o data-duration da raiz da composição, cortado pelo start e pelo end. None se não dá para saber."""
    m = re.search(r"<[^>]*data-composition-id[^>]*>", html)
    d = re.search(r"data-duration\s*=\s*[\"']([0-9.]+)", m.group(0)) if m else None
    try:
        total = float(d.group(1)) if d else None
        ini = float(pedido.get("start") or 0)
        fim = float(pedido["end"]) if pedido.get("end") is not None else total
        return max(0.0, (min(fim, total) if total is not None else fim) - ini) if fim is not None else None
    except (TypeError, ValueError):
        return None


def chamar(metodo, caminho, corpo=None, tempo=60, tipo="application/octet-stream"):
    url = os.environ["RENDER_GPU_URL"].rstrip("/") + caminho
    req = urllib.request.Request(url, data=corpo, method=metodo, headers={"authorization": f"Bearer {os.environ['RENDER_GPU_CHAVE']}", "content-type": tipo})
    with urllib.request.urlopen(req, timeout=tempo) as r:
        return r.read()


def acordar(prazo):
    """Espera a placa acordar (o serviço por uso desliga parado). Passou do prazo, o turbo não fica esperando."""
    fim = time.time() + prazo
    while True:
        try:
            chamar("GET", "/ping", tempo=max(1, min(20, fim - time.time())))
            return
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                raise SemGpu(f"o RunPod recusou a chave ({e.code})", falhou=True)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
            pass
        if time.time() >= fim:
            raise SemGpu(f"a placa não acordou em {prazo:.0f} s", falhou=True)
        time.sleep(min(2, max(0.1, fim - time.time())))


def esperar(tid):
    """Pergunta o estado do render até ele acabar. Erro do render vira SemGpu com o código e o registro, como antes."""
    limite = float(os.environ.get("RENDER_GPU_LIMITE_S", "1800")) + 60
    passo = float(os.environ.get("RENDER_GPU_CONSULTA_S", "2"))
    fim, falhas = time.time() + limite, 0
    while time.time() < fim:
        time.sleep(passo)
        try:
            e = json.loads(chamar("GET", f"/estado/{tid}", tempo=30))
            falhas = 0
        except urllib.error.HTTPError as x:
            if x.code == 404:  # a placa que tinha o trabalho sumiu (reiniciou ou desligou)
                raise SemGpu("a placa perdeu o trabalho no meio", falhou=True)
            falhas += 1
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, ValueError):
            falhas += 1
        else:
            if e.get("estado") == "pronto":
                return e
            if e.get("estado") == "erro":
                texto = f"{e.get('codigo')} {e.get('erro') or ''}"
                log = " ".join(str(e.get("log") or "")[-500:].split())
                chave = os.environ.get("RENDER_GPU_CHAVE") or ""
                texto = f"{texto} | {log}" if log else texto
                raise SemGpu((texto.replace(chave, "***") if chave else texto)[:700], falhou=e.get("codigo") != 400)
        if falhas >= 10:
            raise SemGpu("a placa parou de responder no meio do render", falhou=True)
    raise SemGpu(f"o render passou de {limite:.0f} s na placa", falhou=True)


def renderizar(dados, pedido, html):
    """Devolve (vídeo, segundos do render). Levanta SemGpu com o motivo; depois de uma falha, a pausa."""
    falta = PAUSA["ate"] - time.time()
    if falta > 0:
        raise SemGpu(f"em pausa por mais {falta:.0f} s, depois de: {PAUSA['motivo'][:200]}")
    try:
        r = na_gpu(dados, pedido, html)
    except SemGpu as e:
        if e.falhou:
            PAUSA.update(ate=time.time() + float(os.environ.get("RENDER_GPU_PAUSA_S", "600")), motivo=str(e))
        raise
    PAUSA.update(ate=0.0, motivo="")
    return r


def na_gpu(dados, pedido, html):
    maximo = float(os.environ.get("RENDER_GPU_MAX_S", "1800"))
    d = duracao(html, pedido)
    if d is None or d > maximo:
        raise SemGpu("duração desconhecida" if d is None else f"{d:.0f} s de vídeo passam de {maximo:.0f} s")
    partes = [dados[i:i + PARTE] for i in range(0, len(dados), PARTE)]
    if len(partes) > MAX_PARTES:
        raise SemGpu("o projeto passa do tamanho")
    acordar(float(os.environ.get("RENDER_GPU_ESPERA_S", "180")))
    motivo, codigo = "", None
    for tentativa in (1, 2):  # a segunda é para quando as partes caíram em placas diferentes (409)
        tid = uuid.uuid4().hex
        try:
            for n, p in enumerate(partes):
                chamar("PUT", f"/partes/{tid}/{n}", p, tempo=120)
            r = json.loads(chamar("POST", f"/render/{tid}", json.dumps({"partes": len(partes), "sha256": hashlib.sha256(dados).hexdigest(), "pedido": pedido}).encode(),
                                  tempo=330, tipo="application/json"))
            if r.get("estado") == "rodando":
                r = esperar(tid)
            video = b"".join(chamar("GET", f"/resultado/{tid}/{n}", tempo=120) for n in range(int(r["partes"])))
            if hashlib.sha256(video).hexdigest() != r["sha256"]:
                raise SemGpu("o vídeo chegou diferente", falhou=True)
            return video, float(r["segundos"])
        except urllib.error.HTTPError as e:
            motivo, codigo = motivo_do_erro(e), e.code
            if e.code != 409:
                break
        except SemGpu:
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError, ValueError, KeyError, TypeError) as e:
            motivo, codigo = f"{type(e).__name__}: {str(e)[:120]}", None
            break
        finally:
            try:
                chamar("DELETE", f"/trabalho/{tid}", tempo=10)
            except Exception:  # noqa: BLE001 (o serviço apaga sozinho o que sobra)
                pass
    raise SemGpu(motivo or "o serviço com GPU não fez", falhou=codigo != 400)  # 400: o projeto é que não serve; a placa está boa
