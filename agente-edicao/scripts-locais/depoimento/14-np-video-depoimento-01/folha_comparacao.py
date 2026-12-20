"""folha_comparacao.py <nosso.mp4> <saida.jpg>: 5 linhas (gancho, pessoa, macro/b-roll, oferta, fecho), referência × nossa."""
import sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
S = "/Users/derickcarneiro/Documents/good-herb/ads/batch-4/research/swipe-file"
SOR, NOV = f"{S}/sorviq.com/videos/202218194.mp4", f"{S}/noverly.shop/videos/177910863.mp4"
nosso, out = sys.argv[1], sys.argv[2]
F = "/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Bold.ttf"
FR = "/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Regular.ttf"
linhas = [
 ("Gancho", [(SOR, 1.2, "Sorviq 202218194 · 0:01"), (NOV, 1.0, "Noverly 177910863 · 0:01")], [(nosso, 1.2), (nosso, 9.0)],
  "Narradora recortada no canto desde o quadro 0 sobre a dor; selo fixo branco com a solução antiga em vermelho (Noverly)."),
 ("Pessoa em tela cheia", [(SOR, 46.0, "Sorviq · 0:46"), (SOR, 148.0, "Sorviq · 2:28")], [(nosso, 67.2), (nosso, 115.0)],
  "Narradora em tela cheia diante da parede com quadro; legenda desce para o peito."),
 ("Macro / b-roll", [(SOR, 62.0, "Sorviq · 1:02"), (SOR, 28.0, "Sorviq · 0:28")], [(nosso, 104.0), (nosso, 24.0)],
  "3D médico só no mecanismo; packshot do concorrente com o nome na caixinha de legenda."),
 ("Oferta", [(SOR, 158.0, "Sorviq · 2:38"), (NOV, 33.0, "Noverly · 0:33")], [(nosso, 119.0), (nosso, 122.0)],
  "Referências sem gráfico de oferta; nós usamos as imagens novas do brief só nos 2 planos falados, narradora no canto."),
 ("Fecho", [(SOR, 177.0, "Sorviq · 2:57"), (NOV, 40.0, "Noverly · 0:40")], [(nosso, 131.0), (nosso, 133.5)],
  "Fecho emocional sobre a imagem do resultado, narradora no canto, corte seco, sem cartão final."),
]
w, h = 270, 480
def quadro(v, t):
    f = tempfile.mktemp(suffix=".jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", v, "-frames:v", "1", "-vf", f"scale={w}:{h}", f])
    return Image.open(f).convert("RGB")
fb, fr = ImageFont.truetype(F, 26), ImageFont.truetype(FR, 19)
top = 60; lh = h + 110
c = Image.new("RGB", (w * 4 + 50, top + lh * len(linhas)), (245, 245, 245))
d = ImageDraw.Draw(c)
d.text((15, 12), "Referência (esquerda) × nossa (direita) · np-video-depoimento-01 v1", font=fb, fill=(20, 20, 20))
for i, (nome, refs, nos, nota) in enumerate(linhas):
    y = top + i * lh
    d.text((15, y), nome, font=fb, fill=(200, 20, 30))
    for k, (v, t, rot) in enumerate(refs):
        c.paste(quadro(v, t), (15 + k * w, y + 34)); d.text((15 + k * w, y + 38 + h), rot, font=fr, fill=(60, 60, 60))
    for k, (v, t) in enumerate(nos):
        x = 35 + (2 + k) * w
        c.paste(quadro(v, t), (x, y + 34)); d.text((x, y + 38 + h), f"Nossa · {int(t // 60)}:{t % 60:04.1f}", font=fr, fill=(60, 60, 60))
    d.text((15, y + 62 + h), nota, font=fr, fill=(30, 30, 30))
c.save(out, quality=88)
