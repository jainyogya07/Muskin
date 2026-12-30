# quick geometry check of a place script: counts per node and a Cycles look. rk.py MODULE NAME OUT "cam|to|fov;…"
import sys; sys.path.insert(0,'/home/user/Muskin/tools/art'); sys.path.insert(0,'/tmp/claude-0/s/544605272764/scratchpad/work/lead')
import importlib, numpy as np, time; t=time.time(); M=importlib.import_module(sys.argv[1]); R=M.make(sys.argv[2]); import kit; print('built',round(time.time()-t,1)); n=0
for k,l in list(R.V.items())+[('L:'+k,l) for k,l in R.L.items()]: c=sum(len(g.F) for g in l); n+=c; print(f'{k}:{c}',end=' ')
print('total',n)
