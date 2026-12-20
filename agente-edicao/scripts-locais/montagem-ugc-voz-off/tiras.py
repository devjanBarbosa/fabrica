"""Uma linha por vídeo com 4 quadros (10%, 40%, 70%, 95%). Uso: python tiras.py <saida.jpg> <v1.mp4> ..."""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
saida, vids = sys.argv[1], sys.argv[2:]
linhas = []
for v in vids:
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v],capture_output=True,text=True).stdout)
    row = Image.new("RGB", (4*216, 384))
    for k, f in enumerate((0.1, 0.4, 0.7, 0.95)):
        t = Path(tempfile.mkstemp(suffix=".jpg")[1])
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{d*f:.2f}","-i",v,"-frames:v","1",str(t)])
        row.paste(Image.open(t).convert("RGB").resize((216,384)), (216*k,0)); t.unlink()
    ImageDraw.Draw(row).text((6,6), Path(v).stem, fill=(255,0,0))
    linhas.append(row)
out = Image.new("RGB", (4*216*((len(linhas)+1)//2), 384*2))
for i, r in enumerate(linhas):
    out.paste(r, (4*216*(i//2), 384*(i%2)))
out.save(saida, quality=80)
