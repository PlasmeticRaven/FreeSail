from scene import *
from freesail.agents.seat import seat_player
from freesail.world import prizes
from tests.test_prizes import _frigate
from tests.test_ship_lost_in_the_replay import _held_by

out = Path(sys.argv[1])


def older(w, x, label, n):
    x.captain.seated, x.captain.stand_in = True, False
    return openit(w, out / n, label)


# the player himself prize master
w = _frigate()
w.submit("set plain sail")
w.submit("heave to")
w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest')
w.world_order('ship "X": intent bound for Brest')
w.run(61)
w.world_order('ship "X": order heave to for a watch')
w.run(60)
x = w.vessels.find("X").crew
h = _held_by(x, CAPTAIN, "old")
w.run(60)
x.submit("strike the colours")
w.run(65)
w.world_order(f"person: Mr Ward comes aboard as {W}")
s = seat_player(w, "officer", door="console")
print("player", s.station.name, s.station.person)
print(
    w.submit("take possession of her").kind,
    "player now at",
    getattr(s.world, "id", None),
    s.station.name,
)
old = next(p for p in w.registry.persons() if p.name == h.station.person)
movement.put_aboard(w, old, w.own)
w.run(60)
openit(w, out / "p0.json", "player is prize master; own build")
older(w, x, "player is prize master; older marks", "p1.json")
# retaken with the old captain still aboard us
w, x, h = taken()
old = next(p for p in w.registry.persons() if p.name == h.station.person)
movement.put_aboard(w, old, w.own)
w.run(60)
v = w.vessels.find("X")
prizes.retake(w, v, by="a test", how="retaken")
w.run(60)
openit(w, out / "q0.json", "retaken, old captain still aboard us; own build")
older(w, x, "retaken; older marks", "q1.json")
