import subprocess, sys
from PIL import Image, ImageDraw
v, saida = sys.argv[1], sys.argv[2]; ts=[float(x) for x in sys.argv[3].split(',')]
ims=[]
for t in ts:
    o=subprocess.run(['ffmpeg','-loglevel','error','-ss',f'{t:.2f}','-i',v,'-frames:v','1','-vf','scale=240:-1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    import io; im=Image.open(io.BytesIO(o)).convert('RGB'); ImageDraw.Draw(im).text((5,5),f'{t:.1f}s',fill=(255,0,0)); ims.append(im)
w,h=ims[0].size; c=min(len(ims),8); r=-(-len(ims)//c)
s=Image.new('RGB',(w*c,h*r))
for k,im in enumerate(ims): s.paste(im,((k%c)*w,(k//c)*h))
s.save(saida)
