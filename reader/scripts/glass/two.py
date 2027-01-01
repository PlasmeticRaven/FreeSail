from lib import *
def g(w,o):
    e=w.submit(o); d=str(e.data); m=[v.id for v in w.vessels.vessels if f"'{v.id}'" in d or f'sail:{v.id}' in d]; print('  ',o,'->',m[0] if m else '-','|',e.text[:300])
print('## two enemies alike in every word: can either be fought by words? and one struck beside one not')
done=0
import random
R=random.Random(5)
for k in range(60):
    d=R.uniform(.5,1.6); nm=R.uniform(.9,1.1); o=R.uniform(28,42)
    if done: break
    w=scene([('one','frigate','france',o,d,'Renard'),('two','frigate','france',o+.5,d*nm,'Belette')],settle=5,orders=('beat to quarters','clear for action')); w.run(60)
    its=[i['words'].split(':')[0] for i in w.readings['strangers']['items']]; pass
    if its[0]!=its[1]: continue
    done=1
    for x in('the frigate','the French frigate',its[0]):
        g(w,f'engage {x} to starboard'); g(w,f'lay her aboard: {x}')
    for o in('engage the nearer frigate to starboard','engage the nearest frigate to starboard','engage the first to starboard','engage the Renard to starboard','engage her to starboard','lay her aboard'): g(w,o)
    v=w.vessels.find('one'); v.struck=True; print(' -- the first has struck'); 
    for o in('engage the frigate to starboard','lay her aboard: the frigate','lay her aboard: the French frigate','lay her aboard: the Belette'): g(w,o)
    v.struck=False; w.vessels.find('two').struck=True; print(' -- the second has struck')
    for o in('engage the frigate to starboard','lay her aboard: the frigate','lay her aboard: the French frigate'): g(w,o)
