import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/more.py').read())
if M=='errand':
    for off in (.5,.9):
        w,h=make([(0,12),(30,20)],off_nm=off); w.run(1200); o=w.people.find('the surgeon').name; t=w.clock.tick; print('## off',round(bearing_and_distance(w.position,h.position)[1]/1852,2)); q(w,f'send the boat to the Harpy with {o}'); w.run(120); setsea(w,'very heavy'); t1=w.clock.tick
        for k in range(70):
            w.run(60); b=w.dealings.boat
            if not b.away: print('   in a very heavy sea',k+1,'minutes, and',b.lost or 'hoisted in'); break
        show(w,t1)
if M=='aboardher':
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); q(w,'go to the boat'); setsea(w,'very heavy'); w.run(60); b=w.own; t=w.clock.tick; print('  cables to the Harpy',round(bearing_and_distance(b.position,h.position)[1]/185.2,1)); q(w,'come alongside the Harpy'); w.run(11*60); show(b,t); show(w.__dict__['_own'],t); q(w,'where am I','the boat')
if M=='fb':
    from freesail.world.water import water_of
    for st in('heavy','very heavy'):
        print('##',st); w,h=make([(0,12),(30,20)]); w.run(900); setsea(w,st); f=w.__dict__['_own']; t=w.clock.tick; wt=water_of(w.ship); wt.pumps_lost_tick=t; q(w,'go to the boat'); w.run(60); b=w.own; f.water._founder(wt,w.clock.tick); w.run(900); print(' boat:'); show(b,t); print(' ship:'); show(f,t); q(w,'where am I','come alongside')
if M=='prize':
    w,h=make([(0,12),(30,20)],consort=None); from tests.test_brains import put as P
    o=destination(w.position,90.0,.5*1852); v=P(w,'merchant brig','france',{'lat_deg':o.lat_deg,'lon_deg':o.lon_deg},'bound for Brest',intent='bound for Brest',name='Marie'); w.run(120); w.submit('beat to quarters'); w.run(600)
    print(v.crew and v.crew.submit('heave to').text[:80]); w.run(300); print(v.crew.submit('strike the colours').text[:160]); w.run(300); t=w.clock.tick; setsea(w,'heavy'); q(w,'send a prize crew to the Marie','take possession of her','send Mr Pascoe to take possession of the Marie with ten hands'); w.run(120); setsea(w,'very heavy'); w.run(2400); show(w,t,None,260); q(w,'the boat','the prizes')
    print('## refused in a very heavy sea?'); w.submit('recall the prize crew'); q(w,'take possession of her')
if M=='deadorders':
    from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
    from freesail.agents.agent import captain
    w,h=make([(0,12),(30,20)]); w.run(900); R=[reply('',call('submit_order',text='go to the boat')),reply('',call('stand_by',until='a glass')),reply('',call('stand_by',until='ten minutes')),reply('',call('submit_order',text='fill away')),reply('',call('submit_order',text='set the jib'))]
    H1=Harness(w,captain(SamplingPolicy.in_lockstep(60,'notable','urgent'),world=w),Fake(R,when_done=reply('',call('submit_order',text='heave the log')))); H1.model_name,H1.door='the fake captain','runner'; H1.start(); w.run(60); setsea(w,'very heavy'); w.run(3600); f=w.__dict__['_own']; t=[e for e in f.log if e.kind=='boat.lost']; print([(e.tick,e.text) for e in t]); show(f,t[0].tick if t else 0,['order','agent','log'],160) if t else None; print('released',H1.agent.released,'turns',len(H1.turns)); print([ (e.tick,e.actor,e.text[:90]) for e in f.log if t and e.tick>t[0].tick][:14]); print(str([x for x in H1.turns if 'you' in str(x.content)[:10]][-1].content)[:300])
