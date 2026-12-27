#!/bin/bash
# PNG library -> GPU compressed KTX2.  tools/textures.sh TEXDIR OUT name...
# albedo/orm: ETC1S (small); normal: UASTC RDO + zstd (clean highlights)
K="${KTX:-/tmp/claude-0/s/544605272764/scratchpad/ktx/usr}"; export LD_LIBRARY_PATH="$K/lib:$K/lib/x86_64-linux-gnu"; T=$1; O=$2; shift 2; mkdir -p "$O"
one() { n=$1; s=${2:-2048}; r=${3:-1024}; nn=${4:-1024}
  [ -f "$O/${n}_a.ktx2" ] || "$K/bin/toktx" --t2 --genmipmap --encode etc1s --clevel 2 --qlevel 190 --assign_oetf srgb --resize ${s}x$(identify -format '%[fx:h/w*'$s']' "$T/${n}_a.png") "$O/${n}_a.ktx2" "$T/${n}_a.png"
  [ -f "$O/${n}_r.ktx2" ] || "$K/bin/toktx" --t2 --genmipmap --encode etc1s --clevel 2 --qlevel 160 --assign_oetf linear --resize ${r}x$(identify -format '%[fx:h/w*'$r']' "$T/${n}_r.png") "$O/${n}_r.ktx2" "$T/${n}_r.png"
  [ -f "$O/${n}_n.ktx2" ] || "$K/bin/toktx" --t2 --genmipmap --encode uastc --uastc_quality 1 --uastc_rdo_l 1.2 --zcmp 18 --assign_oetf linear --resize ${nn}x$(identify -format '%[fx:h/w*'$nn']' "$T/${n}_n.png") "$O/${n}_n.ktx2" "$T/${n}_n.png"
}
export -f one; export K T O; printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'IFS=: read -r a b c d <<< "{}"; one $a $b $c $d' ; ls "$O" | grep _a.ktx2 | sed 's/_a.ktx2//' | python3 -c "import sys,json;print(json.dumps(sys.stdin.read().split()))" > "$O/index.json"; ls -la "$O" | awk '{s+=$5} END {print s/1e6 " MB total"}'
