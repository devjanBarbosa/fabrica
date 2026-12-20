"""Folha referência × nossa (5 linhas). Uso: folha_comparacao.py <ref.mp4> <nosso.mp4> <saida.jpg>"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ref, nos, out = sys.argv[1:4]
FB = '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Bold.ttf'
FR = '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Regular.ttf'
L = [  # (rótulo, t ref, t nosso, nota)
 ('1 · Gancho', 1.0, 1.0, 'Em pé na bancada, headline em caixas vermelhas no centro, legenda em cima dela. Na v2 a fala começa em 0,1 s.'),
 ('2 · Pessoa + selo', 16.0, 16.0, 'Sentado, joelho para cima. Legenda itálica com a palavra falada em amarelo; selo ITEM? + N/10 logo abaixo.'),
 ('3 · Macro / b-roll', 110.0, 100.0, 'A referência não usa b-roll: o mecanismo é falado com o selo da nota máxima. O nosso também.'),
 ('4 · Oferta', 150.0, 163.0, 'Produto real no colo, sem tela de oferta, preço ou selo: só fala e legenda (sobe para não cobrir o rótulo).'),
 ('5 · Fecho', 162.0, 177.0, 'Fecho de 1 linha olhando para a lente, produto na mão até o fim.'),
]
tw, th = 405, 720
fb, fr, ft = ImageFont.truetype(FB, 30), ImageFont.truetype(FR, 24), ImageFont.truetype(FB, 36)
Wd = 40 + tw * 2 + 30 + 560 + 40
Hd = 120 + len(L) * (th + 30)
img = Image.new('RGB', (Wd, Hd), (245, 245, 242)); d = ImageDraw.Draw(img)
d.text((40, 40), 'Referência 199097465 (Aurivita)  ×  nossa ed-video-ranking-01 v2', font=ft, fill=(20, 20, 20))
tmp = Path(tempfile.mkdtemp())
def q(v, t, n):
    f = tmp / f'{n}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', v, '-frames:v', '1', '-vf', f'scale={tw}:{th}', str(f)], check=True)
    return Image.open(f)
for k, (rot, tr, tn, nota) in enumerate(L):
    y = 110 + k * (th + 30)
    img.paste(q(ref, tr, f'r{k}'), (40, y)); img.paste(q(nos, tn, f'n{k}'), (40 + tw + 15, y))
    x = 40 + tw * 2 + 50
    d.text((x, y + 10), rot, font=fb, fill=(200, 10, 20))
    d.text((x, y + 55), f'ref {tr:.0f} s  ·  nossa {tn:.0f} s', font=fr, fill=(90, 90, 90))
    pal, lin, yy = nota.split(), '', y + 100
    for p in pal:
        if fr.getlength(lin + ' ' + p) > 540:
            d.text((x, yy), lin.strip(), font=fr, fill=(30, 30, 30)); yy += 34; lin = ''
        lin += ' ' + p
    d.text((x, yy), lin.strip(), font=fr, fill=(30, 30, 30))
img.save(out, quality=88); print(out)
