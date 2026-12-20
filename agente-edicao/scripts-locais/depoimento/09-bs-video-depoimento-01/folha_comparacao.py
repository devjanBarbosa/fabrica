"""Folha "referência × nossa": 5 linhas (gancho, pessoa, diário/número, oferta, fecho) × 3 colunas
(Noverly 177910863, Metabolae 228605035, nossa). Fonte Ubuntu Bold.
Uso: folha_comparacao.py <nosso.mp4> <saida.jpg>"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

R = Path('/Users/derickcarneiro/Documents/good-herb/ads/batch-4/research/swipe-file')
NOV = R / 'noverly.shop/videos/177910863.mp4'
MET = R / 'metabolae.com/videos/228605035.mp4'
UBU = '/Users/derickcarneiro/Documents/good-herb/ads/batch-3/criativos/np-video-simulacao-corpo-01/fontes/Ubuntu-B.ttf'
nosso, saida = Path(sys.argv[1]), Path(sys.argv[2])
LINHAS = [  # rótulo, t Noverly, t Metabolae, t nossa, nota
    ('Gancho', 1.0, 1.0, 2.2, 'selo 2 linhas + palma com as cápsulas + produto na mão'),
    ('Pessoa', 15.0, 140.0, 16.0, 'plano fixo na mesa da cozinha, legenda karaokê no peito'),
    ('Diário', 18.5, 104.0, 30.4, 'marco e número na legenda (sem carimbo grande)'),
    ('Oferta', 34.0, 250.0, 88.8, 'oferta só falada e na legenda, produto na mão'),
    ('Fecho', 40.8, 258.5, 97.6, 'produto na mesa / na mão, corte seco'),
]
TW, TH = 360, 640
f1 = ImageFont.truetype(UBU, 30); f2 = ImageFont.truetype(UBU, 22)
tmp = Path(tempfile.mkdtemp())


def quadro(v, t, k):
    o = tmp / f'{k}.jpg'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t}', '-i', str(v), '-frames:v', '1', str(o)], check=True)
    return Image.open(o).convert('RGB').resize((TW, TH), Image.LANCZOS)


TOPO, ESQ = 70, 230
folha = Image.new('RGB', (ESQ + 3 * (TW + 20), TOPO + len(LINHAS) * (TH + 60)), (245, 245, 245))
d = ImageDraw.Draw(folha)
for c, nome in enumerate(['Noverly 177910863 (molde)', 'Metabolae 228605035 (diário)', 'Nossa (bs-video-depoimento-01)']):
    d.text((ESQ + c * (TW + 20) + 6, 20), nome, font=f2, fill=(20, 20, 20))
for i, (rot, a, b, n, nota) in enumerate(LINHAS):
    y = TOPO + i * (TH + 60)
    d.text((14, y + 10), rot, font=f1, fill=(200, 20, 30))
    for c, (v, t) in enumerate([(NOV, a), (MET, b), (nosso, n)]):
        folha.paste(quadro(v, t, f'{i}{c}'), (ESQ + c * (TW + 20), y))
    d.text((ESQ, y + TH + 10), nota, font=f2, fill=(60, 60, 60))
folha.save(saida, quality=88)
print('ok', saida)
