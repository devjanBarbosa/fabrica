"""uso: varredura.py <video> <saida.jpg> [passo=0.5] -> folha com 1 quadro a cada passo s, com o tempo, 12 por linha."""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
v, out = sys.argv[1], sys.argv[2]; passo = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
d = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v],capture_output=True,text=True).stdout)
tmp = '/tmp/_varr'; subprocess.run(['rm','-rf',tmp]); subprocess.run(['mkdir','-p',tmp])
subprocess.run(['ffmpeg','-loglevel','error','-i',v,'-vf',f'fps=1/{passo},scale=150:266',f'{tmp}/%05d.png'])
import glob
fs = sorted(glob.glob(f'{tmp}/*.png')); F = ImageFont.truetype('/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Bold.ttf', 15)
C = 16; L = (len(fs) + C - 1) // C
o = Image.new('RGB', (150 * C, 266 * L), 'black')
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGB'); ImageDraw.Draw(im).text((3, 3), f'{i * passo:.1f}s', font=F, fill='yellow', stroke_width=2, stroke_fill='black')
    o.paste(im, ((i % C) * 150, (i // C) * 266))
o.save(out, quality=80); print(len(fs), 'quadros', o.size)
