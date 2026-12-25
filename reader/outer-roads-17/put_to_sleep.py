# another ship bound for Gibraltar by night, woken near the player; put to sleep while her captain's state says "at anchor" in the deep. Reads and prints.
import sys,os; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world import crews as K; from freesail.world.geo import Position as Q,bearing_and_distance as BD
w=make_world(7,'data/ships/cutter.yaml',Scenario(start_time=datetime(1805,6,12,21,0),wind_from_deg=200.,wind_speed_kn=12.,gustiness=0.,variability=0.,position={"lat_deg":36.075,"lon_deg":-5.385},chart='atlantic-east',ports=['gibraltar','ceuta'],nation='britain',ship_heading_deg=290.))
w.submit('heave to')
for o in ('ship: a merchant brig "Fly" of Britain at 36 05.1 N 5 22.7 W, bound for Gibraltar','ship "Fly": intent bound for Gibraltar'):
    e=w.world_order(o); print(e.data.get('result'),e.text[:140])
v=w.vessels.find('Fly'); K.station_world(w,'Fly') if v.crew is None else None
flap=0; was=None; done=False
def line(t): q=v.position; print(t,'| tick',w.clock.tick,'| her body',v.crew.shape if v.crew else 'none',getattr(v.crew,'awake',None),'| state',v.state,'| sail_state',v.sail_state,'| plan',[p[:1]+tuple(str(x)[:30] for x in p[1:]) for p in (v.plan or [])][:3],'| speed %.1f'%v.speed_kn,'| %.0f fathoms'%(w.chart.depth_at(q)/1.8288),'| road %.2f nm'%(BD(q,w.dealings.ports['gibraltar'].outer_road.position)[1]/1852),flush=True)
line('start')
for m in range(480):
    w.run(20); s=v.crew.captain.state if v.crew and v.crew.shape=='full' else v.state
    if s!=was: flap+=1; was=s
    if s=='at anchor' and not v.crew.at_anchor and not done:
        line('state says at anchor, under way:'); K.demote(w,v); line('put to sleep:'); done=True; q0=v.position
        for k in (1,5,30,60):
            w.run(60*k if k==1 else 60*k); line(f'  +{k} min:'); 
        print('moved since %.0f m'%BD(q0,v.position)[1],'| the lookout:',[ (x.get('name') or x.get('words'))[:120] for x in (w.readings.value('in_sight') or {}).get('items',[])][:3] if isinstance(w.readings.value('in_sight'),dict) else str(w.readings.value('in_sight'))[:300]); break
print('state changes',flap,'at tick',w.clock.tick,s)
