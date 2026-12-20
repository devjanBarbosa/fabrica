"""Folha referência × nossa (5 linhas). Uso: folha.py <video_nosso> <saida.jpg>"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
REF = '/Users/derickcarneiro/Documents/good-herb/ads/batch-4/research/swipe-file/rootednutrients.com/videos/196248483.mp4'
F = '/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/'
nosso, saida = sys.argv[1], sys.argv[2]
LINHAS = [
 ('Gancho', 1.0, 1.0, 'Título em 3 caixas brancas só no 1º plano, legenda curta com 1 palavra amarela, fileira de produtos no balcão'),
 ('Pessoa + nota', 23.2, 18.9, 'Produto na mão, nota grande vermelha com contorno logo abaixo dele; a legenda some enquanto a nota aparece'),
 ('Macro / b-roll', 36.0, 80.6, '3D vermelho escuro com fibra nervosa; legenda no mesmo padrão'),
 ('Oferta', 162.5, 198.6, 'Ref.: frasco no laboratório com selo; nossa: packshot com o selo dourado animado (texto impresso no selo)'),
 ('Fecho', 183.0, 216.6, 'Especialista com o produto vencedor, "link below"'),
]
def quadro(v, t, w=360):
    tmp = Path('/tmp') / f"fq_{abs(hash((v, t)))}.png"
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(t), '-i', v, '-frames:v', '1', '-vf', f'scale={w}:-2', str(tmp)])
    im = Image.open(tmp).convert('RGB'); tmp.unlink(); return im
fb = ImageFont.truetype(F + 'Ubuntu-Bold.ttf', 30); fr = ImageFont.truetype(F + 'Ubuntu-Regular.ttf', 22)
W, AL = 1180, 640
out = Image.new('RGB', (W, 90 + AL * len(LINHAS)), (245, 245, 245)); d = ImageDraw.Draw(out)
d.text((20, 18), 'Referência 196248483', font=fb, fill=(30, 30, 30))
d.text((420, 18), 'Nossa (v1)', font=fb, fill=(30, 30, 30))
for i, (nome, tr, tn, obs) in enumerate(LINHAS):
    y = 80 + i * AL
    out.paste(quadro(REF, tr), (20, y)); out.paste(quadro(nosso, tn), (400, y))
    d.text((790, y + 10), nome, font=fb, fill=(20, 20, 20))
    linhas, at = [], ''
    for p in obs.split():
        if fr.getlength(at + ' ' + p) > 370: linhas.append(at); at = p
        else: at = (at + ' ' + p).strip()
    linhas.append(at)
    for k, l in enumerate(linhas): d.text((790, y + 60 + k * 30), l, font=fr, fill=(60, 60, 60))
    d.text((790, y + 60 + len(linhas) * 30 + 20), f'ref {tr:.0f} s · nossa {tn:.0f} s', font=fr, fill=(120, 120, 120))
out.save(saida, quality=88); print('ok', saida)
