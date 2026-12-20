"""Folha referência × nossa (5 linhas). Uso: folha.py <nosso.mp4> <saida.jpg>"""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
REF = "/Users/derickcarneiro/Documents/good-herb/ads/batch-4/research/swipe-file/glovbeauty.com/videos/169281790.mp4"
FT = "/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/"
nosso, saida = sys.argv[1], sys.argv[2]
TN = [float(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
TITULO = sys.argv[4] if len(sys.argv) > 4 else "Nossa (bs-video-jaleco-01)"
linhas = [("Gancho", 1.5, 1.5, "Tarja vermelha + caixa branca, legenda em caixa branca a ~76%"),
          ("Pessoa + inserto", 23.0, 24.0, "Close fixo, inserto colado no topo sem cobrir os olhos"),
          ("Produto / b-roll", 98.0, 112.0, "Produto real (pacote GLOV × mão com 2 softgels e frasco GoodHerb)"),
          ("Oferta", 120.0, 127.5, "Tela cheia da oferta (página de kits × oferta nova com selo dourado)"),
          ("Fecho", 123.0, 131.6, "Volta para ela em 'Links below', corte seco")]
def q(v, t):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", "scale=360:640", "/tmp/_q.png"], check=True)
    return Image.open("/tmp/_q.png").convert("RGB")
fb, fr = ImageFont.truetype(FT + "Ubuntu-Bold.ttf", 30), ImageFont.truetype(FT + "Ubuntu-Regular.ttf", 22)
W = 360 * 2 + 440; Hh = 640 + 20
c = Image.new("RGB", (W, 70 + Hh * len(linhas)), (245, 245, 245)); d = ImageDraw.Draw(c)
d.text((20, 18), "Referência (GLOV)", font=fb, fill=(20, 20, 20)); d.text((380, 18), TITULO, font=fb, fill=(20, 20, 20))
for i, (nome, tr, tn, obs) in enumerate(linhas):
    tn = TN[i] if TN else tn
    y = 70 + i * Hh
    c.paste(q(REF, tr), (0, y)); c.paste(q(nosso, tn), (360, y))
    d.text((740, y + 20), nome, font=fb, fill=(20, 20, 20))
    d.text((740, y + 60), f"ref. {tr:.0f} s · nossa {tn:.0f} s", font=fr, fill=(90, 90, 90))
    pal, lin = obs.split(), ""; yy = y + 100
    for p in pal:
        if fr.getlength(lin + " " + p) > 390:
            d.text((740, yy), lin, font=fr, fill=(40, 40, 40)); yy += 30; lin = p
        else:
            lin = (lin + " " + p).strip()
    d.text((740, yy), lin, font=fr, fill=(40, 40, 40))
c.save(saida, quality=88); print(saida)
