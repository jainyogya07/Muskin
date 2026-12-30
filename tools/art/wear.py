"""MakeHuman clothes, hair and shoes (CC0, npm ara3d-data, see mh.py) on our people (human.py): the same base mesh, so every piece finds its place on every body.
    d = wear(h, "outfit_male_casualsuit04") -> dict V (metres, z up, looks to +y), F quads, U, UV, w (our bones), tex {diffuse, normal}, hide (vertices of the base mesh under it), name"""
import numpy as np, human as H, mh


def wear(h, f, V=None):
    v0 = np.stack([-h.raw[:, 0], h.raw[:, 2], h.raw[:, 1]], -1) * 10 if V is None else V; m, a, _ = mh.pack(f"proxies/{f}.pack"); R = a["refs"].reshape(-1, 3); w = a["weights"].reshape(-1, 3); k = np.array([1 if e is None else abs(v0[e[0], c] - v0[e[1], c]) / e[2] for c, e in enumerate(m.get("scale") or [None] * 3)])
    v = (v0[R] * w[..., None]).sum(1) + a["offsets"].reshape(-1, 3) * k; W = H.max4(H.base()["W"]); W = (W[R] * np.clip(w, 0, None)[..., None]).sum(1); W /= np.maximum(W.sum(1, keepdims=True), 1e-6); n = a["faceSizes"].astype(int); o = np.r_[0, np.cumsum(n)[:-1]]; q = np.stack([o, o + 1, o + 2, np.where(n == 4, o + 3, o + 2)], 1)
    return dict(V=H._w(v), F=a["faceVerts"][q].astype(np.int64), U=a["faceUVs"][q].astype(np.int64), UV=a["uvs"].reshape(-1, 2), w=W, tex={k_: mh.ROOT + "textures/" + m["material"][k_] for k_ in ("diffuse", "normal") if m["material"].get(k_)}, hide=np.asarray(a.get("deleteVerts", np.zeros(0, int))).astype(int), mat=m["material"], name=m["id"])


def soup(d, part=None):
    """quads -> triangles whose corners are split along the uv seams: V F UV w src; same place = same number in weld"""
    t = mh.tris(d, part); t["weld"] = np.unique(t["src"], return_inverse=True)[1]; t.update(tex=d["tex"], name=d["name"], hide=d["hide"]); return t
