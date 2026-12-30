import urllib.request,re,json,sys,os
from concurrent.futures import ThreadPoolExecutor
B="https://smithsonian-open-access.s3-us-west-2.amazonaws.com/"; D="/tmp/claude-0/s/544605272764/scratchpad/dl/si/"
def get(u): return urllib.request.urlopen(u,timeout=40).read()
def lst(prefix,delim="",tok=None,out=None):
    out=[] if out is None else out; u=B+"?list-type=2&prefix="+prefix+(("&delimiter="+delim) if delim else "")+(("&continuation-token="+urllib.request.quote(tok,safe='')) if tok else ""); x=get(u).decode(); out.append(x)
    m=re.search(r"<NextContinuationToken>([^<]*)<",x); return lst(prefix,delim,m[1],out) if m else out
if not os.path.exists(D+'keys.json'):
    ks=[]
    for x in lst("3d/"):
        for k,s in re.findall(r"<Key>([^<]*)</Key>.*?<Size>(\d+)</Size>",x): ks.append((k,int(s)))
    json.dump(ks,open(D+'keys.json','w'))
ks=json.load(open(D+'keys.json')); ids={}
for k,s in ks: ids.setdefault(k.split('/')[1],[]).append((k.split('/',2)[2],s))
print(len(ks),len(ids)); i=list(ids)[5]; print(i,ids[i][:30]); import collections; print(collections.Counter(k.rsplit('.',1)[-1] for k,_ in ks).most_common(20))
