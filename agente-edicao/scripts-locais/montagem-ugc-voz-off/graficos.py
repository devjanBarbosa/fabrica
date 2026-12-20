"""Monta as imagens com texto da montagem (Arial): recortes rotulados do pé, página com a nota 4.8
e a oferta com os selos. Rodar dentro da pasta do criativo, depois de rotular_pe.py."""
import math

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AR = "/System/Library/Fonts/Supplemental/Arial.ttf"
ARB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
ARK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
SELOS = "../../../batch-2/criativos/bs-video-simulacao-corpo-01/selos/"
W, H = 1080, 1920
VERDE = (34, 78, 52)


def f(path, size):
    return ImageFont.truetype(path, size)


def crop(src, cx, cy, z, out):
    im = Image.open(src)
    w, h = W / z, H / z
    x0 = max(0, min(W - w, cx - w / 2))
    y0 = max(0, min(H - h, cy - h / 2))
    im.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((W, H), Image.LANCZOS).save(out)


crop("planos-imagens/pe-rotulado-0.png", 600, 1220, 1.35, "planos-imagens/plano-04.png")
crop("planos-imagens/pe-rotulado-4.png", 590, 1330, 1.35, "planos-imagens/plano-18.png")
crop("planos-imagens/pe-rotulado-4.png", 560, 800, 1.35, "planos-imagens/plano-19.png")


def estrela(d, cx, cy, r, cor):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=cor)


def centro(d, y, txt, fonte, cor):
    b = d.textbbox((0, 0), txt, font=fonte)
    d.text(((W - (b[2] - b[0])) / 2 - b[0], y), txt, font=fonte, fill=cor)


# ---------------------------------------------------------------- página com a nota 4.8 (plano 36)
pg = Image.new("RGB", (W, H), (250, 248, 244))
d = ImageDraw.Draw(pg)
d.rectangle([0, 0, W, 150], fill=(255, 255, 255))
d.line([0, 150, W, 150], fill=(225, 222, 215), width=3)
centro(d, 48, "GoodHerb", f(ARB, 62), VERDE)
prod = Image.open("planos-imagens/plano-25.png").convert("RGB")
pw, ph = prod.size
prod = prod.crop((int(pw * 0.08), int(ph * 0.22), int(pw * 0.92), int(ph * 0.78))).resize((900, 900), Image.LANCZOS)
masc = Image.new("L", (900, 900), 0)
ImageDraw.Draw(masc).rounded_rectangle([0, 0, 899, 899], 40, fill=255)
pg.paste(prod, (90, 210), masc)
centro(d, 1150, "Prickly Pear + R-Alpha Lipoic Acid", f(ARB, 50), (30, 30, 30))
centro(d, 1222, "600 mg R-ALA  ·  600 mg Prickly Pear  ·  60 softgels", f(AR, 34), (90, 90, 90))
for k in range(5):
    estrela(d, 300 + k * 78, 1355, 34, (246, 180, 30))
d.text((700, 1318), "4.8", font=f(ARK, 70), fill=(30, 30, 30))
centro(d, 1430, "Rated 4.8 out of 5", f(AR, 38), (70, 70, 70))
d.rounded_rectangle([90, 1520, W - 90, 1660], 30, fill=(255, 255, 255), outline=(225, 222, 215), width=3)
centro(d, 1555, "28,000+ customers", f(ARK, 60), VERDE)
d.rounded_rectangle([90, 1720, W - 90, 1850], 65, fill=VERDE)
centro(d, 1752, "ADD TO CART", f(ARB, 56), (255, 255, 255))
pg.save("planos-imagens/plano-36.png")


# ---------------------------------------------------------------- oferta (planos 37, 38 e 39)
def selo(nome, largura):
    s = Image.open(SELOS + nome).convert("RGBA")
    bb = s.getbbox()
    s = s.crop(bb)
    return s.resize((largura, round(largura * s.height / s.width)), Image.LANCZOS)


def com_sombra(base, s, x, y):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    a = s.split()[3].point(lambda v: int(v * 0.45))
    sh.paste((0, 0, 0, 255), (x + 12, y + 16), a)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    base.alpha_composite(s, (x, y))


frascos = Image.open("planos-imagens/plano-37.png").convert("RGBA").resize((W, H), Image.LANCZOS)
of = selo("oferta-sem-fundo.png", 560)
ga = selo("garantia-sem-fundo.png", 470)

a = frascos.copy()
com_sombra(a, of, (W - of.width) // 2, 150)
a.convert("RGB").save("planos-imagens/plano-37-oferta.png")

b = frascos.copy()
com_sombra(b, of.resize((420, round(420 * of.height / of.width))), 70, 170)
com_sombra(b, ga, W - ga.width - 70, 190)
b.convert("RGB").save("planos-imagens/plano-38-garantia.png")

c = b.copy()
dc = ImageDraw.Draw(c)
fo = f(ARK, 70)
txt = "TAP THE LINK BELOW"
bb = dc.textbbox((0, 0), txt, font=fo)
tw = bb[2] - bb[0]
y0 = 1440
dc.rounded_rectangle([(W - tw) / 2 - 40, y0, (W + tw) / 2 + 40, y0 + 130], 30, fill=(215, 38, 30))
dc.text(((W - tw) / 2 - bb[0], y0 + 65 - (bb[1] + bb[3]) / 2), txt, font=fo, fill=(255, 255, 255))
cx, ya = W // 2, 1610
dc.polygon([(cx - 95, ya), (cx + 95, ya), (cx, ya + 150)], fill=(215, 38, 30))
dc.rectangle([cx - 38, ya - 30, cx + 38, ya + 5], fill=(215, 38, 30))
c.convert("RGB").save("planos-imagens/plano-39-cta.png")
print("ok")
