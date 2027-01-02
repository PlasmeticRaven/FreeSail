# ruff: noqa
"""216: another ship with models at her stations is lost. argv: founders|bilged|error|director|desk.."""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import consent
from freesail.agents.agent import captain, officer, lookout
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.agents import mcp_server as M, director as DD
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.water import WaterState
from tests import test_hails as H
from tests.test_boat_command import Bid, nancy
from tests.test_mcp_server import Game
from tests.test_replies_placed import call
D = Path(tempfile.mkdtemp()); CK = H._within_hail(H.CREWED, D / "crewed.ckpt")
def L(v): return json.loads(json.dumps({k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}))
def roads(w, what):
    p = D / "g.json"; replay.save_to_file(w, p)
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        try: v = replay.load_report(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r)
        except Exception as e: print("     ", what, r, "RAISED", type(e).__name__, str(e)[:300]); continue
        a, b = L(v), L(w); print("     ", what, r, "logs", a == b, "" if a == b else str({k: (len(a.get(k, [])), len(b[k])) for k in b})[:200], "left of leavings same", str(v.save().get("leavings")) == str(w.save().get("leavings")), flush=True)
def end(w, hull, aground=False, fast=False):
    if aground: hull.ship.extra["aground"] = True
    with w.as_hull(hull): hull.water._founder(WaterState(), w.clock.tick)
for a in sys.argv[1:]:
    w = replay.read_checkpoint(CK)[1]; v = w.vessels.find("Nancy"); hull = nancy(w); print("#####", a)
    if a in ("founders", "bilged", "error"):
        s = [Bid(w, hull, captain), Bid(w, hull, officer), Bid(w, w.first_hull, officer)]; w.run(30)
        if a == "error":
            def boom(*_): raise RuntimeError("a made-up fault in the save at the leaving")
            s[0].h._say = s[0].h._said_as_it_left = boom
        end(w, hull, a == "bilged")
        try: w.run(180)
        except BaseException as e: print("   the second raised:", type(e).__name__, str(e)[:200], "| tick", w.clock.tick, "fault", str(getattr(w, "fault", None))[:300])
        if a == "error":
            try: w.run(5); print("   ran on", w.clock.tick)
            except BaseException as e: print("   and again:", type(e).__name__, str(e)[:300])
            p = D / "e.json"; replay.save_to_file(w, p)
            try: u = replay.load_report(p, ship_factory); print("   its save opens:", u[1].how, u[0].clock.tick, "Nancy in hulls", str(v.id) in u[0].hulls); u[0].run(120); print("     and runs on", u[0].clock.tick, [(h.station.name, h.agent.released_reason) for x in u[0].hulls.values() for h in x.agents.values()])
            except BaseException as e: print("   its save:", type(e).__name__, str(e)[:300])
        print("   Nancy a hull still:", str(v.id) in w.hulls); [print("    ", x.h.station.name, x.h.agent.released, "|", x.h.agent.released_reason, "| notices", x.h.agent.notices, "| turns say it", x.everything_told().count("gone down")) for x in s]
        print("    her log:", [(e.tick, e.kind, e.text) for e in hull.log if e.kind in ("agent.stopped", "ship.foundered", "agent.opted_out")]); print("    ours:", [(e.tick, e.text[:110]) for e in w.log if "gone down" in e.text or "ilged" in e.text])
        if a != "error": roads(w, a)
    if a in ("desk", "director"):
        ONE = "made-up-model-of-the-watch-9"; consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(D / "consent"); w.consent_records_dir = str(D / "consent"); g = Game(D, world=w)
        if a == "director":
            w.scenario.director = {"models": [ONE], "seats": 3, "seats_in_voyage": 9}; e = w.world_order(f"seat: {ONE} as captain of Nancy for 50 samples", "the director"); print("   ", e.data.get("result"), e.text[:120])
        c = GameClient("http://localhost:8000", "captain", http=g.http, ship="Nancy"); print("   ", c.station(ONE, "api")["phase"])
        br = None
        if a == "desk": o = GameClient("http://localhost:8000", "officer", http=g.http, ship="Nancy"); br = M.Bridge(o, ONE + "b", wait=0.0, slice_s=0.05, tell_owner=lambda t: None); consent.Record(ONE + "b", "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(D / "consent"); print("    chat door:", str(br.serve("state", {}))[:160])
        g.driver.tick(30); end(w, hull); g.driver.tick(120)
        print("    its turns say:", {k: str(x)[:500] for k, x in c.turns().items() if k in ("released", "words", "phase")})
        try: print("    a reply after:", str(c.reply(Reply(calls=(call("stand_by", until="eight bells"),))))[:300])
        except BaseException as e: print("    a reply after:", type(e).__name__, str(e)[:300])
        if br: [print("    chat door, call", i, ":", str(br.serve("state", {}))[:400]) for i in range(2)]
        try: print("    asks for it again:", str(c.station(ONE, "api"))[:260])
        except BaseException as e: print("    asks for it again:", type(e).__name__, str(e)[:260])
        if a == "director": print("    the director's log", [(e.tick, e.text) for e in DD.log_of(w).entries if e.kind == "director.seat"], "held", list(w.director_seats))
        roads(w, a)
