"""Gera o lip-sync de cada trecho da personagem com o OmniHuman 2.0 (KieAI).

Uso: python3 lipsync_trechos.py <pasta-do-criativo> [T1,T2,...] [--paralelos 3] [--jobs <arquivo>]

Para cada trecho do planos.json (campos inicio_s, fim_s, imagem_url, expressao).
O prompt vem de "lipsync_prompt" no planos.json (com {expressao}); sem ele, usa o da enfermeira.
Para diálogo, aponte "narracao" para uma faixa só com a voz de quem aparece (as falas off em silêncio).
1. corta o áudio da narração no tempo do trecho (mínimo de 4,2 s: completa com silêncio no fim);
2. sobe o áudio no KieAI (file-stream-upload) e pega o link;
3. roda o omnihuman-2-0 com a imagem do trecho e o áudio, sem marca d'água;
4. baixa em trechos-videos/T##.mp4 e grava o resultado em trechos-videos/T##.json.
Pula trechos que já têm vídeo. Imprime o gasto de créditos do KieAI.
"""
import json
import subprocess
import sys
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "legado"))
from kie import _load_key, _req, download, run_task  # noqa: E402

MIN_S = 4.2
UPLOAD = "https://kieai.redpandaai.co/api/file-stream-upload"

args = sys.argv[1:]
par = 3
if "--paralelos" in args:
    i = args.index("--paralelos")
    par = int(args[i + 1])
    del args[i:i + 2]
jobs = None
if "--jobs" in args:
    i = args.index("--jobs")
    jobs = args[i + 1]
    del args[i:i + 2]
pasta = Path(args[0]).resolve()
so = set(args[1].split(",")) if len(args) > 1 else None
p = json.loads((pasta / "planos.json").read_text())
narr = pasta / p["narracao"]
out = pasta / "trechos-videos"
(out / "audios").mkdir(parents=True, exist_ok=True)


def sobe(arquivo, tipo="audio/mpeg", pasta_kie="agente-edicao/audios"):
    # Nome único por upload: com o nome simples (T01.mp3), dois criativos rodando juntos sobrescreviam o
    # áudio um do outro no mesmo link e o lip-sync saía com a fala errada (batch 2, 14/11/2026).
    nome_kie = f"{pasta.name}-{uuid.uuid4().hex[:8]}-{arquivo.name}"
    limite = "----agente" + uuid.uuid4().hex
    corpo = b"".join([
        f"--{limite}\r\nContent-Disposition: form-data; name=\"uploadPath\"\r\n\r\n{pasta_kie}\r\n".encode(),
        f"--{limite}\r\nContent-Disposition: form-data; name=\"fileName\"\r\n\r\n{nome_kie}\r\n".encode(),
        f"--{limite}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{nome_kie}\"\r\n"
        f"Content-Type: {tipo}\r\n\r\n".encode(), arquivo.read_bytes(), f"\r\n--{limite}--\r\n".encode()])
    req = urllib.request.Request(UPLOAD, data=corpo, method="POST", headers={
        "Authorization": f"Bearer {_load_key()}", "Content-Type": f"multipart/form-data; boundary={limite}"})
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.loads(r.read())
    url = (d.get("data") or {}).get("downloadUrl")
    if not url:
        raise RuntimeError(f"upload falhou: {d}")
    return url


def um(t):
    nome = f"T{int(t['id'][1:]):02d}"
    alvo = out / f"{nome}.mp4"
    if alvo.exists():
        return f"{nome}: já existe"
    if not t.get("imagem_url") and t.get("imagem"):
        img = pasta / t["imagem"]
        t["imagem_url"] = sobe(img, "image/png" if img.suffix == ".png" else "image/jpeg", "agente-edicao/imagens")
    if not t.get("imagem_url"):
        return f"{nome}: SEM imagem_url"
    ini, fim = t["inicio_s"], t["fim_s"]
    aud = out / "audios" / f"{nome}.mp3"
    pad = max(0.0, MIN_S - (fim - ini))
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{ini:.3f}", "-to", f"{fim:.3f}",
                    "-i", str(narr), "-af", f"apad=pad_dur={pad:.3f}", "-b:a", "192k", str(aud)], check=True)
    try:
        aurl = sobe(aud)
        modelo = p.get("lipsync_prompt", "A nurse speaks directly to the camera in a TikTok-style talking-head video, "
                       "static camera, natural lip-sync, {expressao}, keeps holding the objects in her hands, "
                       "subtle natural head and body movement.")
        prompt = modelo.format(expressao=t.get("expressao", "natural expression"))[:300]
        r = run_task("omnihuman-2-0", {"image_urls": [t["imagem_url"]], "audio_url": aurl, "prompt": prompt,
                                       "enable_watermark": False}, poll=8, timeout=2400, jobs=jobs, nome=f"{nome}.mp4")
        (out / f"{nome}.json").write_text(json.dumps(r, indent=2, ensure_ascii=False))
        download(r["result"]["resultUrls"][0], alvo)
        dv = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                   str(alvo)], capture_output=True, text=True).stdout)
        da = max(fim - ini, MIN_S)
        if not (da - 0.1 <= dv <= da + 1.2):  # vídeo com duração de outro áudio = fala trocada
            alvo.rename(alvo.with_suffix(".ERRADO.mp4"))
            return f"{nome}: FALHOU duração {dv:.2f} s para áudio de {da:.2f} s (áudio trocado?)"
        return f"{nome}: ok ({fim - ini:.1f} s)"
    except Exception as e:  # noqa: BLE001
        return f"{nome}: FALHOU {e}"


trechos = [t for t in p["trechos"] if not so or t["id"] in so]
antes = _req("GET", "/chat/credit")["data"]
with ThreadPoolExecutor(par) as ex:
    for msg in ex.map(um, trechos):
        print(msg, flush=True)
depois = _req("GET", "/chat/credit")["data"]
seg = sum(t["fim_s"] - t["inicio_s"] for t in trechos)
print(f"créditos KieAI: {antes} -> {depois} (gasto {antes - depois:.1f} para {seg:.1f} s)")
