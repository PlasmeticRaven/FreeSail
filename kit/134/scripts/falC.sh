S=/scratch; P=$S/venv311/bin/python
cd $S; rm -rf falD; mkdir falD
for w in 90 45 67 112 135 270 292 315 337 0 22; do
echo "track now $w 158 0"; echo "track 0.2 $w 158 1"; done > falD.lst
cat falD.lst | xargs -P 3 -L 1 sh -c 'cd /scratch/$0; if [ $4 = 1 ]; then export MARK=1; fi; export COURSE=$3 LOG=1 TRK=1 DEST=brest; /scratch/venv311/bin/python ../out344.py falmouth $1 $2 14 > ../falD/$0_$1_$2_$3.txt 2>&1'
date -u > falD.done
