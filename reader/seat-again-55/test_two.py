# ruff: noqa
"""Two sessions for one station? The order twice in one tick; while the readiness is asked; beside a
running session by the road that asks the World alone; a held seat whose station another model has;
the order's refusal by the switch; and many orders for a seat never admitted."""
import sys, time
from pathlib import Path
import pytest
sys.path.insert(0, str(Path.cwd() / "tests"))
from test_claude_door import LINE_WAIT_S, no_real_program, started  # noqa
from test_director_door import ASKED, Ended, directed_harbour  # noqa
from test_seat_again import WATCHER, _admitted, _ordered
from freesail.agents import director as D, consent
from freesail.world import seats
from freesail.world.orders import director_seats
def text(e): return (e if isinstance(e, str) else f"[{e.data.get('result')}] {e.text}")[:230]
def doors(d): return [(x.seat_number, x.running) for x in d.harbour.doors.values()]
def settle(d, n=3):
    for _ in range(n): d.tend(); time.sleep(.7)
def raw(d, w=WATCHER):
    with d.s.g.driver.lock: return d.world.world_order(w, "the director")
def test_twice_in_a_tick(directed_harbour, monkeypatch):
    d = directed_harbour(); e = Ended(d, monkeypatch); f, b = _admitted(d, e); f.proc.kill(); f.proc.wait(5); d.tend()
    print("\n== twice:", text(_ordered(d))); print("  ", text(_ordered(d))); settle(d); print("  doors", doors(d), list(director_seats(d.world).values())[0]["number"])
def test_while_ready(directed_harbour, monkeypatch):
    d = directed_harbour(); e = Ended(d, monkeypatch); f, b = _admitted(d, e); f.proc.kill(); f.proc.wait(5); d.tend()
    held = []; d.harbour.off_the_clock = lambda fn: held.append(fn)
    print("\n== while the readiness is asked:", text(_ordered(d))); d.tend(); print("   asked:", len(held), "checks", len(d.harbour._seat_checks))
    print("   again:", text(_ordered(d))); print("   by the World alone:", text(raw(d)))
    for fn in list(held): fn()
    d.harbour.off_the_clock = lambda fn: fn(); settle(d); print("  doors", doors(d), list(director_seats(d.world).values())[0]["number"], d.told[-2:])
def test_beside_running(directed_harbour, monkeypatch):
    d = directed_harbour(); e = Ended(d, monkeypatch); f, b = _admitted(d, e)
    print("\n== beside a running one:", text(_ordered(d))); print("   by the World alone (the typed order of the console or a replayed road):", text(raw(d)))
    settle(d); print("  doors", doors(d))
def test_other_there(directed_harbour, monkeypatch):
    d = directed_harbour(); e = Ended(d, monkeypatch); 
    print("\n== held, never started, the player's words:", text(d.order())); 
    d.switch(False); d.tend(); print("   switch off:", text(_ordered(d)), "| world alone:", text(raw(d))); settle(d); print("  doors", doors(d), d.told[-1:])
def test_over_and_over(directed_harbour, monkeypatch):
    d = directed_harbour(); e = Ended(d, monkeypatch); d.order(); d.tend()
    print("\n== over and over, never admitted")
    for i in range(6):
        x = list(d.harbour.doors.values())[-1]; x.proc.kill(); x.proc.wait(5); d.tend(); r = text(_ordered(d)); d.tend(); time.sleep(.4)
    print("  ", r); print("   sessions started:", len(d.harbour.doors), "made", d.world.director_seats_made, "again", d.world.director_seats_again, "| line:", D.budget_words(d.world)[-170:])
def test_left_for_good(directed_harbour, monkeypatch):
    d = directed_harbour(); e = Ended(d, monkeypatch); f, b = _admitted(d, e)
    import inspect
    r = b.call("opt_out", {"note": "enough", "final": True}); print("\n== for good:", r[:200]); d.s.g.driver.tick(120); f.proc.kill(); f.proc.wait(5); settle(d, 2)
    print("   again:", text(_ordered(d))); print("   a plain seat:", text(d.order())); settle(d); print("  doors", doors(d)); nb = d.bridge(harbour_mcp=d.s.launch()); print("  ", nb.call("get_brief", {})[:300], nb.phase)
