cd $(dirname $0)/..
(for s in 1 2 3; do echo $s; done) | xargs -P2 -I{} sh -c 'timeout 3400 v311b/bin/python jn54/claim675.py p1 {} 60 > jn54/claim-{}.txt 2>&1'
touch jn54/z.done
