import sys, time; sys.path.insert(0, "/home/user/Muskin/tools/art"); import dollhouse as D, mini as MI, pickle
R, it = D.make("dollhouse"); t = time.time(); o = MI.unwrap(it, 4096); print("unwrap", round(time.time() - t, 1)); pickle.dump(o, open(D.RAW + "/dh/uw.pkl", "wb"))
