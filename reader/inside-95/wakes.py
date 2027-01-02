# ruff: noqa
"""669's own second: the captain comes back aboard from the launch, and the station that wakes in it answers INSIDE that second (a stand-in in the
game's own process). What it does as it wakes: nothing more, a note, an order, or a note and an order; an officer, or a lookout beside him.
argv: out dir, seconds away.."""
import contextlib, io, json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", str(Path(__file__).resolve().parents[1] / "away-84")]
from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call, reply
from freesail.agents.agent import officer, lookout
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
BY = call("stand_by", until="a notable event"); SAY = call("journal", note="He is aboard again."); ORD = call("submit_order", text="set the jib"); LOOK = call("submit_order", text="where is the captain")
DOES = {"stands by": (BY,), "a note": (SAY, BY), "an order": (ORD, BY), "a note, then an order": (SAY, ORD, BY), "an order, then a note": (ORD, SAY, BY), "a question of the ship": (LOOK, BY)}
LAUNCH = ("go to the boat", "out oars", "give way")
def L(v): return [(e.tick, e.kind, e.text) for e in v.log]
for away in map(int, sys.argv[2:]):
    for what, calls in DOES.items():
        w = make_scenario_world(sf := load_scenario("data/scenarios/lesson-falmouth.yaml")); begin(w, sf); w.run(600); w.submit("heave to"); w.run(600 + int(os.environ.get("PRE", 0))); ship = w.own; back = [False]
        def act(last, turns):
            if "tool_results" in (last or {}): return Reply()
            return reply("", *(calls if back[0] else (BY,)))
        h = Harness(ship, officer(SamplingPolicy.in_lockstep(10 ** 6, "notable"), world=ship), Fake([act], loop=True), save=lambda *_: None); h.model_name, h.door = "a-made-up-model", "runner"; h.start(); w.run(120)
        for t in LAUNCH: w.submit(t)
        w.run(away); w.submit("come alongside"); back[0] = True
        while w.own is not ship and w.clock.tick < 6000: w.tick()
        at = w.clock.tick
        if 'scan' in sys.argv[1]: print(away, at, at % 60); break
        n = [a for a in w.save()["station_acts"] if a["tick"] == at]; w.run(60); p = Path(tempfile.mkdtemp()) / "g.json"; replay.save_to_file(w, p); out = []
        for r in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
            v = replay.replay(replay.load_file(p), ship_factory, road=r); a, b = L(w), L(v); k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None); out.append(f"{r}: " + ("as played" if a == b else f"PARTS at {a[k][0]}: play {a[k][1]} / here {b[k][1]} ({sum(x != y for x, y in zip(a, b))} lines, {'the same lines' if sorted(a) == sorted(b) else 'OTHER LINES'}, state {'same' if v.state() == w.state() else 'OTHER'})"))
        print(f"{away} s away, aboard at {at}{' ON THE MINUTE' if at % 60 == 0 else ''} | as he wakes: {what} | his acts that second {[(next(k for k in a if k in ('line', 'state', 'note', 'order', 'call') ) if any(k in a for k in ('line', 'state', 'note', 'order', 'call')) else list(a)[3:5], a.get('in_second', '-')) for a in n]} | {' | '.join(out)}", flush=True)
