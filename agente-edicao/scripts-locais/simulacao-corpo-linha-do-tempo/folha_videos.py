import sys, subprocess, io
from PIL import Image, ImageDraw
out=sys.argv[1]; ids=sys.argv[2:]
w,h=200,356; ts=[0.2,1.2,2.2,2.9]
s=Image.new('RGB',(w*len(ts),h*len(ids)),'white'); d=ImageDraw.Draw(s)
for r,i in enumerate(ids):
    f=f'planos-videos/plano-{int(i):02d}.mp4'
    for c,t in enumerate(ts):
        b=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
        if b:
            im=Image.open(io.BytesIO(b)).convert('RGB').resize((w,h)); s.paste(im,(c*w,r*h))
    d.rectangle([0,r*h,40,r*h+22],fill='black'); d.text((4,r*h+4),str(i),fill='white')
s.save(out,quality=80)
