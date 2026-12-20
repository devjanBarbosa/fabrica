import subprocess, sys, io
from PIL import Image, ImageDraw
v, saida, passo, crop = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v],capture_output=True,text=True).stdout)
ims=[]; t=0.2
while t<d:
    o=subprocess.run(['ffmpeg','-loglevel','error','-ss',f'{t:.2f}','-i',v,'-frames:v','1','-vf',f'crop={crop},scale=200:-1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    im=Image.open(io.BytesIO(o)).convert('RGB'); ImageDraw.Draw(im).text((3,3),f'{t:.0f}',fill=(255,0,0)); ims.append(im); t+=passo
w,h=ims[0].size; c=10; r=-(-len(ims)//c)
s=Image.new('RGB',(w*c,h*r))
for k,im in enumerate(ims): s.paste(im,((k%c)*w,(k//c)*h))
s.save(saida)
