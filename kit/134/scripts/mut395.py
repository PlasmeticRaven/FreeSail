import subprocess, pathlib
S = pathlib.Path("/scratch"); M = S/"mut395"; F = "freesail/world/squadrons.py"
src = (S/"c395"/F).read_text()
MUTS = {
 "nothing laid when she leaves her set": ("            _lay_her_own_way(world, body)\n            record", "            record"),
 "nothing laid when the leg is found stale (she commands)": ("        _drop_station_leg(vessel)\n        _lay_her_own_way(world, vessel)\n", "        _drop_station_leg(vessel)\n"),
 "her brain left in company": ("            brain.state = None  # judged afresh at her next minute\n", "            pass\n"),
 "the goal of a ship with no brain not laid": ("    elif body.goal:\n", "    elif False:\n"),
 "neither, and nothing laid": ("    if not body.plan:\n        body.plan = [(\"lie_to\", math.inf)]\n", ""),
 "every ship lies to": ("    if brain is not None:\n        if brain.state == IN_COMPANY:", "    if False:\n        if brain.state == IN_COMPANY:"),
 "a ship awake given a far plan": ("    if getattr(getattr(body, \"crew\", None), \"awake\", False):\n        return\n    brain = body.brain", "    brain = body.brain"),
 "a plan she has is laid over": ("if body.done or body.plan or body.station_held()", "if body.done or body.station_held()"),
 "one whose captain's station is held given a plan": ("or body.plan or body.station_held() or", "or body.plan or"),
 "a ship done with the sea given a plan": ("if body.done or body.plan", "if body.plan"),
}
for name, (a, b) in MUTS.items():
    assert src.count(a) == 1, (name, src.count(a))
for name, (a, b) in MUTS.items():
    (M/F).write_text(src.replace(a, b))
    r = subprocess.run(["nice", "-n", "5", str(S/"venv311/bin/python"), "-m", "pytest", "-q", "-n", "2", "-p", "no:cacheprovider", "tests/test_company_left_asleep.py", "tests/test_prize_home.py", "-k", "395 or not_lost_from_the_sea"], cwd=M, capture_output=True, text=True)
    bad = [l.split("::")[1].split("@")[0][15:90] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    print("CAUGHT" if bad else "NOT CAUGHT", "|", name, "|", bad, "" if bad or "passed" in r.stdout or "100%" in r.stdout else r.stdout[-300:], flush=True)
(M/F).write_text(src); print("done", flush=True)
