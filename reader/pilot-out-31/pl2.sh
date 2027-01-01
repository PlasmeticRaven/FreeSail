S=SCRATCH; cd $S
run() { cp -n /dev/null /dev/null; cd $S/$1; git checkout -q -- freesail; sed -i "$3" freesail/world/dealings.py; 
 timeout 2000 $S/v311b/bin/python -m pytest -q -o addopts= -p no:cacheprovider --slow tests/test_standard_case_7.py 2>&1 | grep -E "^FAILED|passed|failed" > $S/out34/pl2-$1.txt; echo "$2" >> $S/out34/pl2-$1.txt; git diff --shortstat >> $S/out34/pl2-$1.txt; }
run pp "angle never marked at a trim" "s/self.conn_trim_tick, self.conn_trim_off = now, off_wind/self.conn_trim_tick = now/" &
run pk "room to cast not asked" "s/tack = next((t for t in tacks if self._room_to_cast(pos, t, wind_from)), tacks\[0\])/tack = tacks[0]/" &
wait
