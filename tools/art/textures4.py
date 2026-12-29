"""python textures4.py : cloth and pictures of the big living room (boucle, tealrug, art_gold) and the burnt skin sheet is in furnace.py"""
import numpy as np
from texlib import *
T = "/tmp/claude-0/s/544605272764/scratchpad/tex"


def boucle():
    d, i, p = voronoi(3, 9000, k=2); r = 1 - np.clip(d[..., 0] * 95, 0, 1) ** 2; tw = n01(5, 60, 700, 1.2); h = r * .7 + tw * .5 + .25 * n01(9, 3, 30, 1.6)
    c = mix(col("#b3a792"), col("#d3c8b5"), np.clip(h * .8, 0, 1)); c = c * (1 + .06 * noise(4, 2, 12, 1.4)[..., None]); save(T, "boucle", c, h, .93 - .05 * r, 4.0, 0, .35, 1024)


def modernrug():
    """thick grey blue rug with worn silver lines"""
    u, v = uv(); w = noise(7, 2, 20, 1.6) * .012; a = np.abs(((u + v * .5 + w) * 5) % 1 - .5) * 2; b = np.abs(((u - v * .5 + w * 1.3) * 5) % 1 - .5) * 2; ln = np.maximum(smooth(a, .93, .97), smooth(b, .93, .97)) * n01(2, 3, 90, 1.1) * 1.4
    pile = n01(8, 200, 1000, .4); e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); br = smooth(e, .030, .034) * (1 - smooth(e, .044, .048)); c = mix(col("#23272e"), col("#3a4048"), np.clip(n01(3, 3, 60, 1.5) * .7 + pile * .4 - .1, 0, 1)); g = np.clip(ln + br, 0, 1); c = mix(c, col("#a08a5e"), g * .75); save(T, "rug_m", c, pile * .8 - g * .25, .95 - .25 * g, 4.0, 0, .7, 2048)


def art():
    """a big abstract picture: black, ivory and gold leaf; from far away it is a face"""
    u, v = uv(); x, y = (u - .5) * 2, (v - .5) * 2; w1, w2 = noise(1, 2, 24, 1.7) * .10, noise(2, 2, 24, 1.7) * .10; X, Y = x + w1, y + w2
    base = mix(col("#cfc4ae"), col("#1a1815"), smooth(noise(5, 2, 40, 1.9) * .3 + Y * .4 + np.abs(X) * .9 - .35, -.1, .25)); st = noise(6, 3, 300, 1.1, 1, 9); base = base * (1 + .10 * st[..., None])
    f = np.exp(-(((X) / .46) ** 2 + ((Y + .05) / .62) ** 2) ** 2); base = mix(base, col("#b3a489") * (1 + .10 * st[..., None]), f * .75); ex = np.exp(-(((np.abs(X) - .19) / .085) ** 2 + ((Y + .16) / .055) ** 2)); mo = np.exp(-((X / .13) ** 2 + ((Y - .30) / .045) ** 2)); no = np.exp(-(((X - .03) / .025) ** 2 + ((Y - .05) / .16) ** 2)); base = mix(base, col("#15120f"), np.clip(ex * 1.2 + mo + no * .5, 0, .93))
    dr = smooth(noise(8, 2, 500, .9, 22, 1), .9, 1.8) * smooth(Y, -.2, .6); base = mix(base, col("#0d0b0a"), dr * .8); g = smooth(noise(9, 2, 60, 1.6) + .8 * (1 - np.abs(X - Y * .4 + .55) * 3), .9, 1.1); gl = mix(col("#7a5418"), col("#e0b45a"), n01(10, 20, 400, 1.0)); base = mix(base, gl, g); h = n01(11, 6, 600, 1.0) * .6 + .4 * n01(6, 3, 300, 1.1, 1, 9) + .2 * g; save(T, "art_gold", base, h, .62 - .34 * g, 5.0, .85 * g, .5, 1024)


if __name__ == "__main__": boucle(); modernrug(); art()
