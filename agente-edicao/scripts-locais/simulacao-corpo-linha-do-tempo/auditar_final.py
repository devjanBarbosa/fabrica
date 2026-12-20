import json, subprocess, sys
from PIL import Image, ImageDraw
F=sys.argv[1]; out=sys.argv[2]
P=json.load(open("planos.json"))["planos"]
w,h=150,267
tmp="/private/tmp/claude-501/-Users-derickcarneiro-Documents-good-herb/8de94f5e-e1fb-4e63-a4a0-c966474b5da2/scratchpad/aq"
import os; os.makedirs(tmp,exist_ok=True)
# extrai todos os quadros a 10 fps uma vez (rápido)
subprocess.run(["ffmpeg","-v","error","-y","-i",F,"-vf",f"fps=10,scale={w}:{h}",f"{tmp}/f%05d.jpg"])
per=11
for parte in range(0,len(P),per):
    sub=P[parte:parte+per]
    s=Image.new("RGB",(w*6,h*len(sub)),"white"); d=ImageDraw.Draw(s)
    for r,p in enumerate(sub):
        for c in range(6):
            t=p["inicio_s"]+0.03+(p["duracao_s"]-0.1)*c/5
            n=int(t*10)+1
            f=f"{tmp}/f{n:05d}.jpg"
            if os.path.exists(f): s.paste(Image.open(f),(c*w,r*h))
        d.rectangle([0,r*h,26,r*h+14],fill="black"); d.text((3,r*h+1),str(p["id"]),fill="white")
    s.save(f"{out}{parte//per}.jpg",quality=82)
