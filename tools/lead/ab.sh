#!/bin/bash
# ab.sh OUT PLACE VIEWS "extra1" "extra2" … : the same views with different settings, one under the other (all at the same time)
L=/tmp/claude-0/s/544605272764/scratchpad/work/lead; cd /home/user/Muskin; O=$1; P=${2//+/%2B}; V=$3; shift 3; i=0; N=$(echo "$V" | tr ';' '\n' | wc -l); C=${C:-$N}; W=${W:-1600}; R=$(( (N + C - 1) / C )); H=$(( W / C * 9 / 16 * R ))
for e in "$@"; do i=$((i+1)); timeout 160 node tools/shot.mjs "dev/views.html?place=$P&cols=$C&ev=${EV:-17}&$e&v=$V" $L/pic/ab_$i.png --size=${W}x$H --timeout=150000 2>&1 | grep -v "KHR_parallel\|no errors" & done; wait
$L/../../venv/bin/python - "$O" $i <<'P'
import sys; from PIL import Image
L='/tmp/claude-0/s/544605272764/scratchpad/work/lead/'; a=[Image.open(L+'pic/ab_%d.png'%(i+1)).convert('RGB') for i in range(int(sys.argv[2]))]; w=Image.new('RGB',(a[0].width,sum(x.height for x in a))); y=0
for x in a: w.paste(x,(0,y)); y+=x.height
w.save(L+sys.argv[1],quality=92)
P
