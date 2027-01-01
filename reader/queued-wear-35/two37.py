import sys,os,math; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_ports import world_at,events
def go(seq,gap,head,kw,pre=None,show=True,sail=900):
    w=world_at({"lat_deg":49.6,"lon_deg":-5.4},ship=f'data/ships/{kw}.yaml',heading=head,wind=0.0,speed=4.0); w.submit('set plain sail'); w.run(sail)
    if pre: w.submit(pre); w.run(2)
    n=len(w.log); T=w.clock.tick
    for o in seq: w.submit(o); w.run(gap)
    w.run(2400); d=w.ship.dyn; print('##',t,kw,pre,seq,gap,'from',head,'| steers',d.helm_mode.value,round(math.degrees(d.target_heading)%360),'head',round(math.degrees(d.heading)%360),'pending',w.ship.extra.get('course_pending'),flush=True)
    if show: [print('     ',e.tick-T,e.kind,e.text[:200]) for e in list(w.log)[n:] if e.kind.startswith(('helm','ship.wor','ship.tack','evolution.w','evolution.d','work.bel','order.'))][:16]
for p in ('reef the topsails','take in the mainsail','trim sails'): go(['steer E','keep her full and by','steer SE by S'],60,90.0,'topsail-schooner',p,show=p=='reef the topsails')
go(['steer E','keep her full and by','steer SE by S'],60,90.0,'frigate-36','reef the topsails',show=False)
for kw in ('topsail-schooner','frigate-36','lugger'): go(['steer NE','wear ship','steer SE by S'],45,270.0,kw,None,show=kw!='lugger')
