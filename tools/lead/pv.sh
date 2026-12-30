#!/bin/bash
# pv.sh raw "cam1|to1|fov1" "cam2|to2|fov2" -> pic/o.jpg
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; . $S/venv/bin/activate; export TEXDIR=$S/tex; cd /home/user/Muskin/tools/art; i=0
for q in "$2" "$3"; do i=$((i+1)); IFS='|' read a b c <<< "$q"; python preview.py $S/raw/$1.glb $L/pic/o$i.jpg --cam=$a --to=$b --lights ${LI:-studio} --size 700x900 --spp 14 --fov $c >/dev/null 2>&1 & done; wait
python3 -c "
from PIL import Image
a=Image.open('$L/pic/o1.jpg');b=Image.open('$L/pic/o2.jpg');o=Image.new('RGB',(a.width+b.width,a.height));o.paste(a,(0,0));o.paste(b,(a.width,0));o.save('$L/pic/o.jpg')"
