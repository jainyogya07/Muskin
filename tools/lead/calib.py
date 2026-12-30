import sys, os
sys.path.insert(0, "/home/user/Muskin/tools/art"); os.environ["TEXDIR"] = "/tmp/claude-0/s/544605272764/scratchpad/tex"
from room import *; import numpy as np
def run(kind, **k):
    R = Room("cal", 256); ALB["black"] = 0.5
    R.lmap(quad([-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], "black", 4, 4).chart(0, lambda V: V[:, :2]))
    R.light(kind, **k); bake(R, 64); a = R.out["lm0"][..., 0]; n = a.shape[0]; S = R.meta["lm_density"]; print(kind, "centre", a[int(1.03 * S) - 3:int(1.03 * S) + 3, int(1.03 * S) - 3:int(1.03 * S) + 3].mean(), "corner", a[int(.06 * S), int(.06 * S)])
run("point", pos=[0, 0, 1], power=9.0, group=0, r=.016); print("expect P/(4pi^2)", 9 / 4 / np.pi**2, " P/(4pi)/pi/pi", 9 / 4 / np.pi**3)
run("area", pos=[0, 0, 1], power=10.0, group=0, dir=[0, 0, -1], size=(.1, .1)); print("expect P/pi^2", 10 / np.pi**2)
run("sun", pos=[0, 0, 9], power=1.0, group=0, dir=[0, 0, -1]); print("expect 1/pi", 1 / np.pi)
run("world", pos=None, power=1.0, group=0); print("expect 1")
