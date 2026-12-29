"""python tools/art/arms.py OUTDIR [tex]   Muskin's arms for the first person view: hands (skin set muskin_hand), sleeves of the wet jacket, whole skeleton so that rig.js can pose them"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human as H, room as RM
from kit import *
from framehead import geo_prims, wide, NB, BI, TEX
from scipy.spatial import cKDTree
from PIL import Image


def main():
    out = sys.argv[1]; h = H.Human(gender=1, age=27, seed=215, expr=False); J = h.J; nodes = []; sk = H.skeleton(J); nb = len(H.BONES); bd = h.pick("body"); tr = cKDTree(bd.V); prims = []
    for s in "LR":
        hd = H.own_uv(H.part(h, "hand" + s)); 
        if s == "L" and "tex" in sys.argv: maps = H.skin(hd, 1024, tone=.52, extra=dict(veins=.35, dirt=.25)); [Image.fromarray(a).save(f"{TEX}/muskin_hand_{q}.png") for a, q in zip(maps, "anr")]
        hd = H.subdivide(hd, 1); print("hand", s, hd.tris, hd.UV.min(0), hd.UV.max(0)); prims += H.to_prims(hd, "arms", {"body": "muskin_hand"}, morphs=False)
        a, b, c = J["arm" + s], J["fore" + s], J["hand" + s]; sg = -1 if s == "L" else 1; d0 = (b - a) / np.linalg.norm(b - a); d1 = (c - b) / np.linalg.norm(c - b); path = catmull(np.array([a + d0 * .02, (a + b) / 2, b, (b + c) / 2, c - d1 * .012]), 10); n = len(path); t = np.linspace(0, 1, n); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T, [0, 1, 0]); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(T, u); k = 28; f = np.linspace(0, 2 * np.pi, k + 1)
        r = np.interp(t, [0, .3, .5, .58, .8, .93, 1], [.068, .062, .056, .058, .050, .044, .046]); wr = .0042 * np.sin(t[:, None] * 120 + 2.2 * np.sin(f * 2 + 1) + np.sin(f * 5)) * (np.exp(-((t - .52) / .10) ** 2) + .30 + .8 * np.exp(-((t - .90) / .07) ** 2))[:, None] * (.55 + .45 * np.cos(f - 1)); rr = r[:, None] + wr; ring = lambda R_, i: path[i] + R_[:, None] * (np.cos(f)[:, None] * u[i] + np.sin(f)[:, None] * v[i])
        V = [ring(rr[i], i) for i in range(n)]; cuff = [ring(rr[-1] + .0035, -4), ring(rr[-1] + .0045, -3), ring(rr[-1] + .0045, -1), ring(rr[-1] + .002, -1), ring(rr[-1] - .006, -1), ring(rr[-1] - .009, -3), ring(rr[-1] - .010, -5)]; V = np.array(V + cuff); L = np.r_[t * .56, [.50, .515, .56, .564, .57, .58, .60]]
        g = Geo(V, grid_faces(len(V), k + 1), np.stack([np.repeat((f * .055)[None], len(V), 0), np.repeat(L[:, None], k + 1, 1)], -1) / .5, "jacket_wet", 65); t3 = g.V[g.F]; cn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); mid = t3.mean(1); j = cKDTree(path).query(mid)[1]; m = 2 * (n - 1) * k
        if (cn[:m] * (mid - path[j])[:m]).sum() < 0: g.flip()
        def wf(p): d, q = tr.query(p, 5); w = 1 / (d + .003) ** 2; return wide((bd.W[q] * w[..., None]).sum(1) / w.sum(1)[:, None])
        prims += geo_prims(g, wf, "arms")
    RM.write_glb(f"{out}/arms.glb", prims, dict(name="arms", eye=[float(x) for x in (J["eyeL"] + J["eyeR"]) / 2]), skins=sk); print("tris", sum(len(p["idx"]) for p in prims))


main()
