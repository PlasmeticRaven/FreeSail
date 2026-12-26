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

from io import StringIO
from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from own_page import PageClient  # noqa: E402

from freesail.agents import Fake, Harness, SamplingPolicy, watcher  # noqa: E402
from freesail.agents import tools as T  # noqa: E402
from freesail.agents.agent import CAPTAIN, lookout  # noqa: E402
from freesail.api import sail_keys  # noqa: E402
from freesail.ui.console import Console  # noqa: E402
from freesail.ui.server import Driver, create_app  # noqa: E402
from freesail.world import crews as K  # noqa: E402
from freesail.world.lookout import quoted_words  # noqa: E402
from freesail.world.scenarios import load_scenario, make_scenario_world  # noqa: E402
from tests.test_director import seat_captain  # noqa: E402
from tests.test_sail_keys import SALT, _strings, _with_a_cutter, _word  # noqa: E402


def _leaks(w: Any, payload: Any, v: Any) -> list[tuple[str, str]]:
    words = [_word(v.id)] + ([_word(v.name)] if not sail_keys.name_known(w, v) else [])
    return [(p, s) for p, s in _strings(payload) if any(rx.search(s) for rx in words)]


class _Thinking:
    """A model that has the floor and has not answered yet: the sample stays open."""

    def reply(self, turns: Any) -> None:
        return None


def _the_cutter_with_her_lookout_seated(
    tmp_path: Any, model: Any = None
) -> tuple[Any, Any, Driver, Any]:
    w, v = _with_a_cutter(6.0)
    w.__dict__["sail_salt"] = SALT
    w.run(120)
    assert not sail_keys.name_known(w, v)
    _vessel, hull = K.station_world(w, "Renard")
    policy = SamplingPolicy.in_lockstep(600)
    h = Harness(hull, lookout(policy, world=hull), model or Fake([]), save=None)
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


def test_a_sample_open_on_another_hull_is_served_by_her_key_at_the_drivers_door(tmp_path):
    """The lead's nudge 300, must 3: the row of a sample open on another hull carries her id beside
    her name; the snapshot was served by key, and `/api/driver`'s answer was the driver's state
    as it is kept. Every answer of that door is scanned, and the row is there to be found."""
    from freesail.agents.harness import open_samples

    w, v, d, app = _the_cutter_with_her_lookout_seated(tmp_path, _Thinking())
    kept = open_samples(w)
    assert [r.get("vessel") for r in kept] == [v.id] and "Renard" in kept[0]["station"], kept
    key = sail_keys.key_of(w, v.id)
    with PageClient(app) as page:
        for body in ({"action": "speed", "value": 10}, {"action": "tick"}):
            r = page.post("/api/driver", json=body)
            assert r.status_code == 200, r.text
            answer = r.json()
            assert _leaks(w, answer, v) == [], (body, _leaks(w, answer, v)[:3])
            key = sail_keys.key_of(w, v.id)
            assert [o["vessel"] for o in answer["pace"]["open"]] == [key], answer["pace"]
            assert answer["pace"]["open"][0]["station"] == f"lookout of {key}"
        assert answer["pace"] == d.snapshot()["driver"]["pace"]


def test_the_pace_is_said_in_words_that_hold_no_vessels_id_or_name_not_had(tmp_path):
    """And `the pace`, asked at the order line: its text was the rows as they are kept. It says
    her station, by her name only where the deck has had it; so do the driver's own line and the
    line of a long hold, which go to the log and a console."""
    from freesail.ui import console

    w, v, d, app = _the_cutter_with_her_lookout_seated(tmp_path, _Thinking())
    with PageClient(app) as page:
        said = page.post("/api/order", json={"text": "the pace"}).json()
    words = "the lookout of another ship's since "
    assert said["kind"] == "query.reading" and words in said["text"], said["text"]
    lines = [said["text"], d.pace.words(d.compression)]
    d.pace.rate(10.0, now=0.0)
    d.pace.rate(10.0, now=console.PACE_HELD_SAID_S + 1.0)
    held = [e for e in w.log if e.kind == "driver.pace"]
    assert len(held) == 1 and "for the lookout of another ship for" in held[0].text
    lines.append(held[0].text)
    assert _leaks(w, [*lines, sail_keys.served(w, held[0].to_dict())], v) == [], lines
    assert "{" not in said["text"]
    # her name had, she is named
    w.lookout._sail_known[f"sail:{v.id}"] = "a cutter, the Renard"
    assert sail_keys.name_known(w, v)
    assert "the lookout of Renard's since " in d.pace.words(d.compression)


def test_the_drivers_door_offers_follow_only_where_it_is_taken(tmp_path):
    w, _v, d, app = _the_cutter_with_her_lookout_seated(tmp_path)
    with PageClient(app) as page:
        r = page.post("/api/driver", json={"action": "dance"})
        assert r.status_code == 400 and "follow" not in r.json()["detail"], r.text
        assert "ease_on_station on|off" in r.json()["detail"]
        d.follow_on = True
        assert "follow SHIP" in page.post("/api/driver", json={"action": "dance"}).json()["detail"]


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


def test_every_door_says_who_gives_the_order(monkeypatch):
    """The door reads an order as its giver gives it (`_as_the_giver`): the page's and the
    console's prompt pass the person seated at it, and a station's door the station's holder.
    The captain is below and may not order the chase; the officer on deck may, so that his is a
    guess at her name, and the captain's would be refused for the place."""
    w, v = _with_a_cutter(6.0)
    w.run(120)
    assert not sail_keys.name_known(w, v)
    assert w.submit("go below").kind != "order.rejected"
    w.run(60)
    line = f"chase the {v.name}"
    guess = f"Nothing in sight answers to {quoted_words(v.name)!r}"
    # (carried fault 175: the guess is the game's to answer now, by the seat's own road with
    # what the deck has not had passed over, where before the door refused it itself and never
    # asked the seat. This seat is a name and no more, so its road here answers as the game
    # answers a guess, and tells the test that the switch was on when it was asked.)
    from freesail.world.ships import not_had_now

    def as_the_game_would(text: str) -> Any:
        assert not_had_now() is not None and not_had_now().get(v.id) is False
        said = f"Order not carried out ({text!r}): {guess}"
        return w.record("routine", "order.rejected", said, actor="the master", data={"order": text})

    on_deck = SimpleNamespace(
        agent=SimpleNamespace(released=False),
        order_actor="the master",
        route=as_the_game_would,
        station=SimpleNamespace(name="master"),  # for who heard the line, asked of a logged one
    )
    d, out = Driver(w), StringIO()
    d.hold()
    monkeypatch.setattr(d, "emit_snapshot", lambda: None)  # the seat here is a name and no more
    console = Console(w, out=out)

    def at_the_console() -> str:
        before = len(out.getvalue())
        console.handle_line(line)
        return out.getvalue()[before:]

    at = {
        "the page": lambda: d.submit(line).text,
        "the console": at_the_console,
    }
    for seat, guessed in ((None, False), (on_deck, True)):
        w.player_seat = seat
        for where, order in at.items():
            said = order()
            assert (guess in said) == guessed, (where, guessed, said)
    w.player_seat = None
    givers: list[str] = []
    read = sail_keys.door_order
    monkeypatch.setattr(
        sail_keys, "door_order", lambda w, t, by="captain": (givers.append(by), read(w, t, by))[1]
    )
    seat_captain(w)
    T.call(w, CAPTAIN, "submit_order", {"text": line})
    assert givers == [f"the {CAPTAIN}"]


def test_the_door_musters_no_company_and_a_replay_without_it_sails_the_same_day():
    """The reading's should E: whether a ship had been given the player was asked of his person,
    and the asking mustered her company at the first order of the day, where the replay of the
    journal, which knows no door, mustered it later and drew it otherwise."""
    line, days = "take a sight for the longitude", []
    # a ship's name, asked first of the people aboard and of the stations
    say = ("say to Lark: heave to", "say to the Lark: heave to", "tell the master: chase the Lark")
    for at_a_door in (True, False):
        w = make_scenario_world(load_scenario("data/scenarios/naval-cruise.yaml"), seed=7)
        if at_a_door:
            for read in (
                "steer SW",
                "chase the Lark",
                "chase the sail",
                "make out the brig",
                *say,
                line,
            ):
                sail_keys.door_order(w, read)
            assert not w.people._built
            first = w.ship.extra["crew"].posts["first lieutenant"].name.split()[-1]
            assert w.people.answers_to(first) and w.people.answers_to(f"Mr {first}")
            assert not w.people.answers_to("Lark") and not w.people._built
        w.submit(line)
        w.run(600)
        days.append((w.log.digest(), round(w.navigation.master.skill, 9)))
    assert days[0] == days[1]
