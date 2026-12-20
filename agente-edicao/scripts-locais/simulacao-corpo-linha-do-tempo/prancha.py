import sys
from PIL import Image, ImageDraw
ids=sys.argv[2:]; out=sys.argv[1]
w,h=300,533; cols=6; rows=(len(ids)+cols-1)//cols
s=Image.new('RGB',(w*cols,h*rows),'white'); d=ImageDraw.Draw(s)
import glob
for k,i in enumerate(ids):
    f=(glob.glob(f'plano-{int(i):02d}.*') or [None])[0]
    im=Image.open(f).convert('RGB').resize((w,h)); x,y=(k%cols)*w,(k//cols)*h
    s.paste(im,(x,y)); d.rectangle([x,y,x+50,y+30],fill='black'); d.text((x+5,y+5),str(i),fill='white')
s.save(out,quality=85)
