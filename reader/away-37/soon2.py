# ruff: noqa
"""Her log from his first order to three hours after. python soon2.py <first;orders>"""
import sys
import tests.test_captain_away as A
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
w,x,h=A._his_ship_and_he_away(*sys.argv[1].split(";"))
w.scenario.crewed={"range_nm":200.0}
print("he is aboard at",w.clock.tick,"apart",round(bd(w.position,x.position)[1]/units.NAUTICAL_MILE,2)); w.run(int(3.2*3600))
for e in x.log:
    t=e.text.lower()
    if e.kind in("order.accepted","order.rejected","helm.set","ship.hove_to","ship.filled_away","ship.wore","ship.lying_to","boat.sent","boat.back") and not any(k in t for k in("trimming","bearing of","lead in")) or "captain" in t and "aboard" in t: print(e.tick,e.kind,"|",e.actor,"|",e.text[:170])
