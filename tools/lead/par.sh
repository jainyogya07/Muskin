#!/bin/bash
# par.sh: every line on stdin "NAME|query|sec|shots|eval" runs at the same time (at most 3)
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead
while IFS='|' read -r n q s sh ev; do [ -z "$n" ] && continue; ( $L/p.sh "$n" "$q" "$s" "$sh" "$ev" > $L/logs/$n.txt 2>&1 ) & done; wait
