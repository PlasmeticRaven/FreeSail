cd $(dirname $0); S=$(dirname $PWD)
while ! [ -e g.done ]; do sleep 5; done
for c in "six 4.0" "six 1.0"; do for t in b0 b1; do echo "$t $c"; done; done | xargs -P4 -I{} sh -c 'set -- {}; timeout 2400 ../v311b/bin/python ch49b.py '$S'/$1 $2 $3 > h-$1-$2-$3.txt 2>&1'
touch h.done
