# ruff: noqa
"""A seat of hours, saved and read again, no session for an hour and a half: what its budget says."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "tests"))
from test_claude_door import no_real_program, started  # noqa
from test_director_door import Ended, directed_harbour  # noqa
from test_seat_again import _ordered
from freesail.agents.remote import STATION
from freesail.agents import director as D
from freesail.world.orders import director_seats
def test_it(directed_harbour, monkeypatch):
    d = directed_harbour(); ended = Ended(d, monkeypatch); print("\n", str(d.order(budget="2 hours").text)[:120]); d.tend(); ended.started_and_admitted()
    b = d.bridge(harbour_mcp=d.s.launch()); b.call("get_brief", {}); b.call("answer", {"text": "Yes."}); assert b.phase == STATION; d.tend()
    dr = d.s.g.driver; dr.tick(600); saved = dr.save("mid"); d.s.g.http.post("/api/harbour/start", json={"load": Path(saved.data["path"]).name}); d.world = dr.world; d.tend(); ended.stopped(); d.tend()
    print("  after the reload:", D.budget_words(d.world)[-60:]); dr.tick(5400); print("  an hour and a half with no session:", D.budget_words(d.world)[-60:]); dr.tick(1800); d.tend()
    print("  two hours:", D.budget_words(d.world)[-90:], [e.text[-150:] for e in D.log_of(d.world).entries][-1]); r = _ordered(d); print("  again:", r if isinstance(r, str) else r.text[:250])
