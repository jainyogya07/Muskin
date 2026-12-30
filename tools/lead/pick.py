"""pick.py RAW.glb "x,y,z,tx,ty,tz,fov" W H px,py [px,py…] : what does the ray through that pixel hit (metres, z up)"""
import sys,numpy as np; sys.path.insert(0,"/tmp/claude-0/s/544605272764/scratchpad/work/lead")
from vl import load
js,o=load(sys.argv[1]); c=np.array([float(x) for x in sys.argv[2].split(",")]); W,H=int(sys.argv[3]),int(sys.argv[4]); hide=[]
e=c[:3]; f=c[3:6]-e; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); t=np.tan(np.radians(c[6])/2)
for a in sys.argv[5:]:
    if a.startswith("-"): hide+=a[1:].split(","); continue
    x,y=[float(q) for q in a.split(",")]; d=f+r*((x/W*2-1)*t*W/H)+u*((1-y/H*2)*t); d/=np.linalg.norm(d); L=[]
    for (n,m),q in o.items():
        if n in hide: continue
        P=q["POSITION"]+q["T"]; P=np.c_[P[:,0],-P[:,2],P[:,1]]; T=P[q["F"]]; A=T[:,0]; e1=T[:,1]-A; e2=T[:,2]-A; h=np.cross(d,e2); det=(e1*h).sum(1); ok=np.abs(det)>1e-12; s=e-A; iu=(s*h).sum(1)/np.where(ok,det,1); k=np.cross(s,e1); iv=(k@d)/np.where(ok,det,1); tt=(e2*k).sum(1)/np.where(ok,det,1); g=ok&(iu>=-1e-6)&(iv>=-1e-6)&(iu+iv<=1+1e-6)&(tt>.02)
        for i in np.where(g)[0]: L.append((tt[i],n,m,(e+d*tt[i]).round(3).tolist(),"front" if det[i]>0 else "BACK", None if "_VL0" not in q else (q["_VL0"][q["F"][i]]).tolist()))
    print(a); [print("   %.3f %s %s %s %s %s"%z) for z in sorted(L,key=lambda z:z[0])[:6]]
