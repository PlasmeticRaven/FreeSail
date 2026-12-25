from lib import *
w=load(make()); dh=director(w,"a hail")
while clock(w)<'11:58:00': w.run(60)
e=w.world_order('ship: a merchant brig "Betsey" of Britain at %d %.2f N %d %.2f W, bound for Falmouth, intent: bound for Falmouth'%(int(w.position.lat_deg),(w.position.lat_deg%1)*60+0.05,int(-w.position.lon_deg),((-w.position.lon_deg)%1)*60)); print(e.text[:90]); w.world_order('ship "Betsey": order heave to for a watch'); w.run(110)
while clock(w)<'11:59:59': w.run(1)
p=replay.write_checkpoint(w,Path(tempfile.mktemp())); H2='hail the Betsey: what ship is that?'
for d in(0,1,30):
    x=load(p); from freesail.agents.harness import harnesses_of
    h=next(h for _,h in harnesses_of(x) if h.station.name=='director'); h.model=Fake([sb('a hail')],loop=False,when_done=Reply()); x.run(d) if d else None; at=x.clock.tick-d; print('standing',h.agent.standing_by); e=x.submit(H2); x.run(5); print(d,e.text[:110],[(t['stamp'],t.get('reason'),'what ship' in str(t.get('word')),'what ship' in str(t.get('log'))) for t in woke(h,at)])
