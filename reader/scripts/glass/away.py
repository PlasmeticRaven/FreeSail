import sys; sys.argv=['x','none']
exec(open(sys.path[0]+'/edge5.py').read())
from freesail.world.geo import destination
def add(w,i,off,nm,nat='france'):
    w.vessels.serial+=1; n=vessel_from_spec(w,{"id":i,"description":"frigate","name":i.title(),"nation":nat,"position":destination(w.position,math.degrees(w.ship.heading)+off,nm*1852).to_dict(),"goal":"bound for 49 48 N 4 30 W"},w.vessels.serial); n.plan=[("lie_to",math.inf)]; w.vessels.add(n)
for far in(1.2,2.0,3.0,5.0):
  for stop in((),('hold your fire',),('secure the guns','secure from quarters')):
    w=setup([('old','frigate','france',33,.5)]); w.submit('load with round shot'); w.run(600); w.submit('engage the frigate to starboard'); w.run(300)
    for o in stop: w.submit(o)
    # she draws away, twenty minutes
    v=w.vessels.find('old')
    for k in range(20):
        d=.5+(far-.5)*(k+1)/20; v.position=destination(w.position,math.degrees(w.ship.heading)+33,d*1852); w.run(60)
    add(w,'new',45,.35); w.run(130)
    if stop==('secure the guns','secure from quarters'): w.submit('beat to quarters'); w.run(600)
    j={str(s.feature.modern):round(s.judged_m/1852,2) for s in w.lookout.sightings if s.seen_as=='sail'}; mk=battery_of(w.ship).target
    print('##',far,stop,'mark kept:',mk,j)
    for o in('engage the frigate to starboard','lay her aboard: the frigate','lay her aboard'): g(w,o,False,170)
