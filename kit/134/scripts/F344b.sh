S=/tmp/claude-0/s/216819874483/scratchpad; cd $S; rm -rf f344b; mkdir f344b
for w in 0 22 45 67 90 112 135 180 225 270 292 315 337; do echo "falmouth now $w"; echo "falmouth 0.2 $w"; done > f344b.lst
for p in le-havre:0.2 rochefort:0.5 st-marys:0.4 st-peter-port:0.1 syracuse:0.2 portsmouth:0.1 st-malo:0.2 trapani:0.2 cabras:0.5 mgarr:0.15; do for w in 0 90 180 270; do echo "${p%%:*} now $w"; echo "${p%%:*} ${p##*:} $w"; done; done >> f344b.lst
for p in torbay weymouth st-helier san-fiorenzo; do for w in 0 90 180 270; do echo "$p now $w"; done; done >> f344b.lst
cat f344b.lst | xargs -P 4 -L 1 sh -c 'cd /tmp/claude-0/s/216819874483/scratchpad/pl; export LOG=1 TRK=1; if [ $0 = falmouth ]; then export COURSE=158 DEST=brest; KN=14; [ $1 = now ] || export MARK=1; else KN=12; export OUT=9000; fi; timeout 600 ../venv311/bin/python ../out344.py $0 $1 $2 $KN > ../f344b/$0_$1_$2.txt 2>&1'
date -u > $S/F344b.done
