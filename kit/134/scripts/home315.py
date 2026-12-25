"""'run home to' what a fishing intent kept as her home: every port, feature and a pricked place, in the World and in a woken hull."""
from tests.test_brains import world_at, put
from freesail.world.captains import read_intent, plain_position
from freesail.world.geo import Position
w = world_at(49.5, -5.5)
f = put(w, "smack", "britain", {"lat_deg":49.49,"lon_deg":-5.49}, "bound for Falmouth", intent="fish on the Eddystone ground for 20 hours from Plymouth", name="Fanny") if False else put(w, "merchant brig", "britain", {"lat_deg":49.49,"lon_deg":-5.49}, "bound for the Start", intent="bound for the Start", name="Fanny")
w.run(61); hull = f.crew; print("hull", hull is not None and hull.shape)
bad = {"world": [], "hull": []}; n = 0
names = [p.name for p in w.ports.ports.values()] + [x.name for x in w.chart.features.values()] + [x.id for x in w.chart.features.values()] + [plain_position(Position(49.2+i*0.0137, -5.0-i*0.0211)) for i in range(60)]
for where, ww in (("world", w), ("hull", hull)):
    for name in names:
        try: i = read_intent(ww, f"fish on the Eddystone for 20 hours from {name}")
        except ValueError as e: continue
        n += 1
        port = ww.ports.find(i.origin) if getattr(ww, "ports", None) and ww.ports.ports else None
        home = port.name if port is not None else i.origin
        try:
            j = read_intent(ww, f"run home to {home}")
            if j.destination != i.origin: bad[where].append((name, i.origin, j.destination))
        except ValueError as e: bad[where].append((name, i.origin, str(e)[:70]))
print("read", n, {k: (len(v), v[:8]) for k, v in bad.items()})
