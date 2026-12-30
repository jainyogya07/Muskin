#!/bin/bash
# gs.sh OUT "name|views|extra query;;name|…"   people inside the game, one row of cells each, joined into one picture (C = cells a row, W = width)
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; OUT=$1; C=${C:-3}; W=${W:-1500}; H=$((W/C*9/16)); cd /home/user/Muskin; . $S/venv/bin/activate; rm -f $L/pic/gs_*.png
export L C W H; i=0; IFS='%' read -ra R <<< "${2//;;/%}"
for r in "${R[@]}"; do IFS='|' read -r n v x <<< "$r"; k=$(awk -F';' '{print int((NF+'$C'-1)/'$C')}' <<< "$v"); (node tools/shot.mjs "dev/guest.html?name=$n&cols=$C&v=$v$x" $L/pic/gs_$(printf %02d $i).png --size=${W}x$((H*k)) --timeout=100000 2>&1 | grep -v "KHR_par" | tail -2 | sed "s/^/$n: /" | cut -c1-300) & i=$((i+1)); [ $((i % ${J:-3})) = 0 ] && wait; done; wait
python - <<PY
from PIL import Image; import glob
f=sorted(glob.glob("$L/pic/gs_*.png")); m=[Image.open(x).convert("RGB") for x in f]; o=Image.new("RGB",(m[0].width,sum(i.height for i in m))); y=0
for i in m: o.paste(i,(0,y)); y+=i.height
o.save("$OUT",quality=88); print(o.size)
PY
