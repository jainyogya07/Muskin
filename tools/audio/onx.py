import numpy as np, struct
D='/tmp/claude-0/s/544605272764/scratchpad/dl/tts/'
def path(v): return f'{D}vits-piper-hi_IN-{v}-medium/hi_IN-{v}-medium.onnx'
def vint(b,i):
    r=s=0
    while True:
        c=b[i]; i+=1; r|=(c&127)<<s; s+=7
        if c<128: return r,i
def fields(b,i,e):
    while i<e:
        k,i=vint(b,i); f,w=k>>3,k&7
        if w==0: v,i=vint(b,i); yield f,w,v,None
        elif w==1: yield f,w,i,i+8; i+=8
        elif w==5: yield f,w,i,i+4; i+=4
        elif w==2:
            n,i=vint(b,i); yield f,w,i,i+n; i+=n
        else: raise ValueError(w)
def parse(b):
    g=[(s,e) for f,w,s,e in fields(b,0,len(b)) if f==7][0]
    init={}; nodes=[]; outs=[]
    for f,w,s,e in fields(b,*g):
        if f==5:
            dims=[];name=None;raw=None;dt=None
            for f2,w2,s2,e2 in fields(b,s,e):
                if f2==1:
                    if w2==0: dims.append(s2)
                    else:
                        i=s2
                        while i<e2: v,i=vint(b,i); dims.append(v)
                elif f2==2: dt=s2
                elif f2==8: name=bytes(b[s2:e2]).decode()
                elif f2==9: raw=(s2,e2)
            init[name]=(dims,dt,raw)
        elif f==1:
            n=dict(i=[],o=[],name='',op='',a={})
            for f2,w2,s2,e2 in fields(b,s,e):
                if f2==1: n['i'].append(bytes(b[s2:e2]).decode())
                elif f2==2: n['o'].append(bytes(b[s2:e2]).decode())
                elif f2==3: n['name']=bytes(b[s2:e2]).decode()
                elif f2==4: n['op']=bytes(b[s2:e2]).decode()
                elif f2==5: n['a'][s2]=e2
            nodes.append(n)
        elif f==12: outs.append(bytes(b[s:e]))
    return g,init,nodes,outs
