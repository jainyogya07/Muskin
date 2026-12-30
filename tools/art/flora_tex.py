"""TEXDIR=... python flora_tex.py PACKAGE   leaves, grass, bark and mossy stones from the asset library of P. Mavrodiev (plants: LOLIPOP, CC BY 4.0; stones: rubberduck, CC0)
lf_oak lf_pine lf_bush: twigs with alpha · weeds: 4 x 4 cells, every plant stands on the lower edge of its cell (the wind shader counts on it) · bk_oak bk_pine: bark · mrock: three stones, 2 x 2 cells."""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd
OUT = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); P = sys.argv[1] + "/"
im = lambda f, m="RGB", s=None: np.asarray((lambda i: i if s is None else i.resize(s, Image.LANCZOS))(Image.open(P + f).convert(m)), np.float32) / 255
out = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{n}.png", compress_level=1)


def grade(c, sat=.78, gain=1., warm=(1., 1., 1.)): g = (c @ np.array([.30, .59, .11], np.float32))[..., None]; return np.clip((g + (c - g) * sat) * gain * np.array(warm, np.float32), 0, 1)


def spread(rgba, t=.35):
    """colour of the nearest leaf also where there is none: no dark or white seam in the small mip levels"""
    i = nd.distance_transform_edt(rgba[..., 3] < t, return_distances=False, return_indices=True); return np.concatenate([rgba[..., :3][tuple(i)], rgba[..., 3:]], -1)


def rough(n, k=.62, ao=1., s=32): out(np.stack([np.full((s, s), ao), np.full((s, s), k), np.zeros((s, s))], -1), n + "_r")


def leaves(name, c, n, **g): a = im(c, "RGBA"); a[..., :3] = grade(a[..., :3], **g); out(spread(a), name + "_a"); out(im(n), name + "_n"); rough(name); print(name, a.shape)


def weeds():
    Q, M = 512, 5; A = np.zeros((4 * Q, 4 * Q, 4), np.float32); N = np.full((4 * Q, 4 * Q, 3), .5, np.float32); N[..., 2] = 1
    src = {k: (Image.open(P + f"Plants/{c}").convert("RGBA"), Image.open(P + f"Plants/{n}").convert("RGB")) for k, c, n in (("g", "Grass/T_Grass_Color.png", "Grass/T_Grass_Normal.jpg"), ("t", "Grass/T_Grass-Tall_Color.png", "Grass/T_Grass-Tall_Normal.jpg"), ("d", "Dandelion/T_Dandelion_Color.png", "Dandelion/T_Dandelion_Normal.jpg"), ("b", "Bush/T_Bush-Leaves_Color.png", "Bush/T_Bush-Leaves_Normal.jpg"))}
    def cut(k, x0, x1, y0, y1): c, n = src[k]; n = n if n.size == c.size else n.resize(c.size, Image.LANCZOS); return c.crop((x0, y0, x1, y1)), n.crop((x0, y0, x1, y1))
    def put(cell, piece, w=None, x=.5, turn=0., base=0):
        """w: width in px; x: place of the root along the cell; turn: degrees to the left about the root"""
        c, n = piece; k = (w / c.width) if w else min((Q - 2 * M) / c.width, (Q - 2 * M) / c.height); sz = (max(1, round(c.width * k)), max(1, round(c.height * k))); c, n = c.resize(sz, Image.LANCZOS), n.resize(sz, Image.LANCZOS)
        F, G = Image.new("RGBA", (Q, Q)), Image.new("RGB", (Q, Q), (128, 128, 255)); o = (round(x * Q - sz[0] / 2), Q - M - sz[1] + base); F.paste(c, o); G.paste(n, o); r = (x * Q, Q - M)
        if turn: F = F.rotate(turn, Image.BICUBIC, center=r); G = G.rotate(turn, Image.BICUBIC, center=r)
        f = np.asarray(F, np.float32) / 255; g = np.asarray(G, np.float32) / 255
        if turn: a = np.radians(turn); v = g[..., :2] * 2 - 1; g = np.stack([(v[..., 0] * np.cos(a) - v[..., 1] * np.sin(a)) * .5 + .5, (v[..., 0] * np.sin(a) + v[..., 1] * np.cos(a)) * .5 + .5, g[..., 2]], -1)
        s = (slice(cell // 4 * Q, cell // 4 * Q + Q), slice(cell % 4 * Q, cell % 4 * Q + Q)); al = f[..., 3:]; d = A[s]; A[s] = np.concatenate([np.where(d[..., 3:] + al > .01, (f[..., :3] * al + d[..., :3] * d[..., 3:] * (1 - al)) / np.maximum(al + d[..., 3:] * (1 - al), 1e-3), 0), al + d[..., 3:] * (1 - al)], -1); N[s] = N[s] * (1 - al) + g * al
    for i, b in enumerate(((60, 450, 30, 507), (572, 985, 41, 508), (77, 443, 531, 1015), (655, 954, 550, 1015))): put(i, cut("t", *b))
    for i, b in enumerate(((32, 284, 772, 995), (376, 630, 773, 995), (759, 1010, 787, 995))): put(4 + i, cut("g", *b))
    put(7, cut("t", 412, 587, 335, 506), 250, .27); put(7, cut("t", 462, 625, 824, 1015), 250, .73)
    for i, b in enumerate(((34, 287, 519, 702), (762, 980, 542, 701), (380, 638, 584, 701))): put(8 + i, cut("g", *b))
    L = [cut("d", *b) for b in ((95, 151, 105, 248), (37, 92, 106, 248), (71, 113, 6, 115))]; fl = [cut("d", 198, 247, 70, 251), cut("d", 139, 193, 72, 251), cut("d", 4, 41, 60, 250)]
    for t, k, w in ((72, 0, 96), (-74, 1, 96), (50, 1, 104), (-48, 0, 104), (24, 2, 92), (-20, 1, 100)): put(11, L[k], w, .5, t)
    for t, k, w, x in ((10, 0, 82, .47), (-13, 1, 92, .54), (-3, 2, 56, .50)): put(11, fl[k], w, x, t)
    for i, b in enumerate(((67, 279, 273, 410), (777, 981, 273, 412), (401, 609, 288, 409))): put(12 + i, cut("g", *b))
    put(15, cut("b", 15, 479, 573, 1017)); A[..., :3] = grade(A[..., :3], .74, .92); t_ = A[:Q]; k_ = (np.clip((t_[..., :3].max(-1) - .42) / .16, 0, 1) * (t_[..., 0] > t_[..., 1] * .93))[..., None]; t_[..., :3] *= 1 - k_ * (1 - np.array([.56, .47, .34], np.float32));   # plume heads: old straw, not lit wicks
    q = np.zeros_like(A)
    for i in range(16): s = (slice(i // 4 * Q, i // 4 * Q + Q), slice(i % 4 * Q, i % 4 * Q + Q)); q[s] = spread(A[s])
    out(q, "weeds_a"); out(N, "weeds_n"); rough("weeds", .68); print("weeds")


def bark(name, d, **g): out(grade(im(f"Plants/{d}/T_{d}-Bark_Color.jpg", s=(1024, 1024)), **g), name + "_a"); out(im(f"Plants/{d}/T_{d}-Bark_Normal.jpg", s=(1024, 1024)), name + "_n"); rough(name, .86); print(name)


def stones():
    a = np.zeros((2048, 2048, 3), np.float32) + .3; n = np.zeros_like(a) + [.5, .5, 1.]
    for i, k in enumerate(("Rock-Formation-Mossy", "Rock-Mossy-01", "Rock-Mossy-02")): s = (slice(i // 2 * 1024, i // 2 * 1024 + 1024), slice(i % 2 * 1024, i % 2 * 1024 + 1024)); c = im(f"Rocks/Mossy/T_{k}_Color.jpg"); w = nd.binary_dilation(c.min(-1) > .93, iterations=3) & (c.min(-1) > .7); j = nd.distance_transform_edt(w, return_distances=False, return_indices=True); a[s] = grade(c[tuple(j)], .82, .74); n[s] = im(f"Rocks/Mossy/T_{k}_Normal.jpg")
    out(a, "mrock_a"); out(n, "mrock_n"); rough("mrock", .84); print("mrock")


if __name__ == "__main__":
    leaves("lf_oak", "Plants/Oak/T_Oak-Leaves_Color.png", "Plants/Oak/T_Oak-Leaves_Normal.jpg", sat=.66, gain=.92, warm=(1.06, 1., .90)); leaves("lf_pine", "Plants/Pine/T_Pine-Needles_Color.png", "Plants/Pine/T_Pine-Needles_Normal.jpg", sat=.60, gain=.80); leaves("lf_bush", "Plants/Bush/T_Bush-Leaves_Color.png", "Plants/Bush/T_Bush-Leaves_Normal.jpg", sat=.74, gain=.95)
    weeds(); bark("bk_oak", "Oak", sat=.8, gain=1.15); bark("bk_pine", "Pine", sat=.7); stones()
