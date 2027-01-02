# ruff: noqa
"""216's successor: the Nancy run on to the Manacles by her captain's orders (a model's, at the API door), her officer's at the chat door and her
lookout's at the runner's; what each reads at its door; saves as she lies bilged and after. argv: play DIR | open DIR (a save of another tree)"""
import json, os, sys
from datetime import datetime
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import consent, mcp_server as M
from freesail.agents.harness import harnesses_of
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.geo import Position
from tests.test_ground import FRIGATE, thick_world
from tests.test_kept_seat import read_whole
from tests.test_mcp_server import Game
from tests.test_replies_placed import call
D = Path(sys.argv[2]); D.mkdir(parents=True, exist_ok=True); L = lambda v: json.loads(json.dumps({k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}))
def lost(h): return [e.text for e in h.log if e.kind == "agent.stopped"]
if sys.argv[1] == "play":
    w = thick_world(FRIGATE, Position(50.01, -4.99), 315.0, datetime(1805, 6, 12, 12, 0), from_deg=180.0, knots=22.0); w.submit("heave to")
    for x in ('ship: a merchant brig "Nancy" of Britain at 50 1.5 N 5 0.9 W, bound for Falmouth', 'ship "Nancy": intent bound for Falmouth'): w.world_order(x, "t")
    w.run(61); v = w.vessels.find("Nancy"); hull = v.crew; N = ["made-up-captain", "made-up-officer", "made-up-lookout"]
    for n in N: consent.Record(n, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(D / "consent")
    w.consent_records_dir = str(D / "consent"); g = Game(D, world=w); G = lambda st: GameClient("http://localhost:8000", st, http=g.http, ship="Nancy")
    c, l = G("captain"), G("lookout"); c.station(N[0], "api"); l.station(N[2], "runner"); b = M.Bridge(G("officer"), N[1], wait=0.0, slice_s=0.05, tell_owner=lambda t: None); read_whole(b, b.serve("state", {})); b.serve("stand_by", {"until": "eight bells"})
    c.reply(Reply(calls=(call("submit_order", text="steer NW"), call("stand_by", until="eight bells")))); hs = [h for _u, h in harnesses_of(w)]
    while not hull.ship.extra.get("foundered") and w.clock.tick < 20000: g.driver.tick(1)
    print("bilged", w.clock.tick, "aground", bool(hull.ship.extra.get("aground")), [h.agent.released for h in hs]); replay.save_to_file(w, D / "bilged.json"); F = {"bilged": L(w)}
    g.driver.tick(190); print("released:", [(h.station.name, h.agent.released_reason) for h in hs]); print("her log:", lost(hull)); print("gone", v.crew is None)
    print("API door:", {k: x for k, x in c.turns().items() if k in ("released", "words")}); print("runner's door:", {k: x for k, x in l.turns().items() if k in ("released", "words")})
    for i in range(8):
        t = str(b.serve("state", {}))
        if "released" in t or i == 7: print("chat door, call", i, ", whole:", repr(t[:700])); break
    print("chat door, asked again:", repr(str(b.serve("state", {}))[:400]))
    if len(sys.argv) > 3: raise SystemExit
    F["after"] = L(w); replay.save_to_file(w, D / "after.json"); (D / "f.json").write_text(json.dumps(F))
F = json.loads((D / "f.json").read_text())
for n in ("bilged", "after"):
    for r in ("checkpoint", "the loader, another build's", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try:
            p = D / f"{n}.json"; said = ""
            if r == "checkpoint": v, q = replay.load_report(p, ship_factory); said = q.how
            elif r.startswith("the"): x = json.loads(p.read_text()); o = {"name": "m8a", "rules": "0" * 16}; x["build"], x["builds"] = o, [o]; (D / "o.json").write_text(json.dumps(x)); v, q = replay.load_report(D / "o.json", ship_factory); said = f"{q.road} {[y[:330] for y in q.words if 'parted' in y or 'differ' in y or 'lost' in y.lower()]}"
            else: v = replay.replay(replay.load_file(p), ship_factory, road=r)
        except Exception as e: print("  ", n, r, "STOPPED", type(e).__name__, str(e)[:400]); continue
        a = L(v); bad = {k: next(((i, j) for i, j in zip(a.get(k, []), F[n][k]) if i != j), (len(a.get(k, [])), len(F[n][k]))) for k in F[n] if a.get(k) != F[n][k]}; hs = [h for _u, h in harnesses_of(v)]; hull = next((x for x in v.hulls.values() if x.ship.name == "Nancy"), None)
        print("  ", n, "|", r, said, "| logs", "as played" if not bad else str(bad)[:500], flush=True); s = v.save(); print("       leavings kept:", len(s.get("leavings_kept") or []), str(s.get("leavings_kept"))[:420] if n == "after" else "-")
        if n == "bilged": v.run(190); print("       run on: told", [(h.station.name, h.agent.released_reason) for h in hs], "| her log", [t[:110] for t in lost(hull)] if hull else None)
