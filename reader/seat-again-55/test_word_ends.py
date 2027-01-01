# ruff: noqa
"""A seat held through the second command-line door whose station was just left: by the model's own
word, by a person's word, by the door's drop; then `seat again:` at once (before the minute's look)."""
import sys
from pathlib import Path
from typing import Any
import pytest
sys.path.insert(0, str(Path.cwd() / "tests"))
from test_claude_door import LINE_WAIT_S, no_real_program, started  # noqa
from test_director_door import ASKED, Ended, directed_harbour  # noqa
from test_seat_again import WATCHER, _admitted, _ordered
from freesail.agents import director as D
from freesail.agents.remote import STATION
from freesail.world import seats
from freesail.world.orders import director_seats

def text(e): return e if isinstance(e, str) else f"[{e.data.get('result')}] {e.text}"

WAYS = ["opt_out", "stand_down", "captain"]  # and the session then ends of itself, as a program does whose station is released

@pytest.mark.parametrize("ticks", [0])
@pytest.mark.parametrize("way", WAYS)
def test_way(directed_harbour, monkeypatch, way, ticks):
    d = directed_harbour(); ended = Ended(d, monkeypatch)
    first, b = _admitted(d, ended)
    dr = d.s.g.driver; dr.tick(120)
    h = d.world.agents["watcher"]
    print("\n==", way, "ticks", ticks, "| seat", director_seats(d.world), "samples", h.agent.samples)
    if way == "opt_out": r = b.call("opt_out", {"note": "I do not want this."})
    elif way == "stand_down": r = b.call("stand_down", {"note": "I would rather not go on."})
    elif way == "captain": r = d.s.g.http.post("/api/order", json={"text": "stand down the watcher"}).json()
    elif way == "owner": r = d.s.g.http.post("/api/harbour/stations/watcher/stand_down", json={}).text
    elif way == "unseat":
        with dr.lock: r = text(d.world.world_order("unseat: watcher", "the director"))
    else: r = first.proc.kill() or "killed"
    print("  said:", str(r)[:300])
    first.proc.kill(); first.proc.wait(5)
    print("  released", h.agent.released, [ (x.by, x.act if hasattr(x,'act') else '') for x in (h.agent.leavings or ())])
    if ticks: dr.tick(120)
    d.told.clear()
    d.tend(); d.tend()
    print("  told:", d.told)
    print("  doors", [(x.seat_number, x.running) for x in d.harbour.doors.values()])
    print("  held:", director_seats(d.world), "book:", seats.ended_seats(d.world))
    import time
    t=time.time()
    while first.running and time.time()-t < 6: time.sleep(.1)
    e = _ordered(d); print("  seat again:", text(e)[:420])
    n = len(d.harbour.doors)
    d.tend(); time.sleep(.5); d.tend(); time.sleep(1.5); d.tend()
    print("  doors after", [(x.seat_number, x.running) for x in d.harbour.doors.values()], "new session started:", len(d.harbour.doors) > n)
    if len(d.harbour.doors) > n and way != "drop":
        try:
            nb = d.bridge(harbour_mcp=d.s.launch()); got = nb.call("get_brief", {})
            print("  the new session is told (phase", nb.phase, "):", str(got)[:1200])
        except BaseException as x: print("  bridge:", repr(x)[:500])
    print("  told:", d.told)
    print("  used:", D.budget_words(d.world)[:600])
