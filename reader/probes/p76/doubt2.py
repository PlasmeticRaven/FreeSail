"""V76: the director puts a ship on either side of the Lizard, far, near, high over low land, by day and thick; what the rule has of her then. From a tree's root."""
import sys; sys.path[:0]=["."]
L="/tmp/claude-0/s/189813301343/scratchpad/p68/land"; exec(open(L+"/scene.py").read())
from freesail.agents import director as D
def go(here,places,**k):
    for n,at in enumerate(places):
        w=game(here,heading=180,speed=0,orders=['heave to'],**k); w.run(120); name=f'Nova{n}'
        r=D.direct(w,f'ship: a merchant brig "{name}" of Spain at {at}, bound for Falmouth'); v=w.vessels.find(name); d=r.startswith('Doubted')
        if v is None: r2=D.direct(w,f'ship: a merchant brig "{name}" of Spain at {at}, bound for Falmouth [reason: to see]'); v=w.vessels.find(name)
        w.run(60); print(at,'DOUBTED' if d else r[:60],'| miles',round(nm(w.position,v.position),1) if v else None,'| the rule',has(w,v) if v else r2[:80],'| hailed',any('ail ho' in e.text for e in w.log),flush=True)
print('west of the Lizard'); go('49 58.2 N 5 14.4 W',('49 58.2 N 5 10.2 W','50 00.0 N 5 08.0 W','49 55.0 N 5 18.0 W','49 54.0 N 5 11.0 W','49 20.0 N 5 14.0 W'))
print('east of it'); go('49 58.2 N 5 09.5 W',('49 58.2 N 5 14.4 W','50 00.5 N 5 17.0 W','49 56.0 N 5 06.0 W'))
print('the Dodman neck, anchored inside'); go('50 12.95 N 4 51.42 W',('50 14.6 N 4 46.3 W','50 13.2 N 4 46.75 W','50 11.0 N 4 46.8 W'))
