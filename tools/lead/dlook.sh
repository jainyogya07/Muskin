#!/bin/bash
# four looks at her in the test corridor: dlook.sh OUT.jpg [pose]
cd /home/user/Muskin; S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; P=${2:-oKnit}; X=${3:-smile=0.2}
(timeout 100 node tools/shot.mjs "dev/guest.html?name=dadi&ev=12.5&film=2&torch=1&cols=2&$X&v=$P,0.10,1.20,1.42,0,0.45,1.36,26;$P,0.62,1.0,1.40,0,0.45,1.36,26" $L/pic/dl1.png --size=1920x540 --timeout=90000 2>&1 | grep -v "eye 8\|parallel") &
(timeout 100 node tools/shot.mjs "dev/guest.html?name=dadi&ev=17&film=2&cols=2&$X&v=$P,-0.75,0.75,1.45,0,0.42,1.36,26;$P,1.1,1.7,1.2,0,0.2,0.80,52" $L/pic/dl2.png --size=1920x540 --timeout=90000 2>&1 | grep -v "eye 8\|parallel") & wait
. $S/venv/bin/activate; python $L/sheet.py $1 1 $L/pic/dl1.png $L/pic/dl2.png
