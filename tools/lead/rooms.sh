# rooms.sh  pictures (light and depth) of the rooms in his ribs
cd /home/user/Muskin; O=/tmp/claude-0/s/544605272764/scratchpad/raw/own/rooms
one() { node tools/art/ortho.mjs $2 $O/$1.f32 $3 768x512 near=$4 > $O/$1.log 2>&1; node tools/art/ortho.mjs $2 $O/$1_z.f32 $3 768x512 near=$4 depth >> $O/$1.log 2>&1; echo $1 $(tail -1 $O/$1.log | cut -c1-120); }
( one library library -5.4,5.4,0,7.2 -2 & one hall hall_b -1.9,1.9,0,2.53 4.5 & one kitchen kitchen -2.55,2.55,0,3.4 .25 & wait )
( one lounge baithak_b 2.3,11.9,0,6.4 .5 & one bedroom bedroom_b -7.33,-3.17,0,2.77 .3 & one dining dining -3.2,3.2,0,3.4 .4 & wait )
