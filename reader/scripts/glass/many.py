from lib import *
import random,collections
from freesail.world.geo import destination,bearing_and_distance
R=random.Random(11); w=scene([('enemy','frigate','france',40,0.6),('friend','frigate','britain',45,0.9)],settle=5)
for o in('beat to quarters','clear for action'): w.submit(o)
w.run(600); v=w.vessels.find('enemy'); f=w.vessels.find('friend'); C=collections.defaultdict(collections.Counter)
for n in range(260):
    head=math.degrees(w.ship.heading); d1,d2=R.uniform(.3,2.2),R.uniform(.3,2.2); o1=R.uniform(25,75); o2=o1+R.uniform(-14,14); lag=(0,60,180)[n%3]
    v.position=destination(w.position,head+o1,d1*1852); f.position=destination(w.position,head+o2,d2*1852); w.run(1)
    its={i['id']:i for i in w.readings['strangers']['items']}
    if len(its)<2: continue
    line=its['enemy']['words'].split(':')[0]; same=its['friend']['words'].split(':')[0]==line
    for k in range(lag//20): 
        b,_=bearing_and_distance(v.position,w.position); v.position=destination(v.position,b,4.0*20); w.run(1)
    for verb,form in(('engage','engage {} to starboard'),('chase','give chase to {}')):
        e=w.submit(form.format(line)); d=str(e.data); m=[x for x in('enemy','friend') if f"'{x}'" in d or f'sail:{x}' in d]
        C[(verb,'the two said alike' if same else 'said apart',f'{lag} s old')][m[0] if m else 'refused']+=1
for k in sorted(C): print('  ',k,dict(C[k]))
