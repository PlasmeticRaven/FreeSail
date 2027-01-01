from lib import *
m=sys.argv[1]
if m=='calm':  # one calm through
    w=sea('xebec',at=(50.05,-4.95),hour=8,kn=12,frm=290,wx=W((0,12),(50,3),(70,0),(600,0),hour=8,frm=290),ships=[ship('merchant brig','Nancy','britain',(50.02,-4.99),'bound for Falmouth',goal='bound for Falmouth')],nation='spain',crewed={'cap':3}); w.submit('set plain sail'); q(w,'steer 300',n=200); w.run(4500); print(kn(w),round(math.degrees(w.ship.dyn.heading))%360,w.ship.extra.get('course_for_her_sweeps')); q(w,'sweep her'); w.run(900); print(kn(w),round(math.degrees(w.ship.dyn.heading))%360,sw(w)); q(w,'the strangers','chase the brig','steer 20','chase the sail',n=260); w.run(1800); print(kn(w),round(math.degrees(w.ship.dyn.heading))%360,sw(w)); q(w,'heave to'); w.run(300); q(w,'steer 315',n=200); w.run(3000); q(w,'let go the anchor'); w.run(900); print(kn(w),sw(w),w.at_anchor); q(w,'in sweeps'); w.run(200); print(sw(w)); log(w,0,'sweep|No wind|anchor|ground',n=230)
if m=='save':
    from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
    for name,plan,at in (('kept by the wind, then the calm',(('set plain sail',300),('steer 300',1500)),None),('held as they are got out',(('set plain sail',1200),('sweep her',20),('steer 180',20)),None)):
        kw=dict(kn=8,frm=290,wx=W((0,8),(30,8),(60,0),(600,0),hour=8,frm=290)) if 'kept' in name else dict(kn=0,frm=180)
        w=sea('cutter',at=(49.6,-5.2),hour=2 if 'held' in name else 8,**kw); 
        for o,t in plan: w.submit(o); w.run(t)
        f=Path(os.environ['S'])/'sw/k.json'; print('##',name,'| store',w.ship.extra.get('course_for_her_sweeps'),w.ship.extra.get('course_pending')); R.save_to_file(w,f)
        def on(g,x):
            if 'kept' in name: g.run(3600); g.submit('sweep her')
            g.run(1500); print('  ',x,round(math.degrees(g.ship.dyn.heading))%360,kn(g),[e.text[:100] for e in g.log if e.kind=='helm.course_given'][-1:],g.log.digest()[:12])
        on(w,'on')
        for how in ('checkpoint','replay','until'):
            if how=='replay': R.checkpoint_path(f).unlink()
            g,r=R.load_report(f,ship_factory,**({'until_tick':900} if how=='until' else {})); print('  #',how,r.how,g.ship.extra.get('course_for_her_sweeps')); on(g,how) if how!='until' else None
if m=='later':  # a later word after the kept course
    for o in ('tack','wear ship','full and by','heave to','steady','follow the land','station'):
        w=sea('brig',at=(49.6,-5.2),hour=8,kn=10,frm=290,wx=W((0,10),(60,10),(80,0),(600,0),hour=8,frm=290)); w.submit('set plain sail'); w.run(600); w.submit('steer 300'); w.run(600); a=w.ship.extra.get('course_for_her_sweeps'); e=w.submit(o); w.run(4200); b=w.ship.extra.get('course_for_her_sweeps'); w.submit('sweep her'); w.run(900); print(o,e.kind,'kept',a,'->',b,'| head',round(math.degrees(w.ship.dyn.heading))%360,[x.text[:120] for x in w.log if x.kind=='helm.course_given'][-1:])
if m=='capt':  # a captain becalmed brings up
    w=sea('frigate-36',at=(50.06,-4.93),hour=8,kn=2,frm=180,ships=[ship('brig-sloop','Harpy','britain',(50.09,-5.0),'bound for Falmouth',goal='bound for Falmouth')],crewed={'cap':4,'range_nm':60}); v=w.vessels.find('Harpy')
    for k in range(10): w.run(1800); h=v.crew; print('  ',(k+1)*30,'m',h.captain.state if h else v.done,sw(h) if h else '',h.at_anchor if h else '',round(v.position.lat_deg,3),round(v.position.lon_deg,3))
    log(v.crew,0,'sweep|anchor|ground',n=160)
