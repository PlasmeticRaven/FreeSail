"""seq37.py TREE SHIP N SEED : N games of two to five orders to the helm drawn by lot (a word to the wheel, a heave-to, a tack by name among them), the last a course; does she end on it, and what does the log say"""
import sys,os,random,math,json; S='SCRATCH'; t,ship,N,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,world_at
from freesail import units
R=random.Random(seed); C=['N','NE','E','SE','SE by S','S','SSW','SW','W by N','NW']; DEG=dict(N=0,NE=45,E=90,SE=135,S=180,SSW=202.5,SW=225,NW=315); DEG['SE by S']=146.25; DEG['W by N']=281.25
MID=['steer','steer','steer','luff','bear away a point','keep her full and by','heave to','steady','tack ship','wear ship','come up two points','fill away']
F=f'data/ships/{ship}.yaml'
def world(scene):
    if scene=='anchor':
        w=at_anchor_in({"lat_deg":49.9,"lon_deg":-5.0} if 0 else {"lat_deg":50.1631,"lon_deg":-5.0345},ship=F,heading=0.0,wind=0.0,start=datetime(1805,6,14,10,0)); w.submit('get under way')
        for _ in range(200):
            if not w.at_anchor: break
            w.run(10)
        w.run(R.choice([0,120,240])); return w
    w=world_at({"lat_deg":49.6,"lon_deg":-5.4},ship=F,heading=90.0 if scene=='larboard' else 270.0,wind=0.0,speed=4.0); w.submit('set plain sail'); w.run(900)
    w.submit(R.choice(['reef the topsails','take in the mainsail','trim sails'])) ; w.run(2); return w
out=[]
for g in range(N):
    R.seed(seed*1000+g); scene=R.choice(['anchor','starboard','larboard','larboard','starboard']); k=R.choice([2,3,3,4,5]); gap=R.choice([2,20,45,60,120])
    seq=[]
    a,b=R.sample(C,2)
    if R.random()<.25: seq=[f'steer {x}' for x in ([a,b]*3)[:k]]
    else:
        for i in range(k-1):
            m=R.choice(MID); seq.append('steer '+R.choice(C) if m=='steer' else m)
        seq.append('steer '+R.choice(C))
    last=seq[-1][6:]
    try:
        w=world(scene); T0=w.clock.tick; n0=len(w.log); said=[]
        for o in seq:
            e=w.submit(o); said.append((o,e.kind,e.text[:160])); w.run(gap)
        end=None
        for m in range(50):
            w.run(60)
            if events(w,'ship.aground'): end='aground'; break
        d=w.ship.dyn; h=math.degrees(d.heading)%360; tg=math.degrees(d.target_heading)%360 if d.target_heading is not None else None; pen=w.ship.extra.get('course_pending')
        off=abs((h-DEG[last]+180)%360-180); toff=None if tg is None else abs((tg-DEG[last]+180)%360-180)
        mode=d.helm_mode.value; near=min(abs((DEG[last]+180)%360-180),999)<units.rad_to_deg(6*units.POINT)
        ok=(mode=='heading' and toff<2) or (near and mode!='heading')
        log=[(e.tick-T0,e.kind,e.text[:170]) for e in list(w.log)[n0:] if e.kind in('work.belayed','evolution.done_already','helm.course_given','ship.wore','ship.tacked','ship.came_about','evolution.failed','order.rejected','helm.set','ship.missed_stays','evolution.rejected','ship.aground') or 'not wanted' in e.text or 'Missed stays' in e.text or 'Could not' in e.text]
        out.append(dict(g=g,scene=scene,gap=gap,seq=seq,end=end,mode=mode,target=tg and round(tg),head=round(h),pending=pen,ok=ok,near=near,u=round(d.u*1.944,1),said=said,log=log,tack=d.tack))
    except Exception as x:
        import traceback; out.append(dict(g=g,scene=scene,gap=gap,seq=seq,end='ERR '+traceback.format_exc()[-300:],ok=False,near=False))
    json.dump(out,open(f'{S}/out37/{t}-{ship}-{seed}.json','w'),default=str)
bad=[o for o in out if not o['ok'] and o['end']!='aground']; print(t,ship,len(out),'not on the last',len(bad),'aground',sum(o['end']=='aground' for o in out),'err',sum(str(o['end']).startswith('ERR') for o in out))
