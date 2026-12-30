"""read a glb: arrays(name) -> {material: {attr: array, idx}} , extras"""
import json, struct, numpy as np
T={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; N=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def load(f):
    b=open(f,"rb").read(); jl=struct.unpack("<I",b[12:16])[0]; j=json.loads(b[20:20+jl]); d=b[20+jl+8:]
    def acc(i):
        a=j["accessors"][i]; v=j["bufferViews"][a["bufferView"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); n=N[a["type"]]; t=T[a["componentType"]]; st=v.get("byteStride",0)
        if st and st!=n*np.dtype(t).itemsize: return np.stack([np.frombuffer(d,t,n,o+k*st) for k in range(a["count"])])
        return np.frombuffer(d,t,a["count"]*n,o).reshape(-1,n)
    out={}
    for m in j["meshes"]:
        for p in m["primitives"]: k_=j["materials"][p["material"]]["name"]; out[k_ if k_ not in out else k_+"+"]={**{k:acc(i) for k,i in p["attributes"].items()},"idx":acc(p["indices"]).reshape(-1,3)}
    return out,j.get("extras",{}),j
