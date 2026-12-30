import json,struct,numpy as np,sys
def load(f):
    b=open(f,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); B=b[20+l+8:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; T={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(B,T,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    return j,acc
for f,mat in [(sys.argv[1],sys.argv[2])]:
    j,acc=load(f)
    for m in j['meshes']:
        for p in m['primitives']:
            if j['materials'][p['material']]['name']!=mat: continue
            A=p['attributes']; print(A.keys()); V=acc(A['POSITION']).astype(float); N=acc(A['NORMAL']).astype(float); F=acc(p['indices']).reshape(-1,3); fid=acc(A['_FID']); UV=acc(A['TEXCOORD_0'])
            for e in (0,1):
                k=fid[F[:,0],1]>.5; k = k if e else ~k; G=F[k]; fn=np.cross(V[G[:,1]]-V[G[:,0]],V[G[:,2]]-V[G[:,0]]); d=(fn*N[G].mean(1)).sum(1); print('eye' if e else 'skin',len(G),'agree',(d>0).mean())
            k=fid[:,1]>.5; i=np.round(fid[k,0]*16); print(np.unique(i,return_counts=True)); print('uv',UV[k].min(0),UV[k].max(0)); 
            v=V[k][i==6]; n=N[k][i==6]; c=v.mean(0); print('normals outward', ((v-c)*n).sum(1).mean(), v.min(0), v.max(0))
            V6=V[k][i==6]; X=V6[:,0]; s=X>X.mean(); q=V6[s]; nn=N[k][i==6][s]; uu=UV[k][i==6][s]; c=(q.min(0)+q.max(0))/2; print('one eye size',np.ptp(q,0),'outward',(((q-c)*nn).sum(1)>0).mean()); a=np.argsort(q[:,2])[:6]; print('front z verts uv',uu[a].round(3)); a=np.argsort(-q[:,2])[:4]; print('back',uu[a].round(3)); kk=np.flatnonzero(k)[i==6][s]; SK=~k; near=np.abs(V[SK]-c).max(1)<.03; print('eye z range',q[:,2].min(),q[:,2].max(),'skin near z',V[SK][near][:,2].min(),V[SK][near][:,2].max())
