import sys; sys.path.insert(0,"/home/user/Muskin/tools/art")
import importlib, collections, numpy as np
f=sys.argv[1]; M=importlib.import_module(f); R=(M.corridor() if f=="corridor" else M.make(f)); c=collections.defaultdict(lambda:[0,0.,set()])
for kind,d in (("L",R.L),("V",R.V)):
    for n,l in d.items():
        for g in l:
            t=g.V[g.F]; a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
            for m in set(g.M): k=c[(kind,str(m))]; q=g.M==m; k[0]+=int(q.sum()); k[1]+=float(a[q].sum()); k[2].add(n)
for k,v in sorted(c.items(), key=lambda x:-x[1][1])[:40]: print(k, v[0], round(v[1],1), sorted(v[2])[:7])
print({k:v for k,v in R.meta.items() if k in ("box","levels","colors")}); print([(l["group"],l["kind"],l["power"],[round(float(q),2) for q in l["pos"]]) for l in R.lights])
