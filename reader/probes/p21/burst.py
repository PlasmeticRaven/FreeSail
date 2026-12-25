# several orders in one reply (one second), as a model gives them: what each answer said, and what the log says 2 s after.  burst.py SHIP COND
import sys,random,collections; sys.path.insert(0,'.')
from freesail.api.session import make_world
from freesail.agents import tools
from tests.test_knowledge import _officer_seated
ship,cond=sys.argv[1:3]; tab=collections.Counter(); shown=0
SETS=[('set the topgallants','brace the yards square'),('set the mainsail','set the topgallants','brace the yards square'),('reef the topsails','brace the yards sharp up','take in the jib'),('take in the topgallants','furl the mainsail','set the jib'),('brace the yards square','set the royals','set the foresail')]
for k,S in enumerate(SETS):
    w=make_world(7+k,f'data/ships/{ship}.yaml'); h=_officer_seated(w); w.run(300); w.submit('you have the deck'); r=w.ship.extra['evolutions']
    if cond=='quarters': w.submit('beat to quarters'); w.run(1200)
    if cond=='wreck':
        from tests.test_mends_126 import _carry_away
        sp=next(s for s in ('main.topgallant_mast','fore.topgallant_mast','main.topmast') if s in w.ship.spars); _carry_away(w,sp); w.run(5); w.submit('clear the wreck'); w.run(60)
    at=len(w.log); inhand=bool(r._spar_work_in_hand()); A=[]
    for o in S:
        n0=r.orders_given(); a=str(tools.call(w,h.station.name,'submit_order',{'text':o})); A.append((o,a,[i for i in r.instances if i.order>n0]))
    w.run(2); L=list(w.log)[at:]; called=any(e.kind=='crew.all_hands' for e in L)
    for o,a,I in A:
        few='Not hands enough' in a; wait=any(i in r.instances and i.waiting and i.waiting_for=='hands' for i in I); beg=any(i.assignment is not None for i in I)
        key=('told few' if few else 'told slow' if 'few hands to spare' in a else 'told nothing','WAITS for hands' if wait else 'begun' if beg else '-','all hands' if called else '','wreck in hand' if inhand else ''); tab[key]+=1
        if not few and wait and not called and shown<4: shown+=1; print('  ',ship,cond,S,'|',o,'|',a[:110],'| log:',[e.text[:110] for e in L if 'ands enough' in e.text][:2])
        if few and not wait: print('   TOLD FEW, NOT SO:',o,a[-120:],[ (e.kind,e.text[:100]) for e in L][:8])
    w.run(600); m=[e for e in w.log if e.kind=='evolution.manned']; giv=collections.Counter(e.text for e in m)
print(ship,cond,dict(tab))
