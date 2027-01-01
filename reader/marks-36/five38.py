import sys,os; S='SCRATCH'; os.chdir(S+'/bm'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario
from freesail.world.geo import bearing_and_distance
from freesail.world.geo import off_the_line_m
for h,wd in ((12,225),(12,270),(12,315),(15,225),(15,270)):
    sc=Scenario(start_time=datetime(1805,6,14,h,0),wind_from_deg=float(wd),wind_speed_kn=15.0,gustiness=0.0,variability=0.0,ship_heading_deg=60.0,ship_speed_kn=5.0,position={'lat_deg':48+15.8/60,'lon_deg':-(4+51/60)},chart='atlantic-east',ports=['brest'])
    w=make_world(7,'data/ships/frigate-36.yaml',sc); w.submit('set plain sail'); w.captain.set_intent('bound for Brest')
    for k in range(210):
        w.run(60); c=w.captain
        if any(e.kind=='ship.aground' for e in w.log): break
    leg=c.legs[c.leg_i] if c.leg_i<len(c.legs) else None; prev=c.legs[c.leg_i-1].position if c.leg_i else None; here=w.position; acc=w.navigation.account_now()
    print('##',h,wd,w.clock.tick,'at',round(here.lat_deg,4),round(here.lon_deg,4),'state',c.state,'| leg',leg and leg.words,'off its line',leg and prev and round(off_the_line_m(prev,leg.position,here)),'m | account out',round(bearing_and_distance(here,acc)[1]),'m')
    for e in list(w.log): 
        if e.tick>w.clock.tick-900 and (e.kind in('ship.aground','captain.state','lookout.land_ahead','captain.plan','ship.missed_stays','helm.set','order.rejected','captain.leg') or 'close ahead' in e.text): print('     ',e.tick,e.kind,str(e.actor)[:32],e.text[:150])
