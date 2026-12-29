"""Bedroom props (agent D3). Every function returns Parts = {node: Geo} in the furniture frame: x width, y depth, z up, FRONT FACES -y, back at +y,
origin on the floor below the centre. Wall things (intercom, clock): X along the wall, Y up, Z out of the wall, wall plane Z=0.
Parts is a normal dict with two extras: .origin {node: [x,y,z]} (pivot of moving nodes, same frame) and .meta.
    p = bedside();  put(R, p, x, y, yaw=90)          # furniture into a Room (nodes and pivots are set for you)
    p = clock();    hang(R, wall, p, x, y)           # wall things, wall = room.Wall
python tools/art/props_bedroom.py demo OUTDIR        # all of them in a row -> OUTDIR/props_bedroom.glb

NODE NAMES (final, they will not change; geometry gets better behind them)
 bed(made=True)   bed (headboard, head posts)  bed_rail (side rails, slats)  bed_foot  bedding  quilt        meta: top, pillow, sit
 bed(made=False)  the same frame nodes, cloth nodes are bedding_slept and quilt_slept -> {**bed(), **bed(False)} holds both states with one frame
 bedside  bedside drawer candle_stub matchbox   meta: top, slide (max drawer travel to -y), in_drawer (centre of the drawer bottom)
 lamp  lamp shade bulb | dresser  dresser drawer_1(top)..3 mirror mirror_glass   meta: top, slide, in_drawer_1..3
 intercom  intercom button lamp_dot | clock  clock clock_glass hand_h hand_m
 bag  bag | biscuits  packet biscuit biscuit_bitten | envelopes  envelopes envelope_1..3 | key  key | rug  rug | slippers  slippers
 glass_water  glass_water saucer | chair  chair jacket   meta: seat"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from kit import _pt
import props as P

TILE.update(quilt=1.4, sheet=.8, canvas_bag=.6, bakelite=.25, shade=1.0, clockface=1.0, envelopes=1.0)


class Parts(dict):
    def __init__(s, parts=None, origin=None, **meta): super().__init__(parts or {}); s.origin = {k: [float(q) for q in v] for k, v in (origin or {}).items()}; s.meta = meta
    @property
    def tris(s): return sum(g.tris for g in s.values())


def put(R, parts, x=0.0, y=0.0, z=0.0, yaw=0.0, prefix="", merge_into=None):
    """furniture parts into a Room. yaw degrees, 0 = front faces -y. merge_into: node name for everything that has no pivot (fewer draw calls)"""
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    for n, g in parts.items():
        g = g.copy().rot("z", yaw).mv(x, y, z); o = parts.origin.get(n)
        if o is None: R.vert(g, merge_into or prefix + n)
        else: R.vert(g, prefix + n, [x + o[0] * c - o[1] * s, y + o[0] * s + o[1] * c, z + o[2]])


def hang(R, wall, parts, x, y, z=0.0, prefix="", merge_into=None):
    """wall parts (X along, Y up, Z out) on a room.Wall"""
    for n, g in parts.items():
        o = parts.origin.get(n)
        if o is None: R.vert(wall(g.copy().mv(x, y, z)), merge_into or prefix + n)
        else: R.vert(wall(g.copy().mv(x, y, z)), prefix + n, wall(Geo([[o[0] + x, o[1] + y, o[2] + z]], [[0, 0, 0]], [[0, 0]])).V[0])


def box(x0, x1, y0, y1, z0, z1, mat="oak_dark", b=.004, grain="z"): return rbox(x1 - x0, y1 - y0, z1 - z0, b, mat, grain).mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


BED = dict(w=1.83, l=2.25, h=1.55, top=.62)


def bed(made=True, shrink=0.0):
    """1.83 x 2.25 x 1.55. The headboard stays at y=+1.125; shrink (metres) pulls the foot end towards it."""
    W, L = BED["w"] / 2, BED["l"]; yb, yf = L / 2, -L / 2 + shrink; gs, gr, gf = [], [], []
    for x in (-W + .05, W - .05):
        gs.append(P.turned_leg(1.45, .05).mv(x, yb - .05, 0)); gf.append(P.turned_leg(.80, .05).mv(x, yf + .05, 0)); gr.append(box(x - .02, x + .02, yf + .08, yb - .08, .26, .46, grain="y"))
    gs += [box(-W + .08, W - .08, yb - .075, yb - .03, .30, 1.42)]; gf += [box(-W + .08, W - .08, yf + .03, yf + .07, .26, .72)]; e = "" if made else "_slept"
    m = box(-W + .09, W - .09, yf + .09, yb - .09, .34, .58, "sheet", .05); q = box(-W + .04, W - .04, yf + .10, yb - .75, .36, .62, "quilt", .06)
    c = [m] + [rbox(.66, .42, .16, .07, "sheet").mv(x, yb - .34, .66) for x in (-.40, .40)]
    return Parts({"bed": merge(gs), "bed_rail": merge(gr), "bed_foot": merge(gf), "bedding" + e: merge(c), "quilt" + e: q}, pillow=[-.40, yb - .34, .74], sit=[W + .05, -.2, .55], top=.62)


def bedside():
    """0.46 x 0.40 x 0.62. node drawer slides to -y by up to 0.24"""
    gs = [P.turned_leg(.60, .024).mv(x, y, 0) for x in (-.195, .195) for y in (-.165, .165)] + [box(-.23, .23, -.20, .20, .60, .625, grain="x"), box(-.215, -.195, -.18, .18, .44, .60), box(.195, .215, -.18, .18, .44, .60), box(-.2, .2, .16, .18, .44, .60)]
    d = merge([box(-.19, .19, -.185, -.165, .455, .592, grain="x"), box(-.18, .18, -.165, .14, .46, .468), lathe([[.006, 0], [.006, .012], [.015, .02], [.013, .028], [0, .03]], 12, "brass").rot("x", 90).mv(0, -.185, .525)])
    return Parts(dict(bedside=merge(gs), drawer=d, candle_stub=P.candle(.045, .012).mv(.14, -.10, .625), matchbox=box(.02, .073, -.12, -.084, .625, .640, "paper", .001)), dict(drawer=[0, 0, 0]), top=.625, slide=.24, in_drawer=[0, -.01, .468])


def lamp_light(): return [0.0, 0.0, .36]


def lamp():
    b = lathe([[0, 0], [.075, 0], [.078, .01], [.05, .025], [.02, .04], [.03, .08], [.036, .12], [.018, .17], [.012, .24], [.012, .29], [0, .29]], 28, "brass"); s = lathe([[.155, .27], [.085, .47]], 40, "shade")
    return Parts(dict(lamp=b, shade=s, bulb=lathe([[0, .30], [.014, .31], [.03, .345], [.028, .375], [0, .395]], 14, "bulb")), light=lamp_light())


def dresser():
    """1.10 x 0.50 x 0.86, mirror up to 1.66"""
    gs = [box(-.53, .53, -.23, .24, .08, .83, grain="x"), box(-.55, .55, -.25, .25, .83, .86, "marble", .006)]; out = {}; o = {}
    for i in range(3): z = .12 + i * .235; out[f"drawer_{3 - i}"] = merge([box(-.48, .48, -.25, -.22, z, z + .215, grain="x")] + [tube([[x - .04, -.25, z + .12], [x - .03, -.275, z + .10], [x + .03, -.275, z + .10], [x + .04, -.25, z + .12]], .004, 6, "brass") for x in (-.3, .3)]); o[f"drawer_{3 - i}"] = [0, 0, 0]
    t = np.linspace(0, 2 * np.pi, 41); fr = tube(np.stack([.24 * np.cos(t), np.full(41, .10), 1.27 + .34 * np.sin(t)], -1), .022, 8, "oak_dark", caps=False); gl = lathe([[.22, 0], [0, 0]], 32, "silver").sc(1, 1.45, 1).rot("x", 90).mv(0, .098, 1.27)
    gs += [P.turned_leg(.55, .022).mv(x, .10, .86) for x in (-.29, .29)]
    return Parts(dict(dresser=merge(gs), mirror=fr, mirror_glass=gl, **out), dict(o, mirror=[0, .10, 1.27], mirror_glass=[0, .10, 1.27]), top=.86, slide=.30, in_drawer_1=[0, 0, .61], in_drawer_2=[0, 0, .375], in_drawer_3=[0, 0, .14])


def intercom():
    """0.17 x 0.27, hangs with its centre 1.55 m above the floor"""
    g = [rbox(.17, .27, .012, .004, "brass").mv(0, 0, .006), lathe([[.052, 0], [.056, .006], [.050, .010]], 32, "brass").mv(0, .05, .012)] + [rbox(2 * np.sqrt(.05**2 - y * y), .005, .004, .001, "brass").mv(0, .05 + y, .016) for y in np.linspace(-.04, .04, 8)]
    return Parts(dict(intercom=merge(g), button=lathe([[.014, 0], [.014, .008], [.011, .011], [0, .010]], 20, "bakelite").mv(0, -.06, .012), lamp_dot=lathe([[.007, 0], [.006, .004], [0, .007]], 12, "lampdot").mv(.045, -.06, .012)), dict(button=[0, -.06, .012], lamp_dot=[.045, -.06, .012]))


def clock():
    """diameter 0.34; hands point to 12, rotate about -Z (clockwise) by the game: hour 67.5 deg, minute 90 deg for 2:15"""
    c = lathe([[.17, 0], [.17, .02], [.16, .04], [.145, .046], [.135, .035], [.132, .02]], 48, "oak_dark"); f = lathe([[.134, .02], [.115, .02], [.085, .02], [.05, .02], [.02, .02], [0, .02]], 48, "clockface"); f.UV = f.V[:, :2] / .268 + .5
    h = quad([-.004, -.02, .026], [.004, -.02, .026], [.002, .075, .026], [-.002, .075, .026], "iron"); m = quad([-.003, -.025, .029], [.003, -.025, .029], [.0015, .115, .029], [-.0015, .115, .029], "iron")
    return Parts(dict(clock=merge([c, f]), clock_glass=lathe([[.134, .034], [.09, .040], [0, .044]], 32, "glass"), hand_h=h, hand_m=m), dict(hand_h=[0, 0, .026], hand_m=[0, 0, .029]))


def bag():
    """0.34 x 0.26 x 0.44 stands on the floor, open"""
    g = rbox(.33, .20, .40, .06, "canvas_bag").mv(0, 0, .20); b = lathe([[0, 0], [.032, 0], [.034, .01], [.034, .17], [.014, .20], [.014, .225], [0, .225]], 16, "metal_car").rot("x", 8).mv(.09, .02, .24)
    return Parts(dict(bag=merge([g, b, rbox(.12, .16, .03, .012, "linen").mv(-.08, -.08, .41)])))


def biscuits():
    """packet lying on its side, node biscuit whole, biscuit_bitten. All rest on z=0"""
    k = lambda: rbox(.060, .045, .007, .002, "paper")
    return Parts(dict(packet=rbox(.16, .055, .05, .012, "paper").mv(0, 0, .025), biscuit=k().mv(.11, -.03, .0035), biscuit_bitten=k().mv(.12, .05, .0035)), dict(biscuit=[.11, -.03, .0035], biscuit_bitten=[.12, .05, .0035]))


def envelopes():
    """bundle at the origin, three loose ones: nodes envelope_1..3"""
    d = {"envelopes": rbox(.165, .110, .034, .002, "paper").mv(0, 0, .017)}; o = {}
    for i, (x, y, a) in enumerate(((.13, .05, 14), (.12, -.06, -22), (.02, -.12, 5))): d[f"envelope_{i + 1}"] = rbox(.16, .105, .003, .001, "paper").rot("z", a).mv(x, y, .002 + i * .003); o[f"envelope_{i + 1}"] = [x, y, .002 + i * .003]
    return Parts(d, o)


def key(): return Parts(dict(key=merge([rbox(.028, .030, .008, .003, "bakelite").mv(0, 0, .004), rbox(.008, .045, .0024, .0008, "iron").mv(0, -.035, .004), lathe([[0, 0], [.018, 0], [.018, .002], [0, .002]], 20, "brass").mv(.03, .025, .001)])))


def rug():
    """1.20 x 1.80, long side along y"""
    g = quad([-.6, -.9, .008], [.6, -.9, .008], [.6, .9, .008], [-.6, .9, .008], "runner", 12, 18); g.UV = np.stack([g.V[:, 0] / 1.2 + .5, g.V[:, 1] / 2.4], -1); return Parts(dict(rug=g))


def slippers(): return Parts(dict(slippers=merge([rbox(.095, .27, .05, .02, "leather").rot("z", a).mv(x, y, .025) for x, y, a in ((-.07, 0, 4), (.07, .02, -7))])))


def glass_water(): return Parts(dict(glass_water=merge([lathe([[0, 0], [.029, 0], [.034, .10], [.0325, .10], [.028, .006], [0, .006]], 20, "glass")]), saucer=lathe([[0, .101], [.03, .101], [.06, .110], [.058, .111], [.03, .104], [0, .104]], 24, "porcelain")))


def chair():
    """0.46 x 0.50 x 0.98, seat at 0.45, wet jacket over the back"""
    gs = [P.turned_leg(.43, .02).mv(x, -.20, 0) for x in (-.19, .19)] + [box(x - .017, x + .017, .185, .215, 0, .98) for x in (-.18, .18)] + [box(-.23, .23, -.23, .22, .43, .45, grain="x"), box(-.17, .17, .19, .21, .86, .97, grain="x"), box(-.17, .17, .19, .21, .60, .66, grain="x")]
    return Parts(dict(chair=merge(gs), jacket=rbox(.44, .09, .55, .03, "coat").mv(0, .20, .74)), seat=.45)


ALL = dict(bed=bed, bedside=bedside, lamp=lamp, dresser=dresser, intercom=intercom, clock=clock, bag=bag, biscuits=biscuits, envelopes=envelopes, key=key, rug=rug, slippers=slippers, glass_water=glass_water, chair=chair)


def demo():
    from room import Room, Wall
    R = Room("props_bedroom", 1024); x = 0.0
    pos = dict(bed=(0, 0), bedside=(1.35, .9), lamp=(1.35, .95), dresser=(2.5, .85), chair=(3.7, .5), bag=(3.1, -.2), rug=(1.9, -.9), slippers=(1.2, -.2))
    for n, (x, y) in pos.items(): put(R, ALL[n](), x, y, .625 if n == "lamp" else 0)
    for i, n in enumerate(("biscuits", "envelopes", "key", "glass_water")): put(R, ALL[n](), 2.1 + i * .27, .75, .86)
    w = Wall([4.6, 1.125, 0], [1, 0, 0], [0, -1, 0]); hang(R, w, intercom(), 0, 1.55); hang(R, w, clock(), .45, 1.75)
    R.light("world", None, 1.0, 0); return R


if __name__ == "__main__":
    from room import bake, export
    R = demo(); print({n: ALL[n]().tris for n in ALL}); bake(R, quick=True); export(R, sys.argv[2])
