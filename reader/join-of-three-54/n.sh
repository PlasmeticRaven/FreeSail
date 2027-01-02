cd $(dirname $0)/..
while ! [ -e jn54/t.done ]; do sleep 5; done
for s in frigate-36 merchant-brig; do for p in manacles,dodman,lizard eddystone,rame,start; do for t in b0 gm; do echo "near46.py $t 12 $s $p"; done; done; done | xargs -P2 -I{} sh -c 'f=$(echo {} | tr " ," "__"); timeout 3400 v311b/bin/python {} > jn54/n-$f.txt 2>&1'
touch jn54/n.done
