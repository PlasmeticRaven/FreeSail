import sys,os,math; S='SCRATCH'; t,ship,kn,wd,hr,mins=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
w=world_at({"lat_deg":50.1211,"lon_deg":-5.0333},heading=0.0,speed=1.0,ship=f'data/ships/{ship}.yaml',wind=wd,wind_kn=kn,start=datetime(1805,6,14,hr,0),ports=['falmouth'])
w.submit('set plain sail'); w.captain.set_intent('bound for Falmouth'); n=0
for k in range(mins//15):
    w.run(900); d=w.ship.dyn; s=w.ship.extra.get('sweeps'); print(k*15+15,round(w.position.lat_deg,4),round(w.position.lon_deg,4),'u %.1f'%(d.u*1.944),'head',round(math.degrees(d.heading)%360),w.captain.state,'anchor',w.at_anchor,s and s.manned,flush=True)
    for e in list(w.log)[n:]:
        if ('By the captain' in e.text or e.kind.startswith(('captain.','ship.an','ship.aw','ship.agr','helm.course_given')) or 'rejected' in e.kind) and not any(x in e.text for x in('trimming','lead','bearing of','a fix')): print('      ',e.tick//60,e.kind,e.text[:230])
    n=len(w.log)
