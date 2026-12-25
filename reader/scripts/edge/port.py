# the voyage's end in port with a station held; a fisherman; a trader with and without a cargo home; a course that runs out inside the region, then let go
from lib import *
from freesail.world import business as B
from tests.test_brains import put
mode=sys.argv[1]
def sea_(lat,lon): return world_at(lat,lon,business='on')
def watch(w,v,h,label,mins=600,step=60):
    last=None
    for i in range(mins//step):
        w.run(step*60); d=next((d for d in w.business.drawn if d.id==v.id),None); s=(v.done,v.brain.intent.words if v.brain.intent else None,v.brain.intent.done if v.brain.intent else None,getattr(d,'landed',''),v.brain.state)
        if s!=last: print('   ',label,w.clock.ship_time.strftime('%d %H:%M'),s,pos(v)); last=s
if mode=='fish':
    for held in(False,True):
        w=sea(); f=drawn(w,'fish') if any(v.brain and v.brain.intent and v.brain.intent.kind=='fish' for v in w.vessels.vessels) else next(v for v in w.vessels.vessels if v.brain and v.brain.role=='fisherman')
        print('== a fisherman, an officer aboard:',held,f.name,f.brain.intent.words); _,crew=K.station_world(w,f.name); h=seat(crew,officer) if held else None
        P=w.ports.ports; home=f.brain.intent.origin or f.brain.intent.destination; print('   home',home, 'kind',f.brain.intent.kind)
        f.brain.set_intent(f'bound for {P[home].name if home in P else "Falmouth"}'); port=P[home] if home in P else P['falmouth']; f.position=port.anchorage.position; f.brain._state_entered=-10**6
        g0={g:round(port.market.price(g,w.clock.ship_time,w.nations,port.nation),2) for g in list(port.market.goods)[:3]}
        from freesail.world import fishing; n=[0]; o=fishing.land_far
        def land(*a,**k): n[0]+=1; return o(*a,**k)
        fishing.land_far=land; watch(w,f,h,'',300,60); fishing.land_far=o; print('   catches landed',n[0],'done',f.done)
        if h: h.stand_down('x',by='its own word'); w.run(600); print('   let go; done',f.done)
if mode=='trade':
    for who in(None,officer,captain):
        w=world_at(49.5,-5.5); at=w.ports.ports['brest'].anchorage.position; v=put(w,'merchant brig','britain',at,'bound for Brest','trade 40 tons of tin from Falmouth to Brest',name='Nancy'); _,crew=K.station_world(w,'Nancy'); h=seat(crew,who) if who else None; w.run(180); v.brain._state_entered=-10**6; tr=[0]; o=B.transact
        def t(*a,**k): tr[0]+=1; return o(*a,**k)
        B.transact=t; w.run(6*3600); B.transact=o
        print('== trader in port, held by',getattr(who,'__name__',None),'| transact',tr[0],'| intent',v.brain.intent.words,v.brain.intent.done,'done',v.done,pos(v),v.plan[:1])
if mode=='mid':
    for who in(None,officer,captain):
        w=sea(); v=drawn(w); _,crew=K.station_world(w,v.name); h=seat(crew,who) if who else None; v.position=Position(49.4,-5.9); v.plan=[('to',Position(49.4,-5.95),'a course W')]
        w.run(3600*2); print('== a course that runs out inside the region, held by',getattr(who,'__name__',None),st(w,v))
        if h: 
            h.stand_down('x',by='its own word'); w.run(3600); print('   let go an hour:',st(w,v),v.brain.state,v.brain.intent.words); w.run(24*3600); print('   a day on:',st(w,v),v.brain.state)
if mode=='player':
    w=sea(); v=drawn(w); _,crew=K.station_world(w,v.name); me=w.people.captain; M.put_aboard(w,me,crew,'quarterdeck'); w.run(5); print('player aboard',v.name,'followed',getattr(w,'followed',None),crew.is_followed); at=w.ports.ports[v.brain.intent.destination].anchorage.position if v.brain.intent.destination in w.ports.ports else w.ports.ports['brest'].anchorage.position
    v.brain.set_intent('bound for Brest'); v.position=w.ports.ports['brest'].anchorage.position; v.brain._state_entered=-10**6; w.run(1800); print(st(w,v)); print(T(w.submit('where am i')))
