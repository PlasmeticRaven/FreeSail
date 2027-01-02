# ruff: noqa
"""Helpers: the captain in his launch, models at her coxswain's, she is hoisted in; stand-ins only."""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from tests.test_directors_last_word import UNTIL, WEIGHTS
from tests.test_kept_seat import read_whole
from tests.test_seat_at_one_name_on_two_hulls import _in_the_launch, _aboard_again, _done, _order, _seat, _seat_lines
from freesail.agents import consent, mcp_server as M, director as D
from freesail.agents.harness import harnesses_of, seating
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.orders import director_seats
from freesail.world import seats
def folder(): return Path(tempfile.mkdtemp())
def start(seat="coxswain", n=50):
    p = folder(); g, ship, boat = _in_the_launch(p)
    if seat: _done(g, _seat(seat, n))
    return g, ship, boat, p
def bridge(g, station, ship="", model=WEIGHTS):
    c = GameClient("http://localhost:8000", station, http=g.http, ship=ship); b = M.Bridge(c, model, wait=0.0, slice_s=0.05, tell_owner=lambda t: None); return b, read_whole(b, b.serve("state", {}))
def api(g, station, ship="", model=WEIGHTS):
    c = GameClient("http://localhost:8000", station, http=g.http, ship=ship)
    try: a = c.station(model, "api"); return c, a.get("phase"), str(a.get("words"))[-160:]
    except Exception as x: return c, "REFUSED", str(x)[:260]
def who(w): return [(str(getattr(hull, "id", hull)) if not hasattr(hull, "ship") else hull.ship.name, h.station.name, h.station.person, h.model_name, h.agent.state, h.agent.released_reason) for hull, h in harnesses_of(w)]
def aboard(w): return [(hid, n, h.station.person, h.model_name, h.agent.state) for hid, x in w.hulls.items() for n, h in (getattr(x, "agents", None) or {}).items()]
def logs(v): return json.loads(json.dumps({k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}))
def roads(w, what, g=None):
    data = json.loads(json.dumps(w.save())); p = folder() / "g.json"; replay.save_to_file(w, p, checkpoint=True)
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS, "another build's"):
        try:
            if r == "checkpoint": v, rep = replay.load_report(p, ship_factory); how = rep.how
            elif r == "another build's":
                d = json.loads(json.dumps(data)); b = {"name": "m8a", "rules": "0" * 16}; d["build"], d["builds"] = dict(b), [dict(b)]; q = folder() / "o.json"; q.write_text(json.dumps(d)); v, rep = replay.load_report(q, ship_factory); how = f"{rep.how} {rep.road} {[x[:200] for x in rep.words]}"
            else: v = replay.replay(json.loads(json.dumps(data)), ship_factory, road=r); how = ""
        except Exception as x: print("     ", what, r, "RAISED", type(x).__name__, str(x)[:300]); continue
        L, K = logs(v), logs(w); df = next(((k, a, b) for k in K for a, b in zip(K[k], L.get(k, [])) if a != b), None)
        sl = [(x.tick, x.text) for x in D.log_of(v).entries if x.kind == "director.seat"] == [(x.tick, x.text) for x in D.log_of(w).entries if x.kind == "director.seat"]
        print("     ", what, r, "| logs", L == K, "| seats", json.loads(json.dumps(director_seats(v))) == json.loads(json.dumps(director_seats(w))), "| seat lines", sl, "| stations", aboard(v) == aboard(w) or (aboard(v), aboard(w)), "| may sit", [(seating(v, "captain", WEIGHTS).ok, seating(v, "captain", WEIGHTS).ask_again), (seating(w, "captain", WEIGHTS).ok, seating(w, "captain", WEIGHTS).ask_again)], "| leavings", json.dumps(getattr(v, "leavings_kept", None), default=str) == json.dumps(getattr(w, "leavings_kept", None), default=str), how[:900], str(df)[:400] if df else "", flush=True)
