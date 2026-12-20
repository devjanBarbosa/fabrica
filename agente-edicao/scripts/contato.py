"""Folha de contato: python contato.py <saida.jpg> <altura> <img1> <img2> ... (aceita mp4: pega o quadro do meio)."""
import sys, subprocess, tempfile
from PIL import Image, ImageDraw
out, h, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = []
for f in fs:
    if f.endswith(".mp4"):
        t = tempfile.mktemp(suffix=".png")
        d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(d/2),"-i",f,"-frames:v","1",t]); f2 = t
    else:
        f2 = f
    i = Image.open(f2).convert("RGB"); i = i.resize((int(i.width*h/i.height), h)); 
    ImageDraw.Draw(i).text((6, 6), f.split("/")[-1][:28], fill=(255, 0, 0)); ims.append(i)
c = Image.new("RGB", (sum(i.width for i in ims), h), "white"); x = 0
for i in ims: c.paste(i, (x, 0)); x += i.width
c.save(out, quality=85)
