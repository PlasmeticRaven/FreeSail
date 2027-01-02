"""690. A stand-in officer seated aboard; she founders with the captain aboard (or ashore) and is kept; the officer stands by until a bell. Is the station woken, and how often is it asked. kept-seat.py K DIR aboard|ashore bell|minutes|none [captain: the stand-in is her captain, the player's own person]"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply; from freesail.agents.agent import officer,captain
w,j=scene(alone=True,company=False); f=w.first_hull; turns=[]
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
if A[3]=='ashore': say(w,'go ashore')
def act(last,_t):
    s=last if isinstance(last,dict) else {}; turns.append((w.clock.tick,str(s.get('reason') or '')[:120],str(s.get('words') or s.get('you') or '')[:0]))
    return reply('',call('stand_by',until='an urgent event' if 'bells' in turns[-1][1] else {'bell':'five bells','minutes':'30 minutes'}[A[4]])) if A[4]!='none' else reply('',call('submit_order',text='where am I'))
h=Harness(f,(captain if 'captain' in A else officer)(SamplingPolicy.in_lockstep(1200,'notable','urgent'),world=w),Fake([act],loop=True),save=lambda _w,_y: None); h.model_name,h.door='the fake','runner'; h.start()
while not f.ship.extra.get('foundered'): w.run(10)
t=f.ship.extra['foundered']; print('foundered',t,at(w)); w.run(3*3600)
print('turns',[x for x in turns if x[0]>t-700]); print('standing by',h.agent.standing_by,'released',h.agent.released,getattr(h.agent,'released_reason',None),'| her bells since',[(e.tick,e.text) for e in f.log if e.kind=='clock.bell' and e.tick>t][:8])
print('AGENT LINES'); [print('  ',e.tick,e.kind,e.text[:200]) for e in f.log if e.kind.startswith('agent') and e.tick>=t-100][:25]; print('ended well')
