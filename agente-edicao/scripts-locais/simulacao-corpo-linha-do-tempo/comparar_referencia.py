"""Folha 'referência × nossa': 6 momentos, referência em cima, nossa embaixo."""
import subprocess, io, sys
from PIL import Image, ImageDraw, ImageFont
R="../../research/swipe-file/"
NUV=R+"trynuvel.com/videos/182335719.mp4"; OLV=R+"tryolvexa.com/videos/210051410.mp4"
NOSSA=sys.argv[1]; OUT=sys.argv[2]
M=[("Gancho com título", NUV,1.5, 1.5),
   ("Plano de pessoa", NUV,48.0, 17.4),
   ("Macro do nervo", NUV,58.0, 39.0),
   ("Split DAY 1 / DAY 90", OLV,1.0, 59.6),
   ("Oferta e garantia", NUV,71.0, 82.5),
   ("Fecho", OLV,84.0, 87.2)]
w,h=300,533
F=ImageFont.truetype("fontes/Ubuntu-B.ttf",22); F2=ImageFont.truetype("fontes/Ubuntu-B.ttf",15)
s=Image.new("RGB",(w*len(M),h*2+90),"white"); d=ImageDraw.Draw(s)
def q(f,t):
    b=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i",f,"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB").resize((w,h))
for k,(nome,ref,tr,tn) in enumerate(M):
    s.paste(q(ref,tr),(k*w,40)); s.paste(q(NOSSA,tn),(k*w,40+h+50))
    d.text((k*w+8,8),nome,font=F,fill="black")
    d.text((k*w+8,40+h+12),("Nuvel" if ref==NUV else "Olvexa")+": referência (cima) / nossa v4 (baixo)",font=F2,fill=(90,90,90))
s.save(OUT,quality=88)
