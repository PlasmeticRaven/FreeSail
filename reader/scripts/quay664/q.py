import sys,os,re,json,math; sys.path.insert(0,os.getcwd()); M=sys.argv[1]
from pathlib import Path
from tests.test_ports import CARRICK_ROAD,at_anchor_in
from freesail.world.geo import bearing_and_distance as bd,destination
from freesail.world import boats as B
MIN=60
def q(w,*o,n=230,**k):
    for x in o:
        try: e=w.submit(x,**k); print(f'   > {x} -> [{e.kind}] {e.text[:n]}')
        except Exception as ex: print(f'   > {x} -> STOPPED {type(ex).__name__} {ex}')
def log(w,t=0,pat='boat|quay|ashore|aboard|hull|captain',n=200,who='us'):
    for e in w.log:
        if e.tick>=t and re.search(pat,e.kind): print(f'      {who}[{e.tick}] {e.kind}: {e.text[:n]}')
def quay(ship='data/ships/frigate-36.yaml',boat='launch',sunk=False,go=True):
    w=at_anchor_in(CARRICK_ROAD,ship=ship); s=w.own; him=w.people.captain; w.submit(f'go to the {boat}'); w.run(MIN)
    if sunk: s.water.state.tons=1.2*s.water.founder_t(); w.run(2*MIN)
    w.submit('pull for the quay'); b=w.own
    for _ in range(100):
        w.run(MIN)
        if any(e.kind=='boat.at_quay' for e in b.log): break
    if go: q(w,'go ashore')
    return w,s,b,him
def st(w,s,him,b=None): print('     him:',him.hull,him.where,him.aboard,him.port,getattr(him,'ashore_at',None),'| readings of',w.own.id,'| her boat away',s.dealings.boat.away,'errand',s.dealings.boat.errand,'| boats out',[k for k,h in w.hulls.items() if B.is_boat(h)],'| lies for him',getattr(B,'lying_for',lambda *a:None)(w,him) and 1)
