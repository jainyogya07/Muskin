#!/bin/bash
# build the old woman: dadi.sh [tex] [nocloth]
S=/tmp/claude-0/s/544605272764/scratchpad; . $S/venv/bin/activate; cd /home/user/Muskin/tools/art; THREADS=3 timeout 280 python dadi.py $S/raw/q "$@" 2>&1 | grep -v "Info\|no import" | tail -14; cd ../..
if [[ " $* " == *" tex "* ]]; then rm -f public/tex/dadi_?.ktx2 public/tex/sari_?.ktx2; bash tools/textures.sh $S/tex public/tex dadi:2048:1024:2048 sari:1024:512:1024 2>&1 | tail -1; fi
node tools/pack.mjs $S/raw/q/dadi.glb public/m/dadi.glb --skin | tail -1
