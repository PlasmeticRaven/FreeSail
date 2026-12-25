while pgrep -f ph_batch.sh >/dev/null; do sleep 20; done
cd /scratch/p4 && /scratch/venv311/bin/python /scratch/ph_all.py new2 53 0 >> /scratch/ph_batch.log 2>&1
