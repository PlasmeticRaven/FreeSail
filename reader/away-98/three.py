# ruff: noqa
"""684: the same seat orders of the director's with the captain aboard, in his launch, and aboard the X: what it is told each time, what is held,
where a door is seated and what the model reads; saves. argv: words | door | save DIR | open DIR"""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import consent, director as DD
from freesail.agents.harness import harnesses_of
from freesail.agents.model import Reply
from freesail.agents.remote import GameClient
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import seats
from tests.test_between_hulls import _brig_alongside
from tests.test_mcp_server import Game
from tests.test_replies_placed import call
ONE, TWO = "one-made-up-model", "two-made-up-model"
def game(where, d=None):
    w, v, x = _brig_alongside(); d = d or Path(tempfile.mkdtemp())
    for m in (ONE, TWO): consent.Record(m, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent")
    w.consent_records_dir = str(d / "consent"); w.scenario.director = {"models": [ONE, TWO], "seats": 6, "seats_in_voyage": 20}; ship = w.own; w.world_order('ship "X": order heave to for two watches', "the owner")
    if where != "aboard":
        for t in ("go to the boat", "out oars"): w.submit(t)
    w.run(70)
    if where == "the X": w.submit("come alongside the X"); w.run(1100); w.submit("go aboard the X"); w.run(200)
    return Game(d, w), ship, x
def told(w, o, by="the director"): e = w.world_order(o, by); return f"{e.data.get('result')}: " + e.text.split("): ", 1)[-1]
ORDERS = (f"seat: {ONE} as officer for 1 hours", f"seat: {TWO} as officer for 5 samples", f"seat: {TWO} as officer of Amazon for 5 samples", f"seat: {TWO} as captain for 5 samples", f"seat: {TWO} as captain of Amazon for 5 samples",
    f"seat: {TWO} as lookout for 5 samples", f"seat: {ONE} as Mr Harvey for 5 samples", f"seat: {TWO} as officer of the watch of X for 5 samples", f"seat: {TWO} as captain of X for 5 samples", f"seat: {TWO} as the admiral for 5 samples", f"seat: {TWO} as officer of the Nonesuch for 5 samples", f"seat: never-granted as master for 5 samples",
    "seat again: officer", "seat again: lookout", "unseat: officer, enough", "unseat: officer, enough", "unseat: lookout of Amazon, enough", "unseat: X, enough", "unseat: captain, enough", "unseat: Mr Harvey, enough", f"seat: {TWO} as surgeon for 5 samples", f"seat: {TWO} as coxswain for 5 samples")
def L(v): return {k: [(e.tick, e.kind, e.text) for e in h.log] for k, h in v.hulls.items()}
def st(v): return [(k, h.station.name, h.model_name, h.agent.state, h.agent.samples) for k, x in v.hulls.items() for h in x.agents.values()]
def roads(w, d, what, F=None):
    p = d / "g.json"; replay.save_to_file(w, p)
    for r in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS):
        v = replay.load_report(p, ship_factory)[0] if r == "checkpoint" else replay.replay(replay.load_file(p), ship_factory, road=r); ok = (L(v) == L(w), [e.text for e in DD.log_of(v).entries] == [e.text for e in DD.log_of(w).entries], v.director_seats == w.director_seats, st(v) == st(w)); print("     ", what, r, "logs, director's log, seats, stations:", ok, flush=True)
if "words" in sys.argv:
    T = {}
    for p in ("aboard", "his launch", "the X"):
        g, ship, x = game(p); T[p] = [told(g.world, o) for o in ORDERS]; g.world.run(61); roads(g.world, g.driver.desk.saves_dir if False else Path(tempfile.mkdtemp()), p); print("   held after, in", p, {k: (s.get("hull"), s.get("what")) for k, s in g.world.director_seats.items()})
    for i, o in enumerate(ORDERS):
        a = T["aboard"][i]; print("-", o, "\n     aboard:", a[:230]); [print("     SAME in", p) if T[p][i] == a else print(f"     OTHER in {p}:", T[p][i][:330]) for p in ("his launch", "the X")]
if "door" in sys.argv:
    for p in ("his launch", "the X"):
        g, ship, x = game(p); w = g.world; told(w, f"seat: {ONE} as officer for 6 samples"); c = GameClient("http://localhost:8000", "officer", http=g.http); r = c.station(ONE, "api"); print("##", p, "|", w.own.ship.name, "|", r["phase"], r["words"][-120:]); h = next(h for _u, h in harnesses_of(w) if h.model_name == ONE)
        print("   seated in", h.world.ship.name, "as", h.station.name, h.station.person, "|", str([t.content for t in h.turns if t.role == "data"][0].get("you"))[:400])
        for _ in range(900):
            g.driver.tick(1)
            if h.open_sample is not None and not h.agent.released: c.reply(Reply(calls=(call("stand_by", until="a notable event"),)))
        print("   after:", seats.used_words(w, "own/officer of the watch", w.director_seats["own/officer of the watch"]) if w.director_seats else h.agent.released_reason); roads(w, Path(tempfile.mkdtemp()), "")
def see(w, t): print("  ", t, w.clock.tick, "followed", w.own.ship.name, "| seats", {k: (s.get("hull"), s.get("what"), seats.used_words(w, k, s)) for k, s in (w.director_seats or {}).items()}, "| stations", st(w), flush=True)
if sys.argv[1] in ("save", "open"):
    D = Path(sys.argv[2])
    for how in ("no door yet", "its door there"):
        d = D / how.replace(" ", "-"); d.mkdir(parents=True, exist_ok=True)
        if sys.argv[1] == "save":
            g, ship, x = game("his launch", d); w = g.world; print("##", how, told(w, f"seat: {ONE} as officer for 1 hours")[:130])
            if how == "its door there": c = GameClient("http://localhost:8000", "officer", http=g.http); print("   ", c.station(ONE, "api")["words"][-90:])
            w.run(200); see(w, "played"); replay.save_to_file(w, d / "old.json"); (d / "f.json").write_text(json.dumps([L(w), [e.text for e in DD.log_of(w).entries], st(w)])); continue
        F = json.loads((d / "f.json").read_text()); print("##", how)
        for r in ("checkpoint", "another build's", replay.BY_TRANSCRIPT, replay.BY_ACTS):
            said = ""
            if r == "checkpoint": v, q = replay.load_report(d / "old.json", ship_factory)
            elif r.startswith("an"): y = json.loads((d / "old.json").read_text()); o = {"name": "m8a", "rules": "0" * 16}; y["build"], y["builds"] = o, [o]; (d / "o.json").write_text(json.dumps(y)); v, q = replay.load_report(d / "o.json", ship_factory); said = [t[:200] for t in q.words if "part" in t or "differ" in t]
            else: v = replay.replay(replay.load_file(d / "old.json"), ship_factory, road=r)
            n = [json.loads(json.dumps(z)) for z in (L(v), [e.text for e in DD.log_of(v).entries], st(v))]; print("  ", r, said, "as played:", [i == j for i, j in zip(n, F)])
            see(v, "opened"); g = Game(d, v); v.consent_records_dir = str(d / "consent")
            if r in ("checkpoint", replay.BY_ACTS):
                c = GameClient("http://localhost:8000", "officer", http=g.http)
                try: print("    a door for it:", c.station(ONE, "api")["words"][-120:])
                except Exception as e: print("    a door for it refused:", str(e)[:260])
                g.driver.tick(130); see(v, "run on"); v.submit("come aboard"); g.driver.tick(400); see(v, "he is home"); g.driver.tick(4000); see(v, "past its hour"); print("    director:", [e.text[:140] for e in DD.log_of(v).entries][-2:])
