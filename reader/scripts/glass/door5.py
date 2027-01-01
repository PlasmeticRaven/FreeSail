from lib import *
from freesail.api import sail_keys as K
import random,collections
C=collections.Counter(); ex={}
R=random.Random(4)
for n in range(36):
    o=R.uniform(28,45); d=R.uniform(.3,1.2); f=R.choice([1.02,1.3,1.7,2.5])
    near=('enemy','frigate','france',o,d); far=('friend','frigate','britain',o+R.uniform(-4,4),d*f)
    if n%2: near,far=('enemy','frigate','france',o,d*f),('friend','frigate','britain',o+R.uniform(-4,4),d)
    w=scene([near,far],settle=5,orders=('beat to quarters','clear for action')); w.run(60)
    its={i['id']:i['words'] for i in w.readings['strangers']['items']}
    if len(its)<2: C['skip']+=1; continue
    key=K.key_of(w,'enemy')
    if len(sys.argv)>1:
        from freesail.combat.guns import battery_of
        battery_of(w.ship).target='friend'
    for form in('engage {} to starboard','lay her aboard: {}','chase {}','make out {}'):
        if len(sys.argv)>1: battery_of(w.ship).target='friend'
        line,g=K.door_order(w,form.format(key))
        if g: r='door refuses'; t=g
        else:
            e=w.submit(line); d_=str(e.data); m=[x for x in('enemy','friend') if f"'{x}'" in d_ or f'sail:{x}' in d_]; t=line+' => '+e.text
            r=('ASKED' if 'sail answer' in e.text else 'refused') if e.kind=='order.rejected' else (m[0] if m else '?')
        C[(form,r)]+=1; ex.setdefault((form,r),t[:420])
for k,v in sorted(C.items(),key=str): print(k,v)
for k,v in ex.items():
    if k[1] not in('enemy',): print(k,v)
