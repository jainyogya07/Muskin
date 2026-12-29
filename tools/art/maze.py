"""python maze.py maze OUTDIR [--quick|--mid]   the floor of the hedge maze and the black trees round it. The hedges themselves move, so the game builds them (src/fx/maze.js).
Same numbers as there: west edge x 22, north edge y -7, 7 x 6 cells of 2.6 m; the way in is a tunnel at y -13.5, the way out a tunnel at x 33.7 to the road. Groups as in outside.py."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import nature as N, outside as O, house as H
G = O.GARDEN; X0, Y1, P, NX, NY = 22.0, -7.0, 2.6, 7, 6; X1, Y0 = X0 + P * NX, Y1 - P * NY


def ground(x, y):
    cx = np.abs(((x - X0) / P) % 1 - .5) * P; cy = np.abs(((y - Y0) / P) % 1 - .5) * P; way = np.exp(-(np.minimum(cx, cy) / .42) ** 2)          # the middle of every way is trodden: water stands there
    return G + .055 * N.fbm2(x, y, 4, .55, 3) - .055 * way


def make(name):
    R = Room(name, 1024); rn = np.random.default_rng(31); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n)
    v(N.terrain(X0 - 5, X1 + 4, Y0 - 5, Y1 + 4, .40, ground, "leaves+ground"), "ground")
    # flat stones, half sunk: only here and there
    st = []
    for i in range(46):
        x, y = X0 + P * (rn.integers(0, NX) + .5) + rn.normal(0, .35), Y0 + P * (rn.integers(0, NY) + .5) + rn.normal(0, .35); a = np.sort(rn.uniform(0, 1.3, 7) + np.arange(7) / 7 * 5.6); rr = rn.uniform(.18, .34, 7); o = np.stack([rr * np.cos(a), rr * np.sin(a)], 1); z = float(ground(np.array([x]), np.array([y]))[0]) + .022; g = Geo(np.r_[np.c_[o, np.zeros(7)], np.c_[o * 1.03, np.full(7, -.08)], [[0, 0, .004]]], [[i, (i + 1) % 7, 14] for i in range(7)] + [[i, 7 + i, 7 + (i + 1) % 7] for i in range(7)] + [[i, 7 + (i + 1) % 7, (i + 1) % 7] for i in range(7)], np.r_[o, o * 1.2, [[0, 0]]] / 2 + rn.random(2), "flag", 40); st.append(g.mv(x, y, z))
    v(merge(st), "flags")
    # litter of twigs against the hedges
    tw = [tube([[0, 0, 0], [rn.uniform(.10, .3), rn.normal(0, .04), rn.uniform(.0, .03)], [rn.uniform(.3, .5), rn.normal(0, .08), .01]], [.006, .004, .002], 4, "bark").rot("z", rn.uniform(0, 360)).mv(X0 + P * rn.integers(0, NX + 1) + rn.choice([-.55, .55]), rn.uniform(Y0, Y1), G + .02) for _ in range(90)]; v(merge(tw), "twigs")
    # black trees behind, all round, close: the sky is a slit
    k = 44; an = rn.uniform(0, 2 * np.pi, k); c = np.array([(X0 + X1) / 2, (Y0 + Y1) / 2]); r = rn.uniform(17, 27, k); x, y = c[0] + r * np.cos(an) * 1.05, c[1] + r * np.sin(an); ok = y > -30; x, y, an, k = x[ok], y[ok], an[ok], int(ok.sum()); h_ = rn.uniform(8, 14, k); tg = np.stack([-np.sin(an), np.cos(an), 0 * an], 1); v(N.cards(np.c_[x, y, np.full(k, G - .3)], tg * (h_ * .55)[:, None], np.stack([0 * h_, 0 * h_, h_], 1), rn.integers(0, 4, k), 2, 2, "treecard"), "far")
    for sd, x, y, h, r in ((3, 20.2, -9.0, 11, .36), (14, 41.6, -12.0, 12, .38), (21, 28.0, -5.2, 10, .30)): g, tp, d = N.tree(sd, h, r, 4, broken=.32, seg=9); v(g.mv(x, y, G - .02), "trees")
    O.lights(R, near=(0, 0, .1)); R.light("world", None, .45, 3)
    R.meta.update(col=[], floor=[dict(b=[X0 - 5, Y0 - 5, X1 + 4, Y1 + 4], z=G, m="dirt")], pt=dict(entry=[19.0, -13.5, G, 90], out=[33.7, -26.6, G, 180]), eye=[31, -14.8, .5], cap=[1, 1, 1, .15], levels=[1, 1, 1, 0], grid=[X0, Y1, P, NX, NY], probe_at=[[a, b, G + h] for a in (23.3, 28.5, 33.7, 38.9) for b in (-8.3, -13.5, -18.7, -24.4) for h in (.4, 1.6)])
    return R


if __name__ == "__main__": H.main(make)
