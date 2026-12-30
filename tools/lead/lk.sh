#!/bin/bash
# lk.sh NAME PLACES VIEWS EXTRA : sheet of views, own temp file, so several can run at the same time
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; cd /home/user/Muskin; N=$(echo "$3" | tr ';' '\n' | wc -l); C=${C:-3}; W=${W:-1920}; R=$(( (N + C - 1) / C )); H=$(( W / C * 9 / 16 * R ))
timeout 170 node tools/shot.mjs "dev/views.html?place=${2//+/%2B}&cols=$C&ev=${EV:-17}&$4&v=$3" $L/pic/$1.png --size=${W}x$H --timeout=160000 2>&1 | grep -v "KHR_parallel\|no errors"; $L/../../venv/bin/python -c "
from PIL import Image; Image.open('$L/pic/$1.png').convert('RGB').save('$L/pic/$1.jpg',quality=90)"
