# ruff: noqa
"""684: an older save with a model at the launch's officer's station under a director's seat (three.py save DIR): played on here. What its door
says when the launch is hoisted in; the seat given up. And (fly) he takes command of another ship: whose officer `as officer` is. argv: DIR | fly"""
import os, sys, tempfile
from pathlib import Path
here = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1]; sys.argv = ["three.py", "none"]
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", here]
from three import *  # noqa
if A != "fly":
    for what in ("he comes home", "unseat"):
        v = replay.load_report(Path(A) / "its-door-there" / "old.json", ship_factory)[0]; d = Path(tempfile.mkdtemp()); g = Game(d, v); consent.Record(ONE, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent"); v.consent_records_dir = str(d / "consent")
        c = GameClient("http://localhost:8000", "officer", http=g.http); c.station(ONE, "api"); h = next(h for _u, h in harnesses_of(v)); g.driver.tick(70); print("##", what)
        if what == "unseat": print("   ", told(v, "unseat: officer, enough")); print("    the model:", h.agent.released, h.agent.released_reason, "|", c.turns().get("words"))
        else: v.submit("come aboard"); g.driver.tick(500); t = c.turns(); print("    followed", v.own.ship.name, "| the model:", h.agent.state, "released", h.agent.released, h.agent.released_reason, "| its door:", {k: t.get(k) for k in ("released", "words", "phase")}, "| its hull still in the game:", any(x is h.world for x in v.hulls.values()))
        if what != "unseat":
            print("   ", told(v, f"seat: {ONE} as officer for 5 samples")[:150])
            try: print("    a door then:", GameClient("http://localhost:8000", "officer", http=g.http).station(ONE, "api")["words"][-100:])
            except Exception as e: print("    a door then:", str(e)[:300])
            print("    ", st(v))
else:
    from tests.test_ship_changed import fly_given_at_falmouth
    sys.path.insert(0, str(Path(here).parent / "away-84"))
    w, fly = fly_given_at_falmouth()[:2]; w.scenario.director = {"models": [ONE, TWO], "seats": 6, "seats_in_voyage": 20}; d = Path(tempfile.mkdtemp())
    for m in (ONE, TWO): consent.Record(m, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent")
    w.consent_records_dir = str(d / "consent"); first = w.own.ship.name
    for t, n in (("go to the boat", 5), ("come alongside the Fly", 600), ("take command of her", 60)): print("   he:", t, "->", w.submit(t).text[:110]); w.run(n)
    print("   he is in", w.own.ship.name, "his ship", w.players.ship.name if getattr(w, "players", None) else None, "the first", w.first_hull.ship.name)
    for o in (f"seat: {ONE} as officer for 5 samples", f"seat: {TWO} as officer of {w.own.ship.name} for 5 samples", f"seat: {TWO} as officer of {first} for 5 samples"): print("  ", o, "->", told(w, o)[:220])
    print("   held", {k: (s.get("hull"), s.get("what")) for k, s in w.director_seats.items()}); g = Game(d, w); c = GameClient("http://localhost:8000", "officer", http=g.http)
    try: print("   door:", c.station(ONE, "api")["words"][-90:])
    except Exception as e: print("   door refused", str(e)[:200])
    print("  ", st(w), told(w, "unseat: officer, enough")); roads(w, d, "fly")
