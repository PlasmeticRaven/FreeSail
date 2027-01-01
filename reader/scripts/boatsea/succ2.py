import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
from tests.test_brains import put as P
if M=='sound':
    w,h=make([(0,12),(30,20)],consort=None); w.run(900); setsea(w,'very heavy'); t=w.clock.tick; q(w,'sound ahead with the boat','hoist out the launch','hoist out the boat','pick up the man','a boat away for the prize'); w.run(600); show(w,t); q(w,'the boat')
if M=='takes':   # a prize taken and manned in fair weather, her people shifted, recalled; then the sea
    w,h=make([(0,10),(600,10)],consort=None); o=destination(w.position,90.0,.35*1852); v=P(w,'merchant brig','france',{'lat_deg':o.lat_deg,'lon_deg':o.lon_deg},'bound for Brest',intent='bound for Brest',name='Marie'); w.run(120); v.crew.submit('heave to'); w.run(200); v.crew.submit('strike the colours'); v.struck=True; w.run(60); t=w.clock.tick
    q(w,'take possession of her'); w.run(1200); q(w,'the prizes','shift the prisoners out of her','send ten hands to the prize','take the prisoners out of the Marie','release the Marie','recall the prize crew'); w.run(600); show(w,t); setsea(w,'very heavy'); q(w,'take the prisoners out of the Marie','recall the prize crew','release the Marie','send the prize in','send the prize to Falmouth','burn the prize','scuttle the prize')
if M=='lies':   # a captain by the rules with a struck ship in a very heavy sea, and it goes down
    w,h=make([(0,14),(600,14)],off_nm=.6); o=destination(h.position,90.0,.3*1852); v=P(w,'merchant brig','france',{'lat_deg':o.lat_deg,'lon_deg':o.lon_deg},'bound for Brest',intent='bound for Brest',name='Marie'); setsea(w,'very heavy'); w.run(600); print(v.crew.submit('heave to').text[:60]); v.crew.submit('strike the colours'); v.struck=True; t=w.clock.tick; print('Harpy state',h.captain.state if h.captain else None,getattr(h.captain,'standing_aside',None))
    for k in range(12): w.run(600); b,d=bearing_and_distance(h.position,v.position); print('  ',(k+1)*10,'min',h.captain.state,'off',round(d/1852,2),'kn',round(units.ms_to_knots(h.ship.dyn.u),1))
    setsea(w,'moderate'); w.run(5400); b,d=bearing_and_distance(h.position,v.position); print('  sea down',h.captain.state,'off',round(d/1852,2)); show(h,t,('possession','lie by','too much sea','hove to','fill','prize','struck','colours'),220)
if M=='sinkship':  # the ship going down, the Harpy near, a very heavy sea: the boat to the Harpy, as the warning says
    from freesail.world.water import water_of
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); f=w.__dict__['_own']; setsea(w,'very heavy'); wt=water_of(w.ship); wt.pumps_lost_tick=w.clock.tick; n=books(f),books(h); q(w,'go to the boat'); w.run(60); b=w.own; t=w.clock.tick; f.water._founder(wt,w.clock.tick); show(b,t-60,('sea',)); q(w,'come alongside the Harpy'); w.run(900); show(b,t,('lost','alongside','sea')); show(f,t,('lost','drown')); print('books',n,'->',books(f),books(h)); q(w,'where am I')
