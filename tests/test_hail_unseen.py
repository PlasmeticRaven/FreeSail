"""A ship within hail whom the fog or the land hides (carried fault 681): her voice carries, and her
course and her colours do not; and her captain hails whom he sees or hears."""

from __future__ import annotations

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.ui.server import event_dict
from freesail.world.geo import Position
from tests.test_crews import world_at
from tests.test_own_company import order, put

CLEAR = {"weather": "fine", "visibility": "the horizon"}
FOG = {"weather": "fog", "visibility": "a cable"}
NEAR = "49 30.15 N 5 30 W"  # a cable and a half to the north of us, standing away


def _world(sky=FOG, signals=False):
    w = world_at(49.5, -5.5, climatology=True, sky=dict(sky), crewed={"cap": 0})
    w.submit("set plain sail")
    w.submit("heave to")
    w.run(60)
    assert w.conditions.visibility == sky["visibility"]
    if signals:
        assert w.submit("keep the fog signals").kind != "order.rejected"
    return w


def _said(w, began=0):
    kinds = ("sail.within_hail", "hail.heard")
    return [e for e in list(w.log)[began:] if e.kind in kinds]


def test_in_a_fog_neither_ship_sees_the_other_and_nothing_is_said():
    w = _world()
    v = put(w, "Racoon", NEAR)
    w.run(61)
    assert not _said(w) and not v.hailed and not v.spoken
    told = w.submit("hail the Racoon: what ship is that?")
    assert told.kind == "order.rejected" and "Nothing in sight answers to" in told.text
    assert "hail_pending" not in w.ship.extra


def test_she_hears_our_bell_and_is_a_voice_and_no_more_till_she_is_seen():
    w = _world(signals=True)
    v = put(w, "Racoon", NEAR)
    w.run(61)
    (heard,) = _said(w)
    assert heard.kind == "hail.heard"
    words = heard.text.removeprefix("A voice hails us out of the fog, ")
    assert words != heard.text and words.endswith(": 'What ship is that?'.")
    assert not any(x in heard.text.lower() for x in ("brig", "racoon", "colours", "standing"))
    # whose it was is the record's, and is sent to nobody, by any key
    assert heard.data["id"] == v.id and "id" not in event_dict(heard)["data"]
    assert w.ship.extra["hail_pending"]["from"] == v.id  # and it may be answered
    began = len(w.log)
    w.game_scenario.sky = dict(CLEAR)
    w.run(61)
    (seen,) = _said(w, began)
    assert seen.kind == "sail.within_hail" and "British colours" in seen.text
    assert "She hails" not in seen.text
    w.run(120)
    assert len(_said(w, began)) == 1


def test_a_voice_out_of_the_fog_may_be_answered():
    w = _world(signals=True)
    put(w, "Racoon", NEAR)
    w.run(61)
    told = w.submit("say to her: the Amazon, of His Majesty")
    assert told.kind != "order.rejected", told.text


def test_on_a_clear_day_all_is_as_it_was():
    w = _world(CLEAR)
    put(w, "Racoon", NEAR)
    w.run(61)
    (line,) = _said(w)
    assert line.kind == "sail.within_hail"
    assert line.text.endswith("She hails: 'What ship is that?'.")


def test_a_ship_behind_the_land_within_hail_is_not_described(monkeypatch):
    from freesail.world.ships import Vessels
    from freesail.world.sight import SHUT_IN, WHOLE

    w = _world(CLEAR)
    v = put(w, "Racoon", NEAR)
    monkeypatch.setattr(Vessels, "look_for", lambda s, r, p, e, o, k=None: WHOLE if k else SHUT_IN)
    lines = w.vessels._promote_and_hail(w)
    (text,) = [t for _s, _k, t, _d in lines]
    assert text.startswith("A voice hails us from behind the land, ") and v.voice_heard


@pytest.mark.parametrize("signals", [False, True], ids=["silent", "our drum heard"])
def test_a_letter_is_not_lost_in_a_fog(signals):
    """Neither sees the other: her cutter keeps by the ship, and hails when she can."""
    w = _world(signals=signals)
    order(w, 'message: by a cutter from falmouth from the Admiral: "Return"')
    (cutter,) = [v for v in w.vessels.vessels if v.letter is not None]
    north = Position(w.position.lat_deg + 0.25 / 60.0, w.position.lon_deg)
    for _ in range(20):
        cutter.position = north  # two cables and a half off, and a cable's sight
        w.run(60)
    came = [e for e in w.log if "A letter from" in e.text]
    if signals:
        (voice,) = [e.text for e in _said(w)]
        assert voice.startswith("A voice hails us out of the fog, ")
        assert voice.endswith(": she has a letter for the ship.") and len(came) == 1
        return
    assert not came and not _said(w) and not cutter.done
    assert cutter.letter is not None and cutter.plan[0][0] == "to_ship"
    cutter.position = Position(w.position.lat_deg + 0.05 / 60.0, w.position.lon_deg)
    w.run(61)  # and seen, half a cable off
    assert [e.kind for e in _said(w)] == ["sail.within_hail"] and cutter.letter is None
    assert len([e for e in w.log if "A letter from" in e.text]) == 1


@pytest.mark.parametrize("road", ["checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS])
def test_a_game_saved_with_a_ship_unseen_within_hail_goes_on_the_same(tmp_path, road):
    w = _world()
    put(w, "Racoon", NEAR)
    w.run(61)
    assert not _said(w)
    path = tmp_path / "hail.json"
    replay.save_to_file(w, path)
    copy = (
        replay.load_report(path, ship_factory)[0]
        if road == "checkpoint"
        else replay.replay(replay.load_file(path), ship_factory, road=road)
    )
    for game in (w, copy):
        game.submit("keep the fog signals")
        game.run(300)
    assert [e.kind for e in _said(w)] == ["hail.heard"]
    assert [e.text for e in copy.log] == [e.text for e in w.log]
