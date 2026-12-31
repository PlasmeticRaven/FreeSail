#!/usr/bin/env python3
"""Plays a case with the game's own STAND-IN model (freesail.agents.fake.Fake) at a station.

    python3 reader/play/station.py reader/play/station14.txt

No real model and no real door: the stand-in only does what the script's lines say, through the
station's own harness and tools, a turn each game minute. The player's lines go through the
console's own `handle_line`, as typed. The script's first line is `#! ` and the console's
arguments. Then:
    ## ...                      a note of mine
    SEAT NAME STATION [of SHIP] a stand-in takes a station: officer, captain, passenger, master
    NAME: tool key=value | tool the stand-in's next turn: calls of its tools ('say: words' speaks)
    RESEAT NAME                 a stand-in comes back to the station it left
    anything else               typed at the prompt by the player
"""
import argparse, io, re, sys, tempfile, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call
from freesail.agents import agent as A
from freesail.ui import console as C
from freesail.world import crews

lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
SAVES = tempfile.mkdtemp(prefix="fsstation")

def show(name, turns):
    """What the station is told: its sample's reason and lines, and its tools' answers."""
    for t in turns[-1:]:
        c = t.content if isinstance(t.content, dict) else {}
        for r in c.get("tool_results") or []:
            v = r.get("result", r) if isinstance(r, dict) else r
            print(f"   <{name}'s tool> " + re.sub(r"\s+", " ", str(v))[:700])
        if not c.get("tool_results"):
            for k in ("reason", "words", "question", "stood_by"):
                if c.get(k): print(f"   <{name} is told, {k}> " + re.sub(r"\s+", " ", str(c[k]))[:500])

class Seat:
    def __init__(self, name): self.name, self.todo, self.h = name, [], None
    def model(self):
        def turn(last, turns):
            show(self.name, turns)
            return self.todo.pop(0) if self.todo else Reply()
        return Fake([turn], loop=True)

def main():
    # the console's own start: its parser, its world, its scenario
    got = {}
    class Keep(C.Console):
        def __init__(self, *a, **k): super().__init__(*a, **k); got["c"] = self
        def loop(self, q): pass
        def run_interactive(self): pass
        def close(self): pass
    C.Console, old = Keep, C.Console
    sys.stdin = io.StringIO("")
    C.main(lines[0][2:].split() + ["--saves", SAVES])
    con, seats = got["c"], {}
    world = con.world
    def save(w, why):
        from freesail.core import replay
        p = os.path.join(SAVES, "station.json"); replay.save_to_file(w, p)
        print("   <saved: %s>" % why); return p
    for l in lines[1:]:
        if not l.strip(): continue
        print("\n>>> " + l if not l.startswith("##") else "\n" + l)
        if l.startswith("##"): continue
        m = re.match(r"SEAT (\w+) (\w+)(?: of (.+))?$", l)
        if m:
            name, st, ship = m.groups(); s = seats[name] = Seat(name)
            hull = crews.station_world(world, ship)[1] if ship else world.first_hull
            pol = SamplingPolicy.in_lockstep(60, "notable", "urgent")
            s.h = Harness(hull, getattr(A, st)(pol, world=hull), s.model(), save=save)
            s.h.model_name = "the stand-in " + name; s.h.door = "runner"
            s.h.start(); continue
        m = re.match(r"TAKE (\w+) (\w+) of (.+)$", l)
        if m:  # after a load: the stand-in sits again at the station the save has it holding
            name, st, ship = m.groups(); s = seats[name] = Seat(name)
            hull = next(h for h in world.hulls.values() if getattr(getattr(h, "ship", None), "name", "") == ship)
            s.h = next(h for h in hull.agents.values() if h.station.name.startswith(st)) if hull.agents else None
            if s.h is None:  # he is out of her: in her boat
                s.h = next(h for x in world.hulls.values() for h in x.agents.values() if h.station.name.startswith(st))
            s.h.take_over(s.model()); print("   taken up:", s.h.station.name); continue
        if l.startswith("LIST"):  # reads and prints, nothing else: what is where
            for v in world.vessels.vessels:
                if getattr(v, "boat_of", None): print("   sea:", v.id, "done" if v.done else "", "hull" if v.crew is not None else "NO HULL", "| in hulls:", str(v.id) in world.hulls)
            for h in world.hulls.values():
                b = getattr(getattr(h, "dealings", None), "boat", None)
                if b is not None and (b.away or b.hull): print("   boat of", h.ship.name, "away", b.away, "hull", b.hull, "in hulls", str(b.hull) in world.hulls)
            print("   persons in boats:", [(p.name, p.role, p.hull, p.home) for p in world.registry.persons() if "boat" in str(p.hull) or p.where == "boat"]); continue
        if l.startswith("RESEAT "):
            s = seats[l.split()[1]]; print("  ", s.h.reseat(s.model(), identity="")); continue
        m = re.match(r"(\w+): (.*)$", l)
        if m and m[1] in seats:
            calls, text = [], ""
            for part in m[2].split(" | "):
                if part.startswith("say "): text = part[4:]; continue
                tool, _, rest = part.partition(" ")
                k, _, v = rest.partition("=")
                calls.append(call(tool, **({k: v} if k else {})))
            seats[m[1]].todo.append(Reply(text=text, calls=tuple(calls)))
            continue
        con.handle_line(l)
        for s in seats.values():
            if s.h.agent.released and not getattr(s, "told", 0):
                s.told = 1; print(f"   <{s.name} has left the station: {s.h.agent.words()}>")
main()
