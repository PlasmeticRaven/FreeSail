# ruff: noqa
"""Each save that doors.py put by, and the file the game wrote itself as she was taken, opened by
each of the three roads: the play's own logs, state and seats, or what differs. argv: its out dir."""
import json
import os
import sys
import traceback
from pathlib import Path

sys.path.insert(0, os.getcwd())
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from tests.test_replies_placed import lines  # noqa: E402

if len(sys.argv) > 2:
    import rising  # noqa: F401
out = Path(sys.argv[1])
facts = json.loads((out / "kept" / "facts.json").read_text())


def j(x):
    return json.loads(json.dumps(x, default=str))


def differ(a, b):
    a, b = j(a), j(b)
    if a == b:
        return "same"
    if isinstance(a, list):
        k = next((i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y), min(len(a), len(b)))
        return f"PARTS at {k} of {len(a)}/{len(b)}: {a[k:k + 1]} | {b[k:k + 1]}"[:500]
    return f"PARTS in {[k for k in a if a[k] != b.get(k)]}"[:400]


files = [(n, out / "kept" / f"{n}.json") for n in facts]
files += [("the game's own file", p) for p in sorted((out / "saves").glob("*.json"))]
for name, p in files:
    f = facts.get(name) or facts["taken"]
    after = {}
    for road in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try:
            if road == "checkpoint":
                w, rep = replay.load_report(p, ship_factory)
                how = rep.how
            else:
                w, how = replay.replay(replay.load_file(p), ship_factory, road=road), road
        except Exception as e:
            print(name, road, "ERROR", type(e).__name__, str(e)[:300], traceback.format_exc()[-500:])
            continue
        r = next(h for h in w.hulls.values() if getattr(h.ship, "name", "") == "Renard")
        print(f"## {name} ({p.name}) {road} -> {how}: tick {w.clock.tick}/{f['tick']}")
        print("   ours", differ(f["ours"], lines(w)), "| hers", differ(f["hers"], lines(r)))
        print("   state", differ(f["state"], w.state()), "| hers", differ(f["her_state"], r.state()))
        print("   seats", [(k, h.model_name, h.agent.state, h.visiting) for k, h in r.agents.items()],
              "| ours", list(w.agents), flush=True)
        v = r.vessel
        w.run(900)
        after[road] = (lines(w), lines(r), j(w.state()), v.nation, r.people.captain.name)
        print("   15 min on:", v.nation, r.people.captain.name, [(k, h.agent.state) for k, h in r.agents.items()])
    ks = list(after)
    for k in ks[1:]:
        print("   ", ks[0], "and", k, "15 min on:", "same" if after[k] == after[ks[0]] else
              [differ(x, y) for x, y in zip(after[ks[0]][:3], after[k][:3], strict=True)])
