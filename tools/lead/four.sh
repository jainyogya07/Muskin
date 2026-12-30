#!/bin/bash
# four.sh PAGE q1 q2 q3 q4 -> pic/g.jpg (2x2)
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; P=$1; shift; i=0; for q in "$@"; do i=$((i+1)); $L/act.sh $P h$i "$q" ${SIZE:-800x600} & done; wait
python3 -c "
from PIL import Image
import sys
n=int(sys.argv[1]); im=[Image.open('$L/pic/h%d.jpg'%(i+1)) for i in range(n)]; w,h=im[0].size; o=Image.new('RGB',(w*min(n,2),h*((n+1)//2)))
for i,a in enumerate(im): o.paste(a,((i%2)*w,(i//2)*h))
o.save('$L/pic/g.jpg',quality=88)" $i
