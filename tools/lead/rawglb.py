"""rawglb.py MODULE NAME OUT.glb : geometry of a room without any baking (for tools/art/preview.py)"""
import sys, time; sys.path.insert(0,'/home/user/Muskin/tools/art'); mod,name,out=sys.argv[1:4]; sys.argv=['x']
import importlib, numpy as np
import room as RM
from room import *
m=importlib.import_module(mod); t=time.time(); R=m.make(name); prims=[]
for D,lm in ((R.L,True),(R.V,False)):
    for node,l in D.items():
        g=merge(l); w=weld(g); names=sorted(set(g.M)); mi=np.array([names.index(q) for q in g.M]); o=np.array(R.origin.get(node,[0,0,0]),np.float32)
        for i,mm_ in enumerate(names):
            f=w["F"][mi==i]; u,inv=np.unique(f,return_inverse=True); p=w["P"][u]-o; n=w["N"][u]
            prims.append(dict(node=node+('' if not lm else '_L'),mat=mm_,lm=False,attr=dict(POSITION=np.stack([p[:,0],p[:,2],-p[:,1]],-1),NORMAL=np.stack([n[:,0],n[:,2],-n[:,1]],-1),TEXCOORD_0=np.stack([w["UV"][u][:,0],1-w["UV"][u][:,1]],-1)),idx=inv.reshape(-1,3),origin=[o[0],o[2],-o[1]]))
R.meta["lights"]=[dict(kind=l["kind"],pos=[float(q) for q in l["pos"]],power=float(l["power"]),group=l["group"],**({"dir":[float(q) for q in l["dir"]]} if "dir" in l else {}),**({"size":[float(q) for q in l["size"]]} if "size" in l else {}),**({"r":float(l["r"])} if "r" in l else {})) for l in R.lights]
write_glb(out,prims,dict(R.meta,name=name)); print('raw',out,'prims',len(prims),'tris',sum(len(p['idx']) for p in prims),round(time.time()-t,1),'s')
