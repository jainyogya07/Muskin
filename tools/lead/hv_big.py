import sys, os, pickle; sys.path.insert(0, os.path.dirname(__file__)); import numpy as np, hv
D = pickle.load(open("/tmp/claude-0/s/544605272764/scratchpad/raw/caro/bigcar_look.pkl", "rb")); C = D["C"].copy(); bare = C.sum(1) < 1e-3; base = dict(iron=(.20, .15, .12), wood_raw=(.22, .17, .12), rubber=(.03, .03, .03), ground=(.14, .12, .10), linen=(.45, .40, .30), chute=(.35, .36, .36), caro_skin=(.12, .05, .05), caro_eye=(.6, .5, .4), caro_pole=(.75, .75, .78), caro_rag=(.3, .1, .1), caro_bulb=(1, .8, .4))
vm = np.empty(len(C), object); vm[D["F"].ravel()] = np.repeat(D["M"], 3)
for m, c in base.items(): k = bare & (vm == m); C[k] = c
C = np.where((vm == "caro_skin")[:, None], base["caro_skin"], C); C = np.where((vm == "caro_eye")[:, None], base["caro_eye"], C)
VW = dict(a=[((3.5, 17, 1.6), (0, 0, 4.4), 36), ((-13, 10, 2.2), (0, 0, 4.4), 36), ((8, -14, 2.5), (0, 0, 4.6), 36)], b=[((-.9, 6.0, 5.4), (0, 2.4, 6.3), 28), ((1.4, 7.5, 1.7), (0, 0, 4.4), 48), ((-6.6, 6.5, 2.2), (-3.6, 1.6, 2.8), 34)], c=[((6.0, 7.0, 1.7), (2.6, .6, 1.6), 40), ((-6, -9, 7.5), (0, -1.5, 5.4), 40), ((0, 6.2, 3.9), (0, 0, 4.1), 40)])
hv.render([(D["P"], D["F"], C)], VW[sys.argv[2]], sys.argv[1], size=(640, 720), spp=10, sun=3.2, smooth=False)
