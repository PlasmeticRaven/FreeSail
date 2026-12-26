"""V41: the ship taken, her old captain (a model's) confined; then retaken by her own people, he her captain again. Whose is she marked, a minute and an hour and a watch on."""
import sys; sys.path[:0] = ["tests", "."]
from freesail.agents.agent import CAPTAIN
from freesail.agents.fake import Fake, call, reply
from freesail.world import prizes
from tests.test_between_hulls import _brig_alongside
from tests.test_ship_lost_in_the_replay import _held_by
B = reply("", call("stand_by", until="eight bells"))
for how in ("answers", "silent", "paused", "paused and resumed"):
    w, v, x = _brig_alongside(); h = _held_by(x, CAPTAIN, "her old captain")
    if how != "silent": h.model = Fake([B], loop=True)
    m = lambda: (x.captain.seated, x.captain.stand_in, x.captain.station_paused)
    w.run(60); before = m(); v.struck = True; prizes.possess(w, w.vessels.own, v, by="us"); w.run(60)
    if how.startswith("paused"): h.pause("a test")
    if how.endswith("resumed"): h.resume()
    w.run(600); taken = m(); rec = prizes.retake(w, v, by="her own people", how="risen on the prize crew"); out = [m()]
    for t in (60, 3540, 3600, 10800): w.run(t); out.append(m())
    print(how, "| before", before, "| taken", taken, "| retaken, at once, a minute, 1 h, 2 h, 5 h:", out, "| holder", x.stations.holder(CAPTAIN).name, "his man", h.station.person, "deck", h.agent.deck, "standing by", h.agent.standing_by is not None, "released", h.agent.released, flush=True)
