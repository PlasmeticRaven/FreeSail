import sys,os,math; S='SCRATCH'; t,ship,kn,wd=sys.argv[1:5]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
w=world_at({"lat_deg":50.06,"lon_deg":-5.0},heading=340.0,speed=1.0,ship=f'data/ships/{ship}.yaml',wind=float(wd),wind_kn=float(kn),start=datetime(1805,6,14,6,0),ports=['falmouth'])
w.submit('set plain sail'); w.captain.set_intent('bound for Falmouth'); n=0
for k in range(40):
    w.run(900); d=w.ship.dyn; s=w.ship.extra.get('sweeps'); lg=getattr(w.captain,'plan',None) and w.captain.plan
    print(k*15+15,'pos',round(w.position.lat_deg,3),round(w.position.lon_deg,3),'head',round(math.degrees(d.heading)%360),'ordered',round(math.degrees(d.target_heading)%360),'u %.2f'%(d.u*1.944),w.captain.state,'aback' if 1 in [0] else '', 'sw',s and (s.manned,s.stroke,round(s.hours,1)))
    for e in list(w.log)[n:]:
        if e.kind in('order.accepted','ship.wore','ship.tacked','ship.aback','helm.box_off','ship.boxed_off','ship.missed_stays') or 'rejected' in e.kind or 'captain' in e.kind: print('       ',e.tick//60,e.kind,e.text[:170])
    n=len(w.log)
