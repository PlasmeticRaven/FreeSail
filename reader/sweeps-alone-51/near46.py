# near46.py TREE KNOTS: captains by the rules a mile or two off the land, in a calm or an air, bound past it
import sys,os; S='SCRATCH'; t,kn=sys.argv[1:3]; ships=sys.argv[3].split(','); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,events
P={'manacles':((50.05,-5.02),'bound for Plymouth',['plymouth']),'lizard':((49.935,-5.21),'bound for Falmouth',['falmouth']),'dodman':((50.20,-4.78),'bound for Falmouth',['falmouth']),'eddystone':((50.16,-4.28),'bound for Falmouth',['falmouth']),'rame':((50.30,-4.24),'bound for Falmouth',['falmouth']),'start':((50.20,-3.60),'bound for Plymouth',['plymouth'])}
for n,(pos,intent,ports) in P.items():
  if len(sys.argv)>4 and n not in sys.argv[4].split(','): continue
  for ship in ships:
    for wd in (0,90,180,270):
        w=world_at({"lat_deg":pos[0],"lon_deg":pos[1]},heading=float((wd+90)%360),speed=1.0,ship=f'data/ships/{ship}.yaml',wind=float(wd),wind_kn=float(kn),start=datetime(1805,6,14,6,0),ports=ports)
        if events(w,'ship.aground'): continue
        try: w.submit('set plain sail'); w.captain.set_intent(intent)
        except Exception as e: print(t,n,repr(e)[:150]); continue
        end=None; pull=0; anc=0
        for k in range(480):
            w.run(60); s=w.ship.extra.get('sweeps'); on=bool(s and s.pulling); pull+=on; anc+=on and w.at_anchor
            if events(w,'ship.aground'): e=events(w,'ship.aground')[0]; end=f'AGROUND {e.tick//60}min '+e.text[:120]; break
        print(t,n,ship,kn,wd,'|',end or ('anchor' if w.at_anchor else 'at sea'),'|',round(w.position.lat_deg,3),round(w.position.lon_deg,3),w.captain.state,'pulled',pull,'at anchor',anc,flush=True)
