"""A ship never in sight, named by the captain: what the answers give away. unseen.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
a=dict(id='nancy',description='merchant brig',name='Nancy',nation='britain',position='50 08.35 N 5 04.0 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait')
b=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 20.0 N 5 04.0 W',goal='bound for 49 00 N 5 00 W')
w=game('50 09.1 N 5 02.2 W',ships=[a,b],orders=['let go the best bower'],wind=(270,8)); w.run(120); print(seen(w))
for n in ('Nancy','Renard'):
    for o in (f'send the boat to the {n}',f'keep station two cables astern of the {n}',f'hail the {n}',f'give chase to the {n}',f'the bearing of the {n}',f'make out the {n}'): say(w,o)
w.submit('go to the launch'); w.submit('give way')
for n in ('Nancy','Renard'): say(w,f'pull for the {n}')
