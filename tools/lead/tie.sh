#!/bin/bash
cd /home/user/Muskin; L=/tmp/claude-0/s/544605272764/scratchpad/work/lead
(node tools/shot.mjs "dev/hands.html?kind=axe&poses=wrist,palm&thread=1&cols=2&torch=1&film=2&ev=15" $L/pic/tie1.png --size=1920x540 --timeout=60000 2>&1 | grep -v parallel) & (node tools/shot.mjs "dev/hands.html?kind=fist&poses=wrist,idle&thread=1&cols=2&torch=1&film=2&ev=15" $L/pic/tie2.png --size=1920x540 --timeout=60000 2>&1 | grep -v parallel) & wait; . $L/../../venv/bin/activate; python $L/sheet.py $L/pic/tie.jpg 1 $L/pic/tie1.png $L/pic/tie2.png
