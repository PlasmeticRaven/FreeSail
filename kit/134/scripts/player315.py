"""The player's own taking of a struck brig that has no brain, with no port open to him: by the order, and by the deck carried."""
from datetime import datetime
from freesail.combat import action
from freesail.core.world import Scenario
from freesail.world import prizes as P
from tests.test_brains import FRIGATE, make_world
def struck(ports, intent):
    w = make_world(7, FRIGATE, Scenario(start_time=datetime(1805,6,12,10,0), wind_from_deg=270.0, wind_speed_kn=14.0, gustiness=0.0, variability=0.0,
        position={"lat_deg":49.5,"lon_deg":-5.5}, region="channel-west", ports=ports, nation="britain"))
    w.submit("set plain sail"); w.submit("heave to")
    e = w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for the Start'); assert e.data.get("result")=="done", e.text
    if intent: assert w.world_order('ship "X": intent bound for the Start').data.get("result")=="done"
    w.run(61); b = w.vessels.find("X"); hull = b.crew
    print("   hull", hull is not None and hull.shape, "brain", b.brain is not None)
    if hull is not None:
        print("   ", w.world_order('ship "X": order heave to for a watch').text)
        w.run(120); action.strike(hull, False, "to the frigate")
    return w, b, hull
for ports, intent in ((["brest"], True), (["brest"], False), ([], False)):
    print(ports, "intent", intent)
    w, b, hull = struck(ports, intent)
    before = len(w.ship.extra["crew"].sailors)
    try:
        e = w.submit("take possession of her")
        print("   order:", e.kind, "|", e.text, e.data.get("result"))
    except Exception as x:
        print("   ORDER RAISED", type(x).__name__, x)
    print("   prize", P.is_prize(b), b.nation, b.role, b.intent_words, "ours", before, len(w.ship.extra["crew"].sailors), "fault", w.fault)
    try:
        w.run(60); print("   ran on", w.clock.tick, b.nation, hull and hull.captain.words())
        e = w.submit("take possession of her"); print("   again:", e.kind, "|", e.text)
    except Exception as x: print("   RUN RAISED", type(x).__name__, x)
