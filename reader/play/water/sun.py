"""Sunrise, sunset and noon for ships far from where the game began, each followed, beside the sun of her own longitude. sun.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); from freesail.world import knowledge; from datetime import timedelta
w=sea(None,(),start='1805-06-12T10:00',cap=3,pos='49 30 N 6 00 W')
for n,p in (('West','48 00 N 15 00 W'),('East','51 00 N 1 30 E'),('Near','49 32 N 6 03 W')): print(w.world_order(f'ship: a merchant brig "{n}" of Britain at {p}, bound for Falmouth, intent: bound for Falmouth',source=knowledge.OWNER_SOURCE).text[:110])
w.run(60); o=w.position; t0=w.sun_times()
for who in ('the ship','West','East','Near'):
    print(w.follow(who).text); w.run(120); t=w.sun_times(); d=(w.position.lon_deg-o.lon_deg)*240; tr=w._sun_now().transit(w.clock.ship_time,getattr(w,'sun_x',w.ship_x))
    print(f'  {who:9} at {format_position(w.position)}: sunrise {str(t.sunrise)[11:19]} sunset {str(t.sunset)[11:19]} noon {str(tr)[11:19]} | {w.daylight} | noon by her longitude should be {-d/60:+.1f} min from the start ship; the game has {((tr-NOON).total_seconds()/60 if who!="the ship" else 0):+.1f}'); NOON=tr if who=='the ship' else NOON
    print('   ',w.submit('sunset').text[:160])
# a far ship made into a hull, sailed on, and her sunrise said in her log
w.follow('East'); v=w.sea_vessels.find('East'); w.run(20*3600); h=v.crew
print('EAST log:',[(str(w.clock.start+timedelta(seconds=e.tick))[11:16],e.text[:60]) for e in h.log if e.kind.startswith(('sun.','colours'))],'at',format_position(h.position)); print('FIRST log:',[(str(w.clock.start+timedelta(seconds=e.tick))[11:16],e.text[:60]) for e in w.first_hull.log if e.kind.startswith(('sun.','colours'))],'at',format_position(w.first_hull.position))
