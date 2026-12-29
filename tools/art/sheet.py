"""The sheet over the big mirror of the painting room: a real piece of cloth (position based, small steps, touches itself), hung on three nails, then the wool pulls it down.
   python sheet.py FRAME.npz OUTDIR   FRAME = triangles of the mirror frame in house numbers (V, F). Writes sheet.bin + sheet.json: a grid, 20 pictures a second, each as the difference to the guess from the two before"""
import sys, json, time; import numpy as np; from numba import njit
NU, NV, W, L, FPS = 65, 91, 2.52, 3.60, 20; SUB, HZ = 12, 60; TH = .026                       # verts across / along, metres, thickness of the cloth against itself
X0, LEGS = -9.3, [(-8.80, 14.02, .19, .80), (-7.591, 10.851, .030, 1.8), (-7.88, 9.834, .03, 1.8), (-6.882, 10.225, .03, 1.8)]             # a stool, the easel whose leg the wool runs round


def field(f):
    """front of frame and wall as x over a grid of (y, z), and the height of the top edge over y"""
    d = np.load(f); V, F = d["V"], d["F"]; ys, zs = np.arange(11.0, 14.2, .02), np.arange(0, 3.3, .02); H = np.full((len(ys), len(zs)), X0); T = V[F]
    for t in T:
        a, b = t[:, 1:].min(0), t[:, 1:].max(0); i0, i1, k0, k1 = np.searchsorted(ys, a[0]), np.searchsorted(ys, b[0]) + 1, np.searchsorted(zs, a[1]), np.searchsorted(zs, b[1]) + 1; x = t[:, 0].max(); H[max(i0 - 1, 0):i1, max(k0 - 1, 0):k1] = np.maximum(H[max(i0 - 1, 0):i1, max(k0 - 1, 0):k1], x)
    top = np.array([(zs[np.flatnonzero(h > X0 + .05)].max() + .01) if (h > X0 + .05).any() else 0. for h in H])
    # the glass itself (the frame is a ring)
    m = (ys > 11.84) & (ys < 13.36); k = (zs > .2) & (zs < 2.55); H[np.ix_(m, k)] = np.maximum(H[np.ix_(m, k)], -9.114); from scipy.ndimage import gaussian_filter as G; H = np.maximum(G(H, 1.2), H - .01); return ys[0], .02, H, top


@njit(cache=True, fastmath=True)
def neighbours(P, n, cell, cap):
    lo = np.array([-9.6, 10.4, -.1]); D = np.array([110, 150, 110]); hd = np.full(D[0] * D[1] * D[2], -1, np.int32); nx = np.full(n, -1, np.int32); out = np.full((n, cap), -1, np.int32); c = np.zeros(n, np.int32); g = np.zeros((n, 3), np.int64)
    for i in range(n):
        for k in range(3): g[i, k] = min(max(int((P[i, k] - lo[k]) / cell), 0), D[k] - 1)
        h = (g[i, 0] * D[1] + g[i, 1]) * D[2] + g[i, 2]; nx[i] = hd[h]; hd[h] = i
    for i in range(n):
        for a in range(max(g[i, 0] - 1, 0), min(g[i, 0] + 2, D[0])):
            for b in range(max(g[i, 1] - 1, 0), min(g[i, 1] + 2, D[1])):
                for e in range(max(g[i, 2] - 1, 0), min(g[i, 2] + 2, D[2])):
                    j = hd[(a * D[1] + b) * D[2] + e]
                    while j >= 0:
                        if j > i and c[i] < cap:
                            d = P[i] - P[j]
                            if d[0] * d[0] + d[1] * d[1] + d[2] * d[2] < cell * cell: out[i, c[i]] = j; c[i] += 1
                        j = nx[j]
    return out, c


@njit(cache=True, fastmath=True)
def solve(P, Q, w, i, j, r, a):
    d0, d1, d2 = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1], P[i, 2] - P[j, 2]; l = np.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-12; s = w[i] + w[j]
    if s == 0: return
    k = (l - r) / l / (s + a); u, v = w[i] * k, w[j] * k; P[i, 0] -= d0 * u; P[i, 1] -= d1 * u; P[i, 2] -= d2 * u; P[j, 0] += d0 * v; P[j, 1] += d1 * v; P[j, 2] += d2 * v


@njit(cache=True, fastmath=True)
def frame(P, V, w, nu, nv, du, dv, sub, h, hy0, hd, H, top, stool, th, nail_i, nail_p, nail_on, pull_i, pull_a, pull_b, pull_on, damp, bend, nb, nc):
    n = nu * nv; X = np.empty((n, 3)); dg = np.sqrt(du * du + dv * dv); ny, nz = H.shape
    for s in range(sub):
        # air holds what moves flat against it
        for i in range(nu):
            for j in range(nv):
                q = j * nu + i; a, b = (q + 1 if i < nu - 1 else q) , (q - 1 if i > 0 else q); c, d = (q + nu if j < nv - 1 else q), (q - nu if j > 0 else q); e0, e1, e2 = P[a, 0] - P[b, 0], P[a, 1] - P[b, 1], P[a, 2] - P[b, 2]; f0, f1, f2 = P[c, 0] - P[d, 0], P[c, 1] - P[d, 1], P[c, 2] - P[d, 2]
                n0, n1, n2 = e1 * f2 - e2 * f1, e2 * f0 - e0 * f2, e0 * f1 - e1 * f0; l = np.sqrt(n0 * n0 + n1 * n1 + n2 * n2) + 1e-9; n0 /= l; n1 /= l; n2 /= l; vn = V[q, 0] * n0 + V[q, 1] * n1 + V[q, 2] * n2; k = vn * (1 - 1 / (1 + 2.6 * abs(vn) * h)); V[q, 0] -= k * n0; V[q, 1] -= k * n1; V[q, 2] -= k * n2
        g = np.exp(-damp * h)
        for q in range(n):
            for k in range(3): X[q, k] = P[q, k]
            if w[q] > 0: V[q, 0] *= g; V[q, 1] *= g; V[q, 2] = V[q, 2] * g - 9.81 * h; P[q, 0] += V[q, 0] * h; P[q, 1] += V[q, 1] * h; P[q, 2] += V[q, 2] * h
        for m in range(len(nail_i)):
            if nail_on[m]:
                for k in range(3): P[nail_i[m], k] += (nail_p[m, k] - P[nail_i[m], k]) * .5
        if pull_on:
            t = (s + 1) / sub
            for k in range(3): P[pull_i, k] = pull_a[k] + (pull_b[k] - pull_a[k]) * t
        for it in range(2):
            for j in range(nv):
                for i in range(nu - 1): solve(P, P, w, j * nu + i, j * nu + i + 1, du, 0.)
            for i in range(nu):
                for j in range(nv - 1): solve(P, P, w, j * nu + i, (j + 1) * nu + i, dv, 0.)
        for j in range(nv - 1):
            for i in range(nu - 1): solve(P, P, w, j * nu + i, (j + 1) * nu + i + 1, dg, 9.); solve(P, P, w, j * nu + i + 1, (j + 1) * nu + i, dg, 9.)
        for j in range(nv):
            for i in range(nu - 2): solve(P, P, w, j * nu + i, j * nu + i + 2, 2 * du, bend)
        for i in range(nu):
            for j in range(nv - 2): solve(P, P, w, j * nu + i, (j + 2) * nu + i, 2 * dv, bend)
        # against itself
        for i in range(n):
            for c in range(nc[i]):
                j = nb[i, c]; d0, d1, d2 = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1], P[i, 2] - P[j, 2]; l2 = d0 * d0 + d1 * d1 + d2 * d2
                if l2 < th * th and l2 > 1e-14:
                    l = np.sqrt(l2); k = .5 * (th - l) / l * .7; d0 *= k; d1 *= k; d2 *= k; P[i, 0] += d0; P[i, 1] += d1; P[i, 2] += d2; P[j, 0] -= d0; P[j, 1] -= d1; P[j, 2] -= d2
                    a0, a1, a2 = (P[i, 0] - X[i, 0] - P[j, 0] + X[j, 0]) * .12, (P[i, 1] - X[i, 1] - P[j, 1] + X[j, 1]) * .12, (P[i, 2] - X[i, 2] - P[j, 2] + X[j, 2]) * .12; P[i, 0] -= a0; P[i, 1] -= a1; P[i, 2] -= a2; P[j, 0] += a0; P[j, 1] += a1; P[j, 2] += a2
        # wall, frame, stool, floor
        for q in range(n):
            x, y, z = P[q]; pen = 0.; a = 0
            fy, fz = (y - hy0) / hd, z / hd; iy, iz = int(fy), int(fz)
            if 0 <= iy < ny - 1 and 0 <= iz < nz - 1:
                u, v = fy - iy, fz - iz; hx = (H[iy, iz] * (1 - u) + H[iy + 1, iz] * u) * (1 - v) + (H[iy, iz + 1] * (1 - u) + H[iy + 1, iz + 1] * u) * v + .010; tz = top[iy] * (1 - u) + top[iy + 1] * u + .008
                if x < hx:
                    px, pz = hx - x, tz - z
                    if tz > .5 and 0 < pz < px and pz < .05: P[q, 2] = tz; pen = pz; a = 2
                    else: P[q, 0] = min(hx, x + .02); pen = min(px, .02); a = 0
                if pen > 0:                                                                    # gold leaf and carving hold the cloth a little
                    t0, t1, t2 = P[q, 0] - X[q, 0], P[q, 1] - X[q, 1], P[q, 2] - X[q, 2]
                    if a == 0: t0 = 0.
                    else: t2 = 0.
                    l = np.sqrt(t0 * t0 + t1 * t1 + t2 * t2) + 1e-12; k = min(1., .30 * pen / l); P[q, 0] -= t0 * k; P[q, 1] -= t1 * k; P[q, 2] -= t2 * k
            if P[q, 0] < -9.29: P[q, 0] = -9.29
            for m in range(stool.shape[0]):
                if P[q, 2] < stool[m, 3]:
                    a0, a1 = P[q, 0] - stool[m, 0], P[q, 1] - stool[m, 1]; l = np.sqrt(a0 * a0 + a1 * a1) + 1e-9; r = stool[m, 2] + .010
                    if l < r:
                        if stool[m, 3] - P[q, 2] < r - l: P[q, 2] = stool[m, 3]
                        else: P[q, 0] += a0 / l * (r - l); P[q, 1] += a1 / l * (r - l)
            if P[q, 2] < .010:
                pen = .010 - P[q, 2]; P[q, 2] = .010; t0, t1 = P[q, 0] - X[q, 0], P[q, 1] - X[q, 1]; l = np.sqrt(t0 * t0 + t1 * t1) + 1e-12; k = min(1., .55 * pen / l); P[q, 0] -= t0 * k; P[q, 1] -= t1 * k
        for q in range(n):
            for k in range(3): V[q, k] = (P[q, k] - X[q, k]) / h
            l = np.sqrt(V[q, 0] ** 2 + V[q, 1] ** 2 + V[q, 2] ** 2)
            if l > 9.:
                for k in range(3): V[q, k] *= 9. / l


def main():
    t0 = time.time(); hy0, hd, H, top = field(sys.argv[1]); out = sys.argv[2]; du, dv = W / (NU - 1), L / (NV - 1); r = np.random.default_rng(4); h = 1 / HZ / SUB; st = np.array(LEGS, float)
    i, j = np.meshgrid(np.arange(NU), np.arange(NV), indexing="xy"); u = i / (NU - 1); z = 3.05 - j * dv; y = 12.6 + (u - .5) * 2.06; x = -8.90 + .042 * np.sin(u * 2 * np.pi * 6.5 + .8 * np.sin(u * 9) + .5 * np.sin(j * .06)) + .004 * r.normal(size=u.shape); lie = np.maximum(.012 - z, 0); x = x + lie; z = np.maximum(z, .012) + .002 * r.random(u.shape)
    P = np.stack([x, y, z], -1).reshape(-1, 3).astype(float); V = np.zeros_like(P); w = np.ones(len(P)); ni = np.array([3, 15, 32, 50, NU - 4]); np_ = np.array([[-9.17, 11.75, 2.735], [-9.17, 12.17, 2.985], [-9.17, 12.60, 2.995], [-9.17, 13.05, 2.985], [-9.17, 13.45, 2.735]]); on = np.ones(5, np.bool_); a0 = P[ni].copy(); zz = np.zeros(3)
    for f in range(int(4.0 * HZ)):                                                              # it hangs and comes to rest
        k = min(1, f / 50); nb, nc = neighbours(P, len(P), TH * 1.9, 40); frame(P, V, w, NU, NV, du, dv, SUB, h, hy0, hd, H, top, st, TH, ni, a0 + (np_ - a0) * k, on, 0, zz, zz, False, 2.5 if f < 150 else 5., 60., nb, nc)
    print("hung", round(time.time() - t0, 1), "s, speed", np.linalg.norm(V, axis=1).mean().round(4), "low", P[:, 2].min().round(3), "ext", P.min(0).round(2), P.max(0).round(2))
    d = np.linalg.norm(P - np.array([-8.9, 12.45, 1.14]), axis=1); pi = int(d.argmin()); p0 = P[pi].copy(); w[pi] = 0.
    D = A2 = np.array([-6.882 - p0[0], 10.16 - p0[1]]); D = D / np.linalg.norm(D); key = [(t, D[0] * q, D[1] * q, min(z, 0) if t > 1.2 else z) for t, q, z in ((0, 0, 0), (.22, .11, .02), (.50, .31, .06), (.82, .38, .07), (1.05, .50, .04), (1.34, .78, -.10), (1.7, 1.12, -.62), (2.1, 1.38, -1.04), (2.7, 1.68, 0.024 - p0[2]), (3.1, 1.76, 0.022 - p0[2]), (9, 1.76, 0.022 - p0[2]))]
    from scipy.interpolate import PchipInterpolator as C; k = np.array(key); path = C(k[:, 0], p0 + k[:, 1:]); fr = [P.copy()]; REL = {4: .62, 3: .88, 2: 1.02, 1: 1.20, 0: 1.38}; T = 4.6; ev = []
    for f in range(int(T * HZ)):
        t = (f + 1) / HZ
        for m, q in REL.items():
            if on[m] and t >= q: on[m] = False; ev.append(round(q, 2)); V[ni[m]] += [1.2, 0, .6]
        nb, nc = neighbours(P, len(P), TH * 1.9, 40); frame(P, V, w, NU, NV, du, dv, SUB, h, hy0, hd, H, top, st, TH, ni, np_, on, pi, path(t - 1 / HZ), path(t), True, .25 if t < 3.0 else .25 + (t - 3.0) * 8, 60., nb, nc)
        if (f + 1) % (HZ // FPS) == 0: fr.append(P.copy())
    A = np.array(fr); print("fell", round(time.time() - t0, 1), "s, frames", A.shape, "end", A[-1].min(0).round(2), A[-1].max(0).round(2), "middle", A[-1].mean(0).round(2), "last move", np.abs(A[-1] - A[-2]).max().round(4)); q = A[-1]; b = q[q[:, 2] > .05]; print("heap", b.min(0).round(2), b.max(0).round(2), "in front of the glass", (q[:, 1] > 12.0).mean().round(3)); np.savez_compressed(out + "/sheet_sim.npz", A=A, pull=pi)
    # ---- small: whole numbers of 1/20 mm
    lo = np.floor(A.min((0, 1)) * 100) / 100 - .02; I = np.round((A - lo) / 5e-5).astype(np.int64); assert I.max() < 65535; B = [I[0].astype("<u2").tobytes()]; a, b = I[0], I[0]; S = []; er = 0
    for f in range(1, len(I)): g = 2 * b - a if f > 1 else b; q = I[f] - g; s = max(1, int(np.ceil(np.abs(q).max() / 127))); e = np.round(q / s).astype(np.int64); B.append(e.astype("i1").tobytes()); S.append(s); a, b = b, g + e * s; er = max(er, np.abs(b - I[f]).max())
    open(out + "/sheet.bin", "wb").write(b"".join(B)); json.dump(dict(nu=NU, nv=NV, w=W, l=L, frames=len(I), fps=FPS, lo=lo.tolist(), unit=5e-5, scale=S, pull=pi, nails=sorted(ev), taut=.5), open(out + "/sheet.json", "w")); print("bytes", sum(map(len, B)), "worst error mm", er * .05)


if __name__ == "__main__": main()
