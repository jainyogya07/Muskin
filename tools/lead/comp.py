import sys, numpy as np; sys.path.insert(0,'/home/user/Muskin/tools/art')
import human as H, wear as W
from PIL import Image
import scipy.sparse as sp, scipy.sparse.csgraph as cg
names=sys.argv[1:]
for n in names:
    fem='female' in n or 'dress' in n or 'skirt' in n
    h=H.Human(gender=0 if fem else 1, age=30, weight=.5, muscle=.45, height=1.66 if fem else 1.76, seed=3)
    d=W.wear(h,n); t=W.soup(d); V,F,UV=t['V'],t['F'],t['UV']; w=t['weld']
    N=w.max()+1; f=w[F]; A=sp.coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,1,1).ravel())),shape=(N,N)); k,lab=cg.connected_components(A,False); lf=lab[f[:,0]]
    im={k_:(Image.open(v).size if v else None) for k_,v in d['tex'].items()}
    print('==',n,'tris',len(F),'tex',im)
    ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2
    for c in range(k):
        m=lf==c; v=V[F[m]].reshape(-1,3); u=UV[F[m]].reshape(-1,2)
        if ar[m].sum()<.0008: continue
        print(f'   {c}: tris {m.sum()} area {ar[m].sum():.3f} z {v[:,2].min():.2f}..{v[:,2].max():.2f} x {v[:,0].min():.2f}..{v[:,0].max():.2f} uv {u.min(0).round(2)}..{u.max(0).round(2)}')
