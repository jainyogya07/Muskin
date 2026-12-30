#!/usr/bin/env python3
"""Fetches the scanned models the rooms use and converts them for tools/art/scan.py.

    python3 tools/scan/get.py               the models named in tools/art/*.py
    python3 tools/scan/get.py --all         every model listed in tools/scan/ids.json
    python3 tools/scan/get.py ID [ID ...]   these ones (Amazon ids, or fitout names such as chair.dining)

Sources: Amazon Berkeley Objects (CC BY 4.0) and the npm package fitout-assets 1.2.0 (Poly Haven, CC0). See CREDITS.md.
SCAN = folder for the converted models (default: where scan.py reads them), DL = folder for the downloads.
What is downloaded is only read as data. A model that is already converted is skipped.
"""
import csv, glob, gzip, json, os, re, subprocess, sys, tarfile, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
S = "/tmp/claude-0/s/544605272764/scratchpad"                                  # the path the art scripts know (tools/setup.sh links it)
SCAN = os.environ.get("SCAN", S + "/scan/m/").rstrip("/"); DL = os.environ.get("DL", S + "/dl"); RAW = os.path.join(os.path.dirname(SCAN), "raw")
ABO = "https://amazon-berkeley-objects.s3.amazonaws.com/3dmodels/"
FIT = "https://registry.npmjs.org/fitout-assets/-/fitout-assets-1.2.0.tgz"
IDS = json.load(open(os.path.join(HERE, "ids.json")))                          # {"abo": {id: [triangles, texture px]}, "fitout": {name: [...]}}


def fetch(url, path):
    if os.path.exists(path): return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with urllib.request.urlopen(url, timeout=300) as r, open(path + ".part", "wb") as f:
        while chunk := r.read(1 << 20): f.write(chunk)
    os.replace(path + ".part", path); return path


def named():
    text = "".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(REPO, "tools", "art", "*.py")))
    abo = sorted(set(re.findall(r"\bB0[0-9A-Z]{8}\b", text)))
    return abo + [n for n in IDS["fitout"] if re.search(r"[\"']" + re.escape(n) + r"[\"']", text)]


def convert(job):
    i, src, (tris, px) = job
    r = subprocess.run(["node", os.path.join(HERE, "read.mjs"), src, os.path.join(SCAN, i), f"--tris={tris}", f"--tex={px}"], cwd=REPO, capture_output=True, text=True)
    return i, r.returncode, (r.stderr or r.stdout).strip().splitlines()[-1:]


def main(args):
    want = list(IDS["abo"]) + list(IDS["fitout"]) if args == ["--all"] else args or named()
    want = [i for i in want if not os.path.exists(os.path.join(SCAN, i, "m.json"))]
    if not want: print("all models are there"); return 0
    abo = [i for i in want if re.fullmatch(r"B0[0-9A-Z]{8}", i)]; fit = [i for i in want if i not in abo]
    jobs, bad = [], []
    if abo:
        table = fetch(ABO + "metadata/3dmodels.csv.gz", os.path.join(DL, "abo", "3dmodels.csv.gz"))
        with gzip.open(table, "rt") as f: path = {r["3dmodel_id"]: r["path"] for r in csv.DictReader(f)}
        bad += [(i, "not in the catalogue") for i in abo if i not in path]

        def one(i):
            try: return i, fetch(ABO + "original/" + path[i], os.path.join(RAW, i + ".glb")), IDS["abo"].get(i, [12000, 2048])
            except Exception as e: return i, None, str(e)

        with ThreadPoolExecutor(4) as pool:
            for i, src, info in pool.map(one, [i for i in abo if i in path]):
                jobs.append((i, src, info)) if src else bad.append((i, info))
    if fit:
        tgz = fetch(FIT, os.path.join(DL, "fitout", "fitout.tgz")); root = os.path.join(DL, "fitout", "x")
        if not os.path.isdir(os.path.join(root, "package", "models")):
            os.makedirs(root, exist_ok=True)
            with tarfile.open(tgz) as t: t.extractall(root, filter="data")
        for n in fit:
            p = os.path.join(root, "package", "models", n + ".js")             # read.mjs takes the base64 text out of it; it is never run
            jobs.append((n, p, IDS["fitout"].get(n, [20000, 2048]))) if os.path.exists(p) else bad.append((n, "not in the package"))
    done = 0
    with ThreadPoolExecutor(4) as pool:
        for i, code, last in pool.map(convert, jobs):
            if code: bad.append((i, " ".join(last)))
            else: done += 1
    print(f"converted {done} of {len(want)}")
    for i, why in bad: print("  FAILED", i, why)
    return 1 if bad else 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
