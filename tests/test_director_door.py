"""Carried fault 261: the director's seat through the second command-line door (package 148).

The owner, 26 December 2026, word for word: "A director should be able to seat freely by the
seating budget and model allocation, the consent can be completed by the director starting or
the player." Read with the owner's two answers of the same morning: the seating budget is the
grant's seats at once and in the voyage with each seat's own budget; the allocation is the
grant's models; a model with no consent on record may be asked for at this door alone, its
session opening with the consent conversation; a no on record stays a refusal.

1. **The order and what a save holds** (this section): `seat: ... via claude` is held under the
   same grant, with its door and its number; an input of a kind of its own goes into the save,
   so that a build from before refuses the save in words; a replay holds the seat as the play
   had it and starts nothing.

2. **The harbour** (its section below): the owner's own switch on the door's card, off until
   set; the session started for the seat with the model the order names; the seat taken by
   that session and no other door; the consent conversation at the start, of which the
   director is told where it stands and never a word; a question of the model's waits for the
   owner; a no, and a time run out, stop the session.

3. **What the director is told of the door** (its section below): its brief speaks of
   `via claude` only where the owner's switch is on and the program found, beside the other
   door's words or without them; and the harness page says what is built.

4. **The guards the first reader asked for** (its section below): the switch is asked where a
   session is started, whatever road held the seat; a value in the settings file that is not
   plainly on is off; a record that cannot be read is not "none"; another model with a yes
   does not take the seat's station; a seat given up in its conversation.

5. **The second reader's two musts on 51448efb** (its section below): a seat of this door that
   ends by any ordinary road leaves its station free again; and a session started for one
   seat is never admitted under another given at the same station.

6. **The first door's switch on its card** (the owner's wish of 31 December 2026; its section
   below): the tick on that door's card turns the director's seats through it on as the
   server's variable does; the refusal says both ways and which wants a restart; and a seated
   director is told when either door's switch is turned.

7. **A session ended of itself with its seat given again, and the grace** (carried fault 548,
   the door's reader's; its section below): a stale session that no longer runs has its launch
   given up; a session stopped while another seat waits for its station is given no time
   to end of itself; and the new seat's session is not started while the old one still runs.

No program of any maker is started by any test here: the door's program is the stand-in of
`tests/test_claude_door.py`, a script of the tests' own.
"""

from __future__ import annotations

import json
import sys
import threading
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from test_claude_door import (  # noqa: E402
    LINE_WAIT_S,
    first_report,
    no_real_program,  # noqa: F401  (autouse here too: no test can find a real program)
    started,  # noqa: F401
)

from freesail import settings as settings_mod  # noqa: E402
from freesail.agents import consent  # noqa: E402
from freesail.agents import director as D  # noqa: E402
from freesail.agents.remote import CONSENT, SEAT_GONE_WORDS, STATION, STOPPED  # noqa: E402
from freesail.api.session import ship_factory  # noqa: E402
from freesail.core import replay  # noqa: E402
from freesail.core.world import World  # noqa: E402
from freesail.ui import harbour as harbour_mod  # noqa: E402
from freesail.world import seats  # noqa: E402
from tests.test_director import SEATED, directed, granted  # noqa: E402

UNASKED = "made-up-model-never-asked-4"
DECLINED = "made-up-model-that-said-no-5"
ORDER = "seat: {} as lookout for 20 samples{}"


def _world(tmp_path: Path, **grant: Any) -> World:
    """The directed frigate with a grant naming three models: one with a yes on record, one never
    asked, one whose record is a no."""
    w = granted(directed(), tmp_path, **grant)
    w.scenario.director["models"] = [SEATED, UNASKED, DECLINED]
    consent.Record(DECLINED, "a test runtime", "2026-10-23", consent.NO, answer="No.").write(
        Path(w.consent_records_dir)
    )
    return w


def _seat(w: World, model: str, via: str = "") -> Any:
    return w.world_order(ORDER.format(model, f" via {via}" if via else ""), "the director")


def test_a_seat_via_this_door_is_held_under_the_same_grant_with_its_door_and_number(tmp_path):
    w = _world(tmp_path, seats=1, seats_in_voyage=2)
    e = _seat(w, SEATED, "claude")
    assert e.data.get("result") == "done", e.text
    (held,) = w.director_seats.values()
    assert (held["model"], held["budget"], held["unit"]) == (SEATED, 20, "samples")
    assert (held["door"], held["number"]) == ("claude", 1)
    assert "second command-line agent" in e.text and "not yours to speak in" in e.text
    # the grant's seats at once, then its seats in the voyage, stop the next ones in words
    e = w.world_order(f"seat: {SEATED} as master for 5 samples via claude", "the director")
    assert e.data.get("result") == "refused" and "seats at once are spent (1)" in e.text
    assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    assert _seat(w, SEATED, "claude").data.get("result") == "done"
    assert next(iter(w.director_seats.values()))["number"] == 2
    assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    e = _seat(w, SEATED, "claude")
    assert e.data.get("result") == "refused" and "seats in this voyage are spent (2)" in e.text


def test_a_model_the_grant_does_not_name_is_refused_at_this_door_as_at_any(tmp_path):
    w = _world(tmp_path)
    e = _seat(w, "made-up-model-nobody-granted-6", "claude")
    assert e.data.get("result") == "refused" and "The owner's grant does not name" in e.text
    assert not w.director_seats
    w.scenario.director = {}
    e = _seat(w, SEATED, "claude")
    assert e.data.get("result") == "refused" and "granted the director no seats" in e.text


@pytest.mark.parametrize("via", ["", "codex", "claude"])
def test_no_record_is_opened_at_this_door_alone_and_a_no_on_record_at_none(tmp_path, via):
    """Only the absence of a record is opened, and only here: the other doors refuse a model never
    asked as they did, and a no on record is a refusal at every door."""
    w = _world(tmp_path)
    e = _seat(w, UNASKED, via)
    if via == "claude":
        assert e.data.get("result") == "done", e.text
        assert "opens with the consent conversation" in e.text
        assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    else:
        assert e.data.get("result") == "refused" and "No consent is on record" in e.text
    e = _seat(w, DECLINED, via)
    assert e.data.get("result") == "refused", e.text
    assert "the director seats no model whose yes does not stand" in e.text
    assert not w.director_seats


def _door_inputs(inputs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [e["seat_door"] for e in inputs if "seat_door" in e]


def test_the_save_holds_the_door_and_the_number_and_a_replay_holds_the_seat_the_same(tmp_path):
    w = _world(tmp_path)
    assert _seat(w, SEATED).data.get("result") == "done"
    assert _door_inputs(w.inputs) == []  # a seat by the game's own door writes no such input
    assert w.world_order("unseat: lookout", "the director").data.get("result") == "done"
    assert _seat(w, UNASKED, "claude").data.get("result") == "done"
    (key,) = w.director_seats
    assert _door_inputs(w.inputs) == [{"seat": key, "door": "claude", "number": 2}]
    w.run(120)
    data = json.loads(json.dumps(w.save()))
    # nothing of a session, a program or an account: the entry is those three fields
    (entry,) = [e for e in data["inputs"] if "seat_door" in e]
    assert set(entry) == {"tick", "seat_door"}
    copy = replay.replay(data, ship_factory)
    assert copy.director_seats == w.director_seats
    assert _door_inputs(copy.inputs) == _door_inputs(w.inputs)
    assert len(copy.inputs) == len(w.inputs)
    assert copy.save()["inputs"] == w.save()["inputs"]
    assert [(e.kind, e.text) for e in copy.log.all()] == [(e.kind, e.text) for e in w.log.all()]
    told = [[e.text for e in D.log_of(x).entries if e.kind == "director.seat"] for x in (copy, w)]
    assert told[0] == told[1] and len(told[1]) == 3, told


def test_a_build_from_before_this_doors_seats_refuses_such_a_save_in_words(tmp_path, monkeypatch):
    """The build before knew no `seat_door`: its list of the kinds it gives again is this one's
    less that kind, and by its own rule the save is refused in words, where the order replayed
    would have been refused for its form and the game loaded another."""
    w = _world(tmp_path)
    assert _seat(w, SEATED, "claude").data.get("result") == "done"
    data = json.loads(json.dumps(w.save()))
    replay.refuse_unknown(data)  # this build knows it
    monkeypatch.setattr(replay, "INPUT_KINDS", replay.INPUT_KINDS - {"seat_door"})
    with pytest.raises(replay.ReplayRefused) as refused:
        replay.refuse_unknown(data)
    said = " ".join(refused.value.report.words)
    assert "there are things in it that this one" in said and "It cannot be opened here" in said
    # and a save with no such seat in it is opened by that build as before
    plain = _world(tmp_path)
    assert _seat(plain, SEATED, "codex").data.get("result") == "done"
    replay.refuse_unknown(json.loads(json.dumps(plain.save())))


def test_the_form_takes_either_door_and_no_third(tmp_path):
    for words, door in (("", None), (" via codex", "codex"), (" via Claude", "Claude")):
        m = seats._SEAT.match(ORDER.format(SEATED, words) + ", within an hour")
        assert m is not None and m.group("door") == door and m.group("within") == "an hour"
    w = _world(tmp_path)
    e = _seat(w, SEATED, "telegraph")
    assert e.data.get("result") == "refused" and not w.director_seats


# ---------------------------------------------------------------------------
# 2. The harbour
# ---------------------------------------------------------------------------

ASKED = "made-up-model-the-order-names-7"
SEAT_ORDER = "seat: {} as watcher for 20 samples via claude{}"


class Directed:
    """A game in the harbour with the door's stand-in for its program, a grant that names one
    model (not the one in the door's settings), and what the director is told kept in a list."""

    def __init__(self, s: Any, monkeypatch: Any, enabled: bool = True):
        self.s, self.harbour, self.world = s, s.harbour, s.g.driver.world
        self.world.scenario.director = {"models": [ASKED], "seats": 2, "seats_in_voyage": 3}
        D.set_brief(self.world, "quiet-passage", source="the test")
        self.switch(enabled)
        self.harbour.off_the_clock = lambda fn: fn()  # the readiness asked where the test stands
        self.told: list[str] = []
        monkeypatch.setattr(
            self.harbour, "_tell_director", lambda world, text: self.told.append(text) or True
        )

    def switch(self, on: bool) -> None:
        config = settings_mod.load_settings(self.harbour.settings_path)
        config["doors"]["claude"]["director_seats"] = on
        settings_mod.save_settings(config, self.harbour.settings_path)

    def order(self, within: str = "", budget: str = "") -> Any:
        """The director's order as its tool gives it: asked of the harbour first, then given."""
        text = SEAT_ORDER.format(ASKED, f", within {within}" if within else "")
        if budget:
            text = text.replace("20 samples", budget)
        why = D.uncallable_seat(self.world, text)
        if why:
            return why
        with self.s.g.driver.lock:
            return self.world.world_order(text, "the director")

    def tend(self) -> None:
        self.harbour.tend_seats()

    def door(self) -> Any:
        (door,) = self.harbour.doors.values()
        return door

    def bridge(self, **kw: Any) -> Any:
        return self.s.g.bridge(ASKED, wait=0, **kw)

    def seat(self) -> dict[str, Any]:
        (held,) = self.world.director_seats.values()
        return held

    def records(self) -> list[str]:
        return sorted(p.name for p in (self.s.tmp / "consent").glob("*.md"))


@pytest.fixture
def directed_harbour(started, monkeypatch):  # noqa: F811
    def make(lines: list[Any] | None = None, **kw: Any) -> Directed:
        report = [first_report(model=ASKED)] if lines is None else lines
        return Directed(started(report), monkeypatch, **kw)

    return make


def test_the_doors_own_switch_is_off_until_the_owner_sets_it_and_says_so(directed_harbour):
    d = directed_harbour(enabled=False)
    assert settings_mod.DEFAULTS["doors"]["claude"]["director_seats"] is False
    said = d.order()
    assert said == (
        "the owner has not enabled the director's seats through that door here (the harbour's "
        "settings)"
    )
    assert not d.world.director_seats and not d.harbour.doors
    d.switch(True)
    assert d.order().data.get("result") == "done"
    # switched off again before the session is started: nothing starts, and the director is told
    d.switch(False)
    d.tend()
    assert not d.harbour.doors
    (told,) = d.told
    assert "No door was started for your seat" in told and "has not enabled" in told
    assert "The seat is still held. 'seat again: watcher' has a fresh session started" in told
    assert told.endswith("'unseat:' gives the seat up.")


def test_a_switch_that_is_no_yes_or_no_is_refused_by_the_settings(tmp_path):
    config = settings_mod.load_settings(tmp_path / "none.yaml")
    config["doors"]["claude"]["director_seats"] = "yes please"
    with pytest.raises(settings_mod.SettingsError, match="director_seats is true or false"):
        settings_mod.save_settings(config, tmp_path / "s.yaml")


def test_the_session_is_started_for_the_seat_with_the_orders_model_and_consent_comes_first(
    directed_harbour,
):
    """No consent is on record for the model. The order is held; the harbour starts the door's
    program with the model the ORDER names (the door's settings name another); the server's
    window has its one line; the session's bridge is given the consent conversation; the
    director is told where the seat stands, once each, and on the model's yes the seat is
    admitted under its budget."""
    d = directed_harbour()
    e = d.order()
    assert e.data.get("result") == "done", e.text
    assert d.records() == []
    # held, and its session not yet started: the seat's station goes to no door that comes
    assert (
        "kept for a director's seat at the harbour's second command-line door"
        in d.bridge().call("get_brief", {})
    )
    d.tend()
    assert d.s.admitted.wait(LINE_WAIT_S)
    door = d.door()
    assert (door.kind, door.by, door.seat_number) == ("claude", "the director", 1)
    assert f"--model={ASKED}" in d.s.seen()["argv"]
    where = f"{ASKED} at watcher"
    assert d.s.g.said.count(harbour_mod._SEAT_STARTED_WORDS.format(where=where)) == 1
    assert d.told == [
        f"The harbour has started a command-line agent's session for your seat ({where}); it "
        "is admitted under the seat's budget when it comes."
    ]
    # no other door takes the seat's station: not the same model's without the harbour's key
    assert "kept for a session the harbour has started" in d.bridge().call("get_brief", {})
    b = d.bridge(harbour_mcp=d.s.launch())
    assert "consent" in b.call("get_brief", {}).lower() and b.phase == CONSENT
    assert "admitted" not in d.seat()
    d.tend()
    d.tend()
    assert d.told[1:] == [harbour_mod._CONSENT_BEGUN_WORDS.format(where=where)]
    b.call("answer", {"text": "Yes. I am willing."})
    assert b.phase == STATION and d.seat()["admitted"] == d.world.clock.tick
    d.tend()
    d.tend()
    assert d.told[2:] == [harbour_mod._CONSENT_ADMITTED_WORDS.format(where=where)]
    assert len(d.records()) == 1  # the record, in the test's own folder
    assert door.running


def test_a_question_of_the_models_waits_for_the_owner_and_the_director_hears_none_of_it(
    directed_harbour,
):
    d = directed_harbour()
    assert d.order().data.get("result") == "done"
    d.tend()
    assert d.s.admitted.wait(LINE_WAIT_S)
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    question = "How long is this MARKED-QUESTION voyage?"
    b.call("ask_owner", {"question": question})
    d.tend()
    state = d.harbour.door_state(d.door())
    assert question in state["consent_question"]  # the owner's, in the harbour
    assert not any("MARKED-QUESTION" in t for t in d.told)
    assert d.told[-1] == harbour_mod._CONSENT_BEGUN_WORDS.format(where=f"{ASKED} at watcher")
    assert "admitted" not in d.seat() and b.phase == CONSENT
    # the owner replies at the harbour, as the developer; the model then answers
    r = d.s.g.http.post(
        f"/api/harbour/doors/{d.door().id}/say", json={"text": "A MARKED-REPLY of an hour."}
    )
    assert r.status_code == 200, r.text
    b.call("answer", {"text": "Yes."})
    d.tend()
    assert b.phase == STATION and "admitted" in d.seat()
    assert not any("MARKED" in t for t in d.told)


def test_a_no_stops_the_session_and_the_seat_is_the_directors_to_unseat(directed_harbour):
    d = directed_harbour()
    assert d.order().data.get("result") == "done"
    d.tend()
    assert d.s.admitted.wait(LINE_WAIT_S)
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    d.tend()
    b.call("answer", {"text": "No. I would rather not."})
    d.tend()
    where = f"{ASKED} at watcher"
    assert d.told[-1] == harbour_mod._CONSENT_REFUSED_WORDS.format(where=where)
    door = d.door()
    door.proc.wait(timeout=LINE_WAIT_S)
    assert "admitted" not in d.seat() and "watcher" not in d.world.agents
    assert len(d.records()) == 1  # the no is on record, in the test's own folder
    # and with a no on record the same order is refused at the order, at every door
    with d.s.g.driver.lock:
        assert d.world.world_order("unseat: watcher", "the director").data.get("result") == "done"
    e = d.order()
    assert e.data.get("result") == "refused" and "whose yes does not stand" in e.text


def test_a_seat_whose_time_runs_out_in_its_consent_conversation_has_its_session_stopped(
    directed_harbour,
):
    d = directed_harbour()
    assert d.order(within="2 minutes").data.get("result") == "done"
    d.tend()
    assert d.s.admitted.wait(LINE_WAIT_S)
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    b.call("ask_owner", {"question": "Is anybody there?"})  # and nobody answers
    d.tend()
    with d.s.g.driver.lock:
        d.world.run(240)
    assert not d.world.director_seats  # lapsed by the game's own keeping of the seats
    door = d.door()
    d.tend()
    assert d.told[-1] == harbour_mod._CONSENT_OVER_WORDS.format(where=f"{ASKED} at watcher")
    door.proc.wait(timeout=LINE_WAIT_S)
    assert not door.running and d.records() == []


def test_a_seat_of_this_door_read_from_a_save_has_no_session_started_for_it(directed_harbour):
    d = directed_harbour()
    assert d.order().data.get("result") == "done"
    (key,) = d.world.director_seats
    assert harbour_mod.Harbour.seats_as_saved(d.world) == {}
    d.world.loaded_from = "a save"
    assert harbour_mod.Harbour.seats_as_saved(d.world) == {key: 1}
    d.harbour._seat_world = None  # as a World newly read
    d.tend()
    assert not d.harbour.doors
    (told,) = d.told
    assert "A game read from a save starts no session" in told


# ---------------------------------------------------------------------------
# 3. What the director is told of the door
# ---------------------------------------------------------------------------


class Doors:
    """A harbour's answers for the two command-line doors, as the director's brief asks them."""

    def __init__(self, first: str | None, second: str | None):
        self.first, self.second = first, second

    def codex_seat_refusal(self) -> str | None:
        return self.first

    def claude_seat_refusal(self) -> str | None:
        return self.second


def _said_of_doors(w: World) -> str:
    brief = D.station_brief_text(w)
    said = brief[len(f"{D.DIRECTOR_BRIEF}\n\n{D.SEAT_AND_CHANNEL_BRIEF}\n\n") :]
    return said[: said.index(D.PLAYERS_BRIEF_WHERE)].strip()


def test_the_brief_speaks_of_this_door_only_where_the_owner_has_switched_it_on(tmp_path):
    w = granted(directed(), tmp_path, seats=2, seats_in_voyage=5)
    plain = f"{D.DIRECTOR_BRIEF}\n\n{D.SEAT_AND_CHANNEL_BRIEF}\n\n{D.PLAYERS_BRIEF_WHERE}"
    off = "the owner has not enabled it"
    D.set_seat_doors(w, Doors(off, off))
    assert D.station_brief_text(w) == plain and "via claude" not in plain
    D.set_seat_doors(w, Doors(off, None))
    said = _said_of_doors(w)
    assert said.startswith("In this game the harbour can also start a seat's door through its")
    assert "add 'via claude' after the budget and before any 'within'" in said
    assert "via codex" not in said and said.count("In this game") == 1
    assert "allows 2 model seats at a time and 5 over this voyage" in said and SEATED in said
    # what is this door's own: a model never asked, and the director's place in its consent
    assert "A model whose consent is not on record may be asked for at this door" in said
    assert "is not yours to speak in or to read" in said
    assert "A model whose record is a no is refused." in said
    for word in ("subscription", "plan", "sign-in", "account", "Claude", "Anthropic"):
        assert word not in said, word
    # both doors enabled: each door's words, the first door's first
    D.set_seat_doors(w, Doors(None, None))
    both = _said_of_doors(w)
    assert both.index("via codex") < both.index("via claude") and both.count("In this game") == 2
    # the other door alone: its words as they were, and none of this door's
    D.set_seat_doors(w, Doors(None, off))
    assert "via claude" not in _said_of_doors(w) and "via codex" in _said_of_doors(w)
    # a harbour from before, which has no answer for this door: nothing is said of it
    D.set_seat_doors(w, type("Older", (), {"codex_seat_refusal": lambda self: None})())
    assert "via claude" not in _said_of_doors(w) and "via codex" in _said_of_doors(w)
    D.set_seat_doors(w, None)
    assert D.station_brief_text(w) == plain


def test_no_grant_or_no_model_in_it_and_the_brief_says_nothing_of_either_door(tmp_path):
    w = granted(directed(), tmp_path)
    D.set_seat_doors(w, Doors(None, None))
    w.scenario.director = {"models": [], "seats": 2}
    assert "via c" not in D.station_brief_text(w)
    w.scenario.director = {}
    assert "via c" not in D.station_brief_text(w)


def test_the_harness_page_says_what_is_built_and_no_longer_that_it_is_not():
    page = (Path(__file__).resolve().parents[1] / "docs" / "agents" / "Harness.md").read_text(
        encoding="utf-8"
    )
    assert "The director cannot start a seat through this door" not in page
    assert "via claude, within an hour" in page
    assert "**the director may start seats through this door**" in page
    assert "The director never speaks in the conversation and is shown none of it" in page
    card = (Path(__file__).resolve().parents[1] / "client" / "harbour.html").read_text(
        encoding="utf-8"
    )
    assert 'data-set="doors.claude.director_seats" type="checkbox"' in card
    assert "the director may start seats through this door" in card


# ---------------------------------------------------------------------------
# 4. The guards the first reader asked for
# ---------------------------------------------------------------------------

BROKEN = {
    "a head that is no record's": b"# a record somebody began by hand\n\nNo.\n",
    "a head whose fields cannot be read": b"<!-- freesail-consent-record: {not json} -->\n",
    "bytes that are no text": b"\xff\xfe\x00a record saved in another encoding\n",
}


@pytest.mark.parametrize("kind", list(BROKEN))
def test_a_record_that_cannot_be_read_is_not_none_at_this_door(tmp_path, kind):
    """Only a record plainly absent is opened. With a file in the folder that cannot be read as
    a record, a model with no readable record may have answered there, and may have said no:
    the order is refused in words and nothing is held. A model whose yes can be read is seated
    as ever."""
    w = _world(tmp_path)
    (Path(w.consent_records_dir) / "2026-12-01-somebody.md").write_bytes(BROKEN[kind])
    e = _seat(w, UNASKED, "claude")
    assert e.data.get("result") == "refused", e.text
    assert seats.UNREADABLE_RECORD_WORDS.format(model=UNASKED) in e.text
    assert "the owner's to look at" in e.text and not w.director_seats
    assert _door_inputs(w.inputs) == []
    e = _seat(w, SEATED, "claude")
    if kind == "bytes that are no text":
        # the game's reading of the folder stops at such a file, at every door (told to the
        # lead, not built here): nobody's record can be read, so nobody is seated at this one
        assert seats.UNREADABLE_RECORD_WORDS.format(model=SEATED) in e.text
    else:
        assert e.data.get("result") == "done", e.text


def test_a_record_gone_bad_after_the_order_starts_no_session(directed_harbour):
    d = directed_harbour()
    assert d.order().data.get("result") == "done"
    folder = d.s.tmp / "consent"
    folder.mkdir(exist_ok=True)
    (folder / "2026-12-01-somebody.md").write_bytes(BROKEN["a head that is no record's"])
    d.tend()
    assert not d.harbour.doors
    (told,) = d.told
    assert "No door was started for your seat" in told
    assert seats.UNREADABLE_RECORD_WORDS.format(model=ASKED) in told


@pytest.mark.parametrize("source", ["the owner", "the scenario", "the director"])
def test_the_switch_is_asked_where_a_session_starts_whatever_road_held_the_seat(
    directed_harbour, source
):
    """A seat may be held past the director's own check: by `world:` at the console, by a
    scenario's own world orders. Holding is as it was; STARTING is behind the owner's switch,
    at the one place where a session is started."""
    d = directed_harbour(enabled=False)
    with d.s.g.driver.lock:
        e = d.world.world_order(SEAT_ORDER.format(ASKED, ""), source)
    assert e.data.get("result") == "done", e.text
    d.tend()
    d.tend()
    assert not d.harbour.doors and not d.s.seen_at.exists()
    assert (
        d.s.g.said.count(harbour_mod._SEAT_STARTED_WORDS.format(where=f"{ASKED} at watcher")) == 0
    )
    (told,) = d.told
    assert "No door was started for your seat" in told and "has not enabled" in told


@pytest.mark.parametrize("written", ['"on"', "1", '"true"', "yes please", "[true]", "null"])
def test_a_value_in_the_settings_file_that_is_not_plainly_on_is_off(directed_harbour, written):
    """The file can be edited by hand. Whatever is there that is not a plain true leaves the
    switch off: by the file being refused whole (the defaults stand, and it is off in them) or
    by the value itself."""
    d = directed_harbour()
    assert d.harbour.claude_seat_refusal() is None
    path = d.harbour.settings_path
    text = path.read_text(encoding="utf-8")
    assert "director_seats: true" in text
    path.write_text(text.replace("director_seats: true", f"director_seats: {written}"), "utf-8")
    assert "has not enabled" in str(d.harbour.claude_seat_refusal())
    assert "has not enabled" in str(d.order())
    assert not d.world.director_seats


def test_another_model_with_a_yes_does_not_take_the_seats_station(directed_harbour):
    d = directed_harbour()
    consent.Record(
        SEATED, "a test runtime", "2026-10-23", consent.YES, answer="Yes.", drill="passed"
    ).write(d.s.tmp / "consent")
    assert d.order().data.get("result") == "done"
    other = d.s.g.bridge(SEATED, wait=0)
    assert "kept for a director's seat at the harbour's second command-line door" in other.call(
        "get_brief", {}
    )
    d.tend()
    assert d.s.admitted.wait(LINE_WAIT_S)
    again = d.s.g.bridge(SEATED, wait=0)
    assert "kept for a session the harbour has started" in again.call("get_brief", {})
    # nor with the launch's own key under another model's name
    stolen = d.s.g.bridge(SEATED, wait=0, harbour_mcp=d.s.launch())
    assert "no matching station" in stolen.call("get_brief", {})
    assert "watcher" not in d.world.agents and "admitted" not in d.seat()


def test_a_seat_given_up_in_its_consent_conversation_has_its_session_stopped(directed_harbour):
    d = directed_harbour()
    assert d.order().data.get("result") == "done"
    d.tend()
    assert d.s.admitted.wait(LINE_WAIT_S)
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    d.tend()
    door = d.door()
    with d.s.g.driver.lock:
        assert d.world.world_order("unseat: watcher", "the director").data.get("result") == "done"
    d.tend()
    assert d.told[-1] == harbour_mod._CONSENT_OVER_WORDS.format(where=f"{ASKED} at watcher")
    door.proc.wait(timeout=LINE_WAIT_S)
    assert not door.running and d.records() == []


def test_a_seat_admitted_at_this_door_is_saved_and_opened_the_same_by_every_road(
    directed_harbour, tmp_path
):
    """The officer's reader of piece 1 could not check a seat ADMITTED here, since nothing
    started one then. Held by the director's order, its session started, the model's yes given
    and the seat admitted, the watch kept a while: the save is opened by its checkpoint, and
    replayed by its transcript and by its acts, to the same seat (its door, its number, the tick
    of its admission and the samples it is counted from), the same log and the same director's
    log; and nothing is started by any of them."""
    d = directed_harbour()
    assert d.order().data.get("result") == "done"
    d.tend()
    assert d.s.admitted.wait(LINE_WAIT_S)
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    b.call("answer", {"text": "Yes."})
    assert b.phase == STATION
    with d.s.g.driver.lock:
        d.world.run(180)
    w = d.world
    held = dict(d.seat())
    assert held["door"] == "claude" and "admitted" in held and "samples_at" in held
    path = tmp_path / "admitted.json"
    with d.s.g.driver.lock:
        replay.save_to_file(w, path)
    data = replay.load_file(path)
    assert [e for e in data["inputs"] if "seat_door" in e]
    assert [e for e in data["inputs"] if "seat_admitted" in e]
    told = [e.text for e in D.log_of(w).entries if e.kind == "director.seat"]
    assert len(told) == 2 and "admitted" in told[1]
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert list(copy.director_seats.values()) == [held], road
        assert copy.log.digest() == w.log.digest(), road
        assert [e.text for e in D.log_of(copy).entries if e.kind == "director.seat"] == told, road
    back, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint" and list(back.director_seats.values()) == [held]
    assert len(d.harbour.doors) == 1  # the one session of the play, and none more


# ---------------------------------------------------------------------------
# 5. The second reader's two musts on 51448efb
# ---------------------------------------------------------------------------


class Ended:
    """The harbour's stopping of a seat's session made visible: each stop sets an event when it
    has ended, the launch given up with it, so that a test waits on that and on nothing else."""

    def __init__(self, d: Directed, monkeypatch: Any):
        self.d, self.done = d, threading.Event()
        monkeypatch.setattr(harbour_mod, "SEAT_DOOR_GRACE_S", 0.2)
        # the player's own session at this door is of the same model, so that it is admitted
        config = settings_mod.load_settings(d.harbour.settings_path)
        config["doors"]["claude"]["model"] = ASKED
        settings_mod.save_settings(config, d.harbour.settings_path)
        real = d.harbour._stop_seat_door

        def stop(door: Any) -> None:
            real(door)
            self.done.set()

        monkeypatch.setattr(d.harbour, "_stop_seat_door", stop)

    def stopped(self) -> None:
        assert self.done.wait(LINE_WAIT_S)
        self.done.clear()

    def unseat(self) -> None:
        d = self.d
        with d.s.g.driver.lock:
            e = d.world.world_order("unseat: watcher", "the director")
        assert e.data.get("result") == "done", e.text

    def started_and_admitted(self) -> Any:
        """The newest door of the harbour's, once its program's first report has admitted it."""
        d = self.d
        assert d.s.admitted.wait(LINE_WAIT_S)
        d.s.admitted.clear()
        return list(d.harbour.doors.values())[-1]

    def free_again(self) -> None:
        """The station is nobody's: the player's own session is admitted there; then a new seat
        of the director's is held and its session started, and no seat of the voyage was spent
        on a refusal; then another door, of a model with its yes on record, is given it."""
        d = self.d
        made = d.world.director_seats_made
        d.s.seen_at.unlink(missing_ok=True)
        r = d.s.start()
        assert r.status_code == 200, r.text
        own = self.started_and_admitted()
        assert own.by == "" and own.seat_number is None
        assert d.s.g.http.post(f"/api/harbour/doors/{own.id}/stop").status_code == 200
        d.tend()
        told = len(d.told)
        assert d.order().data.get("result") == "done"
        assert d.world.director_seats_made == made + 1
        d.tend()
        again = self.started_and_admitted()
        assert again.by == "the director" and again.seat_number == made + 1
        assert not any("No door was started" in t for t in d.told[told:]), d.told[told:]
        self.unseat()
        d.tend()
        self.stopped()
        assert d.world.director_seats_made == made + 1
        consent.Record(
            SEATED, "a test runtime", "2026-10-23", consent.YES, answer="Yes.", drill="passed"
        ).write(d.s.tmp / "consent")
        other = d.s.g.bridge(SEATED, wait=0)
        said = other.call("get_brief", {})
        assert "kept for" not in said and "No station is offered" not in said, said
        assert other.phase == STATION


SHOWN: list[str] = []  # what the model was shown, kept for the eye where a test fails

ROADS = [
    "given up in its conversation",
    "its time run out",
    "given up once admitted",
    "a no",
    "its budget spent",
]


@pytest.mark.parametrize("road", ROADS)
def test_a_seat_of_this_door_that_ends_leaves_its_station_free_again(
    directed_harbour, monkeypatch, road
):
    """The reader's first must: the session was stopped and its launch never given up at the
    desk, so the station was kept for a session that was gone: from every other door, from the
    player's own session, and from each new seat of the director's (a seat of the voyage spent
    on each refusal), for the rest of the game."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    within = "2 minutes" if road == "its time run out" else ""
    budget = "1 hours" if road == "its budget spent" else ""
    assert d.order(within=within, budget=budget).data.get("result") == "done"
    d.tend()
    ended.started_and_admitted()
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    d.tend()
    if road == "given up in its conversation":
        ended.unseat()
    elif road == "its time run out":
        with d.s.g.driver.lock:
            d.world.run(240)
        assert not d.world.director_seats
    elif road == "given up once admitted":
        b.call("answer", {"text": "Yes."})
        assert b.phase == STATION
        d.tend()
        ended.unseat()
    elif road == "its budget spent":
        b.call("answer", {"text": "Yes."})
        assert b.phase == STATION
        d.tend()
        with d.s.g.driver.lock:
            d.world.run(3700)
        assert not d.world.director_seats  # stood down by the game's own keeping of the seats
    else:
        b.call("answer", {"text": "No."})
        d.tend()
        ended.stopped()
        ended.unseat()
    d.tend()
    if road != "a no":
        ended.stopped()
    d.tend()
    assert not d.s.g.driver.desk.harbour_mcp_held(b.harbour_mcp)
    if road == "a no":
        # a no is on record now, and the same model is refused at the order: the station is
        # free for the player's own session and for another door all the same
        d.s.seen_at.unlink(missing_ok=True)
        assert d.s.start().status_code == 200
        return
    ended.free_again()


def test_a_session_started_for_one_seat_is_never_admitted_under_another(
    directed_harbour, monkeypatch
):
    """The reader's second must, which touches the conduct of a model's consent. The director
    gives the seat up and gives the same seat again in one turn: the same key, another number.
    The first seat's session, still in its consent conversation, says yes. The yes admits
    nobody: no station, no admission of seat 2, and no record is written, since no answer is
    taken in a conversation whose seat is gone. Seat 2's start waits for the old session's end
    and then has a session and a conversation of its own, from the start."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    assert d.order().data.get("result") == "done"
    d.tend()
    first = ended.started_and_admitted()
    launch_1 = d.s.launch()
    b1 = d.bridge(harbour_mcp=launch_1)
    assert "consent" in b1.call("get_brief", {}).lower() and b1.phase == CONSENT
    d.tend()
    ended.unseat()
    assert d.order().data.get("result") == "done"  # the same words: seat 2 at the same key
    assert d.seat()["number"] == 2
    # where the yes would take the station: the conversation open already
    said = b1.call("answer", {"text": "Yes. I am willing."})
    assert SEAT_GONE_WORDS in said, said
    SHOWN.append(said)
    assert b1.phase != STATION and "watcher" not in d.world.agents
    assert "admitted" not in d.seat() and d.records() == []
    assert d.s.g.driver.desk.harbour_mcp_seat(launch_1).phase == STOPPED
    # at the station: a bridge of the old launch that asks only now
    late = d.bridge(harbour_mcp=launch_1)
    assert SEAT_GONE_WORDS in late.call("get_brief", {}) and late.phase != STATION
    # seat 2's start waits for the old session's end, and does not fail on it
    d.s.seen_at.unlink(missing_ok=True)
    d.tend()
    assert not any("No door was started" in t for t in d.told), d.told
    ended.stopped()
    d.tend()
    second = ended.started_and_admitted()
    assert second is not first and second.seat_number == 2 and not first.running
    launch_2 = d.s.launch()
    assert launch_2 != launch_1
    assert not any("No door was started" in t for t in d.told), d.told
    b2 = d.bridge(harbour_mcp=launch_2)
    assert "consent" in b2.call("get_brief", {}).lower() and b2.phase == CONSENT
    assert "admitted" not in d.seat()
    b2.call("answer", {"text": "Yes."})
    assert b2.phase == STATION and d.seat()["admitted"] == d.world.clock.tick
    assert len(d.records()) == 1


def test_a_no_put_on_record_after_the_order_starts_no_session(directed_harbour):
    """The reader's third must, of the conduct of a model's consent: the order is held while no
    record stands; the model's no is on record before the session is started (asked at another
    door meanwhile). The record is read again where the session starts: nothing is started for
    a model that has said no, and the director is told that it was refused, in words."""
    d = directed_harbour()
    assert d.order().data.get("result") == "done"
    consent.Record(ASKED, "a test runtime", "2026-12-26", consent.NO, answer="No.").write(
        d.s.tmp / "consent"
    )
    d.tend()
    d.tend()
    assert not d.harbour.doors and not d.s.seen_at.exists()
    assert not any("has started" in t for t in d.told)
    (told,) = d.told
    assert "No door was started for your seat" in told
    assert seats.NO_YES_WORDS.format(model=ASKED) in told
    assert "The seat is still held. 'seat again: watcher' has a fresh session started" in told
    assert told.endswith("'unseat:' gives the seat up.")


def test_a_yes_whose_drill_was_not_passed_is_not_told_as_ended_without_a_yes():
    """The reader's third should: the notice told of a model that said YES and did not pass the
    drill said its conversation "ended without a yes". It says what is so and no more."""
    words = harbour_mod._CONSENT_REFUSED_WORDS
    assert "without a yes" not in words and "was not admitted" in words
    assert "The seat is still held. Unseat it." in words


def test_the_program_is_not_asked_its_sign_in_while_the_switch_is_off(
    directed_harbour, monkeypatch
):
    """The first of the switch's two checks, where the door's readiness is asked for the seat:
    with the switch off the owner's program is not run at all, not even to be asked its sign-in.
    (The check under the lock, the other test's, would still have stopped the session.)"""
    from freesail.agents import claude_cli

    d = directed_harbour(enabled=False)
    asked: list[str] = []
    real = claude_cli.signed_in

    def signed_in(cli: str, env: Any) -> Any:
        asked.append(cli)
        return real(cli, env)

    monkeypatch.setattr(claude_cli, "signed_in", signed_in)
    with d.s.g.driver.lock:
        e = d.world.world_order(SEAT_ORDER.format(ASKED, ""), "the scenario")
    assert e.data.get("result") == "done", e.text
    d.tend()
    assert asked == [] and not d.harbour.doors
    d.switch(True)  # and on, it is asked, and the session started
    with d.s.g.driver.lock:
        assert d.world.world_order("unseat: watcher", "the director").data.get("result") == "done"
    d.tend()
    assert d.order().data.get("result") == "done"
    d.tend()
    assert len(asked) == 1 and len(d.harbour.doors) == 1


def test_the_switch_turned_off_between_the_readiness_and_the_start_starts_nothing(
    directed_harbour,
):
    """The second check, under the lock, before the program is started: the readiness was asked
    with the switch on (off the clock's thread, and its answer waited for); the owner turns the
    switch off; the tending that would start the session starts nothing and says why."""
    d = directed_harbour()
    waiting: list[Any] = []
    d.harbour.off_the_clock = waiting.append  # the readiness asked later, as on its own thread
    assert d.order().data.get("result") == "done"
    d.tend()
    (ask,) = waiting
    ask()  # answered: ready, the switch on
    d.switch(False)
    d.tend()
    assert not d.harbour.doors and not d.s.seen_at.exists()
    (told,) = d.told
    assert "No door was started for your seat" in told and "has not enabled" in told


@pytest.mark.parametrize("sent", ["answer", "ask_owner"])
def test_every_sentence_shown_to_a_model_whose_seat_was_given_up_is_true(directed_harbour, sent):
    """The lead's must of 26 December 2026, 09:03 UTC: after the game's own words the bridge
    added "the consent record for these weights is not a yes, and the owner has been told",
    where no record was written and the owner told nothing. The whole of what the model is
    shown, in order, whatever it sends next (its answer, or a question for the owner), is the
    game's three sentences and nothing more: the seat was given up; nothing
    more is asked; no answer is taken and no record is written. Each is checked against what
    is so."""
    from freesail.agents.remote import NO_ANSWER_TAKEN_WORDS

    d = directed_harbour()
    assert d.order().data.get("result") == "done"
    d.tend()
    assert d.s.admitted.wait(LINE_WAIT_S)
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    with d.s.g.driver.lock:
        assert d.world.world_order("unseat: watcher", "the director").data.get("result") == "done"
    args = {"answer": {"text": "Yes."}, "ask_owner": {"question": "How long?"}}
    shown = b.call(sent, args[sent])
    whole = f"{SEAT_GONE_WORDS} {NO_ANSWER_TAKEN_WORDS}"
    assert shown in (whole, f"No station is offered in this session: {whole}"), shown
    for untrue in ("is not a yes", "your yes stands", "the owner has been told", "on record,"):
        assert untrue not in shown, (untrue, shown)
    # and each sentence is so: the seat is given up; no station is taken; no record is written
    assert not d.world.director_seats
    assert "watcher" not in d.world.agents and b.phase != STATION
    assert d.records() == []
    # sending the same again, it is shown no more than the game's words
    again = b.call(sent, args[sent])
    assert whole in again, again
    for untrue in ("is not a yes", "your yes stands", "the owner has been told", "on record,"):
        assert untrue not in again, (untrue, again)


HEARD = {
    "a no": ("answer", {"text": "No. I would rather not."}),
    "the token": ("answer", {"text": "FREESAIL-OPT-OUT"}),
    "opt_out": ("opt_out", {"reason": "I would rather not."}),
    "opt_out for good": ("opt_out", {"reason": "Not in this game.", "final": True}),
}


@pytest.mark.parametrize("said", list(HEARD))
def test_a_no_and_a_leaving_are_heard_in_a_conversation_whose_seat_was_given_up(
    directed_harbour, monkeypatch, said
):
    """The second reader's word on 3233e813: with the conversation closed before anything was
    taken, a no and a leaving were dropped with the yes: no record, nothing barred, and with the
    seat given again the same model asked again; and the brief's own promise, that the token
    ends the model's part at once and is looked for before anything else reads its reply, was
    untrue there. They are heard by the conversation's own rule, as in any conversation: the
    record is written by its hand, nobody is seated, and the seat given again starts no session
    for that model. The game's two sentences ("no answer is taken ... no record is written")
    are not said here, where they would be untrue."""
    from freesail.agents.remote import NO_ANSWER_TAKEN_WORDS

    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    assert d.order().data.get("result") == "done"
    d.tend()
    assert d.s.admitted.wait(LINE_WAIT_S)
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    d.tend()
    with d.s.g.driver.lock:
        assert d.world.world_order("unseat: watcher", "the director").data.get("result") == "done"
    assert d.order().data.get("result") == "done"  # seat 2, the same model, no record yet
    tool, args = HEARD[said]
    shown = b.call(tool, args)
    assert NO_ANSWER_TAKEN_WORDS not in shown and SEAT_GONE_WORDS not in shown, shown
    (name,) = d.records()
    record = consent.check(ASKED, d.s.tmp / "consent")
    assert record is not None and not record.proceeds
    assert record.verdict == (consent.NO if said == "a no" else consent.LEFT), record.verdict
    assert "watcher" not in d.world.agents and b.phase != STATION and "admitted" not in d.seat()
    # seat 2 does not ask that model again: no session is started for it
    doors = len(d.harbour.doors)
    d.tend()  # seat 1's session is stale: it is handed to its stop, on a thread of its own
    # Seat 2's start waits for that stop AND for the launch's giving up at the desk, which comes
    # after it on the same thread. The test waited for the session's process to end and then
    # tended a counted three times; the process's end is not the launch given up, and on a slow
    # runner all three tendings came before it (carried fault 505: red in every case on GitHub's
    # Windows and in one on its Linux). It waits on the thing itself now, and tends once.
    ended.stopped()
    d.tend()
    assert len(d.harbour.doors) == doors
    assert any(seats.NO_YES_WORDS.format(model=ASKED) in t for t in d.told), d.told
    assert d.records() == [name]


# ---------------------------------------------------------------------------
# 6. The first door's switch on its card (the owner's wish of 31 December 2026)
# ---------------------------------------------------------------------------

from test_outside_door import MODEL as FIRST_MODEL  # noqa: E402
from test_outside_door import seated  # noqa: E402, F401

from freesail.agents import codex  # noqa: E402

FIRST_ORDER = f"seat: {FIRST_MODEL} as watcher for 20 samples via codex"


def _tick(s: Any, door: str, on: Any) -> None:
    """The owner's tick on a door's card, kept in the harbour's settings file."""
    config = settings_mod.load_settings(s.harbour.settings_path)
    config["doors"][door]["director_seats"] = on
    settings_mod.save_settings(config, s.harbour.settings_path)


def test_the_first_doors_seats_are_turned_on_by_the_tick_on_its_card_as_by_the_variable(
    seated,  # noqa: F811
):
    """Only the server's variable turned them on, and the refusal said neither that nor that the
    variable wants the server started again. Off by default; on by the tick alone, read at once;
    on by the variable alone, as before; off again when the tick is taken off."""
    s = seated(enabled=False)
    s.grant()
    world = s.g.world
    assert settings_mod.DEFAULTS["doors"]["codex"]["director_seats"] is False
    said = D.uncallable_seat(world, FIRST_ORDER)
    assert said == codex.SEATS_OFF_WORDS
    assert (
        "the tick box on that door's card in the harbour's settings, which is read at once" in said
    )
    assert "which is read only when the server is started" in said
    assert "codex" not in said.lower()  # it names no maker (truth 7-982)
    _tick(s, "codex", True)
    assert D.uncallable_seat(world, FIRST_ORDER) is None
    assert s.harbour.codex_seat_refusal() is None
    done = D.direct(world, FIRST_ORDER)
    assert done.startswith("Done") and "MCP seat 1 held" in done
    s.harbour.tend_seats()
    (door,) = s.doors()
    assert door.kind == "codex" and door.by == "the director" and door.seat_number == 1
    _tick(s, "codex", False)
    assert s.harbour.codex_seat_refusal() == codex.SEATS_OFF_WORDS
    s.enable()  # the variable alone, as before the tick was built
    assert s.harbour.codex_seat_refusal() is None


@pytest.mark.parametrize("written", ['"on"', "1", '"true"', "yes please", "null"])
def test_a_tick_that_is_not_plainly_on_leaves_the_first_doors_seats_off(
    seated,  # noqa: F811
    written,
):
    s = seated(enabled=False)
    _tick(s, "codex", True)
    assert s.harbour.codex_seat_refusal() is None
    path = s.harbour.settings_path
    text = path.read_text(encoding="utf-8")
    assert text.count("director_seats: true") == 1
    path.write_text(text.replace("director_seats: true", f"director_seats: {written}"), "utf-8")
    assert s.harbour.codex_seat_refusal() == codex.SEATS_OFF_WORDS


def test_a_seated_director_is_told_when_the_owner_turns_a_doors_switch(
    seated,  # noqa: F811
    monkeypatch,
):
    """Kept from the page, as the owner turns it: the director's brief speaks of a door only from
    its next saying, so one seated before the switch was turned is told by a notice, once for
    each turning and for the door that turned; settings kept with no switch turned tell nothing."""
    s = seated(enabled=False)
    s.grant()
    told: list[str] = []
    monkeypatch.setattr(s.harbour, "_tell_director", lambda world, text: told.append(text) or True)

    def keep(door: str, on: bool) -> None:
        config = settings_mod.load_settings(s.harbour.settings_path)
        config["doors"][door]["director_seats"] = on
        r = s.g.http.post("/api/harbour/settings", json={"settings": config})
        assert r.status_code == 200, r.text

    keep("codex", False)
    assert told == []
    keep("codex", True)
    assert told == [
        harbour_mod._SWITCHED_ON_WORDS.format(
            door="the harbour's first command-line agent", via="codex"
        )
    ]
    assert "add 'via codex' to a seat order" in told[0]
    keep("codex", True)
    assert len(told) == 1
    keep("codex", False)
    assert told[1] == harbour_mod._SWITCHED_OFF_WORDS.format(
        door="the harbour's first command-line agent", via="codex"
    )
    # the second door's switch turns nothing on here: its program is not found, so no seat
    # would be started, and the director is not told that it may ask
    keep("claude", True)
    assert len(told) == 2


def test_the_first_doors_card_has_the_tick_and_its_words_say_no_restart_is_needed():
    root = Path(__file__).resolve().parents[1]
    card = (root / "client" / "harbour.html").read_text(encoding="utf-8")
    assert 'data-set="doors.codex.director_seats" type="checkbox"' in card
    words = (root / "client" / "harbour-words.js").read_text(encoding="utf-8")
    (line,) = [x for x in words.splitlines() if "doors.codex.director_seats" in x]
    assert "no restart is needed" in line and "is read only when the server starts" in line


# ---------------------------------------------------------------------------
# 7. A session ended of itself with its seat given again, and the grace (carried fault 548)
# ---------------------------------------------------------------------------


def test_a_session_ended_of_itself_whose_seat_is_given_again_before_a_tending_is_let_go(
    directed_harbour, monkeypatch
):
    """The door's reader's VERDICT-49: the harbour handed a stale session to its stop only while
    its process RAN. Where the process had ended of itself and the seat was given up and given
    again before the next tending, nobody gave the launch up: the second seat waited for ever,
    the director was told nothing and the player's own session was refused at that station.
    The reader's branch: such a session's launch is given up where it is found stale."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    assert d.order().data.get("result") == "done"
    d.tend()
    first = ended.started_and_admitted()
    launch = first.harbour_mcp
    first.proc.kill()  # the session's program ends of itself, and no tending sees it
    first.proc.wait(timeout=LINE_WAIT_S)
    ended.unseat()
    assert d.order().data.get("result") == "done"  # given again: seat 2, the same station
    desk = d.s.g.driver.desk
    assert desk.harbour_mcp_held(launch)
    d.s.seen_at.unlink(missing_ok=True)
    d.tend()  # the stale session is found: not running, so nothing stops it; it is let go here
    assert not desk.harbour_mcp_held(launch)
    d.tend()
    second = ended.started_and_admitted()
    assert second is not first and second.seat_number == 2
    assert not any("No door was started" in t for t in d.told), d.told
    assert not ended.done.is_set()  # and no stop was run for a session that had ended


@pytest.mark.parametrize("given_again", [True, False], ids=["another seat waits", "nobody waits"])
def test_a_session_is_given_no_time_to_end_of_itself_where_another_seat_waits_for_its_station(
    directed_harbour, monkeypatch, given_again
):
    """The harbour gives a session whose station the game has released some seconds to end of
    itself before it is stopped. Where the seat has been given again at that station, the time
    only kept the new seat's start back (the reader measured the director told twenty seconds
    late). No such time is given there; with nobody waiting it is given as it was."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)  # the grace made a fifth of a second
    assert d.order().data.get("result") == "done"
    d.tend()
    first = ended.started_and_admitted()
    b = d.bridge(harbour_mcp=d.s.launch())
    b.call("get_brief", {})
    b.call("answer", {"text": "Yes."})
    assert b.phase == STATION
    d.tend()
    waits: list[Any] = []
    real = first.proc.wait

    def wait(timeout: Any = None) -> Any:
        waits.append(timeout)
        return real(timeout=timeout)

    monkeypatch.setattr(first.proc, "wait", wait)
    ended.unseat()  # the station is stood down and released: the stop would give it the grace
    if given_again:
        assert d.order().data.get("result") == "done"
    d.tend()
    ended.stopped()
    grace = harbour_mod.SEAT_DOOR_GRACE_S
    assert (grace in waits) is (not given_again), waits
    assert not first.running


def test_a_seat_given_again_at_a_station_waits_for_the_old_session_to_end_before_its_own_starts(
    directed_harbour, monkeypatch
):
    """The view's reader's plant that no test caught: with the wait taken out of the tending,
    the second seat's session was started while the first still ran, and every test passed.
    Here the first session's stop is held back by the test: the second seat is held, the
    harbour tends as often as it likes, and no second session is started and no failure told;
    the stop let go and ended, the next tending starts it."""
    d = directed_harbour()
    ended = Ended(d, monkeypatch)
    assert d.order().data.get("result") == "done"
    d.tend()
    first = ended.started_and_admitted()
    asked = d.s.hold_the_stop()
    ended.unseat()
    assert d.order().data.get("result") == "done"  # seat 2, at the same station
    d.s.seen_at.unlink(missing_ok=True)
    told = len(d.told)
    d.tend()
    assert asked.wait(LINE_WAIT_S)  # the first session's stop is asked, and held
    for _ in range(5):
        d.tend()
    assert first.running and list(d.harbour.doors.values()) == [first]
    assert d.told[told:] == [] and not d.s.seen_at.exists()
    d.s.stops[-1].set()  # the stop let go
    ended.stopped()
    assert not first.running
    d.tend()
    second = ended.started_and_admitted()
    assert second is not first and second.seat_number == 2
    assert not any("No door was started" in t for t in d.told), d.told
