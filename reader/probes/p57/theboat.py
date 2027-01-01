"""For each ship: which boat 'go to the boat' and the tow take, and each boat by her name; way at the oars; the tow
in a calm over an hour. Run from a tree's root with PYTHONPATH there; prints only."""
import glob, os, resource, sys
from datetime import datetime
resource.setrlimit(resource.RLIMIT_AS, (6 << 30, 6 << 30))
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import boats as B

def sea(ship, wind):
    return make_world(7, ship, Scenario(start_time=datetime(1805, 6, 12, 10, 0), wind_from_deg=270.0, wind_speed_kn=wind,
        gustiness=0.0, variability=0.0, position={"lat_deg": 49.6, "lon_deg": -5.2}, region="channel-west",
        ports=["falmouth"], nation="britain"))
def say(w, o):
    try: return w.submit(o).text
    except Exception as e: return f"{type(e).__name__}: {e}"
only = sys.argv[1:]
for p in sorted(glob.glob("data/ships/*.yaml")):
    s = os.path.basename(p)[:-5]
    if s.startswith("boat-") or (only and s not in only): continue
    w = sea(p, 0.5); w.run(3); w.ship.dyn.u = w.ship.dyn.speed = 0.0
    own = w.own; listed = [(b.id, b.name, b.crew) for b in w.ship.spec.boats]
    say(w, "go to the boat")
    the = w.own.ship.name if w.own is not own else "REFUSED"
    out = [f"{s:20s} men {w.players.ship.spec.crew.complement if hasattr(w,'players') else '?'}  go to the boat: {the}"]
    if w.own is not own:
        say(w, "come alongside"); w.run(60)
    for i, n, c in listed:
        w = sea(p, 0.5); w.run(3); w.ship.dyn.u = w.ship.dyn.speed = 0.0; own = w.own
        t = say(w, f"go to {n}")
        if w.own is own: out.append(f"   {n}: {t[:90]}"); continue
        for o in ("out oars", "give way", "steer south"): say(w, o)
        w.run(120); v = w.ship.dyn.speed * 1.944
        out.append(f"   {n}: {w.own.ship.name} {w.ship.spec.oars.number} oars {v:.2f} kn")
    w = sea(p, 0.5); w.run(3); w.ship.dyn.u = w.ship.dyn.speed = 0.0; own = w.own
    t = say(w, "tow her with the boat to the NE"); h = B.towing_hull(w, own)
    ways = []
    for _ in range(4): w.run(900); ways.append(f"{w.ship.dyn.speed*1.944:.2f}")
    out.append(f"   TOW {h.ship.name if h else t[:110]}  way at 15 30 45 60 min: {' '.join(ways)}")
    print("\n".join(out), flush=True)
