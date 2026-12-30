#!/bin/bash
# gl.sh NAME "expr" "cam" "to" [fov] [size] [setup]   -> $L/pic/NAME.png   (Cycles, studio light, own textures)
S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; . $S/venv/bin/activate; mkdir -p $L/gl; cd /home/user/Muskin/tools/art
python $L/gl.py $L/gl/$1.glb "$2" "${7:-}" && python preview.py $L/gl/$1.glb $L/pic/$1.png --cam=$3 --to=$4 --fov ${5:-45} --size ${6:-900x700} --spp ${SPP:-24} --lights ${LIGHTS:-studio} --ev ${EV:-0} 2>&1 | grep -iE "error|warn|missing|saved" | head -8
