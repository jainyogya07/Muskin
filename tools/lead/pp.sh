#!/bin/bash
# pp.sh "tex|" name...   builds people side by side in the background (max J at a time)
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; . $S/venv/bin/activate; export TEXDIR=$S/tex; TX=$1; shift; cd /home/user/Muskin/tools/art; export L TX THREADS=${THREADS:-1}
printf '%s\n' "$@" | xargs -P ${J:-3} -I{} bash -c 'python people.py $L/ppl $TX {} > $L/logs/pp_{}.log 2>&1; echo "exit $?" >> $L/logs/pp_{}.log'
