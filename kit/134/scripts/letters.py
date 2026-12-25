# a letter for another ship: by the cutter that passes the player first; by the pilot; by the quay
from freesail.world.crews import promote
from tests.test_brains import put, world_at
w = world_at(50.02, -5.02); port = w.ports.find("Falmouth")
v = put(w, "cutter", "britain", w.position.advanced(3*1852, 0), "bound for Falmouth", name="Raven"); h = promote(w, v)
e = w.world_order('message: by a cutter from Falmouth from the Port Admiral to "Raven": "For Raven alone." [reason: a test]', "the test"); print(e.data.get("result"), e.text[:140])
c = next(x for x in w.vessels.vessels if x.letter is not None); print("addressed to hull", c.letter.to_hull, "Raven is", h.id)
c.position = w.position.advanced(120, 0); n, m = len(w.log), len(h.log); w.run(60)
print("PLAYER:", [x.text[:110] for x in w.log[n:] if "message" in x.kind or "letter" in x.text]); print("RAVEN:", [x.text[:110] for x in h.log[m:] if "message" in x.kind or "letter" in x.text]); print("carrier still has it", c.letter is not None)
import freesail.world.orders as O
print("a letter left at a port can name a ship:", O._MESSAGE_AT.match('message: at Falmouth from the Admiral to "Raven": "x"') is not None)
