cd $(dirname $0)/..; while ! [ -e jn54/b10.done ]; do [ $(pgrep -fc "jn54/bona8.py") -lt 3 ] && break; sleep 5; done
(for s in 8 10 11 7 6 12; do echo "bona8.py p1 $s s-"; done; for s in 8 7 10 11; do echo "bonamend2.py p1 $s m2-"; done; for s in 5 9; do echo "bona8.py p1 $s s-"; done) | xargs -P3 -I{} sh -c 'set -- {}; timeout 3400 v311b/bin/python jn54/$1 $2 $3 1 > jn54/$4$3.txt 2>&1'
touch jn54/q.done
