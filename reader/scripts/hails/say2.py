# every way I can think of to say 'a sail within hail', and what each is taken for, officer and director; then what the woken/slept is when a sail comes within hail
from lib import *
from freesail.core.events import Severity
import itertools
who=['a sail','a ship','the brig','the Nancy','she','the stranger','a strange sail','the chase','a vessel','the two brothers','any ship','we','the enemy','the other ship','a ship of war','the frigate','his ship','somebody']
v1=['within hail','is within hail','comes within hail','within hail of us','in hail','into hail','is in hail','at hailing distance','in hailing range','comes into hailing range','within easy hail','within close hail','near enough to hail','close enough to hail us','near enough to be hailed','can be hailed','can hail us','could be hailed','may be hailed','is to be hailed','to hail','to be hailed','ready to be hailed','reaches hail','reaches hailing distance','nears hail','nears hailing distance','closes to hail','closes to hailing distance','comes up to hail','comes to hail','has come within hail','will be within hail','just within hail','well within hail','inside hail','under hail','by hail','on hail','at hail','hails','hailing','is hailing','hailable','is hailable','is hailed','for hail','for a hail','with hail','close to hail','near to hail','for hailing','is close for hailing','within a hail','within the hail','within our hail','within hail distance','at hail range','comes to our hail','comes under our hail','drops within hail','has us in hail','has hail of us','made within hail',"'s hail",'is spoken','spoken','close enough to be spoken','near enough to speak','within speaking distance','within speaking trumpet','within the trumpet','at the trumpet','within four cables','close aboard']
free=['within hail','in hail','hailing distance','hailing range','hail range','hail distance','the hailing distance','a hailing distance','the hailing range','a hail distance','within hailing distance','at hail','to hail','near hail','close hail','easy hail','hail in reach','a hail in reach','hail possible','hail possible with the brig','a hail possible','a hail can be made','a hail may be made','a hail can be given','a hail can be heard','when we can hail','when I can hail her','as soon as we can hail','when we could hail her','when we may hail her','able to hail','able to hail her','when we are able to hail','time to hail','time to hail her','ready to hail','a chance to hail','a chance to hail her','the first hail possible','until hail','until hailing','until hailable','until in hail','until within hail','until we hail','until we hail her','until she is hailed','when to hail','we hail the brig','our hail','our hail to the brig','hail of the brig','a hail of the brig','a hail to the brig','the hail of her','in the hail','in a hail','in our hail','of hail','for hail',"the brig's hail","a sail's hail",'a sail within hail or eight bells','a sail within hail or 10 minutes','a sail within hail or a hail','eight bells or a sail within hail','a hail or a sail within hail','a hail or eight bells','a sail sighted within hail','a sail sighted or within hail','a sail in sight within hail','a hail or in hail','a hail or within hail','a hail or 2 cables','the brig within 2 cables or a hail','within hail or a sail lost','the next sail within hail','the first sail within hail','another sail within hail','a new sail within hail','no sail within hail','a sail within hail of the Lark']
out={}
w=load(make()); dh=director(w,"a watch"); oh=told_officer(w); w.run(1)
def ask(h,u):
    h.stand_by('a watch'); s=str(h.stand_by(u))
    return s if s.startswith('Standing by') else None
alls=list(dict.fromkeys(free+[(a+b) if b.startswith("'s") else f'{a} {b}' for a in who for b in v1]))
rows=[]
for u in alls:
    s=ask(oh,u); d=ask(dh,u); parts=lambda h: [getattr(p,'event',None) or getattr(p,'words','') for p in (getattr(h.agent.stand_by,'parts',None) or [h.agent.stand_by])]
    s2=ask(oh,u); ev=parts(oh) if s2 else None; ask(dh,u); de=parts(dh) if d else None
    rows.append((u,ev,de,s))
from collections import Counter
print(len(rows),Counter(str(r[1]) for r in rows))
for u,ev,de,s in rows:
    if u in free: print(f'  {u:42} officer {ev} director {de}')
print('--- by verb, for each subject that is taken as something but a sail within hail')
by={}
for u,ev,de,s in rows:
    if u in free or not ev: continue
    if ev!=['a sail within hail']: 
        v=next(b for b in sorted(v1,key=len,reverse=True) if u.endswith(b)); by.setdefault((v,str(ev)),[]).append(u)
for k,l in by.items(): print('  ',k,len(l),l[:3])
print('--- refused verbs'); ref=Counter(); 
for u,ev,de,s in rows:
    if u not in free and not ev: ref[next(b for b in sorted(v1,key=len,reverse=True) if u.endswith(b))]+=1
print(ref)
print([r[0] for r in rows if r[0].startswith('the two brothers') and not r[1]][:6]); print(rows[0][3]); print(ask(dh,'a hail')); print(ask(dh,'a hail or eight bells')); print(ask(oh,'near enough to hail')); print(str(oh.stand_by('a hail missed'))[:700])
