import subprocess, pathlib
S = pathlib.Path("/tmp/claude-0/s/216819874483/scratchpad"); M = S/"mutG"
B, C = "freesail/world/brains.py", "freesail/world/captains.py"
src = {f: (S/"anc2"/f).read_text() for f in (B, C)}
LAND = 'if his and not land_crossing(self.world, here, [("to", his[0].position)]):'
HAND = "self._marks_he_had = captain.marks_he_steers_by()"
OLD = "self._marks_he_had = tuple(captain.legs[captain.leg_i :])"
ASK = 'if not self.commands or self.state not in ("on passage", "beating"):'
GIVE = "return tuple(self.legs[self.leg_i :])"
MUTS = {
 "as 96c23cc1: his marks whoever has her, the land not asked": [(B, HAND, OLD), (B, LAND, "if his:")],
 "his marks whoever has her, the land asked": [(B, HAND, OLD)],
 "his state alone asked": [(C, ASK, 'if self.state not in ("on passage", "beating"):')],
 "whose hand alone asked": [(C, ASK, "if not self.commands:")],
 "the least mend, no marks where he has no state, the land not asked": [(C, ASK, "if self.state is None:"), (B, LAND, "if his:")],
 "beating gives none": [(C, ASK, 'if not self.commands or self.state != "on passage":')],
 "on passage gives none": [(C, ASK, 'if not self.commands or self.state != "beating":')],
 "the land not asked": [(B, LAND, "if his:")],
 "the land asked the wrong way about": [(B, LAND, LAND.replace("not land", "land"))],
 "the marks he has passed given too": [(C, GIVE, "return tuple(self.legs)")],
}
for name, cuts in MUTS.items():
    for f, a, b in cuts: assert src[f].count(a) == 1, (name, src[f].count(a))
for name, cuts in MUTS.items():
    new = dict(src)
    for f, a, b in cuts: new[f] = new[f].replace(a, b)
    for f in new: (M/f).write_text(new[f])
    r = subprocess.run([str(S/"venv311/bin/python"), "-m", "pytest", "-q", "-n", "2", "-p", "no:cacheprovider", "--maxfail=4", "tests/test_prize_home.py", "-k", "steering_by_his_marks"], cwd=M, capture_output=True, text=True)
    bad = [l.split("::")[1].split("@")[0][15:].split(" - ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("CAUGHT" if bad else "NOT CAUGHT", "|", name, "|", len(bad), bad, "" if bad or "100%" in r.stdout else r.stdout[-300:], flush=True)
for f in src: (M/f).write_text(src[f])
print("done", flush=True)
