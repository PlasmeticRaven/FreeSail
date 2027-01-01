"""A stated current of two knots to the eastward beside none: how far it sets each hull in an hour. current.py K HOURS"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); H=float(sys.argv[2])
S=[dict(id='medusa',description='frigate',name='Medusa',nation='britain',position='49 50 N 5 05 W',goal='patrolling off the Lizard within 10 miles',intent='keep the station off the Lizard within 10 miles'),
   dict(id='hove',description='merchant brig',name='Hove',nation='britain',position='49 48 N 5 03 W',goal='patrolling off Falmouth within 10 miles',intent='keep the station off the Lizard within 10 miles'),
   dict(id='hope',description='merchant brig',name='Hope',nation='britain',position='49 30 N 6 30 W',goal='bound for 49 30 N 1 00 W'),
   dict(id='friend',description='frigate',name='Friend',nation='britain',position='49 49 N 5 01 W',goal='in company with the ship',under_the_orders_of='the ship'),
   dict(id='nancy',description='merchant brig',name='Nancy',nation='britain',position='50 08.6 N 5 02.0 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait')]
from freesail.world import knowledge
def run(cur):
    w=sea(cur,S); w.run(60); W=lambda o: print('   ',w.world_order(o,source=knowledge.OWNER_SOURCE).text[:150])
    if cur: W('ship "Hove": order heave to')
    else: w.world_order('ship "Hove": order heave to',source=knowledge.OWNER_SOURCE)
    w.submit('go to the launch'); w.submit('lie on your oars'); w.run(60)
    P=lambda: {'the ship':w.first_hull.position,'her launch':w.own.position if w.own is not w.first_hull else None,**{v.name+(' crewed' if v.crew else ' far'):v.position for v in w.sea_vessels.vessels if v.name}}
    a=P(); w.run(int(H*3600)); b=P(); return {k.split()[0] if k not in('the ship','her launch') else k:(k,a[k].offset_to(b.get(k) or next(x for y,x in b.items() if y.split()[0]==k.split()[0]))) for k in a if a[k]},w
x,w0=run(None); y,w1=run((2.0,90.0))
for k in y: print(f'{y[k][0]:16} set to the eastward by the current {(y[k][1][0]-x[k][1][0])/1852:.2f} miles, northward {(y[k][1][1]-x[k][1][1])/1852:.2f}')
