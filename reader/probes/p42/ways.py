"""V41: a ship we take, her old captain confined in her cabin and his model silent, answering, paused, resumed, let go, seated again; and an
officer of ours a model's as her prize master, paused and resumed. Marks in play, as opened, what is said, and an hour beside the game never saved."""
import sys, tempfile, traceback; sys.path[:0] = ["tests", "."]
from pathlib import Path
from freesail.agents.agent import CAPTAIN
from freesail.agents.fake import Fake, call, reply
from freesail.agents import Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import prizes
from tests.test_between_hulls import _brig_alongside
from tests.test_ship_lost_in_the_replay import _held_by
B = reply("", call("stand_by", until="eight bells")); D = Path(tempfile.mkdtemp())
m = lambda g: (lambda c: (c.seated, c.stand_in, c.station_paused))(g.vessels.find("X").crew.captain)
def again(h): h.door_act("stand_down", "to rest", "its own word"); h.reseat(Fake([B], loop=True), identity="another", door="runner"); h.save_fn = lambda *_: None
WAYS = {"answers": lambda h: None, "silent": lambda h: None, "paused": lambda h: h.pause("a test"), "paused and resumed": lambda h: (h.pause("a test"), h.resume()), "let go": lambda h: h.door_act("stand_down", "to rest", "its own word"), "seated again": again}
for ours in ("rules'", "model's"):
    for how, act in WAYS.items():
        try:
            w, v, x = _brig_alongside(); h = _held_by(x, CAPTAIN, "her old captain"); h.model = Fake([B], loop=True) if how != "silent" else h.model
            w.world_order("person: Mr Ward comes aboard as officer of the watch"); o = None
            if ours == "model's": o = _held_by(w, "officer of the watch", "our officer"); o.model = Fake([B], loop=True)
            w.run(60); v.struck = True; prizes.possess(w, w.vessels.own, v, by="us", master=w.stations.holder("officer of the watch")); w.run(60)
            act(h if ours == "rules'" or how in ("answers", "silent", "seated again", "let go") else h); w.run(60); a = m(w); w.run(3600); b = m(w)
            replay.save_to_file(w, D / "a.json"); g, r = replay.load_report(D / "a.json", ship_factory); c = m(g); said = [s[:200] for s in r.words if "captain's station" in s]
            print(f"{ours:8} {how:20} play a minute on {a} an hour on {b} | opened {c} {'AS IN PLAY' if b == c else 'MOVED'} | says {said} | holder {x.stations.holder(CAPTAIN).name}", flush=True)
        except Exception as e: print(ours, how, "ERROR", type(e).__name__, str(e)[:200], flush=True)
