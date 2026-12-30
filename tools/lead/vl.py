"""vl.py RAW.glb NODE MAT : arrays P (metres, z up), N, VL0"""
import json,struct,sys,numpy as np
def load(path):
    b=open(path,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; js=json.loads(b[20:20+n]); off=20+n+8
    def acc(i):
        a=js["accessors"][i]; v=js["bufferViews"][a["bufferView"]]; T={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8,5122:np.int16,5120:np.int8}[a["componentType"]]; k={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]; w=k*np.dtype(T).itemsize
        st=v.get("byteStride",0) or w; o=off+v.get("byteOffset",0)+a.get("byteOffset",0); r=np.frombuffer(b,np.uint8,count=st*(a["count"]-1)+w,offset=o)
        return np.lib.stride_tricks.as_strided(r,(a["count"],w),(st,1)).copy().view(T).reshape(a["count"],k)
    o={}
    for nd in js["nodes"]:
        if "mesh" not in nd: continue
        for p in js["meshes"][nd["mesh"]]["primitives"]: o[(nd.get("name"),js["materials"][p["material"]]["name"])]={**{k:acc(i) for k,i in p["attributes"].items()},"F":acc(p["indices"]).reshape(-1,3),"T":np.array(nd.get("translation",[0,0,0]))}
    return js,o
