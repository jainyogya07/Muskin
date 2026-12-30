#!/bin/bash
# Puts back what the art tools need and git does not hold (a new cloud session starts without it). Linux.
#   bash tools/setup.sh FOLDER [step ...]      FOLDER = a scratch folder outside the repo. No step named = all of them.
#   steps: node venv ktx tex maps cache scan flora fonts human helpers  (tex needs ktx; maps needs venv and tex; flora and fonts need venv)
# The art scripts know one fixed path (OLD below). If it does not exist, it becomes a link to FOLDER.
# Downloads are only unpacked and read; nothing in them is run. A step that is already done is skipped.
set -euo pipefail
OLD=/tmp/claude-0/s/544605272764/scratchpad
REPO="$(cd "$(dirname "$0")/.." && pwd)"
[ $# -ge 1 ] || { sed -n '2,6p' "$0"; exit 2; }
S="$(mkdir -p "$1" && cd "$1" && pwd)"; shift
STEPS="${*:-node venv ktx tex maps cache scan flora fonts human helpers}"
if [ ! -e "$OLD" ]; then mkdir -p "$(dirname "$OLD")"; ln -sfn "$S" "$OLD"; echo "linked $OLD -> $S"
elif [ "$(readlink -f "$OLD")" != "$(readlink -f "$S")" ]; then echo "note: $OLD already exists and the art scripts read from there, not from $S"; fi
mkdir -p "$S"/{dl,raw,scan/m,tex,fonts} "$S"/work/lead/{pic,logs}

npmx() { # npmx FOLDER package@version : the npm tarball, unpacked as FOLDER/package
  [ -d "$1/package" ] && return 0; mkdir -p "$1"; (cd "$1" && f=$(npm pack --silent "$2" | tail -1) && tar -xzf "$f")
}

step_node() ( cd "$REPO"; [ -d node_modules ] || npm ci --no-fund --no-audit )

step_venv() {
  [ -x "$S/venv/bin/python" ] || python3 -m venv "$S/venv"
  "$S/venv/bin/pip" install -q bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 scikit-image==0.26.0 pillow==13.0.0 numba==0.68.1 \
    fonttools==4.69.1 brotli==1.2.1 xatlas==0.0.11 mapbox_earcut==2.1.0 opencv-python-headless==5.1.0.95
}

step_ktx() {
  [ -x "$S/ktx/usr/bin/toktx" ] && return 0; mkdir -p "$S/dl/ktx"
  curl -sSfL -o "$S/dl/ktx/k.deb" https://github.com/KhronosGroup/KTX-Software/releases/download/v4.4.2/KTX-Software-4.4.2-Linux-x86_64.deb
  dpkg -x "$S/dl/ktx/k.deb" "$S/ktx"
}

# The PNG library back from the game's compressed textures. A little is lost in compression:
# good for baking and atlases; do NOT make a KTX2 again from these (make that sheet anew with its textures*.py instead).
step_tex() {
  local f n
  export LD_LIBRARY_PATH="$S/ktx/usr/lib:$S/ktx/usr/lib/x86_64-linux-gnu" K="$S/ktx/usr/bin/ktx" T="$S/tex"
  for f in "$REPO"/public/tex/*.ktx2; do n=$(basename "$f" .ktx2); [ -f "$T/$n.png" ] || printf '%s\0' "$n"; done |
    REPO="$REPO" xargs -0 -r -P 4 -I{} bash -c '"$K" extract --transcode rgba8 "$REPO/public/tex/{}.ktx2" "$T/{}.png"'
  python3 -I - "$REPO/src/data/same.json" "$T" <<'EOF'
import json, os, shutil, sys
for name, kept in json.load(open(sys.argv[1])).items():          # textures with the same content are stored once
    a, b = f"{sys.argv[2]}/{kept}.png", f"{sys.argv[2]}/{name}.png"
    if os.path.exists(a) and not os.path.exists(b): shutil.copy(a, b)
EOF
}

step_maps() { # carved height maps that sit next to the textures (made by our own code; the pictures made on the way are not used)
  [ -f "$S/tex/carve_h.npy" ] && [ -f "$S/tex/panel_h.npy" ] && return 0
  local M="$S/maps"; mkdir -p "$M"; cp "$S/tex/oak_dark_a.png" "$S/tex/mahog_a.png" "$M/"
  ( cd "$REPO/tools/art" && "$S/venv/bin/python" textures2.py "$M" trim_gold cart panel && TEXDIR="$M" "$S/venv/bin/python" textures10.py carve )
  cp "$M"/*.npy "$S/tex/"
}

step_cache() { # simulated cloth (our own code, slow to make again: tools/art/cloth.py and windows.py)
  local f d; mkdir -p "$S/cloth"
  for f in "$REPO"/tools/art/cache/{cloth,tex}/*.npz; do d="$S/cloth"; [[ $f == */cache/tex/* ]] && d="$S/tex"; [ -e "$d/$(basename "$f")" ] || cp "$f" "$d/"; done
}

step_scan() { SCAN="$S/scan/m/" DL="$S/dl" python3 "$REPO/tools/scan/get.py"; }

step_flora() { # trees, bushes, grass and rocks as arrays (tools/art/flora.py)
  [ -f "$S/scan/m/flora/Grass-Tuft.npz" ] && return 0
  npmx "$S/dl/mav" com.mavrodiev.asset-library@1.4.0
  local P="$S/dl/mav/package"; mkdir -p "$S/scan/m/flora"
  ( cd /tmp && "$S/venv/bin/python" -I "$REPO/tools/art/fbx_npz.py" "$S/scan/m/flora" "$P"/Plants/{Oak,Pine,Bush,Grass,Dandelion}/*.fbx "$P"/Rocks/Mossy/*.fbx > "$S/work/lead/logs/flora.log" 2>&1 )
}

step_fonts() {
  local f
  for f in caveat cinzel homemade-apple im-fell-english kalam la-belle-aurore limelight playfair-display reenie-beanie rye special-elite; do
    npmx "$S/dl/fonts/$f" "@fontsource/$f@5"
  done
  "$S/venv/bin/python" -I - "$S" <<'EOF'
import glob, os, re, sys
from fontTools.ttLib import TTFont
S = sys.argv[1]
for p in glob.glob(S + "/dl/fonts/*/package/files/*.woff2"):
    m = re.match(r"(.+)-latin-(400|600|700|900)-(normal|italic)\.woff2$", os.path.basename(p))
    if m: f = TTFont(p); f.flavor = None; f.save(f"{S}/fonts/{m[1]}-{m[2]}-{m[3]}.ttf")
EOF
}

step_human() { # MakeHuman data (CC0) for tools/art/human.py and mh.py
  npmx "$S/dl/mhd" makehuman-data@0.0.2
  npmx "$S/dl/ara/x" ara3d-data@1.4.0
  [ -f "$S/dl/mhx/makehuman/data/targets.npz" ] && return 0
  "$S/venv/bin/pip" download -q --no-deps makehuman==1.3.2 -d "$S/dl/mh"
  mkdir -p "$S/dl/mhx"; python3 -I -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$S"/dl/mh/makehuman-1.3.2-*.whl "$S/dl/mhx"
}

step_helpers() { # the small scripts of the last sessions, where the notes expect them
  local f
  for f in "$REPO"/tools/lead/*; do [ -e "$S/work/lead/$(basename "$f")" ] || cp "$f" "$S/work/lead/"; done
  chmod +x "$S"/work/lead/*.sh
}

for step in $STEPS; do
  declare -F "step_$step" >/dev/null || { echo "unknown step: $step"; exit 2; }
  echo "== $step ($(date +%T))"; "step_$step"
done
echo "done. Use:  . $S/venv/bin/activate;  cd $REPO/tools/art;  export TEXDIR=$S/tex"
