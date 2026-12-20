"""Junta imagens lado a lado num JPG para revisão.
Uso: python prancha_jpg.py <saida.jpg> <img1> <img2> ...  (vídeos: pega o quadro do meio)"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

saida, arqs = sys.argv[1], sys.argv[2:]
tiles = []
for a in arqs:
    p = Path(a)
    if p.suffix.lower() in (".mp4", ".mov"):
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a],
                                 capture_output=True, text=True).stdout)
        t = Path(tempfile.mkstemp(suffix=".jpg")[1])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d / 2:.2f}", "-i", a, "-frames:v", "1", str(t)])
        im = Image.open(t).convert("RGB")
        t.unlink()
    else:
        im = Image.open(a).convert("RGB")
    tiles.append(im.resize((360, 640)))
out = Image.new("RGB", (360 * len(tiles), 640))
for k, im in enumerate(tiles):
    out.paste(im, (360 * k, 0))
out.save(saida, quality=85)
