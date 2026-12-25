S=/scratch; cd $S/trunktree
printf '%s\n' "leak 6" "strait 10" "the-channel-observed 10" "captive 14" "gate-5b-passage 17" "gate-5b-passage-schooner 17" "channel-east 22" "lugger-roscoff 23" "biscay-south 23" | xargs -P 1 -L 1 sh -c 'nice -n 6 /scratch/venv311/bin/python /scratch/e330.py /scratch/day/x359_$0.json $0 $1' > $S/X359.txt 2>&1
date -u > $S/X359.done
