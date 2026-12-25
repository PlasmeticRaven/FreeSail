S=/scratch; P=$S/venv311/bin/python
cd $S; rm -rf falC; mkdir falC
for w in 270 315 0 45 90 225 180; do
echo "track now $w 169 0"; echo "track now $w 158 0"; echo "track 0.2 $w 158 1"; done > falC.lst
cat falC.lst | xargs -P 3 -L 1 sh -c 'cd /scratch/$0; if [ $4 = 1 ]; then export MARK=1; fi; export COURSE=$3 LOG=1; /scratch/venv311/bin/python ../out344.py falmouth $1 $2 14 > ../falC/$0_$1_$2_$3.txt 2>&1'
date -u > falC.done
