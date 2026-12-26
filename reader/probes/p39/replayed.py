"""V38: a small convoy under a commodore bound for Plymouth, played till he is in and the set is let go; saved; loaded by three roads and run on."""
import sys, json, yaml, tempfile; sys.path.insert(0, ".")
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
D = Path(tempfile.mkdtemp()); sc = yaml.safe_load(open("data/scenarios/convoy-six.yaml")); sc["position"] = {"lat_deg": 50.24, "lon_deg": -4.163}; sc.pop("standing_orders", None); sc["wind"]["from_deg"] = 225
def ship(n, lat, lon, intent, desc="merchant brig"):
    d = dict(id=n.lower(), description=desc, name=n, nation="britain", position=f"50 {lat} N 4 {lon} W", goal="bound for Plymouth", colours="shown", squadron="trade")
    if intent: d["intent"] = intent
    return d
sc["ships"] = [ship("Fly", "16.0", "09.6", "convoy the trade from Falmouth to Plymouth", "brig-sloop")] + [ship(f"M{i}", f"{15.6-.2*i:.1f}", f"{9.7+.1*i:04.1f}", "bound for Plymouth" if i % 2 == 0 else "") for i in range(4)]
sc["squadrons"] = [dict(id="trade", name="the trade", kind="convoy", commander="fly", members=["fly", "m0", "m1", "m2", "m3"], formation="order of sailing", columns=2, interval_cables=2, goal="convoy the trade from Falmouth to Plymouth")]
y = D / "s.yaml"; y.write_text(yaml.safe_dump(sc)); sf = load_scenario(str(y)); w = make_scenario_world(sf); begin(w, sf); w.submit("heave to")
pos = lambda g: {str(v.id): (round(v.position.lat_deg, 9), round(v.position.lon_deg, 9), v.state, v.done, repr(v.plan)[:200]) for v in g.vessels.vessels}
while w.squadrons.sets and w.clock.tick < 90000:
    w.run(60); f = w.vessels.get("fly")
    if w.clock.tick % 1800 == 0: print(w.clock.tick, f and (str(f.position), round(f.speed_kn, 1), f.state, f.done, str(f.plan)[:160]), flush=True)
print("set gone at", w.clock.tick, {k: v[:4] for k, v in pos(w).items()}); j = D / "a.json"; replay.save_to_file(w, j); a = pos(w); d = json.loads(j.read_text()); gs = {}
gs["checkpoint"] = replay.load_report(j, ship_factory)[0]
for r in (replay.BY_TRANSCRIPT, replay.BY_ACTS): gs[r] = replay.replay(d, ship_factory, road=r)
for k, g in gs.items(): print(k, pos(g) == a, "log", g.log.digest() == gs["checkpoint"].log.digest())
w.run(1800)
for k, g in gs.items(): g.run(1800); print(k, "half an hour on", pos(g) == pos(w))
print({k: v[:4] for k, v in pos(w).items()}); print([(e.tick, e.text[:120]) for e in list(getattr(w.log, "entries", w.log)) if "trade" in e.text or "parted" in e.text][-8:])
