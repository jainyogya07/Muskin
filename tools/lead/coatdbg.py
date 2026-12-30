import bpy, sys, numpy as np
sys.path.insert(0,'/home/user/Muskin/tools/art')
import human as H, people as PP, ownsuit as OS
h=H.Human(gender=1, age=54, weight=.50, muscle=.25, height=1.78, seed=31); OD=PP.Dress(h,"ownStand",.010); coat,zw=OS.dress(h,OD); np.savez('/tmp/claude-0/s/544605272764/scratchpad/work/lead/coat.npz',V=coat.V,F=coat.F,weld=coat.weld,rim=coat.rim(),neck=h.J["neck"],zw=zw)
