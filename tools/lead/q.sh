#!/bin/bash
# q.sh : bake queue. every line of queue.txt = "FILE NAME MODE"; one after the other, low priority
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; touch $L/queue.txt $L/queue_done.txt
while true; do
  l=$(head -1 $L/queue.txt); if [ -z "$l" ]; then sleep 4; continue; fi
  sed -i 1d $L/queue.txt; set -- $l; t=$(date +%s); T=${T:-3} nice -n 8 $L/bk.sh $1 $2 "${3/full/}" > $L/logs/q_$2.txt 2>&1; echo "$2 $3 $(( $(date +%s) - t ))s $(head -1 $L/logs/q_$2.txt)" >> $L/queue_done.txt
done
