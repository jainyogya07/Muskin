#!/bin/bash
# car.sh raw "cam|to|fov" ... -> pic/car.jpg (all at once, side by side)
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; . $S/venv/bin/activate; export TEXDIR=$S/tex; cd /home/user/Muskin/tools/art; f=$1; shift; i=0
for q in "$@"; do i=$((i+1)); IFS='|' read a b c <<< "$q"; THREADS=${TH:-1} python preview.py $S/raw/$f.glb $L/pic/car$i.jpg --cam=$a --to=$b --lights ${LI:-studio} --size ${SZ:-900x900} --spp ${SPP:-12} --fov $c 2>&1 | grep -i "error\|trace" & done; wait
N=$i python3 -c "
import os
from PIL import Image
L='$L/pic/'; I=[Image.open(L+f'car{i+1}.jpg') for i in range(int(os.environ['N']))]; o=Image.new('RGB',(sum(a.width for a in I),I[0].height)); x=0
for a in I: o.paste(a,(x,0)); x+=a.width
o.save(L+'car.jpg',quality=88)"
