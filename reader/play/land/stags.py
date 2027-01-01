"""A King's frigate with her own captain (the Medusa, cruising off the Lizard) has a French brig in chase, and she goes close round the Lizard. Her captain's log and course, the Amazon standing off to the southward as the one who watches. stags.py K. She runs on the Stags (carried fault 567's kind)"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); from freesail.world import knowledge
med=dict(id='medusa',description='frigate',name='Medusa',nation='britain',position='49 59.2 N 5 16.2 W',heading_deg=150,goal='patrolling off the Lizard within 10 miles',intent='keep the station off the Lizard within 10 miles',colours='shown')
ren=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 57.2 N 5 13.9 W',goal='bound for 49 56.8 N 5 11.0 W',colours='shown')
w=game('49 55.8 N 5 15.0 W',heading=180,speed=3,ships=[med,ren],wind=(270,14)); w.submit('heave to'); w.run(60); print(w.world_order('ship "Medusa": crewed',source=knowledge.OWNER_SOURCE).text[:200]); w.run(60); v=w.vessels.find('Medusa'); q=w.vessels.find('Renard'); n=0; turned=False; last=None; print('crewed',v.crew is not None)
for k in range(45):
    if not turned and q.position.lon_deg>-5.195: w.world_order('ship "Renard": bound for 50 02.5 N 5 03.5 W',source=knowledge.OWNER_SOURCE); turned=True
    w.run(60); hull=v.crew; r=None
    try: r=w.vessels.look_for(w,hull.position,hull.lookout.height_of_eye_m,q)
    except AttributeError as x: r='(no rule)'
    g=list(hull.log)
    for e in g[n:]:
        if e.kind.startswith(('captain','lookout.sail','lookout.made','lookout.land_ahead','helm.set','chase','signal','order.rejected','gun')) or 'brig' in e.text or 'shut in' in e.text: print('   ',w.clock.ship_time.strftime('%H:%M'),e.kind,'|',e.text[:240])
    n=len(g)
    if r!=last or k%20==0: print(f'{w.clock.ship_time:%H:%M} the chase {nm(hull.position,q.position):.1f} miles; Medusa at {hull.position.lat_deg:.3f} {hull.position.lon_deg:.3f} steering {math.degrees(hull.ship.heading):.0f}; Renard {q.position.lat_deg:.3f} {q.position.lon_deg:.3f}; her lookout by the rule: {r}'); last=r
