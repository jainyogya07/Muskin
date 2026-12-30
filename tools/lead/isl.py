"""isl.py ID…: loose pieces of a scan (welded by place): box, triangles"""
import sys, json, numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
S='/tmp/claude-0/s/544605272764/scratchpad/scan/m/'
for k in sys.argv[1:]:
    j=json.load(open(f'{S}{k}/m.json')); b=open(f'{S}{k}/m.bin','rb').read(); print(k)
    for pi,p in enumerate(j['prims']):
        P=np.frombuffer(b,np.float32,p['n']*3,p['P']).reshape(-1,3); I=np.frombuffer(b,np.uint32,p['t']*3,p['I']).reshape(-1,3); V=np.stack([P[:,0],-P[:,2],P[:,1]],-1)
        _,w=np.unique(np.round(V/1e-4),axis=0,return_inverse=True); w=w.ravel(); F=w[I]; n=w.max()+1; e=np.r_[F[:,[0,1]],F[:,[1,2]]]; c,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),directed=False); fl=l[F[:,0]]; vl=l[w]
        o=np.argsort(-np.bincount(fl,minlength=c))
        for q in o[:16]: m=vl==q; print('  p%d #%d'%(pi,q),'tris',(fl==q).sum(),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%tuple(np.stack([V[m].min(0),V[m].max(0)],1).ravel()))
