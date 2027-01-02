cd $(dirname $0)/..
(for s in 15 8 10 11 7 14 23 13 6 12 16 9 5 1 2 4; do echo $s; done) | xargs -P4 -I{} sh -c 'timeout 3400 v311b/bin/python jn54/bona9.py p1 {} 1 >> jn54/new.txt 2>&1'
touch jn54/v.done
