"""make DIR: saves of this tree's, a boat away, towing, astern, and refused; open DIR: each opened by checkpoint and
with the journal alone, its state printed at once and ten minutes on. Run from a tree's root."""
import os, resource, shutil, sys
from datetime import datetime
resource.setrlimit(resource.RLIMIT_AS, (6 << 30, 6 << 30))
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.world import boats as B
CASES = {
 "pow-away": ("polacre-of-war", ["go to the boat", 5, "out oars", "give way", "steer south", 300]),
 "pow-tow": ("polacre-of-war", ["tow her with the boat to the NE", 900]),
 "pow-astern": ("polacre-of-war", ["veer the boat astern", 900]),
 "mb-away": ("merchant-brig", ["go to the boat", 5, "out oars", "give way", "steer south", 300]),
 "mb-longboat-refused": ("merchant-brig", ["go to the long-boat", 300]),
 "mb-astern": ("merchant-brig", ["veer the boat astern", 900]),
 "priv-tow-refused": ("privateer-schooner", ["tow her with the boat to the NE", 900]),
 "frig-away": ("frigate-36", ["go to the boat", 5, "out oars", "give way", "steer south", 300]),
 "frig-tow": ("frigate-36", ["tow her with the boat to the NE", 900]),
 "frig-barge-refused": ("frigate-36", ["go to the barge", 300]),
}
def sea(s):
    return make_world(7, f"data/ships/{s}.yaml", Scenario(start_time=datetime(1805, 6, 12, 10, 0), wind_from_deg=270.0,
        wind_speed_kn=0.5, gustiness=0.0, variability=0.0, position={"lat_deg": 49.6, "lon_deg": -5.2},
        region="channel-west", ports=["falmouth"], nation="britain"))
def state(w):
    o = w.own; p = o.position; st = getattr(w, "players", o)
    d = st.dealings.boat; t = st.ship.extra.get("boat_in_tow")
    return (f"{o.ship.name} {p.lat_deg:.5f} {p.lon_deg:.5f} u{o.ship.dyn.u:.3f} | {st.ship.name} {st.position.lat_deg:.5f} {st.position.lon_deg:.5f} "
            f"u{st.ship.dyn.u:.3f} tick {w.clock.tick} boat[{d.boat_id or '-'} {d.errand or '-'} away={d.away}] tow={'tow' in st.ship.extra} astern={[round(h.wetted_area,2) for h in (t or ())]}"
            f" files={[bool(b.file) for b in st.ship.spec.boats]}")
def say(w, o):
    try: return w.submit(o).text
    except Exception as e: return f"{type(e).__name__}: {e}"
def more(w):
    w.run(600); return state(w)
mode, d = sys.argv[1:3]
if mode == "make":
    os.makedirs(d, exist_ok=True)
    for n, (s, acts) in CASES.items():
        w = sea(s); w.run(3)
        for a in acts:
            if isinstance(a, int): w.run(a)
            else: print("   ", n, a, "->", say(w, a)[:120])
        p = f"{d}/{n}.json"; replay.save_to_file(w, p)
        print(n, state(w)); print("      +10", more(w), flush=True)
    print(sorted(os.listdir(d))[:4])
else:
    from freesail.api.session import ship_factory
    for n in CASES:
        for how in (sys.argv[3:] or ("checkpoint", "journal")):
            src = f"{d}/{n}.json"; t = f"{d}/open-{os.getpid()}"; os.makedirs(t, exist_ok=True)
            for f in os.listdir(d):
                if f.startswith(n + ".") and (how == "checkpoint" or f == n + ".json"): shutil.copy(f"{d}/{f}", t)
            try:
                w, r = replay.load_report(f"{t}/{n}.json", ship_factory)
                print(f"{n} [{how}] how={r.how!r} words={r.words!r}"); print("      ", state(w)); print("      +10", more(w), flush=True)
            except Exception as e: print(f"{n} [{how}] {type(e).__name__}: {str(e)[:300]}", flush=True)
            shutil.rmtree(t)
