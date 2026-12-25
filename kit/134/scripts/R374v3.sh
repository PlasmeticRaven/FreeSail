S=/tmp/claude-0/s/216819874483/scratchpad
rm -f $S/R374v3.done
while [ ! -e $S/G374.done ]; do sleep 5; done
{ for p in tarifa gibraltar ceuta orotava funchal ustica syracuse ponta-delgada valletta; do for t in olay2 lay2; do echo "$t $p schooner 5"; done; done
for t in olay2 lay2; do echo "$t ceuta schooner 5 330"; done
for p in ceuta gibraltar tarifa syracuse messina ajaccio lipari santa-cruz-de-tenerife genoa; do for t in olay2 lay2; do echo "$t $p schooner 5 fair"; done; done
for p in syracuse funchal ustica; do for t in olay2 lay2; do echo "$t $p data/ships/frigate-36.yaml 5"; done; done
for p in ceuta gibraltar tarifa; do for t in olay2 lay2; do echo "$t $p data/ships/frigate-36.yaml 5 fair"; done; done; } > $S/r374v3.list
xargs -P 4 -L 1 sh -c 'cd /tmp/claude-0/s/216819874483/scratchpad/$0 && PYTHONPATH=.:tests ../venv311/bin/python ../keep/roads374.py $1 $2 $3 $4 2>&1 | tail -1 | sed "s/^/$0 [$4] /"' < $S/r374v3.list > $S/r374v3.txt
date -u > $S/R374v3.done
