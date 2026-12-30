# tp.sh [flags]  build + pack the three in one
cd /home/user/Muskin/tools/art; S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; . $S/venv/bin/activate; export TEXDIR=$S/tex THREADS=4; python teeno.py $S/raw/big "$@" 2>&1 | grep -v "no import\|^Fra\|^Warn\|^$\|Deprec\|me = bpy" > $L/logs/teeno.log; tail -${TAIL:-1} $L/logs/teeno.log | cut -c1-600; cd ../..
node tools/pack.mjs $S/raw/big/teeno.glb public/m/teeno.glb --skin --metres --less=${LESS:-.62} --err=.0012 2>&1 | tail -1 | cut -c1-300; touch src/scenes/index.js
[ -n "$LO" ] && node tools/pack.mjs $S/raw/big/teeno.glb public/m/teeno_lo.glb --skin --metres --less=.36 --err=.005 2>&1 | tail -1 | cut -c1-300; touch src/scenes/index.js
