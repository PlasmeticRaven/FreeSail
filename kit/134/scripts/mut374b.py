"""Fault 374: each part of the guard taken out in turn, in a copy of the tree, and which tests fail."""
import os, subprocess, sys, shutil
S = "/scratch"
T, M = f"{S}/r374", f"{S}/m374"
P = "freesail/world/captains.py"; B = "freesail/world/brains.py"
src = {f: open(f"{T}/{f}").read() for f in (P, B)}
MUT = [
 ("he never stands on", P, 'if leg.kind != "road" or dist_nm <= AT_THE_ROAD_NM or self._no_ground() is None:', 'if True:'),
 ("the wind beyond the road is not looked at", P, 'return foul or bool(self._stops_at(leg, p))', 'return bool(self._stops_at(leg, p))'),
 ("the tide is not looked at", P, 'return foul or bool(self._stops_at(leg, p))', 'return foul'),
 ("he stands on for ever", P, 'if leg.kind != "road" or dist_nm <= AT_THE_ROAD_NM or self._no_ground() is None:', 'if leg.kind != "road" or self._no_ground() is None:'),
 ("he never lies to for another glass", P, 'self._business["lies_to_till"] = p.tick + LIES_TO_GLASS_S\n                return True', 'pass'),
 ("he never stands back for the road", P, 'if dist is not None and dist > AT_THE_ROAD_NM:', 'if False:'),
 ("he keeps the leg beyond the road", P, 'self.leg_i -= 1', 'pass'),
 ("he waits the glass out whatever the ground", P, '        if self._no_ground() is not None:\n            if p.tick < till:', '        if True:\n            if p.tick < till:'),
 ("at anchor when he gives the order", P, 'self._waiting_at_road = True\n            self.give("come to an anchor", why=why)', 'self._waiting_at_road = True\n            self.give("come to an anchor", why=why)\n            self._enter("at anchor")'),
 ("never at anchor when it holds her", P, 'if p.anchor_down:\n                self._enter("at anchor")\n            if', 'if'),
 ("an anchoring that came to nothing leaves him waiting", P, 'if p.anchor_down or p.anchoring:\n                return\n            self._waiting_at_road = False', 'if True:\n                return\n            self._waiting_at_road = False'),
 ("the forecastle is not asked", P, '        no = self._no_ground()\n        if no is None:', '        no = None\n        if no is None:'),
 ("ordered to heave to while she does", P, 'if p.manoeuvre in turning or any(t in w for w in p.work_in_hand for t in turning):\n            return True', 'pass'),
 ("a prize lies in any road", P, 'if leg.kind == "road" and self._ground_at(leg.position, figures):', 'if leg.kind == "road":'),
 ("awake, her cable is not given", P, 'planner.no_farther_than_the_road(self.legs, figures)', 'planner.no_farther_than_the_road(self.legs)'),
 ("asleep, her cable is not given", B, 'no_farther_than_the_road(legs, self._berth_figures())', 'no_farther_than_the_road(legs)'),
]
for n, (name, f, a, b) in enumerate(MUT):
    assert src[f].count(a) == 1, (name, src[f].count(a))
if len(sys.argv) > 1 and sys.argv[1] == "check": sys.exit(print(len(MUT), "ready"))
only = [int(x) for x in sys.argv[1:]]
for n, (name, f, a, b) in enumerate(MUT):
    if only and n not in only: continue
    for g in (P, B):
        t = f"{M}/{g}"; os.path.exists(t) and os.unlink(t)
        open(t, "w").write(src[g].replace(a, b) if g == f else src[g])
    r = subprocess.run([f"{S}/venv311/bin/python", "-m", "pytest", "-q", "-n", "2", "tests/test_road_too_deep.py", "tests/test_prize_home.py", "-k", "374"], cwd=M, capture_output=True, text=True)
    bad = [l.split("::")[-1][:90] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print(n, name, "| exit", r.returncode, "|", bad, flush=True)
