"""The narrowing: a held person who stands in another ship, moved by `comes aboard`. held-visitor.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
from freesail.agents import Harness, SamplingPolicy, reply; from freesail.agents.fake import Fake; from freesail.agents import agent as AG
from freesail.world import orders as WO
def seat(h,k): st=getattr(AG,k)(SamplingPolicy.in_lockstep(600,'notable','urgent'),10**6,world=h); x=Harness(h,st,Fake([reply('')],loop=True)); x.start(); return x
def held(w): return [t[:2] for t in WO.held_stations_everywhere(w) if t[2]=='a model']
def go(title,mk,forms):
    for f in forms:
        w,p=mk(); print(title,p.name,'stands in',p.hull,p.where,'held',held(w)); W(w,f'person: "{p.name}" {f}'); w.run(1500); print('     25 min on: in',p.hull,p.where,'held',held(w))
def theirs():
    w,j=scene(); x=seat(j,'officer'); w.run(5); p=next(q for q in j.people.all if 'first lieutenant' in q.role); 
    with w.as_hull(j): e=w.submit(f'send the boat to the Amazon with {p.name}')
    if e.kind=='order.rejected': print('   ',e.text[:200])
    for k in range(50): w.run(30)
    return w,p
def ours():
    w,j=scene(); x=seat(w.players,'officer'); w.run(5); p=w.people.find('the first lieutenant'); e=w.submit(f'send the boat to the Juno with {p.name}')
    if e.kind=='order.rejected': print('   ',e.text[:200])
    for k in range(50): w.run(30)
    return w,p
go('HERS aboard us:',theirs,('comes aboard the Juno','comes aboard the Amazon','goes to the hold','goes ashore','goes aboard the Juno by the boat'))
go('OURS aboard her:',ours,('comes aboard the Amazon','comes aboard','goes to the hold'))
