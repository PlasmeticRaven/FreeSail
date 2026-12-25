import sys,os; sys.path[:0]=['.','tests']
import test_road_too_deep as T
from freesail import units
w=T._bound_in("gibraltar", 36.090, -5.395, 45.0, wind_from_deg=250.0)
print(os.path.basename(os.getcwd()))
last=None
for i in range(150):
    w.run(60)
    c=w.captain; d=w.chart.depth_at(w.position) if hasattr(w.chart,'depth_at') else None
    doing=str(w.readings.value("manoeuvre_in_hand")); no=None if w.at_anchor else T.scripts.no_anchoring_here(w.ship)
    print(w.clock.tick, f"{w.position.lat_deg:.5f} {w.position.lon_deg:.5f}", f"road {T._off_the_road(w,'gibraltar'):.2f}", c.state, '|', doing, '|', (no or 'GROUND')[:60], '|', c._business.get('lies_to_till'))
    if w.at_anchor: break
for e in w.log:
    if e.kind in('order.accepted','order.rejected'): print('  ',e.tick,e.kind,(e.data or {}).get('order'),e.text[:150])
