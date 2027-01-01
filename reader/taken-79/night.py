# ruff: noqa
"""Eight hours on from the strike scene, our man answering: has the taken seat any act of its own in
the save after it was let go (each is given by the acts' road, and told her rules' captain)?"""
import os
import sys

sys.path.insert(0, os.getcwd())
from tests.test_replies_placed import Fake, answer, call, strike_scene  # noqa: E402

w, r, _ = strike_scene(1930)
idle = Fake([call("stand_by", until="a notable event")], loop=True)
while w.clock.tick < 1930 + 8 * 3600:
    w.tick()
    if w.clock.tick % 11 == 0 and r.agents["captain"].open_sample is not None:
        answer([(r.agents["captain"], idle)])
print(w.clock.tick, [(a["tick"], list(a)) for a in w.station_acts if "taken in the prize" in str(a.get("station"))])
print([(k, h.agent.state) for k, h in r.agents.items()], r.vessel.nation)
