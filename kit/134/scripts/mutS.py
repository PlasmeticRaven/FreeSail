"""Breakages of S1 (the wait for a cast let be) and S2 (close off a port), one at a time."""
import subprocess, pathlib
S = pathlib.Path("/tmp/claude-0/s/216819874483/scratchpad"); M = S/"mutG"
R, D, H, Q = "freesail/evolutions/runner.py", "freesail/api/readings.py", "freesail/agents/harness.py", "freesail/world/squadrons.py"
src = {f: (S/"anc2"/f).read_text() for f in (R, D, H, Q)}
AF = ("tests/test_anchor_first.py", "wait or let_be or belayed or brings")
PH = ("tests/test_prize_home.py", "gone_in or only_a_prize or told_again or passes_a_port")
MUTS = {
 "S1 the line routine": (AF, [(R, '            "notable",\n            "work.belayed",\n            f"Belayed {_and(doing)}: the hands are wanted', '            "routine",\n            "work.belayed",\n            f"Belayed {_and(doing)}: the hands are wanted')]),
 "S1 the line does not say it is the anchor's": (AF, [(R, '{"belayed": belayed, "for": "the anchor"}', '{"belayed": belayed}')]),
 "S1 no wait is ended": (AF, [(H, "            if woke is None:\n                gone = self._let_be_in(", "            if False:\n                gone = self._let_be_in(")]),
 "S1 in flight, an event is not looked for": (AF, [(H, "                due = self._let_be_in_flight(part, None, lines)", "                due = None")]),
 "S1 in flight, a condition is not looked for": (AF, [(H, "                    due = self._let_be_in_flight(part, cond, lines)", "                    due = None")]),
 "S1 a condition's rows forgotten": (AF, [(H, 'waited = (*((sb.event,) if sb.event else ()), *(getattr(cond, "rows", ()) or ()))', "waited = (sb.event,) if sb.event else ()")]),
 "S1 the deep-sea lead forgotten": (AF, [(D, '    "heave_deep_sea_lead": ("a sounding", "depth", "ground"),\n', "")]),
 "S1 the lunar forgotten": (AF, [(D, '    "take_lunar": ("a lunar", "longitude_by_lunar", "chronometer_error_by_lunar"),\n', "")]),
 "S1 any cast ends any wait": (AF, [(D, "return any(thing in CAST_BRINGS.get(cast, ()) for cast in casts for thing in waited)", "return bool(casts)")]),
 "S1 a cast belayed by order counted": (AF, [(D, 'if kind != "work.belayed" or data.get("for") != "the anchor":', 'if kind != "work.belayed":')]),
 "S2 gone in wherever he is in the two miles": (PH, [(Q, "    if port.nearest_spot(pos)[1] <= IN_THE_ROAD_NM:\n", "    if True:\n")]),
 "S2 the half mile forgotten": (PH, [(Q, "IN_THE_ROAD_NM = 0.5", "IN_THE_ROAD_NM = 0.0")]),
 "S2 between the road and the berth forgotten": (PH, [(Q, "    return bearing_and_distance(pos, berth)[1] <= road_off", "    return False and road_off")]),
 "S2 the player told gone in": (PH, [(Q, 'being = where.replace("is ", "being ", 1) if where.startswith(CLOSE_OFF) else GONE_IN', "being = GONE_IN")]),
 "S2 one mark for both": (PH, [(Q, 'what = "off" if gone.startswith(CLOSE_OFF) else "gone"', 'what = "gone"')]),
 "S2 told close off as he comes out": (PH, [(Q, 'if told["gone"] not in self.made and told[what] not in self.made:', "if told[what] not in self.made:")]),
 "S2 close off never told again": (PH, [(Q, '            self.made.pop(told["off"], None)\n', "")]),
 "S2 the mark kept when she is held no longer": (PH, [(Q, "        for what in TOLD_HER:\n            self.made.pop(", '        for what in ("land", "gone"):\n            self.made.pop(')]),
}
for name, (_, cuts) in MUTS.items():
    for f, a, b in cuts: assert src[f].count(a) == 1, (name, src[f].count(a))
for name, ((t, k), cuts) in MUTS.items():
    new = dict(src)
    for f, a, b in cuts: new[f] = new[f].replace(a, b)
    for f in new: (M/f).write_text(new[f])
    r = subprocess.run([str(S/"venv311/bin/python"), "-m", "pytest", "-q", "-n", "2", "-p", "no:cacheprovider", "--maxfail=3", t, "-k", k], cwd=M, capture_output=True, text=True)
    bad = [l.split("::")[1].split("@")[0][5:].split(" - ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("CAUGHT" if bad else "NOT CAUGHT", "|", name, "|", len(bad), bad, "" if bad or "100%" in r.stdout else r.stdout[-300:], flush=True)
for f in src: (M/f).write_text(src[f])
print("done", flush=True)
