"""An urgent line while the captain sleeps, the deck his officer's, and not. urgent.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
base=world([],start='1805-06-12T14:00'); base.submit('how am I'); base.submit('heave to'); base.run(8*3600)
for first in (('turn in',),('go below','I have the deck','turn in')):
    w=replay.trial_copy(base,raising=True); h=seat(w); w.__dict__['_n']=len(list(w.log)); hear(w)
    for o in first: cap(w,h,o)
    w.run(900); e=w.world_order('aboard: the boat stove',source=knowledge.OWNER_SOURCE); print('  world:',e.text[:120]); w.run(2); news(w); print('     ',st(w,h)); cap(w,h,'I have the deck')
