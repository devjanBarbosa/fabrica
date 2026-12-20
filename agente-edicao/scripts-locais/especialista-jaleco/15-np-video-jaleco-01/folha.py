"""Folha referência x nossa (5 linhas). Uso: .venv/bin/python scripts-locais/folha.py <pasta> <video-nosso>"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

P = Path(sys.argv[1]).resolve()
NOSSO = sys.argv[2]
R = Path("/Users/derickcarneiro/Documents/good-herb/ads/batch-4/research/swipe-file")
OLV, NER = R / "tryolvexa.com/videos/212284451.mp4", R / "mynervora.com/videos/227876045.mp4"
FB = ImageFont.truetype("/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Bold.ttf", 30)
FR = ImageFont.truetype("/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Regular.ttf", 22)
LIN = [
    ("Gancho", (OLV, 2.0, "Olvexa 212284451 · 0:02"), 2.0,
     "Caixa preta só no gancho, mesma posição; legenda preta em caixa branca a 70%; médico sentado, diplomas"),
    ("Pessoa", (OLV, 60.0, "Olvexa 212284451 · 1:00"), 60.0,
     "Plano único, mãos no joelho, sem título depois do gancho; nosso tem o pouch real na mesa (pedido do Derick)"),
    ("Produto", (NER, 100.0, "Nervora 227876045 · 1:40"), 165.0,
     "Nenhuma das 2 usa b-roll; produto real na mão, ao lado do rosto, como a Nervora"),
    ("Oferta", (OLV, 190.0, "Olvexa 212284451 · 3:10"), 224.0,
     "Oferta só falada e na legenda, sem tela de oferta nem selo (as 2 referências)"),
    ("Fecho", (OLV, 211.0, "Olvexa 212284451 · 3:31"), 235.5,
     "Fecha olhando para a lente, 'I left a link below', corte seco"),
]
TW, TH = 360, 640
COLT, GAP = 300, 20
tmp = P / "audit" / "folha"
tmp.mkdir(parents=True, exist_ok=True)


def quadro(v, t, nome):
    o = tmp / f"{nome}.png"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t}", "-i", str(v), "-frames:v", "1",
                    "-vf", f"scale={TW}:{TH}", str(o)], check=True)
    return Image.open(o).convert("RGB")


Wt = COLT + 2 * TW + 3 * GAP + 380
Ht = 90 + len(LIN) * (TH + 60)
f = Image.new("RGB", (Wt, Ht), (245, 245, 242))
d = ImageDraw.Draw(f)
d.text((GAP, 25), "np-video-jaleco-01 · referência × nossa", font=FB, fill=(20, 20, 20))
d.text((COLT + GAP, 62), "Referência", font=FR, fill=(90, 90, 90))
d.text((COLT + 2 * GAP + TW, 62), "Nossa (v1)", font=FR, fill=(90, 90, 90))
for i, (nome, (rv, rt, rl), nt, obs) in enumerate(LIN):
    y = 90 + i * (TH + 60)
    d.text((GAP, y + 10), nome, font=FB, fill=(20, 20, 20))
    f.paste(quadro(rv, rt, f"r{i}"), (COLT + GAP, y))
    f.paste(quadro(NOSSO, nt, f"n{i}"), (COLT + 2 * GAP + TW, y))
    d.text((COLT + GAP, y + TH + 8), rl, font=FR, fill=(90, 90, 90))
    d.text((COLT + 2 * GAP + TW, y + TH + 8), f"nossa · {int(nt // 60)}:{int(nt % 60):02d}", font=FR, fill=(90, 90, 90))
    # observação quebrada em linhas
    x0 = COLT + 3 * GAP + 2 * TW
    linha, yy = "", y + 10
    for w in obs.split():
        if FR.getlength(linha + " " + w) > 360:
            d.text((x0, yy), linha.strip(), font=FR, fill=(40, 40, 40))
            yy += 30
            linha = ""
        linha += " " + w
    d.text((x0, yy), linha.strip(), font=FR, fill=(40, 40, 40))
saida = P / "final" / "np-video-jaleco-01-folha-comparacao.jpg"
f.save(saida, quality=90)
print(saida)
