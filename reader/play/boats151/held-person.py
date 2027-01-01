"""S-A's two musts and the narrowing: a person whose station is held, moved by every form of the director's; a visitor whose own ship is gone. held-person.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
from freesail.agents import Harness, SamplingPolicy, reply; from freesail.agents.fake import Fake; from freesail.agents import agent as AG
from freesail.world import orders as WO
pol=lambda: SamplingPolicy.in_lockstep(600,'notable','urgent')
def seat(h,k): st=getattr(AG,k)(pol(),10**6,world=h); x=Harness(h,st,Fake([reply('')],loop=True)); x.start(); return x
def at(p): return f'{p.name}: hull {p.hull}, {p.where}, aboard {p.aboard}'
FORMS=['goes to the hold','goes on deck','to the cabin','goes aboard the {other} by the boat','comes aboard the {other}','comes aboard the {own}','leaves the ship at Torbay','goes ashore','ashore at Torbay','aboard in the hold']
def which(hull,own,other,kind):
    for f in FORMS:
        w,j=scene(); h=j if hull=='juno' else w.players; x=seat(h,kind); w.run(5)
        held=[t for t in WO.held_stations_everywhere(w) if t[2]=='a model' and t[1]]
        p=next(q for q in h.people.all if any(q is h.stations.holder(t[0]) for t in held) )
        print('  ',at(p)); o=f'person: "{p.name}" '+f.format(own=own,other=other); W(w,o); w.run(1500); print('      25 minutes on:',at(p),'| held still',[t[:2] for t in WO.held_stations_everywhere(w) if t[2]=='a model'])
import contextlib,io
def quiet(f,*a):
    b=io.StringIO()
    with contextlib.redirect_stdout(b): f(*a)
    print('\n'.join(l[:330] for l in b.getvalue().split('\n') if 'squadron' not in l))
print("== the Juno's officer, held"); quiet(which,'juno','Juno','Amazon','officer'); print('== our officer, held'); quiet(which,'ours','Amazon','Juno','officer')
