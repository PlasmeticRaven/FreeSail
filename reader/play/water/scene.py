"""The stated current, the sun, the weather in every log: scenes off Falmouth. Run from a worktree's top."""
import sys; L=sys.argv[1]; exec(open(L+'/../land/scene.py').read()); import yaml as Y
def sea(current=None,ships=(),pos='49 50 N 5 02 W',start='1805-06-12T10:00',cap=3,weather=None,orders=('heave to',),wind=(270,12),ship='data/ships/frigate-36.yaml',speed=0,heading=0,ports=('falmouth','plymouth'),**more):
    d=dict(name='One water',seed=7,start=start,position=pos,region='channel-west',nation='britain',ship=dict(file=ship,name='Amazon',heading_deg=heading,speed_kn=speed,glass=True),ports=list(ports),papers=dict(chart=dict(year=1804),almanac=1805),
      weather=weather or dict(wind=[dict(at='1805-06-12T04:00',from_deg=wind[0],knots=wind[1],air_mass='neutral')],systems=[dict(name='h',kind='high',radius_km=900,track=[dict(at='1805-06-01T00:00',x_km=300,y_km=-500,hpa=1024),dict(at='1805-08-30T00:00',x_km=300,y_km=-500,hpa=1024)])],background=dict(hpa=1018),sea=True,sky=dict(sky='clear',weather='fine',visibility='the horizon')),
      ships=[dict(s) for s in ships],orders=list(orders),crewed=dict(cap=cap),**more)
    if current: d['current']=dict(knots=current[0],toward_deg=current[1])
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); Y.safe_dump(d,f); f.close()
    try: sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf)
    finally: os.unlink(f.name)
    return w
