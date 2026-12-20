"""Um quadro do meio de cada plano do vídeo final, em pranchas de 10 (scratchpad).
Uso: python conferir_planos.py <video.mp4> <pasta_saida>"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

video, out = sys.argv[1], Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
pl = json.loads(Path("planos.json").read_text())["planos"]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                           capture_output=True, text=True).stdout)
tiles = []
for i, p in enumerate(pl):
    a = p["inicio_s"]
    b = pl[i + 1]["inicio_s"] if i + 1 < len(pl) else dur
    t = a + (b - a) * 0.6
    f = out / f"q{p['id']:02d}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1",
                    "-vf", "scale=324:576", str(f)])
    im = Image.open(f).convert("RGB")
    ImageDraw.Draw(im).text((6, 6), f"{p['id']} @{t:.1f}", fill=(255, 0, 0))
    tiles.append(im)
    f.unlink()
for k in range(0, len(tiles), 10):
    g = tiles[k:k + 10]
    s = Image.new("RGB", (324 * 5, 576 * 2))
    for j, im in enumerate(g):
        s.paste(im, (324 * (j % 5), 576 * (j // 5)))
    s.save(out / f"prancha-{k // 10 + 1}.jpg", quality=80)
print("ok")
