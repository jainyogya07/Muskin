#!/bin/bash
# p.sh NAME "query" seconds "shots" "eval" -> contact sheet pic/NAME.jpg
S=/tmp/claude-0/s/544605272764/scratchpad; cd /home/user/Muskin; rm -f $S/work/lead/pic/$1_*.png; timeout 170 node tools/play.mjs "$2" $3 $S/work/lead/pic/$1.png --shots=$4 --w=${W:-640} --h=${H:-360} "--eval=$5" $X 2>&1 | grep -v "^$" | tail -${N:-22}; $S/venv/bin/python $S/work/lead/sheet.py $S/work/lead/$1.jpg ${C:-3} $(ls $S/work/lead/pic/$1_*.png | sort -V)
