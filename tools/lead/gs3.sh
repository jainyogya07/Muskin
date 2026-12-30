#!/bin/bash
# gs3.sh OUT name:pose:eye:mid …   three views of each: whole, face, from behind. KEY = lamp in front of them
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; O=$1; shift; q=""
for a in "$@"; do IFS=: read -r n p e m <<< "$a"; q="$q${q:+;;}$n|$p,0.4,2.7,1.30,0,0,$m,44;$p,0.16,0.80,$(awk "BEGIN{print $e+.05}"),0,0.05,$(awk "BEGIN{print $e-.03}"),36;$p,-1.4,-1.0,1.5,0,0,$m,58|&key=${KEY:-7}"; done
$L/gs.sh "$O" "$q"
