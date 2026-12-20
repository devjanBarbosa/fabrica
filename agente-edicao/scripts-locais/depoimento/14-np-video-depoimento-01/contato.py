import sys
from PIL import Image, ImageDraw
fs=sys.argv[2:]; th=[Image.open(f).convert("RGB").resize((360,640)) for f in fs]
c=Image.new("RGB",(360*6,640*((len(th)+5)//6)),"white")
for i,(f,t) in enumerate(zip(fs,th)):
    ImageDraw.Draw(t).text((8,8),f.split("/")[-1],fill=(255,0,0)); c.paste(t,((i%6)*360,(i//6)*640))
c.save(sys.argv[1],quality=80)
