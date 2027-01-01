# ruff: noqa
"""In the harbour: the session of an admitted seat is cut and its station released by the door's
going; the seat ends and is kept; `seat again:`; the clock runs a minute while the session starts."""
import sys, time
from pathlib import Path
import pytest
sys.path.insert(0, str(Path.cwd() / "tests"))
from test_claude_door import LINE_WAIT_S, no_real_program, started  # noqa
from test_director_door import ASKED, Ended, directed_harbour  # noqa
from test_seat_again import WATCHER, _admitted, _ordered
from freesail.agents import director as D
from freesail.world import seats
from freesail.world.orders import director_seats
def text(e): return e if isinstance(e, str) else f"[{e.data.get('result')}] {e.text}"
@pytest.mark.parametrize("wait", [0, 60, 120])
def test_it(directed_harbour, monkeypatch, wait):
    d = directed_harbour(); ended = Ended(d, monkeypatch)
    first, b = _admitted(d, ended); dr = d.s.g.driver; dr.tick(120)
    first.proc.kill(); first.proc.wait(5)
    b.close()

    print("\n== wait", wait, "station released:", d.world.agents["watcher"].agent.released)
    dr.tick(120); d.tend(); d.tend()
    print("  held", list(director_seats(d.world)), "book", list(seats.ended_seats(d.world)))
    d.told.clear()
    print("  again:", text(_ordered(d))[:200])
    d.s.seen_at.unlink(missing_ok=True); d.s.admitted.clear()
    d.tend()
    time.sleep(1)
    if wait: dr.tick(wait)
    d.tend(); d.tend(); time.sleep(1.5)
    print("  held", list(director_seats(d.world)), "book", list(seats.ended_seats(d.world)))
    print("  doors", [(x.seat_number, x.running) for x in d.harbour.doors.values()])
    try:
        nb = d.bridge(harbour_mcp=d.s.launch()); print("  the new session's first brief:", nb.call("get_brief", {})[:160], "| phase", nb.phase)
    except BaseException as x: print("  bridge:", repr(x)[:300])
    print("  told:", d.told); print("  log:", [x.text[:150] for x in D.log_of(d.world).entries][-3:])
