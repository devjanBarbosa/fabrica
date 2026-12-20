import sys, subprocess, io
from PIL import Image, ImageDraw
out=sys.argv[1]; arqs=sys.argv[2:]
w,h=180,320; n=6
s=Image.new('RGB',(w*n,h*len(arqs)),'white'); d=ImageDraw.Draw(s)
for r,f in enumerate(arqs):
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    for c in range(n):
        t=0.05+(dur-0.15)*c/(n-1)
        b=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
        if b: s.paste(Image.open(io.BytesIO(b)).convert('RGB').resize((w,h)),(c*w,r*h))
    d.rectangle([0,r*h,120,r*h+14],fill='black'); d.text((3,r*h+1),f.split('/')[-1][:18],fill='white')
s.save(out,quality=85)
