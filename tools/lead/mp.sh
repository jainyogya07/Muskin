# mp.sh [flags]  build + pack the giant (one copy), touch
cd /home/user/Muskin; S=/tmp/claude-0/s/544605272764/scratchpad; L=$S/work/lead; TAIL=30 $L/mk.sh "$@" > $L/logs/maalik.log 2>&1; tail -1 $L/logs/maalik.log | cut -c1-500; grep -i "error\|Traceback" -A6 $L/logs/maalik.log | tail -8 | cut -c1-500
node tools/pack.mjs $S/raw/big/maalik.glb public/m/maalik.glb --skin --metres --less=${LESS:-.70} --err=.0008 2>&1 | tail -1 | cut -c1-300; touch src/scenes/index.js
