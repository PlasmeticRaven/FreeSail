"""Standard case 7 by a player's orders: in from sea under the port's own pilot, anchored, the night passed (or hours), and the pilot asked to take her out.
   round.py PORT IN_WIND OUT_WIND OUT_AT(ISO) [KNOTS] [save=PATH] [back=MINUTES]  ; prints what a player is told. Run from a worktree's top."""
import sys,yaml,tempfile,os; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
from freesail.world.geo import parse_position,bearing_and_distance,destination,format_position
FROM=dict(falmouth=('50 04.5 N 5 00 W',340),plymouth=('50 16.5 N 4 08.5 W',345),brest=('48 17 N 4 47 W',50),lisbon=('38 39.3 N 9 28 W',60),rochefort=('46 06 N 1 20 W',140))
NAT=dict(falmouth='britain',plymouth='britain',brest='france',lisbon='britain',rochefort='france')
def world(port,inw,outw,outat,kn=12,pos=None,heading=None,orders=('set plain sail',),speed=5,start='1805-06-14T08:00',ship='data/ships/frigate-36.yaml'):
    d=yaml.safe_load(open('data/scenarios/lesson-falmouth.yaml')); d['position']=pos or FROM[port][0]; d['ship'].update(heading_deg=FROM[port][1] if heading is None else heading,speed_kn=speed,file=ship); d['nation']=NAT.get(port,'britain'); d.pop('region',None); d['chart']='europe-west' if False else None; d.pop('chart'); d['region']='channel-west'; d['start']=start
    d['ports']=[port]; d['wind']=dict(gustiness=.15,variability=.15); d['orders']=list(orders)
    d['weather']['wind']=[dict(at='1805-06-14T00:00',from_deg=inw,knots=kn,air_mass='neutral')]+([dict(at='1805-06-15T00:00',from_deg=inw,knots=kn),dict(at='1805-06-15T02:00',from_deg=outw,knots=kn)] if outw!=inw else [])
    f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); yaml.safe_dump(d,f); f.close()
    try: sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf)
    finally: os.unlink(f.name)
    return w
SHOW=('port.','ship.aground','ship.afloat','ship.anchored','anchor','helm.','ship.boxed','ground','sail.reset','ship.strikes','lookout.land_ahead','ship.struck')
n=0
def clock(w): return w.clock.ship_time.strftime('%d %H:%M')
def show(w,all=False):
    global n
    L=list(w.log)
    for e in L[n:]:
        if all or e.kind.startswith(SHOW) or getattr(e,'actor','')=='the pilot' or 'pilot' in e.text.lower() or e.severity.name=='URGENT': print(f"   {w.clock.ship_time.strftime('%d ')}{(e.stamp or '')[-6:-1] if hasattr(e,'stamp') else e.tick} {e.kind}: {e.text[:330]}")
    n=len(L)
def say(w,x):
    show(w); e=w.submit(x); print(f'{clock(w)} > {x} -> {e.kind} | {e.text[:330]}'); show(w); return e  # (what is logged with the order is told too)
def depth(w):
    from freesail import units
    d=w.chart.depth_at(w.position); return None if d is None else round(d+float(getattr(w,'tide_height_m',0) or 0),1)
def where(w,tag=''): print(f"   == {clock(w)} {tag} {format_position(w.position)} head {w.ship.heading*57.2958:.0f} {w.ship.dyn.u*1.944:.1f} kn, water {depth(w)} m, {'AT ANCHOR' if w.at_anchor else 'under way'}{' AGROUND' if aground(w) else ''}, sails {[s for s,v in w.ship.sails.items() if v.is_set][:12]}")
def aground(w):
    L=[e.kind for e in w.log if e.kind in ('ship.aground','ship.afloat','ground.afloat','ship.floated')]; return bool(L) and L[-1]=='ship.aground'
def read(w,x): e=w.submit(x); global n; n=len(list(w.log)); print(f'{clock(w)} ? {x} -> {e.text[:420]}')
def until(w,f,hours,step=60,every=30):
    for k in range(int(hours*3600/step)):
        w.run(step); show(w)
        if f(w): return True
        if every and k and k%every==0: where(w)
    return False
def road(w,port): return w.ports.ports[port].outer_road.position if hasattr(w,'ports') and w.ports else None
def toward(w,p):
    from freesail import units; import math
    return units.point_name(math.radians(bearing_and_distance(w.position,p)[0]))
def come_in(w,port,hours=9):
    """as a player would: steered for the road every ten minutes, hove to near it, the pilot taken at his hail"""
    p=road(w,port); given=hove=False; last=''
    for k in range(6*60):
        if w.dealings.pilot is not None:
            if k%5==0 or not given:
                e=say(w,'let the pilot take her in'); given=e.kind!='order.rejected'
                if given: break
        elif any(e.kind=='port.pilot_hail' and w.clock.tick-e.tick<70 for e in w.log): say(w,'take the pilot')
        d=bearing_and_distance(w.position,p)[1]/1852
        if d<.7 and not hove and w.dealings.pilot is None: say(w,'heave to'); hove=True
        elif (k%10==0 and not hove) or (hove and w.dealings.pilot is not None and not given):
            t=toward(w,p)
            if t!=last or hove: say(w,'steer '+t); last=t; hove=False
        w.run(60); show(w)
        if aground(w): break
    until(w,lambda w:w.at_anchor or aground(w) or any(e.kind=='port.pilot_berth' for e in w.log) ,hours); where(w,'END OF THE WAY IN')
if __name__=='__main__':
    port,inw,outw,outat=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; kw=dict(a.split('=') for a in sys.argv[5:] if '=' in a); kn=float(kw.get('kn',12))
    from datetime import datetime
    w=world(port,inw,outw,outat,kn); come_in(w,port)
    if not w.at_anchor and not aground(w): say(w,'come to an anchor'); until(w,lambda w:w.at_anchor,.5); w.run(600); show(w)
    say(w,'furl the sails') if False else None; read(w,'the pilot'); read(w,'the port')
    t=datetime.fromisoformat(outat); w.run(max(0,int((t-w.clock.ship_time).total_seconds()))); show(w); where(w,'MORNING'); read(w,'the pilot'); read(w,'ask the pilot when the tide serves')
    e=say(w,'let the pilot take her out')
    if kw.get('back'): until(w,lambda w:False,float(kw['back'])/60); say(w,'I have the conn'); say(w,'take the conn from the pilot')
    start=w.position; end=until(w,lambda w:aground(w) or any(x.kind=='port.pilot_conn' and 'she is out by' in x.text for x in w.log),7); where(w,'END OF THE WAY OUT'); read(w,'the port')
    print('RESULT',port,inw,outw,outat,'OUT' if end and not aground(w) else 'AGROUND' if aground(w) else 'NOT OUT','digest',w.log.digest()[:12])
