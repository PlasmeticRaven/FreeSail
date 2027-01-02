# ruff: noqa
"""414: the player's own station asked for at each door; what the asker reads, letter for letter; and what the refusal leaves behind it."""
import json, os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import consent, mcp_server as M, director as DD
from freesail.agents.remote import DeskError, GameClient
from freesail.agents.seat import seat_player
from freesail.world import movement as MV
from tests.test_between_hulls import _brig_alongside
from tests.test_mcp_server import Game
YES, NEW = "a-made-up-model", "a-model-never-asked"
def game(world=None):
    d = Path(tempfile.mkdtemp()); consent.Record(YES, "t", "2026-10-23", consent.YES, answer="Yes.", drill="passed").write(d / "consent"); g = Game(d, world); g.world.consent_records_dir = str(d / "consent"); g.dir = d; return g
def asks(g, st, door, ship="", m=YES): r = g.http.post(f"/api/agents/{st}", json={"model_name": m, "door": door, "ship": ship}); return f"{r.status_code} " + (r.json().get("phase") if r.status_code == 200 else str(r.json().get("detail")))
def left(g):
    DD.log_of(g.world)  # (my own look makes the director an empty journal)
    w = g.world; s = w.save(); [s.pop(k, None) for k in ("sail_salt", "saved_at")]
    return json.dumps(s, sort_keys=True, default=str), sorted(str(p.relative_to(g.dir)) + str(p.stat().st_size) for p in g.dir.rglob("*") if p.is_file()), {k: len(h.log) for k, h in w.hulls.items()}, len(DD.log_of(w).entries), list(g.driver.desk.seats), sorted(g.driver.desk._harbour_mcp)
for station in ("officer", "lookout"):
    print("##### the player seated as", station); g = game(); seat_player(g.world, station, door="browser"); g.driver.tick(60); a = left(g)
    for door in ("mcp", "api", "runner"):
        for m in (YES, NEW): print("  ", door, m, "->", asks(g, station, door, m=m), "| leaves nothing:", left(g) == a)
    for name in (station, g.world.player_seat.station.name, station.upper()): print("   asked as", repr(name), "->", asks(g, name, "api"))
    b = M.Bridge(GameClient("http://localhost:8000", station, http=g.http), YES, wait=0.0, slice_s=0.05, tell_owner=lambda t: None)
    for i in range(2):
        try: print("   the chat door's model reads:", repr(str(b.serve("state", {}))[:400]))
        except BaseException as e: print("   the chat door's model reads:", type(e).__name__, repr(str(e)[:400]))
    print("   leaves nothing:", left(g) == a, [i for i, (x, y) in enumerate(zip(left(g), a)) if x != y])
    for other in ("captain", "lookout" if station == "officer" else "officer", "master", "watcher"): print("   another post,", other, "->", asks(g, other, "api"))
    print("   the player's seat after all:", g.world.player_seat.agent.state, "|", [(k, h.model_name) for k, h in g.world.agents.items()])
    g.driver.submit(f"stand down the {station}"); print("   let go:", g.world.player_seat is None or g.world.player_seat.agent.released, "->", asks(g, station, "mcp", m=YES + "x"), asks(g, station, "mcp"))
print("##### no seat below the captain's"); g = game(); print("   captain by chat", asks(g, "captain", "mcp"));
for d in ("api", "runner"): g = game(); print("   captain by", d, asks(g, "captain", d))
g = game()
for st in ("captain", "officer of the watch"):
    try: print("   the harbour's session at", st, "-> let in", bool(g.driver.desk.reserve_harbour_mcp(st, "", YES)))
    except DeskError as e: print("   the harbour's session at", st, "->", e)
print("##### the player visits the X"); w, v, x = _brig_alongside(); g = game(w); s = seat_player(w, "officer", door="browser"); MV.put_aboard(w, w.stations.holder("officer of the watch"), x, by="the boat"); print("   he is in", s.world.ship.name); a = left(g)
for d in ("mcp", "api", "runner"): print("  ", d, "his post at home ->", asks(g, "officer", d), "| by her name ->", asks(g, "officer", d, ship=w.first_hull.ship.name), "| leaves nothing:", left(g) == a)
print("   the X's officer ->", asks(g, "officer", "mcp", ship="X"), "| the X's captain ->", asks(g, "captain", "api", ship="X")); print("   his seat:", s.agent.state, s.world.ship.name)
print("##### the captain in the launch, the player the officer aboard"); w, v, x = _brig_alongside(); g = game(w); s = seat_player(w, "officer", door="browser"); print("   ", w.submit("go to the boat").text[:80]); w.run(5); print("   followed", w.own.ship.name, "his seat in", s.world.ship.name, "->", asks(g, "officer", "api"), "| captain ->", asks(g, "captain", "mcp"))
print("##### a director's seat held there, and the player sits down first"); g = game(); w = g.world; w.scenario.director = {"models": [YES], "seats": 3, "seats_in_voyage": 9}; e = w.world_order(f"seat: {YES} as officer for 9 samples", "the director"); print("   ", e.data["result"]); seat_player(w, "officer", door="browser"); a = left(g); print("    its door ->", asks(g, "officer", "api"), "| leaves nothing:", left(g) == a, "| the seat", w.director_seats)
print("##### a model kept there while its door is gone, and the player sits down"); g = game(); b = M.Bridge(GameClient("http://localhost:8000", "officer", http=g.http), YES, wait=0.0, slice_s=0.05, tell_owner=lambda t: None); b.serve("state", {}); g.world.agents["officer of the watch"].door_act("stand_down", "the door closed", "the MCP bridge"); seat_player(g.world, "officer", door="browser"); print("    its model, come back ->", asks(g, "officer", "mcp"))
