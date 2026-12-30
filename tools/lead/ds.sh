#!/bin/bash
# ds.sh OUT.jpg : her chair: without and with the mirror
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead
(LI=${LI:-4:0.3} $L/dm.sh ds1 "${1:-5.9,4.0,68,-6,1.4,1,1,0.5,oSit,40;3.4,3.4,72,-2,1.4,1,1,0.5,oSit,50}" 2 1920 "torchon=1&lit=0.3&shade=1") & (LI=${LI:-4:0.3} $L/dm.sh ds2 "${2:-3.6,4.5,270,-3,1.4,1,1,0.5,oSit,30;5.6,3.75,276,-2,1.4,1,1,0.5,oSit,22}" 2 1920 "torchon=1&lit=0.3&shade=1") & wait
. $L/../../venv/bin/activate; python $L/sheet.py $L/pic/ds12.jpg 1 $L/pic/ds1.png $L/pic/ds2.png
