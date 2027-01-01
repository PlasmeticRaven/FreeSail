"""The Medusa in company, under the Amazon's orders; the Amazon goes close round the Lizard ahead of her. What she does while the land is between, and where she goes. consort.py K CAP (0: sailed by her plan; 3: crewed, her captain by the rules) [miles astern]"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); cap=int(sys.argv[2])
med=dict(id='medusa',description='frigate',name='Medusa',nation='britain',position='49 58.8 N 5 15.9 W',heading_deg=150,goal='in company with the ship',colours='shown',under_the_orders_of='the ship')
from freesail.world import knowledge
if cap: med.update(intent='keep the station off the Lizard within 10 miles',goal='patrolling off the Lizard within 10 miles')
w=game('49 56.7 N 5 11.6 W',heading=60,speed=5,ships=[med],orders=['set the topsails','set the foresail'],cap=cap,wind=(250,14)); L=Log(w); v=w.vessels.find('Medusa'); last=None; n=0; w.run(120); print('crewed',v.crew is not None,'| goal',v.goal)
way=[Position(49.96,-5.13),Position(50.02,-5.05)]; leg=0
for k in range(150):
    if k%5==0:
        b,d=bearing_and_distance(w.position,way[leg])
        if d<700 and leg<len(way)-1: leg+=1; b,d=bearing_and_distance(w.position,way[leg])
        b=b if abs(b)>6.4 else math.degrees(b); w.submit(f'steer {b%360:.0f}')
    if cap and k%25==0: print('   ',w.world_order('ship "Medusa": order keep station five cables astern of the Amazon',source=knowledge.OWNER_SOURCE).text[:200])
    w.run(60); r=has(w,v); s=seen(w).get('medusa')
    for x in L.new(kinds=('lookout','signal','captain','station','squadron'),words=('frigate','sail','ship','Medusa','shut')): print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
    if v.crew is not None:
        g=list(v.crew.log)
        for e in g[n:]:
            if e.kind.startswith(('station','captain','sail.out','sail.in','lookout.sail','lookout.made','lookout.sighting','lookout.land_ahead')) and not any(t in e.text for t in ('bearing E by','Point','Cove')): print('      HER LOG',w.clock.ship_time.strftime('%H:%M'),e.kind,'|',e.text[:230])
        n=len(g)
    if (r,bool(s))!=last or k%20==0: print(f'{w.clock.ship_time:%H:%M} she is at {v.position.lat_deg:.3f} {v.position.lon_deg:.3f}, {nm(w.position,v.position):.1f} miles; we at {w.position.lat_deg:.3f} {w.position.lon_deg:.3f}; rule: {r}; lookout has {s}'); last=(r,bool(s))
