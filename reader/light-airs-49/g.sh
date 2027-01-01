cd $(dirname $0); S=$(dirname $PWD)
while ! [ -e ch.done ]; do sleep 5; done
for c in "gain0.8 1" "gain0.8 3" "gain0.8 5" "gain0.8 7" "gain0.5 3"; do for t in b0 b1; do echo "$t $c"; done; done | xargs -P4 -I{} sh -c 'set -- {}; timeout 2400 ../v311b/bin/python ch49.py '$S'/$1 $2 $3 > ga-$1-$2-$3.txt 2>&1'
touch g.done
