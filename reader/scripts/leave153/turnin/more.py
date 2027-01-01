from lib import *
from lib import _officer_seated
from freesail.world.needs import needs_of
def tired(w): w.needs.take_in_hand(w.people.captain); needs_of(w.people.captain).awake_h=18.0
def p(w,*o):
    for x in o: print('  ',x,'->',w.submit(x).text[:170]); w.run(2)
print('## three more with nobody seated'); 
for o in(('sleep in the cabin',),('go to sleep',),('go aloft','turn in below'),('go to the hold','sleep'),('go to bed',),('draft a book called Night: at sunset take in the royals','sleep')):
    w=world_at(); tired(w); p(w,*o)
print('## not the captain: the officer and another man turn in')
w,h=seated('you have the deck'); tired(w); p(w,'sleep'); 
w,h=seated(); e=w.submit('sleep',actor=HIS); print('   officer sleeps:',e.text[:200],h.agent.deck)
print('## officer sick, asleep; then well again'); 
for how in('sick','asleep'):
    w,h=seated(); tired(w); q=w.stations.holder(OFFICER)
    if how=='sick': q.sick=True
    else: w.needs.take_in_hand(q); needs_of(q).asleep='below'
    p(w,'sleep'); print('     deck',h.agent.deck); q.sick=False; needs_of(q).asleep=''; w.run(600); print('     well again, captain still below: deck',h.agent.deck); p(w,'come on deck','go below'); print('     deck',h.agent.deck)
print('## my old must on a yes, a few'); 
for a,y in(('is it too dark to tack ship?','yes'),('may I tack ship?','aye'),('should I tack ship?','yes'),('can I tack ship?','yes')):
    w,h=seated(); w.submit('ask the captain '+a,actor=HIS); e=w.submit('tell the officer '+y); print('  ',a,y,'->',leaves(h),'|',[x.text for x in w.log][-1][:180])
