S=/scratch; cd $S/prz4; PY=$S/venv311/bin/python; : > $S/mut221.txt
run() { echo "== $1" >> $S/mut221.txt; $PY -m pytest -q -n 0 tests/test_prize_home.py -k "told or players_hand" 2>&1 | grep -E "^FAILED|passed|failed" | cut -c1-200 >> $S/mut221.txt; git checkout -q -- freesail; git apply --include='freesail/*' $S/m2.patch; }
sed -i 's/ or _held(body):$/:/' freesail/world/squadrons.py; run "the rule lets a held prize go"
sed -i 's/self.made\[f"told land {vid}"\] = int(world.clock.tick)/pass/; s/self.made\[f"told gone {vid}"\] = int(world.clock.tick)/pass/' freesail/world/squadrons.py; run "told every minute"
sed -i 's/crew.record(Severity.URGENT, kind/crew.record(Severity.NOTABLE, kind/' freesail/world/squadrons.py; run "told quietly"
sed -i 's/^        if self.held:$/        if False:/' freesail/world/captains.py; run "parted by order, struck and not told"
sed -i 's/(self.seated and not self.stand_in) or bool(getattr(self, "aside", False))/(self.seated and not self.stand_in)/' freesail/world/captains.py; run "the player's hand no hold"
sed -i 's/        if self._business.get("parted") and self.state == "in company":/        if False:/' freesail/world/captains.py; run "his again, and still in company"
date -u >> $S/mut221.txt; touch $S/mut221.done
