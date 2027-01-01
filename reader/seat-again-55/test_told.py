# ruff: noqa
"""What the model is told at the second start, held and from the book; and a save and reload between."""
import sys, time, re
from pathlib import Path
import pytest
sys.path.insert(0, str(Path.cwd() / "tests"))
from test_claude_door import LINE_WAIT_S, no_real_program, started  # noqa
from test_director_door import ASKED, Ended, directed_harbour  # noqa
from test_seat_again import WATCHER, _admitted, _ordered
from freesail.world import seats
from freesail.world.orders import director_seats
def text(e): return (e if isinstance(e, str) else f"[{e.data.get('result')}] {e.text}")[:330]
def told(b):
    t = b.call("get_brief", {})
    out = [s.strip() for s in re.split(r"(?<=[.])\s+", t) if re.search(r"director|owner's grant|second session|taken again|journal holds|earlier", s)]
    return [x[:330] for x in out] + [f"(brief of {len(t)} letters)"]
@pytest.mark.parametrize("road", ["first", "held", "book", "reload_running"])
def test_it(directed_harbour, monkeypatch, road):
    d = directed_harbour(); ended = Ended(d, monkeypatch)
    first, b = _admitted(d, ended); dr = d.s.g.driver; dr.tick(120); print("\n==", road)
    if road == "first": print("  ", *told(b), sep="\n   - "); return
    if road == "reload_running":
        saved = dr.save("mid"); r = d.s.g.http.post("/api/harbour/start", json={"load": Path(saved.data["path"]).name}); d.world = dr.world; d.tend(); ended.stopped(); d.tend()
        dr.tick(600); d.tend(); print("   ten minutes after the reload: held", list(director_seats(d.world)), "book", list(seats.ended_seats(d.world)))
    else:
        first.proc.kill(); first.proc.wait(5)
        if road == "book": b.close(); dr.tick(120); d.tend()
        d.tend()
    print("   again:", text(_ordered(d))); d.s.seen_at.unlink(missing_ok=True); d.s.admitted.clear()
    d.tend(); time.sleep(1); d.tend()
    if road == "reload_running": dr.tick(600); d.tend(); print("   ten minutes after the order: held", list(director_seats(d.world)), "book", list(seats.ended_seats(d.world)))
    nb = d.bridge(harbour_mcp=d.s.launch()); print(*told(nb), nb.phase, sep="\n   - ")
    print("   said:", [x for x in d.s.g.said if "watcher is" in x][-1][-260:])
