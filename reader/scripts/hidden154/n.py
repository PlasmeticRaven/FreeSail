import sys,os; A=sys.argv[1:]; sys.argv=['x','none']
exec(open(os.environ['S']+'/dz/f.py').read())
from datetime import timedelta
_o=_sea_at; START=[datetime(1805,6,12,10,0)]; WIND=[2.0]
CL={'weather':'fine','visibility':'the horizon'}; FG={'weather':'fog','visibility':'a cable'}
def _sea_at(a,b,ship,when,**k):
    k.pop('weather',None); k['climatology']=True; k['sky']=dict(CL); return _o(a,b,ship,START[0],**k)
def sky(w,s): w.game_scenario.sky=dict(s)
def sees(a,v): return a.lookout.sees_her(a,v) if hasattr(a.lookout,'sees_her') else None
def R_(w): return battery_of(w.ship).rounds_fired
def mus(w): return sum(e.data.get('fired',e.data.get('volleys',0)) or 0 for e in w.log if 'musket' in e.kind)
def track(w,f,mins,lab=''):
    for m in range(mins):
        a,b=R_(w),R_(f.crew); go(w,f,60); from freesail.world.ships import PLAYER_ID; me=w.vessels.get(f.crew.parent.own.id) if hasattr(w.vessels,'get') else None
        print(f'   {lab} {w.clock.ship_time:%H:%M} {w.daylight:8} vis {w.conditions.visibility_nm:.2f} sees {sees(w,f)} | ours {R_(w)-a:3} hers {R_(f.crew)-b:3}',end=''); print('  WE STRUCK' if w.ship.extra.get('struck') else '  SHE STRUCK' if f.crew.ship.extra.get('struck') else '')
        if w.ship.extra.get('struck') or f.crew.ship.extra.get('struck'): break
m=A[0]
if m=='bank':
    PN[0]=.3; w,f,_=fight(.3); t=w.clock.tick; track(w,f,1,'clear'); sky(w,FG); track(w,f,4,'fog')
    t1=w.clock.tick; q(w,'the enemy','the range','fire','fire No. 3 gun','fire a broadside','fire by divisions','engage the corvette to larboard','engage her to larboard','fire across her bows','fire as they bear',n=170); track(w,f,3,'fog, after orders')
    sky(w,CL); track(w,f,5,'clear'); log(w,t,'action|musket|small_arms|guns\.(?!mode|eng)',lim=40,n=150); print('   HER LOG'); log(f.crew,t,'action|order.rej',who='her',lim=16,n=150)
if m=='rules':
    PN[0]=.3; w,f,_=fight(.3); w.world_order('captain: cruise for prizes off the Lizard within 10 miles','t'); t=w.clock.tick; track(w,f,2,'clear'); sky(w,FG); track(w,f,8,'fog'); print('  state',w.captain.state,f.crew.captain.state,bt(w)); sky(w,CL); track(w,f,5,'clear'); print('  state',w.captain.state); log(w,t,'order|action|captain.state',lim=40,n=150)
if m=='dusk':
    START[0]=datetime(1805,6,12,int(A[2]),int(A[3])); PN[0]=float(A[1]); w,f,_=fight(float(A[1])); t=w.clock.tick; print(w.clock.ship_time,w.daylight)
    if len(A)>4: 
        from freesail.world import signals as S; S.vessel_locker(f).lights=A[4]
    track(w,f,int(A[5]) if len(A)>5 else 25,'dusk'); log(w,t,'mark_lost|action.(struck|enemy)|order.rej',lim=12,n=150)
if m=='speed':
    import time; PN[0]=.3; w,f,_=fight(.3); a=time.time(); go(w,f,300); print('300 s of fight in %.1f s'%(time.time()-a))
if m=='find':
    w=_sea_at(50.0,-5.0,FR,datetime(1805,6,12,10,0),sea=True); from freesail.world.geo import Position; c=w.chart; put(w,'corvette','france',at(w,90,1),'bound for Falmouth',intent='bound for Falmouth',name='G'); v=w.vessels.find('G'); eye=w.lookout.height_of_eye_m; import itertools; n=0
    for la,lo in itertools.product([50.0003+i*.005 for i in range(-20,70)],[-5.25+i*.008 for i in range(0,80)]):
        p=Position(la,lo); d=c.depth_at(p)
        if d is None or d<9: continue
        for b in (1,46,91,136,181,226,271,316):
            o=destination(p,b,.55*1852); d2=c.depth_at(o)
            if d2 is None or d2<9: continue
            v.position=o
            if w.vessels.look_for(w,p,eye,v)=='shut in':
                for b2 in range(0,360,15):
                    o2=destination(p,b2,.4*1852); d3=c.depth_at(o2)
                    if d3 and d3>9:
                        v.position=o2
                        if not w.vessels.land_between(w,p,eye,v): print(round(la,4),round(lo,4),'hidden brg',b,w.vessels.look_for(w,p,eye,destination and v),'open brg',b2); n+=1; break
                break
        if n>12: break
if m=='head':
    la,lo,hid,opn=map(float,A[1:5]); from freesail.world.geo import Position
    PN[0]=.3; w,f,_=fight(.3); rel=lambda b:b-math.degrees(w.ship.heading)
    hd=w.ship.heading; w._position,w._geo_last=Position(la,lo),(w.ship_x,w.ship_y)
    def go(w,f,secs,_r=[0]):
        for _ in range(0,secs,20):
            w.ship.dyn.heading=math.radians((opn+90)%360); w._position,w._geo_last=Position(la,lo),(w.ship_x,w.ship_y); pin(w,f,rel(BB[0]),BB[1]); c=f.crew; w.run(20)
    BB=[opn,.4]; go(w,f,40); b=(rel(opn))%360; q(w,f"engage the corvette to {'starboard' if b<180 else 'larboard'}",n=120); q(f.crew,'engage the frigate to larboard','engage the frigate to starboard',n=100); t=w.clock.tick
    track(w,f,4,'open'); BB[:]=[hid,.55]; track(w,f,4,'behind'); 
    if len(A)>5:
        if A[5]=='struck': f.struck=True; f.crew.ship.extra['struck']=True
        go(w,f,120)
    f.crew.ship.extra.pop('struck',None) if 0 else None
    BB[:]=[opn,.4]; r=R_(w); go(w,f,200); print('   open again: ours',R_(w)-r,'sees',sees(w,f)); log(w,t,'action|musket',n=150,lim=30)
if m=='save':
    from freesail.core import replay as P; from freesail.api.session import ship_factory; from pathlib import Path
    day=datetime(1805,6,12,10,0); f=Path(os.environ['S'])/'hd/ns.json'
    # the mark hidden by our standing away from her in rain of a mile's sight: laid by world order, nothing by hand
    w=_o(49.5,-5.5,FR,day,climatology=True,sky={'weather':'fog','visibility':'five cables'} if len(A)>1 else {'weather':'rain','visibility':'a mile'},crewed={'cap':3}); 
    for o in ('heave to','beat to quarters','cast loose the guns'): w.submit(o)
    w.run(200); w.submit('load with round shot'); w.submit('run out the guns'); w.run(200)
    print(w.world_order('ship: a merchant brig "Renard" of France at 49 30 N 5 30.5 W, bound for 49 30 N 6 30 W, intent: bound for 49 30 N 6 30 W','t').text[:90]); w.run(61); [q(w,f'engage the brig to {s}',n=90) for s in ('larboard','starboard')]; q(w,'fire as they bear',n=60); v=w.vessels.find('Renard'); saved=False; t=w.clock.tick
    for i in range(50):
        r=R_(w); w.run(60)
        if i<4 or i%5==0 or (not sees(w,v) and not saved): print('   ',i,'nm %.2f'%(bd(w.position,v.position)[1]/1852),'sees',sees(w,v),'ours',R_(w)-r)
        if not sees(w,v) and not saved: P.save_to_file(w,f); saved=w.clock.tick
        if saved and w.clock.tick-saved>300: break
    q(w,'make sail','wear'); q(w,'chase the brig',n=100); w.run(1500); log(w,t,'mark_lost|action.fired',lim=20); print('end',R_(w),w.log.digest()[:10])
    for how in('checkpoint','replay'):
        if how=='replay': P.checkpoint_path(f).unlink()
        g,r=P.load_report(f,ship_factory); g.run(w.clock.tick-1500-g.clock.tick); [g.submit(o) for o in ('make sail','wear','chase the brig')]; g.run(1500); print(how,r.how,R_(g),g.log.digest()[:10])
