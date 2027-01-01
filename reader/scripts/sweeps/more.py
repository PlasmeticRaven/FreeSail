from lib import *
m=sys.argv[1]
if m=='bare':   # no sail set, the sweeps pulling, and it comes on to blow
    for s in ('brig','xebec','cutter'):
        w=sea(s,at=(49.4,-5.6),wx=W((0,0),(40,6),(60,14),(90,22),(150,32),(900,32),frm=270)); w.run(60); w.submit('sweep her'); w.run(240); q(w,'steer 250',n=90); r=[]
        for k in range(18): w.run(600); r.append((round(units.ms_to_knots(w.wind.speed)),kn(w),sw(w)['st'])) 
        print(s,r,'men',sw(w)); log(w,300,'sweep|sea ',n=160)
if m=='quarters':
    for s in ('brig','cutter','xebec'):
        w=sea(s,at=(49.5,-5.4)); w.submit('sweep her'); w.run(600); w.submit('steer 120'); w.run(300); t=w.clock.tick; q(w,'beat to quarters',n=200); w.run(600); print('  ',s,kn(w),sw(w)); q(w,'run out the guns','set plain sail','secure the guns'); w.run(600); q(w,'man the sweeps','in sweeps'); w.run(200); log(w,t,'sweep|short',n=230); q(w,'sweep her','belay the sweeps'); w.run(5); q(w,'belay the sweeps'); w.run(5); print('   left',sw(w))
if m=='consort':   # a captain of a ship in company, ordered to sweep; a captain by rules becalmed near the land
    w=sea('frigate-36',at=(49.5,-5.4),ships=[ship('brig-sloop','Harpy','britain',(49.5,-5.38),'keep the station off the Lizard within 30 miles')]); w.run(120); v=w.vessels.find('Harpy'); h=v.crew
    with w.as_hull(h): q(h,'sweep her'); h.submit('steer 90')
    w.run(900); print('  Harpy',kn(h),sw(h),round(math.degrees(h.ship.dyn.heading))%360,h.captain.state); q(w,'the sweeps','the sail')
    w.run(3600); print('  Harpy',kn(h),sw(h),h.captain.state); log(h,0,'sweep',n=200)
if m=='shore':   # a captain's ship becalmed by the Manacles, trunk and here
    for desc in ('brig-sloop','merchant brig'):
        w=sea('frigate-36',at=(49.93,-4.95),hour=2,ships=[ship(desc,'Harpy','britain',(50.02,-5.045),'bound for Plymouth',goal='bound for Plymouth')]); v=w.vessels.find('Harpy')
        for k in range(8):
            w.run(1800); h=v.crew; p=v.position
            if h: s_=h.ship.extra.get('sweeps'); print('  ',desc,w.clock.tick//60,'m',h.captain.state,kn(h),'head',round(math.degrees(h.ship.dyn.heading))%360,s_ and (s_.out,s_.manned,s_.stroke),round(p.lat_deg,3),round(p.lon_deg,3),[e.text[:90] for e in h.log if e.kind=='ship.aground'][:1])
            else: print('  ',desc,'no hull',v.done,round(p.lat_deg,3),round(p.lon_deg,3),getattr(v,'at_sweeps',None))
        if v.crew: log(v.crew,0,'lies too near|full and by|sweep|box',n=220)
