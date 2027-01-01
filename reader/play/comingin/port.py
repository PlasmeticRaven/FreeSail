"""One ship under her own rules captain, the player watching: coming IN to a port from about five miles outside its first mark, or going OUT from its anchorage. Writes her whole log beside the result. port.py DIR in|out PORT OTHER WIND HOUR KNOTS SHIP HOURS"""
import sys,os,math,tempfile,yaml,pathlib; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin; from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
from freesail.world.geo import bearing_and_distance as bd,destination,Position
from freesail.world import captains as C
D,way,port,other,wind,hour,kn,ship,hours=sys.argv[1:10]; wind=float(wind); hour=int(hour); c=load_chart('atlantic-east'); P=load_port(port_files()[port],c); anch=P.anchorage.position
def start():
    class W: pass
    t=P.tracks if hasattr(P,'tracks') else None
    first=None
    d=yaml.safe_load(open(f'data/ports/{port}.yaml')).get('tracks') or {}
    from freesail.world.geo import parse_position as pp
    marks=(d.get('from_sea') or [])+(d.get('in') or [])
    try: first=pp(marks[0] if isinstance(marks[0],str) else marks[0].get('at') or marks[0].get('position'))
    except Exception: first=anch
    best=None
    for dist in (5.0,4.0,3.0,6.0):
        for k in range(0,360,10):
            p=destination(first,k,dist*1852.0); L=c.coast_distance(p); dep=c.depth_at(p) or 0
            if L is None or dep<25 or L[0]<2.5*1852: continue
            if any((c.coast_distance(destination(p,(k+180)%360,x*1852.0)) or [0])[0]<300 for x in [i*.25 for i in range(int(dist*4))]): continue
            s=L[0]-0.0
            if best is None or s>best[0]: best=(s,p)
        if best: return best[1],first
    return None,first
def game():
    if way=='in': at,first=start(); 
    else: at=anch
    if at is None: print('no start',port); sys.exit()
    hd=bd(at,first)[0]*180/math.pi%360 if way=='in' else wind
    if way=='in':
        off=(hd-wind+180)%360-180
        if abs(off)<75: hd=(wind+(75 if off>=0 else -75))%360
    to=port if way=='in' else other
    d=dict(name='p',seed=7,start=f'1805-06-14T{hour:02d}:00',position=dict(lat_deg=round(at.lat_deg,5),lon_deg=round(at.lon_deg,5)),region='atlantic-east',nation='britain',ship=dict(file=f'data/ships/{ship}.yaml',name='Amazon',heading_deg=round(hd),glass=True),ports=sorted({port,other}),papers=dict(chart=dict(year=1804),almanac=1805),wind=dict(gustiness=0.2,variability=0.2),weather=dict(wind=[dict(at='1805-06-14T00:00',from_deg=wind,knots=float(kn),air_mass='neutral')]),intent=f'bound for {to}',orders=['let go the best bower'] if way=='out' else ['set plain sail'])
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); yaml.safe_dump(d,f); f.close()
    try: sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf)
    finally: os.unlink(f.name)
    return w
if __name__=='__main__':
    w=game(); a0=w.position
    near=9e9; track=[]
    for k in range(int(float(hours)*120)):
        w.run(30); L=c.coast_distance(w.position); track.append((w.clock.tick,round(w.position.lat_deg,4),round(w.position.lon_deg,4),round(L[0]) if L else -1,w.captain.state))
        if w.ground.aground: break
        if way=='in' and w.at_anchor and w.clock.tick>900 and w.captain.state in('at anchor','in port') and not any(t[4] not in('at anchor','in port') for t in track[-60:]): break
    res='AGROUND' if w.ground.aground else 'anchored' if w.at_anchor else 'at sea'
    off=bd(w.position,anch)[1]/1852
    cries=sum(e.kind=='lookout.land_ahead' and 'lose ahead' in e.text for e in w.log)
    print(f'{way} {port} {ship} wind {wind:.0f} hour {hour}: {res} at {w.clock.tick} {off:.1f} nm from the anchorage; cried close {cries}; aback {sum(e.kind=="ship.aback" for e in w.log)}; state {w.captain.state}; {[e.text[:120] for e in w.log if e.kind=="ship.aground"][:1]}',flush=True)
    with open(f'{D}/{way}-{port}-{ship}-{wind:.0f}-{hour}.log','w') as f:
        for t in track[::10]: f.write(f'T {t}\n')
        for e in w.log: f.write(f'{e.tick} {e.kind} | {e.text}\n')
