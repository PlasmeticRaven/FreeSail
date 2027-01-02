cd $(dirname $0)/..
while ! [ -e out53/rough.done ]; do sleep 5; done
for s in xebec merchant-xebec polacre tartane brig; do for o in 70 90 170; do for t in b0 b1; do echo "$t $s player $o 7 -v"; done; done; done > lg53/jobs
for s in xebec merchant-xebec polacre tartane frigate-36; do for o in 90 170; do for t in b0 b1; do echo "$t $s captain $o 7 -v"; done; done; done >> lg53/jobs
xargs -P4 -I{} sh -c 'f=$(echo {} | tr " " "-"); timeout 2000 v311b/bin/python lg53/gale53.py {} > lg53/g-$f.txt 2>&1' < lg53/jobs
touch lg53/a.done
