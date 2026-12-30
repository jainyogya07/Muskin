"""python ride.py ride OUTDIR [--quick|--mid]   on the platform of the Carousel while it turns: bigger inside than outside. Round deck 7.2 m, the steel pole in the middle, ten steps away.
Own frame: middle of the deck = 0, deck z = 0, x east, y north. The world outside is not here (src/fx/streaks.js draws what is left of it).
Groups: 0 bulbs of the rim, 1 bulbs of the middle, 2 night from outside, 3 lightning, 4 blue fire in the pole, 5 red light under the boards
Nodes: horse_0..12 (they go up and down: meta.horses), cyl (music cylinder), gear_a / gear_b (under the hole), pole, chariot
python ride.py wheel OUTDIR   the wheel of eyes above the pole -> ridewheel.glb (looked after by actors/carousel.js createWheel)"""
import sys, os, math
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import playground as PG, horse as HO, smalls as SM, story as ST, nature as NA
A = lambda *q: np.array(q, float); mm = np.linalg.norm; unit = lambda q: np.asarray(q, float) / (mm(q) + 1e-12); off = PG.off
RO, RI, N = 7.2, 1.42, 16; AN = lambda k: np.radians(k * 360 / N + 360 / N / 2); P_ = lambda r, a, z=0.: A(r * np.cos(a), r * np.sin(a), z)
SW = lambda r: 4.95 - (r - 1.3) * .205                                                            # height of the sweeps over the deck


def boards(R, rn):
    """sixteen fields, the boards run across; paint in rings, most of it walked off. Three places are broken open"""
    gs, dark, nl = [], [], []; ring = ["pw_r", "pw_r", "pw_w", "wood_raw", "wood_raw", "pw_b", "pw_b", "pw_b", "pw_w", "wood_raw", "wood_raw", "wood_raw", "pw_r", "pw_r", "pw_w", "wood_raw", "wood_raw", "pw_g", "pw_g", "pw_g", "pw_w", "wood_raw", "wood_raw", "pw_r", "pw_r", "pw_w"]; w = .218; holes = []
    for k in range(N):
        a0, a1 = AN(k), AN(k + 1); am = (a0 + a1) / 2; o, t = A(np.cos(am), np.sin(am), 0), A(-np.sin(am), np.cos(am), 0); ca = np.cos((a1 - a0) / 2); n = int((RO * ca - RI * ca) / w)
        for i in range(n):
            r0, r1 = RI * ca + i * w + .004, RI * ca + (i + 1) * w - .004; h = np.tan((a1 - a0) / 2); m = ring[min(i, len(ring) - 1)]; q = rn.random(); m = "wood_raw" if q < .16 else m; dz = rn.normal(0, .0022); ti = rn.normal(0, .003)
            if (k, i) in HOLE: a, b = HOLE[k, i]; dark.append((o, t, r0, r1, a * h, b * h)); seg = [(-1, a), (b, 1)]
            else: seg = [(-1, 1)]
            for s0, s1 in seg:
                if s1 - s0 < .03: continue
                def V_(r, s, z): return o * r + t * (s * (r * h - .012)) + A(0, 0, z)
                j0, j1 = (rn.uniform(-.05, .05), rn.uniform(-.05, .05)) if len(seg) > 1 else (0, 0); e0, e1 = s0, s1; m_ = max(1, int((s1 - s0) * r1 * h / .45)); S = np.linspace(e0, e1, m_ + 1); V = np.array([[V_(r0, s + (j0 if s == e1 and s0 == -1 and len(seg) > 1 else 0), z) if False else V_(r, s + ((rn.uniform(-.10, .10)) if len(seg) > 1 and ((s == e1 and s0 == -1) or (s == e0 and s1 == 1)) else 0), z) for r, z in ((r0, -.030), (r0, -.003 + dz - ti), (r0 + .004, dz - ti), (r1 - .004, dz + ti), (r1, -.003 + dz + ti), (r1, -.030))] for s in S])
                g = Geo(V, grid_faces(m_ + 1, 6), np.stack([np.repeat(np.array([0, .03, .034, w - .004, w, w + .03])[None], m_ + 1, 0), np.repeat((S * r1 * h)[:, None], 6, 1)], -1), m, 30); g.UV = (g.UV + rn.random(2) * 4) / TILE[m]; f = g.V[g.F]; g = g if np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2].sum() > 0 else g.flip(); gs.append(g)
                for s in (S[0] + .06 / r1, S[-1] - .06 / r1): [nl.append(V_(r, s, dz + .0012)) for r in (r0 + .05, r1 - .05)]
    q = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]]) * .0085; V = (np.array(nl)[:, None] + q[None]).reshape(-1, 3); i = np.arange(len(nl))[:, None] * 4; gs.append(Geo(V, np.r_[i + [0, 1, 2], i + [0, 2, 3]], np.tile([[0, 0], [.02, 0], [.02, .02], [0, .02]], (len(nl), 1)), "iron", 30)); R.vert(merge(gs), "deck")
    # iron between the fields, two tracks where the poles of the horses go through, the ring in the middle
    ir = []
    for k in range(N):
        a = AN(k); d, t = P_(1, a), A(-np.sin(a), np.cos(a), 0); V = np.array([[d * r + t * s + A(0, 0, z) for s, z in ((-.034, -.004), (-.030, .005), (.030, .005), (.034, -.004))] for r in np.linspace(RI, RO, 14)]); g = Geo(V, grid_faces(14, 4), np.stack([np.repeat(np.linspace(0, 5.8, 14)[:, None], 4, 1), np.repeat(np.array([0, .01, .07, .08])[None], 14, 0)], -1) / TILE["treadp"], "treadp", 30); f = g.V[g.F]; ir.append(g if np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2].sum() > 0 else g.flip()); ir += [lathe([[.012, 0], [.009, .005], [0, .007]], 6, "iron").mv(*(d * r + t * s + A(0, 0, .005))) for r in np.arange(1.7, 7.1, .9) for s in (-.018, .018)]
    for r, w_ in ((RI + .02, .10), (RA, .05), (RB, .05), (RO - .05, .10)): a = np.linspace(0, 2 * np.pi, 97); V = np.array([[P_(r + s, t, z) for s, z in ((-w_ / 2, -.004), (-w_ / 2 + .006, .007), (w_ / 2 - .006, .007), (w_ / 2, -.004))] for t in a]); g = Geo(V, grid_faces(97, 4), np.stack([np.repeat((a * r)[:, None], 4, 1), np.repeat(np.array([0, .01, w_ - .01, w_])[None], 97, 0)], -1) / TILE["iron"], "iron", 30); f = g.V[g.F]; ir.append(g if np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 2].sum() > 0 else g.flip())
    R.vert(merge(ir), "deck")
    # what is under the boards: beams, grease, wheels that turn
    un = [quad([-RO, -RO, -.95], [RO, -RO, -.95], [RO, RO, -.95], [-RO, RO, -.95], "black")]
    for (o, t, r0, r1, a, b) in dark: pass
    for (cx, cy) in {tuple(np.round(c, 2)) for c in HC}: un += [PG.bx(2.2, .09, .16, "wood_raw", .008, "x").rot("z", 20 * i + 10).mv(cx, cy + (i - 1) * .42, -.17) for i in range(3)] + [PG.tb([[cx - 1, cy - .3 + .2 * i, -.32 - .03 * i], [cx + 1, cy + .1 + .1 * i, -.36]], .028, "iron", 8) for i in range(3)]
    R.vert(merge(un), "deck")


RA, RB, RL, ZL = 3.35, 5.45, 2.72, 6.55                                                   # rings of horses, lantern: radius and height
HOLE = {(3, i): v for i, v in {13: (-.30, .35), 14: (-.52, .42), 15: (-.45, .60), 16: (-.10, .55)}.items()}; HOLE.update({(10, i): v for i, v in {6: (-.6, .2), 7: (-.7, .5), 8: (-.35, .3)}.items()}); HOLE.update({(13, i): v for i, v in {19: (-.2, .5), 20: (-.55, .62), 21: (-.4, .3)}.items()})
HC = [P_(RI * .98 + 15 * .218, AN(3) + np.pi / N)[:2], P_(RI * .98 + 7.5 * .218, AN(10) + np.pi / N)[:2], P_(RI * .98 + 20.5 * .218, AN(13) + np.pi / N)[:2]]


def gear(r, n, h, m="iron", hub=.24, spokes=5):
    """cog wheel, axis z, middle at 0"""
    a = np.linspace(0, 2 * np.pi, n * 4 + 1); q = np.where((np.arange(n * 4 + 1) % 4) < 2, r, r * (1 - .20 * 6 / n * 1.6)); ri = r * (.80 if n < 60 else .95); V = np.array([[[c * np.cos(t), c * np.sin(t), z] for c, z in ((ri, -h / 2), (q_, -h / 2), (q_, h / 2), (ri, h / 2), (ri, -h / 2))] for t, q_ in zip(a, q)]); g = Geo(V, grid_faces(len(a), 5), V[..., :2] / .6, m, 30); f = g.V[g.F]; ce = f.mean(1) * [1, 1, 0]; rr = mm(ce, axis=1)[:, None]; o = f.mean(1) - ce / rr * (ri + r) / 2; g = g if (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]) * o).sum() > 0 else g.flip()
    return merge([g] + ([lathe([[0, -h * .8], [r * hub, -h * .8], [r * hub, h * .8], [0, h * .8]], 20, m)] if hub else []) + [PG.bx(ri - r * hub * .8, r * .13, h * .6, m, .005, "x").mv((ri + r * hub * .8) / 2, 0, 0).rot("z", 360 / spokes * i) for i in range(spokes)])


def lamp_(o, d, m, r=.028): return PG.aim(lathe([[0, -.010], [.013, .012]], 5, "iron"), o, d), PG.aim(lathe([[.010, .010], [r, .034], [r * .72, .056], [0, .064]], 6, m), o, d)
def volute(c, x, y, r, turns=1.5, th=.024, sg=1, m="gilt"): t = np.linspace(0, 1, 15); a = sg * t * turns * 6.283; q = r * (1 - t) ** 1.2 + .010; return tube([c + x * (q_ * np.cos(b)) + y * (q_ * np.sin(b)) for q_, b in zip(q, a)], np.linspace(th, th * .6, 15), 5, m)


def canopy(R, rn):
    ir, wd, cl, bu, fas = [], [], [], [], []
    for k in range(N):
        a = AN(k); d, t = P_(1, a), A(-np.sin(a), np.cos(a), 0); p0, p1 = d * RL + A(0, 0, SW(RL)), d * (RO + .05) + A(0, 0, SW(RO + .05)); wd.append(PG.bar(p0, p1, .085, .165, "pw_r", .008)); s_ = unit(p1 - p0)
        for e in (-1, 1): wd.append(PG.bar(p0 + t * e * .047 + A(0, 0, -.05), p1 + t * e * .047 + A(0, 0, -.05), .012, .022, "gilt", .003))
        # crank rod below the sweep, cranks where the horses hang
        h = A(0, 0, -.27); q0, q1 = d * (RL - .10) + A(0, 0, SW(RL - .10)) + h, d * (RB + .5) + A(0, 0, SW(RB + .5)) + h; f = lambda r, z=0., s=0.: d * r + A(0, 0, SW(r)) + h + A(0, 0, z) + t * s; c = []; ph = rn.uniform(0, 6.28)
        pts = [q0]
        for r, p in ((RA, ph), (RB, ph + 2.4)): u_, v_ = .13 * np.cos(p), .13 * np.sin(p); pts += [f(r - .16), f(r - .15, v_, u_), f(r + .15, v_, u_), f(r + .16)]
        ir.append(PG.tb(pts + [q1], .019, "iron", 8)); ir += [PG.bx(.05, .10, .30, "iron", .006).rot("z", np.degrees(a)).mv(*f(r, .13)) for r in (RL + .12, 4.4, RB + .42)]; ir.append(PG.aim(gear(.125, 9, .05, spokes=0), f(RL - .06), d))
        # tie rods up to the mast
        ir += [PG.bar(d * RL + A(0, 0, SW(RL) - .02), d * RL + A(0, 0, ZL), .06, .06, "pw_r", .004), PG.bar(d * RL + A(0, 0, ZL - .02), d * .16 + A(0, 0, ZL + .95), .05, .08, "pw_r", .004)]
        # cloth between two sweeps: stripes, hangs, torn
        b = AN(k + 1); nu, nv = 9, 15; V = []; al = []
        for i, s in enumerate(np.linspace(0, 1, nu)):
            for j, r in enumerate(np.linspace(RL - .02, RO + .10, nv)): e = np.sin(s * np.pi); p = P_(r, a + (b - a) * s) * [1, 1, 0]; V.append(p + A(0, 0, SW(r) + .115 - .15 * e * (r / RO) - .03 * e * np.sin(r * 5 + k)))
        g = Geo(np.array(V), grid_faces(nu, nv), np.stack([np.repeat(np.linspace(0, 1, nu) * 2, nv), np.tile(np.linspace(0, 6, nv), nu)], 1) / 1.4, "canvas_o" if k % 2 else "canvas_r", 70); q = g.V[g.F]; g = g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() < 0 else g.flip()
        if k in TORN:
            for (r_, s_, e_) in TORN[k]: c0 = P_(r_, a + (b - a) * s_); g = PG.cut(g, lambda c: np.hypot((c[:, :2] - c0[:2]) @ d[:2] * .55, (c[:, :2] - c0[:2]) @ t[:2]) + .10 * np.sin(np.arctan2(c[:, 1] - c0[1], c[:, 0] - c0[0]) * 5 + k) - e_, "gone"); g = g.keep(g.M != "gone")
        cl.append(g); e = np.linspace(0, 1, 5); V = np.array([[P_(RL + .02 - (.03 * np.sin(s * np.pi)), a + (b - a) * s, z) for z in np.linspace(SW(RL) + .05, ZL, 5)] for s in e]); w_ = Geo(V, grid_faces(5, 5), np.stack([np.repeat(e[:, None], 5, 1), np.repeat(np.linspace(0, 1.4, 5)[None], 5, 0)], -1), "canvas_r" if k % 2 else "canvas_o", 70); q = w_.V[w_.F]; w_ = w_ if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) @ -P_(1, (a + b) / 2)).sum() > 0 else w_.flip(); cl.append(w_)
        V = np.array([[P_(r, a + (b - a) * s, ZL + .97 - .95 * r / RL - .06 * np.sin(s * np.pi) * r / RL) for r in np.linspace(.12, RL, 6)] for s in e]); w_ = Geo(V, grid_faces(5, 6), np.stack([np.repeat(e[:, None], 6, 1), np.repeat(np.linspace(0, 2, 6)[None], 5, 0)], -1), "canvas_o" if k % 2 else "canvas_r", 70); q = w_.V[w_.F]; w_ = w_ if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() < 0 else w_.flip(); cl.append(w_)
        # the board above the edge, seen from inside: an old face in every second one, glass in the others
        m, al_, out = (P_(RO + .12, a) + P_(RO + .12, b)) / 2, unit(P_(1, b) - P_(1, a)), P_(1, (a + b) / 2); W_ = mm(P_(RO + .12, b) - P_(RO + .12, a)); z0 = SW(RO) - .72; nx = 24; T_ = np.linspace(-.5, .5, nx + 1); lo = -.05 - .07 * np.abs(np.sin(T_ * 3 * np.pi)); hi = .66 + .20 * np.exp(-(T_ / .2) ** 2) + .03 * np.cos(T_ * 6 * np.pi); S_ = np.linspace(0, 1, 9); V = np.array([[m + al_ * (x * W_) - out * .012 + A(0, 0, z0 + l + (h_ - l) * s) for s in S_] for x, l, h_ in zip(T_, lo, hi)]); g = Geo(V, grid_faces(nx + 1, 9), np.stack([np.repeat((T_ * W_)[:, None], 9, 1), V[..., 2]], -1) / TILE["pw_r"] + rn.random(2) * 3, ["pw_r", "pw_b", "pw_g", "pw_b"][k % 4], 40); q = g.V[g.F]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) @ -out).sum() > 0 else g.flip(); bk = g.copy().flip(); bk.V = bk.V + (out * .03).astype(np.float32); bk.M[:] = "wood_raw"
        X = lambda c: (c - m) @ al_; Z = lambda c: c[:, 2] - z0 - .34; ov = lambda c, e=1.: np.hypot(X(c) / .40, Z(c) / .245) - e; g = PG.cut(g, lambda c: ov(c, 1.0), "mirror" if k % 2 else "pw_w"); g = PG.cut(g, lambda c: np.maximum(ov(c, 1.17), -ov(c, 1.0)), "gilt"); fas.append(g); F3 = lambda x, z, w_=.03: m + al_ * x + A(0, 0, z0 + .34 + z) - out * w_
        if k % 2 == 0:                                                                             # painted sun with a face
            ry = np.linspace(0, 6.283, 13)[:-1]; fas += [Geo(np.array([F3(.155 * np.cos(q), .155 * np.sin(q), .016), F3(.155 * np.cos(q + .30), .155 * np.sin(q + .30), .016), F3(.33 * np.cos(q + .15), .215 * np.sin(q + .15), .016)]), np.array([[0, 1, 2], [0, 2, 1]]), np.random.default_rng(k).random((3, 2)) * .3, "pw_y", 20) for q in ry]; e = np.linspace(0, 6.283, 25); di = Geo(np.r_[[F3(0, 0, .024)], [F3(.150 * np.cos(q), .150 * np.sin(q), .018) for q in e]], np.array([[0, i + 1, i + 2] for i in range(24)] + [[0, i + 2, i + 1] for i in range(24)]), np.r_[[[.5, .5]], np.stack([.5 + .15 * np.cos(e), .5 + .15 * np.sin(e)], 1)], "pw_w", 60); fas.append(di); fas += [tube([F3(sg * .055 + .026 * np.cos(q), .035 + .012 * np.sin(q), .027) for q in np.linspace(.2, 2.9, 7)], .005, 5, "ebony") for sg in (-1, 1)] + [tube([F3(.075 * np.cos(q), -.02 + .055 * np.sin(q), .027) for q in np.linspace(3.5, 5.9, 9)], .006, 5, "metal_red"), tube([F3(0, .03, .026), F3(.012, -.012, .034), F3(-.006, -.018, .027)], .0045, 5, "ebony")]
        for sg in (-1, 1): fas += [volute(F3(sg * .56, -.12), al_ * sg, A(0, 0, 1), .115), volute(F3(sg * .53, .17), al_ * sg, A(0, 0, -1), .085)]
        rim = lambda zz, w_, r_, mt: fas.append(tube([m + al_ * (x * W_) - out * w_ + A(0, 0, z0 + z) for x, z in zip(T_, zz)], r_, 7, mt)); rim(hi, .015, .026, "gilt"); rim(lo, .015, .022, "gilt"); fas.append(lathe([[0, -.30], [.045, -.26], [.060, -.20], [.030, -.14], [.050, -.08], [.050, .62], [.075, .67], [.075, .72], [.036, .78], [.060, .86], [.044, .95], [0, 1.0]], 12, "gilt").mv(*(P_(RO + .14, a) + A(0, 0, z0))))
        for i in range(9): x = (i + .5) / 9 - .5; q = rn.random(); s_, l = lamp_(m + al_ * (x * W_) - out * .045 + A(0, 0, z0 + np.interp(x, T_, lo) + .045), unit(-out - A(0, 0, .5)), "fbulb_w" if q > .16 else "fbulb_d", .030); bu.append(s_); bu.append(l) if q > .05 else None
        for i in range(4): x = -.30 + .2 * i; q = rn.random(); s_, l = lamp_(m + al_ * (x * W_) - out * .035 + A(0, 0, z0 + np.interp(x, T_, hi) - .06), unit(-out - A(0, 0, .3)), ["fbulb_r", "fbulb_y"][i % 2] if q > .24 else "fbulb_d", .026); bu.append(s_); bu.append(l)
    R.dirtf["cloth"] = lambda P, N_, m: np.clip(.25 + 1.1 * (NA.fbm2(P[:, 0].astype(float), P[:, 1].astype(float), 41, .8, 4) + .25) + .35 * np.clip((np.hypot(P[:, 0], P[:, 1]) - 6) / 1.2, 0, 1), 0, 1); R.vert(merge(wd), "canopy"); R.vert(merge(ir), "canopy"); R.vert(merge(cl), "cloth"); R.vert(merge(fas), "canopy"); R.vert(merge(bu), "canopy")
    e = np.linspace(0, 6.283, 65); rg_ = [tube([P_(RL, t, z) for t in e], r_, 7, m_, caps=False) for z, r_, m_ in ((SW(RL) - .06, .045, "iron"), (SW(RL) + .10, .030, "gilt"), (ZL, .040, "gilt"))]; z = SW(RL) - .30; rg_.append(gear(RL - .24, 120, .06, spokes=0, hub=0).mv(0, 0, z)); lb = [lamp_(P_(RL - .05, q, SW(RL) + .16), unit(P_(-1, q) + A(0, 0, .25)), "fbulb_w1" if rn.random() > .15 else "fbulb_d", .030) for q in np.linspace(0, 6.283, 33)[:-1]]; R.vert(merge(rg_ + [q for l in lb for q in l]), "canopy")
    # rags of the cloth in the holes
    rg = []
    for k, l in TORN.items():
        for (r_, s_, e_) in l:
            for i in range(3): a = AN(k) + (AN(k + 1) - AN(k)) * (s_ + rn.uniform(-.25, .25)); r = r_ + rn.uniform(-.7, .7) * e_; L = rn.uniform(.35, .95); w_ = rn.uniform(.05, .14); t = A(-np.sin(a), np.cos(a), 0); n = 7; V = np.array([[P_(r, a, SW(r) - .02 - L * q) + t * (s * w_ * (1 - q * .7) + .03 * np.sin(q * 5 + i)) + P_(1, a) * (.05 * np.sin(q * 4 + i)) for s in (-1, 0, 1)] for q in np.linspace(0, 1, n)]); g = Geo(V, grid_faces(n, 3), np.stack([np.repeat([[0, .5, 1]], n, 0) * w_ * 2, np.repeat(np.linspace(0, L, n)[:, None], 3, 1)], -1) / 1.4, "canvas_o" if k % 2 else "canvas_r", 80); rg += [g, g.copy().flip()]
    R.vert(merge(rg), "cloth")


TORN = {1: [(4.6, .5, .55)], 4: [(3.0, .5, .40), (6.2, .4, .5)], 6: [(5.4, .55, .75)], 9: [(4.0, .5, .6)], 11: [(6.3, .5, .45)], 14: [(3.6, .5, .5), (5.9, .55, .65)]}


def middle(R, rn):
    """eight columns, old mirrors above, painted boards below on five sides; in it the pole, the music cylinder and its comb"""
    g, mr, bu = [], [], []; n = 8; a_ = lambda k: np.radians(k * 45 + 22.5); r0 = 1.30
    for k in range(n):
        a, b = a_(k), a_(k + 1); p = P_(r0, a); t = np.linspace(0, 1, 41); g.append(lathe([[0, 0], [.115, 0], [.115, .05], [.085, .09], [.095, .14], [.060, .18], [.060, 3.9], [.095, 3.96], [.075, 4.02], [.12, 4.10], [.12, 4.16], [0, 4.16]], 14, "pw_w").mv(*p)); g.append(tube(np.stack([p[0] + .066 * np.cos(t * 6.283 * 6 + k), p[1] + .066 * np.sin(t * 6.283 * 6 + k), .2 + 3.68 * t], 1), .019, 4, "gilt", caps=False)); m = (P_(r0, a) + P_(r0, b)) / 2; al, out = unit(P_(1, b) - P_(1, a)), P_(1, (a + b) / 2); W_ = mm(P_(r0, b) - P_(r0, a)) - .12
        F_ = lambda x, z, w_=0., ti=.10: m + al * x + out * (w_ + (z - 2.35) * ti) + A(0, 0, z)       # upper glass leans out, so it shows the deck
        lo, hi = 2.38, 3.78; gl = quad(F_(-W_ / 2, lo), F_(W_ / 2, lo), F_(W_ / 2, hi), F_(-W_ / 2, hi), "mirror", 3, 4); q = gl.V[gl.F]; gl = gl if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) @ out).sum() > 0 else gl.flip(); mr.append(gl); g.append(quad(F_(-W_ / 2, lo, -.03), F_(-W_ / 2, hi, -.03), F_(W_ / 2, hi, -.03), F_(W_ / 2, lo, -.03), "wood_raw", 2, 3))
        g += [tube([F_(x0, z_0, .012), F_(x1, z_1, .012)], .026, 8, "gilt") for x0, z_0, x1, z_1 in ((-W_ / 2, lo, W_ / 2, lo), (-W_ / 2, hi, W_ / 2, hi), (-W_ / 2, lo, -W_ / 2, hi), (W_ / 2, lo, W_ / 2, hi))] + [volute(F_(sg * .22, lo - .10, .02), al * sg, A(0, 0, 1), .105) for sg in (-1, 1)] + [volute(F_(sg * .22, hi + .12, .03), al * sg, A(0, 0, -1), .10) for sg in (-1, 1)]
        ar = [F_(x * W_ / 2, 2.24 - .20 * (1 - (1 - x * x) ** .5), .0, 0) for x in np.linspace(-1, 1, 17)]; g.append(tube(ar, .028, 8, "gilt")); [(lambda q: (bu.append(q[0]), bu.append(q[1])))(lamp_(ar[i] + out * .03, unit(out - A(0, 0, .35)), "fbulb_w1" if rn.random() > .18 else "fbulb_d", .027)) for i in range(1, 16, 2)]
        if k in OPEN: continue
        bd = quad(F_(-W_ / 2, .16, 0, 0), F_(W_ / 2, .16, 0, 0), F_(W_ / 2, 1.05, 0, 0), F_(-W_ / 2, 1.05, 0, 0), ["pw_b", "pw_r", "pw_g", "pw_r", "pw_b", "pw_r", "pw_g", "pw_b"][k], 6, 6); q = bd.V[bd.F]; bd = bd if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) @ out).sum() > 0 else bd.flip(); X = lambda c: (c - m) @ al; Z = lambda c: c[:, 2] - .60; loz = lambda c, e: np.abs(X(c)) / .30 + np.abs(Z(c)) / .34 - e; bk = bd.copy().flip(); bk.V = bk.V - (out * .03).astype(np.float32); bk.M[:] = "wood_raw"; bd = PG.cut(bd, lambda c: loz(c, 1.), "pw_w"); bd = PG.cut(bd, lambda c: np.maximum(loz(c, 1.16), -loz(c, 1.)), "gilt"); g += [bd, bk] + [tube([F_(x0, z_0, .010, 0), F_(x1, z_1, .010, 0)], .024, 8, "gilt") for x0, z_0, x1, z_1 in ((-W_ / 2, .16, W_ / 2, .16), (-W_ / 2, 1.05, W_ / 2, 1.05))]
    a = np.linspace(0, 6.283, 9) + np.radians(22.5); g.append(sweep(np.array([[0, 0], [.10, 0], [.12, .05], [.06, .10], [.10, .16], [0, .20]]), [P_(r0 + .02, q, 4.14) for q in a[:-1]], "gilt", closed=True)); R.vert(merge(g), "middle"); R.vert(merge(mr), "middle"); R.vert(merge(bu), "middle")
    # the pole: bright steel, a collar where it can be lifted out. Nothing holds it but the wheel
    R.vert(merge([lathe([[0, -.6], [.135, -.6], [.135, 5.22], [.20, 5.24], [.20, 5.34], [0, 5.40]], 26, "steel_c")] + [lathe([[.135, z], [.150, z + .004], [.150, z + .03], [.135, z + .034]], 26, "steel_c") for z in (.42, 1.1, 1.14, 2.0)]), "pole", [0, 0, 0]); ba = [lathe([[.155, .22], [.24, .20], [.30, .10], [.34, .0], [.42, .004]], 26, "iron"), gear(.62, 40, .07).mv(0, 0, .07), gear(.20, 13, .09).mv(.60, .52, .07)] + [PG.bolt(P_(.30, q, .105), (0, 0, 1), .014, .016) for q in np.linspace(0, 6.283, 9)[:-1]] + [PG.tb([P_(.52, 1.0, 2.35), P_(1.2, 1.0, 2.35)], .03, "iron", 9), PG.tb([P_(.52, 4.1, 3.62), P_(1.2, 4.1, 3.62)], .03, "iron", 9)]
    # comb of the music box, long teeth, a third of them gone
    q = AN(9); d, t = P_(1, q), A(-np.sin(q), np.cos(q), 0); ba.append(PG.bx(.07, .10, 1.10, "iron", .006).rot("z", np.degrees(q)).mv(*(d * .80 + A(0, 0, 2.98))))
    for i in range(42):
        if rn.random() < .22: continue
        z = 2.47 + i * .0245; ba.append(PG.bar(d * .79 + A(0, 0, z), d * .462 + t * .02 + A(0, 0, z), .005, .017, "steel_b", .001))
    R.vert(merge(ba), "middle"); cy = [lathe([[.15, 2.42], [.40, 2.42], [.42, 2.45], [.42, 3.55], [.40, 3.58], [.15, 3.58]], 44, "brass"), lathe([[.42, 2.44], [.455, 2.44], [.455, 2.40], [.40, 2.38]], 44, "brass"), lathe([[.40, 3.60], [.455, 3.58], [.455, 3.54], [.42, 3.54]], 44, "brass")]; tu = [0, 4, 7, 12, 7, 4, 0, -5, 0, 3, 7, 10, 7, 3, 2, 5, 9, 14, 9, 5, 2, 7, 11, 14]
    for i in range(360): z = 2.50 + ((tu[i % len(tu)] + 6 + 7 * (i // len(tu) % 5)) % 42) * .0245; q = i / 360 * 6.283 + rn.normal(0, .01); cy.append(BOX(.009, .024, .009).rot("z", np.degrees(q)).mv(*P_(.430, q, z)))
    R.vert(merge(cy), "cyl", [0, 0, 0])


OPEN = (0, 3, 6)                                                                               # sides of the middle one can walk in through (45 deg each, from 22.5 deg)
def BOX(x, y, z, m="brass"): V = np.array([[a, b, c] for a in (-x / 2, x / 2) for b in (-y / 2, y / 2) for c in (-z / 2, z / 2)]); return Geo(V, [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]], V[:, :2] * 9, m, 30)


# horses: ring, angle, palette. The four that ran away have left their poles
PAL = [dict(coat="pw_w", mane="ebony", a="pw_r", b="pw_y", c="pw_b"), dict(coat="ebony", mane="pw_w", a="gilt", b="pw_r", c="pw_g"), dict(coat="mahog", mane="ebony", a="pw_b", b="pw_w", c="pw_r"), dict(coat="wood_raw", mane="mahog", a="pw_g", b="pw_y", c="pw_r")]
HS = [("A", 0, 2), ("A", 60, 0), ("A", 120, 1), ("A", 180, 3), ("A", 240, 0), ("A", 300, 2), ("B", 12, 1), ("B", 48, 3), ("B", 120, 2), ("B", 156, 0), ("B", 228, 1), ("B", 264, 3), ("B", 336, 0)]; EMPTY = [("B", 84), ("B", 192), ("B", 300), ("A", 30)]
POSES = [{}, dict(neck2=-14, head=-6, jaw=-14, fSL=12, fBL=-92, fAR=30), dict(neck1=10, neck2=6, head=4, hTL=-6, hBL=44, fAL=22)]
def lean_(g, n):
    """fewer triangles without opening the skin: welded by place alone, materials and uv stay on the faces"""
    import bpy
    u, inv = np.unique(np.round(g.V * 5e3).astype(np.int64), axis=0, return_inverse=True); V = np.zeros((len(u), 3)); np.add.at(V, inv.ravel(), g.V); V /= np.bincount(inv.ravel())[:, None]; F = inv.ravel()[g.F]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F = F[ok]; U = g.UV[g.F][ok]; nm = sorted(set(g.M.tolist())); mi = np.array([nm.index(q) for q in g.M[ok]]); _, i = np.unique(np.sort(F, 1), axis=0, return_index=True); F, U, mi = F[i], U[i], mi[i]
    me = bpy.data.meshes.new("lean"); me.from_pydata(V.tolist(), [], F.tolist()); [me.materials.append(None) for _ in nm]; me.polygons.foreach_set("material_index", mi.astype(np.int32)); uv = me.uv_layers.new(); uv.data.foreach_set("uv", U.astype(np.float32).ravel()); ob = bpy.data.objects.new("lean", me); bpy.context.scene.collection.objects.link(ob); d = ob.modifiers.new("d", "DECIMATE"); d.ratio = n / len(F); q = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q.calc_loop_triangles(); T = len(q.loop_triangles)
    li, vi, tm = np.zeros(T * 3, np.int32), np.zeros(T * 3, np.int32), np.zeros(T, np.int32); q.loop_triangles.foreach_get("loops", li); q.loop_triangles.foreach_get("vertices", vi); q.loop_triangles.foreach_get("material_index", tm); W = np.zeros(len(q.vertices) * 3, np.float32); q.vertices.foreach_get("co", W); X = np.zeros(len(q.loops) * 2, np.float32); q.uv_layers[0].data.foreach_get("uv", X); o = Geo(W.reshape(-1, 3), vi.reshape(-1, 3), np.zeros((len(W) // 3, 2)), "x", 60); f = vi.reshape(-1, 3); key = np.c_[vi, np.round(X.reshape(-1, 2)[li] * 4096)]; _, k, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); o = Geo(W.reshape(-1, 3)[vi[k]], inv.reshape(-1, 3), X.reshape(-1, 2)[li][k], "x", 60); o.M = np.array(nm, object)[tm]; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return o
def horse(i, pal, tris):
    """one of the row, its pole goes through the saddle"""
    po = dict(HO.JUMP); [po.__setitem__(k, ((po[k][0] if k in ("neck1", "neck2", "head", "jaw") else 0) + v, 0, 0)) for k, v in POSES[i % 3].items()]; c = PAL[pal]; col = {1: c["coat"], 2: "ebony", 3: c["mane"], 4: c["a"], 5: c["b"], 6: c["c"], 7: "gilt", 8: "metal_red", 9: "con_w", 10: "ebony", 11: "ebony", 12: "pw_w", 13: "metal_red"}; out = []
    for g, p, m in HO.still(po): g = g.copy(); g.M[:] = col.get(p, m if m == "iron" else "wood_raw"); g.UV = g.UV * (.9 if p in (1, 3) else 1.3); out.append(g)
    return lean_(merge(out), tris)
def pole_(r, a, m="brass", top=None): z = SW(r) - .27; t = np.linspace(0, 1, 57); return merge([tube([P_(r, a, -.05), P_(r, a, z + .02)], .021, 8, "brass"), tube(np.stack([P_(r, a)[0] + .024 * np.cos(t * 6.283 * 8), P_(r, a)[1] + .024 * np.sin(t * 6.283 * 8), .05 + (z - .1) * t], 1), .009, 3, "brass", caps=False), lathe([[.024, 0], [.055, .006], [.060, .018], [.024, .05]], 10, "brass").mv(*P_(r, a, .004))])


def make(name):
    R = Room(name, 1024); rn = np.random.default_rng(12); boards(R, rn); canopy(R, rn); middle(R, rn); hs = []
    po = [pole_(RA if q == "A" else RB, np.radians(d)) for q, d, *_ in HS + EMPTY]; R.vert(merge(po), "poles")
    for i, (q, d, pal) in enumerate(HS): r = RA if q == "A" else RB; a = np.radians(d); z = .34 + .10 * (i % 3); p = P_(r, a, z); R.vert(horse(i, pal, 7600).rot("z", d).mv(*p), f"horse_{i}", p); hs.append(dict(p=[round(float(v), 3) for v in p], yaw=-d % 360, r=r, pal=pal, ph=round(i * .37 % 1, 3)))
    # a chariot for the ones who are too small to ride: the swan
    a = np.radians(204); p = P_(RB + .05, a, .06); R.vert(less(PG.swan(), 5200).rot("z", 180).rot("z", 204).mv(*p), "chariot"); R.vert(merge([PG.bx(.5, 1.5, .07, "wood_raw", .01, "y").rot("z", 204).mv(*P_(RB + .05, a, .035))]), "chariot")
    # railing: what is left of it
    ra = []
    for k in range(N):
        a, b = AN(k), AN(k + 1); p, q = P_(RO - .10, a), P_(RO - .10, b); ra.append(lathe([[0, 0], [.055, 0], [.055, .02], [.024, .05], [.020, .90], [.040, .94], [.045, .99], [0, 1.03]], 12, "pl_b").mv(*p))
        if k in (0, 5, 8, 12): continue
        t = unit(q - p); L = mm(q - p); f = lambda s, z: p + t * (s * L) + A(0, 0, z); sg = .10 * (-1) ** k if k in (3, 7, 14) else 0; ra += [PG.tb([f(0, .88), f(.5, .88 - abs(sg) * .5), f(1, .88 - abs(sg))], .017, "pl_y", 8), PG.tb([f(0, .12), f(1, .12)], .014, "pl_b", 8)]
        for i in range(1, 9):
            if k in (3, 7, 14) and i in (3, 4, 6): continue
            ra.append(PG.tb([f(i / 9, .12), f(i / 9 + (.02 if i % 2 else -.02), .5), f(i / 9, .86 - abs(sg) * i / 9)], .008, "pl_b", 6))
        ra += [volute(f(.5, .5) + t * (s_ * .28), t * s_, A(0, 0, 1), .16, 1.4, .011, 1, "pl_y") for s_ in (-1, 1)]
    R.vert(merge(ra), "rail"); e = np.linspace(0, 6.283, 97); sk = Geo(np.array([[P_(RO + .02, t, z) for z in (.02, -.10, -.34)] for t in e]), grid_faces(97, 3), np.stack([np.repeat((e * RO)[:, None], 3, 1), np.repeat([[0, .12, .36]], 97, 0)], -1) / TILE["pw_r"], "pw_r", 40); q = sk.V[sk.F]; sk = sk if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * (q.mean(1) * [1, 1, 0])).sum() > 0 else sk.flip(); R.vert(merge([sk, tube([P_(RO + .02, t, .0) for t in e], .024, 7, "gilt", caps=False)]), "rail")
    # what children lose
    lo = [PG.ball_().mv(2.2, -4.9, .036), PG.bucket().rot("x", 96).rot("z", 40).mv(-4.4, -3.4, .11), PG.teddy().rot("x", 80).rot("z", 140).mv(4.35, 1.65, .10), PG.balloon("lac_r", .5, 1, .8).rot("x", 176).mv(-2.6, 4.7, .13), PG.balloon("pnt_y", .5, 2, 1.).rot("x", 160).mv(6.2, 2.9, .10)]; import suite as SU
    lo += [SU.shoe("child", 1, 3).rot("z", 70).mv(-1.9, -2.3, .004), ST.party_hat(seed=1).rot("x", 78).rot("z", 30).mv(1.7, 5.0, .07)]
    for i in range(46): r, a = 1.7 + 5.2 * rn.random() ** .7, rn.uniform(0, 6.283); w_, h_ = .032, .062; g = quad([-w_, -h_, 0], [w_, -h_, 0], [w_, h_, 0], [-w_, h_, 0], ["pw_w", "pl_y", "pw_r"][i % 3], 1, 2); g.V[:, 2] += .010 * np.abs(g.V[:, 1] / h_) * rn.uniform(.1, 1.2); lo.append(g.rot("z", rn.uniform(0, 360)).mv(*P_(r, a, .009)))
    R.vert(merge(lo), "things")
    for i, (c, r) in enumerate(((HC[0], .52), (HC[1], .44), (HC[2], .48))): R.vert(gear(r, 26, .07).mv(c[0], c[1], -.42), f"gear_{'abc'[i]}", [c[0], c[1], -.42])
    # ---- light and data
    for k in range(N): a = AN(k) + np.pi / N; R.light("point", P_(RO - .15, a, SW(RO) - .78).tolist(), 13, 0, r=.10)
    for k in range(8): R.light("point", P_(1.55, np.radians(k * 45 + 45), 2.12).tolist(), 9, 1, r=.08)
    [R.light("point", P_(.62, np.radians(q), 3.9).tolist(), 7, 1, r=.08) for q in (90, 210, 330)]; R.light("point", [0, 0, 4.55], 9, 1, r=.10); [R.light("point", P_(2.45, np.radians(q), 4.62).tolist(), 6, 1, r=.08) for q in (0, 60, 120, 180, 240, 300)]; R.light("world", None, .30, 2); R.light("sun", [0, 0, 30], .7, 2, dir=unit([.55, .35, -.42]).tolist(), angle=.2); R.light("world", None, .5, 3); R.light("sun", [0, 0, 30], 7.0, 3, dir=unit([-.6, .25, -.38]).tolist(), angle=.05)
    for z in (.7, 1.6, 2.2): R.light("point", [.24, .10, z], 34, 4, r=.10); R.light("point", [-.22, -.14, z], 34, 4, r=.10)
    for c in HC: R.light("point", [float(c[0]), float(c[1]), -.62], 24, 5, r=.12)
    col = [dict(s=[*[round(float(v), 3) for v in P_(RO + .14, 2 * np.pi * i / 32)[:2]], *[round(float(v), 3) for v in P_(RO + .14, 2 * np.pi * (i + 1) / 32)[:2]]], t=.12, z=[-1., 3.], id="edge") for i in range(32)]
    col += [dict(c=[*[round(float(v), 3) for v in P_(1.30, np.radians(k * 45 + 22.5))[:2]], .11], z=[-1, 4]) for k in range(8)] + [dict(s=[*[round(float(v), 3) for v in P_(1.30, np.radians(k * 45 + 22.5))[:2]], *[round(float(v), 3) for v in P_(1.30, np.radians(k * 45 + 67.5))[:2]]], t=.08, z=[-1, 1.05]) for k in range(8) if k not in OPEN] + [dict(c=[0, 0, .30], z=[-1, 4], id="pole")]
    for i, (q, d, _) in enumerate(HS): r = RA if q == "A" else RB; a = np.radians(d); p, t = P_(r, a), A(-np.sin(a), np.cos(a), 0); col.append(dict(s=[*[round(float(v), 3) for v in (p - t * .55)[:2]], *[round(float(v), 3) for v in (p + t * .75)[:2]]], t=.42, z=[-1, 2.2], id=f"horse_{i}"))
    col += [dict(c=[*[round(float(v), 3) for v in P_(RA if q == "A" else RB, np.radians(d))[:2]], .06], z=[-1, 4]) for q, d in EMPTY]; a = np.radians(204); p, t = P_(RB + .05, a), A(-np.sin(a), np.cos(a), 0); col.append(dict(s=[*[round(float(v), 3) for v in (p - t * 1.1)[:2]], *[round(float(v), 3) for v in (p + t * .9)[:2]]], t=1.1, z=[-1, 1.6]))
    R.meta.update(col=col, peel=.45, air=.22, colors=[[1., .70, .40], [1., .62, .34], [.42, .55, .95], [.72, .84, 1.], [.16, .46, 1.], [1., .13, .05]], floor=[dict(b=[-RO, -RO, RO, RO], z=0., m="wood")], horses=hs, holes=[[round(float(c[0]), 2), round(float(c[1]), 2), .34] for c in HC], empty=[[*[round(float(v), 3) for v in P_(RA if q == "A" else RB, np.radians(d))[:2]]] for q, d in EMPTY], ring=dict(ro=RO, ri=RI, ra=RA, rb=RB, sweep=[4.95, 1.3, .205]), probe_at=[[float(v) for v in P_(r, np.radians(d), z)] for r, nn in ((.8, 4), (2.4, 8), (4.4, 12), (6.4, 16)) for d in np.arange(nn) * 360 / nn for z in (.5, 1.6, 2.9)] + [[float(v) for v in P_(r, np.radians(d), z)] for r, nn, z in ((0, 1, 4.9), (1.2, 4, 4.8), (2.1, 6, 4.9), (2.1, 6, 5.9)) for d in np.arange(nn) * 360 / nn],
        pt=dict(start=[0.6, -6.3, 0, 0], pole=[0, 0, 0, 0], wheel=[0, 0, 5.42, 0], horse_goal=[0, -2.6, 0, 180]))
    return R


def wheel(out):
    """the lorry tyre with one hundred and four eyes on its own two bones, lying flat, looking down"""
    sys.argv = ["bigcar.py", out, "--only=tyre", "--name=ridewheel"]; import bigcar as BC; BC.main()


if __name__ == "__main__":
    import house as H
    wheel(sys.argv[2]) if sys.argv[1] == "wheel" else H.main(make)
