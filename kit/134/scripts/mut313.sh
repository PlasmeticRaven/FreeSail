S=/scratch; cd $S/anc; P=$S/venv311/bin/python; F=freesail/evolutions/runner.py; cp $F /tmp/runner_ok.py
t() { echo "== $1"; timeout 900 $P -m pytest -q --no-header -p no:cacheprovider tests/test_anchor_first.py 2>&1 | grep -E "^FAILED|passed|failed" | sed 's/ - .*//' ; cp /tmp/runner_ok.py $F; }
t "as built"
sed -i 's/for i in stopped + let_be}/for i in stopped}/' $F; t "the casts still in its way"
sed -i 's/        if evo.id in ANCHORINGS and i.script is None/        if evo.id == "come_to_anchor" and i.script is None/; s/            if evo.id in ANCHORINGS and i.script is None/            if evo.id == "come_to_anchor" and i.script is None/' $F; t "only come to an anchor"
sed -i 's/        if inst.evo.id != "let_go_anchor":/        if True:/' $F; t "no work gives way"
sed -i 's/            if idle >= got.wanted:/            if False:/' $F; t "all work held"
python3 - <<'X'
p="freesail/evolutions/runner.py"; s=open(p).read(); a="        # Free to begin now: a failing precondition rejects the order outright.\n"; assert a in s
open(p,"w").write(s.replace(a,"        self._let_be_for_the_anchor(ship, let_be)\n"+a))
X
t "put off before the refusal"
git diff --stat
