#!/bin/bash
# act.sh PAGE OUT "query" [size] : one picture of an actor page
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; cd /home/user/Muskin; timeout 110 node tools/shot.mjs "dev/$1.html?$3" $L/pic/$2.png --size=${4:-900x900} --timeout=100000 2>&1 | grep -v parallel_shader | tail -5; python3 -c "from PIL import Image; Image.open('$L/pic/$2.png').convert('RGB').save('$L/pic/$2.jpg',quality=88)"; rm -f $L/pic/$2.png
