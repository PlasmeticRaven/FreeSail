import freesail.world.captains as C
from tests.test_captains import world_at, FLY_LIES, CARRICK_BRIG
from freesail.world.regimes import figures_of_ship
w = world_at(FLY_LIES.lat_deg, FLY_LIES.lon_deg)
for words in ("bound for Falmouth", "bound for Falmouth via the Lizard"):
    i = C.read_intent(w, words); pl = C.Planner(w); f = figures_of_ship(w.ship)
    new = pl.legs_for(i, FLY_LIES, "", f); fa = pl.found_arrived
    old = pl.legs_for(i, FLY_LIES, "", None)
    print(words, i.via, fa, [(l.words, l.kind) for l in new], [l.words for l in new]==[l.words for l in old])
from tests.test_crews import hove_to_world, _held_far_cutter
w = hove_to_world()
v, crew = _held_far_cutter(w, "50 09.9 N 5 02.3 W")
e = crew.submit("shape a course for Falmouth via the Lizard", actor="the captain")
print(e.kind, e.text); print(v.plan)
