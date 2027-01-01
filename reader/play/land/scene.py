"""The land between two ships: scenes off Falmouth, the Dodman and the Lizard. Orders; reads and prints. Run from a worktree's top."""
import sys,os,yaml,tempfile,math; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
from freesail.world import knowledge, crews as KR
from freesail.world.geo import parse_position,bearing_and_distance,format_position,Position
from freesail.core import replay; from freesail.api.session import ship_factory
def game(pos,heading=0,speed=0,start='1805-06-12T10:00',ships=(),orders=(),wind=(270,12),cap=3,ship='data/ships/frigate-36.yaml',vis='the horizon',intent=None,squadrons=()):
    d=dict(name='The land between',seed=7,start=start,position=pos,region='channel-west',nation='britain',ship=dict(file=ship,name='Amazon',heading_deg=heading,speed_kn=speed,glass=True),ports=['falmouth','plymouth'],papers=dict(chart=dict(year=1804),almanac=1805),
      weather=dict(wind=[dict(at='1805-06-12T04:00',from_deg=wind[0],knots=wind[1],air_mass='neutral')],systems=[dict(name='h',kind='high',radius_km=900,track=[dict(at='1805-06-01T00:00',x_km=300,y_km=-500,hpa=1024),dict(at='1805-08-30T00:00',x_km=300,y_km=-500,hpa=1024)])],background=dict(hpa=1018),sea=True,sky=dict(sky='clear',weather='fine',visibility=vis)),
      ships=[dict(s) for s in ships],orders=list(orders),crewed=dict(cap=cap))
    if intent: d['intent']=intent
    if squadrons: d['squadrons']=list(squadrons)
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); yaml.safe_dump(d,f); f.close()
    try: sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf)
    finally: os.unlink(f.name)
    return w
def nm(a,b): return bearing_and_distance(a,b)[1]/1852
def has(w,v,h=None):
    """by the rule of the tree, where it has one"""
    h=h or w
    try: return w.vessels.look_for(w,h.position,h.lookout.height_of_eye_m,v)
    except AttributeError: return '(no rule)'
def seen(h): return {s.feature.modern:(s.seen_as,round(s.distance_m/1852,2)) for s in h.lookout.sightings if s.seen_as in('sail','light','sound')}
KINDS=('lookout','signal','captain','boat','station','order.rejected','chase','person','hail')
class Log:
    def __init__(self,w): self.n={}; self.w=w
    def new(self,h=None,kinds=KINDS,words=None):
        h=h or self.w; L=list(h.log); n=self.n.get(h.id if hasattr(h,'id') else 0,0); self.n[h.id if hasattr(h,'id') else 0]=len(L)
        return [(e.tick,e.kind,e.text[:230]) for e in L[n:] if e.kind.startswith(kinds) and (not words or any(x in e.text for x in words))]
def say(w,o): e=w.submit(o); print(f'  {w.clock.ship_time:%H:%M} > {o} -> {e.kind} | {e.text[:330]}'); return e
