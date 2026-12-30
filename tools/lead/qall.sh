#!/bin/bash
# qall.sh "FILE NAME" "FILE NAME" … : quick bakes one after the other, the queue sleeps
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; touch $L/hold; for a in "$@"; do set -- $a; LIM=400 $L/qb.sh $1 $2 > $L/logs/qa_$2.txt 2>&1; echo "$2 done $(date +%T)" >> $L/logs/qall.txt; done; rm -f $L/hold; echo ALL >> $L/logs/qall.txt
