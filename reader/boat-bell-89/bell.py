# ruff: noqa
"""657: a model's station in a boat and the bell. Scripted stand-ins; no model. argv: scene.."""
import json, os, sys, tempfile, time
from datetime import timedelta
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail import units
from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call, reply
from freesail.agents.agent import captain, number_words, officer
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import boats as B
from tests import test_hails as H
from tests.test_boat_command import nancy
D = Path(tempfile.mkdtemp()); CK = H._within_hail(H.CREWED, D / "crewed.ckpt"); ON = Harness.__dict__.get("_the_bell_in_a_boat") is not None
NEVER = 10 ** 6
def bells(w, n=4):
    at = w.clock.ship_time.replace(second=0, microsecond=0); out = []
    while len(out) < n:
        at += timedelta(minutes=1); b = units.bells_at(at)
        if b is not None: out.append((w.clock.tick + int((at - w.clock.ship_time).total_seconds()), "one bell" if b == 1 else f"{number_words(b)} bells"))
    return out
class S_:
    """A station that gives its orders, then stands by in the words it is bid, one at a turn; notes each turn's tick and why."""
    def __init__(s, w, hull, make, orders, waits, slow=None):
        s.w, s.orders, s.waits, s.turns, s.slow = w, list(orders), list(waits), [], slow
        def act(last, turns):
            if s.orders: return reply("", call("submit_order", text=s.orders.pop(0)))
            if s.slow and w.clock.tick < s.slow: return None
            s.turns.append((int(w.clock.tick), str((last or {}).get("reason", ""))[:150]))
            return reply("", call("stand_by", until=s.waits.pop(0) if s.waits else "an urgent event"))
        s.h = Harness(hull, make(SamplingPolicy.in_lockstep(EVERY, "urgent", "urgent"), world=hull), Fake([act], loop=True), save=lambda *_: None); s.h.model_name, s.h.door = "a-made-up-model", "runner"; s.h.start()
EVERY = 10
def scene(boat, waits, make=captain, slow=None, more=()):
    w = replay.read_checkpoint(CK)[1]; hull = nancy(w); bb = bells(w)
    f = lambda x: [bb[int(t[1:])][1] if t[0] == "#" else t for t in x]
    s = S_(w, hull, make, (["go to the boat", "out oars"] if boat else []) + list(more), f(waits), slow=bb[0][0] + slow if slow is not None else None)
    return w, s, bb
def L(v): return json.loads(json.dumps({k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}))
def st(v): return sorted((h.model_name, h.station.name, str(hull.id), h.agent.state, str(h.agent.stand_by and h.agent.stand_by.words), h.agent.samples, h.agent.released) for hull in v.hulls.values() for h in hull.agents.values())
def roads(w, what):
    p = D / "g.json"; replay.save_to_file(w, p)
    for r in ("checkpoint", "another build's", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try:
            if r == "checkpoint": v, q = replay.load_report(p, ship_factory)
            elif r.startswith("an"): x = json.loads(p.read_text()); o = {"name": "m8a", "rules": "0" * 16}; x["build"], x["builds"] = o, [o]; (D / "o.json").write_text(json.dumps(x)); v, q = replay.load_report(D / "o.json", ship_factory)
            else: v = replay.replay(replay.load_file(p), ship_factory, road=r)
        except Exception as e: print("     ", what, r, "RAISED", type(e).__name__, str(e)[:200]); continue
        a, b = L(v), L(w); d = {k: next(((x, y) for x, y in zip(a.get(k, []), b[k]) if x != y), (len(a.get(k, [])), len(b[k]))) for k in b if a.get(k) != b[k]}
        print("     ", what, r, "logs", not d, str(d)[:300] if d else "", "| stations", st(v) == st(w), "" if st(v) == st(w) else (st(v), st(w)), "| driven", [h.driven for x in v.hulls.values() for h in x.agents.values()], flush=True)
def show(w, s, bb): print("    bells at", bb, "| turns", s.turns, "| in", s.h.world.ship.name if hasattr(s.h.world, "ship") else None, s.h.agent.state, "| the boat's log has a bell:", any(e.kind == "clock.bell" for e in s.h.world.log) if B.is_boat(s.h.world) else "-", flush=True)
def EASE(h):
    import dataclasses; q = dataclasses.replace(h.station, policy=SamplingPolicy.in_lockstep(NEVER, "urgent", "urgent")); h.station = h.agent.station = q
A = sys.argv[1:]
for boat in (True, False):
    tag = "in the boat" if boat else "aboard"
    if "plain" in A:
        for make in (captain, officer):
            w, s, bb = scene(boat, ["#1", "an urgent event"], make); w.run(bb[2][0] - w.clock.tick + 60); print("##", make.__name__, tag, "until", bb[1][1]); show(w, s, bb)
    if "twice" in A: w, s, bb = scene(boat, ["#0", "#1", "a notable event", "#3"]); w.run(bb[3][0] - w.clock.tick + 60); print("## one after another,", tag); show(w, s, bb)
    if "slow" in A:
        for late in (-20, 30):
            w, s, bb = scene(boat, ["#0"], make=officer, slow=late); w.run(bb[0][0] - w.clock.tick - 40); EASE(s.h); w.run(bb[1][0] - w.clock.tick + 60); print(f"## {tag}: answered {late} s after the bell it says"); show(w, s, bb)
    if "bound" in A:
        w, s, bb = scene(boat, ["a sail", "an urgent event"]); w.run(bb[3][0] - w.clock.tick); n8 = None
        for _ in range(600):
            if any(e.kind == "clock.bell" and e.data["bells"] == 8 for e in w.first_hull.log): n8 = w.clock.tick; break
            w.run(60)
        w.run(120); print("## a wait for an event,", tag, "eight bells near", n8); show(w, s, bb)
    if "roads" in A:
        w, s, bb = scene(boat, ["#0", "#1", "an urgent event"]); w.run(bb[0][0] - w.clock.tick - 30); print("## saves,", tag); roads(w, "before the bell"); w.run(30); print("   tick", w.clock.tick, s.turns); roads(w, "on the bell"); w.run(40); roads(w, "after it"); w.run(bb[1][0] - w.clock.tick + 100); show(w, s, bb); roads(w, "after the second")
    if "cost" in A:
        w, s, bb = scene(boat, ["an urgent event"]); w.run(120); h = s.h; n = 200000
        if ON:
            t = time.perf_counter(); [h._the_bell_in_a_boat() for _ in range(n)]; x = (time.perf_counter() - t) / n * 1e6
        t = time.perf_counter(); w.run(600); print("##", tag, f"{x:.2f} microseconds a call;" if ON else "", f"a second of this game {(time.perf_counter() - t) / 600 * 1000:.2f} ms")
if "home" in A:
    w, s, bb = scene(True, ["#1", "an urgent event"], more=["come aboard"]); w.run(bb[2][0] - w.clock.tick + 60); print("## hoisted in, standing by"); show(w, s, bb); print("    ", [(e.tick, e.text[:90]) for e in nancy(w).log if e.kind in ("boat.hoisted_in", "clock.bell")])
if "lost" in A:
    w, s, bb = scene(True, ["#1", "an urgent event"]); w.run(200); boat = s.h.world; B._lost_with_her(w, boat, "swamped", "swamped in the sea", nancy(w)); w.run(bb[2][0] - w.clock.tick + 60); print("## swamped before the bell"); show(w, s, bb); print("    released", s.h.agent.released, s.h.agent.released_reason); roads(w, "lost")
if "sinks" in A:
    from freesail.world.water import WaterState
    w, s, bb = scene(True, ["#1", "an urgent event"]); w.run(200); n = nancy(w)
    with w.as_hull(n): n.water._founder(WaterState(), w.clock.tick)
    w.run(bb[2][0] - w.clock.tick + 60); print("## his ship sinks, he in her boat standing by"); show(w, s, bb); print("    released", s.h.agent.released, s.h.agent.released_reason); roads(w, "his ship sunk")
