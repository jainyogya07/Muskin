import sys, time; sys.path.insert(0,'/home/user/Muskin/tools/art'); sys.argv=['x']
import importlib, numpy as np
m=importlib.import_module(sys.argv[0] if 0 else 'suite'); t=time.time(); R=m.make('suite'); tot={}
for k,D in (('L:',R.L),('V:',R.V)):
    for n,l in D.items(): tot[k+n]=sum(len(g.F) for g in l)
print(round(time.time()-t,1),'s total',sum(tot.values())); print(tot)
