import sys,os,re,json,math; sys.path.insert(0,os.getcwd()); M=(sys.argv+['x','x'])[1]
from datetime import datetime
from tests.test_known_truths import _sea_at
from tests.test_brains import put
from freesail.world.geo import destination,bearing_and_distance as bd
from freesail.combat.guns import battery_of
FR='data/ships/frigate-36.yaml'
def q(w,*o,n=330,**k):
    for x in o:
        e=w.submit(x,**k); print(f'   > {x} -> [{e.kind}] {e.text[:n]}')
    return e
def at(w,b,nm): p=destination(w.position,b,nm*1852); return {'lat_deg':p.lat_deg,'lon_deg':p.lon_deg}
def log(w,t=0,pat='.',n=170,who='us',lim=40):
    k=0
    for e in w.log:
        if e.tick>=t and re.search(pat,e.kind+' '+e.text):
            k+=1
            if k<=lim: print(f'      {who}[{e.tick-t}] {e.kind}: {e.text[:n]}')
def fired(w,t0=0,t1=10**9): 
    o={}
    for e in w.log:
        if t0<=e.tick<t1 and re.search(r'fired|firing|volley|broadside|musket',e.kind): o[e.kind]=o.get(e.kind,0)+1
    return o
def shots(w): return sum(int(getattr(g,'fired',0) or getattr(g,'rounds_fired',0) or 0) for g in w.ship.guns.values())
PN=[.3]
def pin(w,f,rel=-90,nm=None):
    nm=nm or PN[0]; c=f.crew; d=c.ship.dyn; h=float(w.ship.dyn.heading); d.heading=h; d.u=w.ship.dyn.u; d.v=w.ship.dyn.v; d.r=0.
    want=destination(w.position,(math.degrees(h)+rel)%360,nm*1852); b,m=bd(c.position,want); b=math.radians(b); d.x+=m*math.sin(b); d.y+=m*math.cos(b)
def go(w,f,secs):
    for _ in range(0,secs,20): pin(w,f); w.run(20)
def fight(nm=.12,foe='corvette',rel=-90,marines=True,friend=False,open_=True,foe_fires=True,foe_word='corvette',wait=1500):
    w=_sea_at(49.5,-5.5,FR,datetime(1805,6,12,10,0),weather=[{'at':datetime(1805,6,12,10,0).isoformat(),'from_deg':350,'knots':2.0}],sea=True,crewed={'cap':3}); w.submit('heave to'); w.run(300)
    w.submit('beat to quarters'); w.submit('clear for action'); w.submit('cast loose the guns'); w.submit('load with round shot'); w.run(1800); w.submit('serve out the small arms'); w.run(600); w.submit('run out the guns')
    f=put(w,foe,'france',at(w,(math.degrees(w.ship.heading)+rel)%360,nm),'bound for Falmouth',intent='cruise for prizes off the Lizard within 10 miles',name='Gloire',colours='shown')
    s_=put(w,'brig-sloop','britain',at(w,250,.3),'bound for Falmouth',intent='cruise off the Lizard within 20 miles',name='Harpy') if friend else None
    w.run(61); c=f.crew
    for o in ('heave to','beat to quarters','clear for action','cast loose the guns','load with round shot'): c.submit(o)
    w.run(wait)
    w.submit('run out the guns')
    pin(w,f); w.run(2); pin(w,f)
    if foe_fires: c.submit('run out the guns'); e=[c.submit(x) for x in ('engage the frigate to starboard','engage the frigate to larboard')]; bb=(bd(c.position,w.position)[0]-math.degrees(c.ship.heading))%360; e=c.submit(f"engage the frigate to {'starboard' if bb<180 else 'larboard'}"); print('  foe:',e.text[:110])
    go(w,f,60)
    if open_:
        b=(bd(w.position,c.position)[0]-math.degrees(w.ship.heading))%360; q(w,f"engage the {foe_word} to {'starboard' if b<180 else 'larboard'}",n=150)
        if marines: q(w,'marines fire at will','small arms fire at will',n=110)
    return w,f,s_
def bt(w): b=battery_of(w.ship); m=w.ship.extra.get('musketry'); return dict(mark=b.target,side=b.engaged,mode=str(b.mode),held=str(getattr(b,'held_by_order','')),marines=getattr(m,'mode',None),arms=getattr(m,'small_arms_mode',None),quarters=w.ship.extra['quarters'].at_quarters)

def tally(w,f,secs,lab=''):
    b=battery_of(w.ship); c=f.crew; fb=battery_of(c.ship); m=w.ship.extra.get('musketry'); r0,f0=b.rounds_fired,fb.rounds_fired; mk=lambda: sum(1 for e in w.log if e.tick>=t0_ and 'musket' in e.text and 'action' in e.kind); t0_=w.clock.tick; m0=0; t=w.clock.tick; go(w,f,secs); v=[e for e in w.log if e.tick>=t and re.search('musket|marine',e.kind+e.text) and 'action' in e.kind]
    print(f'   == {lab} {secs//60} min: our rounds {b.rounds_fired-r0}, musketry in {mk()} lines, hers {fb.rounds_fired-f0};',bt(w))
