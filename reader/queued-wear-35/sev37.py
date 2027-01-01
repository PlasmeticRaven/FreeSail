import sys,os,math; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_ports import world_at,events,at_anchor_in
from datetime import datetime
def end(w,n,T,tag,secs=2700):
    w.run(secs); d=w.ship.dyn; print('##',t,tag,'| steers',d.helm_mode.value,round(math.degrees(d.target_heading)%360),'head',round(math.degrees(d.heading)%360),'kn',round(d.u*1.944,1),'pending',w.ship.extra.get('course_pending'),flush=True)
    for e in list(w.log)[n:]:
        if e.kind in('helm.order','helm.course_given','work.belayed','evolution.done_already','ship.wore','ship.tacked','ship.missed_stays','evolution.failed') or 'Could not' in e.text: print('     ',e.tick-T,e.kind,e.text[:210])
def sea(head,seq,gap):
    w=world_at({"lat_deg":49.6,"lon_deg":-5.4},heading=head,wind=0.0,speed=4.0); w.submit('set plain sail'); w.run(600); n=len(w.log);T=w.clock.tick
    for o in seq: w.submit(o); w.run(gap)
    end(w,n,T,(head,seq,gap))
for g in (45,120): sea(270.0,['steer NE','steer NW'],g); sea(90.0,['steer NE','steer NW'],g); sea(90.0,['steer NE','steer W by N'],g)
w=at_anchor_in({"lat_deg":50.1631,"lon_deg":-5.0345},heading=0.0,wind=0.0,start=datetime(1805,6,14,10,0)); w.submit('get under way')
while w.at_anchor: w.run(10)
n=len(w.log);T=w.clock.tick
for o in ('steer SE by S','steer NE','steer SW'): w.submit(o); w.run(45)
end(w,n,T,'anchor SE by S, NE, SW')
