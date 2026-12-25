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
 "nobody let go": (CALL, "            if False:\n"),
 "only a commander struck from the sea already": (RULE, "        return boss is None\n"),
 "only a commander seen to be done": (RULE, '        return bool(getattr(boss, "done", False))\n'),
 "a commander at sea counted gone": (RULE, "        return True\n"),
 "the first alone let go": ("        for m in self.others():\n" + GO, "        for m in self.others()[:1]:\n" + GO),
 "the commander left first, as a set dissolved is": ("        for m in self.others():\n" + GO, "        for m in list(self.members):\n" + GO),
 "the set left on the sea": (OFF, ""),
 "no line of it": (GO, GO.split("\n")[0] + "\n"),
 "no reason given": ('self.leave(world, m, "the ship that led it is gone")', "self.leave(world, m)"),
 "struck from the set and no more": (GO, "            self.members.remove(m)\n" + GO.split("\n")[1] + "\n"),
}
for name, (a, b) in MUTS.items():
    assert src.count(a) == 1, (name, src.count(a))
for t in ("tests/test_company_left_asleep.py", "tests/conftest.py"):
    shutil.copy(S/"c395"/t, M/t)
for name, (a, b) in MUTS.items():
    (M/F).write_text(src.replace(a, b))
    r = subprocess.run(["nice", "-n", "5", str(S/"venv311/bin/python"), "-m", "pytest", "-q", "--slow", "-n", "2", "-p", "no:cacheprovider", "tests/test_company_left_asleep.py", "-k", "404"], cwd=M, capture_output=True, text=True)
    bad = [l.split("::")[1].split("@")[0][15:110] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("CAUGHT" if bad else "NOT CAUGHT", "|", name, "|", bad, "" if bad or "passed" in r.stdout or "100%" in r.stdout else r.stdout[-300:], flush=True)
(M/F).write_text(src); print("done", flush=True)
