# ruff: noqa
"""A second that breaks: the very one of possession, one after it, and one in which the taken model's
leaving is said; where each seat is then, the stopped game's save by each road. argv: none"""
import json, os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents.harness import leavings_on, seating
from freesail.agents.agent import OPT_OUT_TOKEN
from freesail.agents.model import Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.core.world import World
from tests.test_clock_fault import SAID, Broken, tick_breaks
from tests.test_replies_placed import strike_scene
whole = World._second
def show(r): return [(k, h.model_name[:22], h.agent.state, h.station.name, getattr(h, "_kept_as", None), [a.how for a in leavings_on(h)]) for k, h in r.agents.items()]
for name, ticks, leaves in (("the second of possession", 1919, False), ("the second after", 1920, False), ("ten seconds after", 1930, False), ("its leaving said in it", 1930, True), ("its leaving said before it", 1930, None)):
    w, r, _ = strike_scene(ticks); before = show(r); hers = next(iter(r.agents.values()))
    if leaves is None: hers.heard_after_release(Reply(text=OPT_OUT_TOKEN), hers.model_name); before = show(r)
    def breaks(self):
        whole(self)
        if leaves: hers.heard_after_release(Reply(text=OPT_OUT_TOKEN), hers.model_name)
        raise Broken(SAID)
    World._second = breaks
    try: tick_breaks(w)
    except Exception as e: print(name, "tick_breaks:", type(e).__name__, str(e)[:150])
    World._second = whole
    now = show(r); print("##", name, w.clock.tick, "| seats as before:", now == before, "\n   ", now, "ours", list(w.agents), "| seated", r.captain.seated, "| fault tail", w.fault.trace.strip().splitlines()[-1][:120])
    d = json.loads(json.dumps(w.save())); log = [(e.tick, e.kind, e.text) for e in r.log]
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try:
            v = replay.replay(json.loads(json.dumps(d)), ship_factory, road=road); x = v.hulls[r.id]; l2 = [(e.tick, e.kind, e.text) for e in x.log]
            print("   ", road, "log", l2 == log, [a for a in log if a not in l2][:2], [a for a in l2 if a not in log][:2], "seats", show(x) == now, "asked again", seating(v, "lookout", hers.model_name).ask_again == seating(w, "lookout", hers.model_name).ask_again, flush=True)
            v.run(5)
        except Exception as e: print("   ", road, "RAISED", type(e).__name__, str(e)[:200])
