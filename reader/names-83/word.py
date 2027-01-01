# ruff: noqa
"""518: a director changes the intent of a ship whose captain's station is held, by each kind of
holder; how often and to whom the word comes; the saves between the word and the turn, and after."""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from tests.test_knowledge import world_at
from freesail.agents import consent, mcp_server as M
from freesail.agents.harness import Harness
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_mcp_server import Game
from tests.test_replies_placed import call
MODEL = "made-up-model-of-the-watch-9"; WORD = "Your orders are changed"
IDLE = call("stand_by", until="eight bells")
def order(w, x): e = w.world_order(x, "the director"); print("   DIRECTOR", x, "->", e.data["result"], e.text[e.text.index(":") + 1:][:260]); return e
def count(h): return sum(json.dumps(t.content if hasattr(t, "content") else t, default=str).count(WORD) for t in h.turns)
def roads(w, b, what, h):
    d = json.loads(json.dumps(w.save())); p = Path(tempfile.mkdtemp()) / "g.json"; replay.save_to_file(w, p, checkpoint=True)
    for road in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        v = replay.load(p, ship_factory)[0] if road == "checkpoint" else replay.replay(json.loads(json.dumps(d)), ship_factory, road=road)
        x = v.vessels.find("X").crew; k = x.agents.get("captain") or getattr(x, "player_seat", None)
        same = [(e.tick, e.kind, e.text) for e in x.log] == [(e.tick, e.kind, e.text) for e in b.crew.log] and [(e.tick, e.kind, e.text) for e in v.log] == [(e.tick, e.kind, e.text) for e in w.log]
        print("      ", what, road, "logs", same, "| waiting word", repr(getattr(k.agent, "word", None)), "| told", getattr(k.agent, "told", None), "| state", k.agent.state, flush=True)
def game():
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}); w.submit('heave to'); w.world_order('ship: a corvette "X" of Britain at 49 30.3 N 5 30 W, bound for Falmouth', 't'); w.world_order('ship "X": intent bound for Falmouth', 't'); w.run(61); b = w.vessels.find('X'); out = Path(tempfile.mkdtemp()); consent.Record(MODEL, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(out / "consent"); g = Game(out, world=w); return g, w, b
print("## the API door"); g, w, b = game(); c = GameClient("http://localhost:8000", "captain", http=g.http, ship="X"); print("  ", c.station(MODEL, "api")["phase"])
h = b.crew.agents["captain"]
def run(n, h=None, c=None):
    for _ in range(n):
        g.driver.tick(1)
        if h is not None and h.open_sample is not None and not h.agent.released: c.reply(Reply(calls=(IDLE,)))
run(70, h, c); n = h.agent.samples; print("   before", h.agent.state, "word sent", count(h)); order(w, 'ship "X": intent bound for Plymouth'); roads(w, b, "before its turn", h); run(1); print("   a second on:", h.agent.samples - n, "sampled,", h.open_sample and h.open_sample.reason if hasattr(h.open_sample, "reason") else "", "sent", count(h), "waiting", h.agent.word)
run(60, h, c); print("   a minute on: sampled", h.agent.samples - n, "sent", count(h)); roads(w, b, "after", h)
order(w, 'ship "X": intent bound for Plymouth'); order(w, 'ship "X": intent the hour has come, bear up'); run(30, h, c); print("   two more, in one second: sent", count(h), "sampled", h.agent.samples - n)
print("  the mate's or others' told:", [(e.kind, e.text[:120]) for e in b.crew.log if WORD in e.text][:4], "| ours", [e.text[:80] for e in w.log if WORD in e.text][:2])
w2 = h.agent.samples; h.pause("a question unanswered"); order(w, 'ship "X": intent bound for Falmouth'); print("   paused:", h.agent.paused, "word", h.agent.word); roads(w, b, "paused", h)
g2 = game(); g, w, b = g2; c = GameClient("http://localhost:8000", "captain", http=g.http, ship="X"); c.station(MODEL, "api"); h = b.crew.agents["captain"]; run(70, h, c)
c.reply(Reply(calls=(call("stand_down", note="Yours."),))) if h.open_sample is not None else h.stand_down("its own word", by="the captain"); print("## released:", h.agent.released); order(w, 'ship "X": intent bound for Plymouth'); print("   word", h.agent.word)
r = c.station(MODEL, "api"); print("   seated again:", r["phase"]); run(20, h, c); print("   told of the change then:", count(h))
print("## the MCP door's bridge"); g, w, b = game(); cl = GameClient("http://localhost:8000", "captain", http=g.http, ship="X"); br = M.Bridge(cl, MODEL, wait=0.0, slice_s=0.05, tell_owner=lambda t: None)
from tests.test_kept_seat import read_whole
read_whole(br, br.serve("state", {})); br.serve("stand_by", {"until": "eight bells"}); g.driver.tick(70); h = b.crew.agents["captain"]; order(w, 'ship "X": intent bound for Plymouth'); g.driver.tick(2)
got = [str(br.serve("state", {})) for _ in range(3)]; print("   in its answers:", [x.count(WORD) for x in got], "sent", count(h)); roads(w, b, "mcp", h)
