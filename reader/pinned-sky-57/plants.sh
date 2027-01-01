# each half put back in turn on a copy of the hash (run in its tree), then the mend of the plane; tests/test_pinned_sky.py
PY=$1; MEND=$2
run(){ echo "## $1"; PYTHONPATH=$PWD timeout 300 $PY -m pytest -q -p no:cacheprovider --slow -n1 tests/test_pinned_sky.py 2>&1 | grep -E "^FAILED|passed|failed|100%"; git checkout -q -f HEAD; }
git checkout -q -f HEAD
sed -i 's/pinned = self.first_hull.scenario.sky/pinned = self.scenario.sky/' freesail/core/world.py; git diff --stat | tail -1; run "the pin read from the followed hull"
sed -i 's/self.conditions = (self.hulls.get(self.followed) or self.players).conditions/self.conditions = self.__dict__["_own"].conditions/' freesail/core/world.py; git diff --stat | tail -1; run "another hull has the first hull's"
sed -i 's/pinned = self.first_hull.scenario.sky/pinned = self.players.scenario.sky/' freesail/core/world.py; git diff --stat | tail -1; run "the pin read from the player's ship (my own)"
git apply $MEND; run "the plane mend on the hash"
