"""Break each part of the once-only rule in turn on a copy, and run the fast tests of it."""
import os, pathlib, shutil, subprocess, sys
S = pathlib.Path("/scratch"); M = S/"mutp"
CAP, BR = "freesail/world/captains.py", "freesail/world/brains.py"
MUTS = {
 "the marks never carried": (BR, "self._marks_he_had = tuple(captain.legs[captain.leg_i :])", "self._marks_he_had = ()"),
 "the marks kept for every plan": (BR, "        del self._marks_he_had\n", ""),
 "all his marks, not those before him": (BR, "tuple(captain.legs[captain.leg_i :])", "tuple(captain.legs)"),
 "coming into company strikes nothing": (CAP, '        if state == "in company":\n            self._strike_his_marks()\n        lines', "        lines"),
 "coming into company asleep strikes nothing": (CAP, '        self.state = "in company"\n        self._strike_his_marks()\n', '        self.state = "in company"\n'),
 "asleep, the parting strikes nothing": (CAP, 'if out_of_his_hands or not getattr(crew, "awake", True):', "if out_of_his_hands:"),
 "out of his hands, the parting strikes nothing": (CAP, 'if out_of_his_hands or not getattr(crew, "awake", True):', 'if not getattr(crew, "awake", True):'),
 "the parting strikes in every state": (CAP, 'if out_of_his_hands or not getattr(crew, "awake", True):', "if True:"),
 "in company, the parting strikes nothing": (CAP, "            self.state = None\n            self._strike_his_marks()\n        getattr", "            self.state = None\n        getattr"),
 "striking keeps the marks": (CAP, "set takes her where it goes): his next plan is laid from where she is then.\"\"\"\n        self.legs, self.leg_i, self.leg_shaped_tick = [], 0, None", "set takes her where it goes): his next plan is laid from where she is then.\"\"\""),
}
for name, (f, a, b) in MUTS.items():
    src = (S/"prz2"/f).read_text(); assert src.count(a) == 1, (name, src.count(a))
    (M/f).write_text(src.replace(a, b))
    r = subprocess.run([str(S/"venv311/bin/python"), "-m", "pytest", "-q", "-n", "0", "-p", "no:cacheprovider", "tests/test_prize_home.py", "-m", "not slow", "-k", "asleep or old_marks or joined_again"], cwd=M, capture_output=True, text=True)
    bad = [l.split("::")[1].split("@")[0][15:75] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("CAUGHT" if bad else "NOT CAUGHT", "|", name, "|", bad, flush=True)
    (M/f).write_text(src)
