# ruff: noqa
"""A trader (no prize) let go from a convoy near her port, asleep ever after, on her voyages out and home:
python trader.py <hours> [forget]. With 'forget' what her captain remembers of being let go is struck, as a control."""
import sys
from freesail import units
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance as bd, Position
from freesail.world.ships import land_crossing
N=units.NAUTICAL_MILE
sf=load_scenario("data/scenarios/convoy-six.yaml"); sc=sf.scenario; sc.business="off"; sc.wind_from_deg,sc.wind_speed_kn=200.0,16.0
sc.position={"lat_deg":50.24,"lon_deg":-4.20}
sc.ships=[s|{"position":{"lat_deg":50.245+.003*i,"lon_deg":-4.205}} for i,s in enumerate(x for x in sc.ships if x["id"]=="nancy" or x["id"]=="hope")]
for q in sc.squadrons: q["members"]=["nancy","hope"]
w=make_scenario_world(sf); begin(w,sf); w.run(60); sq=w.squadrons.sets[0]; w.submit("steer south")
v=next(x for x in w.vessels.vessels if x.name=="Nancy")
def go(o): e=w.world_order(o,"the reader"); print(o,"->",e.data.get("result"),e.text[:160])
go('ship "Nancy": intent trade 60 tons of coal from Falmouth to Plymouth'); w.scenario.crewed={"range_nm":50.0}; w.run(300); h=v.crew
go(f'squadron "{sq.name}": detach Nancy'); w.run(900); c=h.captain
print("captain",c.state,"marks",[l.words for l in c.legs],"at",c.leg_i,"let go",c._business.get("from_company"))
if "forget" in sys.argv: c._business.pop("from_company",None)
w.scenario.crewed={"range_nm":-2.0}; last=None
def show():
    p=[(str(k[-1])[:30],round(bd(v.position,k[1])[1]/N,1)) for k in v.plan if k[0]=="to"]
    try: cross=land_crossing(w,v.position,v.plan)
    except Exception as e: cross=repr(e)
    print(w.clock.tick,v.state,round(v.position.lat_deg,3),round(v.position.lon_deg,3),"|",v.brain.intent_words,"|",p,"| over the land:",cross,flush=True)
near_land=0
while w.clock.tick<float(sys.argv[1])*3600 and not v.done:
    w.run(600)
    if (v.brain.intent_words,v.state)!=last: show(); last=(v.brain.intent_words,v.state)
    sh=w.chart.depth_at(v.position) if getattr(w,"chart",None) else None
    if v.state=='on passage' and w.clock.tick>177000 and sh is not None and sh<=0: near_land+=1; print('   on the land',w.clock.tick,round(v.position.lat_deg,3),round(v.position.lon_deg,3),'charted',round(sh,1))
print('END done',v.done,'ten-minute looks on the land, the voyage back',near_land)
