import sys,os,math; S='SCRATCH'; t,ship,kn,wd,hrs=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
w=world_at({"lat_deg":50.1211,"lon_deg":-5.0333},heading=0.0,speed=1.0,ship=f'data/ships/{ship}.yaml',wind=wd,wind_kn=kn,start=datetime(1805,6,14,6,0),ports=['falmouth'])
w.submit('set plain sail'); w.captain.set_intent('bound for Falmouth'); n=0; a=None
for k in range(hrs*12):
    w.run(300); s=w.ship.extra.get('sweeps'); d=w.ship.dyn
    if w.at_anchor and a is None: a=k*5+5
    if k%3==2: print(t,k*5+5,'pos',round(w.position.lat_deg,4),round(w.position.lon_deg,4),'u %.2f'%(d.u*1.944),'anchor',w.at_anchor,w.captain.state,'head',round(math.degrees(d.heading)%360),'sw',s and (s.out,s.manned,s.stroke,round(s.hours,1)),'at sweeps',sum(x.at=='sweeps' for x in w.ship.extra['crew'].sailors),flush=True)
    if a is not None:
        for e in list(w.log)[n:]:
            if e.severity!='routine' or e.kind.startswith(('ship.','anchor','ground','cable')) or 'By the captain' in e.text: print('      ',e.tick//60,e.kind,e.text[:190],flush=True)
    n=len(w.log)
    if events(w,'ship.aground'): break
