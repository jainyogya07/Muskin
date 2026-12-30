import sys, os, pickle; sys.path.insert(0, "/home/user/Muskin/tools/art"); sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, horse as H, hv
PAL = np.array([(.17, .14, .11), (.62, .54, .40), (.03, .025, .02), (.07, .045, .03), (.40, .03, .03), (.62, .42, .10), (.04, .12, .26), (.62, .42, .12), (.30, .02, .02), (.68, .60, .42), (.02, .02, .02), (.02, .02, .025), (.8, .8, .8), (.35, .02, .02)])
S = pickle.load(open("/home/user/Muskin/tools/art/cache/horse.pkl", "rb")); out = []; V = []
def put(pose, dx, dy=0, lift=0.):
    M = H.pose_mats(pose, lift)
    for s in S: P, _ = H.bend(s["P"], s["N"], s["J"], s["K"], M); out.append((P + [dx, dy, 0], s["F"], PAL[s["C"]]))
put({}, 0); put(H.JUMP, 8, 0, .15)
T = (0, .1, 1.0); V = [((-4.2, .6, 1.5), T, 30), ((-.75, 2.3, 1.75), (0, .95, 1.62), 24), ((1.3, 2.0, 1.62), (0, .95, 1.62), 24)]
hv.render(out, V, sys.argv[1], spp=int(sys.argv[2]) if len(sys.argv) > 2 else 14)
