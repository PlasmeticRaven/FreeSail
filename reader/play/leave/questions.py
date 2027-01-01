"""What the officer says, what the captain answers, what each is told of leave, and whether the officer's order then goes. questions.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
base=world([],start='1805-06-12T19:00'); base.submit('set plain sail'); base.run(1500)
STATES=(('neither',()),('deck alone',('Mr Pearce, you have the deck',)),('deck, general',('Mr Pearce, you have the deck','you may work the ship')),('deck, general by tell',('Mr Pearce, you have the deck','tell Mr Pearce you may work the ship')),('general, no deck',('Mr Pearce, you have the deck','you may work the ship','I have the deck')),('leave by name',('you may tack ship',)),('told to',('tell the officer to tack ship',)),('given by going below',('go below',)))
SAID=('Shall I tack, sir?','May I tack ship, sir?','Shall I tack ship now, sir, or wait for the moon?','I am about to tack ship, sir','I propose to tack ship, sir','She wants tacking, sir','It is time to tack ship, sir','The wind is backing, sir','A sail on the larboard bow, sir','All is well on deck, sir')
def run(first,line,ans,order='tack ship'):
    w=replay.trial_copy(base,raising=True); h=seat(w)
    for o in first: 
        e=w.submit(o); assert e.kind!='order.rejected',e.text
    w.submit(f'say to the captain {line}',actor=HIS); h.agent.notices.clear(); e=w.submit(ans); note=e.text.split(ans.split(' ',2)[2])[-1].strip(' .') if e.kind!='order.rejected' else 'REFUSED '+e.text[:90]
    n=[x for x in h.agent.notices if 'leave' in x]; ok,t=his_order(h,order); return note,n,ok,t[:150]
for tag,first in STATES:
    print('\n##',tag)
    for line in SAID:
        for ans in ('tell the officer very well','tell the officer no'):
            note,n,ok,t=run(first,line,ans); print(f"  {line!r:52} {ans[17:]:10} | captain told: {note[:120] or '-'} | officer told: {(n[0][:70]+'...') if n else '-'} | his tack {'GOES' if ok else 'refused: '+t[-75:]}",flush=True)
