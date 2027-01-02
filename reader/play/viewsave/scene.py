"""The scene the plays here share (road.yaml, the `tender` scenario with a frigate more): the Amazon at anchor in Brixham road, the frigate Juno and the cutter Raven at anchor two cables off. Run from a worktree's top. Reads, orders and prints."""
import sys; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
from freesail.world import knowledge, crews as K
from freesail.core import replay
from freesail.api.session import ship_factory
def W(w,o,show=True):
    e=w.world_order(o,source=knowledge.OWNER_SOURCE); r=e.data.get('result')
    if show: print('  world:',o,'->',r,'|',e.text[:260]); return e
def scene(name='Juno',nation='britain',company=True,f=None,alone=False):
    import tempfile,os; s=open(K_+'/road.yaml').read().replace('NATION',nation); s=''.join(l for l in s.splitlines(True) if 'under the orders of the ship' not in l and not l.startswith('world_orders:')) if alone else s
    t=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); t.write(s); t.close()
    try: sf=load_scenario(t.name); w=make_scenario_world(sf); begin(w,sf)
    finally: os.unlink(t.name)
    w.run(300)
    if company: W(w,f'squadron: "the road" of Britain under the ship with the {name}, keep the road')
    w.run(300); h=K.station_world(w,name)[1]; assert not h.vessel.done; return w,h
def hands(h): return len(h.ship.extra['crew'].sailors)
def marks(h): return {k:len(h.dealings.hands_here_of(k)) for k in getattr(h.dealings,'hands_of',{})} if hasattr(type(h.dealings),'hands_of') else None
def count(w,h,tag=''):
    o=w.players; b=o.dealings.boat; n=len(b.hands)+sum(len(x[0]) for x in b.loads)
    print(f'   [{w.clock.tick}] {tag} ours {hands(o)} marked {marks(o)} | {h.ship.name} {hands(h)} marked {marks(h)} | in our boat or told off {n} | boat {"away, "+b.phase if b.away else "home"} | all {hands(o)+hands(h)+n}')
def say(w,o,h=None):
    if h is None: e=w.submit(o)
    else:
        with w.as_hull(h): e=w.submit(o)
    print(f'  [{w.clock.tick}] {"" if h is None else h.ship.name+": "}> {o} -> {e.kind} | {e.text[:420]}'); return e
def home(w,lim=9000):
    t=w.clock.tick
    while w.players.dealings.boat.away and w.clock.tick-t<lim: w.run(30)
def told(h,since=0,kinds=('company','person','boat','people')): 
    for e in h.log:
        if e.tick>=since and e.kind.startswith(kinds): print('     ',h.ship.name,e.tick,e.severity.name,e.kind,e.text[:300])
