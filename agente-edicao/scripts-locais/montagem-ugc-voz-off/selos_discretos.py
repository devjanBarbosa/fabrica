"""v2: selo pequeno marrom/creme no canto superior direito (padrão das referências), sobre os 5 frascos limpos."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = "fontes/Ubuntu-B.ttf"
base = Image.open("planos-imagens/plano-37.png").convert("RGB")
W, H = base.size
def selo(l1, l2, out):
    im = base.copy().convert("RGBA")
    d0 = int(W * 0.20); cx, cy = int(W * 0.80), int(H * 0.135)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - d0/2, cy - d0/2 + 6, cx + d0/2, cy + d0/2 + 6], fill=(0, 0, 0, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.ellipse([cx - d0/2, cy - d0/2, cx + d0/2, cy + d0/2], fill=(122, 92, 68, 255))
    creme = (245, 236, 220, 255)
    for txt, frac, dy in ((l1, 0.26, -0.11), (l2, 0.15, 0.17)):
        f = ImageFont.truetype(F, int(d0 * frac))
        while f.getlength(txt) > d0 * 0.8: f = ImageFont.truetype(F, f.size - 2)
        d.text((cx, cy + d0 * dy), txt, font=f, fill=creme, anchor="mm")
    im.convert("RGB").save(out)
selo("BUY 3", "GET 2 FREE", "planos-imagens/plano-37-oferta-v2.png")
selo("90-DAY", "MONEY-BACK", "planos-imagens/plano-38-garantia-v2.png")
print(W, H)
