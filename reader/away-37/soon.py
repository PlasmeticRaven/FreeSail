# ruff: noqa
"""Hove to by his own order after other helm orders or with the wind elsewhere: when does she fill under who stands in? python soon.py <hours> <first;orders> [world order for the wind, given once he is away]"""
import sys
import tests.test_captain_away as A
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
first=sys.argv[2].split(";")
try: w,x,h=A._his_ship_and_he_away(*first)
except AssertionError as e: print(first,"not away",str(e)[:80]); sys.exit()
w.scenario.crewed={"range_nm":200.0}; t0=w.clock.tick
if len(sys.argv)>3: print("  wind:",str(w.world_order(sys.argv[3]))[:160])
hv=x.ship.extra.get("hove_to") is not None; out="hove to at first %s;"%hv
for i in range(int(sys.argv[1])*20):
    w.run(180); n=x.ship.extra.get("hove_to") is not None
    if n!=hv: out+=" %s at %.2f h;"%("hove to" if n else "under way",(w.clock.tick-t0)/3600); hv=n
print(sys.argv[2:],out,"apart %.1f miles, speed %.1f"%(bd(w.position,x.position)[1]/units.NAUTICAL_MILE,x.vessel.speed_kn),flush=True)
