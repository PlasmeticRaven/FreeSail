# ruff: noqa
"""656: saves with the player's person and a model's station in the launch or aboard, opened by each road: is every station handed back,
can a door's stand-in go on, and is the log the play's."""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
from freesail.agents.agent import officer, lookout
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import boats as B
from tests.test_boat_command import Bid
from tests.test_crews import hove_to_world
import freesail.agents.harness as HM
D = Path(tempfile.mkdtemp())
def L(v): return json.loads(json.dumps({k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}))
def st(v): return [(str(hull.id), k, h.agent.state, h.agent.samples, "driven" if h.driven else "free") for hull in v.hulls.values() for k, h in hull.agents.items()]
LAUNCH = ("go to the boat", "out oars", "give way", "steer north")
for what in ("he in the launch, the officer aboard", "the officer in the launch, he aboard", "both in the launch", "the officer waked by the bell in the launch"):
    w = hove_to_world(); s = Bid(w, w.first_hull, officer); k = Bid(w, w.first_hull, lookout); w.run(60); print("#####", what)
    try:
        if what.startswith("he"): [print("   ", x, "->", w.submit(x).text[:90]) for x in LAUNCH]
        else:
            for x in (LAUNCH[:1] if what.startswith("both") else LAUNCH): print("    officer:", x, "->", s.order(x)[:140])
        if what.startswith("both"): [print("    he:", x, "->", w.submit(x).text[:140]) for x in LAUNCH]
        if "bell" in what:
            s.h.model = s.h.model; old = s.act; seen = []
            def act(l, t):
                if not seen: seen.append(w.clock.tick); return reply("", call("stand_by", until="an hour") if False else call("stand_by", until="five bells"))
                seen.append(w.clock.tick); return reply("", call("stand_by", until="an urgent event"))
            s.h._model = None
            for n, m in vars(s.h).items():
                if isinstance(m, Fake): m.script = [act]
            w.run(1900); print("    his turns at", seen, [(e.tick, e.text) for e in w.first_hull.log if e.kind == "clock.bell"])
    except AssertionError as e: print("    not given:", str(e)[:200])
    w.run(240); print("    play:", st(w), "| followed", w.own.id)
    p = D / "g.json"; replay.save_to_file(w, p)
    for r in ("checkpoint", "another build's", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try:
            if r == "checkpoint": v = replay.load_report(p, ship_factory)[0]
            elif r.startswith("an"): x = json.loads(p.read_text()); o = {"name": "m8a", "rules": "0" * 16}; x["build"], x["builds"] = o, [o]; (D / "o.json").write_text(json.dumps(x)); v, q = replay.load_report(D / "o.json", ship_factory); r += " (" + str(q.road) + ")"
            else: v = replay.replay(replay.load_file(p), ship_factory, road=r)
        except Exception as e: print("     ", r, "RAISED", type(e).__name__, str(e)[:200]); continue
        a, b = L(v), L(w); print("     ", r, "logs", a == b, "" if a == b else {k: next(((x, y) for x, y in zip(a.get(k, []), b[k]) if x != y), (len(a.get(k, [])), len(b[k]))) for k in b if a.get(k) != b[k]}, "| stations", "as played" if st(v) == st(w) else st(v), flush=True)
        try: v.run(120); print("        two minutes on:", v.clock.tick)
        except Exception as e: print("        run on RAISED", type(e).__name__, str(e)[:200])
