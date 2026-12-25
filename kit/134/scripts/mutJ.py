"""Breakages of the joining line (the local reader's should on 96c23cc1)."""
import subprocess, pathlib
S = pathlib.Path("/tmp/claude-0/s/216819874483/scratchpad"); M = S/"mutG"; C = "freesail/world/captains.py"
src = (S/"anc2"/C).read_text()
L = 'if not land_crossing(self.world, start, [("to", mark.position)]):'
E = "elif barred and self.clear(start, mark.position, 0.0, 0.0):"
MUTS = {"the land not asked": (L, "if True:"), "no second look": (E, "elif False:"), "the second look for all": (E, "elif self.clear(start, mark.position, 0.0, 0.0):"),
 "the second look asks nothing": (E, "elif barred:"), "a mark farther than the one before it": ("            if off >= bearing_and_distance(before.position, mark.position)[1]:\n                continue\n", "")}
for name, (a, b) in MUTS.items(): assert src.count(a) == 1, name
for name, (a, b) in MUTS.items():
    (M/C).write_text(src.replace(a, b))
    r = subprocess.run([str(S/"venv311/bin/python"), "-m", "pytest", "-q", "-n", "2", "-p", "no:cacheprovider", "--maxfail=3", "tests/test_prize_home.py", "-k", "across_the_land or joined_where"], cwd=M, capture_output=True, text=True)
    bad = [l.split("::")[1].split("@")[0][5:].split(" - ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("CAUGHT" if bad else "NOT CAUGHT", "|", name, "|", len(bad), bad, "" if bad or "100%" in r.stdout else r.stdout[-300:], flush=True)
(M/C).write_text(src); print("done", flush=True)
