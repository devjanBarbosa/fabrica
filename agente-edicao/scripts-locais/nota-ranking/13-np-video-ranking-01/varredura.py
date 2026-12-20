"""Varredura de mãos/objetos: 1 quadro a cada 0,5 s. Uso: varredura.py <video> <pasta_pranchas> <arquivo_unico.jpg>"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
v, pasta, unico = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
pasta.mkdir(parents=True, exist_ok=True)
F = ImageFont.truetype('/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Bold.ttf', 30)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
tmp = Path(tempfile.mkdtemp())
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', v, '-vf', 'fps=2,scale=360:640', str(tmp / 'q%04d.png')], check=True)
qs = sorted(tmp.glob('q*.png'))
tiles = []
for k, q in enumerate(qs):
    t = k * 0.5 + 0.25
    im = Image.open(q).convert('RGB'); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 130, 40], fill=(0, 0, 0)); d.text((8, 4), f'{t:6.2f}s', font=F, fill=(255, 255, 0))
    tiles.append(im)
for s in range(0, len(tiles), 9):
    o = Image.new('RGB', (1080, 1920), 'white')
    for j, im in enumerate(tiles[s:s + 9]):
        o.paste(im, ((j % 3) * 360, (j // 3) * 640))
    o.save(pasta / f'prancha-{s // 9 + 1:02d}.jpg', quality=85)
W = 9; tw, th = 240, 427
o = Image.new('RGB', (W * tw, ((len(tiles) + W - 1) // W) * th), 'white')
for j, im in enumerate(tiles):
    o.paste(im.resize((tw, th)), ((j % W) * tw, (j // W) * th))
o.save(unico, quality=80)
for q in qs: q.unlink()
print(len(tiles), 'quadros,', (len(tiles) + 8) // 9, 'pranchas')
