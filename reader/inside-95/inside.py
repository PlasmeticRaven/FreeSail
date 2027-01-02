# ruff: noqa
"""669: a station in the game's own process (answering inside the World's second) on a hull that is not followed: what it says, orders, or both,
in one second, by each road. argv: scenes.. ; on the tip and on the trunk."""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call, reply
from freesail.agents.agent import captain, officer, lookout
from freesail.agents.harness import harnesses_of
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_between_hulls import _brig_alongside
d = Path(tempfile.mkdtemp())
def L(v): return {k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}
def roads(w, what):
    p = d / "g.json"; replay.save_to_file(w, p); y = L(w); acts = w.save()["station_acts"]; print("   ", what, w.clock.tick, "acts", len(acts), "with the word", sum("in_second" in a for a in acts))
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        v = replay.load(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r); x = L(v); bad = {}
        for k in y:
            if x.get(k) != y[k]: i = next((i for i, (a, b) in enumerate(zip(x.get(k, []), y[k])) if a != b), -1); bad[k] = (sum(a != b for a, b in zip(x.get(k, []), y[k])), "of", len(y[k]), "play", y[k][i][:2] + (y[k][i][2][:70],), "here", x[k][i][:2] + (x[k][i][2][:70],), "same lines" if sorted(x[k]) == sorted(y[k]) else "OTHER LINES")
        print("      ", r, "as played" if not bad else bad, "| state", v.state() == w.state(), "| record of acts", v.save()["station_acts"] == acts if r == replay.BY_ACTS else "-", flush=True)
def once(script):
    n = [0]
    def act(last, turns):
        if "tool_results" in (last or {}): return Reply()  # its turn is over when it has its answers
        n[0] += 1; return script[(n[0] - 1) % len(script)]
    return act
def fake(hull, make, name, script, every=60): h = Harness(hull, make(SamplingPolicy.in_lockstep(every, "urgent", "urgent"), world=hull), Fake([once(script)], loop=True), save=lambda *_: None); h.model_name, h.door = name, "runner"; h.start(); return h
SAY = call("journal", note="We lie by."); TELL = call("submit_order", text="say to the captain All is well"); ORD = [call("submit_order", text=t) for t in ("set the jib", "furl the jib")]; ASK = call("submit_order", text="the time")
SCRIPTS = {"note": [reply("", SAY)], "speaks": [reply("All is well aboard.", SAY)], "order": [reply("", o) for o in ORD], "speaks then orders": [reply("Hands to the jib.", SAY, o) for o in ORD], "orders then speaks": [reply("", o, SAY) for o in ORD], "stands by": [reply("", call("stand_by", until="a notable event"))]}
for where in ("X", "launch"):
    for k, s in SCRIPTS.items():
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        w, v, x = _brig_alongside(); hull = x if where == "X" else w.first_hull; h = fake(hull, captain if where == "X" else officer, "a-made-up-model", s); w.run(60)
        if where == "launch":
            for t in ("go to the boat", "out oars"): w.submit(t)
        w.run(600)
        if where == "launch": w.submit("come aboard"); w.run(240)
        print("##", f"the X's captain" if where == "X" else "our officer, the captain in the launch and back", "|", k, "| samples", h.agent.samples); roads(w, "")
