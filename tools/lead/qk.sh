#!/bin/bash
# qk.sh FILE NAME : quick bake into raw/quick, packed into public/m under the real name, then look for holes
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; $L/bk.sh $1 $2 --quick $S/raw/quick; cd /home/user/Muskin; node tools/holes.mjs $2 --map=$L/pic/h_$2.png --top=0 $3
