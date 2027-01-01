"""A consort (the Medusa, her own captain by the rules, crewed) ordered to keep station on the Amazon; the Amazon goes round the Lizard ahead of her. What her captain and her lookout do and say. consort.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
med=dict(id='medusa',description='frigate',name='Medusa',nation='britain',position='49 59.0 N 5 18.5 W',heading_deg=130,goal='patrolling off the Lizard within 10 miles',intent='keep the station off the Lizard within 10 miles',colours='shown',under_the_orders_of='the ship')
w=game('49 56.6 N 5 14.0 W',heading=90,speed=5,ships=[med],orders=['set the topsails','set the foresail']); w.run(180); v=w.vessels.find('Medusa'); last=None
print('crewed?',v.crew is not None); from freesail.world import knowledge
for o in ('ship "Medusa": order keep station twenty cables astern of the Amazon',): e=w.world_order(o,source=knowledge.OWNER_SOURCE); print(e.kind,e.text[:250])
course=[(0,'steer east'),(35,'steer north east'),(70,'steer north'),(100,'steer north west'),(115,'heave to')]; seenlog=0
for k in range(200):
    for m,o in course:
        if m==k: say(w,o)
    w.run(60); r=has(w,v); hl=v.crew.lookout if v.crew is not None else None; back=None
    if v.crew is not None:
        lg=list(v.crew.log); 
        for e in lg[seenlog:]:
            if e.kind.startswith(('station','captain','lookout.sail','lookout.made','lookout.land')) or 'Amazon' in e.text or 'shut in' in e.text: print('      HER LOG',w.clock.ship_time.strftime('%H:%M'),e.kind,'|',e.text[:220])
        seenlog=len(lg)
    if r!=last or k%30==0: print(f'{w.clock.ship_time:%H:%M} she is at {format_position(v.position)}, {nm(w.position,v.position):.1f} miles; we at {format_position(w.position)}; our lookout by the rule: {r}; {[x.text[:120] for x in list(w.log)[-12:] if "rigate" in x.text or "Medusa" in x.text]}'); last=r
