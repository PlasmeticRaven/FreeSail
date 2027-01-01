import random,collections
from lib import *
from freesail.api import sail_keys as K
from freesail.orders import sails
R=random.Random(9); C=collections.Counter()
kinds=[('merchant brig','britain'),('frigate','france'),('cutter','britain'),('corvette','france')]
for i in range(40):
    k,n=R.choice(kinds); off=R.uniform(-60,60); nm=R.uniform(.4,2.5); close=i%2
    s=[('alder',k,n,off,nm),('birch',k,R.choice([n,'france']),off+R.uniform(-3,3) if close else off+R.uniform(-25,25),nm*R.uniform(1.0,1.15) if close else nm*R.uniform(.6,2))]
    w=scene(s,settle=60); ws={x['id']:x['words'] for x in w.readings['strangers']['items']}
    if len(ws)<2: C['one not seen']+=1; continue
    alike='alike' if len(set(ws.values()))==1 else 'apart'
    for v in('alder','birch'):
        try: key=K.key_of(w,v)
        except Exception as e: C[alike,'key err',type(e).__name__]+=1; continue
        for f in('chase {}','make out {}','hail {}','take a bearing of {}'):
            line,g=K.door_order(w,f.format(key))
            if g: C[alike,f,'refused '+g[:18]]+=1; continue
            got=sails.named(w.ship,line); C[alike,f,'hers' if got==[v] else f'OTHER {got}' if got else 'none found']+=1
for k,v in sorted(C.items(),key=str): print(k,v)
