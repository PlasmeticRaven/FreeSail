"""V38: a commodore, the player, takes the convoy in to Falmouth and anchors; what the merchantmen do after.
`play.py scenario wind(own|DEG) hours_after [save_dir]`; the player's own orders alone, given by a script that reads the
truth for its courses as a player reads the chart. Run from a tree's root."""
import sys, math, yaml, time, pathlib, tempfile
sys.path[:0] = ["tests", "."]
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance, Position
from freesail.core import replay
name, wind, after = sys.argv[1], sys.argv[2], float(sys.argv[3])
raw = yaml.safe_load(open(f"data/scenarios/{name}.yaml"))
if wind != "own": raw["wind"]["from_deg"] = float(wind)
y = pathlib.Path(tempfile.mkdtemp()) / "s.yaml"; y.write_text(yaml.safe_dump(raw)); sf = load_scenario(str(y)); w = make_scenario_world(sf); begin(w, sf)
road = w.ports.ports["falmouth"].outer_road.position; t0 = time.time()
def off(a, b): b_, d = bearing_and_distance(a, b); return b_, d / 1852
def hail(o):
    e = w.submit(o); print(f"  [{w.clock.tick}] > {o} | {e.text[:170]}", flush=True); return e
def show(tag):
    print(f"[{w.clock.tick}] {tag}: we {off(w.position, road)[1]:.2f} nm from the road, {w.position}, {round(time.time()-t0)} s; sets {[(q.name, q.commander, len(q.members)) for q in w.squadrons.sets]}")
    for v in w.vessels.vessels:
        if str(v.id) in ids: b, d = off(w.position, v.position); print(f"      {v.name}: {d:.1f} nm off us bearing {b:.0f}, {v.position}, {v.speed_kn:.1f} kn, {v.state!r}, done {v.done}, {'awake' if v.crew is not None and v.crew.awake else 'asleep'}, shore {shore(v.position)}")
    gone = [i for i in ids if w.vessels.get(i) is None]
    if gone: print("      no longer on the sea:", gone)
    sys.stdout.flush()
def shore(p):
    try: c = w.chart.coast_distance(p); return f"{float(c[0])/1852:.1f}{' ON LAND' if w.chart.is_land(p) else ''}" if hasattr(w.chart, "is_land") else f"{float(c[0])/1852:.1f}"
    except Exception as e: return type(e).__name__
ids = [s["id"] for s in raw["ships"]]
show("begun")
way = [Position(49.88, -4.98), Position(50.08, -4.99), road] if wind != "own" else [road]
if wind == "own":
    hail("steer east south east")
    while True:
        w.run(300); b, d = off(w.position, road)
        if b > 180 and b < 338: break
        if w.clock.tick > 40000: break
    show("about to go about"); hail("tack ship"); w.run(600); hail("trim the sails")
last = None; tries = 0
while w.clock.tick < 90000:
    b, d = off(w.position, way[0])
    if len(way) > 1 and d < 1.2: way.pop(0); continue
    if len(way) == 1 and d < 0.6: break
    c = round(b)
    if last is None or abs((c - last + 180) % 360 - 180) >= 6: hail(f"steer {c} degrees"); last = c; hail("trim the sails")
    if len(way) == 1 and d < 3 and tries == 0: tries = 1; show("standing in")
    w.run(120 if d > 1.5 else 30)
    if w.clock.tick // 1800 != (w.clock.tick - 120) // 1800: print(f"   . {w.clock.tick} {d:.1f} nm {float(w.ship.speed_kn) if hasattr(w.ship,'speed_kn') else ''}")
show("at the road"); hail("come to an anchor")
for _ in range(60):
    w.run(60)
    if getattr(w.own, "at_anchor", False) or getattr(w, "at_anchor", False): break
w.run(600); print("  the port:", w.submit("the port").text[:200]); show("anchored")
for _ in range(int(after * 2)): w.run(1800); show("after")
if len(sys.argv) > 4: replay.save_to_file(w, pathlib.Path(sys.argv[4])); print("saved")
for e in w.log.entries[-400:] if hasattr(w.log, "entries") else list(w.log)[-400:]:
    if any(k in e.text for k in ("company", "convoy", "Nancy", "Friendship", "Providence")): print("  LOG", e.tick, e.text[:200])
