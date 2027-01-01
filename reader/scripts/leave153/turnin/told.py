from lib import *
from freesail.world.needs import needs_of
def tired(w): w.needs.take_in_hand(w.people.captain); needs_of(w.people.captain).awake_h=18.0
import re
for o in('sleep','go below','you have the deck'):
    w,h=seated(); tired(w); n0=len(h.turns); w.submit(o); w.run(700); print('##',o)
    for i,t in enumerate(h.turns):
        c=str(t.content)
        for m in re.finditer(r'.{60}(gives you the deck|you have the deck).{120}',c,re.S): print('  turn',i,'after' if i>=n0 else 'before',getattr(t,'role',''),'|',m.group(0).replace('\n',' '))
    print('   decks in log:',[e.text for e in w.log if e.text.startswith('[officer of the watch] The deck')])
for how in('sick','asleep','paused'):
    w,h=seated(); tired(w); p=w.stations.holder(OFFICER)
    if how=='sick': p.sick=True
    if how=='asleep': w.needs.take_in_hand(p); needs_of(p).asleep='below'
    if how=='paused': w.submit('pause the officer of the watch'); h.agent.paused=True
    print('##',how,w.submit('sleep').text[:150],h.agent.deck); w.submit('come on deck'); print('    up again; back below well:',end=' ')
    p.sick=False; needs_of(p).asleep='' ; h.agent.paused=False; print(w.submit('go below').text,h.agent.deck)
