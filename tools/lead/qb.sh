#!/bin/bash
# qb.sh FILE NAME : quick bake with all cores; the queue's bake (raw/q) sleeps meanwhile
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; p=$(pgrep -f "$S/raw/q( |\$)" | tr '\n' ' '); [ -n "$p" ] && kill -STOP $p; trap '[ -n "$p" ] && kill -CONT $p' EXIT
T=4 timeout ${LIM:-112} $L/bk.sh $1 $2 --quick $S/raw/quick 2>&1 | grep -v "^ *hall.*webp" | tail -4
