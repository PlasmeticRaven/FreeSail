# ruff: noqa
"""Why she stands out again: her own log's judgements, let go off her port. python why_out.py <hour> <hours>"""
import sys
from company import start, prize
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
hh,hours=sys.argv[1],float(sys.argv[2])
w=start(50.06,-4.97,when=f"1805-06-12T{hh}:00"); h=prize(w); road=w.dealings.ports["falmouth"].outer_road.position; k=0; import math
print("wind",round(math.degrees(getattr(w.wind,"from_rad",0)) if hasattr(w,"wind") else -1), w.scenario.wind_from_deg,w.scenario.wind_speed_kn, "| Amazon's intent",w.first_hull.captain.intent_words)
while w.clock.tick<hours*3600:
    w.run(600); b,o=bd(h.position,road)
    print(w.clock.tick,"road %.1f nm bearing %.0f"%(o/units.NAUTICAL_MILE,(math.degrees(b) if abs(b)<7 else b)%360),"heading %.0f"%(math.degrees(h.ship.heading)%360),h.captain.state,[l.words for l in h.captain.legs][:4],"leg",h.captain.leg_i,"acct err %.1f"%(bd(h.position,h.navigation.account_now())[1]/units.NAUTICAL_MILE), h.readings.value("wind_from") if False else "")
    for e in h.log[k:]:
        if e.kind.startswith(("captain","ship.tack","ship.wore","order.rejected")): print("      ",e.tick,e.kind,e.text[:200])
    k=len(h.log)
