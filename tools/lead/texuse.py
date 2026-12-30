"""which colour textures do the packed models use, and how many triangles wear them -> sheet"""
import json, struct, glob, re, os, sys, collections
from PIL import Image, ImageDraw
R='/home/user/Muskin/'; T='/tmp/claude-0/s/544605272764/scratchpad/tex/'; D={}
for f in glob.glob(R+'src/data/mat/*.json'): D.update(json.load(open(f)))
use=collections.Counter(); where=collections.defaultdict(set)
for f in glob.glob(R+'public/m/*.glb'):
    b=open(f,'rb').read(20+4); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(open(f,'rb').read(20+n)[20:]); 
    for m in j.get('meshes',[]):
        for p in m['primitives']:
            nm=j['materials'][p['material']].get('name','?') if 'material' in p else '?'; k=j['accessors'][p['indices']]['count']//3 if 'indices' in p else 0
            for q in re.split(r'[+~^]',nm):
                t=D.get(q,{}).get('tex',q); use[t]+=k; where[t].add(os.path.basename(f)[:-4])
names=[t for t,_ in use.most_common() if os.path.exists(T+t+'_a.png')]
print(len(names),'textures'); print([t for t in use if not os.path.exists(T+t+'_a.png')])
W=190; C=14; rows=-(-len(names)//C); im=Image.new('RGB',(C*W,rows*(W+14))); d=ImageDraw.Draw(im)
for i,t in enumerate(names):
    a=Image.open(T+t+'_a.png').convert('RGB'); a=a.resize((W-4,max(1,int((W-4)*a.height/a.width))),Image.BOX).crop((0,0,W-4,W-4)); x,y=i%C*W,i//C*(W+14); im.paste(a,(x,y+13)); d.text((x+2,y),f'{t} {len(where[t])}',fill='#ff6')
im.save(sys.argv[1],quality=88); print(im.size)
