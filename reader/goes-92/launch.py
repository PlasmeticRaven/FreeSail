# ruff: noqa
"""667's successor: our officer commands our launch under a director's seat; another model asks for his post at each door; his own door drops and
comes back; he comes home; saves by each road. And a captain of the X in his own boat. argv: ours|xs"""
import json, os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", os.path.dirname(os.path.abspath(__file__))]
which = sys.argv[1:] ; sys.argv = sys.argv[:1]
from visit import *  # noqa (runs no scene)
TWO = "two-made-up-model"
def other(p, st, ship=""):
    consent.Record(TWO, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(p.d / "consent")
    for d in ("mcp", "api", "runner"): r = p.g.http.post(f"/api/agents/{st}", json={"model_name": TWO, "door": d, "ship": ship}); print(f"      another model at {st} {ship}, {d}:", r.status_code, repr(str(r.json().get("detail") or r.json().get("phase"))))
if "ours" in which:
    p = P(); p.own = True; p.o(f"seat: {ONE} as officer for 1 hours"); p.door(); p.run(20); p.q = ["go to the boat", "out oars"]; p.run(260); p.show("he commands the launch"); other(p, "officer"); p.o(f"seat: {ONE} as officer for 5 samples"); p.roads("in the launch")
    p.c.release("the door closed"); p.run(61); p.show("his door gone"); p.roads("door gone"); p.o("seat again: officer"); p.door(); p.run(70); p.show("his door back"); other(p, "officer"); p.q = ["come aboard"]; p.run(900); p.show("home"); p.roads("home"); p.run(3300); p.show("past the hour"); p.log(); p.roads("end")
if "gone" in which:
    p = P(); p.own = True; p.door(); p.run(20); p.q = ["go to the boat", "out oars"]; p.run(260); p.c.release("the door closed"); p.run(61); p.show("no director's seat; his door gone in the launch"); other(p, "officer"); p.run(61); p.show("after")
if "xs" in which:
    p = P(); p.own = True; p.o(f"seat: {ONE} as captain of X for 1 hours"); p.door("captain", "X"); p.run(130); p.q = ["go to the boat", "out oars"]; p.run(260); p.show("the X's captain commands his own boat"); other(p, "captain", "X"); p.c.release("the door closed"); p.run(61); p.show("his door gone"); p.o("seat again: X"); p.door("captain", "X"); p.run(70); p.show("his door back"); p.o("unseat: X"); p.run(61); p.log(); p.roads("end")
