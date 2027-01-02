cd $(dirname $0); rm -f c.done
for a in "b0 new brig 5,10 270,225" "b1 new brig 1.5,2.5 270,0,90,180" "b0 new brig 1.5,2.5 270,0,90,180" "b0 old brig 5,10 270,225"  "b1 new xebec 1.5,2.5 270,0,90,180" "b1 old brig 1.5,2.5 270,0,90,180" "b0 new xebec 2.5 270,0,90,180" "b1 new cutter 2.5 270,0,90,180" "b0 new cutter 2.5 270,0,90,180" "b1 new brig 5,10 270,225"; do echo "$a"; done | xargs -P3 -I{} sh -c 'set -- {}; timeout 3000 ../v311b/bin/python conn51.py $1 $2 $3 $4 $5 > c-$1-$2-$3-$4.txt 2>&1'
touch c.done
