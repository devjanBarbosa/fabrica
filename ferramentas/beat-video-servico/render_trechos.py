"""Os trechos em paralelo (04/12, Derick: "faz a parada com trechos em paralelo"; "eu quero o máximo de velocidade").

O turbo divide o render em trechos de cerca de RENDER_TRECHOS_S (padrão 15 s, no máximo RENDER_TRECHOS_MAX trechos), manda cada um a uma
placa do serviço por fila do RunPod (render-gpu/render_gpu.py com RENDER_GPU_MODO=fila) e junta os vídeos. O projeto sobe uma vez só ao
armazenamento (o bucket do Railway, S3); as placas baixam o projeto e sobem o trecho por URLs assinadas, sem chave nenhuma.

Liga com RENDER_FILA_URL (https://api.runpod.ai/v2/<id>), a chave do RunPod (RENDER_FILA_CHAVE ou, sem ela, a RENDER_GPU_CHAVE) e o
armazenamento (RENDER_S3_ENDPOINT, RENDER_S3_BUCKET, RENDER_S3_ID, RENDER_S3_SEGREDO; RENDER_S3_REGIAO, padrão auto). Só mp4.
Em qualquer problema levanta SemGpu: o turbo tenta a placa única (render_gpu_cliente.py) e, por fim, renderiza ele mesmo. Depois de uma
falha, os renders pulam os trechos por RENDER_GPU_PAUSA_S.

A prova no Mac (04/12, 30 s em 3 trechos de 10 s): os mesmos 900 quadros do render inteiro, a imagem igual nas emendas e o som sem estalo.
O vídeo dos trechos é emendado como está; o som de cada trecho é decodificado, acertado ao tamanho exato do trecho e codificado uma vez só.
"""
import datetime
import hashlib
import hmac
import json
import math
import os
import re
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from fractions import Fraction
from pathlib import Path

from render_gpu_cliente import SemGpu, duracao

PAUSA = {"ate": 0.0, "motivo": ""}
FIM = {"COMPLETED"}
FALHA = {"FAILED", "CANCELLED", "TIMED_OUT"}


def env(nome, padrao=""):
    return os.environ.get(nome) or padrao


def chave_fila():
    return env("RENDER_FILA_CHAVE") or env("RENDER_GPU_CHAVE")


def ligado():
    url = env("RENDER_FILA_URL")
    s3 = all(env(k) for k in ("RENDER_S3_ENDPOINT", "RENDER_S3_BUCKET", "RENDER_S3_ID", "RENDER_S3_SEGREDO"))
    return bool(url.startswith(("https://", "http://127.0.0.1:")) and chave_fila() and s3)


# ---------- o armazenamento: URLs assinadas do S3 (AWS SigV4 na própria URL), sem biblioteca ----------
def assinar(metodo, chave, validade, agora=None, endpoint=None, bucket=None, id_=None, segredo=None, regiao=None):
    """A URL assinada para metodo na chave do bucket. Endereço virtual (bucket.host), como o do Railway; com o endpoint local dos testes,
    o caminho (host/bucket/chave)."""
    endpoint = (endpoint or env("RENDER_S3_ENDPOINT")).rstrip("/")
    bucket, id_, segredo = bucket or env("RENDER_S3_BUCKET"), id_ or env("RENDER_S3_ID"), segredo or env("RENDER_S3_SEGREDO")
    regiao = regiao or env("RENDER_S3_REGIAO", "auto")
    u = urllib.parse.urlsplit(endpoint)
    caminho_bucket = u.hostname in ("127.0.0.1", "localhost") or env("RENDER_S3_ESTILO") == "path"
    host = u.netloc if caminho_bucket else f"{bucket}.{u.netloc}"
    caminho = "/" + urllib.parse.quote((f"{bucket}/" if caminho_bucket else "") + chave, safe="/-_.~")
    agora = agora or datetime.datetime.now(datetime.timezone.utc)
    data, quando = agora.strftime("%Y%m%d"), agora.strftime("%Y%m%dT%H%M%SZ")
    escopo = f"{data}/{regiao}/s3/aws4_request"
    q = {"X-Amz-Algorithm": "AWS4-HMAC-SHA256", "X-Amz-Credential": f"{id_}/{escopo}", "X-Amz-Date": quando,
         "X-Amz-Expires": str(int(validade)), "X-Amz-SignedHeaders": "host"}
    consulta = "&".join(f"{urllib.parse.quote(k, safe='-_.~')}={urllib.parse.quote(v, safe='-_.~')}" for k, v in sorted(q.items()))
    canonico = f"{metodo}\n{caminho}\n{consulta}\nhost:{host}\n\nhost\nUNSIGNED-PAYLOAD"
    texto = f"AWS4-HMAC-SHA256\n{quando}\n{escopo}\n{hashlib.sha256(canonico.encode()).hexdigest()}"
    k = ("AWS4" + segredo).encode()
    for parte in (data, regiao, "s3", "aws4_request"):
        k = hmac.new(k, parte.encode(), hashlib.sha256).digest()
    assinatura = hmac.new(k, texto.encode(), hashlib.sha256).hexdigest()
    return f"{u.scheme}://{host}{caminho}?{consulta}&X-Amz-Signature={assinatura}"


def no_bucket(metodo, chave, corpo=None, tempo=300):
    req = urllib.request.Request(assinar(metodo, chave, 3600), data=corpo, method=metodo,
                                 headers={"content-type": "application/octet-stream"} if corpo is not None else {})
    with urllib.request.urlopen(req, timeout=tempo) as r:
        return r.read()


# ---------- a fila do RunPod ----------
def fila(metodo, caminho, corpo=None, tempo=30):
    req = urllib.request.Request(env("RENDER_FILA_URL").rstrip("/") + caminho, data=json.dumps(corpo).encode() if corpo is not None else None,
                                 method=metodo, headers={"authorization": f"Bearer {chave_fila()}", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=tempo) as r:
        return json.loads(r.read() or b"{}")


def sem_chave(texto):
    for k in (chave_fila(), env("RENDER_S3_SEGREDO")):
        if k:
            texto = texto.replace(k, "***")
    return texto[:700]


# ---------- a divisão ----------
def fps_do(pedido, html):
    bruto = pedido.get("fps")
    if bruto is None:
        m = re.search(r"<[^>]*data-composition-id[^>]*>", html)
        d = re.search(r"data-fps\s*=\s*[\"']([0-9./]+)", m.group(0)) if m else None
        bruto = d.group(1) if d else 30
    try:
        f = Fraction(str(bruto))
        return f if 1 <= f <= 240 else Fraction(30)
    except (ValueError, ZeroDivisionError):
        return Fraction(30)


def dividir(inicio, total, fps):
    """Os trechos [(início, fim)] de `total` segundos a partir de `inicio`, com as emendas em quadros inteiros e tamanhos parecidos."""
    quadros = max(1, round(Fraction(str(total)) * fps))
    alvo = max(1, round(Fraction(env("RENDER_TRECHOS_S", "15")) * fps))
    n = min(max(1, math.ceil(quadros / alvo)), max(1, int(env("RENDER_TRECHOS_MAX", "16"))))
    por = math.ceil(quadros / n)
    marcas = [min(quadros, k * por) for k in range(n + 1)]
    ini = Fraction(str(inicio))
    return [(float(ini + Fraction(a) / fps), float(ini + Fraction(b) / fps)) for a, b in zip(marcas, marcas[1:]) if b > a]


# ---------- a junção ----------
def tem_som(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True, timeout=60)
    return bool(r.stdout.strip())


def juntar(arquivos, duracoes, saida):
    """O vídeo emendado como está; o som de cada trecho acertado ao tamanho do trecho e codificado uma vez só."""
    lista = saida.parent / "lista.txt"
    lista.write_text("".join(f"file '{a.name}'\n" for a in arquivos))
    com_som = [tem_som(a) for a in arquivos]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista)]
    if any(com_som):
        filtros = []
        for i, (a, d, s) in enumerate(zip(arquivos, duracoes, com_som)):
            if s:
                cmd += ["-i", str(a)]
                entrada = f"[{sum(com_som[:i]) + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            else:
                entrada = "anullsrc=r=48000:cl=stereo,"
            filtros.append(f"{entrada}atrim=duration={d:.6f},apad=whole_dur={d:.6f}[a{i}]")
        filtros.append("".join(f"[a{i}]" for i in range(len(arquivos))) + f"concat=n={len(arquivos)}:v=0:a=1[a]")
        cmd += ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-map", "0:v", "-c:v", "copy"]
    r = subprocess.run([*cmd, "-movflags", "+faststart", str(saida)], capture_output=True, text=True, timeout=600)
    if r.returncode != 0 or not saida.exists():
        raise SemGpu(f"os trechos não juntaram: {r.stderr[-300:]}", falhou=True)


# ---------- o render ----------
def renderizar(dados, pedido, html):
    """Devolve (vídeo, segundos, trechos). Levanta SemGpu com o motivo; depois de uma falha, a pausa."""
    falta = PAUSA["ate"] - time.time()
    if falta > 0:
        raise SemGpu(f"trechos em pausa por mais {falta:.0f} s, depois de: {PAUSA['motivo'][:200]}")
    try:
        r = em_trechos(dados, pedido, html)
    except SemGpu as e:
        if e.falhou:
            PAUSA.update(ate=time.time() + float(env("RENDER_GPU_PAUSA_S", "600")), motivo=str(e))
        raise
    PAUSA.update(ate=0.0, motivo="")
    return r


def em_trechos(dados, pedido, html):
    t0 = time.time()
    if str(pedido.get("format") or "mp4") != "mp4":
        raise SemGpu("os trechos são só para mp4")
    total = duracao(html, pedido)
    if not total or total > float(env("RENDER_GPU_MAX_S", "1800")):
        raise SemGpu("duração desconhecida" if not total else f"{total:.0f} s de vídeo passam do máximo")
    fps = fps_do(pedido, html)
    partes = dividir(float(pedido.get("start") or 0), total, fps)
    tid = uuid.uuid4().hex
    chaves = [f"render/{tid}/projeto.zip"] + [f"render/{tid}/t{i}.mp4" for i in range(len(partes))]
    sha = hashlib.sha256(dados).hexdigest()
    limite = int(env("RENDER_GPU_LIMITE_S", "1800"))
    validade = limite + 3600
    trabalhos = {}  # índice → {"id", "tentativas", "estado"}
    try:
        try:
            no_bucket("PUT", chaves[0], dados)
        except (urllib.error.URLError, OSError) as e:
            raise SemGpu(f"o projeto não subiu ao armazenamento: {sem_chave(str(e))[:200]}", falhou=True)
        url_projeto = assinar("GET", chaves[0], validade)

        def mandar(i):
            s, e = partes[i]
            entrada = {"projeto": url_projeto, "sha256": sha, "saida": assinar("PUT", chaves[i + 1], validade),
                       "pedido": {**{k: pedido[k] for k in ("quality",) if pedido.get(k)}, "fps": str(fps), "format": "mp4",
                                  "start": round(s, 6), "end": round(e, 6)}}
            try:
                r = fila("POST", "/run", {"input": entrada, "policy": {"executionTimeout": limite * 1000, "ttl": validade * 1000}})
            except urllib.error.HTTPError as x:
                raise SemGpu(f"a fila recusou o trecho ({x.code})", falhou=True)
            except (urllib.error.URLError, OSError, ValueError) as x:
                raise SemGpu(f"a fila não respondeu: {type(x).__name__}", falhou=True)
            if not r.get("id"):
                raise SemGpu("a fila não devolveu o trabalho", falhou=True)
            t = trabalhos.setdefault(i, {"tentativas": 0})
            t.update(id=r["id"], estado="IN_QUEUE", tentativas=t["tentativas"] + 1)

        for i in range(len(partes)):
            mandar(i)
        espera = float(env("RENDER_GPU_ESPERA_S", "180"))
        passo = float(env("RENDER_GPU_CONSULTA_S", "2"))
        fim, falhas, tempos = time.time() + limite + espera, 0, {}
        while any(t["estado"] not in FIM for t in trabalhos.values()):
            if time.time() > fim:
                raise SemGpu(f"os trechos passaram de {limite + espera:.0f} s", falhou=True)
            if all(t["estado"] == "IN_QUEUE" for t in trabalhos.values()) and time.time() - t0 > espera:
                raise SemGpu(f"nenhuma placa pegou os trechos em {espera:.0f} s", falhou=True)
            time.sleep(passo)
            for i, t in trabalhos.items():
                if t["estado"] in FIM:
                    continue
                try:
                    r = fila("GET", f"/status/{t['id']}")
                    falhas = 0
                except (urllib.error.URLError, OSError, ValueError):
                    falhas += 1
                    if falhas >= 10:
                        raise SemGpu("a fila parou de responder no meio do render", falhou=True)
                    continue
                t["estado"] = estado = str(r.get("status") or "")
                saida = r.get("output") if isinstance(r.get("output"), dict) else {}
                if estado in FIM and saida.get("sha256"):
                    tempos[i] = saida
                    continue
                if estado in FIM or estado in FALHA:
                    codigo = saida.get("codigo")
                    motivo = f"{codigo or estado} {saida.get('erro') or r.get('error') or ''}"
                    log = " ".join(str(saida.get("log") or "").split())[-400:]
                    motivo = sem_chave(f"trecho {i + 1}/{len(partes)}: {motivo}" + (f" | {log}" if log else ""))
                    if codigo == 400 or t["tentativas"] >= 2:  # 400: o projeto é que não serve; o resto tenta de novo uma vez
                        raise SemGpu(motivo, falhou=codigo != 400)
                    print(f"de novo, {motivo}", flush=True)
                    mandar(i)
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            arquivos = [d / f"t{i}.mp4" for i in range(len(partes))]
            erros = []

            def baixar(i):
                try:
                    arquivos[i].write_bytes(no_bucket("GET", chaves[i + 1]))
                    if hashlib.sha256(arquivos[i].read_bytes()).hexdigest() != tempos[i]["sha256"]:
                        erros.append(f"o trecho {i + 1} chegou diferente")
                except (urllib.error.URLError, OSError) as e:
                    erros.append(f"o trecho {i + 1} não baixou: {type(e).__name__}")

            linhas = [threading.Thread(target=baixar, args=(i,)) for i in range(len(partes))]
            for x in linhas:
                x.start()
            for x in linhas:
                x.join()
            if erros:
                raise SemGpu(erros[0], falhou=True)
            saida = d / "junto.mp4"
            juntar(arquivos, [e - s for s, e in partes], saida)
            video = saida.read_bytes()
        mais_lento = max(float(t.get("segundos") or 0) for t in tempos.values())
        print(f"{len(partes)} trechos; o mais lento renderizou em {mais_lento:.1f} s", flush=True)
        return video, round(time.time() - t0, 1), len(partes)
    finally:
        for t in trabalhos.values():
            if t.get("estado") not in FIM and t.get("estado") not in FALHA:
                try:
                    fila("POST", f"/cancel/{t['id']}", {}, tempo=10)
                except Exception:  # noqa: BLE001 (o trabalho cancelado ou não acaba sozinho no limite)
                    pass
        apagar(chaves)
        # A placa cancelada no meio ainda pode subir o trecho depois do apagar: uma segunda limpeza, mais tarde.
        x = threading.Timer(float(env("RENDER_TRECHOS_FAXINA_S", "300")), apagar, args=(chaves,))
        x.daemon = True
        x.start()


def apagar(chaves):
    for k in chaves:
        try:
            no_bucket("DELETE", k, tempo=20)
        except Exception:  # noqa: BLE001 (o que sobrar no armazenamento não atrapalha; só ocupa)
            pass
