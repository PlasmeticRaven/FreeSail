"""From a save of drawn.py: how high the land hides the chase, from the masthead's eye and from the deck's. heights.py K SAVE..."""
import sys; sys.path.insert(0,'.'); from freesail.core import replay; from freesail.api.session import ship_factory; from freesail.world import sight; from freesail.world.ships import _ground_and_tide; from freesail.world.geo import bearing_and_distance
for p in sys.argv[2:]:
    w,_=replay.load_report(p,ship_factory); v=w.vessels.find('Renard'); g,t=_ground_and_tide(w); d=bearing_and_distance(w.position,v.position)[1]/1852
    print(p.split('/')[-1],f'{d:.2f} miles; her masthead {v.height_m:.1f} m, deck {v.deck_m:.1f} m;',*[f'from {n} ({e:.1f} m) the land hides her to {g.hides(w.position,v.position,d,e,0.0,99.0,t):.1f} m, {sight.sees(e,v,d,20.0,"day",w.position,g,t)};' for n,e in (('the masthead',w.lookout.height_of_eye_m),('the deck',6.5))])
