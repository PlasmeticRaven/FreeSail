cd $(dirname $0); rm -f a.done
for s in "frigate-36 14" "brig 14" "bilander 14"; do for m in "b0 as" "b1 as" "b1 off"; do echo "$m $s"; done; done | xargs -P4 -I{} sh -c 'set -- {}; timeout 3000 ../v311b/bin/python go50.py $1 $2 $3 $4 > a-$1-$2-$3-$4.txt 2>&1'
touch a.done
