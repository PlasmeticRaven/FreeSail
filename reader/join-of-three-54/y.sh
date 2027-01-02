cd $(dirname $0)/..
(for s in 11 15 8 10 7 14; do echo "$s"; done) | xargs -P1 -I{} sh -c 'timeout 3400 v311b/bin/python jn54/bonamend3.py p1 {} 1 > jn54/m3-{}.txt 2>&1'
touch jn54/y.done
