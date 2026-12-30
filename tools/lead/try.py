import sys, time, numpy as np; sys.path.insert(0,"/home/user/Muskin/tools/art")
import importlib, dressing as D
for f in sys.argv[1:]:
    M=importlib.import_module(f); t=time.time(); R=(M.corridor() if f=="corridor" else M.make(f)); n0=sum(len(g.F) for d in (R.L,R.V) for l in d.values() for g in l); getattr(D,f)(R); n1=sum(len(g.F) for d in (R.L,R.V) for l in d.values() for g in l); print(f, n0, "->", n1, round(time.time()-t), "s", flush=True)
