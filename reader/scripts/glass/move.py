from lib import *
import math
# the enemy runs down on us; a friend lies to beyond; the words are read, a minute and two pass, the order is given in them
for t in (0,60,120,180):
    w=scene([('enemy','frigate','france',30,1.05),('friend','frigate','britain',28,1.25)],settle=60)
    v=w.vessels.find('enemy'); from freesail.world.geo import destination,bearing_and_distance
    its={i['id']:i for i in w.readings['strangers']['items']}; line=its['enemy']['words'].split(':')[0]; 
    for k in range(t):
        b,_=bearing_and_distance(v.position,w.position); v.position=destination(v.position,b,4.1); w.run(1)   # eight knots towards us
    now={i['id']:i['words'].split(':')[0] for i in w.readings['strangers']['items']}
    for o in('beat to quarters',): w.submit(o)
    for form in('give chase to {}','engage {} to starboard'):
        e=w.submit(form.format(line)); d=str(e.data); print(t,'s |',form.format(line),'| now enemy:',now['enemy'][-28:],'friend:',now['friend'][-28:],'->',[x for x in its if f"'{x}'" in d or f'sail:{x}' in d], e.text[:70])
