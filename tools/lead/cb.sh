#!/bin/bash
# cb.sh NAME "query of dev/carousel.html without cam" "cam|to|fov[|more];…" : one picture each, all at once, on one sheet
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; cd /home/user/Muskin; i=0; rm -f $L/pic/$1_c*.png; IFS=';' read -ra V <<< "$3"
for v in "${V[@]}"; do IFS='|' read -r c t f m <<< "$v"; (timeout 100 node tools/shot.mjs "dev/${PAGE:-carousel}.html?$2&cam=$c&to=$t&fov=$f&$m" $L/pic/$1_c$i.png --size=${Z:-960x600} --timeout=95000 2>&1 | grep -v "KHR_parallel\|no errors" | cut -c1-600 | head -${N:-6}) & i=$((i+1)); [ $((i % ${J:-3})) = 0 ] && wait; done; wait
$S/venv/bin/python - $1 ${C:-2} <<'PY'
import sys, glob, re
from PIL import Image
L="/tmp/claude-0/s/544605272764/scratchpad/work/lead/pic/"; n,c=sys.argv[1],int(sys.argv[2]); f=sorted(glob.glob(L+n+"_c*.png"),key=lambda x:int(re.findall(r"_c(\d+)",x)[0])); im=[Image.open(x).convert("RGB") for x in f]; w,h=im[0].size; r=-(-len(im)//c); o=Image.new("RGB",(w*c,h*r)); [o.paste(q,(w*(i%c),h*(i//c))) for i,q in enumerate(im)]; o.save(L+n+".jpg",quality=88)
PY
