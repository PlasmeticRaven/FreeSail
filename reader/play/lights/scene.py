"""An ordinary night in company, by a scenario's own file: the Amazon and a consort under her orders so many miles to the east, the wind west, both steering north. She has her own captain by the rules (`far`: none, and is sailed by her plan). Reads, orders, prints. Run from a worktree's top."""
import sys,math,tempfile,os; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
from freesail.world import knowledge, crews as K, signals as S
from freesail.world.geo import bearing_and_distance
from freesail.core import replay
from freesail.api.session import ship_factory
def world(ships,start='1805-06-12T23:00',rain=False,fog=False,cap=3,vis='a few miles'):
    import yaml
    d=dict(name='A night in company',seed=7,start=start,position=dict(lat_deg=49.5,lon_deg=-5.5),region='channel-west',nation='britain',
      ship=dict(file='data/ships/frigate-36.yaml',heading_deg=0,speed_kn=5,glass=True),ports=['falmouth','plymouth','brest'],papers=dict(chart=dict(year=1804),almanac=1805),
      weather=dict(wind=[dict(at='1805-06-12T04:00',from_deg=270,knots=12,air_mass='neutral')],systems=[dict(name='h',kind='high',radius_km=900,track=[dict(at='1805-06-01T00:00',x_km=300,y_km=-500,hpa=1024),dict(at='1805-08-30T00:00',x_km=300,y_km=-500,hpa=1024)])],background=dict(hpa=1018),sea=True,
        sky=dict(sky='thick',weather='fog',visibility='a cable') if fog else dict(sky='overcast',weather='rain',visibility=vis) if rain else dict(sky='clear',weather='fine',visibility='the horizon')),
      ships=[],orders=['set the topsails','set the foresail'],crewed=dict(cap=cap))
    for s in ships:
        s=dict(s); mi=s.pop('miles'); br=s.pop('bears',90); la=49.5+mi*math.cos(math.radians(br))/60; lo=-5.5+mi*math.sin(math.radians(br))/60/math.cos(math.radians(49.5))
        s['position']=dict(lat_deg=round(la,5),lon_deg=round(lo,5)); s.setdefault('heading_deg',0); d['ships'].append(s)
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); yaml.safe_dump(d,f); f.close()
    try: sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf)
    finally: os.unlink(f.name)
    return w
def consort(miles,lit=False,desc='frigate',name='Medusa',**k): return dict(id=name.lower(),description=desc,name=name,nation='britain',miles=miles,goal='patrolling off the Lizard within 10 miles',**({} if k.pop('far',False) else dict(intent='keep the station off the Lizard within 10 miles')),colours='shown',under_the_orders_of='the ship',**({'lights':'stern lantern'} if lit else {}),**k)
def nm(w,v): return bearing_and_distance(w.position,v.position)[1]/1852
KIN=('signal','captain.','lookout.light','order.accepted','order.rejected','ship.hove','sail.hove','manoeuvre','ship.tack','ship.wore','handling')
def lines(log,t,kinds=('signal','captain.signal','captain.book','lookout.signal')): return [(e.tick,e.kind,e.text[:230]) for e in log if e.tick>=t and e.kind.startswith(kinds)]
def crewlog(v): return list(v.crew.log) if v.crew is not None and getattr(v.crew,'log',None) is not None else []
def say(w,o,q=False):
    e=w.submit(o); 
    if not q: print(f'  [{w.clock.tick}] > {o} -> {e.kind} | {e.text[:330]}')
    return e
def story(v): return [str(x)[:200] for x in list(getattr(v,'story',[]) or [])[-4:]]
