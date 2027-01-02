"""V74: the director's doubt of a ship put behind the head and in the open. From a tree's root."""
import sys; sys.path[:0]=["."]
L="/tmp/claude-0/s/189813301343/scratchpad/p68/land"; exec(open(L+"/scene.py").read())
from freesail.world import orders as O
w=game('49 58.2 N 5 14.4 W',heading=180,speed=0,orders=['heave to']); w.run(120)
for at in ('49 58.2 N 5 10.2 W','49 55.0 N 5 18.0 W'): print(at,'|',O._doubt_ship(w,f'ship: a merchant brig "Nova" of Spain at {at}, bound for Falmouth'))
w.world_order('ship: a merchant brig "Nova" of Spain at 49 58.2 N 5 10.2 W, bound for Falmouth'); w.run(120); print('rule for her',has(w,w.vessels.find('Nova')),[e.text for e in w.log if 'ail ho' in e.text])
from freesail.agents import director as D
for name,at in (('Vesta','49 58.2 N 5 10.2 W'),):
    print('the director is answered:',D.direct(w,f'ship: a merchant brig "{name}" of Spain at {at}, bound for Falmouth')[:420],'| on the sea:',w.vessels.find(name) is not None)
