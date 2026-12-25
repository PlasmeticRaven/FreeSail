S=/scratch; cd $S/m341
P="$S/venv311/bin/python -m pytest -q -p no:cacheprovider tests/test_rock_reach.py"
try(){ # name file python-expr
 cp $2 $S/mut/keep330.py; $S/venv311/bin/python - "$2" "$3" "$4" <<'P'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1,(s.count(a),a); open(p,'w').write(s.replace(a,b))
P
 echo "== $1"; $P 2>&1 | grep -E "^FAILED|passed|failed" | cut -c1-150; cp $S/mut/keep330.py $2; }
try "list without the run" freesail/world/ground.py "length, run_m=DANGERS_RUN_M" "length"
try "three points" freesail/world/chart.py "along = min(max(fx * ux + fy * uy, -half), half)" "along = 0.0"
try "a cable at least" freesail/world/chart.py "            reach = f.strikes_within
" "            reach = f.berth
"
try "lookout" freesail/world/lookout.py "return off > reach_m + swath" "return False"
try "master" freesail/world/reckoning.py "for f, off, _berth in passes if off <= f.strikes_within]" "for f, off, _berth in passes if off <= f.berth]"
try "instrument" freesail/api/readings.py "if off <= f.strikes_within" "if off <= units.CABLE"
try "loader" freesail/core/replay.py "                    report.words += lying_words(world)
" ""
try "the beacon" freesail/world/chart.py 'elif seen_as == "danger" or (f.kind == "beacon" and self.on_a_danger(f)):' 'elif seen_as == "danger":'
try "the sunken rock's half cable" freesail/world/chart.py "more = JUDGED_MARGIN * size if self.shows else SUNKEN_MARGIN_M" "more = JUDGED_MARGIN * size"
try "the judged quarter" freesail/world/chart.py "more = JUDGED_MARGIN * size if self.shows else SUNKEN_MARGIN_M" "more = 0.0 if self.shows else SUNKEN_MARGIN_M"
try "a source's own size" freesail/world/chart.py '        if self.extent_by == "source":
            return size
' ''
try "held" freesail/world/ground.py "return self._touch(_draught(ship) + AFLOAT_MARGIN_M, dangers)[0] is not None" "return True"
try "extent_by read" freesail/world/chart.py "if by and (by not in EXTENT_BY or size <= 0.0):" "if False:"
git status -s; date -u > $S/mut330b.done
