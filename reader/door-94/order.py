# ruff: noqa
"""672: two models in the ship that is taken, and our lookout seated after the officer who goes into her; also an officer who visits and comes
home. Each road: the logs, and for every station each turn it was given (the second, and the whole of what it was told). argv: prize|home"""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import consent
from freesail.agents.harness import harnesses_of
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_mcp_server import Game
from tests.test_replies_placed import call, first_action
d = Path(tempfile.mkdtemp()); M = ["made-up-" + x for x in ("one", "two", "three", "four", "five")]
for m in M: consent.Record(m, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent")
NOP = (call("stand_by", until="a notable event"),)
def turns(h): return [json.dumps(t.content, default=str, sort_keys=True) if not hasattr(t.content, "calls") else "reply" for t in h.turns if t.role == "data"]
def facts(w): return {k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in w.hulls.items()}, {(h.model_name): turns(h) for _u, h in harnesses_of(w)}, {k: [h.model_name for h in x.agents.values()] for k, x in w.hulls.items()}
def roads(w, what):
    p = d / "g.json"; replay.save_to_file(w, p); L, T, O = facts(w); print("  ", what, w.clock.tick, "order aboard", O, "turns", {k: len(v) for k, v in T.items()})
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        v = replay.load(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r); l, t, o = facts(v)
        bad = {k: sum(a != b for a, b in zip(l.get(k, []), L[k])) for k in L if l.get(k) != L[k]}; tb = {k: (len(t.get(k, [])), len(T[k]), next(((a[:200], b[:200]) for a, b in zip(t.get(k, []), T[k]) if a != b), "")) for k in T if t.get(k) != T[k]}
        print("     ", r, "logs", "as played" if not bad else f"PART, lines out of place {bad}", "| turns", "as played" if not tb else ("(none kept)" if r == replay.BY_ACTS else f"PART {str(tb)[:500]}"), "| order", o == O, flush=True)
def door(g, st, ship, m): c = GameClient("http://localhost:8000", st, http=g.http, ship=ship); assert c.station(m, "api")["phase"] == "station"; return c
if "prize" in sys.argv:
    g = Game(d, first_action()); w = g.world; w.consent_records_dir = str(d / "consent"); C = {}
    for st, ship, m in (("officer", "", M[0]), ("captain", "Renard", M[1]), ("officer", "Renard", M[2]), ("lookout", "", M[3]), ("lookout", "Renard", M[4])): C[m] = door(g, st, ship, m); w.run(1)
    ren = next(h for h in w.hulls.values() if h.ship.name == "Renard"); cap = ren.agents["captain"]; fired = 0; lent = struck = False
    def tend():
        global lent, struck
        for _u, h in harnesses_of(w):
            if h.open_sample is None or h.agent.released: continue
            if h is cap and fired >= 6 and not struck: C[M[1]].reply(Reply(calls=(call("submit_order", text="strike the colours"),))); struck = True; print("   strikes", w.clock.tick)
            elif h is cap and not lent: C[M[1]].reply(Reply(calls=(call("hand_over", note="By the book."),))); lent = True
            elif w.clock.tick % 7 == 0: C[h.model_name].reply(Reply(calls=(call("journal", note=f"At {w.clock.tick}."), *NOP)))
    while w.clock.tick < 3500 and not any(e.kind == "prize.possessed" for e in ren.log.tail(20)): w.tick(); fired += any(e.kind == "action.fired" and e.tick == w.clock.tick for e in w.log.tail(12)); tend()
    roads(w, "she is taken")
    for _ in range(900): w.tick(); tend()
    roads(w, "a quarter of an hour on")
if "home" in sys.argv:
    from freesail.world import movement as MV
    from tests.test_between_hulls import _brig_alongside
    w, v, x = _brig_alongside(); g = Game(d, world=w); w.consent_records_dir = str(d / "consent"); C = {}
    for st, ship, m in (("captain", "X", M[1]), ("officer", "X", M[2]), ("officer", "", M[0]), ("lookout", "", M[3])): C[m] = door(g, st, ship, m); w.run(1)
    sent = [0]; H = x.agents["captain"]
    def tend():
        for _u, h in harnesses_of(w):
            if h.open_sample is None or h.agent.released: continue
            if h is H and sent[0] < 40 and not h.visiting: sent[0] += 1; C[M[1]].reply(Reply(calls=(call("submit_order", text="send the boat to the frigate with the captain"), *NOP)))
            elif h is H and h.visiting and w.clock.tick > 1500: C[M[1]].reply(Reply(calls=(call("submit_order", text="come aboard"), *NOP)))
            elif w.clock.tick % 7 == 0: C[h.model_name].reply(Reply(calls=(call("journal", note=f"At {w.clock.tick}."), *NOP)))
    was = False
    for _ in range(5400):
        w.tick(); tend()
        if H.visiting and not was: was = True; w.run(1); roads(w, "he visits us")
        if was and not H.visiting: break
    print("   home", not H.visiting, w.clock.tick)
    for _ in range(600): w.tick(); tend()
    roads(w, "after")
