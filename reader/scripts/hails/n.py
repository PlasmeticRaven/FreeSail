from lib import *
import lib; lib.CREWED=lib.CREWED.replace("49 30.2 N 5 30 W","49 30.05 N 5 30 W")
P=print
LARK='ship: a cutter "Lark" of Britain at 49 30.2 N 5 30.0 W, bound for Falmouth, intent: bound for Falmouth'
ck=make("crewed",(LARK,'ship "Lark": order heave to for a watch'))
who,dest,until=sys.argv[1],sys.argv[2],sys.argv[3]   # model|game, Amazon|Lark, director's stand-by
w=load(ck); v=w.vessels.find("Nancy"); told=[]; A=K.station_world(w,"Nancy")[1]; h=None
if who=='model':
    q=[]
    def act(last,_t):
        wd=str(last.get('word') or ''); s=str(last.get('reason') or '')+str(last.get('heard') or '')+wd
        if 'GO' in wd and 'g' not in q: q.append('g'); return reply("",call("submit_order",text=f"send the boat to the {dict(Lark='cutter').get(dest,dest)} with the captain"))
        if 'HOME' in wd and 'h' not in q: q.append('h'); return reply("",call("submit_order",text="return to the ship"))
        if 'SPEAK' in wd: return reply("",call("submit_order",text='say to the captain: a fine ship you have, sir'))
        return Reply()
    h=seat(A,captain,act); w.run(2)
man=A.people.captain; P('her captain:',man.name)
def where(): return f"hull {man.hull} {man.where} aboard={man.aboard}"
dh=director(w,until)
def probe(label):
    P(f'-- {label} [{clock(w)}] {where()}', 'visiting' if h is not None and h.visiting else '')
    if not dh.agent.standing_by: again(w,dh,until)
    at=w.clock.tick; k=len(A.log); e=w.submit('hail the Nancy: what ship is that?'); w.run(4)
    P('   hail:',e.text[:190])
    if h is not None: P('   his turns:',[str(x.get('reason'))[:90] for x in woke(h,at)])
    P('   director:',[(x.get('reason')[:80],(x.get('word') or '')[-230:-150]) for x in woke(dh,at)])
    for t in('the captain of the Nancy',"the Nancy's captain",man.name):
        P(f'   say as {t}:',str(D.direct(w,f'say as {t}: "Good day."',by='the test'))[:170])
    w.run(2)
probe('at home')
if who=='model': h.add_word('GO','a word'); w.run(3); P('  going:',[e.text[:200] for e in list(A.log)[-6:] if 'boat' in e.text][:2])
else: P('  sent:',w.world_order(f'ship "Nancy": order send the boat to the {dest} with the captain').text[:200])
gone=False
for i in range(40):
    w.run(60)
    if not gone and str(man.hull)!=str(A.id): gone=True; probe('on the way')
    if man.where!='boat' and man.hull not in(None,'',A.id) and str(man.hull) in(w.own.id,w.vessels.find('Lark').id): break
probe('aboard the '+dest)
if h is not None:
    n=len(w.log); h.add_word('SPEAK','a word'); w.run(5); P('   he speaks there:',[e.text[:150] for hh in w.hulls.values() for e in list(hh.log) if e.tick>w.clock.tick-6 and 'fine ship' in e.text][:3])
    at=w.clock.tick; w.submit('say to the visitor: you are welcome, sir'); w.submit(f'say to {man.name}: you are welcome, sir'); w.run(4); P('   spoken to, his turns:',[(str(x.get('reason'))[:70],str(x.get('word') or x.get('heard'))[:120]) for x in woke(h,at)])
    at=w.clock.tick; e=w.submit('hail the Lark: who is aboard you?'); w.run(4); P('   the Lark hailed:',e.text[:150],'| his turns:',[str(x.get('reason'))[:110] for x in woke(h,at)],'| director:',[x.get('reason') for x in woke(dh,at)])
    h.add_word('HOME','a word'); w.run(3)
    P('   home order:',[e.text[:140] for hh in w.hulls.values() for e in list(hh.log)[-6:] if 'return' in e.text][:2])
else:
    for t in('return to the ship','send the boat to the Amazon for the captain','recall the boat'):
        P('  home:',w.world_order(f'ship "Nancy": order {t}').text[:200]); w.run(5)
for i in range(40):
    w.run(60)
    if str(man.hull)==str(A.id) and man.where!='boat': break
probe('home again'); w.run(120); probe('two minutes after')
