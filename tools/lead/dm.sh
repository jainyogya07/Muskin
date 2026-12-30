#!/bin/bash
# dm.sh NAME "views" [cols] [width] [extra] : the old woman in the mirror
cd /home/user/Muskin; L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; C=${3:-2}; W=${4:-1920}; N=$(echo "$2" | tr ';' '\n' | wc -l); R=$(( (N + C - 1) / C )); H=$(( W / C * 9 / 16 * R )); timeout 110 node tools/shot.mjs "dev/dadi.html?cols=$C&ev=17&film=2&lights=${LI:-0:0,1:0,2:0,3:0,4:0.45,5:0}&${5:-torchon=1}&v=$2" $L/pic/$1.png --size=${W}x$H --timeout=100000 2>&1 | grep -v KHR_parallel | tail -${T:-12}
