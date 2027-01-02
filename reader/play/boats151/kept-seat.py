"""690. A stand-in officer seated aboard; she founders with the captain aboard (or ashore) and is kept; the officer stands by until a bell. Is the station woken, and how often is it asked. kept-seat.py K DIR aboard|ashore bell|minutes|none [captain: the stand-in is her captain, the player's own person] [leave: woken, it takes itself out of her by its own orders] [save: as it stands by, by three roads]"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply; from freesail.agents.agent import officer,captain
w,j=scene(alone=True,company=False); f=w.first_hull; turns=[]
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
if A[3]=='ashore': say(w,'go ashore')
bid=['go to the launch','give way','steer east'] if 'leave' in A else []; told=[]
def act(last,_t):
    s=last if isinstance(last,dict) else {}; res='tool_results' in s
    if not res: turns.append((w.clock.tick,str(s.get('reason') or '')[:120],''))
    belled=any('ells' in x[1] and x[0]>1870 for x in turns)
    if belled and bid: told.append((w.clock.tick,bid[0])); return reply('',call('submit_order',text=bid.pop(0)))
    if A[4]=='none': return reply('') if res else reply('',call('submit_order',text='where am I'))
    if res and not (belled and 'leave' in A and not told[-1:]==['done']): return reply('')
    if belled and told: told.append('done')
    return reply('',call('stand_by',until='an urgent event' if belled else {'bell':'five bells','minutes':'30 minutes'}[A[4]]))
h=Harness(f,(captain if 'captain' in A else officer)(SamplingPolicy.in_lockstep(1200,'notable','urgent'),world=w),Fake([act],loop=True),save=lambda _w,_y: None); h.model_name,h.door='the fake','runner'; h.start()
while not f.ship.extra.get('foundered'): w.run(10)
t=f.ship.extra['foundered']; print('foundered',t,at(w)); w.run(60)
L=lambda x,to:{i.id:[(e.tick,e.kind,e.text) for e in i.log if e.tick<=to] for i in x.hulls.values()}
if 'save' in A:
    w.run(1200); g=O/'seat.json'; replay.save_and_say(w,g); mark=w.clock.tick; ref=L(w,mark)
w.run(3*3600+t-w.clock.tick)
if 'save' in A:
    for r in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try: c=replay.load_report(g,ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(g)),ship_factory,road=r); print('SAVE',r,'the same at the save',L(c,mark)==ref,'tick',c.clock.tick,mark); c.run(4000); print('    its bells written since',[e.tick for e in c.first_hull.log if e.kind=='clock.bell' and e.tick>t])
        except Exception as z: print('SAVE',r,'REFUSED',type(z).__name__,str(z)[:200])
print('ITS ORDERS',told,'| at the end',at(w),'| gone',f.__dict__.get('gone_from_the_sea'),'followed',w.followed)
print('turns',[x for x in turns if x[0]>t-700]); print('standing by',h.agent.standing_by,'released',h.agent.released,getattr(h.agent,'released_reason',None),'| her bells since',[(e.tick,e.text) for e in f.log if e.kind=='clock.bell' and e.tick>t][:8])
print('AGENT LINES'); [print('  ',e.tick,e.kind,e.text[:200]) for e in f.log if e.kind.startswith('agent') and e.tick>=t-100][:25]; print('ended well')
