from freesail.world.crews import promote
from freesail.world.ordnance import _hoy_off
from freesail.world.geo import bearing_and_distance
import freesail.world.orders as O
from tests.test_brains import put, world_at
nm=lambda a,b: round(bearing_and_distance(a,b)[1]/1852,2)
w = world_at(50.02, -5.02); port = w.ports.find("Falmouth")
v = put(w, "cutter", "britain", port.anchorage.position, "bound for Falmouth", name="Raven"); h = promote(w, v)
i = _hoy_off(h.dealings, port, True, 2.0); hoy = w.vessels.get(i)
t = hoy.client(w).position; print("the hoy sent for by Raven steers for a place", nm(t, h.position), "miles from Raven and", nm(t, w.position), "from the player")
m = O._MESSAGE_AT.match('message: at Falmouth from the Admiral to "Raven": "For her."'); print("origin read as:", repr(m.group("origin")))
# following another hull: who does a vessel in company keep with?
from freesail.world.ships import first_hull_current
print("w.follow" , [a for a in dir(w) if "follow" in a])
