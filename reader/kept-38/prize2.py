# ruff: noqa
"""The X left hove to by her captain, a scripted model, who is aboard us; then possession is taken of her by the game's own hand, a rules' officer of ours her master. Does she go where the prize is sent? python prize2.py <heave|other> [hours]"""
import sys
import tests.test_captain_away as A
from freesail import units
from freesail.world import prizes
from freesail.world.geo import bearing_and_distance as bd
first=("heave to",) if sys.argv[1]=="heave" else ("steer south","heave to")
w,x,h=A._his_ship_and_he_away(*first); w.scenario.crewed={"range_nm":200.0}; v=x.vessel; at=x.position
def st(t):
    c=x.captain; print(f"  {t:8}",(int(c.seated),int(c.stand_in),"commands" if c.commands else "-"),"left",repr(getattr(c,"left","-")),"hold",repr(c.over_head_order),"| intent",getattr(c.intent,"words",None),"|","hove to" if x.ship.extra.get("hove_to") else "under way",f"{bd(at,x.position)[1]/units.NAUTICAL_MILE:.1f} miles from where she was taken, {v.speed_kn:.1f} kn","| master",getattr(x.people.captain,"name",None),"| her old captain",h.agent.state,flush=True)
st("before"); print("  ",str(prizes.possess(w,w.vessels.find(w.ship.name) or w.own.vessel,v,by="the boat"))[:300]); w.run(60); st("taken")
for i in range(int(sys.argv[2]) if len(sys.argv)>2 else 6):
    w.run(3600); st(f"{i+1} h")
print("  ",[f"{e.actor}: {e.text[:140]}" for e in x.log if "rule" in e.actor or "takes her up" in e.text][-4:])
