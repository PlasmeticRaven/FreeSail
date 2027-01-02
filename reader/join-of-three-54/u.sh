cd $(dirname $0)/..; while ! [ -e jn54/q.done ]; do sleep 5; done
(for d in merchant intent cruise; do for t in b1 p1; do echo "$t $d"; done; done) | xargs -P2 -I{} sh -c 'timeout 6900 v311b/bin/python d54.py {} >> out54/days2.txt 2>&1'
touch jn54/u.done
