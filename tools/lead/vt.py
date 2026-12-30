import sys; sys.path.insert(0,'/home/user/Muskin/tools/art'); import cloth as C, numpy as np
def vol(V,F): T=C.tri(F); a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; return np.einsum('ij,ij->i',a,np.cross(b,c)).sum()/6
for target,stiff,n in ((.034,160,24),(.017,160,24),(.034,20,24)):
    s=C.Sim(); s.sc.gravity=(0,0,0); V,F,UV,S,*_=C.bag(.66,.62,n,22,.03); o=s.cloth(V,F,mass=.05,vol=target,stiff=stiff,tens=14,comp=14,bend=.15,selfc=False,q=5,air=10); print('start',vol(V,F),o.modifiers[0].settings.target_volume,o.modifiers[0].settings.use_pressure_volume)
    for f in range(1,61):
        s.sc.frame_set(f)
        if f%12==0: r=s.read(o); print(f,round(vol(r,F),4),np.round(r.max(0)-r.min(0),2))
