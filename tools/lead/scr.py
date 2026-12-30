import sys, os; sys.path[:0] = ["/home/user/Muskin/tools/art"]
import people as P, cast
L = "/tmp/claude-0/s/544605272764/scratchpad/work/lead/ppl"; Q = cast.WHO["maa"]
C = [(dict(jawOpen=1.3), 0.), (dict(jawOpen=1.2, scream=.15, browUp=.4), 0.), (dict(jawOpen=1.0, scream=.35, browUp=.3), 0.), (dict(jawOpen=1.1, browUp=.4), .010), (dict(jawOpen=1.2, scream=.2, browUp=.4), .012), (dict(jawOpen=1.0, sneer=.5, browUp=.4), .018)]
for i, (c, ch) in enumerate(C): os.makedirs(f"{L}/c{i}", exist_ok=True); P.build("maa", {**Q, "dress": lambda h, D: None, "hair": [], "scream": ch, "sew": lambda h, D: [], "channels": dict(J=c, S=Q["channels"]["S"])}, f"{L}/c{i}", False)
