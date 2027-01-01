cd $(dirname $0); rm -f b.done
(for s in "frigate-36 14" "frigate-36 5" "frigate-36 28" "brig 5" "brig 25" "bilander 14" "bilander 25" "seventy-four 14"; do for m in "b0 as" "b1 as" "b1 off"; do echo "shift51 $m $s"; done; done
for c in "bilander 25 3,7,8" "bilander 20-38 3,7" "merchant-brig 25 3,7" "frigate-36 20-38 3,7" "brig 20-38 3,7" "seventy-four 25 3" "cutter 25 3" "topsail-schooner 25 3,7"; do for m in "b0 as" "b1 as" "b1 off"; do echo "spar50 $m $c"; done; done) | xargs -P4 -I{} sh -c 'set -- {}; timeout 3000 ../v311b/bin/python $1.py $2 $3 $4 $5 $6 > b-$1-$2-$3-$4-$5.txt 2>&1'
touch b.done
