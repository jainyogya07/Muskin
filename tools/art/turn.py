"""Which way does a surface look? The game draws only the front of a face, so a piece that was built inside out is simply not there: a door without a leaf, a hole in a ceiling.
From every place where somebody can stand, rays go out in all directions. A piece that is only ever hit from behind is turned round.
python turn.py FILE ROOM : only tell, change nothing"""
import sys, time, numpy as np

CLEAR = ("juice", "lens", "shaft", "glow", "splat", "chalkcard", "handprint", "bulb")                                       # rays go through; glass too, but only inside the house
CARDS = ("card", "leaf")                                                       # drawn from both sides anyway


def eyes(R):
    """points at four heights over every floor (and over meta.walk: other ground from which this place is seen), not inside something solid"""
    P = [tuple(R.meta["eye"])] if R.meta.get("eye") is not None else []; col = [c for c in R.meta.get("col", []) if "b" in c]
    for f in R.meta.get("floor", []) + [dict(b=w[:4], z=w[4]) for w in R.meta.get("walk", [])]:
        x0, y0, x1, y1 = f["b"]; step = max(.8, ((x1 - x0) * (y1 - y0) / 250) ** .5)
        for x in np.arange(x0 + min(.3, (x1 - x0) / 2), x1 - .15, step):
            for y in np.arange(y0 + min(.3, (y1 - y0) / 2), y1 - .15, step):
                k = ((x - x0) / (x1 - x0) if f.get("ax") == "x" else (y - y0) / (y1 - y0)); z0 = f["z"] if f.get("z") is not None else f.get("z0", 0) * (1 - k) + f.get("z1", 0) * k
                for h in (.25, .9, 1.65, 1.8):
                    if any(c["b"][0] - .05 < x < c["b"][2] + .05 and c["b"][1] - .05 < y < c["b"][3] + .05 and c.get("z", [0, 9])[0] < z0 + 1.2 and c.get("z", [0, 9])[1] > z0 + .4 for c in col): continue                # nobody stands on a counter or inside a wall
                    P.append((x, y, z0 + h))
    P = np.unique(np.round(P, 2), axis=0) if P else np.zeros((0, 3)); return P if len(P) <= 700 else P[np.random.default_rng(1).permutation(len(P))[:700]]


def turn(R, rays=900, dry=False, log=True, pts=None):
    import bpy  # noqa: brings mathutils
    from mathutils.bvhtree import BVHTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    t0 = time.time(); clear = CLEAR + (("glass",) if R.meta.get("box") else ()); G = [(n, g) for d in (R.L, R.V) for n, l in d.items() for g in l if len(g.F)]; V, F, own, tri, cid, n0, c0 = [], [], [], [], [], 0, 0
    for i, (n, g) in enumerate(G):                                                  # pieces = triangles that share vertices
        e = np.concatenate([g.F[:, [0, 1]], g.F[:, [1, 2]]]); _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(g.V),) * 2), directed=False); lab = lab[g.F[:, 0]]; _, lab = np.unique(lab, return_inverse=True); lab = lab.ravel()
        q = np.round(g.V[g.F].mean(1) * 5e3).astype(np.int64); _, a_, m_ = np.unique(q, axis=0, return_inverse=True, return_counts=True); both = m_[a_.ravel()] > 1               # the same face twice, once for each side: leave it alone
        on = np.array([m not in clear and not any(k in m for k in CARDS) for m in g.M]) & ~both
        V.append(g.V); F.append(g.F[on] + n0); own.append(np.full(on.sum(), i)); tri.append(np.where(on)[0]); cid.append(lab[on] + c0); n0 += len(g.V); c0 += lab.max() + 1
    V, F, own, tri, cid = np.concatenate(V), np.concatenate(F), np.concatenate(own), np.concatenate(tri), np.concatenate(cid); T = V[F]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); tree = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True)
    P = eyes(R) if pts is None else pts; k = np.arange(rays) + .5; ph = np.arccos(1 - 2 * k / rays); th = np.pi * (1 + 5 ** .5) * k; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); rn = np.random.default_rng(3); fr = np.zeros(c0, int); bk = np.zeros(c0, int); bad = 0; cast = tree.ray_cast
    for p in P:
        q, _ = np.linalg.qr(rn.normal(size=(3, 3))); d = D @ q; o = tuple(float(v) for v in p); hit = [cast(o, tuple(v))[2] for v in d.tolist()]; j = np.array([-1 if h is None else h for h in hit]); m = j >= 0; j = j[m]
        if not len(j): continue
        back = (N[j] * d[m]).sum(1) > 0
        if back.mean() > .5: bad += 1; continue                                      # the point is inside a solid thing
        np.add.at(fr, cid[j[~back]], 1); np.add.at(bk, cid[j[back]], 1)
    do = np.where((bk >= 6) & (fr <= bk * .12))[0]; order = np.argsort(cid, kind="stable"); st = np.searchsorted(cid[order], np.arange(c0 + 1)); rep = {}
    for c in do:
        f = order[st[c]:st[c + 1]]; i = own[f[0]]; g = G[i][1]; t = tri[f]
        if not dry: g.F[t] = g.F[t][:, ::-1]
        lo, hi = T[f].reshape(-1, 3).min(0), T[f].reshape(-1, 3).max(0); r = rep.setdefault((G[i][0], str(g.M[t[0]])), [0, 0, 0, []]); r[0] += 1; r[1] += len(f); r[2] += int(bk[c]); r[3].append((int(bk[c]), int(fr[c]), np.round((lo + hi) / 2, 2).tolist(), np.round(hi - lo, 2).tolist()))
    if log:
        print(f"  turn: {len(P)} points ({bad} inside things), {len(do)} of {c0} pieces {'are' if dry else 'were'} inside out, {time.time()-t0:.1f}s", flush=True)
        for (n, m), r in sorted(rep.items(), key=lambda q: -q[1][2])[:26]: b = max(r[3]); print(f"    {n}/{m}: {r[0]} pieces, {r[1]} tris, seen {r[2]} times; biggest at {b[2]} size {b[3]} ({b[0]} back, {b[1]} front)")
        for c in [c for c in np.argsort(-bk) if bk[c] >= 40 and fr[c] > bk[c] * .12 and bk[c] > fr[c] * .4][:12]: f = order[st[c]:st[c + 1]]; i = own[f[0]]; q = T[f].reshape(-1, 3); print(f"    ? {G[i][0]}/{G[i][1].M[tri[f[0]]]} {np.round((q.min(0) + q.max(0)) / 2, 2).tolist()} size {np.round(np.ptp(q, 0), 2).tolist()}: {bk[c]} back, {fr[c]} front, {len(f)} tris (left as it is)")
    return R


if __name__ == "__main__":
    import importlib, bpy  # noqa
    f, room = sys.argv[1:3]; m = importlib.import_module(f); got = []
    import house as H; H.main = lambda make: got.append(make)
    src = open(f + ".py").read(); i = src.index('if __name__ == "__main__":'); exec(compile(src[i:].replace('if __name__ == "__main__":', "if True:"), f, "exec"), {**m.__dict__, "H": H, "main": H.main, "sys": sys}); turn(got[0](room), dry=True)
