"""An observer's game: two ships at sea, thirty hours; the eye looks far and comes back, follows a ship and lets her go. Beside it the same game where nobody looked. observer.py K [cap]"""
import sys,tempfile,json,pathlib; K=sys.argv[1]; cap=int(sys.argv[2]) if len(sys.argv)>2 else 0; exec(open(K+'/where.py').read())
import yaml; from freesail.core import replay; from freesail.api.session import ship_factory
def sea():
    d=dict(name='An eye over two ships',seed=5,start='1805-11-20T06:00',position=dict(lat_deg=49.7,lon_deg=-5.2),region='channel-west',ship='none',director='observe',ports=['falmouth','plymouth','brest'],weather=dict(climatology=True),crewed=dict(cap=cap),
     ships=[dict(id='medusa',description='frigate',name='Medusa',nation='britain',position='49 50 N 5 30 W',goal='patrolling off the Lizard within 10 miles',intent='keep the station off the Lizard within 10 miles',colours='shown'),
            dict(id='hope',description='merchant brig',name='Hope',nation='britain',position='48 30 N 6 30 W',goal='bound for Falmouth',intent='bound for Falmouth',colours='shown')])
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); yaml.safe_dump(d,f); f.close()
    try: sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf)
    finally: os.unlink(f.name)
    return w
def sys_(w): return [(s.kind,round(s.x_km,6),round(s.y_km,6),round(s.anomaly_hpa,6)) for s in w.systems.systems]
def field(w): return [tuple(round(v,9) for v in w.systems.surface_wind_at(x,y)) for x,y in ((0,0),(-100,50),(200,-150),(-400,-300))]
def ships(w): return [(v.name,str(v.position),v.heading_deg,round(v.speed_kn,6)) for v in w.sea_vessels.vessels]
def logs(w): return {h.id:[(e.tick,e.kind,e.text) for e in h.log] for h in w.hulls.values() if h is not w.first_hull}
def told(w): return [(v.name,(v.crew.conditions.sky,v.crew.conditions.weather,v.crew.conditions.visibility)) for v in w.sea_vessels.vessels if v.crew is not None and v.crew.conditions]
PLAN=[('run',3600),('look','38 40 N 9 30 W'),('run',60),('look','49 42 N 5 12 W'),('run',7200),('look','45 N 20 W'),('run',14400),('look','57 N 8 E'),('run',3600),('look','49 42 N 5 12 W'),('run',3600),('follow','Medusa'),('run',3600),('follow','nobody'),('look','36 N 5 W'),('run',7200),('look','49 42 N 5 12 W'),('run',43200)]
a,b=sea(),sea(); bad=0; out=pathlib.Path(tempfile.mkdtemp())
for what,x in PLAN:
    if what=='run':
        k=x
        while k>0:
            m=min(600,k); a.run(m); b.run(m); k-=m
            r=(sys_(a)==sys_(b),field(a)==field(b),ships(a)==ships(b),logs(a)==logs(b) if cap else True)
            if not all(r):
                bad+=1
                if bad<4: print('  PARTS at',b.clock.tick,'systems, field, ships, logs the same:',r,sys_(a)[:3],sys_(b)[:3],told(a),told(b))
    elif what=='look':
        e=b.look_at(x); print(b.clock.tick,'look at',x,'|',e.text[:110])
    else: print(b.clock.tick,'follow',x,'|',b.follow(x).text[:80]); a.follow(x)
    if what=='look' and x.startswith('45 N'): b.run(0); f=out/'s.json'; b.run(600); a.run(600); replay.save_to_file(b,f); ck=b.clock.tick
print('times compared apart:',bad,'| systems at the end',len(sys_(a)),len(sys_(b)),'| ships',ships(b)); print('told',told(a),told(b))
end=(sys_(b),field(b),ships(b)); T=b.clock.tick
for road in ('checkpoint','transcript','acts'):
    if road=='checkpoint': c,r=replay.load_report(f,ship_factory); how=r.how
    else: c=replay.replay(json.loads(f.read_text()),ship_factory,road=dict(transcript=replay.BY_TRANSCRIPT,acts=replay.BY_ACTS)[road]); how=road
    for what,x in PLAN[PLAN.index(('run',14400)):]:
        if what=='run': c.run(x)
        elif what=='look': c.look_at(x)
        else: c.follow(x)
    print('saved with the eye in mid ocean at',ck,'opened by',how,'| the same end',c.clock.tick==T,(sys_(c),field(c),ships(c))==end)
