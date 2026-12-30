import json,re,urllib.request,os,collections
from concurrent.futures import ThreadPoolExecutor
B="https://smithsonian-open-access.s3-us-west-2.amazonaws.com/3d/"; D="/tmp/claude-0/s/544605272764/scratchpad/dl/si/"
ks=json.load(open(D+'keys.json')); ids={}
for k,s in ks: ids.setdefault(k.split('/')[1],{})[k.split('/',2)[2]]=s
P=D+'titles.json'; T=json.load(open(P)) if os.path.exists(P) else {}
def one(i):
    f=[n for n in ids[i] if n.endswith('scene.svx.json') and '/' not in n]
    if not f: return i,None
    try: d=json.loads(urllib.request.urlopen(B+i+'/'+f[0],timeout=20).read())
    except Exception as e: return i,None
    t=''; c=''
    for m in d.get('metas',[]):
        q=m.get('collection',{}); t=t or q.get('title') or (list(q.get('titles',{}).values()) or [''])[0]; c=c or q.get('edanRecordId') or q.get('edanRecordID') or ''
    return i,[t,c]
todo=[i for i in ids if i not in T]
with ThreadPoolExecutor(48) as ex:
    for i,t in ex.map(one,todo): T[i]=t
json.dump(T,open(P,'w')); print(len(T),sum(bool(v) for v in T.values()),collections.Counter((v or ['',''])[1].split(':')[0].split('_')[0] for v in T.values()).most_common(20))
