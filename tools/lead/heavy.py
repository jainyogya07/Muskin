import sys; sys.path.insert(0,"/home/user/Muskin/tools/art")
import importlib, dressing as D
f=sys.argv[1]; M=importlib.import_module(f); R=(M.corridor() if f=="corridor" else M.make(f)); getattr(D,f)(R); q=[]
for n,l in R.V.items():
    for g in l: q.append((len(g.F), n, sorted(set(g.M))[:3], g.V.mean(0).round(2).tolist(), (g.V.max(0)-g.V.min(0)).round(2).tolist()))
for a in sorted(q,key=lambda x:-x[0])[:int(sys.argv[2])]: print(a)
