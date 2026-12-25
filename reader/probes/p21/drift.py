# is what the officer is told what the manning then does?  drift.py COND SHIP SEED N   (COND: deck, quarters, wreck, night)
import sys,random,json,collections; sys.path.insert(0,'.')
from freesail.api.session import make_world
from freesail.agents import tools
from tests.test_knowledge import _officer_seated
cond,ship,seed,N=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); rnd=random.Random(seed)
w=make_world(7,f'data/ships/{ship}.yaml'); h=_officer_seated(w); his=h.station.name; w.run(300); w.submit('you have the deck')
if cond=='quarters': print(w.submit('beat to quarters').text[:90]); w.run(1200)
O=['set the topgallants','take in the topgallants','set the royals','take in the royals','set the mainsail','take in the mainsail','set the foresail','take in the foresail','reef the topsails','shake out the reefs','brace the yards square','brace the yards sharp up','take in the jib','set the jib','furl the mainsail','sound the well','trim the sails','take in the topsails','set the topsails','set the spanker','take in the spanker']
runner=w.ship.extra['evolutions']; tab=collections.Counter(); odd=[]
def wreck():
    from tests.test_mends_126 import _carry_away
    if not any(i.evo.id=='clear_wreck' for i in runner.instances):
        spar=next((s for s in ('fore.topgallant_mast','main.topgallant_mast','mizzen.topgallant_mast','fore.topmast') if s in w.ship.spars and s not in done),None)
        if spar: done.append(spar); _carry_away(w,spar); w.run(5); e=w.submit('clear the wreck'); print('  wreck',spar,e.text[:120]); w.run(120)
done=[]
for n in range(N):
    if cond=='wreck': wreck()
    o=rnd.choice(O); at=len(w.log); inhand=bool(runner._spar_work_in_hand()); a=str(tools.call(w,his,'submit_order',{'text':o})); w.run(2); L=list(w.log)[at:]
    if 'not carried out' in a.lower(): w.run(rnd.choice((3,60))); continue
    waits=[e for e in L if e.kind=='evolution.waiting' and 'ands enough' in e.text]; called=any(e.kind=='crew.all_hands' for e in L); manned=[e for e in L if e.kind=='evolution.manned']; short=[e for e in L if e.kind=='evolution.short_handed']
    said='few' if 'Not hands enough' in a else 'slow' if 'few hands to spare' in a else '-'; was='all hands' if called else 'waits' if waits else 'short' if short else '-'
    tab[(said,was,'manned at once' if manned else '')]+=1
    if (said=='few')!=(was=='waits') and was!='all hands' or manned: odd.append((w.clock.tick,o,'wreck in hand' if inhand else '',a[-190:],[(e.kind,e.text[:130]) for e in L if e.kind.startswith(('evolution.','quarters','crew','action'))][:5]))
    w.run(rnd.choice((1,1,3,3,20,60,200)))
print(cond,ship,seed,dict(tab)); m=[e for e in w.log if e.kind=='evolution.manned']; print('  manned lines',len(m))
for x in odd[:5]: print('  ODD',x)
print('odd',len(odd))
