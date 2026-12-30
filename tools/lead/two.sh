#!/bin/bash
# two.sh PAGE "query1" "query2" -> pic/g.jpg
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; $L/act.sh $1 g1 "$2" & $L/act.sh $1 g2 "$3" & wait
python3 -c "
from PIL import Image
a=Image.open('$L/pic/g1.jpg');b=Image.open('$L/pic/g2.jpg');o=Image.new('RGB',(a.width+b.width,max(a.height,b.height)));o.paste(a,(0,0));o.paste(b,(a.width,0));o.save('$L/pic/g.jpg')"
