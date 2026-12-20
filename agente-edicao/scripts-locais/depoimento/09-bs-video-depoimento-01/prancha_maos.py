"""Varredura de mãos: 1 quadro a cada 0,5 s do vídeo inteiro, em prancha (várias páginas empilhadas num JPG).
Uso: prancha_maos.py <video> <saida.jpg> [<pasta-quadros>]"""
import subprocess, sys, tempfile, glob
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
v, saida = Path(sys.argv[1]), Path(sys.argv[2])
tmp = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(tempfile.mkdtemp())
tmp.mkdir(parents=True, exist_ok=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(v), '-vf', 'fps=2,scale=270:480', str(tmp / 'q%03d.jpg')], check=True)
fs = sorted(glob.glob(str(tmp / 'q*.jpg')))
f = ImageFont.truetype('/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Bold.ttf', 20)
COL = 10
lin = -(-len(fs) // COL)
o = Image.new('RGB', (COL * 270, lin * 480), 'black'); d = ImageDraw.Draw(o)
for k, q in enumerate(fs):
    x, y = (k % COL) * 270, (k // COL) * 480
    o.paste(Image.open(q), (x, y))
    d.rectangle([x, y, x + 70, y + 26], fill=(0, 0, 0)); d.text((x + 4, y + 2), f'{k * 0.5:.1f}s', font=f, fill=(255, 220, 0))
o.save(saida, quality=82)
print('ok', saida, len(fs), 'quadros')
