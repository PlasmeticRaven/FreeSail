# the reviewer's pilot, with a letter waiting at the port for the player's captain
from freesail.world.crews import promote
from tests.test_brains import put, world_at
w = world_at(49.5, -5.5); port = w.ports.find("Falmouth")
print(w.world_order('message: at Falmouth from the Admiralty: "For the captain of the Amazon." [reason: a test]', "the test").text)
v = put(w, "cutter", "britain", port.outer_road.position.advanced(2000, 0), "bound for Falmouth", name="Raven"); h = promote(w, v); d = h.dealings
d._launch_cutter(port, "bring"); c = d._cutter()
for m in range(1, 31):
    c.tick(w, 60); d._tick_pilot(m*60)
    if d.pilot is None and d.cutter_hailed and not d.hail_answer: d.answer_pilot("take the pilot")
    if d.pilot is not None: break
print("Raven's pilot", d.pilot is not None, "letters left at Falmouth", len(port.letters))
print("RAVEN:", [x.text[:120] for x in h.log if "letter" in x.text.lower()]); print("PLAYER:", [x.text[:100] for x in w.log if "letter" in x.text.lower() and "World order" not in x.text])
