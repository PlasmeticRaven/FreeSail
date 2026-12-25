# ruff: noqa
"""Two ships, an officer on each, and a scripted model captain on the consort: make on an older
build, load on the stage by both roads. Usage as officer_scenes.py."""
import sys, shutil
from pathlib import Path
from freesail.agents.agent import captain, officer
from freesail.api.session import ship_factory
from freesail.core import replay
from officer_scenes import Mind, seat, O
# ("us"/"her", order) the player's, he following that ship; ("model", order) her model captain's
SCENES = {
 # her model captain speaks after the player's word to our own officer
 "ours_kept": [("us", "tell the officer to set the royals"), ("us", "you may tack ship"), ("model", "tell the officer to heave to")],
 # her officer allowed; then our own officer forbidden the same
 "hers_kept": [("her", "you may tack ship"), ("us", "you may not tack ship")],
 "hers_told": [("her", "you may tack ship"), ("us", "tell the officer do not tack ship"), ("her", "tell the officer do not tack ship"), ("us", "tell the officer do not tack ship")],
 "both": [("us", "you may tack ship"), ("us", "tell the officer do not tack ship"), ("her", "you may tack ship")],
}
def play(name):
    from tests.test_between_hulls import _brig_alongside
    w, b, hull = _brig_alongside(); us = w.first_hull; sh = Mind()
    seat(us, officer, Mind()); seat(hull, officer, Mind()); cap = None; out = []
    for who, order in SCENES[name]:
        if who == "model":
            sh.todo = [order]
            if cap is None: cap = seat(hull, lambda p, **k: captain(p, 3600, **k), sh)
            for _ in range(60):
                w.run(10)
                if not sh.todo: break
            w.run(5); out.append("said" if not sh.todo else "NEVER SAID"); continue
        w.follow("X" if who == "her" else w.first_hull.id)
        with w.as_hull(hull if who == "her" else us):
            out.append(w.submit(order).text[:120])
        w.run(5)
    w.follow(w.first_hull.id)
    return w, out
def leave(w):
    from freesail.world import reports
    out = {}
    for n, h in w.hulls.items():
        a = (h.agents.get(O)); 
        if a is None: continue
        out[n] = [x[1] for x in reports.leaves_of(h.ship, a.agent)] if hasattr(reports, "leaves_of") else (list(a.agent.told), [g.said() for g in a.agent.grants])
    return out
what, d, *only = sys.argv[1:]; d = Path(d); d.mkdir(parents=True, exist_ok=True)
for n in only or SCENES:
    p = d / f"{n}.json"
    try:
        if what == "make":
            w, out = play(n); replay.save_to_file(w, p); print(n, leave(w), out, [i for i in w.inputs if i.get("ship")])
        else:
            w, r = replay.load_report(p, ship_factory); q = d / f"{n}-r.json"; shutil.copy(p, q)
            v, rr = replay.load_report(q, ship_factory, replay_anyway=True)
            print(n, "same" if leave(w) == leave(v) else "DIFFER", r.how, leave(w), rr.how, leave(v), [x for x in r.words if "lapsed" in x])
    except Exception as e:
        import traceback; print(n, "ERROR"); traceback.print_exc(limit=-3)
