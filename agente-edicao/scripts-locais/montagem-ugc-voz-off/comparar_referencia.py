"""Folha 'referência × nossa': 6 momentos, referência em cima, nossa embaixo.
Uso: python comparar_referencia.py <nossa.mp4> <saida.jpg> <rótulo>"""
import subprocess, io, sys
from PIL import Image, ImageDraw, ImageFont
R = "../../research/swipe-file/"
NU = R + "nuubu.com/videos/194173656.mp4"; RO = R + "rootofnature.com/videos/224995904.mp4"
NOSSA, OUT, ROT = sys.argv[1], sys.argv[2], sys.argv[3]
M = [("Gancho", NU, 1.5, 1.5),
     ("Sintoma / estágio", NU, 9.5, 12.8),
     ("Pé marcado", RO, 4.0, 35.0),
     ("Macro 3D", RO, 17.0, 21.5),
     ("Oferta e garantia", RO, 105.0, 82.5),
     ("Fecho / CTA", NU, 76.0, 87.5)]
w, h = 300, 533
F = ImageFont.truetype("fontes/Ubuntu-B.ttf", 22); F2 = ImageFont.truetype("fontes/Ubuntu-B.ttf", 15)
s = Image.new("RGB", (w * len(M), h * 2 + 90), "white"); d = ImageDraw.Draw(s)
def q(f, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB").resize((w, h))
for k, (nome, ref, tr, tn) in enumerate(M):
    s.paste(q(ref, tr), (k * w, 40)); s.paste(q(NOSSA, tn), (k * w, 40 + h + 50))
    d.text((k * w + 8, 8), nome, font=F, fill="black")
    d.text((k * w + 8, 40 + h + 12), ("Nuubu" if ref == NU else "Root") + f" (cima) / {ROT} (baixo)", font=F2, fill=(90, 90, 90))
s.save(OUT, quality=88)
