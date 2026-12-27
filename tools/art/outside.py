"""Shared numbers for everything outdoors, so that facade, grounds, road, yard and car agree. House frame (z up); garden level is z = -1.2.
Usage: import outside as O; O.lights(R); O.blockers(R, skip="facade")"""
import numpy as np
from kit import *

GARDEN = -1.2; EAVES = 10.4; RIDGE = 20.2; UPPER = 5.6
CENTRE = (-7.6, 7.6); WING = (9.2, 18.0); Y_CENTRE, Y_WING, Y_LINK, Y_BACK = -.6, -1.6, 1.0, 15.8
# front windows: x centre, sill z, width, height, kind, wall plane y.  kind: arch (ground), rect (upper), round (oculus), tall (centre upper), slit (links)
WINDOWS = [dict(x=s * x, z=.75, w=1.1, h=2.6, kind="arch", y=Y_WING) for s in (-1, 1) for x in (11.4, 13.6, 15.8)]
WINDOWS += [dict(x=s * x, z=UPPER + .80, w=1.1, h=2.0, kind="rect", y=Y_WING) for s in (-1, 1) for x in (11.4, 13.6, 15.8)]
WINDOWS += [dict(x=s * 5.37, z=.55, w=1.46, h=2.3, kind="rect", y=Y_CENTRE) for s in (-1, 1)]                       # west one is Muskin's bedroom window
WINDOWS += [dict(x=s * 5.37, z=UPPER + .55, w=1.1, h=2.0, kind="rect", y=Y_CENTRE) for s in (-1, 1)]
WINDOWS += [dict(x=0, z=UPPER + .05, w=1.9, h=3.3, kind="tall", y=Y_CENTRE)] + [dict(x=s * 3.35, z=UPPER + 2.15, w=.95, h=.95, kind="round", y=Y_CENTRE) for s in (-1, 1)]
WINDOWS += [dict(x=s * 8.4, z=z, w=.62, h=1.9, kind="slit", y=Y_LINK) for s in (-1, 1) for z in (1.0, UPPER + .9)]
DOOR = dict(x=0, w=1.9, h=3.2)                                                                                         # main door, wall plane Y_CENTRE; the hall's south inner face is y=0
PORCH_LAMPS = [(-1.78, -.92, 2.55), (1.78, -.92, 2.55)]                                                                  # flame centre of the two wall lanterns
STEP_LAMPS = [(-5.0, -5.6, -.15), (5.0, -5.6, -.15)]                                                                     # low post lamps at the foot of the steps
GATE_LAMPS = [(-5.55, -24.7, 1.75), (5.55, -24.7, 1.75)]
MOON = np.array([.30, .62, -.72]); STORM = np.array([-.55, .45, -.70])                                                   # travel direction of moon light / lightning


def lights(R, near=None):
    """groups: 0 porch, step and gate lamps, 1 house windows, 2 moon and sky, 3 lightning. near=(x,y,r): skip lamps farther away (faster bakes)"""
    ok = lambda p: near is None or np.hypot(p[0] - near[0], p[1] - near[1]) < near[2]
    for p in PORCH_LAMPS + STEP_LAMPS + GATE_LAMPS:
        if ok(p): R.light("point", list(p), 60 if p in PORCH_LAMPS else 26, 0, r=.05)
    if ok((0, -2, 0)): R.light("point", [0, -1.9, 3.35], 40, 0, r=.12)
    for w in WINDOWS:
        if ok((w["x"], w["y"], 0)): R.light("area", [w["x"], w["y"] - .12, w["z"] + w["h"] / 2], 26 * w["w"] * w["h"], 1, dir=[0, -1, -.12], size=(w["w"], w["h"]))
    R.light("world", None, .22, 2); R.light("sun", [0, 0, 60], .55, 2, dir=MOON.tolist(), angle=.12); R.light("sun", [0, 0, 60], 6.0, 3, dir=STORM.tolist(), angle=.05)


def box(x0, x1, y0, y1, z0, z1, mat="limestone"): return rbox(x1 - x0, y1 - y0, z1 - z0, .02, mat).mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def blockers(R, skip=()):
    """plain volumes so that a separately baked piece still gets the others' shadow and bounce. skip any of: facade ground trees"""
    if "facade" not in skip:
        for a in ((*CENTRE, Y_CENTRE, Y_BACK, GARDEN, EAVES), (-9.2, 9.2, Y_LINK, Y_BACK - 1, GARDEN, EAVES), (-18, -9.2, Y_WING, Y_BACK, GARDEN, EAVES), (9.2, 18, Y_WING, Y_BACK, GARDEN, EAVES)): R.block.append(box(*a))
        for s in (-1, 1): R.block.append(box(s * 5.0 - .25, s * 5.0 + .25, -3.0, -2.5, 0, 4.3)); R.block.append(box(s * 1.9 - .25, s * 1.9 + .25, -3.0, -2.5, 0, 4.3))
        R.block.append(box(-5.4, 5.4, -3.1, -.6, 4.3, 5.2))
    if "ground" not in skip: R.block.append(quad([-60, -60, GARDEN], [60, -60, GARDEN], [60, 60, GARDEN], [-60, 60, GARDEN], "leaves", 8, 8))
