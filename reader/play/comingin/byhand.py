"""599 under a PLAYER's hand: a frigate by the wind under plain sail with the land a mile or so under her lee; the player shapes ONE course for a mark the line to which is clear, and orders nothing more for an hour. byhand.py FROM TO [KNOTS]"""
import sys,math,random; sys.path.insert(0,'.'); from datetime import datetime
from freesail.api.session import make_world; from freesail.core.world import Scenario; from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files; from freesail.world.geo import destination,bearing_and_distance as bd
c=load_chart('atlantic-east'); P=sorted(port_files()); NM=1852.0; A,B=int(sys.argv[1]),int(sys.argv[2])
def cd(p):
    L=c.coast_distance(p); return None if L is None else L[0]
def clear(a,z):
    d=bd(a,z)[1]; b=math.degrees(bd(a,z)[0])
    return all((cd(destination(a,b,x)) or 0)>900 and (c.depth_at(destination(a,b,x)) or 0)>12 and not c.dangers_about(destination(a,b,x),400.0) for x in range(0,int(d),300))
for s in range(A,B):
    r=random.Random(s); at=None
    for k in range(400):
        q=load_port(port_files()[r.choice(P)],c).anchorage.position; p=destination(q,r.uniform(0,360),r.uniform(2,9)*NM); L=cd(p)
        if L is None or not 1200<L<3000 or (c.depth_at(p) or 0)<20 or c.dangers_about(p,600.0): continue
        land=min(range(0,360,10),key=lambda b:cd(destination(p,b,800.0)) or 9e9); wind=(land+180+r.uniform(-35,35))%360; tack=r.choice((1,-1)); head=(wind+tack*70)%360
        for j in range(30):
            b=(wind-tack*r.uniform(75,175))%360; z=destination(p,b,6*NM)
            if clear(p,z): at=(p,z,b); break
        if at: break
    if not at: print(s,'no scene'); continue
    p,z,b=at; kn=r.choice((6,9,15)) if len(sys.argv)<4 else float(sys.argv[3])
    w=make_world(7,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,14,9,0),wind_from_deg=wind,wind_speed_kn=kn,gustiness=0.2,variability=0.2,position=dict(lat_deg=p.lat_deg,lon_deg=p.lon_deg),ship_heading_deg=head,ship_speed_kn=r.choice((1.0,2.0,4.0)),chart='atlantic-east',region='atlantic-east'))
    w.submit('set plain sail'); w.submit('keep her full and by'); w.run(r.choice((20,120,300))); n=w.navigation; n.bring_up(); n.reckoning.set_position(w.position,w.clock.tick,sigma_nm=0.05)
    def dm(x,a,b): 
        y=abs(x); return f'{int(y)} {y%1*60:.2f} {a if x>=0 else b}'
    t=w.clock.tick; e=w.submit(f'shape a course for {dm(z.lat_deg,"N","S")} {dm(z.lon_deg,"E","W")}'); sp=w.ship.dyn.speed*1.944
    if 'crosses the land' in e.text or e.kind=='order.rejected': continue
    for k in range(120):
        w.run(30)
        if w.ground.aground: break
    off=(math.degrees(w.ship.dyn.heading)-b+180)%360-180
    print(f'{s}: wind {wind:.0f} at {kn} head {head:.0f} to {b:.0f}, {sp:.1f} kn: {"AGROUND" if w.ground.aground else "afloat"} at {w.clock.tick}, {bd(w.position,z)[1]/NM:.1f} of 6 nm to go, head {off:+.0f} off the line, nearest now {cd(w.position)/NM:.1f} | {e.kind} {e.text[:330]} || {[(x.tick,x.kind,x.text[:130]) for x in w.log if x.tick>t and x.kind.startswith(("helm.co","helm.pend","ship.tack","ship.wore","ship.agr","ship.miss","evolution.f","lookout.land_a"))][:6]}',flush=True)
