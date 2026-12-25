S=/scratch
{ for p in funchal orotava syracuse ponta-delgada valletta santa-cruz-de-tenerife; do echo "w374 $p schooner 5"; done
for t in w374; do echo "$t ceuta schooner 5 330"; done
for p in ceuta gibraltar tarifa genoa syracuse messina ajaccio lipari santa-cruz-de-tenerife; do for t in o374 w374; do echo "$t $p schooner 5 fair"; done; done
for p in syracuse funchal; do for t in o374 w374; do echo "$t $p data/ships/frigate-36.yaml 5"; done; done
for p in ceuta gibraltar; do for t in o374 w374; do echo "$t $p data/ships/frigate-36.yaml 5 fair"; done; done; } > $S/r374v2.list
xargs -P 2 -L 1 sh -c 'cd /scratch/$0 && PYTHONPATH=.:tests nice -n 5 ../venv311/bin/python ../keep/roads374.py $1 $2 $3 $4 2>&1 | tail -1 | sed "s/^/$0 $4 /"' < $S/r374v2.list > $S/r374v2.txt
date -u > $S/R374v2.done
