from hands import *
import json, tempfile
from pathlib import Path
from freesail.api.session import ship_factory
from freesail.world import crews as K
from tests.test_hands_lent_and_taken_off import beside, COMPANY
part=sys.argv[1]
def foundr(w,j):
    with w.as_hull(j): j.water._founder(j.water.state, w.clock.tick)
def ppl(w,t): 
    x=w.submit("the people").text.split(". "); print("   ",t,"| our list, others:",[a for a in x if "visitor" in a or "hands of" in a],"| named",dict(named(w)))
if part=="boat":
    w,v,j=beside("a frigate","Juno"); w.world_order(COMPANY.format("Juno")); s=Watch(w); t0=w.clock.tick
    with w.as_hull(j): o(w,"send the boat to the Amazon with the boatswain and the gunner")
    s.run(200); s.say("her boat pulling for us"); foundr(w,j); s.run(70); s.say("gone"); ppl(w,"after"); who=[p for p in w.registry.persons() if p.home==str(j.id)]
    for p in who: o(w,f"where is {p.name}"); 
    o(w,f"send for {who[0].name}"); s.run(120); o(w,"who is aboard"); s.run(1800); log(w,t0)
if part=="boathands":
    w,v,j=beside("a frigate","Juno"); w.world_order(COMPANY.format("Juno")); s=Watch(w); t0=w.clock.tick
    with w.as_hull(j): o(w,"send the boat to the Amazon with twenty hands")
    s.run(200); s.say("her boat pulling for us with hands"); foundr(w,j); s.run(70); s.say("gone"); ppl(w,"after"); s.run(3000); s.say("50 min"); log(w,t0)
if part=="shore":
    w,v,j=beside("a frigate","Juno"); w.world_order(COMPANY.format("Juno")); s=Watch(w); t0=w.clock.tick
    with w.as_hull(j): o(w,"send the boat ashore with the boatswain")
    s.run(600); s.say("her boat for the shore"); print("   ",dict(named(w))); foundr(w,j); s.run(70); ppl(w,"gone"); s.run(7200,30); ppl(w,"two hours"); who=[p for p in w.registry.persons() if p.home==str(j.id)]
    for p in who[:3]: o(w,f"where is {p.name}"); o(w,f'person: "{p.name}" comes aboard',True)
    log(w,t0)
if part=="toher":
    w,v,j=beside("a frigate","Juno"); w.world_order(COMPANY.format("Juno")); s=Watch(w); t0=w.clock.tick
    o(w,"send the boat to the Juno with twenty hands and Mr Pascoe"); s.run(200); s.say("our boat pulling for her"); foundr(w,j); s.run(70); s.say("gone"); s.run(3000); s.say("after"); o(w,"the boat"); o(w,"where is Mr Pascoe"); log(w,t0)
if part=="saves":
    T=Path(tempfile.mkdtemp())
    def end(w): 
        for _ in range(900):
            if not w.dealings.boat.away: break
            w.run(10)
        j=K.station_world(w,"Juno")[1]; return count(w)[:2],lent(w),w.clock.tick,[e.text for h in (w.players,j) for e in h.log if e.kind.startswith("company")]
    for title,orders,at in (("a loan, first load at her side",["send the boat to the Juno with thirty hands"],460),("a loan, second load away",["send the boat to the Juno with thirty hands"],1400),("a taking off, a load in the boat",["send the boat to the Juno for thirty hands"],700),("ours called home",["send the boat to the Juno with fifteen hands",3000,"send the boat to the Juno for our hands"],600)):
        w,v,j=beside("a frigate","Juno"); w.world_order(COMPANY.format("Juno"))
        for t in orders: w.run(t) if isinstance(t,int) else w.submit(t)
        w.run(at); mid=(count(w)[:2],lent(w)); p=replay.save_to_file(w,T/"m.json"); e=end(w); print("==",title,mid,"| end",e[:3])
        for road in ("checkpoint",replay.BY_TRANSCRIPT,replay.BY_ACTS):
            if road=="checkpoint": c,r=replay.load_report(p,ship_factory); how=r.how
            else: c=replay.replay(replay.load_file(p),ship_factory,road=road); how=road
            m=(count(c)[:2],lent(c))==mid; print("    ",how,"the middle","same" if m else ("PARTS",count(c)[:2],lent(c)),"| the end","same" if end(c)==e else "PARTS")
