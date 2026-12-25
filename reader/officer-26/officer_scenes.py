# ruff: noqa
"""Scenes of the captain's leave, played and saved by whichever build is on the path.
  make: PYTHONPATH=<build> python officer_scenes.py make <dir> [scene ...]
  load: PYTHONPATH=<stage> python officer_scenes.py load <dir> [scene ...]
Orders of a scene: a string is the player's order; ("run", n); ("captain", [orders]) a scripted
model captain's, seated at the first such; "-" the officer stood down and another seated at the
same tick; "- later" with five ticks between; "seat" seats the first officer (else at the start)."""
import json, sys, shutil
from pathlib import Path
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.api.session import ship_factory
from freesail.core import replay

O = "officer of the watch"
SO = 'standing order "{}": {} then tell the officer {}'
SCENES = {
 # the door's reader's M1
 "m1a": ["tell the master A word on the deck for you, sir.", "you may tack ship", "tell the officer do not tack ship", "tell the officer A word on the deck for you, sir."],
 "m1b": ["you may tack ship", "tell the officer do not tack ship", "tell the officer A word on the deck for you, sir."],
 "m1c": ["tell the lookout belay that", "you may heave to", "tell the officer belay that"],
 "m1d": ["tell the master do not tack ship", "you may tack ship", "tell the officer do not tack ship"],
 "m1e": ["tell the officer do not tack ship", "seat", "you may tack ship", "tell the officer do not tack ship"],
 "m1f": ["you may tack ship", "master, you may not tack ship"],
 # its M2, a model captain
 "m2a": [("captain", ["you may tack ship"]), ("captain", ["tell the officer do not tack ship"])],
 "m2b": [("captain", ["you may heave to"]), ("captain", ["tell the officer to fill away"])],
 "m2c": [("captain", ["tell the officer to set the royals"]), ("captain", ["you may tack ship"]), ("captain", ["tell the officer belay that"])],
 "m2d": [("captain", ["tell the officer to set the royals"])],
 # the player's word, then a model captain's taking back
 "mix1": ["tell the officer to set the royals", ("captain", ["tell the officer belay that"])],
 "mix2": ["tell the officer to set the royals", ("captain", ["you may not set the royals"])],
 "mix3": ["you may tack ship", ("captain", ["you may not tack ship"])],
 # a standing order says the captain's word
 "so1": [SO.format("a", "every 5 minutes", "belay that"), ("run", 60), "you may tack ship", ("run", 400)],
 "so2": [SO.format("a", "every 5 minutes", "do not tack ship"), ("run", 60), "tell the officer to set the royals", "you may tack ship", ("run", 400)],
 "so3": [SO.format("a", "every 5 minutes", "do not tack ship"), ("run", 60), "tell the officer to tack ship", ("run", 400)],
 "so4": [SO.format("a", "every 5 minutes", "to set the royals"), ("run", 400), "tell the officer belay that"],
 "so5": ['standing order "a": every 5 minutes then you may not tack ship', ("run", 60), "you may tack ship", ("run", 400)],
 "so6": ['standing order "a": every 5 minutes then you may not set the royals', ("run", 60), "tell the officer to set the royals", ("run", 400)],
 "so7": ['standing order "a": every 5 minutes then you may tack ship', ("run", 400)],
 # the game stopped: all in one tick
 "tick1": ["tell the officer to heave to", "-", "tell the officer to set the royals", "you may tack ship"],
 "tick2": ["tell the officer to heave to", "- later", "tell the officer to set the royals", "you may tack ship"],
 "plain": ["tell the officer to set the royals", ("run", 60), "you may tack ship", ("run", 60), "you may not set the royals"],
}

class Mind:
    def __init__(s): s.todo = []
    def __call__(s, last, turns):
        if "tool_results" in last or not s.todo: return Reply(calls=(call("stand_by", until="a glass"),)) if "tool_results" not in last else Reply()
        o, s.todo = s.todo, []
        return Reply(calls=tuple(call("submit_order", text=x) for x in o))

def seat(w, make, act, **kw):
    h = Harness(w, make(SamplingPolicy.in_lockstep(300, "notable", "urgent"), **kw, world=w), Fake([act], loop=True), save=lambda *_: None)
    h.model_name, h.door = "the fake " + h.station.name, "runner"; h.start(); return h

def play(name):
    from tests.test_knowledge import world_at
    w = world_at(); scene = SCENES[name]; mind = Mind(); cap = None; log = []
    nobody = Mind()
    if "seat" not in scene: seat(w, officer, nobody)
    for x in scene:
        if x == "seat": seat(w, officer, nobody)
        elif isinstance(x, str) and x.startswith("-"):
            w.submit(f"stand down the {O}")
            if "later" in x: w.run(5)
            w.agents[O].reseat(Fake([nobody], loop=True), identity="another", door="runner")
        elif isinstance(x, str):
            e = w.submit(x); log.append(e.text)
            if name[:4] != "tick": w.run(1)
        elif x[0] == "run": w.run(x[1])
        else:
            mind.todo = list(x[1])
            if cap is None: cap = seat(w, lambda p, **k: captain(p, 3600, **k), mind)
            for _ in range(80):
                w.run(10)
                if not mind.todo: break
            w.run(5)
            if mind.todo: log.append("NEVER SAID " + str(x))
    return w, log

def stands(w):
    from freesail.world import reports
    a = w.agents[O].agent
    if hasattr(reports, "leaves_of"):
        return [x[1] for x in reports.leaves_of(w.ship, a)]
    return "told %s named %s" % (a.told, [g.said() for g in w.agents[O].grants()])

def may(w):
    from freesail.agents import tools
    return [o for o in ("tack ship", "set the royals", "heave to", "fill away") if tools.told_order(w, O, o)]

if __name__ == "__main__":
    what, d, *only = sys.argv[1:]; d = Path(d); d.mkdir(parents=True, exist_ok=True)
    for n in only or SCENES:
        p = d / f"{n}.json"
        try:
            if what == "make":
                w, log = play(n); replay.save_to_file(w, p); print(n, "|", stands(w), "|", [x for x in log if "NEVER" in x or "refus" in x.lower() or "not" in x.lower()][:4])
            else:
                w, r = replay.load_report(p, ship_factory)
                lines = [x for x in r.words if "lapsed" in x]
                q = d / f"{n}-r.json"; shutil.copy(p, q)
                v, rr = replay.load_report(q, ship_factory, replay_anyway=True)
                a, b = stands(w), stands(v)
                print(n, "| same" if a == b else "| DIFFER", f"| {r.how}: {a} may {may(w)} | {rr.how}: {b} may {may(v)} | said: {lines}")
        except Exception as e:
            import traceback; print(n, "ERROR", type(e).__name__, str(e)[:300]); traceback.print_exc(limit=-3)
