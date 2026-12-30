import sys, time, importlib; sys.path.insert(0,'/home/user/Muskin/tools/art')
import os; os.environ.setdefault("TEXDIR","/tmp/claude-0/s/544605272764/scratchpad/tex")
t=time.time(); m=importlib.import_module(sys.argv[1]); R=m.make(sys.argv[2]) if hasattr(m,'make') else None
if len(sys.argv)>3:
    import dressing as DM; R=getattr(DM,sys.argv[3])(R)
T={}
for d in (R.L,R.V):
    for n,l in d.items(): T[n]=T.get(n,0)+sum(g.tris for g in l)
print('built',round(time.time()-t,1),'tris',sum(T.values()),'minus alt',sum(T[n] for n,k in R.alt.items() if k)); print(sorted(T.items(),key=lambda q:-q[1])[:30])
