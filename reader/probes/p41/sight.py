"""V40: a sail raised by her lookout by day in clear weather, by the game's own clock: a brig is set down a tenth of a mile
nearer each minute; when she is hailed, in what words, from what height; and when the brig has us in sight. `sight.py SHIP...`"""
import sys; sys.path[:0] = ["tests", "."]
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.geo import destination
from freesail.world import lookout as L
from tests.test_crews import put
for ship in sys.argv[1:]:
    sc = Scenario(wind_from_deg=0.0, wind_speed_kn=8.0, gustiness=0.0, variability=0.0, region="channel-west", position={"lat_deg": 49.0, "lon_deg": -6.5}, start_time=datetime(1805, 6, 14, 9), ship_heading_deg=270.0)
    w = make_world(7, f"data/ships/{ship}.yaml", sc); w.crewed_settings = {"cap": 0}; w.run(5)
    p = destination(w.position, 180.0, 27 * 1852.0); v = put(w, "merchant brig", "france", {"lat_deg": p.lat_deg, "lon_deg": p.lon_deg}, "bound for Brest")
    first = us = None
    for nm10 in range(250, 60, -1):
        n = len(w.log); v.position = destination(w.position, 180.0, nm10 / 10 * 1852.0); w.run(60)
        if us is None and w.vessels.strangers_of(w, v, set()): us = nm10 / 10
        said = [e for e in list(w.log)[n:] if "sail" in e.text.lower() and "height_of_eye_m" in (e.data or {})]
        if said and first is None: first = nm10 / 10; print(ship, "| raised at", first, "nm |", said[0].text[:160], "| height in the line", said[0].data["height_of_eye_m"], "| the masthead", L.masthead(w.ship))
        if first and us: break
    print("     the brig has us at", us, "nm; the lookout:", str(w.readings.words("lookout"))[:200] if hasattr(w, "readings") else "")
