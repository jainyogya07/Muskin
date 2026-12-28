import numpy as np, json, time, unicodedata
import onnxruntime as ort
from onx import *
from piper_tts.phonemize_espeak import EspeakPhonemizer
_P=EspeakPhonemizer()
_raw={}
def raw(v):
    if v not in _raw:
        b=open(path(v),'rb').read(); g,init,nodes,outs=parse(b)
        conv=[n['i'][1:] for n in nodes if n['op'] in('Conv','ConvTranspose')]
        ceil=[n['o'][0] for n in nodes if n['op']=='Ceil'][0]
        ids=json.load(open(path(v)+'.json'))['phoneme_id_map']
        _raw[v]=dict(b=b,g=g,init=init,nodes=nodes,conv=conv,ceil=ceil,ids=ids)
    return _raw[v]
def arr(m,k):
    d,dt,(s,e)=m['init'][k]; return np.frombuffer(m['b'][s:e],'<f4').reshape(d)
def enc(n):
    o=bytearray()
    while True:
        c=n&127; n>>=7
        o.append(c|(128 if n else 0))
        if not n: return bytes(o)
def build(mix, part=None):
    """mix {voice:weight}; part: optional dict prefix->mix override"""
    names=sorted(mix,key=lambda k:-mix[k]); A=raw(names[0]); buf=bytearray(A['b'])
    amap={}
    for i,c in enumerate(A['conv']):
        for j,k in enumerate(c): amap[k]=(i,j)
    for k,(d,dt,r) in A['init'].items():
        if dt!=1 or r is None or not d or np.prod(d)<2: continue
        m=mix
        lab=k
        acc=np.zeros(d,np.float64); W=0
        for v,w in m.items():
            if w==0: continue
            M=raw(v); kk=k
            if kk not in M['init'] and k in amap: i,j=amap[k]; kk=M['conv'][i][j]
            if kk not in M['init'] or M['init'][kk][0]!=d: 
                kk=None
            if kk is None: continue
            acc+=w*arr(M,kk); W+=w
        if W>0: buf[r[0]:r[1]]=(acc/W).astype('<f4').tobytes()
    s,e=A['g']; name=A['ceil'].encode(); vi=b'\x0a'+enc(len(name))+name
    g=bytes(buf[s:e])+b'\x62'+enc(len(vi))+vi
    old=len(enc(e-s)); tag=s-old-1
    return bytes(buf[:tag+1])+enc(len(g))+g+bytes(buf[e:]), A['ids']
class Voice:
    def __init__(s,mix,seed=1):
        s.bytes,s.ids=build(mix); s.reset(seed)
    def reset(s,seed):
        ort.set_seed(seed); o=ort.SessionOptions(); o.intra_op_num_threads=2; o.log_severity_level=3
        s.sess=ort.InferenceSession(s.bytes,o,providers=['CPUExecutionProvider'])
    def say(s,text,length=1.,noise=.667,nw=.8):
        out=[]
        for ph in _P.phonemize('hi',text):
            ids=[1,0]; idx=[('^',2)]
            for p in ph:
                if p in s.ids: ids+=list(s.ids[p])+[0]; idx.append((p,len(s.ids[p])+1))
            ids+=[2]; idx.append(('$',1))
            r=s.sess.run(None,{'input':np.array([ids],np.int64),'input_lengths':np.array([len(ids)],np.int64),'scales':np.array([noise,length,nw],np.float32)})
            y=r[0].squeeze().astype(np.float64); w=r[1].reshape(-1)
            t=0;al=[];q=0
            for p,n in idx:
                d=w[q:q+n].sum()*256; al.append((p,t/22050,(t+d)/22050)); t+=d; q+=n
            out.append((y,al))
        return out
