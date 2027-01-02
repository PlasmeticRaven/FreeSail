cd $(dirname $0)/..; while ! [ -e jn54/q.done ]; do sleep 5; done
(for s in 13 14 15 16 17 18 19 20 21 22 23 24; do echo "p1 $s s-"; done; for s in 17 18 19 20 21 22 23 24; do echo "b0 $s s-b0-"; done) | xargs -P2 -I{} sh -c 'set -- {}; timeout 3400 v311b/bin/python jn54/bona8.py $1 $2 1 > jn54/$3$2.txt 2>&1'
touch jn54/x.done
