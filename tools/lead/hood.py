import sys; sys.path.insert(0,'/home/user/Muskin/tools/art')
import numpy as np, kitchen
from kit import *
R=kitchen.make('kitchen')
import bpy
n=0
for d in (R.L,R.V):
    for nn,l in d.items():
        for g in l:
            if not len(g.F): continue
            lo,hi=g.V.min(0),g.V.max(0)
            if lo[2]>1.85 and hi[2]<3.5 and hi[0]<-2.2 and lo[1]>1.8 and hi[1]<4.8:
                t=g.V[g.F]; N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); print(nn,set(g.M),np.round(lo,2),np.round(hi,2),'sumN',np.round(N.sum(0),3), 'outward x>0 share', np.round((N[:,0]>1e-6).mean(),2), 'down', np.round((N[:,2]<-1e-6).mean(),2))
print('----')
import turn as T
src=open('/home/user/Muskin/tools/art/turn.py').read().replace("    do = np.where(","    dbg(G, own, tri, cid, fr, bk)\n    do = np.where(")
def dbg(G,own,tri,cid,fr,bk):
    for i,(n,g) in enumerate(G):
        lo,hi=g.V.min(0),g.V.max(0)
        if lo[2]>1.85 and hi[2]<3.5 and hi[0]<-2.2 and lo[1]>1.8 and hi[1]<4.8:
            for c in np.unique(cid[own==i]): print(n,set(g.M),np.round(lo,2),np.round(hi,2),'front',fr[c],'back',bk[c],'tris',(cid==c).sum())
T.__dict__['dbg']=dbg; exec(compile(src.split('if __name__')[0],'turn','exec'),T.__dict__); T.turn(R,dry=True)
