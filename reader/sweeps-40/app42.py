import sys,os; S='SCRATCH'; t,ship,kn=sys.argv[1:4]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
for wd in (0,90,180,270):
    for h in (6,13):
        w=world_at({"lat_deg":50.1211,"lon_deg":-5.0333},heading=0.0,speed=1.0,ship=f'data/ships/{ship}.yaml',wind=float(wd),wind_kn=float(kn),start=datetime(1805,6,14,h,0),ports=['falmouth'])
        w.submit('set plain sail'); w.captain.set_intent('bound for Falmouth'); end=None; anc=0; left=0; first=None
        for k in range(360):
            w.run(60); s=w.ship.extra.get('sweeps'); on=bool(s and s.pulling); anc+=on and w.at_anchor
            if events(w,'ship.aground'): end='AGROUND '+events(w,'ship.aground')[0].text[:110]; break
            if w.at_anchor: first=first or k+1; left+=1
            if left>40: break
        s=w.ship.extra.get('sweeps')
        print(t,ship,kn,wd,h,'|',end or ('anchored' if w.at_anchor else 'at sea'),'first anchored',first,'end',k+1,round(w.position.lat_deg,4),round(w.position.lon_deg,4),'min pulling at anchor',anc,'sweeps',s and (s.out,s.manned,s.stroke),w.captain.state,flush=True)
