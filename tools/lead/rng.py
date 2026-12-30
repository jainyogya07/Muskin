import sys, json, struct, subprocess
for f in sys.argv[1:]:
    b = subprocess.run(["git","show",f[4:]],capture_output=True,cwd="/home/user/Muskin").stdout if f.startswith("git:") else open(f,"rb").read()
    n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); print(f)
    for m in j["meshes"]:
        for p in m["primitives"]:
            a = j["accessors"][p["attributes"]["POSITION"]]; print("  ", j["materials"][p["material"]]["name"], a["componentType"], a.get("normalized"), [round(x/32767 if a["componentType"]==5122 else x,3) for x in a["min"]], [round(x/32767 if a["componentType"]==5122 else x,3) for x in a["max"]], j["accessors"][p["indices"]]["count"]//3)
