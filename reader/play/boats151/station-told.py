"""A scripted officer seated in the first ship, sampled every ten minutes; she founders with the captain in her launch. When and how is the station told? station-told.py K DIR"""
import sys; A=sys.argv[:]; sys.argv=[A[0],A[1],A[2],'none']; src=open(A[1]+'/boat-alone.py').read().split("def adrift()")[0]; exec(src)
from freesail.agents.harness import Harness; from freesail.agents.agent import SamplingPolicy, officer as officer_station; from freesail.agents.fake import Fake; from freesail.agents.model import Reply
w,j=scene(alone=True,company=False); told=[]
def act(s,turns): told.append((w.clock.tick,str(s)[-500:])); return Reply(text='Aye.')
h=Harness(w.first_hull,officer_station(SamplingPolicy.in_lockstep(300,'notable','urgent'),world=w,patience_s=10**7),Fake([act],loop=True)); h.start()
for k in range(900): w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
[say(w,o) for o in ('go to the launch','give way','steer east')]; w.run(360); say(w,'lie on your oars'); f=w.first_hull; was=None
for k in range(90):
    w.run(20); now=(bool(f.ship.extra.get('foundered')),f.__dict__.get('gone_from_the_sea'),h.agent.released,len(told),list(h.agent.notices))
    if was and now[:3]!=was[:3]: print('  ',w.clock.tick,'foundered/gone/released/times sampled/notices',now)
    if now[2] : break
    was=now
n=len(told); w.run(1800); print('   sampled after',len(told)-n,'| last sampled',told[-1][0] if told else None,'|',told[-1][1][-300:] if told else ''); print('   notices still held',h.agent.notices)
for e in f.log:
    if e.tick>=(f.ship.extra.get('foundered') or 0)-1: print('     ',e.tick,e.kind,e.text[:240])
for x in dir(h.agent):
    if 'stand' in x or 'release' in x or 'reason' in x:
        v=getattr(h.agent,x); print('   ',x,'' if callable(v) else str(v)[:200])
print('ended well')
