"""Folha referência × nossa: 5 linhas (gancho, pessoa, macro/b-roll, oferta, fecho), 3 colunas (216155215, 227876045, nossa)."""
import subprocess, sys, io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path("/Users/derickcarneiro/Documents/good-herb/ads/batch-4/research/swipe-file")
NOV, NER = R / "noverly.shop/videos/216155215.mp4", R / "mynervora.com/videos/227876045.mp4"
nossa, saida = Path(sys.argv[1]), Path(sys.argv[2])
FO = "/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/"
FB, FR = ImageFont.truetype(FO + "Ubuntu-Bold.ttf", 30), ImageFont.truetype(FO + "Ubuntu-Regular.ttf", 22)
linhas = [
    ("Gancho", (2.0, "pergunta + modelo de artéria, sem título"), (1.5, "título que se digita + faixa vermelha"), (2.2, "título acima da cabeça + modelo de vaso")),
    ("Pessoa", (40, "plano médio sentada, mãos livres"), (40, "peito para cima, mãos livres"), (40, "mesmo plano médio, mãos livres")),
    ("Macro/b-roll", (100, "sem b-roll: só ela falando"), (60, "sem b-roll"), (110, "sem b-roll (padrão das 2)")),
    ("Oferta", (246.5, "oferta só falada + legenda"), (105, "garantia só falada"), (247.5, "oferta só falada + legenda, frasco na mão")),
    ("Fecho", (253, "frasco na mão até o fim"), (108, "pacote na mão até o fim"), (254.6, "frasco na mão até o fim")),
]
TW, TH = 330, 587
def quadro(v, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(v), "-frames:v", "1", "-vf", f"scale={TW}:{TH}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB")
LW, CAB = 190, 60
img = Image.new("RGB", (LW + 3 * (TW + 16) + 16, CAB + len(linhas) * (TH + 80) + 16), (24, 24, 24))
d = ImageDraw.Draw(img)
for k, c in enumerate(["Noverly 216155215", "Nervora 227876045", "Nossa (jaleco-01)"]):
    d.text((LW + 16 + k * (TW + 16), 16), c, font=FB, fill=(255, 255, 255))
for i, (nome, *cols) in enumerate(linhas):
    y = CAB + i * (TH + 80)
    d.text((16, y + TH // 2 - 20), nome, font=FB, fill=(255, 210, 0))
    for k, (v, (t, txt)) in enumerate(zip([NOV, NER, nossa], cols)):
        x = LW + 16 + k * (TW + 16)
        img.paste(quadro(v, t), (x, y))
        import textwrap
        d.multiline_text((x, y + TH + 6), textwrap.fill(f"{t:.1f} s · {txt}", 28), font=FR, fill=(220, 220, 220), spacing=4)
img.save(saida, quality=88)
print(saida)
