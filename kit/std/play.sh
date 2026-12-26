# play.sh TREE SCENARIO LINESFILE OUT [SEED]: the console, its lines typed from a file
S=/KIT; cd /home/user/$1
timeout 900 python3.11 -B -m freesail.ui.console --scenario data/scenarios/$2.yaml ${5:+--seed $5} --saves $S/std/saves --consent-records $S/std/consent < $3 > $4 2>&1; echo "exit $?" >> $4
