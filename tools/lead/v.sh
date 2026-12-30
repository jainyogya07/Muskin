#!/bin/bash
# v.sh PLACE OUTNAME "views" "&switches" [cols] [size]
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; cd /home/user/Muskin; Z=${6:-1800x1012}
timeout 170 node tools/shot.mjs "dev/views.html?place=${1//+/%2B}&v=$3&cols=${5:-2}&ev=${EV:-17}$4" $L/pic/$2.png --size=$Z --timeout=160000 2>&1 | grep -v parallel_shader | tail -4; python3 -c "from PIL import Image; Image.open('$L/pic/$2.png').convert('RGB').save('$L/pic/$2.jpg',quality=88)"; rm -f $L/pic/$2.png
