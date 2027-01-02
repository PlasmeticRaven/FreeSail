"""The game's first hull that founders GOES, and the game goes on in the boat (package 151;
carried fault 583; the owner's first check of 1 January 2027; the lead's ruling, piece (a)).

She was "never given up": her captain in her launch was told nothing, pulled back, and was
hoisted in to a ship gone down, who then made sail. Now she is marked gone by ONE question
(`world.hulls.gone`), her people discharged as any ship's are, her boat a boat of no ship
(carried fault 584), and whoever asks for her by her id is told there is none
(`movement.hull_of`). Her OBJECT is kept, in `World.hulls` and out of sight: it holds the sea's
list, the save's first block and the director's station (taking it out is carried fault 607).

Her end is the game's own (`Water._founder`), at a tick, in the game and in each replay of it
(`tests/test_ship_lost_in_the_replay._founders`), so that the three roads meet it.
"""

from __future__ import annotations

import inspect

import pytest

from freesail.core import replay
from freesail.world import boats as B
from freesail.world.hulls import gone
from freesail.world.knowledge import players_person
from freesail.world.movement import boat_commander, hull_of
from tests.test_clock_fault import ROADS
from tests.test_crews import hove_to_world
from tests.test_ship_lost_in_the_replay import _founders, _loaded, _saved

AWAY, SUNK, END = 80, 200, 600


def _in_her_launch(m):
    """The captain goes to the boat and pulls away; his ship goes down behind him."""
    w = hove_to_world()
    _founders(m, at=SUNK)
    w.run(AWAY - w.clock.tick)
    for words in ("go to the boat", "out oars", "give way", "steer north"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(END - w.clock.tick)
    return w


def _stands(w) -> dict:
    """Where the game stands after her end, in states and in the words said of it."""
    first, him = w.first_hull, players_person(w)
    boat = w.own
    return {
        "first gone": gone(first),
        "first kept": w.hulls.get(str(first.id)) is first,
        "by her id": hull_of(w, str(first.id)) is None,
        "followed": str(w.followed),
        "he is in": str(him.hull) if him is not None else None,
        "is a boat": B.is_boat(boat),
        "her ship": B.ship_of(w, boat) is None,
        "has her": boat_commander(w, boat) if B.is_boat(boat) else "",
        "told": [e.text for e in boat.log if e.kind == "boat.ship_gone"],
        "as an enemy": [e.text for h in w.hulls.values() for e in h.log if "enemy_sunk" in e.kind],
        "tick": int(w.clock.tick),
    }


def test_583_his_ship_founders_behind_him_and_the_captain_has_her_launch(monkeypatch):
    w = _in_her_launch(monkeypatch)
    got = _stands(w)
    him = players_person(w)
    assert got["first gone"] and got["first kept"] and got["by her id"]
    assert got["is a boat"] and got["her ship"] and got["has her"] == him.name
    assert got["he is in"] == got["followed"] == str(w.own.id)
    assert len(got["told"]) == 1 and got["told"][0].startswith(
        "The Amazon has gone down. This is the Amazon's launch, a boat of no ship now"
    ), got["told"]
    assert f"{him.name} has her" in got["told"][0]
    # the orders that meant his ship say she is gone, and the boat is his to take anywhere.
    # (OLD BESIDE NEW: this asked "The Amazon is gone: there is no ship of hers to come
    # alongside", this package's words for a boat of no ship. For a ship GONE DOWN the ships
    # session's refusal stands, by the lead's ruling, and is said of her before and after she is
    # given up; mine is still said of a ship gone otherwise, `test_boat_of_a_ship_that_is_gone`.)
    refused = w.submit("come alongside")
    assert refused.kind == "order.rejected", refused.text
    assert "The Amazon has gone down: there is no ship to come alongside of." in refused.text
    assert "Helm ordered" in w.submit("steer east").text
    here = w.own.position
    w.run(120)
    assert w.own.position != here and str(w.first_hull.id) in w.hulls


@pytest.mark.parametrize("road", ROADS)
def test_583_the_three_roads_come_to_the_one_game_in_her_launch(road, tmp_path, monkeypatch):
    """Saved in her launch four hundred seconds after she went down; read back by the checkpoint
    and replayed by the transcript and by the acts, her end the replay's own at the same tick:
    the same boat, the same man has her, told once in the same words."""
    w = _in_her_launch(monkeypatch)
    want = _stands(w)
    assert want["first gone"] and want["has her"]
    copy, report = _loaded(_saved(w), tmp_path, road)
    assert _stands(copy) == want
    assert not any("went down in the replay" in ln for ln in report.words), report.words


def test_583_a_checkpoint_in_her_launch_reads_back_the_same(tmp_path, monkeypatch):
    w = _in_her_launch(monkeypatch)
    copy = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "gone.ckpt"))[1]
    assert _stands(copy) == _stands(w)
    copy.run(60)
    assert gone(copy.first_hull) and B.ship_of(copy, copy.own) is None


def _an_older_game(m):
    """A game as a build from before it played it: she foundered and "never went", and the
    captain in her launch came alongside and was hoisted in. The save is the trunk's own, of its
    ninth merge (`tests/fixtures/saves`, the fixture "hoisted-in-again"), without its checkpoint.
    (It was made here by holding this build's rule off, until the ships session's refusal of
    a boat to a ship gone down came to the trunk: this build can play no such game now.)"""
    import json
    from pathlib import Path

    _founders(m, at=SUNK)
    saves = Path(__file__).resolve().parent / "fixtures" / "saves" / "first-ship-sunk"
    name = "trunk-ninth-merge-first-ship-sunk-hoisted-in-again.json"
    return json.loads((saves / name).read_text())


@pytest.mark.parametrize("road", ROADS)
def test_583_a_save_from_before_it_opens_and_the_load_says_where_he_is(road, tmp_path, monkeypatch):
    """The lead's condition 4: an older save in which she had foundered and the captain was
    hoisted in to her again. It is not refused: the replay loses her at the same tick, he is
    left in her launch where this game has him, and the load says so in its own words, once."""
    d = _an_older_game(monkeypatch)
    got, report = _loaded(d, tmp_path, road)
    assert gone(got.first_hull) and B.is_boat(got.own) and B.ship_of(got, got.own) is None
    assert str(players_person(got).hull) == str(got.followed) == str(got.own.id)
    said = [ln for ln in report.words if "after she had gone down" in ln]
    assert len(said) == 1 and "a ship gone takes nobody aboard" in said[0], report.words
    assert "you were aboard the Amazon in the game as it was played" in said[0]


def test_583_a_seated_director_goes_on_after_she_founders_and_comes_through_both_replays(
    tmp_path, monkeypatch
):
    """The lead's condition 2, said plainly: the director's station is kept in her, and goes on
    being sampled in her second though she is gone (that is what piece (a) leaves; moving it to
    the World is carried fault 607). Seated before she founders, it acts before and after; the
    save holds its journal and its acts; by the transcript and by the acts the director's log
    is the same entry for entry, and the game stands in her launch the same."""
    from freesail.agents import Harness, SamplingPolicy
    from freesail.agents import director as D
    from freesail.agents.agent import DIRECTOR, SESSION_DIRECTOR, STATION_FACTORIES
    from freesail.agents.fake import director_above_the_game
    from tests.test_director import FAR_BRIG, NEAR_CUTTER, log_texts

    _founders(monkeypatch, at=SUNK)
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    # (sampled by the clock alone, every 150 seconds: the brief's budget is six samples a day,
    # and a director woken by every notable line has spent them before she goes down)
    prices = [f"port falmouth: price of tin {n}" for n in (125, 130)]
    st = STATION_FACTORIES[DIRECTOR](SamplingPolicy.in_lockstep(150), world=w)
    script = director_above_the_game([NEAR_CUTTER, FAR_BRIG, *prices])
    h = Harness(w, st, script, session_kind=SESSION_DIRECTOR, save=lambda w, why: None)
    h.model_name, h.door = "the fake director", "runner"
    h.start()
    w.run(AWAY - w.clock.tick)
    for words in ("go to the boat", "out oars", "give way", "steer north"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(END - w.clock.tick)
    want = _stands(w)
    assert want["first gone"] and want["has her"]
    d = _saved(w)
    made = [int(a["tick"]) for a in d["station_acts"] if "world_order" in a]
    n = len(made)
    assert n >= 4 and min(made) < SUNK < max(made), made  # before and after her end
    assert D.budget_of(w).acts == n and DIRECTOR in w.first_hull.agents
    assert "director" in d["agent_journals"]
    for road in ROADS:
        copy, _report = _loaded(d, tmp_path, road)
        assert _stands(copy) == want, road
        assert log_texts(copy) == log_texts(w), road
        assert D.budget_of(copy).acts == n, road


def test_583_with_a_consort_in_company_the_captain_comes_alongside_her_by_both_roads(
    tmp_path, monkeypatch
):
    """The lead's condition 5, with a consort in company: his ship founders behind him at
    anchor by the Juno; `come alongside the Juno` puts him aboard a ship that swims, a visitor,
    and she is the ship followed. By the transcript and by the acts the same."""
    from tests.test_hands_lent_and_taken_off import COMPANY, beside

    down = 1500
    _founders(monkeypatch, at=down)
    w, _vessel, juno = beside("a frigate", "Juno")
    assert w.world_order(COMPANY.format("Juno")).data.get("result") == "done"
    assert w.clock.tick < down - 250
    w.run(down - 200 - w.clock.tick)
    for words in ("go to the boat", "out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(down + 100 - w.clock.tick)
    assert gone(w.first_hull) and B.ship_of(w, w.own) is None
    assert "Captain" in w.submit("come alongside the Juno").text
    him = players_person(w)
    w.run(900)

    def stands(game) -> tuple:
        he, her = players_person(game), game.hulls[str(juno.id)]
        return (
            gone(game.first_hull),
            str(he.hull),
            str(game.followed),
            [e.text for e in her.log if e.kind in ("person.aboard", "ship.parted")],
        )

    want = stands(w)
    assert want[1] == want[2] == str(juno.id) and him.aboard
    assert want[3] == [
        "We are of the company no more: the ship that led it is gone.",
        f"{him.name} came aboard from the Amazon's launch.",
    ], want[3]
    assert "aboard the Juno, on the quarterdeck, a visitor" in w.submit("where am i").text
    d = _saved(w)
    for road in ROADS:
        copy, _report = _loaded(d, tmp_path, road)
        assert stands(copy) == want, road


def test_583_a_models_station_aboard_her_is_told_and_stood_down_when_she_is_gone(monkeypatch):
    """The lead's condition 5, with a model's station aboard her: the captain in her launch,
    a model at her officer of the watch's station. She goes down: the station was left held in
    a hull with no second of her own, never sampled again and never told. It is stood down by
    the world with the reason, as a station ends with a death, and may be taken again. WHAT
    ITS MODEL IS TOLD is the release's own line at its door, which carries that reason (the
    lead's ruling of 1 January 2027, 17:10): a sentence put among its notices was never read,
    a released station not being sampled again, and this test had accepted it waiting there."""
    from types import SimpleNamespace

    from freesail.agents import remote
    from freesail.agents.agent import officer
    from tests.test_boat_command import Bid

    _founders(monkeypatch, at=SUNK)
    w = hove_to_world()
    model = Bid(w, w.first_hull, officer)
    w.run(AWAY - w.clock.tick)
    for words in ("go to the boat", "out oars", "give way", "steer north"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(END - w.clock.tick)
    assert gone(w.first_hull) and model.h.agent.released
    stopped = [e.text for e in w.first_hull.log if e.kind == "agent.stopped"]
    assert (
        len(stopped) == 1 and "stood down by the world: the Amazon has gone down." in (stopped[0])
    ), stopped
    assert model.h.agent.released_reason == "stood down by the world: the Amazon has gone down"
    assert not model.h.agent.notices  # nothing left waiting that nobody will read
    seat = SimpleNamespace(phase="station", harness=model.h, words="")
    assert remote.Desk.released_words(None, seat) == (
        "The station is released: stood down by the world: the Amazon has gone down. "
        "The game is saved; nothing more is asked of you here."
    )


@pytest.mark.parametrize("sail", ["a merchant brig", "a fishing smack"])
def test_583_she_goes_with_another_sail_near_as_with_none(sail, monkeypatch):
    """The reader's first finding on the audit: the sea's list drops a vessel done every second
    where any sail is near, and the release, which walks that list once a minute, never saw
    her: no mark, nobody told, and the launch hoisted in to her as before."""
    _founders(monkeypatch, at=SUNK)
    w = hove_to_world()
    here = w.position

    def dm(x, pos, neg):
        return f"{int(abs(x))} {(abs(x) - int(abs(x))) * 60:.2f} {pos if x >= 0 else neg}"

    place = f"{dm(here.lat_deg + 0.01, 'N', 'S')} {dm(here.lon_deg, 'E', 'W')}"
    made = w.world_order(f'ship: {sail} "X" of Britain at {place}, bound for Falmouth')
    assert made.data.get("result") == "done", made.text
    w.run(AWAY - w.clock.tick)
    for words in ("go to the boat", "out oars", "give way", "steer north"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(END - w.clock.tick)
    got = _stands(w)
    assert got["first gone"] and got["her ship"] and len(got["told"]) == 1, got


def test_583_what_still_took_her_for_afloat_the_readers_audit(monkeypatch):
    """The reader's audit of every place that asks for her, the ones a player meets: his ship
    gone down behind him at Falmouth with the Fly, given him, at anchor near. `pull for the
    Amazon` was accepted and pulled for the spot for ever; `follow "the ship"` followed a ship
    gone and ticked her again; and taking command of the Fly was refused ("The Amazon has
    nobody to leave her to; ... lay her up") or left a rescued officer in command of her."""
    from freesail.world.water import WaterState
    from tests.test_ship_changed import fly_given_at_falmouth

    w, fly = fly_given_at_falmouth()
    first = w.first_hull
    assert w.submit("go to the boat").kind == "person.aboard"
    for words in ("out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(60)
    with w.as_hull(first):
        first.water._founder(WaterState(), w.clock.tick)  # (her end by the test's hand)
    w.run(120)
    assert gone(first) and B.ship_of(w, w.own) is None
    refused = w.submit("pull for the Amazon")
    assert refused.kind == "order.rejected", refused.text
    with pytest.raises(ValueError, match="the Amazon is gone from the sea"):
        w.follow("the ship")
    assert "a boat of no ship now" in w.submit("the followed ship").text
    assert w.submit("come alongside the Fly").kind == "boat.alongside"
    him = players_person(w)
    for _ in range(120):
        w.run(30)
        if str(him.hull) == str(fly.id):
            break
    assert str(him.hull) == str(fly.id)
    taken = w.submit("take command of her")
    assert taken.kind != "order.rejected", taken.text
    assert f"{him.name} takes command of the Fly; the Amazon is lost." in taken.text, taken.text
    assert str(w.players.id) == str(w.followed) == str(fly.id)
    assert "the player's ship" in w.submit("the followed ship").text


def test_633_the_second_ship_sunk_under_him_he_is_the_players_person_still():
    """Carried fault 633 (player B, with the owner's first check): in the boat of a second ship
    he commands, sunk under him, "the player's person" was taken to be the officer left in the
    Amazon: `go to the cabin`, typed in the boat, was answered "The captain went below to his
    cabin". He is who he was, in her boat, and has her."""
    from freesail.world.water import WaterState
    from tests.test_ship_changed import fly_given_at_falmouth

    w, fly = fly_given_at_falmouth()
    assert w.submit("go to the boat").kind == "person.aboard"
    assert w.submit("come alongside the Fly").kind == "boat.alongside"
    him = players_person(w)
    for _ in range(120):
        w.run(30)
        if str(him.hull) == str(fly.id):
            break
    assert w.submit("take command of her").kind != "order.rejected"
    assert players_person(w) is him
    w.run(60)
    hers = w.hulls[str(fly.id)]
    assert w.submit("go to the boat").kind == "person.aboard"
    for words in ("out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(60)
    boat = w.own
    with w.as_hull(hers):
        hers.water._founder(WaterState(), w.clock.tick)  # (her end by the test's hand)
    for _ in range(40):
        if str(fly.id) not in w.hulls:
            break
        w.run(10)
    assert str(fly.id) not in w.hulls and w.own is boat
    assert players_person(w) is him and str(him.hull) == str(boat.id)
    assert boat_commander(w, boat) == him.name
    below = w.submit("go to the cabin")
    assert "went below to his cabin" not in below.text, below.text
    assert f"{him.name}" in w.submit("who is aboard").text


# -- player B's must on abb550de2: she founders while she is the hull FOLLOWED -------------------


@pytest.mark.parametrize("road", ROADS)
def test_583_foundered_under_him_she_goes_when_he_has_left_her(road, tmp_path, monkeypatch):
    """Player B's play (1): the commonest foundering, with the captain ABOARD. "The hands take
    to the boats; the ship is lost"; he takes to the launch two minutes after and pulls off;
    no word said she had gone, `come aboard` was taken, the launch was hoisted in to the sunk
    ship and he was below in his cabin, 264 souls by the muster. The keeper of her water marks
    her done only where she has a parent, and the hull followed has none. She goes when he has
    left her: gone by the one question, out of the sea's list, the launch a boat of no ship
    and he in her the player's person still; and a save of it comes to the same game."""
    _founders(monkeypatch, at=SUNK)
    w = hove_to_world()
    first = w.first_hull
    w.run(SUNK + 110 - w.clock.tick)
    assert first.ship.extra.get("foundered") and first.is_followed and not gone(first)
    him = players_person(w)
    for words in ("go to the boat", "out oars", "give way", "steer north"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(180)
    assert gone(first) and not first.is_followed
    assert [v.id for v in w.sea_vessels.vessels if v.crew is first] == []
    back = w.submit("come aboard")
    assert back.kind == "order.rejected", back.text
    w.run(END - w.clock.tick)
    assert B.is_boat(w.own) and players_person(w) is him and str(him.hull) == str(w.own.id)
    assert "launch" in w.submit("the ship").text and "264 souls" not in w.submit("the ship").text
    want = _stands(w)
    assert want["first gone"] and want["has her"]
    copy, _report = _loaded(_saved(w), tmp_path, road)
    assert _stands(copy) == want, road


def test_583_his_second_ship_foundered_under_him_goes_when_he_has_left_her():
    """Player B's play (3): the Fly, his second command, sunk with him ABOARD her: the same,
    into her boat and hoisted in again. She leaves the sea when he has left her, and he is the
    player's person in her boat."""
    from freesail.world.water import WaterState
    from tests.test_ship_changed import fly_given_at_falmouth

    w, fly = fly_given_at_falmouth()
    assert w.submit("go to the boat").kind == "person.aboard"
    assert w.submit("come alongside the Fly").kind == "boat.alongside"
    him = players_person(w)
    for _ in range(120):
        w.run(30)
        if str(him.hull) == str(fly.id):
            break
    assert w.submit("take command of her").kind != "order.rejected"
    w.run(60)
    hers = w.hulls[str(fly.id)]
    assert hers.is_followed
    with w.as_hull(hers):
        hers.water._founder(WaterState(), w.clock.tick)  # (her end by the test's hand)
    w.run(120)
    assert str(fly.id) in w.hulls  # he is aboard her still: who is saved is not built
    assert w.submit("go to the boat").kind == "person.aboard"
    for words in ("out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(120)
    assert str(fly.id) not in w.hulls and B.is_boat(w.own)
    assert players_person(w) is him and str(him.hull) == str(w.own.id)
    assert w.submit("come aboard").kind == "order.rejected"


def test_583_a_director_standing_by_until_eight_bells_is_woken_at_them_after_she_is_gone(
    tmp_path, monkeypatch
):
    """The door's reader's must on abb550de2: "the director does not go on if it stands by
    until a bell": her sample was given in the lost ship's place, but nobody struck that ship's
    bell any more, and a director standing by "until eight bells" (the tool's default) was
    woken once by her going down and never again. The half hours are said in her log while a
    director is seated there: it has a turn at each eight bells after her end, and the game
    replays to the same log of hers by both roads."""
    from freesail.agents import Harness, Reply, SamplingPolicy
    from freesail.agents import director as D
    from freesail.agents.agent import DIRECTOR, SESSION_DIRECTOR, STATION_FACTORIES
    from freesail.agents.fake import Fake
    from freesail.agents.model import ToolCall

    _founders(monkeypatch, at=SUNK)
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    turns: list[int] = []

    def act(_last, _turns):
        turns.append(int(w.clock.tick))
        return Reply(calls=(ToolCall("stand_by", {"until": "eight bells"}),))

    st = STATION_FACTORIES[DIRECTOR](SamplingPolicy.in_lockstep(150), world=w)
    h = Harness(w, st, Fake([act], loop=True), session_kind=SESSION_DIRECTOR, save=_no_save)
    h.model_name, h.door = "the fake director", "runner"
    h.start()
    w.run(AWAY - w.clock.tick)
    for words in ("go to the boat", "out oars", "give way", "steer north"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(END - w.clock.tick)
    first = w.first_hull
    assert gone(first) and not h.agent.released
    eights: list[int] = []
    for _ in range(2 * 4 * 60 + 10):  # two watches, by the minute
        w.run(60)
        eights = [e.tick for e in first.log if e.kind == "clock.bell" and e.data["bells"] == 8]
        if len([t for t in eights if t > END]) >= 2:
            break
    after = [t for t in eights if t > END]
    assert len(after) == 2, eights
    # a turn at each eight bells struck after her end (the stand-by ends on the bell's line)
    for bell in after:
        assert any(bell <= t <= bell + 2 for t in turns), (bell, turns)
    want = [(e.tick, e.kind, e.text) for e in first.log]
    d = _saved(w)
    for road in ROADS:
        copy, _report = _loaded(d, tmp_path, road)
        assert [(e.tick, e.kind, e.text) for e in copy.first_hull.log] == want, road


def _no_save(_world, _why) -> None:
    return None


# -- the door's reader on abb550de2 and on c3f756b24, each weighed a must: the TRUNK's own saves
# with her gone already, opened by the game's own load (`load_report`), played on, saved, replayed.
# The two saves were written by the trunk's code at its ninth merge (91a074bc2), which never
# gave her up: `tests/fixtures/saves/trunk-ninth-merge-first-ship-sunk-*.json` with their
# checkpoints; in both she founders at tick 200 by the same hand as the scenes above. -----------

TRUNKS = "trunk-ninth-merge-first-ship-sunk-{}"


def _the_trunks_save(name: str, tmp_path):
    import shutil
    from pathlib import Path

    saves = Path(__file__).resolve().parent / "fixtures" / "saves" / "first-ship-sunk"
    for ext in (".json", ".checkpoint"):
        shutil.copy(saves / (TRUNKS.format(name) + ext), tmp_path / (TRUNKS.format(name) + ext))
    return tmp_path / (TRUNKS.format(name) + ".json")


def _opened(path):
    from freesail.api.session import ship_factory

    return replay.load_report(path, ship_factory)


def _logs(game) -> dict:
    return {hid: [(e.tick, e.kind, e.text) for e in h.log] for hid, h in game.hulls.items()}


def _state(game) -> tuple:
    him = players_person(game)
    return (
        int(game.clock.tick),
        gone(game.first_hull),
        sorted(game.hulls),
        str(game.followed),
        str(him.hull) if him is not None else None,
        [e for e in game.inputs if "first_hull_given_up" in e],
    )


def _replays_to_its_own_log(w, tmp_path, name: str, since: int, roads: bool = True) -> None:
    """Saved here, a game whose beginning the trunk's ninth merge played opens again by its
    checkpoint to the log it wrote, with nothing more given up; and by the transcript and by the
    acts it comes to the same state, and to the same log FROM THE LOAD ON (`since`).

    OLD BESIDE NEW. Until the trunk's fifteenth merge this asked the WHOLE log of each road, and
    had it. The ships session's rule of a ship gone down (carried fault 641) then came to the
    trunk: a replay under this build says "The Amazon has gone down" in her launch at the tick
    she sinks, where the older build wrote "A frigate has gone down", and refuses the hoisting in
    to her that the older build made. So the part the OLDER build played is another game's by
    either road, on the trunk itself without this package (tried at 587809b65: the same first
    line differs); what is held here is this build's part. `roads` False: the save in which the
    older build hoisted him in to her, which no road of this build can play again: its
    checkpoint is the way it opens, and only that is asked."""
    import json

    from freesail.api.session import ship_factory

    path = replay.save_to_file(w, tmp_path / f"{name}.json")
    data = json.loads(path.read_text())

    def after(game) -> dict:
        return {
            hid: [(e.tick, e.kind, e.text) for e in h.log if e.tick > since]
            for hid, h in game.hulls.items()
        }

    for road in ROADS if roads else ():
        copy = replay.replay(data, ship_factory, road=road)
        assert _state(copy) == _state(w), road
        assert after(copy) == after(w), road
    again, report = _opened(path)
    assert report.how == "checkpoint", report.words
    assert _logs(again) == _logs(w) and _state(again) == _state(w)


def test_583_the_trunks_save_with_him_in_her_launch_opens_by_its_checkpoint(tmp_path, monkeypatch):
    """The door's reader's first must on c3f756b24: the giving up at the load wrote the launch's
    line before the log was held to the checkpoint's digest; "the checkpoint beside it could not
    be read", and the save was replayed under this build's rules and parted from the game as
    played. It opens by its checkpoint; she is given up once, at the load, as an input of the
    game; played on and saved, it opens again by its checkpoint to its own log, and by the roads
    to the same state and the same log from the load on (`_replays_to_its_own_log`)."""
    _founders(monkeypatch, at=SUNK)
    w, report = _opened(_the_trunks_save("in-her-launch", tmp_path))
    assert report.how == "checkpoint", report.words
    assert gone(w.first_hull) and B.ship_of(w, w.own) is None
    assert [e for e in w.inputs if "first_hull_given_up" in e] == [
        {"tick": 600, "first_hull_given_up": True}
    ]
    assert w.submit("come alongside").kind == "order.rejected"  # no ship of hers to go back to
    w.run(600)
    assert w.submit("easy all").kind != "order.rejected"
    w.run(300)
    _replays_to_its_own_log(w, tmp_path, "played-on", since=600)


def test_583_the_trunks_save_with_him_hoisted_in_to_her_again_keeps_her_until_he_leaves(
    tmp_path, monkeypatch
):
    """The door's reader's second must: the older build hoisted him in again to the sunk ship.
    It opens by its checkpoint and she is the hull followed, with him aboard: she is not given
    up (he is in her), but from the load she is kept no longer, and that is the input. Played on
    and saved it opens again by its checkpoint to its own log (no road of this build can play
    the hoisting in again: `_replays_to_its_own_log`); and when he leaves her again she goes,
    though her vessel was off the sea's list, and that game opens by its checkpoint too."""
    _founders(monkeypatch, at=SUNK)
    w, report = _opened(_the_trunks_save("hoisted-in-again", tmp_path))
    assert report.how == "checkpoint", report.words
    first, him = w.first_hull, players_person(w)
    assert first.is_followed and not gone(first) and str(him.hull) == str(first.id)
    assert [e for e in w.inputs if "first_hull_given_up" in e] == [
        {"tick": 1600, "first_hull_given_up": True}
    ]
    w.run(300)
    assert not gone(first)
    _replays_to_its_own_log(w, tmp_path, "aboard-still", since=1600, roads=False)
    for words in ("go to the boat", "out oars", "give way", "steer north"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(240)
    assert gone(first) and players_person(w) is him and B.is_boat(w.own)
    _replays_to_its_own_log(w, tmp_path, "left-her-again", since=1600, roads=False)


OFFICER = "in-her-launch-an-officer-aboard"


def test_583_the_trunks_save_with_an_officer_aboard_her_opens_and_his_station_is_stood_down(
    tmp_path, monkeypatch
):
    """The trunk's save with her gone and a model at her officer of the watch's station, held
    in her and silent: at the load she is given up, and the station is stood down by the world
    with the one reason, one line in her log. Played on and saved, it replays to its own log."""
    _founders(monkeypatch, at=SUNK)
    w, report = _opened(_the_trunks_save(OFFICER, tmp_path))
    assert report.how == "checkpoint", report.words
    first = w.first_hull
    assert gone(first)
    held = [(k, h.agent.released, h.agent.released_reason) for k, h in first.agents.items()]
    assert held == [
        ("officer of the watch", True, "stood down by the world: the Amazon has gone down")
    ]
    stopped = [e.text for e in first.log if e.kind == "agent.stopped"]
    assert len(stopped) == 1 and "the Amazon has gone down." in stopped[0], stopped
    w.run(300)
    _replays_to_its_own_log(w, tmp_path, "the-officer-stood-down", since=600)


@pytest.mark.parametrize("where", ["_said_as_it_left", "_release", "_save"])
def test_583_an_error_in_the_standing_down_stops_the_load_and_is_not_passed_in_silence(
    where, tmp_path, monkeypatch
):
    """The door's reader on 85cfece85: `_stations_end_with_her` passed over any error of a
    `stand_down`. With one planted in each of three places of the harness the save opened and
    nothing was said; the officer stayed held in the ship gone, or was released with no line in
    her log. Nothing fails in silence at the load of a player's save: the load stops, in the
    error's own words."""
    from freesail.agents.harness import Harness

    def fails(self, *_a, **_k):
        raise RuntimeError(f"planted in {where}")

    _founders(monkeypatch, at=SUNK)
    monkeypatch.setattr(Harness, where, fails)
    with pytest.raises(RuntimeError, match=f"planted in {where}"):
        _opened(_the_trunks_save(OFFICER, tmp_path))


def test_the_trunks_checkpoints_hold_no_path_but_of_the_plain_tree_they_were_made_in():
    """Carried fault 224 is that every checkpoint holds full paths of the machine it was
    written on; these fixtures add none of any session or person: each was written from a tree
    of the trunk's ninth merge at one plain path, and every rooted string in its bytes, as the
    game's reader opens them (gzip), begins with that path."""
    import gzip
    import re
    from pathlib import Path

    plain = b"/tmp/freesail-trunk-ninth-merge/"
    saves = Path(__file__).resolve().parent / "fixtures" / "saves" / "first-ship-sunk"
    files = sorted(saves.glob("trunk-ninth-merge-*.checkpoint"))
    assert len(files) == 3
    for f in files:
        held = gzip.open(f, "rb").read()
        rooted = set(re.findall(rb"/(?:tmp|home|root|Users|var|mnt|opt|usr)/[\x21-\x7e]*", held))
        rooted |= set(re.findall(rb"[A-Za-z]:\\[\x21-\x7e]*", held))
        assert rooted and all(r.startswith(plain) for r in rooted), (f.name, sorted(rooted)[:3])
    for f in sorted(saves.glob("trunk-ninth-merge-*.json")):
        assert b"/tmp/" not in f.read_bytes() and b"/home/" not in f.read_bytes(), f.name


def test_583_one_reason_and_no_other_is_given_to_a_model(monkeypatch):
    """The owner's word of 1 January 2027, through the lead: a model may be told "the <ship>
    has gone down", and that is all that was approved. Where she is gone and has NOT foundered
    (no play is known to bring it about; asked here of the function itself) no station is stood
    down by it and no model is told anything."""
    from freesail.agents.agent import officer
    from freesail.world import crews
    from tests.test_boat_command import Bid

    w = hove_to_world()
    model = Bid(w, w.first_hull, officer)
    w.run(30)
    assert not w.first_hull.ship.extra.get("foundered")
    crews._stations_end_with_her(w, w.first_hull)
    assert not model.h.agent.released and not model.h.agent.released_reason
    assert not [e for e in w.first_hull.log if e.kind == "agent.stopped"]
    assert "gone from the sea" not in inspect.getsource(crews._stations_end_with_her)


# -- player B's must on c3f756b24, grave: a look at another ship destroyed the player's captain --


def test_583_looking_at_another_ship_does_not_give_up_the_ship_he_is_aboard(tmp_path, monkeypatch):
    """She founders with him ABOARD her, and before he takes to a boat the player only gives
    `follow Juno`. She was then "the hull followed no longer", and she was given up with her
    people discharged and him among them: no captain in the registry and the player's person
    None for good. That the drivers look elsewhere is not his leaving her: she is kept while
    he is in her, `follow` takes the player back, he takes to her launch, and THEN she goes."""
    from tests.test_hands_lent_and_taken_off import COMPANY, beside

    down = 1500
    _founders(monkeypatch, at=down)
    w, _vessel, _juno = beside("a frigate", "Juno")
    assert w.world_order(COMPANY.format("Juno")).data.get("result") == "done"
    first, him = w.first_hull, players_person(w)
    w.run(down + 120 - w.clock.tick)
    assert first.ship.extra.get("foundered") and str(him.hull) == str(first.id)
    w.follow("Juno")
    w.run(180)
    assert not first.is_followed
    assert not gone(first) and players_person(w) is him
    assert him in list(w.registry.persons()) and str(him.hull) == str(first.id)
    copy, _report = _loaded(_saved(w), tmp_path, replay.BY_TRANSCRIPT)
    assert players_person(copy) is not None and players_person(copy).name == him.name
    w.follow(first.ship.name)
    assert first.is_followed
    for words in ("go to the boat", "out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(180)
    assert gone(first) and players_person(w) is him and str(him.hull) == str(w.own.id)


def test_583_looking_away_from_a_second_ship_he_commands_does_not_give_her_up():
    """The same with a second ship he commands: she left the world and he left the registry
    with her. She is kept while he is in her."""
    from freesail.world.water import WaterState
    from tests.test_ship_changed import fly_given_at_falmouth

    w, fly = fly_given_at_falmouth()
    assert w.submit("go to the boat").kind == "person.aboard"
    assert w.submit("come alongside the Fly").kind == "boat.alongside"
    him = players_person(w)
    for _ in range(120):
        w.run(30)
        if str(him.hull) == str(fly.id):
            break
    assert w.submit("take command of her").kind != "order.rejected"
    w.run(60)
    hers = w.hulls[str(fly.id)]
    with w.as_hull(hers):
        hers.water._founder(WaterState(), w.clock.tick)  # (her end by the test's hand)
    w.run(60)
    w.follow(w.first_hull.ship.name)
    w.run(180)
    assert str(fly.id) in w.hulls and players_person(w) is him
    assert him in list(w.registry.persons()) and str(him.hull) == str(fly.id)


# -- player B on 85cfece85, weighed a must: the player is looking at another ship ALREADY when
# the ship he is in founders, and she is not his first. Followed from elsewhere she has a parent,
# her vessel was marked done as she sank, and she was given up with him in her. ----------------


def _aboard_the_fly(command: bool):
    from tests.test_ship_changed import fly_given_at_falmouth

    w, fly = fly_given_at_falmouth()
    assert w.submit("go to the boat").kind == "person.aboard"
    assert w.submit("come alongside the Fly").kind == "boat.alongside"
    him = players_person(w)
    for _ in range(120):
        w.run(30)
        if str(him.hull) == str(fly.id):
            break
    assert str(him.hull) == str(fly.id)
    if command:
        assert w.submit("take command of her").kind == "ship.taken_up"
    w.run(60)
    return w, fly, him


def _she_goes_down(w, hull) -> None:
    from freesail.world.water import WaterState

    with w.as_hull(hull):
        hull.water._founder(WaterState(), w.clock.tick)  # (her end by the test's hand)


@pytest.mark.parametrize("command", [True, False], ids=["his second command", "a ship he visits"])
def test_583_looking_away_before_she_founders_does_not_give_up_the_ship_he_is_in(command):
    """`follow Amazon` FIRST, then the Fly founders with him aboard her: she is kept and he is
    in the registry, the player's person, through twenty minutes of it; `follow Fly` takes the
    player back; he takes to a boat, and then she goes. The same whether he commands her or is
    a visitor aboard her: the rule asks where his person is, and nothing else."""
    w, fly, him = _aboard_the_fly(command)
    fid, vessel = str(fly.id), w.hulls[str(fly.id)].__dict__["vessel"]
    w.follow(w.first_hull.ship.name)
    w.run(30)
    _she_goes_down(w, w.hulls[fid])
    for _ in range(7):
        w.run(180)
        assert fid in w.hulls and vessel in w.vessels.vessels
        assert players_person(w) is him and him in list(w.registry.persons())
        assert str(him.hull) == fid
    w.follow("Fly")
    assert str(w.followed) == fid
    for words in ("go to the boat", "out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(240)
    assert fid not in w.hulls and vessel.done and vessel not in w.vessels.vessels
    assert players_person(w) is him and him in list(w.registry.persons())
    assert B.is_boat(w.own) and str(him.hull) == str(w.own.id)


def test_583_a_ship_foundered_with_nobody_of_the_players_in_her_goes_as_before():
    """The same branch, and the player's person NOT in her: the Fly, given him and not yet
    boarded, founders while the Amazon is followed. She is out of the world at the next look
    of the sea's, her vessel done and off the list, as before this."""
    from tests.test_ship_changed import fly_given_at_falmouth

    w, fly = fly_given_at_falmouth()
    him, fid = players_person(w), str(fly.id)
    vessel = w.hulls[fid].__dict__["vessel"]
    _she_goes_down(w, w.hulls[fid])
    w.run(180)
    assert fid not in w.hulls and vessel.done and vessel not in w.vessels.vessels
    assert players_person(w) is him and str(him.hull) == str(w.first_hull.id)
