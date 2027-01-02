cd $(dirname $0)
while ! [ -e c.done ]; do sleep 3; done
V=../v311b/bin/python
(echo "CONN=1 $V conn51.py b1 new brig 2.5 270,0,90,180 > d-conn-b1.txt"; echo "CONN=1 $V conn51.py b0 new brig 5 225,90 > d-conn-b0.txt"; echo "$V conn51.py b0 new brig 5 90 >> d-conn-b0.txt"
echo "$V ../ord42.py > d-ord.txt"; echo "$V ../comeb46.py b1 > d-come.txt"; echo "$V ../man46.py xebec > d-man.txt"
for k in 0.5 2.5; do for t in b0 b1; do for s in brig xebec cutter; do echo "$V ../near46.py $t $k $s manacles,dodman,lizard > d-near-$t-$k-$s.txt"; done; done; done) | xargs -P4 -I{} sh -c 'timeout 3300 sh -c "{} 2>&1"'
touch d.done
