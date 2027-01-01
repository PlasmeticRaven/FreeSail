import sys,os,math; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_ports import world_at,events
def go(seq,gap,head,wind=0.0,kw='frigate-36'):
    w=world_at({"lat_deg":49.6,"lon_deg":-5.4},ship=f'data/ships/{kw}.yaml',heading=head,wind=wind,speed=4.0); w.submit('set plain sail'); w.run(900); n=len(w.log)
    for o in seq: w.submit(o); w.run(gap)
    w.run(2400); d=w.ship.dyn
    print(t,kw,seq,gap,'from',head,'wind',wind,'| steers',d.helm_mode.value,round(math.degrees(d.target_heading)%360),[e.text[-75:] for e in list(w.log)[n:] if e.kind in('ship.wore','ship.tacked','helm.course_given')],flush=True)
for h in (90.0,270.0):
    for a in ('wear ship','tack ship','steer W by N' if h==90 else 'steer ENE','steer SW' if h==90 else 'steer SE'):
        for g in (30,100): go([a,'steer S'],g,h)
go(['wear ship','steer S'],30,90.0,wind=3.0); go(['wear ship','steer S'],30,270.0,wind=3.0); go(['wear ship','steer S'],30,270.0,wind=350.0)
