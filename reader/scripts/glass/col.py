from lib import *
import random,collections
R=random.Random(7); C=collections.Counter(); shown=0
def g(w,o):
    e=w.submit(o); d=str(e.data); m=[v.id for v in w.vessels.vessels if f"'{v.id}'" in d or f'sail:{v.id}' in d]
    return (m[0] if m else ('ASKED' if 'sail answer' in e.text else 'refused')),e.text
for n in range(70):
    o=R.uniform(28,45); d=R.uniform(.3,1.2)
    w=scene([('enemy','frigate','france',o,d,'Renard'),('friend','frigate','britain',o+R.uniform(-2,2),d*R.uniform(.93,1.08),'Active')],settle=5,orders=('beat to quarters','clear for action')); w.run(60)
    its={i['id']:i for i in w.readings['strangers']['items']}
    if len(its)<2: continue
    l={k:i['words'].split(':')[0] for k,i in its.items()}; kind='alike' if l['enemy']==l['friend'] else 'apart'
    j={str(s.feature.modern):s.judged_m for s in w.lookout.sightings}; near=min(('enemy','friend'),key=j.get)
    first=None
    for form in('engage {} to starboard','give chase to {}','lay her aboard: {}'):
        for who in('the frigate on the starboard bow','the French frigate','the Renard'):
            r,t=g(w,form.format(who)); C[(kind,'nearer: '+near,form.split(' {')[0],who,r)]+=1
            if form.startswith('lay') and who=='the French frigate' and r=='friend' and shown<2:
                shown+=1; print('  list:',[i['words'] for i in its.values()]); print('  first asked:',g(w,'lay her aboard: the frigate on the starboard bow')[1]); print('  then:',t); w.run(300); print('  five minutes on, the log:',[e.text[:130] for e in w.log[-4:]])
for k,v in sorted(C.items()): print(k,v)
