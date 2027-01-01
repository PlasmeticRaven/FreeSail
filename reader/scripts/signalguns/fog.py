import sys; M0=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/sg/play.py').read())
from datetime import datetime; from freesail.world.geo import destination; from tests.test_brains import put; from tests.test_known_truths import CUTTER,_sea_at
F='make the fog signal to heave to'; F2='make the fog signal to tack'
def fogw(nm=1.0,loaded=None,loose=False,enemy=None,vis='a cable',ship=CUTTER):
    w=_sea_at(49.5,-5.5,ship,datetime(1805,6,12,10,0),climatology=True,sky={"weather":"fog","visibility":vis},crewed={"cap":3}); o=destination(w.position,90,nm*1852); c=put(w,'brig-sloop','britain',{"lat_deg":o.lat_deg,"lon_deg":o.lon_deg},'bound for Falmouth',intent='bound for Falmouth',name='Harpy')
    e=None
    if enemy: p=destination(w.position,200,enemy*1852); e=put(w,'cutter','france',{"lat_deg":p.lat_deg,"lon_deg":p.lon_deg},'bound for Brest',intent='bound for Brest',name='Renard',colours='shown')
    w.run(60); w.submit('heave to'); c.crew and c.crew.submit('heave to')
    for g in w.ship.guns.values(): g.cast_loose,g.loaded=loose,loaded
    return w,c,e
def show(w,c,t): log(w,t); log(c.crew,t,'Harpy')
m=M0
if m=='three':
    for a in (dict(),dict(loaded=R),dict(loose=True),dict(loose=True,loaded=R)):
        w,c,_=fogw(**a); t=w.clock.tick; print('##',a); q(w,F); w.run(800); show(w,c,t); h=[x for x in S.player_locker(w).flying if x.book=='fog']; print('   fired',[x.guns_fired for x in h],[x.ready_at-t for x in h])
if m=='enemy':
    for ld in (R,None):
        for vis in ('a cable','a mile'):
            w,c,e=fogw(loaded=ld,enemy=.08 if vis=='a cable' else .4,vis=vis); print('## secured, loaded',ld,'an enemy by, vis',vis,'| captain',w.captain is not None,'sees',S._keeps_her_shot(w),[i['words'][:90] for i in w.readings['strangers']['items']]); t=w.clock.tick; q(w,F); w.run(500); show(w,c,t); state(w)
    w,c,e=fogw(loaded=R); q(w,'beat to quarters'); w.run(300); t=w.clock.tick; print('## at quarters, secured and loaded'); q(w,F); w.run(500); show(w,c,t)
if m=='two':
    for ld in (None,R):
        w,c,_=fogw(loaded=ld); t=w.clock.tick; print('## two together, loaded',ld); q(w,F,F2); w.run(900); show(w,c,t); print('   fired',[(x.meaning[:20],x.guns_fired,x.ready_at-t,x.breaks_out-t) for x in S.player_locker(w).flying])
if m=='comes':  # the enemy comes in sight while the shot is drawn
    w,c,e=fogw(loaded=R); t=w.clock.tick; q(w,F); w.run(60); p=destination(w.position,200,.07*1852); e=put(w,'cutter','france',{"lat_deg":p.lat_deg,"lon_deg":p.lon_deg},'bound for Brest',intent='bound for Brest',name='Renard',colours='shown'); w.run(20); print('   in sight',[i['words'][:80] for i in w.readings['strangers']['items']],'keeps',S._keeps_her_shot(w)); state(w); w.run(680); show(w,c,t); state(w)
if m=='nobody': # no captain by the rules aboard; the default game; an enemy by night
    from freesail.api.session import make_world; from freesail.core.world import Scenario
    w=make_world(7,'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,12,23,0),nation='britain',position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth'],wind_from_deg=270,wind_speed_kn=8)); print('captain',w.captain); w.run(5); p=destination(w.position,90,.5*1852); e=put(w,'frigate','france',{"lat_deg":p.lat_deg,"lon_deg":p.lon_deg},'bound for Falmouth',intent='bound for Falmouth',name='Gloire',colours='shown'); w.run(200)
    for g in w.ship.guns.values(): g.cast_loose,g.loaded=False,R
    print([i['words'][:100] for i in w.readings['strangers']['items']],'keeps',S._keeps_her_shot(w)); t=w.clock.tick; q(w,O); w.run(500); log(w,t); state(w)
if m=='save':
    from freesail.core import replay as P; from freesail.api.session import ship_factory; from pathlib import Path
    w=_sea_at(49.5,-5.5,CUTTER,datetime(1805,6,12,10,0),climatology=True,sky={"weather":"fog","visibility":"a cable"},crewed={"cap":1}); w.world_order('ship: a brig-sloop "Harpy" of Britain at 49 30.0 N 5 28.5 W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(60); w.submit('heave to'); w.run(60); t=w.clock.tick; q(w,F,F2); w.run(70); f=Path(os.environ['S'])/'sg/fs.json'; P.save_to_file(w,f); c=lambda g:g.vessels.find('Harpy').crew
    def on(g,x): g.run(600); print('  ',x,[(e.tick-t,e.kind[7:]) for e in g.log if e.tick>=t and 'signal' in e.kind],[h.guns_fired for h in S.player_locker(g).flying],'Harpy',[(e.tick-t,e.text[:60]) for e in c(g).log if e.tick>=t and e.kind in('signal.seen','signal.read')][:4],g.log.digest()[:10])
    on(w,'on')
    for how in('checkpoint','replay','until'):
        if how=='replay': P.checkpoint_path(f).unlink()
        g,r=P.load_report(f,ship_factory,**({'until_tick':t+40} if how=='until' else {})); print('##',how,r.how); on(g,how)
if m=='midway':
    for quarters in (False,True):
        w,c,_=fogw(loaded=R,vis='a mile'); t=w.clock.tick; print('## midway, quarters',quarters); q(w,F); w.run(60); p=destination(w.position,200,.4*1852); put(w,'cutter','france',{"lat_deg":p.lat_deg,"lon_deg":p.lon_deg},'bound for Brest',intent='bound for Brest',name='Renard',colours='shown'); w.run(30); print('   keeps',S._keeps_her_shot(w),'tick',w.clock.tick-t); state(w)
        if quarters: q(w,'beat to quarters','cast loose the guns','load with round shot')
        w.run(600); show(w,c,t); state(w)
