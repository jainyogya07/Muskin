"""python maze.py maze OUTDIR [--quick|--mid]   the floor of the hedge maze and the black trees round it. The hedges themselves move, so the game builds them (src/fx/maze.js).
Same numbers as there: west edge x 22, north edge y -7, 7 x 6 cells of 2.6 m; the way in is a tunnel at y -13.5, the way out a tunnel at x 33.7 to the road. Groups as in outside.py."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import nature as N, outside as O, house as H, flora as FL, garden as GD
G = O.GARDEN; X0, Y1, P, NX, NY = 22.0, -7.0, 2.6, 7, 6; X1, Y0 = X0 + P * NX, Y1 - P * NY


def ground(x, y):
    cx = np.abs(((x - X0) / P) % 1 - .5) * P; cy = np.abs(((y - Y0) / P) % 1 - .5) * P; way = np.exp(-(np.minimum(cx, cy) / .42) ** 2)          # the middle of every way is trodden: water stands there
    return G + .055 * N.fbm2(x, y, 4, .55, 3) - .055 * way


def make(name):
    R = Room(name, 1024); rn = np.random.default_rng(31); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n)
    cl = lambda x, y: (np.abs(((x - X0) / P) % 1 - .5) * P, np.abs(((y - Y0) / P) % 1 - .5) * P); mid = lambda x, y: np.minimum(*cl(x, y)); inside = lambda x, y: (x > X0) & (x < X1) & (y > Y0) & (y < Y1)      # feet have worn the middle of every way; under the hedges lie their own dead leaves
    way = lambda x, y: np.clip(1.25 - (mid(x, y) + .22 * N.fbm2(x, y, 41, 1.1, 3)) / .40, 0, 1) * (N.fbm2(x, y, 45, .20, 2) > -.55); lit = lambda x, y: np.where(inside(x, y), (mid(x, y) - .62) / .45, .35) + .55 * N.fbm2(x, y, 47, .55, 3)
    g = N.terrain(X0 - 5, X1 + 4, Y0 - 5, Y1 + 4, .34, ground, "wild"); GD.soil(R, "ground", g, lambda x, y: np.where(inside(x, y), way(x, y), 0), lit, lambda x, y: .35 + .7 * N.fbm2(x, y, 49, .4, 2)); v(g, "ground")
    q = np.stack([rn.uniform(X0 - 4, X1 + 3.5, 5200), rn.uniform(Y0 - 4.5, Y1 + 3.5, 5200)], 1); m_ = mid(q[:, 0], q[:, 1]); q = q[(m_ > .70) & (m_ < .98) | (~inside(q[:, 0], q[:, 1]) & (rn.random(len(q)) < .5))][:1500]; g = FL.meadow(q, ground(q[:, 0], q[:, 1]) - .01, 9, .05, .45, .0); v(g, "grass")
    # litter of twigs against the hedges
    tw = [tube([[0, 0, 0], [rn.uniform(.10, .3), rn.normal(0, .04), rn.uniform(.0, .03)], [rn.uniform(.3, .5), rn.normal(0, .08), .01]], [.006, .004, .002], 4, "bark").rot("z", rn.uniform(0, 360)).mv(X0 + P * rn.integers(0, NX + 1) + rn.choice([-.55, .55]), rn.uniform(Y0, Y1), G + .02) for _ in range(90)]; v(merge(tw), "twigs")
    # black trees behind, all round, close: the sky is a slit
    c = np.array([(X0 + X1) / 2, (Y0 + Y1) / 2]); cd = []
    for k, r0, r1, h0, h1, dz in ((40, 17, 21, 6, 8.5, .27), (40, 21, 27, 9, 14, .02)): an = rn.uniform(0, 2 * np.pi, k); r = rn.uniform(r0, r1, k); x, y = c[0] + r * np.cos(an) * 1.08, c[1] + r * np.sin(an); ok = (y > -29.4) & (x > X0 - 7); x, y, an, k = x[ok], y[ok], an[ok], int(ok.sum()); h_ = rn.uniform(h0, h1, k); tg = np.stack([-np.sin(an), np.cos(an), 0 * an], 1) * rn.choice([-1, 1], k)[:, None]; cd.append(N.cards(np.c_[x, y, G - .1 - h_ * dz], tg * (h_ * .56)[:, None], np.stack([0 * h_, 0 * h_, h_], 1), np.where(rn.random(k) < .10, 1, rn.choice([0, 0, 2, 3], k)), 2, 2, "treecard"))
    v(merge(cd), "far"); GD.beyond(R, G - .25, X0 - 9, X1 + 26, Y0 - 5.5, Y1 + 30, lambda x, y: (x > X0 - 4.6) & (x < X1 + 3.6) & (y > Y0 - 4.6) & (y < Y1 + 3.6), 3.4, "far"); lf, tr = [], []
    for t_, l_ in ((FL.dead(3, 11., .36), (20.2, -9.0)), (FL.oak(1, 14, 1.15, .3), (42.0, -12.0)), (FL.oak(1, 21, .95, .5), (28.0, -4.4)), (FL.dead(8, 10., .30), (36.6, -4.2)), (FL.pine(1, 5, 1.2), (42.4, -20.4))): tr.append(t_[0].mv(*l_, G - .04)); lf.append(t_[1].mv(*l_, G - .04)) if t_[1] is not None else None
    v(merge(tr), "trees"); v(merge(lf), "leaf")
    O.lights(R, near=(0, 0, .1)); R.light("world", None, .45, 3)
    R.meta.update(col=[], floor=[dict(b=[X0 - 5, Y0 - 5, X1 + 4, Y1 + 4], z=G, m="dirt")], pt=dict(entry=[19.0, -13.5, G, 90], out=[33.7, -26.6, G, 180]), eye=[31, -14.8, .5], cap=[1, 1, 1, .15], levels=[1, 1, 1, 0], grid=[X0, Y1, P, NX, NY], probe_at=[[a, b, G + h] for a in (23.3, 28.5, 33.7, 38.9) for b in (-8.3, -13.5, -18.7, -24.4) for h in (.4, 1.6)])
    return R


if __name__ == "__main__": H.main(make)
