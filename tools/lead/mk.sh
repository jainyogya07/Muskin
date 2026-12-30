# mk.sh [flags]  build the giant Owner, print the log
cd /home/user/Muskin/tools/art; S=/tmp/claude-0/s/544605272764/scratchpad; . $S/venv/bin/activate; export TEXDIR=$S/tex THREADS=4; python maalik.py $S/raw/big "$@" 2>&1 | grep -v "no import\|^Fra\|^Warn\|^$" | tail -${TAIL:-24} | cut -c1-${CUT:-700}
