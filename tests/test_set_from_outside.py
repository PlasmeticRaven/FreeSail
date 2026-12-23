"""Truth 7-998, carried fault 264: what a game was given from outside the World (a driver's flags,
the harbour's settings, the harbour's answer) is in its save, and a replay is given it again. The
owner's first game of a gate did not replay on the build that wrote it."""

from __future__ import annotations

import threading
from typing import Any

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents import director as D
from freesail.agents.fake import Fake, call
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.ui.server import prepare_game, server_parser
from freesail.world.crews import set_crewed, settings
from tests.test_director import SEATED, directed, granted

SCENARIO = "data/scenarios/encounter.yaml"


def _logs(w: Any) -> dict[str, str]:
    return {hid: h.log.digest() for hid, h in w.hulls.items()}


def _again(w: Any, tmp_path: Any, name: str = "game.json") -> Any:
    path = replay.save_to_file(w, tmp_path / name, checkpoint=False)
    again, report = replay.load_report(path, ship_factory)
    assert _logs(again) == _logs(w), report.words
    assert not any("parted" in ln or "differ" in ln for ln in report.words), report.words
    return again


@pytest.mark.parametrize("flags", [["--crewed-cap", "1"], ["--crewed-range", "2"]], ids="-".join)
def test_truth_7_998_the_crewed_budget_a_driver_set_is_in_the_save(flags, tmp_path):
    """How many ships are crewed, and how far off, is what they do."""
    w = prepare_game(
        server_parser().parse_args(["--scenario", SCENARIO, *flags]), say=lambda _line: None
    )
    w.run(130)
    plain = prepare_game(server_parser().parse_args(["--scenario", SCENARIO]), say=lambda _l: None)
    plain.run(130)
    assert len(w.hulls) < len(plain.hulls)  # the flag did something
    again = _again(w, tmp_path)
    assert settings(again) == settings(w)
    # changed in the middle of a game, as by a load with other settings, and set again the same
    set_crewed(again, {"cap": 3, "range_nm": 4.0})
    n = len(again.inputs)
    set_crewed(again, {"cap": 3, "range_nm": 4.0})
    assert len(again.inputs) == n
    again.run(130)
    assert set(again.hulls) == set(plain.hulls)
    _again(again, tmp_path, "changed.json")


def test_truth_7_998_an_older_game_taken_up_from_its_checkpoint_keeps_its_budget(tmp_path):
    """Its checkpoint has the setting and its record has not: saved from here, it replays."""
    w = prepare_game(
        server_parser().parse_args(["--scenario", SCENARIO, "--crewed-cap", "1"]),
        say=lambda _line: None,
    )
    w.inputs[:] = [e for e in w.inputs if "crewed_settings" not in e]  # as the build before had it
    w.run(130)
    path = replay.save_to_file(w, tmp_path / "older.json")
    taken_up, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint" and settings(taken_up)[0] == 1
    taken_up.run(30)
    again = _again(_again(taken_up, tmp_path), tmp_path, "twice.json")
    set_crewed(again, {"cap": 3})  # and changed since
    again.run(130)
    assert len(again.hulls) > len(w.hulls)
    _again(_again(again, tmp_path, "changed.json"), tmp_path, "and_again.json")


ENGAGEMENT = """name: A small engagement
seed: 7
start: 1805-06-12T05:00
position: {lat_deg: 49.7, lon_deg: -5.3}
region: channel-west
nation: spain
ship: {file: data/ships/xebec.yaml, heading_deg: 0}
wind: {from_deg: 270, speed_kn: 12, gustiness: 0.0, variability: 0.0}
crewed: {cap: 12, range_nm: 10.0, stationed: always}
director: {brief: quiet-passage}
ships:
  - {id: consort, description: polacre, name: La Reina, nation: spain,
     position: 49 44.9 N 5 18 W,
     goal: "bound from the Lizard for the Eddystone", intent: "bound for Falmouth"}
  - {id: lynx, description: schooner, name: Lynx, nation: britain,
     position: 49 52.2 N 5 17.4 W,
     goal: "bound from the Lizard for the Eddystone", intent: "bound for Falmouth"}
"""


@pytest.mark.parametrize("asks", ["reserves", "asks the rule", "opens the door"])
def test_truth_7_998_a_ship_the_harbour_opened_before_her_seat_was_taken(asks, tmp_path):
    """The owner's captains, seated from the harbour's page: a ship is made a hull as a station
    aboard her is asked for, and the model takes it some seconds after."""
    from freesail.agents.agent import captain
    from freesail.agents.remote import Desk
    from freesail.world.crews import station_world

    path = tmp_path / "engagement.yaml"
    path.write_text(ENGAGEMENT)
    w = prepare_game(server_parser().parse_args(["--scenario", str(path)]), say=lambda _line: None)
    desk = Desk(
        threading.RLock(), lambda: w, records_dir=tmp_path / "consent", saves_dir=tmp_path / "saves"
    )
    w.run(39)
    for ship in ("consort", "lynx"):
        assert w.vessels.find(ship).crew is None
        if asks == "reserves":
            desk.reserve_harbour_mcp("captain", ship, SEATED)
        elif asks == "asks the rule":
            desk.check_seating("captain", ship, SEATED)
        else:
            desk.station("captain", {"model_name": SEATED, "door": "api", "ship": ship})
        assert w.vessels.find(ship).crew is not None
    assert [e["ship_opened"] for e in w.inputs if "ship_opened" in e] == ["consort", "lynx"]
    # she is given the scenario's brief as she is made: by that the owner's save was told
    notes = w.vessels.find("lynx").crew.agent_journals["director"].entries
    assert [(e.tick, e.kind) for e in notes] == [(39, "director.brief")]
    w.run(6)
    for ship in ("consort", "lynx"):
        _vessel, hull = station_world(w, ship)
        every = SamplingPolicy.in_lockstep(1800, "urgent")
        h = Harness(hull, captain(every, 3600, world=hull), Fake([Reply()], loop=True))
        h.model_name, h.door = SEATED, "mcp"
        h.start()
        w.run(1)
    w.run(90)
    again = _again(_again(w, tmp_path), tmp_path, "twice.json")
    assert set(again.hulls) == {"the ship", "consort", "lynx"}
    # asked for again, she is a hull already, and nothing is written
    n = len(w.inputs)
    desk.check_seating("captain", "lynx", "another")
    assert len(w.inputs) == n


class Doors:
    """A harbour beside the World."""

    def __init__(self, calls: tuple[str, ...] = (), refusal: str | None = None):
        self.calls, self.refusal = calls, refusal

    def codex_seat_refusal(self) -> str | None:
        return self.refusal

    def callable_models(self) -> dict[str, str]:
        return dict.fromkeys(self.calls, "")

    def api_model(self) -> str:
        return ""


SEATS = {
    "through a command-line agent": (Doors(), " via codex", True),
    "through one the harbour refused": (Doors(refusal="it is not enabled"), " via codex", False),
    "a model the settings call": (Doors((SEATED,)), "", True),
    "a model they do not": (Doors(("another",)), "", False),
}


@pytest.mark.parametrize("seat", SEATS)
def test_truth_7_998_a_replay_gives_the_harbours_answer_to_a_directors_seat_again(seat, tmp_path):
    """A director's model asks for a seat, and the harbour beside the World has its word before
    the order reaches it. A replay has no harbour: the seat held in play is held, the one refused
    is refused, and the director's log is the play's."""
    doors, via, held = SEATS[seat]
    w = granted(directed(), tmp_path)
    D.set_seat_doors(w, doors)
    asked = [f"seat: {SEATED} as officer for 20 samples{via}"]

    def act(last: Any, turns: Any) -> Reply:
        if "tool_results" in last or not asked:
            return Reply()
        return Reply(calls=(call("world_order", text=asked.pop()),))

    every = SamplingPolicy.in_lockstep(30, "urgent")
    h = Harness(w, D.director(every, world=w), Fake([act], loop=True))
    h.model_name, h.door = "the fake", "runner"
    h.start()
    w.run(40)
    assert bool(w.director_seats) is held

    def said(game: Any) -> list[tuple[int, str, str]]:
        return [(e.tick, e.kind, e.text) for e in D.log_of(game).entries]

    again = _again(w, tmp_path)
    assert said(again) == said(w) and again.director_seats == w.director_seats
