S=SCRATCH; cd $S
git -C p1 worktree add -q --detach $S/pp HEAD 2>/dev/null
run() { # name sedexpr
 cd $S/pp; git checkout -q -- freesail; sed -i "$2" freesail/world/dealings.py; echo "== $1 $(git diff --shortstat)"
 timeout 1500 $S/v311b/bin/python -m pytest -q -o addopts= -p no:cacheprovider tests/test_standard_case_7.py tests/test_ports.py -n 2 2>&1 | grep -E "^FAILED|passed|failed" | cut -c1-200; git checkout -q -- freesail; }
run base "s/zzzz/zzzz/"
run "trim: one great turn alone" "s/max(points, off_turned \/ units.POINT) >= PILOT_TRIM_POINTS/points >= PILOT_TRIM_POINTS/"
run "trim: at four points drawn" "s/max(points, off_turned \/ units.POINT) >= PILOT_TRIM_POINTS/max(points, off_turned \/ units.POINT \/ 2.0) >= PILOT_TRIM_POINTS/"
run "trim: the angle never marked at a trim" "s/self.conn_trim_tick, self.conn_trim_off = now, off_wind/self.conn_trim_tick = now/"
run "trim: every half minute of no account" "s/off_turned = abs(units.wrap_pi(off_wind - self.conn_trim_off))/off_turned = 9.0/"
run "room to cast not asked" "s/tack = next((t for t in tacks if self._room_to_cast(pos, t, wind_from)), tacks\[0\])/tack = tacks[0]/"
touch $S/out34/pl.done
