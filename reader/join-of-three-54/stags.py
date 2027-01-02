# stags.py TREE KN WD TURNS [-v]: test_close_ahead's second scene, her log about the Stags, least water and least distance off them, 70 minutes
import sys,os; S='SCRATCH'; t=sys.argv[1]; kn,wd,turns=float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_close_ahead import *
from freesail.world.geo import bearing_and_distance as bd
w=make_world(7,FRIGATE,Scenario(start_time=datetime(1805,6,12,10,0),wind_from_deg=wd,wind_speed_kn=kn,gustiness=0.0,variability=0.0,position={"lat_deg":49.93,"lon_deg":-5.25},region="channel-west",ports=["falmouth","plymouth"],crewed={"cap":1,"range_nm":40.0}))
w.submit('heave to'); st="the station off the Lizard within 10 miles"
for o in ('ship: a frigate "Medusa" of Britain at 49 59.2 N 5 16.2 W, patrolling off the Lizard within 10 miles, intent: keep '+st,'ship: a merchant brig "Renard" of France at 49 57.2 N 5 13.9 W, bound for 49 56.8 N 5 11.0 W'): w.world_order(o,'t')
m,r=w.vessels.find('Medusa'),w.vessels.find('Renard')
for _ in range(turns):
    w.run(60)
    if r.position.lon_deg>-5.195: break
w.world_order('ship "Renard": bound for 50 02.5 N 5 03.5 W','t'); st=[f for f in w.chart.features.values() if 'Stags' in str(f.name)] if hasattr(w.chart,'features') and isinstance(w.chart.features,dict) else [f for f in w.chart.features if 'Stags' in str(getattr(f,'name',''))]
least=9e9; wat=9e9; at=0; n=0
while w.clock.tick<5400:
    w.run(10); d=w.chart.depth_at(m.position)
    if d is not None and d<wat: wat=d
    if st:
        x=bd(m.position,st[0].position)[1]
        if x<least: least,at=x,w.clock.tick
L=list(m.crew.log); K=('lookout.land_ahead','ship.aground','order.accepted','helm.set','lookout.sail_lost','lookout.sighting','lookout.made_out','order.rejected')
if '-v' in sys.argv:
    for e in L:
        if 300<e.tick<3600 and e.kind in K: print('  ',e.tick,e.kind,e.text[:230])
print(t,kn,wd,turns,'aground',[e.tick for e in L if e.kind=='ship.aground'],'least water %.1f m'%wat,'off the Stags %.0f m at %d'%(least,at),'first chase',next((e.tick for e in L if 'chas' in e.text and e.kind=='order.accepted'),None),'cries',[(e.tick,e.text[:60]) for e in L if e.kind=='lookout.land_ahead'][:4],'stood off',[e.tick for e in L if e.kind=='order.accepted' and 'to stand off' in e.text][:3],'chases after',[e.tick for e in L if 'giving chase' in e.text][:5],flush=True)
