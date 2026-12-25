# ruff: noqa
"""What lets a prize go, and what the player is told, whether or not he can see her. python told.py <scene>"""
import sys, time
import company
from company import start, prize
from freesail import units
from freesail.world.geo import bearing_and_distance as bd
n=sys.argv[1]; N=units.NAUTICAL_MILE
def two():
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    sf=load_scenario(company.HOME); sc=sf.scenario; sc.business="off"; sc.position={"lat_deg":50.045,"lon_deg":-4.99}
    a=sc.ships[0]; a["position"]={"lat_deg":50.041,"lon_deg":-4.986}; b=dict(a,id="second",name="Zéphyr",position={"lat_deg":50.041,"lon_deg":-4.994},goal="bound for Brest"); sc.ships.append(b)
    sc.world_orders=[*sc.world_orders,dict(sc.world_orders[0],order='ship "Zéphyr": a prize of the Amazon')]
    w=make_scenario_world(sf); begin(w,sf); w.run(121); return w
def taken():
    from tests.test_prizes import _struck_brig
    w,b,h=_struck_brig(); print("  ",w.submit("take possession of her").text[:200]); company.prize=lambda w: h; 
    with w.as_hull(h): h.captain.take_up_again()
    w.submit("fill away"); return w
def gone():
    w=start(50.153,-5.045,dlat=-0.09,dlon=0.10); h=prize(w); print("  ",w.world_order('ship "Deux Frères": intent bound for Plymouth',"the reader").data.get("result"),"captor at",w.first_hull.position); return w
S={"gone_in":(gone,240),"land_close":(lambda: start(49.925,-5.14),900),"unseen":(lambda: start(50.02,-4.95,dlat=0.035,dlon=0.0,when="1805-06-12T23:30"),420),
"two":(two,1200),"taken":(taken,2400),"players_hand":(lambda: start(50.06,-4.965),900)}
f,run=S[n]; w=f(); h=company.prize(w)
if n=="players_hand":
    w.follow(h.ship.name); e=w.submit("steer 200"); print("  ",e.text[:120],"| captain",h.captain.state,"aside",h.captain.aside)
def show():
    a=w.first_hull; seen=w.lookout.made_out(h.id) if hasattr(w.lookout,"made_out") else None
    print("  ",w.clock.tick,"apart %.1f nm"%(bd(a.position,h.position)[1]/N),"made out level",seen,"| shape",h.shape,"state",h.captain.state,"legs",[l.words for l in h.captain.legs],"books",h.standing.books_loaded(),"| sets",[(s.name,s.members) for s in w.squadrons.sets])
print(n); show(); w.run(run); show()
print("   TOLD",[(e.tick,e.text) for e in w.log if e.kind.startswith(("squadron","prize."))][-5:]); print("   HERS",[(e.tick,e.kind,e.text[:90]) for e in h.log if e.kind in("captain.state","ship.aground")][-4:]); print("   places",(w.first_hull.position.lat_deg,h.position.lat_deg,h.position.lon_deg))
if n=="unseen":
    k=len(w.log); h.water._founder(h.water.state,w.clock.tick); print("   FOUNDERED unseen:",[(e.kind,e.text) for e in w.log[k:]])
