"""python textures5.py TEXDIR [names]   sunroom: terracotta floor, one big leaf (0..1 uv: u across, v along the rib)"""
import sys, numpy as np
import textures as T, texlib as L
from texlib import *


def terracotta(): T.tiles("terracotta", 4, 4, False, ((0, "#5a2f1f"), (.35, "#7d4630"), (.7, "#96583c"), (1, "#b27a58")), ((0, "#6a3a27"), (1, "#a56a4a")), 91, .72, bevel=.05, gw=.014, grout="#6e6a5c")


def bigleaf():
    u, v = uv(); x = (u - .5) * 2; ax = np.abs(x); rib = np.exp(-(ax / .018) ** 2); s = v * 15 - ax * 5.2; side = np.exp(-((s - np.round(s)) / .055) ** 2) * smooth(ax, .02, .06); cell = noise(5, 30, 400, 1.0); big = noise(6, 2, 30, 1.6); wav = np.cos(2 * np.pi * (s - np.round(s)))
    h = .55 + .10 * wav * (1 - .3 * ax) + .02 * cell - .22 * side + .35 * rib; base = np.stack([.030 + 0 * u, .098 + 0 * u, .018 + 0 * u], -1) * (1 + .28 * big + .12 * cell + .10 * wav)[..., None]; vein = np.array([.115, .20, .055]); a = base * (1 - .75 * np.clip(side + rib, 0, 1))[..., None] + vein * (.75 * np.clip(side + rib, 0, 1))[..., None]
    spot = smooth(noise(9, 6, 120, 1.4), 2.1, 2.6)[..., None]; a = a * (1 - spot) + np.array([.12, .075, .025]) * spot; edge = smooth(ax, .95, 1.0)[..., None]; a = a * (1 - .5 * edge) + np.array([.13, .10, .03]) * .5 * edge
    from PIL import Image
    enc = lambda c: (np.clip(np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, 1) ** (1 / 2.4) - .055), 0, 1) * 255 + .5).astype(np.uint8); d = T.OUT if hasattr(T, "OUT") else "/tmp/claude-0/s/544605272764/scratchpad/tex"
    Image.fromarray(enc(a)).save(f"{d}/bigleaf_a.png"); Image.fromarray((normal(h.astype(np.float32), .5) * .5 + .5).clip(0, 1).__mul__(255).astype(np.uint8)).save(f"{d}/bigleaf_n.png"); Image.fromarray((np.stack([np.clip(.85 + .15 * h, 0, 1), np.clip(.36 + .05 * cell + .25 * spot[..., 0], .2, .9), 0 * h], -1) * 255).astype(np.uint8)).save(f"{d}/bigleaf_r.png")


for n in sys.argv[2:] or ("terracotta", "bigleaf"): globals()[n](); print(n, flush=True)
