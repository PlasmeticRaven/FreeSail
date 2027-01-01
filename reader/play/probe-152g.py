"""Reads and prints. The player sits at the station, and goes; twice opened; the day after; then the same model. And a captain's station held by a model speaks to the empty one."""
import sys; d0=sys.argv[1]; sys.argv=['x','none',d0]
exec(open('probe-152c.py').read().replace("part,d=sys.argv[1],sys.argv[2]","d=sys.argv[2];part='none'").replace("sys.argv=['x','none',d]",""))
from freesail.agents.seat import seat_player
b=opened(); w=b.g.world
try: p=seat_player(w,'officer',door='console'); both(w); print('   held over',b.h.agent.held_over); p.release('the player goes below') if hasattr(p,'release') else None
except Exception as e: print('   ',type(e).__name__,str(e)[:300]); p=None
print('   player seat has',[n for n in dir(p) if not n.startswith('_')][:30])
try:
    if not b.h.agent.released: say(b,'stand down the officer of the watch')
    b.sit(); print('the player sat there, then the same model:',b.held()); line(b)
except Exception as e: print('   ',type(e).__name__,str(e)[:200])
b=opened(); p=b.save('a'); c=q(lambda:W(b.t,load(p,'checkpoint'),give=False)); c.g.driver.tick(60); p=c.save('b'); e=q(lambda:W(b.t,load(p,'replay'),give=False)); say(e,'you may not work the ship'); e.sit(); print('opened three times, nobody seated between, one thing taken back:',e.held()); line(e)
b=opened(); b.end('close') if False else None; b.sit(); b.end('close'); p=b.save('c'); c=q(lambda:W(b.t,load(p,'checkpoint'),give=False)); say(c,'you may not tack ship'); c.sit(); print('had it again, closed again, one taken back:',c.held()); line(c)
b=opened(); w=b.g.world; c=GameClient('http://localhost:8000','captain',http=b.g.http); x=M.Bridge(c,OTHER_MODEL,wait=0.0,tell_owner=lambda t:None); read_whole(x,x.serve('get_brief',{})); print('a model at the captain station:',x.phase)
for o in ('you may not tack ship','tell the officer: do not wear ship','I have the deck'): r=x.serve('submit_order',{'text':o}); print('   captain model:',o,'->',str(r)[:330].replace('\n',' '))
b.sit(); print('   ',b.held()); line(b)
