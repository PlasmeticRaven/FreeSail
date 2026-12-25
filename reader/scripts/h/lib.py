import sys,os,itertools,tempfile,traceback
sys.path.insert(0,os.getcwd())
from tests.test_boat_names import _run_until
from tests.test_crews import hove_to_world
from freesail.world import movement as M
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply,tools
from freesail.agents.agent import captain as CAPT, officer as OFF
OFFICER="the officer of the watch"
T=lambda s,n=170:str(getattr(s,'text',s)).replace('\n',' ')[:n]
def fleet(names=('Lynx','Swift')):
    w=hove_to_world(); w.record_driver("routine","driver.book","The book of standing orders begins empty.")
    lons=("5 29.4 W","5 29.6 W","5 29.2 W")
    for n,lon in zip(names,lons):
        for x in (f'ship: a frigate "{n}" of Britain at 49 30 N {lon}, bound for Falmouth',f'ship "{n}": intent bound for Falmouth',f'ship "{n}": order heave to for a watch'):
            e=w.world_order(x); assert e.data.get('result')=='done',e.text
    w.run(61); return w
def H(w): return {str(k):h for k,h in w.hulls.items() if M.is_boat_hull(h) is False}
def nm(w,hid): 
    h=(w.hulls or {}).get(str(hid)); return h.ship.name if h is not None else str(hid)
def model(hull,make=CAPT):
    h=Harness(hull,make(SamplingPolicy.in_lockstep(600,'notable','urgent'),world=hull),Fake([],when_done=reply("",call("stand_by",until="eight bells"))),save=lambda a,b:None); h.model_name,h.door='fake','runner'; h.start(); return h
def caps(w):
    for h in H(w).values(): h.people.captain
    return {h.ship.name:next(p for p in h.registry.persons() if p.home==str(h.id) and p.id.split(':')[0]=='captain') for h in H(w).values()}
def state(w):
    out=[]
    from freesail.agents.harness import harnesses_of
    hs=[(hull,h) for hull,h in harnesses_of(w)]
    for s,p in caps(w).items():
        mine=[(nm(w,getattr(hull,'id','')),h.station.name,h.agent.state,'visiting' if h.visiting else 'home') for hull,h in hs if h.station.person==p.name]
        out.append(f"{s}'s {p.name}: in {nm(w,p.hull)}/{p.where}"+(f' station {mine}' if mine else ''))
    return ' | '.join(out)
def lost(w):
    return [ (p.name,p.home,p.where) for p in w.registry.persons() if p.hull is None and p.where not in('shore',) and not any(h.dealings.boat.away for h in w.hulls.values())]
def settle(w,hours=1.5,each=None):
    for _ in range(int(hours*60)):
        w.run(60)
        if each: each(w)
        if not any(h.dealings.boat.away for h in w.hulls.values()): break
def athome(w): return all(str(p.hull)==str(p.home) for p in caps(w).values())
def reload(w,road):
    p=tempfile.mktemp(suffix='.json'); replay.save_to_file(w,p,checkpoint=road=='checkpoint')
    if road=='acts': import json; x=replay.replay(json.loads(open(p).read()),ship_factory,road=replay.BY_ACTS); return x,'acts'
    x,r=replay.load_report(p,ship_factory); return x,r.how
