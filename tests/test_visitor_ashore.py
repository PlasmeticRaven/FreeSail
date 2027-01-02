"""A visitor ashore from another ship is himself still (carried fault 303, the play's reader on
67f16a90): by his own orders alone, which is all that a player or a model has.

The boats carry the right man since that fault's mend, and it uncovered the next: a player who said
`go ashore` aboard the ship he visited was taken, on the quay, for her captain, who got her under
way at the player's word; `come aboard` said that he was aboard already. A model at a visitor's
station was told that nobody was named there, and had no word that would bring him off."""

from __future__ import annotations

import json

import pytest

from freesail.agents import Fake, Harness, SamplingPolicy, call, tools
from freesail.agents.agent import officer as officer_station
from freesail.agents.model import Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
from freesail.world import movement as M
from freesail.world.books import books_of
from freesail.world.signals import locker_of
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
    # and his prompt with him: she that had sailed took his orders at sea (both readers, a2ecafd4)
    assert "aboard the Amazon" in typed(w, "where am i").text
    hers = lynx.people.captain.where
    assert typed(w, "go below").kind != "order.rejected" and me.where == "cabin"
    assert lynx.people.captain.where == hers
    typed(w, "come on deck")
    assert me.where == "quarterdeck" and typed(w, "heave the log").kind != "order.rejected"
    assert "heave the log" in w.own.log.of_kind("order.accepted")[-1].text


@pytest.mark.slow
@pytest.mark.parametrize("who", ["seated as our officer", "the captain, following his own ship"])
def test_brought_off_by_his_own_ship_he_is_home_with_his_seat_and_in_the_record(who, tmp_path):
    """Package 138's reader on 312261d2. Seated as our officer, he visited the Lynx and went ashore
    from her; she sailed, and the Amazon's boat brought him home: he stood on her deck with his
    seat in the Lynx still, no person was the player's, and the record had his body in the Lynx.
    The captain the same way, where he follows his own ship from the quay."""
    from freesail.agents.seat import seat_player
    from freesail.world import knowledge

    w, lynx = at_falmouth()
    if who == "seated as our officer":
        seat = seat_player(w, "officer", door="browser")
        me, say = w.stations.holder(seat.station.name), seat.route
    else:
        me, say = w.people.captain, lambda words: typed(w, words)
    assert w.submit(f"send the boat to the Lynx with {me.name}").kind != "order.rejected"
    _run_until(w, lambda: str(me.hull) == lynx.id and not w.dealings.boat.away, 2.0)
    assert say("go ashore").kind != "order.rejected"
    _run_until(w, lambda: me.where == "shore" and not lynx.dealings.boat.away, 3.0)
    if who != "seated as our officer":
        w.follow("the ship")
    lynx.dealings.in_port = lambda *a, **k: None  # she has sailed
    assert say("come aboard").kind != "order.rejected"
    _run_until(w, lambda: me.aboard and not w.own.dealings.boat.away, 3.0)
    del lynx.dealings.in_port

    def at_home(g) -> None:
        his = knowledge.the_player(g)
        assert his is not None and his.name == me.name and str(his.hull) == str(g.players.id)
        assert g.his_body == str(g.players.id) and g.save()["player_in"] == str(g.players.id)
        seat = g.players.__dict__.get("player_seat")
        assert (seat is not None and not seat.visiting) is (who == "seated as our officer")
        assert g.hulls[lynx.id].__dict__.get("player_seat") is None

    at_home(w)
    path = tmp_path / "home.json"
    replay.save_to_file(w, path)
    at_home(replay.load_report(path, ship_factory)[0])


def test_her_boat_lost_his_own_ships_brings_him_off(player_on_the_quay):
    """The chart's reader's should on a2ecafd4: `come aboard` asked the one ship only. Every boat
    of hers lost (carried fault 682; old, one, which was all)."""
    from freesail.world.boats import boats_she_has, lose_boat

    w, lynx, me = player_on_the_quay
    while boats_she_has(lynx.ship):
        lose_boat(w, lynx, "stove")
    assert typed(w, "come aboard").kind != "order.rejected"
    _run_until(w, lambda: me.aboard, 3.0)
    assert str(me.hull) == str(me.home) and "aboard the Amazon" in typed(w, "where am i").text


def test_a_model_home_by_its_own_ships_boat_has_its_own_station():
    """The same road for a model: it was aboard its own ship, and its station in the other."""
    w, lynx = at_falmouth()
    h, him, order = _her_officer(lynx)
    M.put_aboard(w, him, w.own, "quarterdeck")
    order("go ashore")
    _run_until(w, lambda: him.where == "shore" and not w.dealings.boat.away, 3.0)
    w.dealings.in_port = lambda *a, **k: None  # the ship visited has sailed
    order("come aboard")
    _run_until(w, lambda: him.aboard, 3.0)
    assert str(him.hull) == lynx.id and not h.visiting and lynx.agents[h.station.name] is h
    assert order("where am i") == "Where am i: aboard the Lynx, on the deck."
    order("go to the quarterdeck")
    assert him.where == "quarterdeck"


def _her_officer(hull):
    """A model at a hull's officer's station: (the harness, its person, its orders' road)."""
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    h = Harness(
        hull,
        officer_station(policy, world=hull),
        Fake([lambda last, turns: Reply()], loop=True),
    )
    h.start()

    def order(text: str) -> str:
        return str(tools.call(h.world, h.station.name, "submit_order", {"text": text}))

    return h, hull.stations.holder(h.station.name), order


# What was her captain's word from a visitor's mouth, and done (carried fault 343, and what the
# search it asked for found beside it)
HER_CAPTAINS = (
    'standing order "w": every glass then weigh',
    "standing orders",
    "belay all standing orders",
    "you may tack ship",
    "you may not set the royals",
    "I have the deck",
    "you have the deck",
    "stand down the officer",
    "resume the officer",
    "dress ship",
    "hoist the colours",
    "haul down the colours",
    "show the private signal",
    "captain: carry on",
    # her book, by another door (two readers of the sixth, nudge 517)
    'draft a book "n": standing order "w": every glass then weigh',
    'draft a book "n": mind the wind',
    'post the book "n"',
    'give the book "n" to the boat',
    'belay "q"',
    "buy 1 ton of coal",
    "enter five men",
    "short allowance",
    "take in twenty tons of water",
    "heave the lead",
    "set the reckoning to 50 N 5 W",
    "cut the boat adrift",
    "weigh",
    # what tells the fleet that she has read an order (nudge 520)
    "answer the signal",
    "repeat the signal",
)


@pytest.mark.parametrize("ashore", [False, True], ids=["aboard her", "on the quay"])
def test_a_visitor_has_not_her_captains_voice_by_her_book_nor_her_stations(ashore):
    """The lead's ruling: nothing in normal play gives anyone another ship's captain's voice. A
    visitor was refused "weigh", and wrote it in her book, and she weighed at the half-hour; he took
    the deck from her officer, gave him leave, and stood him down."""
    w, lynx = at_falmouth()
    h, _him, _order = _her_officer(lynx)
    me = w.people.captain
    lynx.submit('draft a book "n": standing order "z": every glass then weigh')
    lynx.submit('standing order "q": every glass then trim the sails')  # belayed by its bare name
    w.submit("send the boat to the Lynx with the captain")
    _run_until(w, lambda: str(me.hull) == lynx.id and not w.dealings.boat.away, 2.0)
    if ashore:
        typed(w, "go ashore")
        _run_until(w, lambda: me.where == "shore" and not lynx.dealings.boat.away, 3.0)

    def had_she():
        books = [(b.title, b.mark) for b in books_of(lynx).items]
        return (h.agent.has_deck, h.agent.released, len(lynx.standing.book.rules), books)

    had = had_she()
    for line in HER_CAPTAINS:
        e = typed(w, line)
        assert e.kind == "order.rejected", (line, e.text)
        assert "visitor" in e.text or "ashore at" in e.text, (line, e.text)
    assert had == had_she()
    assert typed(w, "the books").kind == "query.books" and typed(w, "how am i").text
    if ashore:
        for line in ("say good day", "tell the officer to weigh", "ask the officer how she heads"):
            e = typed(w, line)
            assert (
                e.kind == "order.rejected" and "too far off for anybody aboard the Lynx" in e.text
            )
        for line in (
            "go to the market",
            "the places ashore",
            "go to the quay",
            "the wind",
        ):
            assert typed(w, line).kind != "order.rejected", line
        assert "visitor" not in typed(w, "hire a waterman").text  # her purse is empty, no more
        assert typed(w, "come aboard").kind != "order.rejected"
        return
    # he speaks to her officer in his own name, and it is no leave; and hails and signals as ever
    said = typed(w, "tell the officer to set the royals").text
    assert said.startswith("Captain Bowen, a visitor of the Amazon, on the quarterdeck, to the")
    assert not tools.told_order(lynx, h.station.name, "set the royals")
    assert typed(w, "make the signal to chase").kind != "order.rejected"
    # he in his own ship, and her own captain at her own prompt, as before
    M.put_aboard(w, me, M.hull_of(w, me.home), "quarterdeck")
    assert typed(w, 'standing order "w": every glass then trim the sails').kind == "standing.given"
    assert lynx.submit("tell the officer to set the royals").kind != "order.rejected"
    assert tools.told_order(lynx, h.station.name, "set the royals")
    # a visitor's word to her officer with nobody at the station is kept in his own name too
    M.put_aboard(w, me, lynx, "quarterdeck")
    h.stand_down("to rest", by="its own word")
    said = typed(w, "tell the officer to set the topsails").text
    assert said.startswith("Captain Bowen, a visitor of the Amazon") and "are kept" in said, said


@pytest.mark.parametrize("who", ["a visitor", "her own captain"])
def test_a_visitors_signal_is_to_his_own_ship_and_no_consort_of_hers_obeys_it(who):
    """The play reader on d0ee5acf, and the lead's ruling (nudge 524): the player, a visitor in the
    Lynx, made the signal to weigh, and the Swift, under the Lynx's orders, weighed."""
    w, lynx = at_falmouth()
    w.world_order('ship: a cutter "Swift" of Britain at 50 9.7 N 5 2.3 W, bound for Brest')
    w.world_order('ship "Swift": intent bound for Brest')
    K.station_world(w, "Swift")
    swift = w.vessels.find("Swift")
    assert w.world_order('ship "Swift": under the orders of the Lynx').data["result"] == "done"
    w.run(300)
    amazon = str(w.people.captain.home)
    if who == "a visitor":
        M.put_aboard(w, w.people.captain, lynx, "quarterdeck")
        assert typed(w, "make the signal to weigh").kind != "order.rejected"
        said = " ".join(e.text for e in lynx.log.all()[-6:])
        assert "to the Amazon alone by her pennants" in said
        assert [h.to for h in locker_of(lynx.ship).flying if h.book == "numerary"] == [amazon]
    else:
        assert lynx.submit("make the signal to weigh").kind != "order.rejected"
    before = len(swift.crew.log.all())
    w.run(600)
    # she lies to no anchor, and says so where she would weigh
    obeyed = [e.text for e in swift.crew.log.all()[before:] if "Could not weigh" in e.text]
    assert bool(obeyed) is (who == "her own captain"), obeyed


def test_a_visitor_hauls_down_his_own_signal_and_not_hers():
    w, lynx = at_falmouth()
    assert lynx.submit("make the signal to weigh").kind != "order.rejected"
    w.run(120)
    M.put_aboard(w, w.people.captain, lynx, "quarterdeck")
    e = typed(w, "haul down the signal")
    assert e.kind == "order.rejected" and "her own are her captain's" in e.text, e.text
    typed(w, "make the signal to anchor")
    w.run(120)

    def made():
        return [h.meaning for h in locker_of(lynx.ship).flying if h.book == "numerary"]

    hers = made()[:1]
    assert len(made()) == 2
    assert typed(w, "haul down the signal").kind != "order.rejected"
    assert made() == hers


def test_a_file_of_orders_is_told_by_those_that_were_taken(tmp_path):
    """ "Read 42 standing orders" was said to a visitor, and none was in her book."""
    from freesail.ui.console import read_standing_orders

    path = tmp_path / "two.orders"
    path.write_text(
        'standing order "a": every glass then trim the sails\n'
        'standing order "b": every glass then heave the log\n',
        encoding="utf-8",
    )
    w, lynx = at_falmouth()
    assert read_standing_orders(w, str(path)) == 2
    M.put_aboard(w, w.people.captain, lynx, "quarterdeck")
    assert read_standing_orders(lynx, str(path)) == 0 and not lynx.standing.book.rules


def test_whom_the_one_place_takes_for_a_visitor(player_on_the_quay):
    """The lead's list (nudge 527). A visitor, on the quay and in her boat; and none of these: her
    own captain, his own ship's passenger, a captive, whose prisoner's words are his own."""
    from freesail.agents.seat import seat_player
    from tests import test_captive as C

    def is_a_visitor(w) -> bool:
        return M.visitor_at_prompt(w.ship) is not None

    def refused(w, words: str = "weigh") -> str:
        e = typed(w, words)
        assert e.kind == "order.rejected", e.text
        return e.text

    w, lynx, me = player_on_the_quay
    assert is_a_visitor(w) and "you give no order in her" in refused(w)  # a man on the quay
    typed(w, "come aboard")
    _run_until(w, lambda: me.where == "boat", 3.0)
    assert is_a_visitor(w) and "You are in the boat" in refused(w)  # in her boat
    M.put_aboard(w, me, lynx, "quarterdeck")
    said = refused(w)
    assert is_a_visitor(w) and "a visitor gives no order of her deck" in said  # aboard her
    assert f"ask {lynx.people.captain.name}" in said
    M.put_aboard(w, me, M.hull_of(w, me.home), "quarterdeck")
    assert not is_a_visitor(w) and typed(w, "heave the lead").kind != "order.rejected"
    # a passenger in his own ship is refused by his station, and not as a visitor
    seat = seat_player(w, "passenger", door="browser")
    assert "visitor" not in seat.route("weigh").text
    # a captive is no visitor to the ship that took him, he nor any of his people
    w, enemy = C._struck_to_a_crewed_frigate()
    for words in ("steer west", 'post the book "n"', "weigh", "strike the colours"):
        told = w.submit(words).text
        assert "a prisoner aboard" in told and "visitor" not in told, told


def test_her_own_captain_does_his_ships_business_from_the_quay():
    """The lead's question of the one place (nudge 520): what keeps a visitor from her book shuts no
    chandler's door to her own captain."""
    w, _lynx = at_falmouth()
    me = w.people.captain
    typed(w, "go ashore")
    _run_until(w, lambda: me.where == "shore" and not w.dealings.boat.away, 3.0)
    for line, kind in (
        ("take in twenty tons of water", "yard.demanded"),
        ("go to the market", "person.moved"),
        ("buy 1 ton of coal", ""),
        ("enter two men", ""),
        ('draft a book "n": mind the wind', "book.drafted"),
        ("go to the quay", "person.moved"),
        ("come aboard", ""),
    ):
        e = typed(w, line)
        assert e.kind != "order.rejected" and kind in ("", e.kind), (line, e.kind, e.text)


def test_her_own_captain_gives_no_order_of_her_deck_from_the_quay():
    """The other side of the line (nudge 522): nobody aboard hears him from there."""
    w, _lynx = at_falmouth()
    me = w.people.captain
    typed(w, "go ashore")
    _run_until(w, lambda: me.where == "shore" and not w.dealings.boat.away, 3.0)
    for line in (
        "heave the lead",
        "heave the log",
        "set the reckoning to 50 N 5 W",
        "short allowance",
        "whole allowance",
        "cut the boat adrift",
        "make her out",
        "weigh",
    ):
        e = typed(w, line)
        assert e.kind == "order.rejected" and "You are ashore at Falmouth" in e.text, e.text


@pytest.mark.parametrize("brings", ["come aboard", "hire a waterman"])
def test_from_the_quay_her_captain_leaves_no_order_for_later_and_tells_her_people_nothing(brings):
    """The play's reader on 24eda90b (nudge 540): `weigh` was refused him there, and "every glass
    then weigh" was entered in her book, and she sailed without him. The same of a sheet posted, and
    of every word to her people: "you may weigh", "I have the deck"."""
    w, _lynx = at_falmouth()
    me = w.people.captain
    assert (
        typed(w, 'standing order "keep": every glass then heave the lead').kind == "standing.given"
    )
    typed(w, "go ashore")
    _run_until(w, lambda: me.where == "shore" and not w.dealings.boat.away, 3.0)
    for line in (
        'standing order "w": every glass then weigh',
        'belay standing order "keep"',
        'resume standing order "keep"',
        'strike standing order "keep"',
        "belay all standing orders",
        'post the book "n"',
        "tell the officer of the watch to weigh",
        "ask the officer of the watch how she lies",
        "you may weigh",
        "you may work the ship",
        "you have the deck",
        "I have the deck",
    ):
        e = typed(w, line)
        assert e.kind == "order.rejected" and "her orders are given aboard" in e.text, e.text
    # what he entered aboard stands and is done, and he may read it, and draft what he will
    assert '"keep"' in typed(w, "standing orders").text
    assert typed(w, 'draft a book "n": every glass then weigh').kind == "book.drafted"
    w.run(1860)
    assert "never fired" not in typed(w, "standing orders").text
    # ...and either road brings him off, to give her orders again
    assert typed(w, brings).kind != "order.rejected"
    _run_until(w, lambda: me.aboard, 3.0)
    assert typed(w, 'strike standing order "keep"').kind == "standing.struck"


def test_a_visiting_model_posts_no_sheet_and_its_questions_are_its_own():
    """The chart's reader on f88509f7: a visiting model whom its own captain had told "to weigh"
    could post a sheet in the other ship's book; and a visitor's question reached a model as her
    captain's."""
    w, lynx = at_falmouth()
    h, him, order = _her_officer(lynx)
    lynx.submit(f"tell the {h.station.name} to weigh")
    M.put_aboard(w, him, w.own, "quarterdeck")
    for line in (
        'draft a book "n": standing order "w": every glass then weigh',
        'post the book "n"',
        "weigh",
    ):
        assert "Order not carried out" in order(line) or "refused" in order(line), order(line)
    assert not books_of(w).items and not w.standing.book.rules
    # the player visits her officer, and asks
    M.put_aboard(w, him, lynx, "quarterdeck")
    me = w.people.captain
    w.submit("send the boat to the Lynx with the captain")
    _run_until(w, lambda: str(me.hull) == lynx.id and not w.dealings.boat.away, 2.0)
    e = typed(w, f"ask the {h.station.name} how she heads")
    assert e.text.startswith("Captain Bowen, a visitor of the Amazon"), e.text
    asked = str(h.agent.question or h.agent.question_text or e.text)
    assert "a question from the captain" not in str(h.agent.question_reason), asked


def test_a_man_an_older_build_left_in_no_boat_is_aboard_his_ship_when_the_save_is_opened(tmp_path):
    """The chart's reader's second should: the old fault left him "in the boat" with no boat that
    had him, and every word was refused him. The load puts him aboard his own ship, and says so; a
    man whom a boat has is left in her."""
    w, _lynx = at_falmouth()
    me = w.people.captain
    me.aboard, me.where = False, "boat"
    path = tmp_path / "adrift.json"
    replay.save_to_file(w, path)
    copy, report = replay.load_report(str(path), ship_factory)
    assert report.how == "checkpoint", report.words
    assert any("Captain Bowen was in no boat and no ship" in x for x in report.words), report.words
    assert copy.people.captain.aboard and str(copy.people.captain.hull) == str(copy.own.id)
    assert "aboard the Amazon" in typed(copy, "where am i").text
    M.by_waterman(copy, copy.people.captain)
    assert not M.in_no_boat_at_load(copy)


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


# ---------------------------------------------------------------------------
# A station let go, and its man home from the shore (the code reader on f8be637e; nudge 509)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("build", ["this one", "one of before"])
def test_a_station_let_go_ashore_is_his_again_at_home_by_every_road(build, monkeypatch, tmp_path):
    """The director's `person:` from the shore put a man aboard without his station, which was moved
    as it was taken again; a game loaded by its acts did not make that move: both ships' logs
    parted, his seat was let go in the other ship, and "Mr Newton, you have the deck" was lost. He
    comes home by the one road now; and the move at the seating, which a game of before still wants,
    is an act of the station's own ("one of before": nothing follows him as he comes)."""
    if build == "one of before":
        monkeypatch.setattr(M, "_what_he_let_go_follows", lambda *a: None)
    w, lynx = at_falmouth()
    gone: list[int] = []

    def ashore(last, turns):
        # his own orders, in his own transcript: ashore as soon as he is aboard the other
        if gone or "a visitor" not in str(last):
            return Reply()
        gone.append(1)
        return Reply(calls=[call("submit_order", text="go ashore")])

    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    h = Harness(lynx, officer_station(policy, world=lynx), Fake([ashore], loop=True))
    h.start()
    him, name = lynx.stations.holder(h.station.name), h.station.name
    w.world_order(f'ship "Lynx": order send the boat to the Amazon with {him.name}')
    _run_until(w, lambda: him.where == "shore" and not w.dealings.boat.away, 3.0)
    h.door_act("stand_down", "to rest", "its own word")
    e = w.world_order(f"person: {him.name} comes aboard the Lynx")
    assert e.data.get("result") == "done", e.text
    w.run(60)
    assert str(him.hull) == lynx.id
    # home with him, let go as it is (the local reader: no test held it for this build's own road)
    assert h.world is (lynx if build == "this one" else w.own)
    h.reseat(Fake([lambda last, turns: Reply()], loop=True), identity="another", door="mcp")
    w.run(60)
    assert h.world is lynx and not h.visiting and lynx.agents[name] is h
    w.world_order(f'ship "Lynx": order {him.name}, you have the deck')
    w.run(60)
    path = tmp_path / "home.json"
    replay.save_to_file(w, path)
    games = {"checkpoint": replay.load_report(path, ship_factory)[0]}
    data = json.loads(path.read_text(encoding="utf-8"))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        games[road] = replay.replay(data, ship_factory, road=road)
    for road, g in games.items():
        there = g.hulls[lynx.id]
        assert g.log.digest() == w.log.digest(), road
        assert there.log.digest() == lynx.log.digest(), road
        assert not there.agents[name].visiting, road
        assert there.agents[name].agent.has_deck is h.agent.has_deck, road


def test_our_own_officers_station_let_go_ashore_comes_home_with_him():
    """The local reader on d0ee5acf: the same for the player's own ship's man; no test held it."""
    w, lynx = at_falmouth()
    h = Harness(
        w.own,
        officer_station(SamplingPolicy.in_lockstep(300, "notable", "urgent"), world=w.own),
        Fake([lambda last, turns: Reply()], loop=True),
    )
    h.start()
    him = w.stations.holder(h.station.name)
    M.put_aboard(w, him, lynx, "quarterdeck")
    assert h.visiting and h.world is lynx
    him.aboard, him.where, him.port = False, "shore", w.dealings.nearest()[0].id
    h.stand_down("to rest", by="its own word")
    e = w.world_order(f"person: {him.name} comes aboard")
    assert e.data.get("result") == "done", e.text
    assert him.aboard and str(him.hull) == w.own.id
    assert h.world is w.own and not h.visiting and w.own.agents["officer of the watch"] is h


@pytest.mark.parametrize("ends", ["it leaves for good", "it holds the station still"])
def test_whoever_took_a_dead_seat_in_an_older_game_is_not_forgotten_by_its_acts(ends, monkeypatch):
    """The journals' reader on d0ee5acf (nudge 529), older than the line. Before carried fault 318
    was mended a station let go abroad stayed there when its man went home, and a third model could
    be seated in it. By its acts the seat goes home with the man, as is right, and the acts written
    under its old name in the other ship fell away unsaid: a model that had left for good might be
    seated again, and one that held the station was not at it."""
    from freesail.agents.harness import seating
    from freesail.core import acts

    w, lynx = at_falmouth()
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    h = Harness(
        lynx,
        officer_station(policy, world=lynx),
        Fake([lambda last, turns: Reply()], loop=True),
    )
    h.model_name, h.door = "the first", "runner"
    h.start()
    him, name = lynx.stations.holder(h.station.name), h.station.name
    w.world_order(f'ship "Lynx": order send the boat to the Amazon with {him.name}')
    _run_until(w, lambda: str(him.hull) == w.own.id, 3.0)
    h.door_act("stand_down", "to rest", "its own word")
    with monkeypatch.context() as older:
        older.setattr(M, "_what_he_let_go_follows", lambda *a: None)
        older.setattr(acts, "with_its_person", lambda *a: None)
        w.world_order(f"person: {him.name} comes aboard the Lynx")
        assert str(him.hull) == lynx.id and h.world is w.own  # the dead seat
        h.reseat(Fake([lambda last, turns: Reply()], loop=True), identity="the third", door="mcp")
        w.run(60)
        if ends == "it leaves for good":
            h.door_act("leave", "enough", "the opt_out tool", final=True)
        w.run(60)
        data = json.loads(json.dumps(w.save()))
    copy = replay.replay(data, ship_factory, road=replay.BY_ACTS)
    there = copy.hulls[lynx.id]
    seat = there.agents[name]
    assert not seat.visiting and seat.model_name == "the third" and seat.agent.seatings == 2
    if ends == "it leaves for good":
        assert seat.agent.released and not seating(there, name, "the third").ok
        assert not seating(copy, "master", "the third").ok
        assert seating(there, name, "another").ok
    else:
        assert not seat.agent.released


def test_a_station_let_go_ashore_comes_home_in_his_own_ships_boat():
    """The other road from the shore, by the function alone: no order of a man let go sends it."""
    w, lynx = at_falmouth()
    h, him, order = _her_officer(lynx)
    M.put_aboard(w, him, w.own, "quarterdeck")
    order("go ashore")
    _run_until(w, lambda: him.where == "shore" and not w.dealings.boat.away, 3.0)
    h.stand_down("to rest", by="its own word")
    lynx.dealings.fetch_person(him)
    _run_until(w, lambda: him.aboard, 3.0)
    assert h.world is lynx and not h.visiting and h.agent.released


def test_a_seat_held_is_alive_at_home_when_the_director_brings_its_man_off_the_shore():
    """The code reader on efd4f2fb, older than it: his station held still, he was home and his seat
    was dead in the ship he had visited: "no people are kept: the ship is not in a world"."""
    w, lynx = at_falmouth()
    h, him, order = _her_officer(lynx)
    M.put_aboard(w, him, w.own, "quarterdeck")
    order("go ashore")
    _run_until(w, lambda: him.where == "shore" and not w.dealings.boat.away, 3.0)
    e = w.world_order(f"person: {him.name} comes aboard the Lynx")
    assert e.data.get("result") == "done", e.text
    assert str(him.hull) == lynx.id and not h.visiting and lynx.agents[h.station.name] is h
    assert "no people are kept" not in order("where am i")
    assert "You are on the quarterdeck already" in order("go to the quarterdeck")


@pytest.mark.parametrize("where", ["aboard her", "on the quay from her"])
def test_a_visitor_eats_and_sleeps_in_his_own_body_and_not_in_her_captains(where):
    """Carried fault 365, the play's reader on 24eda90b: the player, a visitor aboard the Lynx,
    typed `sleep`, and Captain Pope went to the cabin; `eat` fed Captain Pope; and the same from the
    quay."""
    from tests.test_people import _behind

    w, lynx = at_falmouth()
    me, hers = w.people.captain, lynx.people.captain
    M.put_aboard(w, me, lynx, "quarterdeck")
    if where == "on the quay from her":
        typed(w, "go ashore")
        _run_until(w, lambda: me.where == "shore" and not lynx.dealings.boat.away, 3.0)
    assert typed(w, "how am i").kind != "order.rejected"
    _behind(w, me.needs, awake=20)
    before = hers.where
    said = typed(w, "how am i").text
    assert f"the deck {hers.name}'s" in said and "the deck yours" not in said, said
    for line in ("eat", "drink", "sleep"):
        assert typed(w, line).kind != "order.rejected", line
    w.run(5)
    mine = me.needs
    assert mine.by_hand and mine.asleep == "below" and mine.ate and mine.drank
    assert hers.where == before
    assert not getattr(getattr(hers, "needs", None), "by_hand", False)
    # at home again his own ship keeps them, and the other has no hand in it
    typed(w, "say good morning")  # his next order wakes him
    M.put_aboard(w, me, w.players, "quarterdeck")
    w.run(5)
    assert me.needs.by_hand and not me.needs.asleep


def test_a_visiting_model_sleeps_and_his_own_ship_does_not_wake_him():
    """...and by the same rule: his own ship's routine, which had him no longer among its stations,
    let him go each second and so woke him, as the ship he was in took him in hand."""
    from tests.test_people import _behind

    w, lynx = at_falmouth()
    glass = Reply(calls=[call("stand_by", until="a glass")])
    sleep = Reply(calls=[call("stand_by", until="asleep below until called")])
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    h = Harness(w.own, officer_station(policy, world=w.own), Fake([glass, glass], when_done=sleep))
    h.start()
    him = w.stations.holder(h.station.name)
    M.put_aboard(w, him, lynx, "quarterdeck")
    w.run(120)
    assert him.needs.by_hand
    _behind(w, him.needs, awake=20)
    _run_until(w, lambda: him.needs.asleep, 1.0)
    assert h.visiting and him.needs.by_hand and him.needs.asleep == "below"
    was = him.needs.awake_h
    for _ in range(3):
        w.run(61)
        assert him.needs.by_hand and him.needs.asleep == "below"
    assert him.needs.awake_h < was


# Things of each kind that an order may be of, so that every phrase of the vocabulary is said whole
# (`_every_order`); an order of a kind that is not here is said alone
SAID_OF = {
    "sail": ("the jib", "the royals"),
    "yards": ("the yards square", "the main yard"),
    "line": ("the main sheet", "the fore braces"),
    "anchor": ("", "the best bower", "2 cables"),
    "heading": ("west",),
    "points": ("two points",),
    "glass": ("her", "the ship", "the frigate"),
    "navigation": ("", "the Lizard", "2 knots", "50 N 5 W", "the frigate"),
    "damage": ("", "the main topmast"),
    "gunnery": ("", "the frigate"),
    "signals": ("", "to chase"),
    "station": ("", "the officer of the watch to weigh", "tack ship"),
    "standing": ("", '"w": every glass then weigh', '"keep"'),
    "book": ("", '"n"', '"n": mind the wind'),
    "person": ("", "the quay", "the market", "Mr Pearce"),
    "port": ("", "twenty tons of water", "1 ton of coal", "two men", "to the Lynx"),
    "prize": ("", "the frigate"),
    "wreck": ("the main topmast",),
    "command": ("the frigate",),
    "boat": ("", "the frigate"),
    "free": ("the letter",),
    "reading": ("the frigate",),
}


# Of the orders that are not the deck's, those that are the ship's all the same, and are refused
# from the shore and from the boat: by what each is of, its verbs, or None for all. EACH IS RULED
# ON: one that is not here, nor among what a man does himself (`movement.HIS_OWN_ANYWHERE` and the
# two after it), is refused with nobody having asked whose it is.
GEAR = ("trawl", "nets", "seine", "gear")
HERS: dict[str, set[str] | None] = {
    "allowance": None,
    "boat": {
        "cut the boat adrift",
        "tow her with the boat",
        "veer the boat astern",
        "hoist in the boat",
    },
    "book": {"post the book", "give the book"},  # into her standing orders; to her boat's crew
    "command": {"transfer"},
    "driver": {"read the standing orders from"},
    "fishing": {f"shoot the {gear}" for gear in GEAR}
    | {f"haul the {gear}" for gear in GEAR}
    | {"set the lines", "haul the lines"},
    "glass": None,
    "navigation": None,
    "person": {"call the captain", "send for", "ask the pilot"},
    "port": {
        "send the boat",
        "hail the pilot",
        "let the pilot take her in",
        "let the pilot take her out",
        "i have the conn",
    },
    "prize": {
        "take possession of",
        "take the prisoners aboard",
        "burn the prize",
        "scuttle the prize",
    },
    "standing": None,
    "station": None,  # to one ashore with him a word is let by the man, not by the verb
}


def test_every_order_refused_from_the_shore_is_ruled_the_ships():
    """Nudge 631: "say to the court" was refused to a captain on his trial, since what a man does
    himself is listed and nobody had listed it: too far off for anybody aboard to hear him. The test
    of every order after this one looks for what is let by and should not be; this for the other."""
    from freesail.orders.vocabulary import load_vocabulary

    vocab, owns = (
        load_vocabulary(),
        (
            M.HIS_OWN_ANYWHERE,
            M.HIS_OWN_ASHORE,
            M.HIS_OWN_IN_THE_BOAT,
        ),
    )
    unruled = []
    for verb, spec in vocab.verbs.items():
        of = "query" if verb in vocab.readings else str(spec.object or "")
        his = any(of in own and (own[of] is None or verb in own[of]) for own in owns)
        hers = M.is_deck_order(verb, of) or (of in HERS and (HERS[of] is None or verb in HERS[of]))
        if his == hers and of not in ("standing", "station"):  # both, or neither
            unruled.append((of, verb))
    assert not unruled, unruled


@pytest.mark.slow
@pytest.mark.parametrize("where", ["shore", "boat"])
def test_a_word_to_a_man_who_is_there_with_him_is_no_order_of_the_ship(where):
    """The search nudge 631 asked for: on the quay with his officer beside him he was told that he
    was too far off for anybody aboard to hear. To the officer still aboard he is, from the quay and
    from the boat; to the court he speaks if one sits; and a command is taken aboard her."""
    w, _lynx = at_falmouth()
    me = w.people.captain
    by, far = w.people.find("Mr Pearce"), w.people.find("the master")
    assert by is not me and far is not me and by is not far
    typed(w, "go ashore")
    _run_until(w, lambda: me.where == where and M.out_of_hearing(w.ship) is not None, 3.0)
    by.aboard, by.where, by.port = False, me.where, getattr(me, "port", None)
    for line in (f"tell {by.name} to mind the boat", f"say to {by.name}: mind the boat"):
        e = w.submit(line)
        assert "too far off" not in e.text and e.kind != "order.rejected", e.text
    assert "too far off" not in w.submit(f"ask {by.name} how the wind is").text
    e = w.submit(f"tell {far.name} to weigh")
    assert e.kind == "order.rejected" and "too far off for anybody aboard" in e.text, e.text
    if where == "shore":
        assert "No court martial sits" in w.submit("say to the court: I did my duty").text
    assert "too far off" not in w.submit("take command of the Lynx").text


def _every_order() -> list[str]:
    from freesail.orders.vocabulary import load_vocabulary

    vocab, out = load_vocabulary(), []
    for phrase, verb in vocab.phrase_to_verb.items():
        kind = str(vocab.verbs[verb].object or "none")
        out += [f"{phrase} {of}".strip() for of in SAID_OF.get(kind, ("",))]
    return out


@pytest.mark.slow
@pytest.mark.parametrize("where", ["shore", "boat"])
def test_of_every_order_there_is_a_man_out_of_hearing_has_only_what_he_does_himself(where):
    """The lead's must of nudge 561, and its test: no list of what is forbidden, which lacks the
    next one. "Make her out" was refused from the quay, and "the glass on her" was not; nor were
    the fix, the reckoning worked and the azimuth; and from the boat her people were put on short
    allowance. Every phrase of the vocabulary is said from the quay and from the boat away: what is
    not refused is this, and each is a thing a man does where he stands."""
    from freesail import orders as O
    from freesail.orders.errors import OrderError

    w, _lynx = at_falmouth()
    me = w.people.captain
    typed(w, "go ashore")
    _run_until(w, lambda: me.where == where and M.out_of_hearing(w.ship) is not None, 3.0)
    let, refused = set(), 0
    for line in _every_order():
        try:
            O._refuse_by_who_and_where(w.ship, line)
        except OrderError as e:
            refused += 1
            assert "You are " in str(e), (line, str(e))
            continue
        verb, of = O._whose_order(w.ship, line)
        if verb and of not in ("query", "reading", "needs", "free"):
            let.add((of, verb))
    assert refused > 1500, refused
    his = {of: verbs for of, verbs in M.HIS_OWN_ANYWHERE.items() if verbs is not None}
    here = M.HIS_OWN_ASHORE if where == "shore" else M.HIS_OWN_IN_THE_BOAT
    assert not {x for x in let if x[1] not in (his.get(x[0], set()) | here.get(x[0], set()))}, let
    of_hers = {"navigation", "allowance", "glass", "sail", "anchor", "signals", "gunnery", "none"}
    assert not {x for x in let if x[0] in of_hers}, let
    # what is his is done
    water = "take in twenty tons of water"
    business = [("enter two men", "crew.entering"), (water, "yard.demanded")]
    for line, kind in (
        ("where am i", ""),
        ("eat", "needs.answer"),
        ("say all is well", "agent.spoke"),
        ('draft a book "n": mind the wind', "book.drafted"),
        ("standing orders", "query.standing_orders"),
        ("the places ashore", "query.places"),
        *(business if where == "shore" else ()),
    ):
        e = typed(w, line)
        assert e.kind != "order.rejected" and kind in ("", e.kind), (line, e.text)
    if where == "boat":
        for line, _kind in business:
            assert typed(w, line).kind == "order.rejected"
    for line in (
        "the glass on the frigate",
        "take a fix",
        "work up the reckoning",
        "short allowance",
        "allow no set",
        "observe an azimuth",
        "heave the lead",
        "sound the well",
        "weigh",
        "set the reckoning to 50 N 5 W",
        "make her out",
        'post the book "n"',
    ):
        e = typed(w, line)
        assert e.kind == "order.rejected" and "You are " in e.text, (line, e.text)


@pytest.mark.slow
def test_a_visitor_asleep_is_woken_by_the_ship_he_is_in_and_by_no_line_of_his_own():
    """Where the sleep's line meets the visitor's: an urgent line wakes a player asleep (carried
    fault 314), and a visitor sleeps in his own body aboard the ship he visits (fault 365). It is
    her deck's alarm that wakes him, and not his own ship's, whom he cannot hear."""
    w, lynx = at_falmouth()
    me = w.people.captain
    w.submit("send the boat to the Lynx with the captain")
    _run_until(w, lambda: str(me.hull) == lynx.id and not w.dealings.boat.away, 2.0)
    lynx.needs.listeners.append(lambda e: None)
    typed(w, "how am I")
    me.needs.awake_h = 20.0
    assert typed(w, "sleep").kind == "needs.answer" and me.needs.asleep
    assert str(w.players.id) == me.home != lynx.id
    w.players.record("urgent", "land.close", "Breakers right ahead!")
    assert me.needs.asleep
    lynx.record("notable", "sail.sighted", "Sail ho!")
    assert me.needs.asleep
    lynx.record("urgent", "land.close", "Breakers right ahead!")
    assert not me.needs.asleep and me.where == "quarterdeck" and str(me.hull) == lynx.id


def test_a_visitor_aboard_a_ship_whose_captain_a_model_holds_eats_drinks_and_sleeps():
    """The play's reader on de02c661 (nudge 568): "At the prompt you are the owner, not the captain,
    while a model holds the captain's station": twelve hours aboard a consort, and the player came
    home thirsty and hungry. A visitor is no holder of her captain's station, whoever has it."""
    from freesail.agents.agent import captain as captain_station
    from tests.test_people import _behind

    w, lynx = at_falmouth()
    me, hers = w.people.captain, lynx.people.captain
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    stands_by = Reply(calls=[call("stand_by", until="eight bells")])
    model = Fake([lambda last, turns: stands_by], loop=True)
    Harness(lynx, captain_station(policy, world=lynx), model).start()
    # with the player elsewhere the prompt is hers still, whose captain a model is
    assert "you are the owner" in lynx.submit("eat").text
    w.submit("send the boat to the Lynx with the captain")
    _run_until(w, lambda: str(me.hull) == lynx.id and not w.dealings.boat.away, 2.0)
    said = typed(w, "how am i").text
    assert said.startswith("You: ") and "the deck yours" not in said, said
    for line in ("eat", "drink"):
        assert typed(w, line).kind == "needs.answer", line
    _behind(w, me.needs, awake=20)
    assert typed(w, "sleep").kind == "needs.answer" and me.needs.asleep == "below"
    before = hers.where
    # a word to her captain, who is the model, does not wake him; his night ends as any man's does
    lynx.record("notable", "agent.told", "...", data={"station": "captain"})
    assert me.needs.asleep
    _run_until(w, lambda: not me.needs.asleep, 12.0)
    assert me.needs.awake_h < 1.0 and hers.where == before and str(me.hull) == lynx.id


def test_a_captains_leave_to_a_visiting_officer_is_none_there_or_at_home():
    """The play's reader on de02c661 (nudge 568), the other side of a host's captain's word: Mr
    Newton of the Lynx is aboard the Amazon, and her captain, the player, says "tell Mr Newton to
    weigh". He "may weigh, by the captain's word", and home again he weighed the Lynx by it."""
    w, lynx = at_falmouth()
    h, him, order = _her_officer(lynx)
    w.world_order(f'ship "Lynx": order send the boat to the Amazon with {him.name}')
    _run_until(w, lambda: str(him.hull) == w.own.id and not lynx.dealings.boat.away, 2.0)
    assert h.visiting
    for line in (f"tell {him.name} to weigh", f"tell the {h.station.name} to weigh"):
        assert "may weigh" not in typed(w, line).text, line
    for line in (f"{him.name}, you may weigh", f"{him.name}, you may not weigh"):
        e = typed(w, line)
        assert e.kind == "order.rejected" and f"{him.name} is a visitor here" in e.text, e.text
    assert not h.agent.leaves and not h.grants()
    w.world_order(f"person: {him.name} comes aboard the Lynx")
    assert h.world is lynx and not h.visiting
    said = order("weigh")
    assert "By the officer of the watch" not in said and not lynx.ship.extra["evolutions"].instances


def test_a_visiting_captain_turns_in_with_no_watch_to_hand_over_and_comes_home_with_his_deck():
    """The play's reader on de02c661 (nudge 568). A model captain aboard our ship as a visitor was
    told that he "has the deck: a man does not turn in on watch", handed over what is no deck of
    hers, and came home to "the deck your book's". And a visitor refused an order of hers was told
    of a leave that nobody there can give him."""
    from freesail.agents.agent import captain as captain_station
    from tests.test_people import _behind

    w, lynx = at_falmouth()
    him = lynx.people.captain
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    bells = Reply(calls=[call("stand_by", until="eight bells")])
    model = Fake([lambda last, turns: bells], loop=True)
    h = Harness(lynx, captain_station(policy, world=lynx), model)
    h.start()

    def order(text) -> str:
        return str(tools.call(h.world, h.station.name, "submit_order", {"text": text}))

    assert h.agent.has_deck
    order("send the boat to the frigate with the captain")
    _run_until(w, lambda: str(him.hull) == w.own.id and not lynx.dealings.boat.away, 2.0)
    said = order("set the jib")
    assert "a visitor aboard another ship" in said and "allows it" not in said, said
    _behind(w, him.needs, awake=20)
    until = {"until": "asleep below until called"}
    said = str(tools.call(w, h.station.name, "stand_by", until))
    assert said.startswith("Turned in below") and him.needs.asleep == "below", said
    # a notable line of danger is the deck's business, and he sleeps on; an urgent one wakes him
    w.record("notable", "land.closing", "The land closing.")
    w.run(5)
    assert him.needs.asleep
    _run_until(w, lambda: not him.needs.asleep, 12.0)
    order("come on deck")
    order("come aboard")
    _run_until(w, lambda: str(him.hull) == lynx.id and not lynx.dealings.boat.away, 2.0)
    assert h.station.name == "captain" and h.agent.has_deck
    assert "the deck yours" in order("how am I")


@pytest.mark.parametrize("intent", [True, False], ids=["an intent", "none"])
def test_her_people_are_told_who_commands_her_and_only_if_he_does(intent):
    """The officer's reader on 6e2282ca (nudge 653): the line told a ship that the rules-based
    captain commanded her, who had no intent and gave no order in the hour after."""
    from freesail.agents.agent import captain as captain_station

    w, lynx = at_falmouth()
    if not intent:
        lynx.captain.intent = None
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    stands_by = Reply(calls=[call("stand_by", until="eight bells")])
    h = Harness(lynx, captain_station(policy, world=lynx), Fake([stands_by], loop=True))
    h.start()
    lynx.submit("send the boat to the Amazon with the captain", actor="the captain")
    _run_until(w, lambda: h.visiting, 2.0)
    h.door_act("stand_down", "to rest", "its own word")
    told = [e.text for e in lynx.log if e.kind == "agent.stopped"]
    assert len(told) == 1 and lynx.captain.commands is intent
    assert ("the rules-based captain commands her." in told[0]) is intent, told
    assert ("the station may be taken again." in told[0]) is not intent, told


@pytest.mark.parametrize("where", ["aboard us", "at home"])
def test_a_ship_whose_captain_lets_his_station_go_on_a_visit_is_commanded_again(where, tmp_path):
    """Carried fault 391, found by the hails' builder. A consort's captain, a model's, came aboard
    us and let his station go there: his own ship was marked as held for good, away and at home, and
    nobody commanded her. She is told of it, and the rules' captain takes her up at once, on her own
    intent, and stands aside again for the next who has the station."""
    from freesail.agents.agent import captain as captain_station

    w, lynx = at_falmouth()
    him, hers = lynx.people.captain, lynx.captain
    policy = SamplingPolicy.in_lockstep(300, "notable", "urgent")
    bells = Reply(calls=[call("stand_by", until="eight bells")])
    sent: list[int] = []

    def comes(last, turns):  # his own order, in his own transcript
        if sent:
            return bells
        sent.append(1)
        words = "send the boat to the frigate with the captain"
        return Reply(calls=[call("submit_order", text=words)])

    h = Harness(lynx, captain_station(policy, world=lynx), Fake([comes], loop=True))
    h.start()
    before = len(lynx.log)  # he takes her up as her captain goes (carried fault 439)
    _run_until(w, lambda: str(him.hull) == w.own.id and not lynx.dealings.boat.away, 2.0)
    assert h.visiting and hers.seated and hers.stand_in  # (carried fault 439: nobody did)
    if where == "at home":
        w.world_order(f"person: {him.name} comes aboard the Lynx")
        assert not h.visiting and hers.seated and not hers.commands
    h.door_act("stand_down", "to rest", "its own word")
    assert not hers.seated and hers.commands and hers.intent.destination == "brest"
    # her own people are told, and once: in our log alone, her officer heard of it by a later line
    # (the officer's reader on 312261d2)
    told = [e for e in lynx.log if e.kind == "agent.stopped"]
    assert len(told) == 1 and told[0].severity == "notable"
    if where == "aboard us":
        assert "let go aboard the Amazon (stood down by its own word: to rest)" in told[0].text
    w.run(900)
    by_rule = [e for e in list(lynx.log)[before:] if e.actor.startswith("captain's rule ")]
    assert by_rule, "nobody commanded her"
    if where == "aboard us":
        w.world_order(f"person: {him.name} comes aboard the Lynx")
        w.run(60)
        assert not hers.seated and hers.commands
    path = tmp_path / "let-go.json"
    replay.save_to_file(w, path)
    data = json.loads(path.read_text(encoding="utf-8"))
    games = [replay.load_report(path, ship_factory)[0]]
    games += [
        replay.replay(data, ship_factory, road=road)
        for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS)
    ]
    # and by a save of another build, whose replay is held against what was played: her line is the
    # letting go's, and no act of a station she never had (138's builder on 312900f8)
    data["build"] = {"name": "another", "rules": "0" * 16}
    data["builds"] = [data["build"]]
    path.write_text(json.dumps(data), encoding="utf-8")
    replay.checkpoint_path(path).unlink(missing_ok=True)
    game, report = replay.load_report(path, ship_factory, replay_anyway=True)
    assert not report.same_build and not [x for x in report.words if "never aboard" in x], report
    games.append(game)
    for g in games:
        there = g.hulls[lynx.id]
        assert there.captain.commands and there.log.digest() == lynx.log.digest()
    # taken again, she is her captain's from his first order, as any captain's is
    h.reseat(Fake([lambda last, turns: bells], loop=True), identity="another", door="mcp")
    tools.call(lynx, "captain", "submit_order", {"text": "what is the time"})
    assert hers.seated and not hers.commands
