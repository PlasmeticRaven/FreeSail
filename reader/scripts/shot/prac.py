# a mark by typed orders, round and double: the lines and the reading; muskets: who they can find; the wordings
import sys,os; sys.path.insert(0,os.getcwd())
from collections import Counter
from tests.test_brains import world_at
N=os.path.basename(os.getcwd())
for c in('round shot','double shot'):
    w=world_at(49.5,-5.5); w.submit('heave to'); w.submit('beat to quarters'); w.run(120); w.submit(f'load with {c}'); w.submit('cast loose the guns'); w.run(120)
    r=[w.submit(t) for t in('engage a mark three cables on the starboard beam','fire as they bear')]; w.run(300)
    print(N,c,[e.text[:150] for e in w.log if e.kind=='action.fired'][:1],{k:v for k,v in [e.data for e in w.log if e.kind=='action.fired'][0].items()})
    for q in('the practice','the guns','practice'):
        e=w.submit(q); print('    ',q,':',' '.join(e.text.split())[:330])
for t in('double shot the guns','load double','double shot the guns with grape','load with grape'):
    w=world_at(49.5,-5.5); print('  ',t,'=>',' '.join(w.submit(t).text.split())[:120])
from freesail.combat import small_arms as SA
w=world_at(49.5,-5.5); w.submit('beat to quarters'); w.run(180); s=w.ship; q=s.extra['quarters']; f=getattr(SA,'exposed_to_musketry',None); a,b=f(s) if f else SA.exposed_men(s,'starboard')
def wh(m):
    for gc in q.crews.values():
        if m in gc.members: return 'gun:'+str(next((s.guns[getattr(g,'id',g)].deck for g in gc.guns if getattr(g,'id',g) in s.guns),None))
    for n,x in q.divisions.items():
        if m in x: return 'div:'+n
    return 'post:'+(m.post or 'none')
print('   muskets: quarterdeck',Counter(map(wh,a)),'others',Counter(map(wh,b)))
