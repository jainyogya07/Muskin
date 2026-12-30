# v3.sh OUT.png "page?query" WxH   one engine picture, last lines of the log
cd /home/user/Muskin; node tools/shot.mjs "$2" "$1" --size=${3:-1800x506} --timeout=110000 2>&1 | grep -v KHR_par | tail -4 | cut -c1-700
