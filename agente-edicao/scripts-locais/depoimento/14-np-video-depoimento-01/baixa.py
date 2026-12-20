"""baixa.py <pasta> nome=url ... : baixa (2 por vez, com nova tentativa). Imagem vira JPG 1080 de largura; vídeo vira mp4 leve (crf 20, sem áudio)."""
import sys, subprocess, urllib.request, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
pasta = Path(sys.argv[1]); pasta.mkdir(parents=True, exist_ok=True)
def um(arg):
    nome, url = arg.split("=", 1)
    ext = url.rsplit(".", 1)[-1].split("?")[0]
    tmp = pasta / f"{nome}.part.{ext}"
    for k in range(5):
        try:
            tmp.write_bytes(urllib.request.urlopen(url, timeout=300).read()); break
        except Exception as e:
            time.sleep(3)
    if ext in ("png", "jpg", "jpeg", "webp"):
        out = pasta / f"{nome}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-vf", "scale=1080:-2", "-q:v", "2", str(out)], check=True)
    else:
        out = pasta / f"{nome}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-an", "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p", str(out)], check=True)
    tmp.unlink()
    return out.name
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(um, sys.argv[2:]): print(r, flush=True)
