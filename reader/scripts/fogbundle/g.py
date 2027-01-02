import sys,os; A=sys.argv[1:]; sys.argv=['x','none']
exec(open(os.environ['S']+'/sg/fog.py').read().split("m=M0\n")[0].replace("M0=sys.argv[1]; sys.argv=['x','none']","M0='none'"))
from freesail.world.ships import _sound_of; m=A[0]
def co(nm=1.5,vis='a cable',cap=3,kind='brig-sloop',ld=R,loose=False,ship=CUTTER,nat='britain',under=True):
    w=_sea_at(49.5,-5.5,ship,datetime(1805,6,12,10,0),climatology=True,sky={"weather":"fog","visibility":vis},crewed={"cap":cap}); o=destination(w.position,90,nm*1852); v=put(w,kind,nat,{"lat_deg":o.lat_deg,"lon_deg":o.lon_deg},'bound for Falmouth',intent='bound for Falmouth',name='Harpy')
    if under: v.under_orders_of='the ship'
    w.run(60)
    if v.crew is not None and under: v.crew.under_orders_of='the ship'
    w.submit('heave to'); v.crew and v.crew.submit('heave to')
    for g in v.crew.ship.guns.values(): g.cast_loose,g.loaded=loose,ld
    return w,v
def gst(s): return collections.Counter((('loose' if g.cast_loose else 'secured'),g.loaded.value if g.loaded else 'empty') for g in s.guns.values())
def rd(v): return sorted({t for t in (G.battery_of(v.crew.ship).fired_tick or {}).values() if t>0})
def heard(w,t): return [(e.tick-t,e.text[:80]) for e in w.log if e.tick>=t and 'heard in the fog' in e.text]
def pin(w,v,nm): p=destination(w.position,90,nm*1852); v.position=type(v.position)(p.lat_deg,p.lon_deg); 
fg=lambda v:S.vessel_locker(v).fog_gun
def watch(w,v,secs,step=60):
    t=w.clock.tick; out=[]; last=None
    while w.clock.tick<t+secs:
        w.run(step); h=fg(v); n=(h and h.guns_fired,_sound_of(v,1.5),_sound_of(v,.9))
        if n!=last: out.append((w.clock.tick-t,n)); last=n
    return out
if m=='three': # the consort's gun, by how her guns are
    for a in (dict(),dict(ld=None),dict(loose=True,ld=None),dict(loose=True)):
        w,v=co(**a); t=w.clock.tick; v.crew.submit('cease the fog signals'); t=w.clock.tick; e=v.crew.submit('keep the fog signals'); print('##',a,e.text[:120]); print('   seen',watch(w,v,4000)); log(v.crew,t,'Harpy'); print('   we hear',heard(w,t)); print('   at',[x-t for x in rd(v)],gst(v.crew.ship),'rounds of action',G.battery_of(v.crew.ship).rounds_fired)
if m=='us': # the player's ship: alone in command of a consort; under orders herself
    for under in (0,1):
        w,v=co(.5); 
        if under: v.under_orders_of=v.crew.under_orders_of=''; w.under_orders_of='the Harpy'
        for g in w.ship.guns.values(): g.cast_loose,g.loaded=False,R
        t=w.clock.tick; print('## under orders' if under else '## commanding'); q(w,'keep the fog signals'); w.run(2400); log(w,t); print('   Harpy hears',heard(v.crew,t),'fired',[x-t for x in sorted({y for y in (G.battery_of(w.ship).fired_tick or {}).values() if y>0})]); state(w)
if m=='action': # an enemy comes while the half-hour's gun is being readied / between; quarters; cast loose; then no enemy
    w,v=co(1.0,vis='a mile' if 0 else 'a cable'); s=v.crew.ship; t=w.clock.tick; v.crew.submit('cease the fog signals'); v.crew.submit('keep the fog signals'); w.run(700); print('fired',[x-t for x in rd(v)],gst(s)); q(v.crew,'beat to quarters','cast loose the guns'); w.run(600); print('at quarters',gst(s)); print(watch(w,v,4200)); print(gst(s),'fired',[x-t for x in rd(v)]); q(v.crew,'secure the guns'); print(watch(w,v,3000)); print(gst(s),[x-t for x in rd(v)]); log(v.crew,t,'Harpy')
if m=='flicker': # the sight going to and fro over the mile
    w,v=co(1.5,ld=None); t=w.clock.tick; n=[]; 
    for i in range(20):
        w.conditions.__dict__['visibility_nm']=.5 if i%2 else 1.2; x=v.crew.conditions; 
        w.run(300); n.append((w.clock.tick-t,round(float(w.conditions.visibility_nm),2),S.light_now(v.crew)))
    print(n[:6]); print('fired',[x-t for x in rd(v)]); log(v.crew,t,'Harpy')
if m=='anch' : pass
if m=='draw': # our own night/fog signal, shot one after another, an enemy comes at 130 s; signal still whole?
    for when in (None,90,200,300):
        w,c,_=fogw(loaded=R,vis='a mile'); t=w.clock.tick; print('## enemy at',when); q(w,F); 
        for s_ in range(0,780,10):
            w.run(10)
            if when and s_+10==when: p=destination(w.position,200,.4*1852); put(w,'cutter','france',{"lat_deg":p.lat_deg,"lon_deg":p.lon_deg},'bound for Brest',intent='bound for Brest',name='Renard',colours='shown')
            if (s_+10)%60==0 and s_<400: print('    ',s_+10,'empty',sum(g.loaded is None for g in w.ship.guns.values()),end='')
        print(); show(w,c,t); h=[x for x in S.player_locker(w).flying if x.book=='fog']; print('   fired',[(x.guns_fired,len(x.made_ready)) for x in h]); state(w)
if m=='twosig': # two together loaded; haul down in the middle; secure/quarters in the middle
    w,c,_=fogw(loaded=R); t=w.clock.tick; q(w,F,F2); w.run(900); show(w,c,t); print('   fired',[(x.meaning[:20],x.guns_fired,x.ready_at-t) for x in S.player_locker(w).flying]); state(w)
    w,c,_=fogw(loaded=R); t=w.clock.tick; q(w,F); w.run(100); q(w,'haul down the signal'); w.run(400); state(w); q(w,F); w.run(700); show(w,c,t); state(w)
if m=='twice':
    w,c=begin(loose=True,loaded=R); t=w.clock.tick; q(w,O); w.run(120); q(w,O); w.run(5)
    for g in w.ship.guns.values(): g.loaded=None
    w.run(600); both(w,c,t)
if m=='save':
    from freesail.core import replay as P; from freesail.api.session import ship_factory; from pathlib import Path
    f=Path(os.environ['S'])/'fb'/(A[2]+'.json')
    def on(g,x): g.run(2400); v=g.vessels.find('Harpy'); print('  ',x,'fired',[y-60 for y in rd(v)],'hoists',[(h.guns_fired) for h in S.player_locker(g).flying],'| heard',heard(g,0)[:6],g.log.digest()[:10],v.crew.log.digest()[:10])
    if A[1]=='mk':
        w=_sea_at(49.5,-5.5,CUTTER,datetime(1805,6,12,10,0),climatology=True,sky={"weather":"fog","visibility":"a cable"},crewed={"cap":1}); w.world_order('ship: a brig-sloop "Harpy" of Britain at 49 30.0 N 5 28.5 W, bound for Falmouth, intent: bound for Falmouth','t'); w.world_order('ship "Harpy": under the orders of the ship','t'); w.run(60); w.submit('heave to'); w.world_order('ship "Harpy": order heave to','t'); w.run(60); print(w.world_order('ship "Harpy": order keep the fog signals','t').text[:160]); q(w,F); w.run(int(A[3])); P.save_to_file(w,f); print('locker',fg(w.vessels.find('Harpy')) if hasattr(S.Locker(),'fog_gun') else 'old'); on(w,'on')
    else:
        import shutil
        for how in('checkpoint','replay','until'):
            g_=f.with_name(f'{A[2]}-{how}.json'); shutil.copy(f,g_); shutil.copy(P.checkpoint_path(f),P.checkpoint_path(g_)) if how=='checkpoint' else P.checkpoint_path(g_).unlink(missing_ok=True)
            g,r=P.load_report(g_,ship_factory,**({'until_tick':200} if how=='until' else {})); print('##',how,r.how,str(r.words)[:260]); on(g,how)
if m=='flick2':
    w,v=co(1.5,ld=None); t=w.clock.tick; L=S.light_now; st={'x':'fog'}; S.light_now=lambda _w:st['x']
    for i in range(12): st['x']='fog' if i%2 else 'day'; w.run(300)
    print('fired',G.battery_of(v.crew.ship).fired_tick and rd(v)); log(v.crew,t,'Harpy')
