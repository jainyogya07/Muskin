#!/bin/bash
# bk.sh FILE NAME [--quick|--mid|] OUT : bake one place, then pack it
S=/tmp/claude-0/s/544605272764/scratchpad; . $S/venv/bin/activate; cd /home/user/Muskin/tools/art; O=${4:-$S/raw/q}; mkdir -p $O
THREADS=${T:-2} python $1.py $2 $O $3 > $S/work/lead/logs/bk_$2.log 2>&1 && cd ../.. && node tools/pack.mjs $O/$2.glb public/m/$2.glb > $S/work/lead/logs/pk_$2.log 2>&1; echo "$2 exit $?"; tail -3 $S/work/lead/logs/bk_$2.log | grep -v Info; tail -3 $S/work/lead/logs/pk_$2.log
