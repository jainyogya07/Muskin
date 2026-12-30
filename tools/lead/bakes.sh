# one after the other, 2 threads each; waits for the halls first
S=/tmp/claude-0/s/544605272764/scratchpad; . $S/venv/bin/activate; cd /home/user/Muskin/tools/art
while pgrep -f "house.py hall_" >/dev/null; do sleep 3; done
q() { for j in "$@"; do set -- $j; [ -e $S/work/lead/logs/$2.done ] || { THREADS=2 python $1 $2 $S/raw --mid > $S/work/lead/logs/$2.log 2>&1 && touch $S/work/lead/logs/$2.done; }; done; }
q "grounds.py grounds" "road.py highway" "car.py highway_car" &
q "facade.py facade" "car.py carin" "road.py highway_loop" &
wait; echo all done
