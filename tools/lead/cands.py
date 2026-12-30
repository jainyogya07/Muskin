import sys, os
from PIL import Image, ImageDraw
out, C, *fs = sys.argv[1:]; C=int(C); W=460; rows=-(-len(fs)//C); im=Image.new('RGB',(C*W,rows*(W+14))); d=ImageDraw.Draw(im)
for i,f in enumerate(fs):
    a=Image.open(f).convert('RGB'); a=a.resize((W-4,int((W-4)*a.height/a.width)),Image.LANCZOS).crop((0,0,W-4,W-4)); x,y=i%C*W,i//C*(W+14); im.paste(a,(x,y+13)); d.text((x+2,y),os.path.basename(f)[:40],fill='#ff6')
im.save(out,quality=88)
