# ruff: noqa
"""426: a captain let go and seated again aboard us (or never let go, paused, silent), and home by each
way; who has his ship, what he is told, whether her rules' captain goes on, his first order; each load.
argv: how.. and ways.. (run on both trees)"""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import Fake, Reply, call
from freesail.agents import tools as T
from tests.test_captain_away import _his_ship_and_he_away, _marks, _by_her_rules, _by_every_road, _paused, _silent, BELLS
def never(h): pass
def again(h): h.door_act("stand_down", "to rest", "its own word"); h.reseat(Fake([BELLS], loop=True), identity="another", door="mcp")
def same(h): h.door_act("stand_down", "to rest", "its own word"); h.reseat(Fake([BELLS], loop=True), identity=h.model_name, door="mcp")
def twice(h): again(h); again(h)
def again_paused(h): again(h); h.pause("a test")
def again_silent(h): again(h); h._lose_deck("silent", "no reply for an hour")
def silent_again(h): h._lose_deck("silent", "no reply for an hour"); again(h)
def left(h): h.door_act("stand_down", "to rest", "its own word")
HOW = dict(never=never, again=again, same=same, twice=twice, paused=_paused, silent=_silent, again_paused=again_paused, again_silent=again_silent, silent_again=silent_again, left=left)
def person(w, x, h): print("      ", w.world_order(f"person: {x.people.captain.name} comes aboard the X").text[:110])
def our_boat(w, x, h): print("      ", w.submit(f"send the boat to the X with {x.people.captain.name}").text[:140]); wait(w, x, h)
def her_boat(w, x, h): print("      ", w.world_order('ship "X": order send the boat to the frigate for ' + x.people.captain.name).text[:170]); wait(w, x, h)
def by_his_word(w, x, h): print("      ", str(T.call(h.world, h.station.name, "submit_order", {"text": "go aboard the X"}))[:200]); wait(w, x, h)
def wait(w, x, h):
    for _ in range(60):
        w.run(60)
        if str(x.people.captain.hull) == str(x.id): break
WAYS = dict(person=person, our_boat=our_boat, her_boat=her_boat, by_his_word=by_his_word)
def show(t, x, h):
    c = x.captain; print(f"   {t:26} seated, stands in, paused {tuple(int(b) for b in (c.seated, c.stand_in, c.station_paused))} | her rules' captain commands {c.commands} | deck {h.agent.deck} visiting {h.visiting} {h.agent.state} | {h.agent.words()[:150]}", flush=True)
first = sys.argv[1].split(","); ways = sys.argv[2].split(",")
for hw in first:
    for way in ways:
        print(f"## {hw}, home by {way}"); w, x, h = _his_ship_and_he_away(*(["heave to"] if "hove" in sys.argv else ["steer south"])); HOW[hw](h); show("away", x, h); n = len(h.turns)
        print("    told aboard us:", [json.dumps(t.content, default=str)[:0] or str((t.content if isinstance(t.content, dict) else {}).get("you"))[:190] for t in h.turns[-2:] if t.role == "data"], "| her log:", [e.text[:230] for e in list(w.log) + list(x.log) if e.kind == "agent.stationed"][-1:])
        w.run(300); show("five minutes on", x, h); WAYS[way](w, x, h); show("home", x, h)
        if "paused" in hw and h.agent.paused: h.resume(); show("resumed", x, h)
        r, n = len(_by_her_rules(x)), len(x.log); w.run(900); show("quarter of an hour", x, h); print("    by her rules since:", _by_her_rules(x)[r:][:3], "| her captain's:", [e.text[:90] for e in list(x.log)[n:] if e.actor in ("captain", "the captain")][:4])
        d = [t.content for t in h.turns if t.role == "data" and isinstance(t.content, dict)][-1:]; print("    his last reading:", json.dumps(h.turns[-1].content if hasattr(h.turns[-1], "content") else str(h.turns[-1]), default=str)[:300])
        if "roads" not in sys.argv: print("    his order:", str(T.call(x, "captain", "submit_order", {"text": "steer west"}))[:160]); show("after his order", x, h)
        if "roads" in sys.argv:
            for g in _by_every_road(w, Path(tempfile.mkdtemp()) / "g.json"): print("      load", _marks(g.hulls[x.id]) == _marks(x), g.log.digest() == w.log.digest(), g.hulls[x.id].log.digest() == x.log.digest(), flush=True)
