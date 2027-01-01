S=SCRATCH; cd $S
P=$(awk 'NR%4==1' ports.txt | paste -sd,),falmouth,st-malo,brest
timeout 1500 v311b/bin/python sw34.py p0 out34/fal-p0-6.json falmouth ways:at h:6 winds:0 winds:22 winds:45 winds:270 winds:337 > out34/fal-p0-6.log 2>&1
for t in p0 p1; do timeout 5000 v311b/bin/python in34.py $t out34/in-$t.json $P > out34/in-$t.log 2>&1; done
for t in p0 p1; do timeout 1500 v311b/bin/python in34.py $t out34/bare-$t.json falmouth,plymouth,leghorn,naples,toulon bare > out34/bare-$t.log 2>&1; done
touch out34/in.done
