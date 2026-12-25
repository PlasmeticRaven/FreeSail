"""Break each part of the once-only rule in turn on a copy, and run the fast tests of it."""
import os, pathlib, shutil, subprocess, sys
S = pathlib.Path("/scratch"); M = S/"mutp"
CAP, BR, PZ = "freesail/world/captains.py", "freesail/world/brains.py", "freesail/world/prizes.py"
MUTS = {
 "coming into company asleep strikes nothing": (CAP, '        self.state = "in company"\n        self._strike_his_marks()\n', '        self.state = "in company"\n'),
 "in company, the parting strikes nothing": (CAP, "            self.state = None\n            self._strike_his_marks()\n        getattr", "            self.state = None\n        getattr"),
 "striking keeps the marks": (CAP, "set takes her where it goes): his next plan is laid from where she is then.\"\"\"\n        self.legs, self.leg_i, self.leg_shaped_tick = [], 0, None", "set takes her where it goes): his next plan is laid from where she is then.\"\"\""),
 "a day gone by never set again": (PZ, "tick < int(due)\n        or any(", "True\n        or any("),
 "the day set again though its job is in hand": (PZ, "tick < int(due)\n        or any(", "tick < int(due)\n        or False and any("),
 "the day set again before it is past": (PZ, "tick < int(due)\n        or any(", "any("),
 "a salvage is not waited for": (BR, "(is_prize(self.vessel) or salvage)", "is_prize(self.vessel)"),
 "a salvage waits where no court sits": (BR, ' and not rec.get("no_court_said")', ""),
 "the reserved fourth is not waited for": (BR, ' or rec.get("reserved_due") is not None', ""),
 "retaken, the word kept": (PZ, '        cap._business.pop("from_company", None)\n', ""),
}
for name, (f, a, b) in MUTS.items():
    src = (S/"prz2"/f).read_text(); assert src.count(a) == 1, (name, src.count(a))
    (M/f).write_text(src.replace(a, b))
    r = subprocess.run([str(S/"venv311/bin/python"), "-m", "pytest", "-q", "-n", "0", "-p", "no:cacheprovider", "tests/test_prize_home.py", "-m", "not slow", "-k", "asleep or old_marks or joined_again or 372 or no_more"], cwd=M, capture_output=True, text=True)
    bad = [l.split("::")[1].split("@")[0][15:75] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("CAUGHT" if bad else "NOT CAUGHT", "|", name, "|", bad, flush=True)
    (M/f).write_text(src)
