# ruff: noqa
"""518: letter for letter what a model at her captain's station is given when the director changes the ship's orders, at the API door and
the chat door; how often; who else; the saves; her own ship too. argv: letter who saves"""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import consent, mcp_server as M
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_kept_seat import read_whole
from tests.test_knowledge import world_at
from tests.test_mcp_server import Game
from tests.test_replies_placed import call
MODEL = "made-up-model-of-the-watch-9"; IDLE = call("stand_by", until="eight bells"); A = sys.argv[1:]
def order(w, x): e = w.world_order(x, "the director"); print("   DIRECTOR", x, "->", e.data["result"], "|", e.text[e.text.index(":") + 1:][:300]); return e
def game():
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}); w.submit("heave to"); w.world_order('ship: a corvette "X" of Britain at 49 30.3 N 5 30 W, bound for Falmouth', "t"); w.world_order('ship "X": intent bound for Falmouth', "t"); w.run(61); out = Path(tempfile.mkdtemp())
    for m in ("", "b", "c"): consent.Record(MODEL + m, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(out / "consent")
    return Game(out, world=w), w, w.vessels.find("X").crew
def L(v): return json.loads(json.dumps({k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}))
def st(v): return [(k, h.station.name, h.agent.state, h.agent.samples, h.agent.word, h.agent.word_reason) for k, hull in v.hulls.items() for h in hull.agents.values()]
def roads(w, what):
    p = Path(tempfile.mkdtemp()) / "g.json"; replay.save_to_file(w, p)
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        v = replay.load_report(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r); print("      ", what, r, "logs", L(v) == L(w), "stations", st(v) == st(w) or (st(v), st(w)), flush=True)
def run(g, n, *pairs):
    for _ in range(n):
        g.driver.tick(1)
        for h, c in pairs:
            if h.open_sample is not None and not h.agent.released: c.reply(Reply(calls=(IDLE,)))
def door(g, st_, ship, m=""): c = GameClient("http://localhost:8000", st_, http=g.http, ship=ship); assert c.station(MODEL + m, "api")["phase"] == "station"; return c
if "letter" in A:
    for own in (False, True):
        g, w, x = game(); hull = w if own else x; c = door(g, "captain", "" if own else "X"); h = hull.agents["captain"]; run(g, 90, (h, c)); n = len(h.turns); k = len(hull.log); j = len(h.journal.entries)
        print("##### the API door,", "our own ship" if own else "the X", h.agent.state); order(w, ("captain: " if own else 'ship "X": ') + "intent bound for Plymouth"); run(g, 3, (h, c))
        for t in h.turns[n:]: print("   TURN", t.role, json.dumps(t.content if not hasattr(t.content, "items") else {a: b for a, b in t.content.items() if "orders" in json.dumps(b, default=str) or a in ("reason",)}, default=str)[:900])
        print("   her log since:", [(e.kind, e.text[:200]) for e in list(hull.log)[k:] if e.kind.startswith("agent")]); print("   journal:", [e.text for e in h.journal.entries[j:]])
        run(g, 60, (h, c)); print("   times sent:", sum(json.dumps(t.content, default=str).count("Your orders are changed") for t in h.turns), "the reason's words:", sum(json.dumps(t.content, default=str).count("our orders, changed") for t in h.turns))
    g, w, x = game(); cl = GameClient("http://localhost:8000", "captain", http=g.http, ship="X"); br = M.Bridge(cl, MODEL, wait=0.0, slice_s=0.05, tell_owner=lambda t: None); read_whole(br, br.serve("state", {})); br.serve("stand_by", {"until": "eight bells"}); g.driver.tick(70)
    print("##### the chat door"); order(w, 'ship "X": intent bound for Plymouth'); g.driver.tick(2)
    for _ in range(3):
        s = str(br.serve("state", {})); print("   ANSWER:", [l[:300] for l in s.splitlines() if "orders" in l.lower() and "hang" in l.lower()][:6])
if "who" in A:
    g, w, x = game(); c, o = door(g, "captain", "X"), door(g, "officer", "X", "b"); u = door(g, "officer", "", "c"); P = [(x.agents["captain"], c), (x.agents["officer of the watch"], o), (w.agents["officer of the watch"], u)]; run(g, 90, *P)
    def told(): return [(h.station.name, h.agent.samples, sum(json.dumps(t.content, default=str).count("Your orders are changed") for t in h.turns)) for h, _ in P]
    print("##### who"); print("  before", told())
    for t in ("intent bound for Plymouth", "intent bound for Plymouth", "intent Bound for Plymouth", "intent bound for Timbuktu", "intent the hour has come, bear up at once", "intent the hour has come, bear up at once"): order(w, f'ship "X": {t}'); run(g, 20, *P); print("    ", told())
    P[0][0].pause("a question unanswered"); order(w, 'ship "X": intent bound for Falmouth'); print("     paused:", P[0][0].agent.word); P[0][0].stand_down("leave", by="the captain"); order(w, 'ship "X": intent bound for Plymouth'); print("     released:", P[0][0].agent.word)
if "saves" in A:
    g, w, x = game(); c = door(g, "captain", "X"); h = x.agents["captain"]; run(g, 90, (h, c)); print("##### saves"); order(w, 'ship "X": intent bound for Plymouth'); roads(w, "before its turn"); run(g, 5, (h, c)); roads(w, "after"); order(w, 'ship "X": intent bound for Plymouth'); order(w, 'ship "X": intent bound for Falmouth'); order(w, 'ship "X": intent the hour has come, bear up'); roads(w, "two changes"); run(g, 300, (h, c)); roads(w, "later")
