#!/bin/bash
# pr.sh NAME FILE "name,dist,yaw,pitch,fov,lift[,x,y,z];…" "&glow=1&beat=.4&place=studio&at=x,y,z" : loose things of a pack in the engine (dev/props.html). C columns, W width
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; cd /home/user/Muskin; N=$(echo "$3" | tr ';' '\n' | wc -l); C=${C:-3}; W=${W:-1920}; R=$(( (N + C - 1) / C )); H=$(( W / C * 9 / 16 * R ))
timeout 110 node tools/shot.mjs "dev/props.html?file=$2&cols=$C&v=${3//+/%2B}$4" $L/pic/$1.png --size=${W}x$H --timeout=100000 2>&1 | grep -v "KHR_parallel\|no errors"; $L/../../venv/bin/python -c "
from PIL import Image; Image.open('$L/pic/$1.png').convert('RGB').save('$L/pic/$1.jpg',quality=90)"; rm -f $L/pic/$1.png
