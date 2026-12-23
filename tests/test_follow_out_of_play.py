"""The drivers' `follow` out of normal play (the owner's word of 2026-12-18; the lead's nudge 287).

"For the follow command, it can be removed for normal play now outside of the director station,
except for as part of a debug or testing mode." The reader found the page's order line took it,
and its refusal named every ship on the sea, a sail raised only as "a sail" among them. So, at
the page's order line, the page's driver control and the console's prompt, `follow` is refused
in the game's words, naming no ship; a world with no ship of the player's (`ship: none`) keeps
it, the observer's only way aboard a ship; and the drivers' switch `--follow` (`Driver(follow=
True)`, `Console(follow=True)`) gives it back for a trial or a test. The director's own `follow`
(its world order's channel) is its own and is untouched; `go to the boat` and `come alongside`
move the drivers as before (tests/test_sail_keys_named.py, tests/test_boat_hull.py).
"""

from __future__ import annotations

import io
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from own_page import PageClient  # noqa: E402

from freesail.ui.console import Console  # noqa: E402
from freesail.ui.server import FOLLOW_REFUSED, Driver, create_app  # noqa: E402
from tests.test_observer import observed_world  # noqa: E402
from tests.test_sail_keys import _with_a_cutter  # noqa: E402


def _names_and_ids(w: Any) -> list[str]:
    out: list[str] = []
    for v in w.vessels.vessels:
        if v is w.vessels.own:
            continue
        out += [str(v.id), str(v.name)]
    return [x for x in out if x]


def test_follow_at_the_pages_order_line_is_refused_naming_no_ship():
    w, v = _with_a_cutter(6.0)
    w.run(120)
    d = Driver(w)
    d.hold()
    sent: list[dict[str, Any]] = []
    d.add_listener(sent.append)
    lines = len(w.log)
    for words in ('follow "Renard"', f"follow {v.id}", 'follow "Nobody Afloat"', "follow nobody"):
        e = d.submit(words)
        assert e.kind == "driver.refused" and e.text == FOLLOW_REFUSED, (words, e.text)
        assert w.followed is None or w.followed == "the ship", w.followed
    told = [m["event"]["text"] for m in sent if m.get("type") == "event"]
    assert told and all(t == FOLLOW_REFUSED for t in told)
    assert not [x for x in _names_and_ids(w) if x in FOLLOW_REFUSED]
    assert not [e for e in w.log[lines:] if e.kind in ("driver.refused", "driver.follow")]


def test_follow_at_the_pages_driver_control_is_refused_naming_no_ship():
    w, _v = _with_a_cutter(6.0)
    w.run(60)
    d = Driver(w)
    d.hold()
    with PageClient(create_app(d, game="the page's game")) as c:
        r = c.post("/api/driver", json={"action": "follow", "value": "Renard"})
        assert r.status_code == 403 and r.json()["detail"] == FOLLOW_REFUSED, r.text


def test_follow_at_the_consoles_prompt_is_refused_naming_no_ship():
    w, _v = _with_a_cutter(6.0)
    w.run(60)
    out = io.StringIO()
    con = Console(w, out=out)
    before = w.followed
    assert con.handle_line('follow "Renard"')
    assert FOLLOW_REFUSED in out.getvalue() and "Renard" not in out.getvalue()
    assert w.followed == before


def test_the_drivers_switch_gives_follow_back_for_a_trial():
    w, _v = _with_a_cutter(6.0)
    w.run(60)
    d = Driver(w, follow=True)
    d.hold()
    e = d.submit('follow "Renard"')
    assert e.kind == "driver.follow", e.text
    assert d.submit('follow "the ship"').kind == "driver.follow"
    out = io.StringIO()
    con = Console(w, out=out, follow=True)
    assert con.handle_line('follow "Renard"') and FOLLOW_REFUSED not in out.getvalue()


def test_a_world_with_no_ship_of_the_players_keeps_follow():
    w, _sf = observed_world()
    d = Driver(w)
    d.hold()
    e = d.submit('follow "Medusa"')
    assert e.kind == "driver.follow" and "Following the Medusa" in e.text, e.text
    assert d.submit("follow nobody").kind == "driver.follow"
