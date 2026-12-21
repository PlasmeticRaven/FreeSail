"""The sails' keys' guards (the lead's nudge 287, the first reader's findings (a) to (d)).

(a) A station seated on another hull named her in the stations table ("ident": "renard/lookout",
    and her name beside it) in every snapshot and socket message, since `served` split a string on
    ":" alone: the table's rows of other hulls are keyed, the snapshot's and `/api/agents`'.
(b) No test seated a station with no authority (the watcher) and scanned what it was served: here
    every tool a watcher has is called and its answer scanned.
(c) Nothing caught `served` skipping a mapping's keys (no payload has a vessel's id for a key
    today): a vessel's id as a key, at any depth, is served as her key.
(d) A key is eight hex digits, and nothing guarded two vessels in sight sharing one
    (`in_sight_by_key` took the first): two that answer to one key are refused as any name
    nothing in sight answers to, never given to the first.
"""

from __future__ import annotations

from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from own_page import PageClient  # noqa: E402

from freesail.agents import Fake, Harness, SamplingPolicy, watcher  # noqa: E402
from freesail.agents import tools as T  # noqa: E402
from freesail.agents.agent import lookout  # noqa: E402
from freesail.api import sail_keys  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402
from freesail.world import crews as K  # noqa: E402
from tests.test_sail_keys import SALT, _strings, _with_a_cutter, _word  # noqa: E402


def _leaks(w: Any, payload: Any, v: Any) -> list[tuple[str, str]]:
    words = [_word(v.id)] + ([_word(v.name)] if not sail_keys.name_known(w, v) else [])
    return [(p, s) for p, s in _strings(payload) if any(rx.search(s) for rx in words)]


def _the_cutter_with_her_lookout_seated(tmp_path: Any) -> tuple[Any, Any, Driver, Any]:
    w, v = _with_a_cutter(6.0)
    w.__dict__["sail_salt"] = SALT
    w.run(120)
    assert not sail_keys.name_known(w, v)
    _vessel, hull = K.station_world(w, "Renard")
    h = Harness(hull, lookout(SamplingPolicy.in_lockstep(600), world=hull), Fake([]), save=None)
    h.model_name, h.door = "the fake at her masthead", "runner"
    h.start()
    d = Driver(w)
    d.hold()
    app = create_app(
        d, game="the keys' guards", consent_records=tmp_path / "c", saves_dir=tmp_path / "s"
    )
    return w, v, d, app


def test_a_station_of_another_hull_is_keyed_in_the_stations_table(tmp_path):
    w, v, d, app = _the_cutter_with_her_lookout_seated(tmp_path)
    with PageClient(app) as page:
        snap = d.snapshot()
        rows = [r for r in snap["agents"] if r.get("vessel")]
        assert rows, snap["agents"]
        key = sail_keys.key_of(w, v.id)
        assert rows[0]["vessel"] == key and rows[0]["ident"].startswith(f"{key}/"), rows[0]
        assert rows[0]["ship"] == key and rows[0]["station"] == f"lookout of {key}", rows[0]
        assert rows[0]["line"].startswith(f"The lookout of {key} ("), rows[0]["line"]
        agents = page.get("/api/agents").json()
        assert _leaks(w, snap, v) == [] and _leaks(w, agents, v) == []
        # the game's own table keeps the truth
        own = [r for r in d.desk.stations() if r.get("vessel")]
        assert own[0]["vessel"] == v.id and own[0]["ship"] == "Renard"


def test_a_watcher_is_served_no_vessels_id_or_name_not_had(monkeypatch):
    """A station with no authority (the watcher) is on the keys' road as every station but the
    director is: every tool it has is scanned; and, since its readings are words that hold no id
    today (so that the reader's plant, the director's exemption widened to the watcher, failed
    nothing), a tool that served her id bare is shown to reach the watcher as her key."""
    import dataclasses

    w, v = _with_a_cutter(6.0)
    w.__dict__["sail_salt"] = SALT
    h = Harness(w, watcher(SamplingPolicy.in_lockstep(600), world=w), Fake([]), save=None)
    h.model_name, h.door = "the fake watcher", "runner"
    h.start()
    w.run(180)
    assert w.lookout.made_out(v.id) is not None and not sail_keys.name_known(w, v)
    served: dict[str, Any] = {}
    for name in ("readings", "state", "read_log", "chart", "ship_view", "truth", "library"):
        args: dict[str, Any] = {"since_tick": 0} if name == "read_log" else {}
        served[name] = T.call(w, "watcher", name, args)
    assert _leaks(w, served, v) == [], _leaks(w, served, v)[:3]
    assert "a cutter on the larboard quarter" in served["readings"]["strangers"]
    bare = dataclasses.replace(T.TOOLS["state"], fn=lambda world, station: {"seen": v.id})
    monkeypatch.setitem(T.TOOLS, "state", bare)
    assert T.call(w, "watcher", "state", {}) == {"seen": sail_keys.key_of(w, v.id)}


def test_served_keys_a_mappings_keys_at_any_depth():
    w, v = _with_a_cutter(6.0)
    w.run(120)
    key = sail_keys.key_of(w, v.id)
    given = {v.id: {"x": [v.id, {v.id: f"{v.id}:300", "n": f"{v.id}/lookout#2"}]}, "y": 1}
    got = sail_keys.served(w, given)
    assert got == {key: {"x": [key, {key: f"{key}:300", "n": f"{key}/lookout#2"}]}, "y": 1}
    assert given[v.id]["x"][0] == v.id  # a copy; the game's own value is not changed


def test_two_vessels_answering_to_one_key_are_refused_as_any_name_nothing_answers_to(
    monkeypatch,
):
    from freesail import units
    from freesail.world.geo import destination
    from tests.test_brains import put

    w, v = _with_a_cutter(6.0)
    off = destination(w.position, 90.0, 6.0 * units.CABLE)
    other = put(
        w,
        "merchant brig",
        "britain",
        {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg},
        "bound for Falmouth",
        intent="bound for Falmouth",
        name="Nancy",
    )
    w.run(120)
    assert w.lookout.made_out(v.id) is not None and w.lookout.made_out(other.id) is not None
    key = sail_keys.key_of(w, v.id)
    assert sail_keys.in_sight_by_key(w, key) is v  # one answers: taken
    monkeypatch.setattr(sail_keys, "key_of", lambda world, vid, tick=None, observer=None: key)
    assert sail_keys.in_sight_by_key(w, key) is None  # two answer: neither
    given, guess = sail_keys.door_order(w, f"make out {key}")
    assert guess is None and key in given  # stays a key nothing answers to, for the game
    e = w.submit(given)
    assert e.kind == "order.rejected" and "Nothing in sight answers to" in e.text, e.text
