S=/scratch
( for s in 101 31 1805 9001 19 23 53 64 77 88 123 314 500 777 2024 7 11 42 1 2 3 4 5 6 8 9 10 12 13 14 15 16 17 18; do echo "p6 p6 $s 0"; done
  for s in 101 31 1805 9001 19 23 53 64 77 88 123 314 500 777 2024 7 11 42 1 2 3 4 5 6 8 9 10 12 13 14 15 16 17 18; do echo "t5 t5 $s 0"; done
) | xargs -P 2 -L1 bash -c 'cd /scratch/$0 && /scratch/venv311/bin/python /scratch/ph_all.py $1 $2 $3 >> /scratch/ph_batch5.log 2>&1'
date -u > /scratch/P1.done
