"""python3 abo.py sheet OUT.jpg COLS "regex" [TYPE,TYPE] [skip] [n]   contact sheet of catalogue pictures; python3 abo.py find "regex" [types]"""
import pickle,sys,re,os,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
D="/tmp/claude-0/s/544605272764/scratchpad/dl/abo/"; ix=pickle.load(open(D+'ix.pkl','rb')); os.makedirs(D+'img',exist_ok=True)
def find(rx,types=None,neg=None):
    r=re.compile(rx,re.I); n=re.compile(neg,re.I) if neg else None; o=[]
    for v in ix.values():
        s=' '.join(str(v.get(k,'')) for k in ('name','mat','style','color','type'))
        if (not types or v['type'] in types) and r.search(s) and not (n and n.search(s)): o.append(v)
    seen=set(); q=[]
    for v in sorted(o,key=lambda v:(v['type'],v['name'])):
        k=v.get('img') or v['id']
        if k in seen: continue
        seen.add(k); q.append(v)
    return q
def pic(v):
    if 'img' not in v: return None
    p=D+'img/'+v['img'].replace('/','_')
    if not os.path.exists(p):
        try: urllib.request.urlretrieve("https://amazon-berkeley-objects.s3.amazonaws.com/images/small/"+v['img'],p)
        except Exception: return None
    try: return Image.open(p).convert('RGB')
    except Exception: return None
if __name__=="__main__":
    a=sys.argv[1:]
    if a[0]=='find':
        for v in find(a[1],a[2].split(',') if len(a)>2 and a[2] else None,a[3] if len(a)>3 else None): print(v['id'],v['type'],v['ext'],v['faces'],v['tex'],v['name'][:110],'|',v['color'][:20])
    else:
        out,cols=a[1],int(a[2]); l=find(a[3],a[4].split(',') if len(a)>4 and a[4] else None,a[7] if len(a)>7 else None); sk=int(a[5]) if len(a)>5 else 0; n=int(a[6]) if len(a)>6 else 60; print(len(l)); l=l[sk:sk+n]
        with ThreadPoolExecutor(12) as ex: ps=list(ex.map(pic,l))
        W=190; H=205; rows=-(-len(l)//cols); im=Image.new('RGB',(W*cols,H*rows),'white'); d=ImageDraw.Draw(im); f=ImageFont.load_default()
        for i,(v,p) in enumerate(zip(l,ps)):
            x,y=(i%cols)*W,(i//cols)*H
            if p: p.thumbnail((W-6,H-32)); im.paste(p,(x+(W-p.width)//2,y+2))
            d.text((x+3,y+H-28),v['id']+' '+'x'.join('%.1f'%e for e in v['ext']),fill='black',font=f); d.text((x+3,y+H-15),v['name'][-34:],fill=(90,90,90),font=f)
        im.save(out,quality=86)
