"""Aplica os rótulos STAGE (Arial Bold, cor de caneta) no clipe do pé do gancho, seguindo o
deslocamento do pé quadro a quadro (correlação de fase no OpenCV).

Uso (dentro da pasta do criativo):
  python scripts-locais/rotular_pe.py planos-videos/plano-01.mp4 planos-videos/plano-01-rotulos.mp4
  python scripts-locais/rotular_pe.py planos-videos/plano-01.mp4 planos-videos/plano-17-rotulos.mp4 --stage4 3.0
  python scripts-locais/rotular_pe.py <imagem.jpg> <saida.png>      (imagem parada, sem rastreio)

Posições medidas no frame do gancho (720x1280), multiplicadas por 1,5 para 1080x1920.
"""
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ARIAL = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
S = 1.5
# (texto, x esquerda, y centro) no frame 720x1280
ROTULOS = [("STAGE 3", 483, 561), ("STAGE 2", 441, 686), ("STAGE 1", 405, 801)]
ROT4 = ("STAGE 4", 176, 418)  # à esquerda do começo da 4ª linha (a mão ocupa a direita)
args = sys.argv[1:]
stage4 = None
if "--stage4" in args:
    i = args.index("--stage4")
    stage4 = float(args[i + 1])
    del args[i:i + 2]
ent, sai = args


def fonte(px_maiuscula):
    f = ImageFont.truetype(ARIAL, 100)
    b = f.getbbox("H")
    return ImageFont.truetype(ARIAL, round(100 * px_maiuscula / (b[3] - b[1])))


F = fonte(26 * S)


def desenha(img, M, com4):
    d = ImageDraw.Draw(img)
    lista = ROTULOS + ([ROT4] if com4 else [])
    for txt, x, y in lista:
        X, Y = M @ np.array([x * S, y * S, 1.0])
        bb = F.getbbox(txt)
        d.text((X - bb[0], Y - (bb[1] + bb[3]) / 2), txt, font=F, fill=(28, 28, 32))
    return img


if ent.lower().endswith((".jpg", ".png")):
    im = Image.open(ent).convert("RGB").resize((1080, 1920), Image.LANCZOS)
    desenha(im, np.array([[1.0, 0, 0], [0, 1.0, 0]]), stage4 is not None).save(sai)
    sys.exit()

cap = cv2.VideoCapture(ent)
fps = cap.get(cv2.CAP_PROP_FPS)
W, H = 1080, 1920
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                      "-r", f"{fps}", "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "fast",
                      "-pix_fmt", "yuv420p", sai], stdin=subprocess.PIPE)
ref = None
k = 0
orb = cv2.ORB_create(3000)
mask = np.zeros((H, W), np.uint8)
mask[350:1500, 0:820] = 255  # pé e lençol, sem a mão (direita, no alto)
M = np.array([[1.0, 0, 0], [0, 1.0, 0]])
while True:
    ok, fr = cap.read()
    if not ok:
        break
    fr = cv2.resize(fr, (W, H))
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    kp, des = orb.detectAndCompute(g, mask)
    if ref is None:
        ref = (kp, des)
    else:
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        m = sorted(bf.match(ref[1], des), key=lambda x: x.distance)[:400]
        a = np.float32([ref[0][x.queryIdx].pt for x in m])
        b = np.float32([kp[x.trainIdx].pt for x in m])
        M2, inl = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=4)
        if M2 is not None and inl.sum() > 30:
            M = M2
    dx, dy = M[0, 2], M[1, 2]
    t = k / fps
    im = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    desenha(im, M, stage4 is not None and t >= stage4)
    p.stdin.write(im.tobytes())
    if k % 24 == 0:
        print(f"t={t:.2f} dx={dx:.1f} dy={dy:.1f} s={np.hypot(M[0,0],M[0,1]):.3f}")
    k += 1
p.stdin.close()
p.wait()
