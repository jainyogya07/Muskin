#!/bin/bash
# tools/look.sh PLACE OUT.jpg "view;view;…" [url switches]   packs raw/PLACE.glb and makes a contact sheet in the real renderer
R=/tmp/claude-0/s/544605272764/scratchpad/raw; for p in ${1//+/ }; do [ "$R/$p.glb" -nt "public/m/$p.glb" ] && node tools/pack.mjs "$R/$p.glb" "public/m/$p.glb" > /tmp/claude-0/pack_$p.log 2>&1; done
timeout 110 node tools/shot.mjs "dev/views.html?place=${1//+/%2B}&v=$3&ev=${EV:-17}&$4" "$2.png" --size=${SIZE:-1920x1080} 2>&1 | tail -3; python3 -c "from PIL import Image; Image.open('$2.png').convert('RGB').save('$2',quality=88)"; rm -f "$2.png"
