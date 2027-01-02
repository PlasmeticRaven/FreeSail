# ruff: noqa
"""Orders changed while a captain is paused: what he is given when resumed, at the API door and at the chat door; once, twice, changed back, let go; saves."""
import os, sys
sys.argv = ["x"]; sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests", __file__.rsplit("/", 2)[0] + "/orders-90"]
from told import *
K = ("rders are changed", "orders, changed", "tells you", "Your turn is open", "Notice from", "aused", "esumed", "is the captain's", "put to")
def turns(h, n): [print("   TURN", {a: b for a, b in t.content.items() if a in ("reason", "notices", "word")}) for t in h.turns[n:] if t.role == "data" and isinstance(t.content, dict)]
def api(ship, pre, steps):
    global g, w
    g, w, x = game(); hull = x if ship else w; c = door(g, "captain", ship); h = hull.agents["captain"]; run(g, 90, (h, c))
    for s in steps:
        n = len(h.turns)
        if s == "pause": h.pause("the owner's word"); run(g, 30, (h, c)); print("  PAUSED", h.agent.state, "turns while paused", len(h.turns) - n)
        elif s == "resume": print("  while paused he was given:", [t for t in h.turns[n:]]); h.resume(); run(g, 5, (h, c)); print("  RESUMED", h.agent.state); turns(h, n); print("   left waiting:", h.agent.word); m = len(h.turns); run(g, 130, (h, c)); turns(h, m)
        elif s == "run": run(g, 90, (h, c))
        elif s == "release": h.stand_down("leave", by="the captain"); print("  LET GO, waiting:", h.agent.word)
        elif s == "saves": roads(w, "here")
        else: order(w, pre + "intent " + s)
    print("   told in all:", sum(json.dumps(t.content, default=str).count("Your orders are changed") for t in h.turns))
def chat(ship, pre, steps):
    global g, w
    g, w, x = game(); hull = x if ship else w; cl = GameClient("http://localhost:8000", "captain", http=g.http, ship=ship); br = M.Bridge(cl, MODEL, wait=0.0, slice_s=0.05, tell_owner=lambda t: None); read_whole(br, br.serve("state", {})); br.serve("stand_by", {"until": "eight bells"}); g.driver.tick(70); h = hull.agents["captain"]
    def show(what): print("  ##", what); [print("   |", l[:330]) for l in str(br.serve("state", {})).splitlines() if any(k in l for k in K)]
    for s in steps:
        if s == "pause": h.pause("the owner's word"); g.driver.tick(20); show("paused")
        elif s == "resume": h.resume(); g.driver.tick(3); show("resumed"); print("    ", str(br.serve("stand_by", {"until": "eight bells"}))[:100]); g.driver.tick(70); show("a minute on")
        elif s == "saves": roads(w, "here")
        else: order(w, pre + "intent " + s)
P, F, U = "bound for Plymouth", "bound for Falmouth", "bound for Ushant"
for ship, pre in (("X", 'ship "X": '), ("", "captain: ")):
    for f in (api, chat):
        print("#####", f.__name__, ship or "our own", "ONCE"); f(ship, pre, ["pause", P, "saves", "resume", "saves"])
        print("##### TWICE"); f(ship, pre, ["pause", P, "resume", "pause", U, "resume"])
        print("##### TWO CHANGES IN ONE PAUSE, AND BACK"); f(ship, pre, ["pause", U, P, P, "resume"])
        print("##### CHANGED AND PUT BACK, AND NOTHING CHANGED"); f(ship, pre, ["pause", P, F, "resume", "pause", "resume"])
print("##### PAUSED AND LET GO"); api("X", 'ship "X": ', ["pause", P, "release", U])
print("##### CHANGED WHILE HE STANDS, NOT YET GIVEN, THEN PAUSED"); api("X", 'ship "X": ', [P, "pause", U, "resume"])
