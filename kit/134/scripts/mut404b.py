import subprocess, pathlib, shutil
S = pathlib.Path("/tmp/claude-0/s/216819874483/scratchpad"); M = S/"mut404"; F = "freesail/world/squadrons.py"
src = (S/"c395"/F).read_text()
RULE = '        return boss is None or bool(getattr(boss, "done", False))\n'
CALL = "            if s.led_no_more(world):\n"
GO = """            self.leave(world, m, "the ship that led it is gone")
            lines.append(self._parted_line(world, m, f"has parted company with {self.name}"))
"""
OFF = "                self.sets = [other for other in self.sets if other is not s]\n"
MUTS = {
 "her far captain left in company when she is held": ("        brain.state, brain.planned = None, False\n", "        pass\n"),
 "a held ship given a plan": ("    if body.station_held():\n        return\n    if brain is not None:\n        brain._plan()\n", "    if brain is not None:\n        brain._plan()\n"),
}
for name, (a, b) in MUTS.items():
    assert src.count(a) == 1, (name, src.count(a))
for t in ("tests/test_company_left_asleep.py", "tests/conftest.py"):
    shutil.copy(S/"c395"/t, M/t)
for name, (a, b) in MUTS.items():
    (M/F).write_text(src.replace(a, b))
    r = subprocess.run(["nice", "-n", "5", str(S/"venv311/bin/python"), "-m", "pytest", "-q", "--slow", "-n", "2", "-p", "no:cacheprovider", "tests/test_company_left_asleep.py", "-k", "404 or a_ship_asleep_with"], cwd=M, capture_output=True, text=True)
    bad = [l.split("::")[1].split("@")[0][15:110] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("CAUGHT" if bad else "NOT CAUGHT", "|", name, "|", bad, "" if bad or "passed" in r.stdout or "100%" in r.stdout else r.stdout[-300:], flush=True)
(M/F).write_text(src); print("done", flush=True)
