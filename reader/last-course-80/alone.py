# ruff: noqa
"""Plymouth Sound, wind NNE, both ships: `shape a course for Falmouth` alone, with no order before it;
and the Black Rock: Falmouth, wind NNW, six minutes after she is aweigh, for Ushant."""
from datetime import datetime

from play import give, scene, show
from tests.test_ports import THE_SOUND, at_anchor_in

for ship in ("frigate-36", "merchant-brig"):
    w = at_anchor_in(THE_SOUND, ship=f"data/ships/{ship}.yaml", heading=0.0, wind=22.5,
                     start=datetime(1805, 6, 14, 10, 0))
    w.submit("get under way")
    while w.at_anchor:
        w.run(10)
    w.run(240)
    show(f"Sound {ship} Falmouth alone", give(w, [("shape a course for Falmouth", 0)]))
r = give(scene("road", "frigate-36", 337.5, aweigh=360), [("shape a course for Ushant", 0)])
show("the Black Rock", r)
