#!/bin/bash
# pk.sh name…   packs people for the game (body + small json), prints sizes
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; cd /home/user/Muskin
printf '%s\n' "$@" | xargs -P 4 -I{} bash -c "node tools/pack.mjs $L/ppl/{}.glb public/m/{}.glb --skin | tail -1"; touch src/scenes/index.js
