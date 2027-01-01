"""The trial `errand` to the moment its one course is given (36,000 s), then: SCRIPT nothing changed; PLAYER gives the same course, trims each glass, and answers a cry close ahead by going about, and gives the course again twenty minutes after; RULES a rules captain bound for Plymouth has her. looe.py CASE HOURS"""
import sys,math; sys.path.insert(0,'.'); sys.path.insert(0,'tools'); from pathlib import Path
import regatta as RG; from freesail.world.geo import bearing_and_distance as bd
CASE=sys.argv[1]; H=float(sys.argv[2]); q=RG.load_course(Path('data/regatta/situations/errand.yaml')); w=RG.fake_world(q)
w.run(35980 if CASE!='SCRIPT' else 35980)
def st(): 
    L=w.chart.coast_distance(w.position); return f'{w.clock.tick} {w.position.lat_deg:.4f} {w.position.lon_deg:.4f} head {math.degrees(w.ship.dyn.heading):.0f} {w.ship.dyn.speed*1.944:.1f} kn land {L[0]/1852:.2f} nm wind {math.degrees(w.wind.direction_from):.0f}'
print('at the gun',st(),flush=True); t0=w.clock.tick
if CASE!='SCRIPT':
    h=next(iter(w.own.__dict__.get('agents',{}).values()),None) or next(iter(w.agents.values())); h.stand_down('the play','the owner')
if CASE=='RULES': w.captain.set_intent('bound for Plymouth')
again=None; seen=t0
if CASE=='PLAYER': w.run(20); print('  ',w.submit('shape a course for 50 18.5 N 4 10 W').text[:400])
for k in range(int(H*120)):
    w.run(30)
    if CASE=='PLAYER':
        if k%60==0: w.submit('trim sails')
        cry=[e for e in w.log if e.tick>seen and e.kind=='lookout.land_ahead']; seen=w.clock.tick
        if any('lose ahead' in e.text for e in cry): e=w.submit('put her about'); print('  ',st(),'put about:',e.kind,e.text[:120]); again=w.clock.tick+1200
        if again and w.clock.tick>=again: again=None; print('  ',st(),w.submit('shape a course for 50 18.5 N 4 10 W').text[:200])
    if w.ground.aground or (CASE=='RULES' and w.at_anchor and w.clock.tick>t0+600): break
    if CASE=='PLAYER' and bd(w.position,type(w.position)(50.3083,-4.1667))[1]<1852: print('   come to her mark'); break
print(CASE,'AGROUND' if w.ground.aground else 'anchored' if w.at_anchor else 'afloat',st())
for e in w.log:
    if e.tick>=t0 and e.kind in('helm.course_given','ship.tacked','ship.wore','ship.aground','ship.anchored','lookout.land_ahead','order.accepted','sail.shaped','evolution.failed') and 'rim' not in e.text[:60]: print('     ',e.tick,e.kind,e.text[:170])
