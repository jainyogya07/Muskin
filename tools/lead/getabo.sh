#!/bin/bash
# getabo.sh ID[:tris[:tex]] ...   fetch + read, 4 at a time
S=/tmp/claude-0/s/544605272764/scratchpad; cd /home/user/Muskin
one(){ IFS=: read -r id t x <<< "$1"; S=/tmp/claude-0/s/544605272764/scratchpad; [ -f $S/scan/raw/$id.glb ] || { p=$(python3 -c "import pickle;print(pickle.load(open('$S/dl/abo/ix.pkl','rb'))['$id']['path'])"); curl -s -m 200 -o $S/scan/raw/$id.glb "https://amazon-berkeley-objects.s3.amazonaws.com/3dmodels/original/$p"; }; node tools/scan/read.mjs $S/scan/raw/$id.glb $S/scan/m/$id --tris=${t:-12000} --tex=${x:-2048}; ls -la $S/scan/raw/$id.glb | awk '{print "   ",$5/1e6,"MB"}'; }
export -f one; printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'one {}'
