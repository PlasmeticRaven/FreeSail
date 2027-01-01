"""A ship at anchor in a road, given to her rules captain with somewhere to go: does she get out. rules.py MINUTES"""
import sys,os,math,tempfile,yaml; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin; from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files
KN=1852/3600; c=load_chart('atlantic-east')
def game(port,to,wind,hour,knots=12,ship='frigate-36',seed=7):
    at=load_port(port_files()[port],c).anchorage.position
    d=dict(name='out',seed=seed,start=f'1805-06-12T{hour:02d}:00',position=dict(lat_deg=at.lat_deg,lon_deg=at.lon_deg),region='atlantic-east',nation='britain',ship=dict(file=f'data/ships/{ship}.yaml',name='Amazon',heading_deg=wind,glass=True),ports=[port,to],papers=dict(chart=dict(year=1804),almanac=1805),wind=dict(gustiness=0.2,variability=0.2),weather=dict(wind=[dict(at='1805-06-12T00:00',from_deg=wind,knots=knots,air_mass='neutral')]),intent=f'bound for {to}',orders=['let go the best bower'])
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); yaml.safe_dump(d,f); f.close()
    try: sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf)
    finally: os.unlink(f.name)
    return w
MIN=int(sys.argv[1])
for port,to in (('portsmouth','plymouth'),('falmouth','plymouth'),('toulon','leghorn'),('port-mahon','toulon')):
    for wind in range(0,360,45):
        try: w=game(port,to,wind,9)
        except Exception as e: print(port,wind,'NOT BEGUN',str(e)[:200],flush=True); break
        x,y=w.ship_x,w.ship_y
        for k in range(MIN*2):
            w.run(30)
            if w.ground.aground: break
        K=[e for e in w.log if e.kind in('ship.under_way','ship.aground','ship.anchored','evolution.failed')]; print(f'{port} {wind} {"AGROUND" if w.ground.aground else "afloat"} after {w.clock.tick//60} min, {math.hypot(w.ship_x-x,w.ship_y-y)/1852:.1f} miles, aback {sum(e.kind=="ship.aback" for e in w.log)} at anchor {getattr(w.own,"at_anchor",None)} | {[(e.tick//60,e.text[:80]) for e in K][-3:]} {[e.text[:110] for e in w.log if "lies to the tide" in e.text][:1]}',flush=True)
