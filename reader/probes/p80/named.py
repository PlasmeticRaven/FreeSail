"""V80: a brig hailed close aboard by night, her name learnt, then two miles off with her light alone in sight, struck there or not: the orders by her name; and how near a hail still goes by night. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.world.geo import destination
from freesail.world import signals as S
for far,struck in ((2.0,False),(2.6,False),(2.0,True)):
    her=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 51.7 N 5 20.0 W',goal='bound for 49 40 N 5 20 W',colours='shown')
    w=game('49 51.0 N 5 20.0 W',heading=90,speed=0,start='1805-06-12T22:40',ships=[her],orders=['heave to'],cap=1); w.run(60); v=w.vessels.find('Renard'); S.vessel_locker(v).lights='stern lantern'
    def at(m): p=destination(w.position,0.0,m*1852); v.position=p
    at(0.2); w.run(60); at(0.2); print('==',far,'struck' if struck else '','| hailed at 2 cables:',w.submit('hail the brig').text[:150])
    at(0.2); w.run(60)
    for _ in range(3): at(far); w.run(60); v.struck=struck
    at(far); print('  in sight:',w.submit('what is in sight').text[:110])
    for o in ('hail the Renard','send the boat to the Renard','take possession of the Renard','take possession','pull for the Renard','engage the Renard','the prizes'): print('  ',o,'|',w.submit(o).text[:200]); at(far)
