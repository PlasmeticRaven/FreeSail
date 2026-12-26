"""V39: games of an OLDER build, played and saved by its own hand: a prize whose captain a model held, now our prisoner; and
captains away for other reasons, or none. `make.py DIR`, from the older tree's root. Stand-in models alone."""
import sys, traceback; sys.path[:0] = ["tests", "."]
from pathlib import Path
from freesail.agents import tools as T
from freesail.agents.agent import CAPTAIN
from freesail.core import replay
from freesail.world import prizes, movement
from tests.test_between_hulls import _brig_alongside, _run_until
from tests.test_ship_lost_in_the_replay import _held_by
out = Path(sys.argv[1]); out.mkdir(exist_ok=True, parents=True)
def keep(n, w, x=None, h=None):
    if x is not None: c = x.captain; print(n, "marks", (c.seated, c.stand_in, c.station_paused), "active", c.active, "holder", getattr(x.stations.holder(CAPTAIN), "name", None), "model's man", h and h.station.person, h and (getattr(h, "visiting", None), h.world is x), flush=True)
    replay.save_to_file(w, out / f"{n}.json")
def him(w, h): return next(p for p in w.registry.persons() if p.name == h.station.person)
def prize(master=None, aboard=True, said=True):
    w, v, x = _brig_alongside(); v.nation = "france"; h = _held_by(x, CAPTAIN, "her old captain"); w.run(60); m = him(w, h)
    if master: _held_by(w, "officer of the watch", "our officer")
    v.struck = True; prizes.possess(w, w.vessels.own, v, by="us"); w.run(60)
    print("   after possession he is", m.name, m.hull, m.where, getattr(m, "confined_to", None))
    if aboard and m.hull != w.own.id: movement.put_aboard(w, m, w.own); w.run(60)
    return w, x, h
def visiting(boat=False):
    w, v, x = _brig_alongside(); h = _held_by(x, CAPTAIN, "her captain"); m = him(w, h)
    print("  ", x.submit("send the boat to the Amazon with the captain").text[:90])
    if boat: _run_until(w, lambda: m.where == "boat" or x.dealings.boat.away, 1.0)
    else: _run_until(w, lambda: m.hull == w.own.id and not x.dealings.boat.away, 2.0)
    print("   he is", m.hull, m.where, m.aboard); return w, x, h
def plain(): w, v, x = _brig_alongside(); return w, x, None
def held(): w, v, x = _brig_alongside(); h = _held_by(x, CAPTAIN, "her captain"); w.run(60); return w, x, h
def ashore():
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world
    import yaml
    raw = yaml.safe_load(open("data/scenarios/tender.yaml")); sf = load_scenario("data/scenarios/tender.yaml"); w = make_scenario_world(sf); begin(w, sf); w.run(5); print("  ", w.submit("come to an anchor").text[:100]); w.run(1500)
    h = _held_by(w, CAPTAIN, "our captain"); print("  ", str(T.call(w, CAPTAIN, "submit_order", {"text": "go ashore"}))[:200]); w.run(1800); m = him(w, h); print("   he is", m.hull, m.where, m.aboard); return w, w, h
WANT = sys.argv[2:]
def modelled(home=False):
    w, v, x = _brig_alongside(); h = _held_by(x, CAPTAIN, "her old captain"); w.run(60); m = him(w, h); o = _held_by(w, "officer of the watch", "our officer"); v.struck = True
    prizes._put_master(w, w.stations.holder("officer of the watch"), w.own, x, {}); w.run(60); movement.put_aboard(w, m, w.own); w.run(60); print("   our officer is captain of her:", o.world is x, o.station.name); return w, x, h
for n, f in (("model-is-master", modelled), ("prize-prisoner", prize), ("prize-aboard-her", lambda: prize(aboard=False)), ("prize-models-master", lambda: prize(master=True)), ("plain", plain), ("held", held), ("visiting", visiting), ("in-the-boat", lambda: visiting(True)), ("ashore", ashore)):
    if WANT and n not in WANT: continue
    try: keep(n, *f())
    except Exception as e: print(n, "FAILED", type(e).__name__, str(e)[:200]); traceback.print_exc(limit=-2)
