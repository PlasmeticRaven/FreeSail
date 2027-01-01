# ruff: noqa
"""Started again once; that session JOINS, and drops; the order given at once, the seat still held and not yet in the book: it is the director's to give."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parent.parent/"long-line-61")]
from test_purse import *  # noqa
from test_seat_again import _ordered,_a_fresh_session_takes_the_station_again,_admitted
for _n in ("test_over_and_over","test_hours_dead_session","test_owner_stop"): globals().pop(_n,None)
def test_it(directed_harbour,monkeypatch):
    d=directed_harbour(); e=Ended(d,monkeypatch); first,_b=_admitted(d,e); first.proc.kill(); first.proc.wait(5); d.tend(); print("\n  first order:",text(_ordered(d))[:8],"held",list(director_seats(d.world)))
    _a_fresh_session_takes_the_station_again(d,e,first); (x,)=[y for y in d.harbour.doors.values() if y.running]; x.proc.kill(); x.proc.wait(5); d.tend(); print("  joined and dropped; held",list(director_seats(d.world)),"book",list(seats.ended_seats(d.world))); print("  at once:",text(_ordered(d))[:160])
