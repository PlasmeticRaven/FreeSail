"""The boat's names are the giver's hull's (package 82b, item 5; `Design-DoorAndVisitor.md` §6).

The owner's order of the testing week, `send the boat to Lynx with the captain and Mr Pearce
and ...` (sixteen names), landed the far brigs' people aboard the Lynx: the names were read
among the frigate's company, but the boat kept them by their ids, which are their posts' ("the
master", "the boatswain") and so shared by every hull's company, and her landing looked them
up by an id map over every hull, the last hull's man of each post standing for the frigate's.
Three hulls beside the frigate, two of them asleep, reproduce it by that mechanism: the
frigate's master, boatswain and carpenter go to the Lynx and the Lynx's master comes back in
the same boat, and the sleeping brigs' men of the same posts stay in their own ships. A
person of another ship named in the order is refused in words, and the boat is not sent.

Package 75 (SW-4, Build-Ships.md §8.4): the merchant brigs sail their own file, whose company
of sixteen has a master, a mate and a second mate, a boatswain, a carpenter and a boy and no
gunner, where the brig-sloop's file gave them the frigate's posts all through; the third post
shared by every hull is the carpenter's (old: the gunner's).
"""

from __future__ import annotations

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
from freesail.world import movement as M
from tests.test_between_hulls import _run_until
from tests.test_crews import hove_to_world

POSTS = ("master", "boatswain", "carpenter")  # SW-4: was the gunner, no merchant brig's post


def three_hulls():
    """The frigate; the brig Lynx a cable or so off, hove to and awake; the French brigs
    Chevalier and Renard sixteen miles off, asleep, their companies with men of the
    frigate's posts."""
    w = hove_to_world()
    for words in (
        'ship: a merchant brig "Chevalier" of France at 49 45 N 5 17 W, bound for Brest',
        'ship "Chevalier": intent bound for Brest',
        'ship: a merchant brig "Renard" of France at 49 45.2 N 5 17 W, bound for Brest',
        'ship "Renard": intent bound for Brest',
        'ship: a merchant brig "Lynx" of Britain at 49 30 N 5 29.5 W, bound for Falmouth',
        'ship "Lynx": intent bound for Falmouth',
        'ship "Lynx": order heave to for a watch',
    ):
        e = w.world_order(words)
        assert e.data.get("result") == "done", e.text
    w.run(61)
    for name in ("Chevalier", "Renard"):
        K.station_world(w, name)
    lynx, chev, ren = (w.vessels.find(n).crew for n in ("Lynx", "Chevalier", "Renard"))
    assert lynx.shape == "full" and chev.shape == "far" and ren.shape == "far"
    return w, lynx, chev, ren


def _of(hull, post):
    return next(p for p in hull.people.people if p.id == post)


def test_the_boats_people_are_the_givers_and_the_far_brigs_men_of_the_same_posts_stay():
    w, lynx, chev, ren = three_hulls()
    w.people.find("the captain")  # the company mustered
    mine = [_of(w.own, post) for post in POSTS]
    theirs = [_of(hull, post) for hull in (chev, ren) for post in POSTS]
    hers = _of(lynx, "master")  # the Lynx's master, fetched by the same boat: the post again
    names = " and ".join(p.name for p in mine)
    e = w.submit(f"send the boat to the Lynx with {names} for {hers.name}")
    assert e.kind in ("evolution.started", "order.accepted"), e.text
    assert w.dealings.boat.away, e.text
    # alongside her: the frigate's three aboard the Lynx, the brigs' men of their posts at home
    _run_until(w, lambda: all(p.hull == lynx.id for p in mine), 1.0)
    assert all(p.home == w.own.id for p in mine)
    for p in theirs:
        assert p.hull == p.home and p.where != "boat", p.name
    # back: the Lynx's master aboard the frigate, the frigate's three still in the Lynx
    _run_until(w, lambda: not w.dealings.boat.away, 1.0)
    assert hers.hull == w.own.id and hers.home == lynx.id
    assert all(p.hull == lynx.id for p in mine)
    for p in theirs:
        assert p.hull == p.home and p.where != "boat", p.name


def test_a_person_of_another_ship_named_in_the_order_is_refused_in_words():
    w, lynx, chev, ren = three_hulls()
    # the Chevalier's mate, a post the frigate has not (package 75, SW-4: the merchant brig's own
    # company; old: her lieutenant, Mr Newton, of the brig-sloop's file)
    other = _of(chev, "mate")
    e = w.submit(f"send the boat to the Lynx with the captain and {other.name}")
    assert e.kind == "order.rejected"
    assert f"{other.name} is of the Chevalier, not of this ship; the boat is not sent" in e.text
    assert not w.dealings.boat.away and w.people.captain.hull == w.own.id
    # a name nobody of the game answers to is refused as before
    e = w.submit("send the boat to the Lynx with the captain and Mr Nobody")
    assert e.kind == "order.rejected" and "Nobody aboard answers to 'mr nobody'" in e.text


OFFICER = "the officer of the watch"  # who sends for his captain


def two_captains_visiting(by_hand=True):
    """The frigate hove to, two more frigates with their own companies close by her, and both
    captains aboard the frigate, as the owner's squadron had its captains aboard the flagship."""
    w = hove_to_world()
    w.record_driver("routine", "driver.book", "The book of standing orders begins empty.")
    for name, lon in (("Lynx", "5 29.4 W"), ("Swift", "5 29.6 W")):
        for words in (
            f'ship: a frigate "{name}" of Britain at 49 30 N {lon}, bound for Falmouth',
            f'ship "{name}": intent bound for Falmouth',
            f'ship "{name}": order heave to for a watch',
        ):
            e = w.world_order(words)
            assert e.data.get("result") == "done", e.text
    w.run(61)
    hulls = [w.vessels.find(n).crew for n in ("Lynx", "Swift")]
    assert all(h is not None and h.shape == "full" for h in hulls)
    visitors = [h.people.captain for h in hulls]
    for p in visitors if by_hand else ():
        M.put_aboard(w, p, w.own, "quarterdeck")
    return w, hulls, visitors


def come_visiting(w, hulls):
    """Both captains sent aboard the frigate in their own boats by orders, as a game's record has
    it, so that a replay has them there as well."""
    for h in hulls:
        e = h.submit(f"send the boat to the {w.ship.name} with the captain")
        assert h.dealings.boat.away, e.text
    _run_until(w, lambda: not any(h.dealings.boat.away for h in hulls), 1.5)
    assert all(str(h.people.captain.hull) == str(w.own.id) for h in hulls)


def _where(w):
    """Every captain's ship: the frigate's own, and the two visitors'."""
    hulls = [w.own, *(w.vessels.find(n).crew for n in ("Lynx", "Swift"))]
    return [(h.ship.name, str(h.people.captain.hull)) for h in hulls]


@pytest.mark.parametrize("saved", ["", "loaded from its checkpoint", "replayed"])
def test_a_boat_sent_for_a_visiting_captain_brings_him_and_not_her_own(
    saved, tmp_path, monkeypatch
):
    """The owner's squadron game, 23 December: a boat sent to the flagship "for Captain
    Campbell" brought away the flagship's own captain, whose id is "captain" too, and another
    out at the same time put him aboard a third ship. Each ship's boat brings her own captain
    home, both out at once, and the frigate's captain never leaves her deck."""
    w, (lynx, swift), (hers, his) = two_captains_visiting(by_hand=saved != "replayed")
    if saved == "replayed":
        # hove to they draw apart while the captains go visiting; a longer pull keeps the scene
        monkeypatch.setattr(M, "BOAT_BETWEEN_NM", 3.0)
        come_visiting(w, (lynx, swift))
    mine = w.people.captain
    assert mine.id == hers.id == his.id
    three = w.ship.name
    for hull, who in ((lynx, hers), (swift, his)):
        e = hull.submit(f"send the boat to the {three} for {who.name}", actor=OFFICER)
        assert hull.dealings.boat.away and who.name in e.text, e.text
    if saved:
        w.run(120)
        path = replay.save_to_file(w, tmp_path / "away.json", checkpoint=saved != "replayed")
        w, report = replay.load_report(path, ship_factory)
        assert report.how == ("replay" if saved == "replayed" else "checkpoint"), report.checkpoint
        lynx, swift = (w.vessels.find(n).crew for n in ("Lynx", "Swift"))
    _run_until(w, lambda: not lynx.dealings.boat.away and not swift.dealings.boat.away, 1.5)
    assert _where(w) == [(h.ship.name, str(h.id)) for h in (w.own, lynx, swift)]


def test_two_boats_out_at_once_set_down_each_her_own_man():
    """The frigate's launch takes one visitor home while the other's boat comes for him: the
    launch set down whichever "captain" was in a boat, of her own company first."""
    w, (lynx, swift), (hers, his) = two_captains_visiting()
    e = lynx.submit(f"send the boat to the {w.ship.name} for {hers.name}", actor=OFFICER)
    assert lynx.dealings.boat.away, e.text
    M.come_aboard(w, his)  # the frigate's own boat, for the Swift
    assert w.dealings.boat.away and his.where == "boat"
    seen = set()

    def done() -> bool:
        seen.update((p.name, str(p.hull)) for p in (hers, his, w.people.captain))
        return not w.dealings.boat.away and not lynx.dealings.boat.away

    _run_until(w, done, 1.5)
    assert _where(w) == [(h.ship.name, str(h.id)) for h in (w.own, lynx, swift)]
    assert (his.name, str(lynx.id)) not in seen and (hers.name, str(swift.id)) not in seen


def test_two_captains_in_one_boat_are_each_his_own_ships():
    """One boat sent for both visitors brings both, told apart though their ids are one, and the
    host's own stays; her lists hold the ids as a build from before reads them, with each man's
    ship beside. One whose ship the boat was not told (an older save) is read as he was."""
    w, (lynx, swift), (hers, his) = two_captains_visiting()
    e = lynx.submit(
        f"send the boat to the {w.ship.name} for {hers.name} and {his.name}", actor=OFFICER
    )
    boat = lynx.dealings.boat
    assert boat.away and boat.fetching == ("captain", "captain"), e.text
    assert boat.each("fetching") == [("captain", str(lynx.id)), ("captain", str(swift.id))]
    _run_until(w, lambda: bool(boat.people), 1.5)
    assert boat.each("people") == [("captain", str(lynx.id)), ("captain", str(swift.id))]
    _run_until(w, lambda: not lynx.dealings.boat.away, 1.5)
    assert str(hers.hull) == str(his.hull) == str(lynx.id)
    assert str(w.people.captain.hull) == str(w.own.id)
    boat.people, boat.people_of = ["captain", "master"], ()
    assert boat.each("people") == [("captain", None), ("master", None)]


def test_a_boat_lost_gives_up_the_men_who_were_in_her_and_no_other_boats():
    """Of two boats out at once with a captain in each, one is lost: her man is picked up, a
    third ship's visitor though he is, and the other boat's man is not taken out of his."""
    from freesail.world import boats

    w, (lynx, swift), (hers, his) = two_captains_visiting()
    lynx.submit(f"send the boat to the {w.ship.name} for {his.name}", actor=OFFICER)
    _run_until(w, lambda: bool(lynx.dealings.boat.people), 1.5)
    M.come_aboard(w, hers)  # the frigate's own boat, for the Lynx
    assert his.where == hers.where == "boat" and w.dealings.boat.away
    boats.lose_boat(w, lynx, "swamped")
    assert str(his.hull) in (str(lynx.id), str(w.own.id))
    assert hers.hull is None and w.dealings.boat.people == ["captain"]
    _run_until(w, lambda: not w.dealings.boat.away, 1.5)
    assert str(hers.hull) == str(lynx.id)


def test_a_consorts_boat_goes_to_the_worlds_first_ship_by_her_name(monkeypatch):
    """The owner's squadron game, 23 December: "send the boat to the San Josef" was refused aboard
    two consorts ("not to her own"), and "to the three-decker" went. Where a deck has the first
    ship's name for certain she is found by her id, which is "the ship", and that was read for the
    giver's own. Aboard the first ship herself it is refused as it was."""
    from freesail.world import lookout

    w, (lynx, _swift), (hers, _his) = two_captains_visiting()
    name, own = w.ship.name, lookout.name_sure
    monkeypatch.setattr(lookout, "name_sure", lambda d, v, o: v.name == name or own(d, v, o))
    e = lynx.submit(f"send the boat to the {name} for {hers.name}", actor=OFFICER)
    assert lynx.dealings.boat.away and lynx.dealings.boat.to_hull == str(w.own.id), e.text
    e = w.submit(f"send the boat to the {name} with the master")
    assert e.kind == "order.rejected" and "not to her own" in e.text, e.text
    assert not w.dealings.boat.away


@pytest.mark.parametrize("name", ["Lynx", "ship", "us", "her"])
def test_a_consorts_boat_is_not_sent_to_her_own_ship_by_any_name(name, monkeypatch):
    """Both readers, 23 December: the World answers for its first ship and for the giver's own
    alike, and each was taken for the first: told to send her boat to the Lynx, the Lynx sent it,
    and her boatswain, to the frigate."""
    w, (lynx, _swift), _ = two_captains_visiting()
    boatswain = _of(lynx, "boatswain")
    words = name if name in ("us", "her") else f"the {name}"
    e = lynx.submit(f"send the boat to {words} with the boatswain", actor=OFFICER)
    assert e.kind == "order.rejected", e.text
    assert not lynx.dealings.boat.away and str(boatswain.hull) == str(lynx.id)


def test_the_first_ship_is_found_by_her_name_whichever_ship_the_player_commands(monkeypatch):
    """Both readers: with the player in another ship, a boat sent to the game's first by her name
    went to the player's."""
    from freesail.world import lookout

    w, (lynx, swift), _ = two_captains_visiting()
    name, own = w.ship.name, lookout.name_sure
    monkeypatch.setattr(lookout, "name_sure", lambda d, v, o: v.name == name or own(d, v, o))
    monkeypatch.setattr(type(w), "players", property(lambda self: swift))
    e = lynx.submit(f"send the boat to the {name} with the boatswain", actor=OFFICER)
    assert lynx.dealings.boat.away and lynx.dealings.boat.to_hull == str(w.first_hull.id), e.text


@pytest.mark.parametrize("by", ["the ship's boat", "a waterman"])
def test_a_visitor_goes_ashore_himself_and_comes_off_to_the_ship_he_visits(by):
    """Both readers (S1): a visiting captain who said "go ashore" stayed in the boat, in no ship for
    good, and the host's own captain was landed in his place. The shore's boat looks for a man by
    his ship too: he is landed, he comes off again, and the host's captain never leaves her."""
    from tests.test_ports import CARRICK_ROAD, at_anchor_in

    w = at_anchor_in(CARRICK_ROAD, cargo={"purse_pounds": 10.0})
    e = w.world_order('ship: a frigate "Lynx" of Britain at 49 45 N 5 0 W, bound for Brest')
    assert e.data.get("result") == "done", e.text
    w.world_order('ship "Lynx": intent bound for Brest')
    K.station_world(w, "Lynx")
    lynx = w.vessels.find("Lynx").crew
    visitor, mine = lynx.people.captain, w.people.captain
    assert visitor.id == mine.id
    M.put_aboard(w, visitor, w.own, "quarterdeck")
    ashore, off = (M.go_ashore, M.come_aboard) if by != "a waterman" else (M.by_waterman,) * 2
    ashore(w, visitor)
    _run_until(w, lambda: visitor.where == "shore" and not w.dealings.boat.away, 3.0)
    assert visitor.where == "shore" and visitor.port, (visitor.where, visitor.port)
    assert str(mine.hull) == str(w.own.id) and mine.where != "shore"
    off(w, visitor)
    _run_until(w, lambda: visitor.where != "boat" and not w.dealings.boat.away, 3.0)
    assert str(visitor.hull) == str(w.own.id) and visitor.home == lynx.id
    assert str(mine.hull) == str(w.own.id)


def test_a_boat_whose_list_has_the_wrong_ship_leaves_nobody_in_no_ship():
    """The chart's reader (S3): a save taken to a build from before and back may hold a list whose
    ships are no longer its people's. The man in the boat is brought aboard by his id then; but not
    one who is in another ship's boat."""
    w, (lynx, swift), (hers, his) = two_captains_visiting()
    for h, who in ((lynx, hers), (swift, his)):
        h.submit(f"send the boat to the {w.ship.name} for {who.name}", actor=OFFICER)
    _run_until(w, lambda: bool(lynx.dealings.boat.people and swift.dealings.boat.people), 1.5)
    lynx.dealings.boat.people_of = ("a ship that is gone",)
    _run_until(w, lambda: not lynx.dealings.boat.away and not swift.dealings.boat.away, 1.5)
    assert _where(w) == [(h.ship.name, str(h.id)) for h in (w.own, lynx, swift)]


def _visiting_at_carrick_road():
    """The frigate at anchor in Carrick Road with another frigate's captain aboard her."""
    from tests.test_ports import CARRICK_ROAD, at_anchor_in

    w = at_anchor_in(CARRICK_ROAD, cargo={"purse_pounds": 10.0})
    w.world_order('ship: a frigate "Lynx" of Britain at 49 45 N 5 0 W, bound for Brest')
    w.world_order('ship "Lynx": intent bound for Brest')
    K.station_world(w, "Lynx")
    visitor = w.vessels.find("Lynx").crew.people.captain
    M.put_aboard(w, visitor, w.own, "quarterdeck")
    return w, visitor


def test_a_visitors_boat_refused_leaves_him_and_the_hosts_captain_where_they_were(monkeypatch):
    """The boat ordered for a visitor and refused by the hands put "the captain" back on deck: the
    host's own, from his cabin. Each is where he was."""
    from freesail.orders.errors import OrderError

    w, visitor = _visiting_at_carrick_road()
    w.submit("go to the cabin")
    w.run(60)
    mine = w.people.captain
    assert mine.where == "cabin"

    def busy(*_a, **_k):  # type: ignore[no-untyped-def]
        raise OrderError("The hands are at quarters.")

    monkeypatch.setattr(w.ship.extra["evolutions"], "start", busy)
    with pytest.raises(OrderError, match="at quarters"):
        M.go_ashore(w, visitor)
    assert (mine.where, str(mine.hull)) == ("cabin", str(w.own.id))
    assert (visitor.where, str(visitor.hull)) == ("quarterdeck", str(w.own.id))
    assert not w.dealings.boat.away


def test_no_man_is_landed_for_a_visitor_who_is_not_to_be_found():
    """A list whose visitor is of a ship the world has no more: her own man of the same post is not
    taken off her deck for him."""
    w, visitor = _visiting_at_carrick_road()
    M.go_ashore(w, visitor)
    boat = w.dealings.boat
    boat.people_of = boat.landing_of = ("a ship that is gone",)
    _run_until(w, lambda: not w.dealings.boat.away, 3.0)
    mine = w.people.captain
    assert str(mine.hull) == str(w.own.id) and mine.where != "shore"


def test_a_man_in_another_ships_boat_is_not_brought_aboard_by_this_one():
    """The chart's reader's second should: at "back" a list whose ships are not its people's brings
    the man in no ship aboard by his id; not one whom another ship's boat has."""
    w, (lynx, swift), (hers, his) = two_captains_visiting()
    for h, who in ((lynx, hers), (swift, his)):
        h.submit(f"send the boat to the {w.ship.name} for {who.name}", actor=OFFICER)
    _run_until(w, lambda: bool(lynx.dealings.boat.people and swift.dealings.boat.people), 1.5)
    assert lynx.dealings._in_another_boat(his) and not lynx.dealings._in_another_boat(hers)
    lynx.dealings.boat.people = ["captain"]
    lynx.dealings.boat.people_of = ("a ship that is gone",)
    _run_until(w, lambda: not lynx.dealings.boat.away and not swift.dealings.boat.away, 1.5)
    assert str(his.hull) == str(swift.id)


def test_a_sleeping_hulls_boat_keeps_the_ship_of_whom_she_carries():
    """...and the ships' names are told to a boat worked by the hour, of a hull not stepped."""
    w, visitor = _visiting_at_carrick_road()
    ports = w.dealings
    boat = next(iter(w.ship.spec.boats))
    visitor.aboard, visitor.where = False, "boat"
    ports._send_boat_coarse(ports.in_port(), boat, "landing", [], [visitor.id], (visitor.home,))
    assert w.dealings.boat.each("people") == [(visitor.id, str(visitor.home))]
