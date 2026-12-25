from lib import *
CASES=[('captain','steer west'),('captain','heave to'),('captain','a course ends out there'),('captain','paused'),('captain','lent the deck'),('officer','course west'),('officer','course ends'),('visitor','course west'),('nobody','course west')]
only=sys.argv[1:] 
for who,how in CASES:
  for awake in((False,) if 'far' in sys.argv else (True,)):
    if who not in only: continue
    w=sea(); v=drawn(w); _,crew=K.station_world(w,v.name); s,n,west,e=w.business.bounds; v.position=Position(49.2,west-0.02); h=None
    if awake: w.crewed_settings={'stationed':'always','cap':4}
    if who in('captain','officer'): h=seat(crew,captain if who=='captain' else officer)
    if who=='visitor':
        u=drawn(w,'trade',1); _,c2=K.station_world(w,u.name); h=seat(c2,captain); man=c2.people.captain; M.put_aboard(w,man,crew,'quarterdeck'); w.run(1)
    r=''
    if how in('steer west','heave to'): r=T(crew.submit(how,actor='the captain'),80)
    elif how=='a course ends out there' or how=='course ends': v.plan=[('to',Position(49.2,west-0.10),'a course W')]
    else: v.plan=[('to',Position(49.2,west-3.0),'a course W')]
    if how=='paused': h.pause('a test')
    if how=='lent the deck': tools.call(crew,'captain','hand_over',{'note':'x'})
    w.run(60); p0=pos(v); aw0=crew.awake; w.run(1200); a=st(w,v); H=1 if awake else 6; w.run(H*3600); b=st(w,v)
    print(f'== {who}/{how} awake={aw0}->{crew.awake} {r}\n     20 min: {a}\n     later : {b}')
    if h is not None and not v.done:
        name='captain' if who!='officer' else 'officer of the watch'; hull=crew if who!='visitor' else crew
        if who=='captain' and how not in('paused',):
            q=T(tools.call(crew,'captain','submit_order',{'text':'where are we'}),120); q2=T(tools.call(crew,'captain','submit_order',{'text':'steer east'}),120); x0=v.position.lon_deg; w.run(3600); print('     the position:',q,'| steer east:',q2,'| an hour on lon',round(x0,3),'->',round(v.position.lon_deg,3), 'hull says',pos(crew) if hasattr(crew,'position') else '')
        h.stand_down('enough',by='its own word'); v2=v; 
        for k in range(1,31):
            w.run(60)
            if v.done: break
        print('     let go: after',k,'min',st(w,v))
