#!/bin/bash
# car4.sh PAGE "q1" "q2" "q3" "q4": four pictures of an actor page in one sheet pic/c.jpg
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; p=$1; shift; i=0; for q in "$@"; do i=$((i+1)); $L/act.sh $p c$i "$q" 900x700 | grep -v "no errors" & [ $((i%2)) = 0 ] && wait; done; wait
N=$i /tmp/claude-0/s/544605272764/scratchpad/venv/bin/python -c "
import os
from PIL import Image
L='$L/pic/'; n=int(os.environ['N']); o=Image.new('RGB',(1800,700*((n+1)//2)))
for i in range(n): o.paste(Image.open(L+f'c{i+1}.jpg').resize((900,700)),((i%2)*900,(i//2)*700))
o.save(L+'c.jpg',quality=86)"
