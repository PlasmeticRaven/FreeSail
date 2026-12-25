# a man of ours aboard a ship the business drew: her voyage's end or the edge; then boat|dead|rehomed|officer let go
from lib import *
from freesail.agents.agent import officer
which,where=sys.argv[1],sys.argv[2]
S_=lambda:(f'done={v.done} over={getattr(v,"voyage_over",lambda:"-")()} kept={v.kept_by_a_station()} plan {str(v.plan[:1])[:50]} at {pos(v)} {v.crew and v.crew.shape} | him hull={him.hull} home={him.home} where={him.where} dead={getattr(him,"dead",None)}')
w=sea(); w.submit('heave to'); v=drawn(w); _,crew=K.station_world(w,v.name); v.position=w.position.advanced(0.0,900.0); w.run(61); h=None
if which=='officer':
    h=Harness(w,officer(SamplingPolicy.in_lockstep(600,'notable','urgent'),world=w),Fake([],when_done=reply("",call("stand_by",until="eight bells")))); h.start(); him=w.stations.holder(h.station.name if hasattr(h,'station') else 'officer of the watch')
else: him=w.people.find('the master')
w.world_order(f'ship "{v.name}": order heave to for a watch'); e=w.submit(f'send the boat to the {v.name} with {him.name}'); print(T(e,90))
for _ in range(120):
    w.run(30)
    if str(him.hull)==v.id and not w.dealings.boat.away: break
print('aboard',S_())
if h: h.stand_down('x',by='its own word'); w.run(60); print('his station let go there')
K.demote(w,v); v.brain.over_head=None
if where=='edge': v.position=Position(49.2,w.business.bounds[2]-0.06); v.plan=[('to',Position(49.2,w.business.bounds[2]-2.0),'W')]
elif where=='sea': v.position=Position(49.2,-6.4); v.plan=[('to',Position(49.2,-6.42),'a mark')]
else: v.position=w.ports.ports['brest'].anchorage.position; w.world_order(f'ship "{v.name}": intent bound for Brest'); v.brain.state,v.plan='in port',[('anchor','brest')]
w.run(3600); print('an hour on',S_())
if which=='dead': w0=him; crew.people; him.dead=True; w.run(3600); print('dead an hour:',S_()); 
elif which=='rehomed': w.registry.rehome(him,v.id,row=True); w.run(600); print('turned over to her, 10 min:',S_())
elif which in('boat','officer'):
    v.position=w.position.advanced(0.0,900.0); w.run(61); print('near us',S_()); print(T(w.world_order(f'ship "{v.name}": order heave to for a watch'),80)); w.run(120)
    e=w.submit(f'send the boat to the {v.name} for {him.name}'); print(T(e,200))
    for _ in range(120):
        w.run(30)
        if str(him.hull)!=v.id and not w.dealings.boat.away: break
    print('fetched',S_()); K.demote(w,v); v.brain.over_head=None
    if where=='port': v.position=w.ports.ports['brest'].anchorage.position; v.brain.state,v.plan='in port',[('anchor','brest')]
    elif where=='edge': v.position=Position(49.2,w.business.bounds[2]-0.06); v.plan=[('to',Position(49.2,w.business.bounds[2]-2.0),'W')]
    else: v.position=Position(49.2,-6.4)
    for k in range(1,181):
        w.run(60)
        if v.done: break
    print('left astern: after',k,'min',S_())
