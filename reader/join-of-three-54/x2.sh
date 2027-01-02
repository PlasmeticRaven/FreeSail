cd $(dirname $0)/..
(for s in 21 22 23 24; do echo $s; done) | xargs -P2 -I{} sh -c 'timeout 3400 v311b/bin/python jn54/bona8.py b0 {} 1 > jn54/t-b0-{}.txt 2>&1'
touch jn54/x2.done
