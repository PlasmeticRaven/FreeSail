# inner46.py TREE SHIP KNOTS : the captain's last two legs of Falmouth, at her sweeps, by the four winds
import sys,os,math; S='SCRATCH'; t,ship,kn=sys.argv[1],sys.argv[2],float(sys.argv[3]); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
for wd in (float(sys.argv[4]),):
    w=world_at({"lat_deg":50.1211,"lon_deg":-5.0333},heading=0.0,speed=1.0,ship=f'data/ships/{ship}.yaml',wind=wd,wind_kn=kn,start=datetime(1805,6,14,13,0),ports=['falmouth'])
    w.submit('set plain sail'); w.captain.set_intent('bound for Falmouth'); w.run(900); c=w.captain
    i=next(k for k,l in enumerate(c.legs) if 'outer road' in l.words.lower()); c.leg_i=i; c._shape_leg(why='the reader'); n=len(w.log); anc=0; first=None
    for k in range(420):
        w.run(60); s=w.ship.extra.get('sweeps'); on=bool(s and s.pulling); anc+=on and w.at_anchor; first=first or (w.at_anchor and k+1) or None
        if events(w,'ship.aground') or (first and k>first+90): break
    print('##',t,ship,kn,wd,'anchored',first,'pulled at anchor, min',anc,'aground',bool(events(w,'ship.aground')),round(w.position.lat_deg,4),round(w.position.lon_deg,4),c.state,'sweeps',s and (s.out,s.manned))
    a=next((e.tick for e in w.log if 'coming to an anchor' in e.text),0)
    for e in list(w.log)[n:]:
        if e.tick>=a and not any(x in e.text for x in('bearing of','a fix','Leeway','morning sight','rimmed','Man the','Twelve yards')) and not e.kind.startswith(('lookout','clock','sounding','ship.leeway')): print('  ',round(e.tick/60,1),e.kind,e.text[:220])
