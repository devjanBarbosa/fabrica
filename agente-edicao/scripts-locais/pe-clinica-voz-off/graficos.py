"""Gera os planos gráficos (rótulo, estudo, oferta, garantia, card final) em Arial, 1080x1920."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = Path(__file__).resolve().parents[1]
ROOT = R.parents[3]
MED = ROOT / "ads/batch-2/criativos/bs-video-medico-green-screen-01"
OUT = R / "planos-imagens"
W, H = 1080, 1920
AB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
AR = "/System/Library/Fonts/Supplemental/Arial.ttf"


def f(p, s):
    return ImageFont.truetype(p, s)


def centro(d, y, txt, fonte, cor):
    w = d.textlength(txt, font=fonte)
    d.text(((W - w) / 2, y), txt, font=fonte, fill=cor)


# 32 · close do rótulo real (Prickly Pear)
p01 = Image.open(MED / "broll-imagens/P01-packshot-real.png").convert("RGB")
x0, x1 = 230, 850
h = int((x1 - x0) * 16 / 9)
y0 = 600
p01.crop((x0, y0, x1, y0 + h)).resize((W, H), Image.LANCZOS).save(OUT / "plano-32.png")


# 34a/34b · estudo clínico
def estudo(com_placebo, com_barra=True):
    im = Image.new("RGB", (W, H), (246, 244, 239))
    d = ImageDraw.Draw(im)
    centro(d, 250, "CLINICAL STUDY", f(AB, 92), (20, 32, 58))
    centro(d, 370, "600 MG ALPHA LIPOIC ACID A DAY", f(AB, 46), (20, 32, 58))
    centro(d, 440, "5 WEEKS", f(AR, 46), (90, 98, 112))
    centro(d, 520, "REDUCTION IN NEUROPATHY SYMPTOMS", f(AB, 40), (178, 40, 30))
    base, topo = 1500, 720
    alt_max = base - topo

    def barra(cx, pct, cor, rotulo, cor_txt):
        a = int(alt_max * pct / 60)
        d.rounded_rectangle([cx - 150, base - a, cx + 150, base], 24, fill=cor)
        t = f"{pct}%"
        ft = f(AB, 110)
        d.text((cx - d.textlength(t, font=ft) / 2, base - a - 140), t, font=ft, fill=cor_txt)
        fl = f(AB, 44)
        for k, linha in enumerate(rotulo):
            d.text((cx - d.textlength(linha, font=fl) / 2, base + 40 + k * 56), linha, font=fl, fill=(20, 32, 58))
    if com_barra:
        barra(330, 51, (230, 170, 30), ["600 MG", "R-ALA"], (200, 130, 0))
    if com_placebo:
        barra(750, 32, (170, 174, 182), ["PLACEBO", ""], (120, 124, 132))
    d.line([(120, base), (W - 120, base)], fill=(20, 32, 58), width=6)
    return im


estudo(False, False).save(OUT / "plano-34-0.png")
estudo(False).save(OUT / "plano-34a.png")
estudo(True).save(OUT / "plano-34b.png")


def selo(nome, tamanho, dourado=False):
    s = Image.open(MED / f"selos/{nome}-sem-fundo.png").convert("RGBA")
    s = s.crop(s.getbbox()).resize((tamanho, tamanho), Image.LANCZOS)
    if dourado:
        px = s.load()
        for y in range(s.height):
            for x in range(s.width):
                r, g, b, a = px[x, y]
                if a and r > 120 and r - g > 60:  # vermelho -> dourado
                    k = r / 215
                    px[x, y] = (min(255, int(214 * k)), min(255, int(162 * k)), int(38 * k), a)
    return s


def com_sombra(fundo, img, xy):
    sh = Image.new("RGBA", fundo.size, (0, 0, 0, 0))
    m = img.split()[3].point(lambda v: int(v * 0.45))
    sh.paste((0, 0, 0, 255), (xy[0] + 10, xy[1] + 18), m)
    fundo.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    fundo.alpha_composite(img, xy)


# 36 · 5 frascos + BUY 3 GET 2 FREE
b33 = Image.open(MED / "broll-imagens/B33.png").convert("RGBA").resize((W, H), Image.LANCZOS)
com_sombra(b33, selo("oferta", 520), ((W - 520) // 2, 330))
b33.convert("RGB").save(OUT / "plano-36.png")

# 37 · frasco + selo dourado de garantia
p = Image.open(MED / "broll-imagens/P01-packshot-real.png").convert("RGBA")
com_sombra(p, selo("garantia", 470, dourado=True), (570, 1180))
p.convert("RGB").save(OUT / "plano-37.png")

# 39 · card bege final
im = Image.new("RGBA", (W, H), (236, 226, 208, 255))
d = ImageDraw.Draw(im)
centro(d, 170, "Stop the Burning", f(AB, 96), (40, 36, 30))
centro(d, 285, "Before Year 5", f(AB, 96), (178, 40, 30))
fr = Image.open(ROOT / "product/imagens/frasco-goodherb.png").convert("RGBA")
fr = fr.crop(fr.getbbox())
alt = 860
fr = fr.resize((int(fr.width * alt / fr.height), alt), Image.LANCZOS)
com_sombra(im, fr, ((W - fr.width) // 2, 450))
linhas = ["Soothes burning, tingling & numbness",
          "600 mg pure R-Form ALA + 600 mg Prickly Pear",
          "Buy 3, Get 2 Free · 90-day guarantee"]
fl = f(AR, 42)
y = 1400
for t in linhas:
    tw = d.textlength(t, font=fl)
    x = (W - tw - 70) / 2
    cx, cy = x + 22, y + 26
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=(60, 110, 70), width=4)
    d.line([(cx - 10, cy), (cx - 3, cy + 8), (cx + 11, cy - 9)], fill=(60, 110, 70), width=4)
    d.text((x + 70, y), t, font=fl, fill=(40, 36, 30))
    y += 110
im.convert("RGB").save(OUT / "plano-39.png")
print("ok")
