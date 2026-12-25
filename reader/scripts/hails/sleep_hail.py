# a brig truly comes within hail of us; an officer standing by in each wording: woken or asleep, and till when
from lib import *
w=hove_to_world()
e=w.world_order('ship: a merchant brig "Nancy" of Britain at 49 29.0 N 5 30.3 W, bound for Falmouth'); assert e.data.get('result')=='done'
w.run(60); p=replay.write_checkpoint(w,Path(tempfile.mktemp(suffix='.ckpt')))
x=load(p); k=0
while not any(e.kind=='sail.within_hail' for e in x.log) and k<120: x.run(60); k+=1
print('within hail at',[ (str(e.ship_time)[11:19],e.text[:90]) for e in x.log if e.kind=='sail.within_hail'][:2],'min',k)
for u in sys.argv[1:] or ('near enough to hail','the enemy nears hail','the enemy inside hail','the enemy within easy hail',"the brig's near hail","the Nancy's inside hail","the brig's nearly within hail",'at hail','a strange brig nears hail','the merchant nears hail','the enemy leaves hail',"the brig's past hail"):
    x=load(p); h=seat(x,officer,(lambda l:(lambda a,b:l.pop() if l else Reply()))([sb(u)])); x.run(2); took=h.agent.standing_by
    said=[str(t.content) for t in h.turns if 'tool_results' in str(t.content)]; s=said[-1] if said else ''
    ev=[getattr(q,'event',None) or q.words for q in h.agent.stand_by.parts] if took else None
    n=len(data(h)); x.run(k*60+120); near=[e.tick for e in x.log if e.kind=='sail.within_hail']; w1=[(t['stamp'],t.get('reason')[:70]) for t in data(h)[n:]]
    print(f'{u!r:34}',ev,'| the sail within hail at',near[:1],'| still asleep' if h.agent.standing_by else '| awake','|',w1[:2]); 
    if ev==['a hail']: print('        told:',s[s.find('Standing by'):][:190]); x.run(7200); print('        next woken',[(t['stamp'],t.get('reason')[:60]) for t in data(h)[n:]][:1])
