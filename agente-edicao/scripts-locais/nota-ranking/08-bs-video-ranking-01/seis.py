"""uso: seis.py <saida.jpg> <video> [<video>...]  -> 6 quadros por vídeo, 300 px de largura, uma linha por vídeo, com tempo."""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
out, vids = sys.argv[1], sys.argv[2:]
F = ImageFont.truetype('/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Ubuntu-Bold.ttf', 22)
rows = []
for v in vids:
    d = float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v],capture_output=True,text=True).stdout)
    fr = []
    for k in range(6):
        t = d * (k + 0.5) / 6
        subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{t:.2f}','-i',v,'-frames:v','1','-vf','scale=300:-2','/tmp/_q.png'])
        im = Image.open('/tmp/_q.png').convert('RGB'); ImageDraw.Draw(im).text((8,8), f"{v.split('/')[-1]} {t:.1f}s", font=F, fill='yellow', stroke_width=2, stroke_fill='black'); fr.append(im)
    r = Image.new('RGB', (300*6, fr[0].height))
    for k, im in enumerate(fr): r.paste(im, (300*k, 0))
    rows.append(r)
o = Image.new('RGB', (1800, sum(r.height for r in rows)))
y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(out, quality=85)
