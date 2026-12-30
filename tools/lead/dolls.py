import sys; sys.path.insert(0, "/home/user/Muskin/tools/art")
import mini as MI, numpy as np
from kit import *
from scipy.optimize import minimize
RAW = "/tmp/claude-0/s/544605272764/scratchpad/raw"
def bent(up=False):
    t = dict(hips=(-34, 0, 0), spine1=(-10, 0, 0), spine2=(-9, 0, 0), chest=(-6, 0, 0), neck=(6, 0, 0), head=(16, 0, 4), thighL=(38, 0, 3), thighR=(30, 0, -3), shinL=(-6, 0, 0), shinR=(-2, 0, 0), footL=(2, 0, 4), footR=(6, 0, -4)) if not up else dict(hips=(2, 0, 0), spine1=(5, 0, 0), spine2=(6, 0, 0), chest=(6, 0, 0), neck=(22, 0, 0), head=(28, 0, -4), thighL=(-2, 0, 3), thighR=(2, 0, -3), shinL=(-3, 0, 0), shinR=(-6, 0, 0))
    _, J = MI.pose(RAW + "/double.glb", t); f = min(J["footL"][2], J["footR"][2]); tgt = {}
    if not up:
        c = (J["footL"] + J["footR"]) / 2; tgt = dict(L=c + [-.30, .40, .80 - .09], R=c + [.30, .40, .80 - .09])
        for s in "LR":
            sg = -1 if s == "L" else 1; b = {"L": "handL", "R": "handR"}[s]
            def cost(x): q = dict(t); q["arm" + s] = x[:3]; q["fore" + s] = (x[3], 0, x[4]); J2 = joints(q); return ((J2[b] - tgt[s] - [0, 0, .06]) ** 2).sum() * 400 + (np.asarray(x) ** 2).sum() * 2e-5
            r = minimize(cost, [40, 20 * sg, 0, 20, 0], method="Nelder-Mead", options=dict(maxiter=500)); t["arm" + s] = tuple(r.x[:3]); t["fore" + s] = (r.x[3], 0, r.x[4]); t["hand" + s] = (-40, 0, 0); print(s, r.fun, r.x.round(1))
    return t
_J = {}
def joints(turn):
    from human import rot
    import json, struct
    if not _J:
        b = open(RAW + "/double.glb", "rb").read(); n = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + n]); _J["N"] = js["nodes"]; _J["par"] = {c: i for i, q in enumerate(js["nodes"]) for c in q.get("children", [])}
    N, par = _J["N"], _J["par"]; z = lambda a: np.array([a[0], -a[2], a[1]]); W = {}; rest = {}
    def at(i):
        if i not in rest: rest[i] = z(np.array(N[i].get("translation", [0, 0, 0]), float)) + (at(par[i]) if i in par else 0)
        return rest[i]
    def mat(i):
        if i in W: return W[i]
        R = np.eye(4); q = turn.get(N[i].get("name"))
        if q is not None: r = rot(q[:3]); R[:3, :3] = r; R[:3, 3] = at(i) - r @ at(i)
        W[i] = (mat(par[i]) @ R) if i in par else R; return W[i]
    return {q["name"]: (mat(i) @ np.r_[at(i), 1])[:3] for i, q in enumerate(N) if i in par or q.get("children")}
def me(up=False):
    t = bent(up); g, J = MI.pose(RAW + "/double.glb", t); g = MI.shrink(g, .004); m = merge(g); m.V[:, 2] -= m.V[:, 2].min(); print({k: v.round(2).tolist() for k, v in J.items() if k in ("head", "handL", "handR", "footL", "hips")}, m.tris, {k: tuple(np.round(v, 1)) for k, v in t.items()}); return m
