from lib import *
from freesail.world import knowledge
# how far may she be and live, obeying the warning in the same minute; the real sea; the boat put at a distance and bearing from her ship by hand just before the warning
def one(kn,c,brg,which='boat',ship='data/ships/frigate-36.yaml',oars=False):
    G=[(0,12),(30,20),(60,30),(120,40),(240,kn),(900,kn)]; w,h=make(G,ship=ship,consort=None)
    while sea(w)[0]!='very heavy' and w.clock.tick<900*60: w.run(60); 
    if sea(w)[0]!='very heavy': return 'never very heavy'
    # back a few minutes: make the sea heavy by hand for the launching, then the real sea again
    from dataclasses import replace
    s=w.__dict__['_own'].sea; r=type(s).reading; s.reading=lambda: replace(r(s),state='heavy',words='a heavy sea')
    w.submit('heave to'); w.run(900); e=w.submit('go to the boat'); 
    if e.kind=='order.rejected': return e.text[:120]
    b=w.own; f=w.__dict__['_own'];
    p=destination(f.position,brg,c*185.2)
    if 1:
        sh=b.ship; dx,dy=(p.lon_deg-b.position.lon_deg)*60*1852*math.cos(math.radians(p.lat_deg)),(p.lat_deg-b.position.lat_deg)*60*1852; sh.dyn.x+=dx; sh.dyn.y+=dy
    d0=bearing_and_distance(b.position,f.position)[1]/185.2
    del s.reading; 
    for k in range(3):
        w.run(60)
        if any(e.kind=='boat.sea' for e in b.log): break
    t=w.clock.tick; d1=bearing_and_distance(b.position,f.position)[1]/185.2
    if oars: w.submit('out oars'); w.submit('give way')
    e=w.submit('come alongside')
    for k in range(14):
        w.run(60)
        if b.id not in w.hulls: break
    lost=f.dealings.boat.lost; return f'asked {c}, {d1:.1f} cables at the word; {"LOST" if lost else "hoisted in"} after {k+1} min' 
for kn in(42,50):
    for brg,n in((225,'to windward'),(45,'to leeward'),(135,'abeam of the wind')):
        for c in(1,2,3,4,5,7): print(kn,'kn',n,one(kn,c,brg)); sys.stdout.flush()
