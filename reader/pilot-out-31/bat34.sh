# bat34.sh NAME TREE "ways:x ..." N
S=SCRATCH; cd $S
N=$4
for i in $(seq 0 $((N-1))); do
 P=$(awk "NR%$N==$i" ports.txt | paste -sd,)
 timeout 9000 v311b/bin/python sw34.py $2 out34/$1-$i.json $P $3 > out34/$1-$i.log 2>&1 &
done; wait; touch out34/$1.done
