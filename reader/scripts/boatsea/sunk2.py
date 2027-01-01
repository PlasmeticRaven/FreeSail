import sys; M0=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/sunk.py').read())
M=M0
if M=='home':  # he aboard the Harpy, his own ship already sunk, and he asks to go home; and the Harpy's people sent to her
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); f=w.own; w.submit('go to the boat'); w.run(60); w.submit('come alongside the Harpy'); w.run(600); sink(f); w.run(120); t=w.clock.tick; q(w,'come aboard','go to the boat','return aboard'); w.run(2400); show(f,t,pat); show(h,t,pat); st(w); q(w,'where am I','set the topsails')
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); f=w.own; sink(f); w.run(120); t=w.clock.tick; hs=h.people.find('the surgeon').name
    with w.as_hull(h): print('   Harpy >',h.submit(f'send the boat to the Amazon with {hs}').text[:200])
    w.run(2400); show(h,t,pat); p=h.people.find(hs); print('  ',hs,p.hull,p.where); e=w.world_order(f'person: "{hs}" goes aboard the Amazon by the boat','t'); print('   director',e.data.get('result'),e.text[:200]); w.run(1800); print('  ',hs,p.hull,p.where)
    w,h=make([(0,12),(30,20)],off_nm=.3); w.run(900); f=w.own; hs=h.people.find('the surgeon').name
    with w.as_hull(h): print('   Harpy >',h.submit(f'send the boat to the frigate with {hs}').text[:200])
    w.run(120); sink(f); t=w.clock.tick; w.run(2400); print('## the Harpy boat on its way to us as we sink'); show(h,t,pat); p=next(x for x in w.registry.persons() if x.name==hs); print('  ',hs,p.hull,p.where)
