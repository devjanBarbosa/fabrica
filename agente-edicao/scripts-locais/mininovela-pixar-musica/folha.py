import sys,glob
from PIL import Image,ImageDraw,ImageFont
fs=sys.argv[2:]; out=sys.argv[1]
W,H=270,480; cols=6
rows=(len(fs)+cols-1)//cols
im=Image.new('RGB',(cols*W,rows*(H+30)),'white'); d=ImageDraw.Draw(im)
f=ImageFont.truetype('/Users/derickcarneiro/Documents/good-herb/ads/agente-edicao/fontes/Montserrat-wght.ttf',22)
for i,p in enumerate(fs):
    t=Image.open(p).convert('RGB'); t.thumbnail((W,H))
    x,y=(i%cols)*W,(i//cols)*(H+30); im.paste(t,(x,y+30)); d.text((x+5,y+2),p.split('/')[-1].replace('.png',''),font=f,fill='black')
im.save(out,quality=80)
