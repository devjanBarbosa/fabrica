"""v2: gráficos no padrão das referências (Root 221425832 / Mama Bear 173052666).
- estudo: cartão compacto sobre a clínica escura desfocada (como a tabela da Root), sem tela cinza cheia
- oferta: 5 frascos com selo pequeno marrom no canto (mesmo padrão da simulação v5)
- garantia: frasco real com selo dourado pequeno no canto (o dourado da Root, discreto)
Fonte: Ubuntu (sem serifa)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R = Path(__file__).resolve().parents[1]
ROOT = R.parents[3]
SIM = R.parent / "np-video-simulacao-corpo-01"
MED = ROOT / "ads/batch-2/criativos/bs-video-medico-green-screen-01"
OUT = R / "planos-imagens"
W, H = 1080, 1920
UB = str(R / "fontes/Ubuntu-B.ttf"); UR = str(R / "fontes/Ubuntu-R.ttf")
if not Path(UR).exists(): UR = UB
f = lambda p, s: ImageFont.truetype(p, s)

def cover(im):
    im = im.convert("RGB"); k = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * k + 1), int(im.height * k + 1)), Image.LANCZOS)
    x = (im.width - W) // 2; y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))

# fundo: prateleiras escuras da clínica (parte de cima do gancho-b, sem mãos), desfocado
g = Image.open(R / "gancho-b-maos-luvas-apontando-pes-maca-escura-9x16.jpg").convert("RGB")
g = g.crop((0, 0, g.width, int(g.height * 0.42)))
fundo = cover(g).filter(ImageFilter.GaussianBlur(14))
fundo = ImageEnhance.Brightness(fundo).enhance(0.6)

def estudo(nome, barra51, placebo):
    im = fundo.copy().convert("RGBA")
    cx0, cy0, cx1, cy1 = 90, 470, W - 90, 1330
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([cx0+8, cy0+16, cx1+8, cy1+16], 28, fill=(0, 0, 0, 140))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([cx0, cy0, cx1, cy1], 28, fill=(250, 248, 242, 255))
    d.rounded_rectangle([cx0, cy0, cx1, cy0 + 120], 28, fill=(28, 52, 44, 255))
    d.rectangle([cx0, cy0 + 90, cx1, cy0 + 120], fill=(28, 52, 44, 255))
    def c(y, t, fo, cor):
        d.text(((W - d.textlength(t, font=fo)) / 2, y), t, font=fo, fill=cor)
    c(cy0 + 30, "CLINICAL STUDY", f(UB, 58), (255, 255, 255))
    c(cy0 + 150, "600 mg alpha lipoic acid a day · 5 weeks", f(UR, 36), (40, 44, 50))
    c(cy0 + 200, "Reduction in neuropathy symptoms", f(UB, 38), (170, 40, 30))
    base, topo = cy1 - 120, cy0 + 300
    am = base - topo
    def barra(x, pct, cor, rot, ctxt):
        a = int(am * pct / 58)
        d.rounded_rectangle([x - 115, base - a, x + 115, base], 18, fill=cor)
        t = f"{pct}%"; ft = f(UB, 76)
        d.text((x - d.textlength(t, font=ft) / 2, base - a - 92), t, font=ft, fill=ctxt)
    for x, rot in ((360, "600 MG R-ALA"), (720, "PLACEBO")):
        fl = f(UB, 32); d.text((x - d.textlength(rot, font=fl) / 2, base + 26), rot, font=fl, fill=(40, 44, 50))
    if barra51: barra(360, 51, (214, 162, 38), "", (180, 125, 10))
    if placebo: barra(720, 32, (168, 172, 180), "", (110, 114, 122))
    d.line([(cx0 + 60, base), (cx1 - 60, base)], fill=(40, 44, 50), width=4)
    im.convert("RGB").save(OUT / nome)

estudo("plano-34-v2.png", False, False)
estudo("plano-34a-v2.png", True, False)
estudo("plano-34b-v2.png", True, True)

# oferta: mesma peça da simulação v5 (selo pequeno marrom no canto)
cover(Image.open(SIM / "planos-imagens/plano-40.png")).save(OUT / "plano-36-v2.png")

# garantia: frasco real + selo dourado pequeno no canto
p = cover(Image.open(MED / "broll-imagens/P01-packshot-real.png")).convert("RGBA")
s = 250; x, y = W - s - 70, 130
sh = Image.new("RGBA", p.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([x+6, y+12, x+s+6, y+s+12], fill=(0, 0, 0, 90))
p.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
d = ImageDraw.Draw(p)
d.ellipse([x, y, x + s, y + s], fill=(196, 150, 46, 255))
d.ellipse([x + 12, y + 12, x + s - 12, y + s - 12], outline=(250, 236, 196, 255), width=4)
for t, fo, yy in (("90-DAY", f(UB, 54), y + 72), ("MONEY-BACK", f(UB, 28), y + 140)):
    d.text((x + (s - d.textlength(t, font=fo)) / 2, yy), t, font=fo, fill=(255, 255, 255))
p.convert("RGB").save(OUT / "plano-37-v2.png")
print("ok")
