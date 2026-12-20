"""Varredura de mãos: 1 quadro a cada 0,5 s do vídeo inteiro, em pranchas 3x3 grandes com o tempo.
Uso: auditoria_maos.py <video> <pasta_pranchas> <saida_unica.jpg> [passo=0.5]
Gera <pasta>/p01.jpg... (3x3, 400x711 por quadro) e uma folha única com todas as pranchas reduzidas."""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
v, pasta, unica = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
passo = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
pasta.mkdir(parents=True, exist_ok=True)
F = ImageFont.truetype('/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Bold.ttf', 34)
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
tmp = Path(tempfile.mkdtemp())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vf', f'fps=1/{passo},scale=400:711', str(tmp / 'q%04d.png')], check=True)
qs = sorted(tmp.glob('q*.png'))
cw, ch = 400, 711
paginas = []
for p in range(0, len(qs), 9):
    img = Image.new('RGB', (cw * 3 + 20, ch * 3 + 20), (30, 30, 30)); dr = ImageDraw.Draw(img)
    for k, q in enumerate(qs[p:p + 9]):
        t = (p + k) * passo
        x, y = 5 + (k % 3) * (cw + 5), 5 + (k // 3) * (ch + 5)
        img.paste(Image.open(q), (x, y))
        dr.rectangle((x, y, x + 150, y + 46), fill=(0, 0, 0)); dr.text((x + 8, y + 5), f'{t:6.1f} s', font=F, fill=(255, 230, 0))
    out = pasta / f'p{len(paginas) + 1:02d}.jpg'; img.save(out, quality=85); paginas.append(out)
cols = 5; esc = 0.5
pw, ph = int((cw * 3 + 20) * esc), int((ch * 3 + 20) * esc)
rows = (len(paginas) + cols - 1) // cols
g = Image.new('RGB', (cols * pw, rows * ph), (0, 0, 0))
for k, pg in enumerate(paginas):
    g.paste(Image.open(pg).resize((pw, ph)), ((k % cols) * pw, (k // cols) * ph))
g.save(unica, quality=80)
print(len(qs), 'quadros ·', len(paginas), 'pranchas ·', unica)
