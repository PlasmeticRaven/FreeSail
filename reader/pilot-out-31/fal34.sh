S=SCRATCH; cd $S
W="winds:0 winds:22 winds:45 winds:67 winds:90 winds:135 winds:180 winds:225 winds:270 winds:292 winds:315 winds:337"
for h in 3 6 9 12 15; do timeout 3000 v311b/bin/python sw34.py p1 out34/fal-p1-$h.json falmouth ways:at h:$h $W > out34/fal-$h.log 2>&1; done; touch out34/fal.done
