# the officer goes aboard another ship by boat while the order waits, and comes home: is the mark lost while the station is still that officer's?
import sys; sys.path.insert(0,'.')
from freesail.agents import tools,Harness,SamplingPolicy
from freesail.agents.fake import Fake,call,reply
from freesail.agents.agent import officer
from tests.test_between_hulls import _brig_alongside
w,b,x=_brig_alongside(); st=reply('',call('stand_by',until='eight bells')); h=Harness(w,officer(SamplingPolicy.in_lockstep(600,'urgent'),world=w),Fake([st],loop=True)); h.model_name,h.door,h.save_fn='a stand-in','runner',lambda *_:None; h.start(); w.submit('you have the deck'); w.run(5)
M=lambda: sum(bool(i.params.get('asked_by')) for i in w.first_hull.ship.extra['evolutions'].instances)
for o in ('set the topgallants','reef the topsails','brace the yards square','brace the yards sharp up'): print(o,'|',str(tools.call(w,h.station.name,'submit_order',{'text':o}))[-110:])
print('marks',M(),'agents key',list(w.agents)); h.stand_by('eight bells') if not h.agent.standing_by else None; seen=w.clock.tick
e=w.submit(f"send the boat to the X with {w.stations.holder('officer of the watch').name}"); print(e.kind,e.text[:160])
last=None
for _ in range(2600):
    w.run(1)
    if h.world is not w and h.world is not w.first_hull and not globals().get('called'): called=1; w.run(30); print(str(tools.call(h.world,h.station.name,'submit_order',{'text':'come aboard'}))[:150])
    now=(h.world is w or h.world is w.first_hull,list(w.first_hull.agents),M())
    if now!=last: print(w.clock.tick,'aboard home' if now[0] else 'away',now[1],'marks',now[2]); last=now
print([(e.tick,e.kind,(e.data or {}).get('told')) for e in w.first_hull.log.all() if (e.data or {}).get('told')])
