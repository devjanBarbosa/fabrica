"""seis_quadros.py <saida.jpg> v1.mp4 v2.mp4 ... : 6 quadros por clipe, uma linha por clipe."""
import sys, subprocess, tempfile
from PIL import Image, ImageDraw
out, vs = sys.argv[1], sys.argv[2:]
W, H = 200, 356
linhas = []
for v in vs:
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v],capture_output=True,text=True).stdout)
    row = Image.new("RGB", (W*6, H), "black")
    for k in range(6):
        t = d * (k + 0.5) / 6
        f = tempfile.mktemp(suffix=".jpg")
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",v,"-frames:v","1","-vf",f"scale={W}:{H}",f])
        try: row.paste(Image.open(f), (k*W, 0))
        except Exception: pass
    ImageDraw.Draw(row).text((4,4), v.split("/")[-1], fill=(255,0,0))
    linhas.append(row)
c = Image.new("RGB", (W*6, H*len(linhas)))
for i, r in enumerate(linhas): c.paste(r, (0, i*H))
c.save(out, quality=80)
