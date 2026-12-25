PY=/scratch/venv311/bin/python
( for s in 101 31 1805 9001 19 23 53 64 77 88 123 314 500 777 2024; do echo "p3 new $s 1"; done
  for s in 7 11 42 1 2 3 4 5 6 8 9 10 12 13 14 15 16 17 18; do echo "p3 new $s 0"; done
  for s in 101 31 1805 9001 19 23 53 64 77 88 123 314 500 777 2024 7 11 42 1 2 3 4 5 6 8 9 10 12 13 14 15 16 17 18; do echo "trk trunk $s 0"; done
) | xargs -P 2 -L1 bash -c 'cd /scratch/$0 && /scratch/venv311/bin/python /scratch/ph_all.py $1 $2 $3 >> /scratch/ph_batch.log 2>&1'
