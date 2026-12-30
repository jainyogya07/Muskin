"""gl.py OUT.glb "python expression giving a Geo or a list of Geo" [setup code]   geometry without any room, for preview.py"""
import sys, numpy as np; out,ex=sys.argv[1:3]; setup=sys.argv[3] if len(sys.argv)>3 else ''; sys.path.insert(0,'/home/user/Muskin/tools/art'); sys.argv=['x']
from kit import *; from room import *; import props as P, props_bedroom as B, house as H, lux as X
from scan import Set, tint, gain; import cloth
exec(setup); r=eval(ex); r=r if isinstance(r,(list,tuple)) else [r]; g=merge(list(r)); w=weld(g); names=sorted(set(g.M)); mi=np.array([names.index(q) for q in g.M]); prims=[]
for i,m in enumerate(names):
    f=w["F"][mi==i]; u,inv=np.unique(f,return_inverse=True); p=w["P"][u]; n=w["N"][u]; prims.append(dict(node='g'+str(i),mat=m,lm=False,attr=dict(POSITION=np.stack([p[:,0],p[:,2],-p[:,1]],-1),NORMAL=np.stack([n[:,0],n[:,2],-n[:,1]],-1),TEXCOORD_0=np.stack([w["UV"][u][:,0],1-w["UV"][u][:,1]],-1)),idx=inv.reshape(-1,3),origin=[0,0,0]))
write_glb(out,prims,dict(name='x',lights=[])); print('raw',out,'tris',len(g.F),names)
