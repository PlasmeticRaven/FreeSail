import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
if M=='home':
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); setsea(w,'moderate'); w.submit('go to the boat'); w.run(60); b=w.own; w.submit('come alongside the Harpy'); w.run(300); w.submit('go to the boat'); q(w,'come alongside'); f=w.__dict__['_own']
    for k in range(40):
        w.run(120)
        if b.id not in w.hulls: break
        if k%4==0: print('  ',(k+1)*2,'min off cables',round(bearing_and_distance(b.position,f.position)[1]/185.2,1))
    print('home after',(k+1)*2,'min',books(f),w.own.id); show(f,900,('alongside','hoisted','adrift')); o=f.people.find('the surgeon').name
    setsea(w,'very heavy'); e=w.world_order(f'person: "{o}" goes aboard the Harpy by the boat','t'); print('director very heavy',e.data.get('result'),e.text[:200]); setsea(w,'moderate'); e=w.world_order(f'person: "{o}" goes aboard the Harpy by the boat','t'); print('director moderate',e.data.get('result'),e.text[:200])
if M=='back':
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); setsea(w,'moderate'); w.submit('go to the boat'); w.run(60); w.submit('come alongside the Harpy'); setsea(w,'very heavy'); w.run(900); setsea(w,'moderate'); print(w.own.id); q(w,'come aboard'); w.run(3600); q(w,'where am I','the boat','go to the boat'); print(books(w.__dict__['_own']))
if M=='save':
    from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
    d=lambda v,a,b:f"{int(abs(v))} {abs(v)%1*60:.3f} {a if v>=0 else b}"
    w,_=make(G2,consort=None); w.run(900)
    while w.clock.tick<15600: w.run(60)
    p0=w.position; p=destination(p0,90,.3*1852); r=w.world_order(f'ship: a brig-sloop "Harpy" of Britain at {d(p.lat_deg,"N","S")} {d(p.lon_deg,"E","W")}, patrolling off the Lizard within 30 miles, intent: keep the station off the Lizard within 30 miles','t'); w.run(60); h=w.vessels.find('Harpy').crew
    with w.as_hull(h): print(h.submit('take in the topgallants').text[:90], h.submit('heave to').text[:90])
    w.submit('go to the boat'); w.run(60); q(w,'come alongside the Harpy'); w.run(1500); print('off',h.position and round(bearing_and_distance(w.position,h.position)[1]/185.2,1))
    f=w.__dict__['_own']
    w.run(1200); show(f,15600,('boat','launch','drown')); print(books(f),w.own.id); F=Path(__import__('os').environ['S'])/'bt/dl.json'; R.save_to_file(w,F); t=w.clock.tick; w.run(1800); print('on',w.log.digest()[:12],books(f),w.own.id)
    for how in ('checkpoint','replay','until'):
        if how=='replay': R.checkpoint_path(F).unlink()
        g,rep=R.load_report(F,ship_factory,**({'until_tick':t-60} if how=='until' else {})); print('##',how,rep.how,' / '.join(rep.words)[:200])
        if how!='until': g.run(1800); print('on',g.log.digest()[:12],books(g.__dict__['_own']),g.own.id)
