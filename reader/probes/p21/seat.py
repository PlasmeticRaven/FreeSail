# the PLAYER at the officer's station (no model anywhere): is the log what it was?
import sys,hashlib; sys.path.insert(0,'.')
from freesail.api.session import make_world
from freesail.agents.seat import PlayerSeat
w=make_world(7,'data/ships/cutter.yaml'); w.run(300); s=PlayerSeat(w); w.submit('you have the deck')
print('deck',s.agent.deck, 'actor',s.order_actor)
for o in ('sound the well','set the mainsail','set the topgallants','brace the yards square'): e=s.submit(o); print('  %-28s | %s'%(o,e.text[:140]))
w.run(900); L=[e for e in w.log]; print('lines',len(L),'digest',w.log.digest()); print([ (e.tick,e.text,e.data) for e in L if e.kind=='evolution.manned'])
