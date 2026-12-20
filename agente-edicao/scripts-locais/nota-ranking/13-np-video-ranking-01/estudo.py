"""Cartão do estudo (b-roll da cena 8), no padrão da 196248483: página de artigo em tela cheia, uma linha grifada em amarelo."""
from PIL import Image, ImageDraw, ImageFont
F = '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/'
W, H = 1080, 1920
im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
reg = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 40)
bold = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 50)
small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 32)
M = 70
def wrap(txt, f, larg):
    out, at = [], ''
    for w in txt.split():
        t = (at + ' ' + w).strip()
        if f.getlength(t) > larg: out.append(at); at = w
        else: at = t
    out.append(at); return out
y = 330
d.text((M, y), 'Diabetes Care · Volume 29, Number 11 · November 2006', font=small, fill=(110, 110, 110)); y += 70
for l in wrap('Oral Treatment With α-Lipoic Acid Improves Symptomatic Diabetic Polyneuropathy: The SYDNEY 2 Trial', bold, W - 2 * M):
    d.text((M, y), l, font=bold, fill=(20, 20, 20)); y += 64
y += 14
d.text((M, y), 'Ziegler D, Ametov A, Barinov A, et al.', font=small, fill=(60, 60, 60)); y += 70
d.line([(M, y), (W - M, y)], fill=(200, 200, 200), width=2); y += 40
pars = [
 ('n', 'Patients with diabetic polyneuropathy received α-lipoic acid by mouth once a day, or a placebo, for 5 weeks. Symptoms such as stabbing pain, burning, numbness and prickling in the feet were scored with the Total Symptom Score (TSS).'),
 ('h', 'With 600 mg once daily, the TSS dropped by 51%, versus 32% on placebo.'),
 ('n', 'Higher doses did not improve the symptoms further but caused more side effects, so 600 mg once daily was considered the best balance of benefit and tolerability.'),
]
for tipo, txt in pars:
    for l in wrap(txt, reg, W - 2 * M):
        if tipo == 'h':
            d.rectangle([M - 6, y - 4, M + reg.getlength(l) + 6, y + 50], fill=(255, 236, 61))
        d.text((M, y), l, font=reg, fill=(25, 25, 25)); y += 58
    y += 30
d.text((M, y + 20), 'Ziegler et al., Diabetes Care, 2006 (SYDNEY 2) · 600 mg/day', font=small, fill=(110, 110, 110))
im.save('broll-imagens/B5-estudo.png')
print('ok', y)
