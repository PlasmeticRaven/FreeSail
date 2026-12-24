"""A visitor ashore from another ship is himself still (carried fault 303, the play's reader on
67f16a90): by his own orders alone, which is all that a player or a model has.

The boats carry the right man since that fault's mend, and it uncovered the next: a player who said
`go ashore` aboard the ship he visited was taken, on the quay, for her captain, who got her under
way at the player's word; `come aboard` said that he was aboard already. A model at a visitor's
station was told that nobody was named there, and had no word that would bring him off."""

from __future__ import annotations

import pytest

from freesail.agents import Fake, Harness, SamplingPolicy, tools
from freesail.agents.agent import officer as officer_station
from freesail.agents.model import Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
from freesail.world import movement as M
from tests.test_between_hulls import _run_until
from tests.test_ports import CARRICK_ROAD, at_anchor_in


def at_falmouth():
    """The player's frigate and the Lynx, another, at anchor in Carrick Road."""
    w = at_anchor_in(CARRICK_ROAD, cargo={"purse_pounds": 10.0})
    e = w.world_order('ship: a frigate "Lynx" of Britain at 50 9.8 N 5 2.2 W, bound for Brest')
    assert e.data.get("result") == "done", e.text
    w.world_order('ship "Lynx": intent bound for Brest')
    K.station_world(w, "Lynx")
    lynx = w.vessels.find("Lynx").crew
    for words in ("furl all sail", "let go the best bower"):
        assert lynx.submit(words).kind != "order.rejected"
    _run_until(w, lambda: lynx.dealings.anchored, 0.5)
    assert lynx.dealings.in_port().id == "falmouth"
    return w, lynx


def typed(w, words: str):
    """A line typed at the page, by the page's own road (`ui.server.Driver.submit`)."""
    from freesail.ui.server import Driver

    d = Driver(w)
    d.hold()
    d.emit_snapshot = lambda *a, **k: None
    return d.submit(words)


@pytest.fixture
def player_on_the_quay():
    w, lynx = at_falmouth()
    me = w.people.captain
    # (by the World: at the page a ship whose name the deck has not had is not to be named)
    assert w.submit("send the boat to the Lynx with the captain").kind != "order.rejected"
    _run_until(w, lambda: str(me.hull) == lynx.id and not w.dealings.boat.away, 2.0)
    assert w.followed == lynx.id and "a visitor" in typed(w, "where am i").text
    assert typed(w, "go ashore").kind != "order.rejected"
    _run_until(w, lambda: me.where == "shore" and not lynx.dealings.boat.away, 3.0)
    return w, lynx, me


def test_the_player_ashore_from_a_ship_visited_gives_her_no_order(player_on_the_quay):
    w, lynx, me = player_on_the_quay
    hers = lynx.people.captain
    assert str(hers.hull) == lynx.id
    assert "ashore at Falmouth" in typed(w, "where am i").text
    for words in ("set the royals", "weigh", "beat to quarters"):
        e = typed(w, words)
        assert e.kind == "order.rejected" and "You are ashore at Falmouth" in e.text, e.text
    was = hers.where
    typed(w, "go to the cabin")
    assert hers.where == was
    assert typed(w, "come aboard").kind != "order.rejected"
    _run_until(w, lambda: me.aboard and not lynx.dealings.boat.away, 3.0)
    assert str(me.hull) == lynx.id and str(hers.hull) == lynx.id
    assert "a visitor" in typed(w, "where am i").text


def test_the_player_is_himself_in_the_boat_on_the_way(player_on_the_quay):
    w, lynx, me = player_on_the_quay
    typed(w, "come aboard")
    _run_until(w, lambda: me.where == "boat", 3.0)
    assert "boat" in typed(w, "where am i").text
    e = typed(w, "set the royals")
    assert e.kind == "order.rejected" and "You are in the boat" in e.text, e.text


@pytest.mark.parametrize("road", ["checkpoint", "replay"])
def test_saved_on_the_quay_he_is_himself_when_it_is_opened(player_on_the_quay, road, tmp_path):
    w, lynx, _me = player_on_the_quay
    path = replay.save_to_file(w, tmp_path / "quay.json")
    if road == "replay":
        path.with_suffix(".checkpoint").unlink()
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == road
    assert "ashore at Falmouth" in typed(copy, "where am i").text
    assert "You are ashore at Falmouth" in typed(copy, "weigh").text
    assert typed(copy, "come aboard").kind != "order.rejected"


def test_the_ship_he_visited_gone_his_own_ships_boat_brings_him_off(player_on_the_quay):
    w, lynx, me = player_on_the_quay
    lynx.dealings.in_port = lambda *a, **k: None  # she has sailed, and his own lies there still
    assert typed(w, "come aboard").kind != "order.rejected"
    _run_until(w, lambda: me.aboard, 3.0)
    assert str(me.hull) == str(me.home)


def test_a_model_visiting_goes_ashore_and_comes_off_by_its_own_orders():
    w, lynx = at_falmouth()
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    h = Harness(
        lynx,
        officer_station(policy, world=lynx),
        Fake([lambda last, turns: Reply()], loop=True),
    )
    h.start()
    him = lynx.stations.holder(h.station.name)
    M.put_aboard(w, him, w.own, "quarterdeck")
    assert h.visiting

    def order(text: str) -> str:
        return str(tools.call(h.world, h.station.name, "submit_order", {"text": text}))

    order("go ashore")
    _run_until(w, lambda: him.where == "shore" and not w.dealings.boat.away, 3.0)
    assert "ashore at Falmouth" in order("where am i")
    said = order("come aboard")
    assert "Nobody is named" not in said, said
    _run_until(w, lambda: him.aboard and not w.dealings.boat.away, 3.0)
    assert str(him.hull) == str(w.own.id) and "aboard the" in order("where am i")
    order("come aboard")
    _run_until(w, lambda: str(him.hull) == lynx.id, 3.0)
    assert not h.visiting and lynx.agents[h.station.name] is h


def test_a_ship_followed_from_the_quay_has_not_her_captains_voice(player_on_the_quay):
    """The lead's ruling, 24 December: the prompt is the player's own person's wherever he is, and
    to follow a ship is to look at her."""
    w, _lynx, me = player_on_the_quay
    e = w.world_order('ship: a brig "Fly" of Britain at 50 8 N 5 2 W, bound for Brest')
    assert e.data.get("result") == "done", e.text
    w.world_order('ship "Fly": intent bound for Brest')
    K.station_world(w, "Fly")
    w.follow("Fly")
    assert "ashore at Falmouth" in typed(w, "where am i").text
    assert "You are ashore at Falmouth" in typed(w, "set the courses").text
    assert typed(w, "come aboard").kind != "order.rejected"
    _run_until(w, lambda: me.aboard, 3.0)
    assert str(me.hull) == _lynx.id  # the ship he came ashore from, which lies there still


@pytest.mark.parametrize("which", ["landing", "fetching", "a waterman"])
def test_a_list_of_a_build_from_before_that_names_no_ship_finds_the_one_adrift(which):
    """The chart's reader's first should: saved with a visitor on the way to the shore or off it by
    a build that kept no ships in the boat's lists, it took the host's captain off his deck and left
    the visitor in no ship."""
    w, lynx = at_falmouth()
    him, mine = lynx.people.captain, w.people.captain
    M.put_aboard(w, him, w.own, "quarterdeck")
    out = M.go_ashore if which == "landing" else M.by_waterman
    out(w, him)
    if which == "fetching":
        _run_until(w, lambda: him.where == "shore", 3.0)
        M.come_aboard(w, him)
    boat = w.dealings.boat
    boat.people_of = boat.landing_of = boat.fetching_of = ()
    for job in w.dealings.jobs:
        job.payload.pop("of", None)
    ends = (lambda: him.aboard) if which == "fetching" else (lambda: him.where == "shore")
    _run_until(w, lambda: ends() and not w.dealings.boat.away, 3.0)
    assert str(mine.hull) == str(w.own.id) and mine.where != "shore"


def test_no_line_of_normal_play_follows_a_ship():
    """The other road to a captain's voice (nudge 494): the drivers' `follow` is a trial's tool,
    taken with its own switch or in an observed world. At the page and as an order it is refused.
    (The director's world order `follow` moves the drivers' eye, as it did.)"""
    w, lynx = at_falmouth()
    for line in ('follow "Lynx"', "follow the frigate"):
        try:
            typed(w, line)
        except Exception:  # noqa: BLE001  (refused by the driver itself)
            pass
        assert w.followed != lynx.id, line
    assert w.submit('follow "Lynx"').kind == "order.rejected" and w.followed != lynx.id
