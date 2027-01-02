"""Package 60, step 2 (`docs/design/Design-ShipBought.md` §6): the company moved between two
hulls by one order, `transfer ... to the "Fly"`: hands by count and by rating, persons by name
and rehomed, the boat's loads in their time, each muster made again; the refusals of §6.3.
Truth 7-484 is in tests/test_known_truths.py, calling here.

The ground: the merchant cutter at anchor in Carrick Road; a topsail schooner, the Fly, laid up
in ordinary at Falmouth by the director's word, a cable or so off, and given the player in play
(the `command:` form); he goes across in his boat, takes command of her and lays the cutter up,
and the boat is home again.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.crew.model import Rating
from freesail.world import knowledge
from freesail.world import transfer as TR
from tests.test_boat_hull import CARRICK_ROAD
from tests.test_ordnance import at_anchor_in
from tests.test_ship_changed import _wo


def cutter_and_the_fly_taken_up(settle: str = ", and lay the Sherbourne up", **kw):
    """(the world, the cutter, the Fly, his person): the Fly his, the cutter laid up (or as
    `settle` says), the boat that brought him home at the booms; `kw` the cutter's world's
    (`papers=` for her service)."""
    w = at_anchor_in(CARRICK_ROAD, **kw)
    _wo(
        w,
        'ship: a schooner "Fly" of Britain at 50 09.9 N 5 02.3 W, bound for Falmouth, '
        "intent: bound for Falmouth",
    )
    w.run(60)
    fly = w.sea_vessels.find("Fly")
    _wo(w, 'ship "Fly": in ordinary at Falmouth')
    w.run(1800)
    _wo(w, 'command: a new command for the master: the schooner "Fly" at Falmouth')
    me = knowledge.players_person(w)
    assert w.submit("go to the boat").kind == "person.aboard"
    assert w.submit("come alongside the Fly").kind == "boat.alongside"
    for _ in range(30):
        w.run(60)
        if str(me.hull) == str(fly.id):
            break
    e = w.submit(f"take command of her{settle}")
    assert e.kind == "ship.taken_up", e.text
    cutter, hull = w.first_hull, w.hulls[str(fly.id)]
    for _ in range(40):
        w.run(60)
        if not cutter.dealings.boat.away:
            break
    assert not cutter.dealings.boat.away
    return w, cutter, hull, me


def test_a_ship_taken_up_from_ordinary_wakes_at_her_anchor_and_is_workable():
    """Step 1, the lead's reading of ab0ade58 (item 1): the Fly laid in ordinary by the
    director's word sleeps in the far shape; taken up, she is his ship and is woken at once,
    riding at her anchor in Carrick Road as her far body lay, and forty minutes on she is
    awake, at her anchor where she was, and nothing failed in her (no box-off of a ship
    adrift)."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    v = fly.vessel
    assert v.crew.awake and v.crew.shape == "full"
    assert fly.at_anchor
    where = fly.position
    w.run(2400)
    assert v.crew.awake and v.crew.shape == "full" and w.players is fly
    assert fly.at_anchor
    assert TR._between_m(fly, type("P", (), {"position": where})()) < 100.0
    assert not [x for x in fly.log if x.kind == "evolution.failed"]
    assert fly.dealings.in_port() is not None


def _until_home(w, hull, limit_s=7200):
    """Run until the hull's boat is back at the booms."""
    for _ in range(limit_s // 60):
        w.run(60)
        if not hull.dealings.boat.away:
            return
    raise AssertionError(f"the boat never came home: {hull.dealings.boat.words()}")


# -- the lead's reading of ab0ade58, items 2 to 7 ----------------------------------------------


def test_the_tail_lays_up_no_ship_he_commands():
    """Item 2: '..., and lay the Fly up' given aboard the Fly, his own ship, is refused in
    words and nothing changes: a ship is laid up when he has left her."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    hands = len(TR._hands(fly))
    e = w.submit("transfer two hands to the Sherbourne, and lay the Fly up")
    assert e.kind == "order.rejected", e.text
    assert "You command her" in e.text
    assert fly.vessel.regime != "in ordinary" and len(TR._hands(fly)) == hands


def test_hands_who_come_aboard_join_the_watches_as_they_stand():
    """Item 3: the hands who come are added to the watches as they stand, the smaller watch
    first; nobody already aboard either ship is moved, and the giver loses only those who
    go."""
    from freesail.crew.model import Watch

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    fly_watches = {s.id: s.watch for s in TR._hands(fly)}
    cutter_watches = {s.id: s.watch for s in TR._hands(cutter)}

    def count(hull, watch):
        return sum(1 for s in TR._hands(hull) if s.watch is watch)

    smaller = min((Watch.STARBOARD, Watch.LARBOARD), key=lambda x: (count(fly, x), x.value))
    e = w.submit("transfer one hand from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    _until_home(w, cutter)
    assert {s.id: s.watch for s in TR._hands(fly) if s.id in fly_watches} == fly_watches
    new = [s for s in TR._hands(fly) if s.id not in fly_watches]
    assert len(new) == 1 and new[0].watch is smaller
    left = {s.id: s.watch for s in TR._hands(cutter)}
    assert len(left) == len(cutter_watches) - 1
    assert all(cutter_watches[i] == wt for i, wt in left.items())


def test_a_lost_boat_carries_nobody():
    """Item 4: the giving ship's boat lost (swamped) is refused in words as the dealings
    refuse it, and stays lost. Both of hers (carried fault 682; old, the one of them, and her punt
    on the booms was used by nobody)."""
    from freesail.world.boats import lose_boat

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    lose_boat(w, cutter, "swamped")
    lose_boat(w, cutter, "swamped")
    hands = len(TR._hands(cutter))
    e = w.submit("transfer two hands from the Sherbourne to the Fly")
    assert e.kind == "order.rejected", e.text
    assert " was swamped on the " in e.text and "a new one is the yard's" in e.text, e.text
    assert "lost: the" not in e.text
    assert cutter.dealings.boat.lost and len(TR._hands(cutter)) == hands


def test_men_told_off_for_the_loads_are_out_of_the_givers_count_at_the_order():
    """Item 5: every man told off for a load is out of the giving muster from the order (not
    only the first load's), so that no other order draws him again; at the end each is in one
    muster, and none is lost or doubled."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    giver, receiver = len(TR._hands(cutter)), len(TR._hands(fly))
    e = w.submit("transfer fifteen hands from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    assert len(TR._hands(cutter)) == giver - 15
    _until_home(w, cutter)
    # each man (a muster's ids are the ship's own, so the same id is two men in two ships)
    in_fly = {id(s) for s in TR._hands(fly)}
    in_cutter = {id(s) for s in TR._hands(cutter)}
    assert not in_fly & in_cutter
    assert (len(in_cutter), len(in_fly)) == (giver - 15, receiver + 15)


def test_a_person_is_rehomed_before_he_is_put_aboard(monkeypatch):
    """Item 6: as the prizes do it, a person moved is of the receiving ship's company before he
    is put aboard her (else a station held through him arrives as a visitor's)."""
    from freesail.world import movement

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    homes = []
    real = movement.put_aboard

    def watched(world, person, hull, *a, **k):
        homes.append((person.name, str(person.home), str(hull.id)))
        return real(world, person, hull, *a, **k)

    monkeypatch.setattr(movement, "put_aboard", watched)
    e = w.submit("transfer Mr Pearce from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    _until_home(w, cutter)
    mine = [h for h in homes if h[0] == "Mr Pearce"]
    assert mine and mine[0][1] == mine[0][2] == str(fly.id)


def test_the_officer_a_ship_is_left_to_stays_in_her():
    """Item 6: the officer the Sherbourne was left to (`command_passed_to`) is not moved out of
    her by a transfer; refused in words."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    e = w.submit("transfer Mr Pearce from the Sherbourne to the Fly")
    assert e.kind == "order.rejected", e.text
    assert "left in his charge" in e.text


def test_a_receiver_gone_is_said_and_the_men_come_home():
    """Item 7: the receiving ship gone before the boat is alongside her: the boat finds no ship,
    says so in the giver's log, and brings her men home into her muster; and a ship he left
    that is gone is out of the list of the hulls he left."""
    from freesail.world.command import HULLS_LEFT

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    hands = len(TR._hands(fly))
    e = w.submit("transfer two hands to the Sherbourne")
    assert e.kind == "company.transfer", e.text
    cutter.vessel.done = True
    _until_home(w, fly)
    said = [x for x in fly.log if x.kind == "boat.returning"]
    assert said and "Sherbourne" in said[-1].text
    assert len(TR._hands(fly)) == hands
    assert str(cutter.id) not in (w.__dict__.get(HULLS_LEFT) or [])


def _aboard_the_fly_in_ordinary():
    """(the world, the Fly's vessel, her hull): he has come aboard the Fly laid up in ordinary
    and given him, and has not yet taken command of her."""
    w = at_anchor_in(CARRICK_ROAD)
    _wo(
        w,
        'ship: a schooner "Fly" of Britain at 50 09.9 N 5 02.3 W, bound for Falmouth, '
        "intent: bound for Falmouth",
    )
    w.run(60)
    fly = w.sea_vessels.find("Fly")
    _wo(w, 'ship "Fly": in ordinary at Falmouth')
    w.run(1800)
    _wo(w, 'command: a new command for the master: the schooner "Fly" at Falmouth')
    me = knowledge.players_person(w)
    w.submit("go to the boat")
    w.submit("come alongside the Fly")
    for _ in range(30):
        w.run(60)
        if str(me.hull) == str(fly.id):
            break
    assert str(me.hull) == str(fly.id)
    return w, fly, w.hulls[str(fly.id)]


def test_taking_command_of_a_ship_under_way_leaves_her_as_she_lies():
    """The lead's third reading of 52d99b9a, item 2: an awake ship's plan is not kept, so the
    Fly woken at her anchor and then under way (her anchor up, a sail set, two knots and more
    through the water) still had the leg of the anchor, and `take command` furled her, let go
    her anchor and took her way off. She is taken up as she lies."""
    from freesail.ship.parts import AnchorState, SailState, ground_tackle

    w, fly, hull = _aboard_the_fly_in_ordinary()
    for a in ground_tackle(hull.ship).anchors:
        if a.state is AnchorState.DOWN:
            a.state = AnchorState.AWEIGH
            a.ground_x = a.ground_y = None
    jib = next(s for s in hull.ship.sails.values() if s.id == "jib")
    jib.state = SailState.SET
    hull.ship.dyn.u = 1.44  # 2.8 knots
    assert not hull.at_anchor and fly.plan[0][0] == "anchor"
    e = w.submit("take command of her, and lay the Sherbourne up")
    assert e.kind == "ship.taken_up", e.text
    assert not hull.at_anchor and jib.is_set and hull.ship.dyn.u > 1.0


def test_a_ship_in_ordinary_he_is_aboard_lies_at_her_anchor_with_nothing_set():
    """The lead's second reading of 4dda3dfe, item 3: aboard the laid-up Fly half an hour
    before he takes command, she lies at her anchor with nothing set (before, she was stepped
    asleep under her file's plain sail, could not be boxed off and moved 516 m); after he takes
    command nothing is set that he did not order."""
    from freesail.ship.parts import ground_tackle
    from freesail.world.geo import bearing_and_distance

    w, fly, hull = _aboard_the_fly_in_ordinary()

    def set_sails():
        return [s for s, x in hull.ship.sails.items() if x.is_set]

    assert fly.crew.awake and hull.at_anchor and not set_sails()
    where = hull.position
    w.run(1800)
    assert fly.regime == "in ordinary" and hull.at_anchor and not set_sails()
    scope = ground_tackle(hull.ship).riding_by().scope_m
    assert bearing_and_distance(where, hull.position)[1] < scope + 30.0
    assert not [x for x in hull.log if x.kind == "evolution.failed"]
    assert w.submit("take command of her, and lay the Sherbourne up").kind == "ship.taken_up"
    w.run(600)
    assert hull.at_anchor and not set_sails()


def test_a_boat_lost_with_a_load_in_her_loses_nobody_from_every_muster():
    """The lead's second reading of 4dda3dfe, item 1: the boat swamped two minutes out with Mr
    Pascoe and eleven hands in her and four told off: the four back in their watches, the
    eleven and Mr Pascoe picked up by the nearer ship (her own side, so soon), each said; no
    man in no muster, no person nowhere."""
    from freesail.world.boats import lose_boat

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    total = len(TR._hands(cutter)) + len(TR._hands(fly))
    pascoe = next(p for p in w.registry.persons() if p.name == "Mr Pascoe")
    e = w.submit("transfer fifteen hands and Mr Pascoe from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    w.run(120)
    assert len(cutter.dealings.boat.hands) == 11
    lose_boat(w, cutter, "swamped")
    assert len(TR._hands(cutter)) + len(TR._hands(fly)) == total
    assert str(pascoe.hull) == str(cutter.id) and str(pascoe.home) == str(cutter.id)
    lost = [x for x in cutter.log if x.kind == "boat.lost"][-1].text
    assert "Mr Pascoe and eleven hands picked up by her own side" in lost, lost
    assert "four hands told off for her stand down" in lost
    assert [x for x in cutter.log if x.kind == "company.picked_up"]


def test_a_boat_lost_nearer_the_other_ship_is_picked_up_by_her():
    """Item 1, the boat more than half way to the Fly when she is swamped: the men and Mr
    Pascoe picked up by the Fly, he of her company as the order meant, said in her log."""
    from freesail.world.boats import lose_boat

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    total = len(TR._hands(cutter)) + len(TR._hands(fly))
    pascoe = next(p for p in w.registry.persons() if p.name == "Mr Pascoe")
    e = w.submit("transfer two hands and Mr Pascoe from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    w.run(_due(cutter, "alongside") - w.clock.tick - 20)
    lose_boat(w, cutter, "swamped")
    assert len(TR._hands(cutter)) + len(TR._hands(fly)) == total
    assert str(pascoe.hull) == str(fly.id) and str(pascoe.home) == str(fly.id)
    said = [x.text for x in fly.log if x.kind == "company.picked_up"]
    assert said and "from the Sherbourne's boat" in said[-1]


def test_a_list_of_names_is_read_as_a_list():
    """The lead's second reading of 4dda3dfe, item 2: 'Mr Pascoe, Richd. Oliver and two hands'
    moves both, and 'the people and two hands' is read as two parts; a list with a name nobody
    answers to is refused naming that one, nothing changed."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    hands = len(TR._hands(cutter))
    e = w.submit("transfer Mr Pascoe, Mr Nobody and two hands from the Sherbourne to the Fly")
    assert e.kind == "order.rejected" and "answers to 'Mr Nobody'" in e.text, e.text
    assert len(TR._hands(cutter)) == hands and not cutter.dealings.boat.away
    e = w.submit("transfer Mr Pascoe, Richd. Oliver and two hands from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    assert e.text.startswith("Mr Pascoe, Richd. Oliver and two hands told off for the Fly")
    _until_home(w, cutter)
    homes = {p.name: str(p.home) for p in w.registry.persons()}
    assert homes["Mr Pascoe"] == homes["Richd. Oliver"] == str(fly.id)
    w2, cutter2, fly2, _ = cutter_and_the_fly_taken_up()
    e = w2.submit("transfer the people and two hands from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    assert "two hands" in e.text and "Mr Pascoe" in e.text and "Mr Pearce" not in e.text


def test_men_coming_home_are_told_apart_from_men_come_aboard_meanwhile():
    """The lead's second reading of 4dda3dfe, item 5: the Sherbourne's two hands go to the Fly
    while the Fly's two go the other way; the Sherbourne gone before the Fly's boat is alongside
    her, the Fly's men come home to find two men of their ids aboard, and are told apart."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    e = w.submit("transfer two hands from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    w.run(60)
    e = w.submit("transfer two hands to the Sherbourne")
    assert e.kind == "company.transfer", e.text
    w.run(_due(cutter, "alongside") - w.clock.tick + 1)
    assert len(_came_aboard(fly)) == 1
    cutter.vessel.done = True
    _until_home(w, fly)
    crew = fly.ship.extra["crew"]
    assert len({s.id for s in crew.sailors}) == len(crew.sailors)
    later = [x.text for x in fly.log if x.kind == "boat.away"]
    assert all(" for Fly" not in x and " for Sherbourne" not in x for x in later)


def test_a_person_in_a_boat_lost_on_an_errand_to_another_ship_is_picked_up():
    """The lead's third reading of 52d99b9a, item 6 (the trunk's own): `send the boat to the
    Sherbourne with Mr Bradley`, the boat swamped on the way: he is picked up by the nearer
    ship (his own, so soon), aboard her and said; before, he was left in no hull and not
    dead."""
    from freesail.world.boats import lose_boat

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    bradley = next(p for p in fly.people.people if p.name == "Mr Bradley")
    e = w.submit("send the boat to the Sherbourne with Mr Bradley")
    assert e.kind != "order.rejected", e.text
    w.run(120)
    assert bradley.hull is None and bradley.where == "boat"
    lose_boat(w, fly, "swamped")
    assert str(bradley.hull) == str(fly.id) and not bradley.dead
    lost = [x for x in fly.log if x.kind == "boat.lost"][-1].text
    assert "Mr Bradley picked up by her own side" in lost, lost


# The list's grammar by its shapes (the lead's fourth round): the words of the order before
# "from the Sherbourne to the Fly", and what each reads as: the names moved, or the refusal.
LIST_SHAPES = [
    ("Mr Pascoe and two hands", {"Mr Pascoe"}, 2),
    ("Mr Pascoe, Richd. Oliver and two hands", {"Mr Pascoe", "Richd. Oliver"}, 2),
    ("Mr Pascoe; Richd. Oliver", {"Mr Pascoe", "Richd. Oliver"}, 0),  # as said: a list
    ("Pascoe and Oliver", {"Mr Pascoe", "Richd. Oliver"}, 0),
    ("Mr Oliver", {"Richd. Oliver"}, 0),
    ("the boatswain and the boy", {"Mr Pascoe", "Richd. Oliver"}, 0),
    ("boatswain", {"Mr Pascoe"}, 0),
    ("the people and two hands", {"Mr Pascoe", "Richd. Oliver"}, 2),
    ("six able seamen, and four ordinary", set(), 10),
    ("all the people but Mr Pascoe", "Who is meant by 'all the people but Mr Pascoe'?", 0),
    ("two dozen barrels", "Who is meant by 'two dozen barrels'?", 0),
    ("Mr Pascoe with Richd. Oliver", "answers to 'Mr Pascoe with Richd. Oliver'", 0),
    ("the Sherbourne's cook Oliver", "answers to 'the Sherbourne's cook Oliver'", 0),
    ("some of the men", "answers to 'some of the men'", 0),
    ("Mr Nobody", "answers to 'Mr Nobody'", 0),
    ("the purser", "answers to 'the purser'", 0),
    ("Oliver Cromwell", "answers to 'Oliver Cromwell'", 0),
    # good shapes of a name that nobody of hers answers to (the fourth reading, item 5):
    # read as names and answered in his words, never refused as not understood
    ("Mr Smith-Jones", "answers to 'Mr Smith-Jones'", 0),
    ("the 2nd mate", "answers to 'the 2nd mate'", 0),
    ("the master-at-arms", "answers to 'the master-at-arms'", 0),
    ("Mr John Henry Smith", "answers to 'Mr John Henry Smith'", 0),
    ("john henry smith", "answers to 'john henry smith'", 0),
]

COMPANY_FILES = sorted(
    p.stem for p in (Path(__file__).parent.parent / "data/people").glob("*.yaml")
)


def _sayings(person, whole: str) -> list[str]:
    """Each way the grammar says a person (ruling C on the fourth reading): his address whole,
    his whole name as drawn, with his title and without, his surname alone and after his title,
    and his role with 'the' and without."""
    address = person.name
    first = address.split()[0]
    title = first if first.lower().rstrip(".") in TR._TITLES else ""
    surname = address.split()[-1]
    out = [address, surname, f"{title} {surname}".strip(), person.role, f"the {person.role}"]
    if whole:
        out += [whole, f"{title} {whole}".strip(), whole.lower()]
    return list(dict.fromkeys(out))


@pytest.mark.parametrize("stem", COMPANY_FILES)
def test_every_person_of_every_company_is_answered_by_the_grammar(stem):
    """Ruling C on the fourth reading: the grammar tested over the data. Every person of the
    company file's ship, and every role of the file, said by his whole name, his surname, his
    title and surname, and his role (with 'the' and without), is read by `read_counts` as one
    name, and answered by that one person; where another of hers answers to the same words (a
    shared surname or role), the order is refused naming each, and him among them."""
    import yaml

    from freesail.api.session import make_world

    doc = yaml.safe_load((Path(__file__).parent.parent / f"data/people/{stem}.yaml").read_text())
    w = make_world(7, doc["ship"])
    me = knowledge.players_person(w)
    giver = w.players
    people = [p for p in giver.people.people if p is not me]
    # the flag party (`flag: true`) is of no ship's company, aboard only under a hoisted flag
    roles = {
        str(e.get("role"))
        for e in doc.get("wardroom") or []
        if isinstance(e, dict) and not e.get("flag")
    }
    aboard = {p.role for p in giver.people.people}
    assert roles and roles <= aboard, (stem, roles - aboard)
    assert people, stem
    for person in people:
        whole = TR.whole_name(giver, person)
        for said in _sayings(person, whole):
            every, by_rating, count, rest = TR.read_counts(said)
            assert (every, by_rating, count, rest) == (False, {}, 0, [said]), (stem, said)
            sharing = [
                p
                for p in people
                if p is person
                or p.role == person.role
                and said.lower().removeprefix("the ") == person.role.lower()
                or p.name.split()[-1] == person.name.split()[-1]
                and said.split()[-1] == person.name.split()[-1]
            ]
            if len(sharing) == 1:
                assert TR._persons(w, giver, rest) == [person], (stem, said)
                continue
            with pytest.raises(TR.TransferError) as refused:
                TR._persons(w, giver, rest)
            assert "each answer to" in str(refused.value), (stem, said, str(refused.value))
            assert person.name in str(refused.value), (stem, said, str(refused.value))


def test_the_list_of_those_who_go_is_read_by_its_grammar():
    """The lead's third reading of 52d99b9a, item 3, mended by the fourth round's method: what
    a list of names is (its parts joined by commas and 'and', each a collective, a count or a
    name; no word that excludes), each shape of the table read as it says or refused saying
    what was not understood; and a name is a whole name, never a part's last word (before,
    'all the people but Mr Pascoe' sent him alone, 'Mr Pascoe with Richd. Oliver' Oliver)."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    hands = len(TR._hands(cutter))
    for said, want, n in LIST_SHAPES:
        words = said  # as the order hands them on (`Order.said`: as he typed them)
        if isinstance(want, set):
            every, by_rating, count, rest = TR.read_counts(words)
            moved = {p.name for p in TR._persons(w, cutter, rest, laid=True)}
            assert (moved, count + sum(by_rating.values())) == (want, n), said
            continue
        with pytest.raises(TR.TransferError) as refused:
            every, by_rating, count, rest = TR.read_counts(words)
            TR._persons(w, cutter, rest, laid=True)
        assert want in str(refused.value), (said, str(refused.value))
        e = w.submit(f"transfer {said} from the Sherbourne to the Fly")
        assert e.kind == "order.rejected" and want.split(":")[0] in e.text, (said, e.text)
    assert len(TR._hands(cutter)) == hands and not cutter.dealings.boat.away


def test_the_small_words_of_the_third_reading():
    """Item 7: a second order after the ship's name is refused as one ('the Fly, Then Muster'
    was read as a name); a role nobody answers to is said as said ('the cook'); the prisoner is
    refused by his own prompt, in its words; and item 5: a ship he has never seen, with no hull
    of her own and not given him, is answered as an unknown name is."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    e = w.submit("transfer two hands to the Sherbourne, then muster")
    assert e.kind == "order.rejected" and "One order at a time" in e.text, e.text
    assert "Then Muster" not in e.text
    e = w.submit("transfer the purser to the Sherbourne")
    assert e.kind == "order.rejected" and "answers to 'the purser'" in e.text, e.text
    _wo(
        w,
        'ship: a brig "Distant" of Britain at 49 00 N 6 30 W, bound for Falmouth, '
        "intent: bound for Falmouth",
    )
    w.run(60)
    e = w.submit("transfer two hands to the Distant")
    assert "You know of no ship called the Distant hereabouts." in e.text, e.text
    me.confined_to = "the hold"
    e = w.submit("transfer two hands to the Sherbourne")
    assert e.kind == "order.rejected" and "You are a prisoner aboard the Fly" in e.text, e.text
    me.confined_to = ""


def _came_aboard(hull, since=0):
    return [x for x in hull.log if x.kind == "company.came_aboard" and x.tick >= since]


def _due(hull, stage):
    """The tick of the boat's next job of this stage (her road's own pace)."""
    return min(j.due_tick for j in hull.dealings.jobs if j.payload.get("stage") == stage)


def test_fifteen_hands_go_across_in_two_loads_by_the_boats_road():
    """Two loads of the boat (twelve and three) by the dealings' road to another hull: every
    man told off out of her muster at the order, the first twelve in the boat; each load into
    the Fly's watches and said in her log as the boat comes alongside her, the second when she
    has been back for it; the boat home at the booms at the end."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    before = len(TR._hands(cutter)), len(TR._hands(fly))
    given = w.clock.tick
    e = w.submit("transfer fifteen hands from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    assert "in two loads" in e.text
    assert len(cutter.dealings.boat.hands) == 12 and "away" in cutter.dealings.boat.words()
    assert (len(TR._hands(cutter)), len(TR._hands(fly))) == (before[0] - 15, before[1])
    refused = w.submit("transfer two hands from the Sherbourne to the Fly")
    assert refused.kind == "order.rejected" and "is away already" in refused.text
    first_at = _due(cutter, "alongside")
    w.run(first_at - w.clock.tick + 1)
    first = _came_aboard(fly, given)
    assert len(first) == 1 and first[0].tick == first_at
    assert "Twelve hands came aboard from the Sherbourne (the first load of two)" in first[0].text
    assert len(TR._hands(fly)) == before[1] + 12
    second_at = None
    for _ in range(60):
        w.run(60)
        if cutter.dealings.boat.load_no == 2:
            second_at = _due(cutter, "alongside")
            break
    assert second_at is not None
    w.run(second_at - w.clock.tick + 1)
    both = _came_aboard(fly, given)
    assert len(both) == 2 and both[1].tick == second_at
    assert "the second load of two" in both[1].text
    _until_home(w, cutter)
    assert (len(TR._hands(cutter)), len(TR._hands(fly))) == (before[0] - 15, before[1] + 15)
    crew = fly.ship.extra["crew"]
    assert len({s.id for s in crew.sailors}) == len(crew.sailors)  # told apart where they met
    assert any(s.id.endswith(":the ship") for s in crew.sailors)
    assert "the booms" in cutter.dealings.boat.words()


def test_hands_by_their_rating():
    """`six able seamen and four ordinary`: so many of each rating, said as ten hands."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()

    def rated(hull, rating):
        return sum(1 for s in TR._hands(hull) if s.rating is rating)

    able, ordinary = rated(fly, Rating.ABLE), rated(fly, Rating.ORDINARY)
    e = w.submit("transfer six able seamen and four ordinary from the Sherbourne to the Fly")
    assert e.kind == "company.transfer" and e.text.startswith("Ten hands"), e.text
    _until_home(w, cutter)
    assert (rated(fly, Rating.ABLE), rated(fly, Rating.ORDINARY)) == (able + 6, ordinary + 4)
    assert "ten hands sign the Fly's articles" in _came_aboard(fly)[-1].text


def test_a_person_by_name_is_rehomed_to_the_ship_he_goes_to():
    """`transfer Mr Cannon and two hands to the Sherbourne`, given aboard the Fly: her mate goes
    across with the first load, is put aboard the cutter and is of her company there."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    mate = next(p for p in fly.people.people if p.name == "Mr Cannon")
    e = w.submit("transfer Mr Cannon and two hands to the Sherbourne")
    assert e.kind == "company.transfer", e.text
    _until_home(w, fly)
    assert str(mate.hull) == str(cutter.id) and str(mate.home) == str(cutter.id)
    assert mate in cutter.people.people and mate not in fly.people.people
    assert "Mr Cannon and two hands came aboard from the Fly" in _came_aboard(cutter)[-1].text


def test_the_people_and_the_hands_leave_a_laid_up_ship_her_keepers():
    """From the cutter laid up, 'the people and the hands' moves every seaman and every person
    but her keepers (§4.1, JUDGEMENT): her mate stays, and so do her idlers, her ship-keepers.
    Ten of her seamen are taken out of her muster by hand first, so that the Fly berths the
    rest and the keepers' path is the one that runs."""
    from freesail.crew.model import Station
    from freesail.world.musters import take_out

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    seamen = [s for s in TR._hands(cutter) if s.station is not Station.IDLERS]
    take_out(cutter, seamen[:10])
    idlers = [s for s in TR._hands(cutter) if s.station is Station.IDLERS]
    e = w.submit("transfer the people and the hands from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    _until_home(w, cutter)
    left = TR._hands(cutter)
    assert left == idlers and len(left) >= TR.MERCHANT_SHIP_KEEPER_HANDS
    names = {p.name: str(p.hull) for p in w.registry.persons()}
    assert names["Mr Pearce"] == str(cutter.id)  # her mate, a keeper
    assert names["Mr Pascoe"] == names["Richd. Oliver"] == str(fly.id)
    assert TR._souls(fly) <= TR.berths(fly)


def test_the_refusals_in_words():
    """§6.3: the ship giving them left unable to be worked; a name she has nobody to answer to;
    the receiver past her berths; each refusal leaves both musters as they were."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()

    def counts():
        return len(TR._hands(cutter)), len(TR._hands(fly))

    was = counts()
    hands = len(TR._hands(fly))
    e = w.submit(f"transfer {hands - TR.worked_by(fly) + 1} hands to the Sherbourne")
    assert e.kind == "order.rejected"
    assert f"she wants {TR._count_words(TR.worked_by(fly))} to be worked" in e.text
    assert "Transfer fewer, or lay her up first" in e.text
    e = w.submit("transfer Mr Nobody to the Sherbourne")
    assert e.kind == "order.rejected" and "answers to 'Mr Nobody'" in e.text
    e = w.submit("transfer twenty hands from the Sherbourne to the Fly")
    assert e.kind == "order.rejected"
    souls = TR._number(TR._souls(fly))
    assert f"The Fly berths sixty; she has {souls}, and would have" in e.text, e.text
    assert counts() == was and not cutter.dealings.boat.away and not fly.dealings.boat.away


def test_the_refusals_of_the_road_and_the_order():
    """Way on her, beyond a boat's pull, a prisoner giving it, nobody of his commanding a ship,
    and a ship not his, each refused in words with nothing changed."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    was = len(TR._hands(cutter)), len(TR._hands(fly))
    cutter.ship.dyn.u = 3.0
    e = w.submit("transfer two hands from the Sherbourne to the Fly")
    assert e.kind == "order.rejected" and "The Sherbourne has 5.8 knots of way on her" in e.text
    cutter.ship.dyn.u = 0.0
    real = TR._between_m
    TR._between_m = lambda a, b: 3000.0
    try:
        e = w.submit("transfer two hands from the Sherbourne to the Fly")
    finally:
        TR._between_m = real
    assert e.kind == "order.rejected" and "beyond a boat's pull (one mile)" in e.text
    me.confined_to = "the hold"
    with pytest.raises(TR.TransferError, match="is a prisoner"):
        TR.transfer(w, me, fly, "two hands", giver=cutter)
    me.confined_to = ""
    with pytest.raises(TR.TransferError, match="You command no ship here"):
        TR.transfer(w, None, fly, "two hands", giver=cutter)
    _wo(
        w,
        'ship: a brig "Hind" of Britain at 50 09.8 N 5 02.2 W, bound for Falmouth, '
        "intent: bound for Falmouth",
    )
    w.run(60)
    hind = w.hulls[str(w.sea_vessels.find("Hind").id)]
    with pytest.raises(TR.TransferError, match="The Hind is not yours to man"):
        TR.transfer(w, me, hind, "two hands")
    assert (len(TR._hands(cutter)), len(TR._hands(fly))) == was


def test_the_refusals_name_the_ships_that_are_here_in_the_worlds_words():
    """The lead's reading of ab0ade58: no refusal names the Amazon or the Fly whatever ships
    exist, and none is in the director's words (an observed world, a prompt, a world)."""
    import types

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    e = w.submit("transfer some of the men")
    assert e.kind == "order.rejected" and "'transfer twenty hands to the Fly'" in e.text, e.text
    texts = [e.text]
    e = w.submit("take command of the Sherbourne, and leave her")
    assert e.kind == "order.rejected" and "Say how the Fly is left" in e.text, e.text
    texts.append(e.text)
    for order in (
        "transfer two hands to the Nonesuch",
        "transfer Mr Nobody to the Sherbourne",
        "transfer twenty hands from the Sherbourne to the Fly",
        "transfer two hands to the Sherbourne, and lay the Fly up",
        "transfer to the Sherbourne",
        "take command of the Nonesuch",
    ):
        e = w.submit(order)
        assert e.kind == "order.rejected", order
        texts.append(e.text)
    for said in texts:
        reason = said.split("): ", 1)[-1]
        assert "Amazon" not in reason and "prompt" not in reason and "world" not in reason, said
    with pytest.raises(TR.TransferError, match="^You command no ship here"):
        TR.transfer(types.SimpleNamespace(observed=True), me, fly, "two hands")


def test_a_ships_name_is_answered_in_the_orders_own_words():
    """The lead's second reading of 4dda3dfe, item 4: an unknown name is refused in the order's
    words, naming no sail on the sea; a ship with no hull of her own, beyond his reach; an
    observed world, none of his. Each branch played or called."""
    import types

    from freesail.orders.command import ship_for_him
    from freesail.orders.errors import OrderError

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    e = w.submit("transfer two hands to the Nonesuch")
    assert e.kind == "order.rejected"
    assert "You know of no ship called the Nonesuch hereabouts." in e.text, e.text
    assert "the sail" not in e.text and "Sherbourne" not in e.text
    e = w.submit("take command of the Nonesuch")
    assert "You know of no ship called the Nonesuch hereabouts." in e.text, e.text
    _wo(
        w,
        'ship: a brig "Distant" of Britain at 49 00 N 6 30 W, bound for Falmouth, '
        "intent: bound for Falmouth",
    )
    w.run(60)
    assert w.sea_vessels.find("Distant").crew is None
    e = w.submit("transfer two hands to the Distant")
    assert e.kind == "order.rejected" and "no ship called the Distant" in e.text, e.text
    with pytest.raises(OrderError, match="^You command no ship here"):
        ship_for_him(types.SimpleNamespace(observed=True), "the Fly")
    assert ship_for_him(w, "the ship") is fly and ship_for_him(w, "Fly") is fly


def test_he_knows_of_his_own_ships_and_of_a_sail_in_sight_whose_name_is_made_out():
    """The lead's ruling on the fourth reading (no search of a log): `knowledge.knows_of` by its
    cases. His own three kinds (the ship he commands, the one he left, one given him); a sail
    close aboard whose name the lookout has made out; a sail in sight not yet named (answered by
    what is made out of her, her name never said back); ships named like a port and like a
    sail, unknown to him; a ship met and gone."""
    from freesail.world import crews as K
    from freesail.world.geo import parse_position
    from freesail.world.knowledge import knows_of

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    for spec in (
        'ship: a brig "Hind" of Britain at 50 09.8 N 5 02.2 W, bound for Falmouth, '
        "intent: bound for Falmouth",
        # open of the harbour's mouth (at 4 58.5 W, where she lay, St Anthony's ground hides her)
        'ship: a lugger "Kestrel" of Britain at 50 07.2 N 5 01.2 W, bound for Falmouth, '
        "intent: bound for Falmouth",
        'ship: a brig "Falmouth" of Britain at 49 00 N 6 30 W, bound for Plymouth, '
        "intent: bound for Plymouth",
        'ship: a brig "Jib" of Britain at 49 00 N 6 40 W, bound for Plymouth, '
        "intent: bound for Plymouth",
        # at Plymouth's anchorage, forty miles off: given him in play, never in sight
        'ship: a brig "Lark" of Britain at 50 20.5 N 4 08.9 W, bound for Plymouth, '
        "intent: bound for Plymouth",
    ):
        _wo(w, spec)
    _wo(w, f'command: a new command for {me.name}: the brig "Lark" at Plymouth')
    w.run(180)

    def known(name):
        return knows_of(w, w.sea_vessels.find(name))

    assert known("Fly") and known("Sherbourne") and known("Lark")  # his three kinds
    # close aboard, what she is made out ('a merchant brig, deep laden') and not her name
    assert not known("Hind")
    e = w.submit("transfer two hands to the brig")
    assert e.kind == "order.rejected" and "The brig is no ship of yours." in e.text, e.text
    assert "Hind" not in e.text
    assert w.submit("hail the brig").kind == "hail.answered"  # 'The Hind of Plymouth ...'
    w.run(60)
    assert known("Hind")  # her name made out, by her hail
    assert not known("Kestrel") and not known("Falmouth") and not known("Jib")
    e = w.submit("transfer two hands to the lugger")
    assert e.kind == "order.rejected" and "The lugger is no ship of yours." in e.text, e.text
    assert "Kestrel" not in e.text
    for name in ("Falmouth", "Jib", "Kestrel"):
        e = w.submit(f"transfer two hands to the {name}")
        assert f"You know of no ship called the {name} hereabouts." in e.text, e.text
    e = w.submit("transfer two hands to the Hind")
    assert "The Hind is not yours to man" in e.text, e.text
    # the lugger gone behind St Anthony's ground: no sail he has in sight
    lugger = w.sea_vessels.find("Kestrel")
    if lugger.crew is not None and lugger.crew.awake:
        K.demote(w, lugger)
    lugger.position = parse_position("50 07.2 N 4 58.5 W")
    w.run(60)
    e = w.submit("transfer two hands to the lugger")
    assert "You know of no ship called the lugger hereabouts." in e.text, e.text
    # the Hind gone out of sight: met and gone, and he knows of her no longer
    hind = w.sea_vessels.find("Hind")
    if hind.crew is not None and hind.crew.awake:
        K.demote(w, hind)
    hind.position = parse_position("48 30 N 7 30 W")
    w.run(120)
    assert not known("Hind")


def test_the_refusals_played_by_the_order():
    """The lead's second reading, item 6, played and not patched: a merchantman's hands are not
    entered in a King's ship by a transfer (the Sherbourne a King's cutter by her papers, the
    Fly's hands refused her: the cut's reading, item 6, "by the Admiralty's order" being untrue
    of merchant hands); a prisoner gives no order to a company; a ship not his is not his to
    man; each by the order at his prompt, nothing changed."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(papers={"service": "kings"})
    was = len(TR._hands(cutter)), len(TR._hands(fly))
    e = w.submit("transfer two hands to the Sherbourne")
    assert e.kind == "order.rejected"
    assert e.text.endswith(
        "The Fly's hands are signed on her articles; a transfer does not enter them in the "
        "King's ship Sherbourne."
    ), e.text
    _wo(
        w,
        'ship: a brig "Hind" of Britain at 50 09.8 N 5 02.2 W, bound for Falmouth, '
        "intent: bound for Falmouth",
    )
    w.run(60)
    assert w.submit("hail the brig").kind == "hail.answered"  # her name known by her answer
    w.run(60)
    e = w.submit("transfer two hands to the Hind")
    assert e.kind == "order.rejected" and "The Hind is not yours to man" in e.text, e.text
    me.confined_to = "the hold"
    e = w.submit("transfer two hands to the Sherbourne")
    assert e.kind == "order.rejected" and "You are a prisoner aboard the Fly" in e.text, e.text
    me.confined_to = ""
    assert (len(TR._hands(cutter)), len(TR._hands(fly))) == was


def test_alongside_the_men_cross_by_the_gangway_at_the_order():
    """Within `ALONGSIDE_M` of each other there is no boat: the men go across over the gangway
    at the order, into her watches, said in both logs."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    was = len(TR._hands(cutter)), len(TR._hands(fly))
    real = TR._between_m
    TR._between_m = lambda a, b: 20.0
    try:
        e = w.submit("transfer Mr Pascoe and three hands from the Sherbourne to the Fly")
    finally:
        TR._between_m = real
    assert e.kind == "company.transfer", e.text
    assert "lying alongside, over the gangway" in e.text
    assert (len(TR._hands(cutter)), len(TR._hands(fly))) == (was[0] - 3, was[1] + 3)
    assert not cutter.dealings.boat.away
    line = _came_aboard(fly)[-1].text
    assert line.startswith("Mr Pascoe and three hands came aboard from the Sherbourne over")
    assert [x for x in cutter.log if x.kind == "company.went_across"]


def test_the_tail_lays_up_the_ship_her_people_leave():
    """'..., and lay the Sherbourne up', given aboard the Fly of the Sherbourne he left to Mr
    Pearce: her hands go and she is laid in ordinary at Falmouth, her keepers alone wanted."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    assert cutter.vessel.regime != "in ordinary"
    e = w.submit("transfer two hands from the Sherbourne to the Fly, and lay the Sherbourne up")
    assert e.kind == "company.transfer", e.text
    assert cutter.vessel.regime == "in ordinary"
    assert TR.worked_by(cutter) == TR.MERCHANT_SHIP_KEEPER_HANDS


def test_between_two_kings_ships_the_company_is_turned_over_by_the_admiraltys_order():
    """A King's ship's company to another King's ship is turned over by the Admiralty's order,
    not by her captain's (§6.3, FROM MEMORY): refused in words, nothing changed."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    real = TR._service
    TR._service = lambda hull: "kings"
    try:
        e = w.submit("transfer two hands from the Sherbourne to the Fly")
    finally:
        TR._service = real
    assert e.kind == "order.rejected"
    assert "turned over to the Fly by the Admiralty's order, not by her captain's" in e.text


def test_a_kings_ships_company_is_not_turned_over_to_a_merchantman():
    """The Amazon left to her first lieutenant: her people are borne on the King's books, and
    go to no merchantman (FROM MEMORY: turned over by the Admiralty's order)."""
    from tests.test_ship_changed import fly_taken_up

    w, fly, me, e = fly_taken_up()
    e = w.submit("transfer twenty hands from the Amazon to the Fly")
    assert e.kind == "order.rejected" and "borne on the King's books" in e.text, e.text


def test_a_checkpoint_with_a_load_in_the_boat_carries_on_to_the_same_end(tmp_path):
    """Fast: a checkpoint taken with the first load in the boat, loaded, carries on to the same
    musters and the same lines as the world it was taken from."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    assert w.submit("transfer fifteen hands from the Sherbourne to the Fly").kind == (
        "company.transfer"
    )
    w.run(120)
    assert cutter.dealings.boat.hands
    cp = replay.write_checkpoint(w, tmp_path / "load.checkpoint")
    _header, resumed = replay.read_checkpoint(cp)
    assert len(resumed.first_hull.dealings.boat.hands) == len(cutter.dealings.boat.hands) == 12
    assert TR.on_passage(resumed.first_hull) == TR.on_passage(cutter) == (12, 3, "Fly")
    for world in (w, resumed):
        _until_home(world, world.first_hull)
    fid = str(fly.id)
    assert len(TR._hands(resumed.hulls[fid])) == len(TR._hands(fly))
    assert len(TR._hands(resumed.first_hull)) == len(TR._hands(cutter))
    lines = [x.text for x in _came_aboard(fly)]
    assert [x.text for x in _came_aboard(resumed.hulls[fid])] == lines and len(lines) == 2


def test_the_men_on_passage_are_counted_where_a_reader_finds_them():
    """The lead's ruling on the one road: the hands in the boat and those told off for her next
    load are in neither muster, but the giver's muster says them, her reading counts them as
    her people on passage, and the receiver berths them from the order."""
    from freesail.api.queries import muster_lines
    from freesail.api.readings import ship_words

    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    souls = TR._souls(fly)
    e = w.submit("transfer fifteen hands from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    said = muster_lines(cutter)
    want = "Of her company out of the muster: twelve hands in the boat for the Fly, three hands "
    assert any(line.startswith(want) for line in said), said
    assert "souls by the muster, and 15 on passage to the Fly." in ship_words(cutter)
    assert TR._souls(fly) == souls + 15
    _until_home(w, cutter)
    assert TR.on_passage(cutter) == (0, 0, "") and TR._souls(fly) == souls + 15
    assert not any("out of the muster" in line for line in muster_lines(cutter))


def test_a_boat_on_no_transfer_checkpoints_as_before_and_an_old_state_loads():
    """The lead's ruling on the one road: `BoatState`'s transfer fields stay out of a checkpoint
    while empty (a boat on any other errand pickles as before them), and a state written before
    them loads with them empty."""
    import pickle

    from freesail.world.ports import _TRANSFER_FIELDS, BoatState

    away = BoatState(away=True, errand="to_ship", to_hull="ship-1", to_name="Fly")
    state = away.__getstate__()
    assert not set(_TRANSFER_FIELDS) & set(state)
    old = BoatState.__new__(BoatState)
    old.__dict__.update(state)  # as a checkpoint from before them holds her
    back = pickle.loads(pickle.dumps(old))
    assert back == away and back.hands == () and back.load_of == 0
    moving = BoatState(away=True, hands=("a hand",), load_no=1, load_of=2)
    assert {"hands", "load_no", "load_of"} <= set(moving.__getstate__())


def test_a_save_with_a_transfer_replays_to_the_same_logs(tmp_path):
    """The order is journaled: the save replays to the same digests of both ships' logs, and a
    checkpoint taken with a load in the boat carries on to the same logs."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up()
    order = "transfer fifteen hands from the Sherbourne to the Fly"
    assert w.submit(order).kind == "company.transfer"
    w.run(120)
    cp = replay.write_checkpoint(w, tmp_path / "transfer.checkpoint")
    _header, resumed = replay.read_checkpoint(cp)
    for world in (w, resumed):
        _until_home(world, world.first_hull)
    fid = str(fly.id)
    assert resumed.hulls[fid].log.digest() == w.hulls[fid].log.digest()
    assert resumed.first_hull.log.digest() == w.first_hull.log.digest()
    data = json.loads(json.dumps(w.save()))
    copy = replay.replay(data, ship_factory)
    assert copy.hulls[fid].log.digest() == w.hulls[fid].log.digest()
    assert copy.first_hull.log.digest() == w.first_hull.log.digest()
    assert len(TR._hands(copy.hulls[fid])) == len(TR._hands(fly))


def test_a_scenarios_whole_name_answers_without_its_title():
    """The fourth reading, item 5: 'john smith' answers for Mr John Smith (a name a scenario
    gives whole), as do 'Mr Smith', 'Smith' and 'Mr John Smith'; 'john' alone and 'Mr John' do
    not, the surname being the last word of the name."""
    from types import SimpleNamespace

    smith = SimpleNamespace(name="Mr John Smith", role="supercargo")
    for said in (
        "john smith",
        "John Smith",
        "Mr John Smith",
        "mr smith",
        "Smith",
        "the supercargo",
    ):
        assert TR.name_shaped(said.lower()) and TR._answers_to(smith, said), said
    for said in ("john", "Mr John", "John Smith Jones"):
        assert not TR._answers_to(smith, said), said


# -- the cut's reading, item 1: a person's muster row travels with him ----------------------


def _mustered(hull) -> str:
    """The muster's own reading of a hull, joined (`Crew.describe`)."""
    crew = hull.ship.extra["crew"]
    return " ".join(crew.describe(hull.clock))


def _row(hull, person):
    crew = hull.ship.extra["crew"]
    return crew.by_id.get(person.sailor_id)


def test_a_persons_muster_row_moves_with_him_at_the_take_up_and_the_transfer():
    """The cut's reading, item 1: a person moved keeps no row in his old ship's muster. At the
    take-up his row leaves the cutter's muster and joins the Fly's, his own (his whole name),
    and the musters' own readings say so on both ships; a man moved by name in a transfer the
    same; and his whole name is read from his new ship's muster ('Silas Pascoe' answers)."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    row = _row(fly, me)
    assert row is not None and row.name.endswith("Bowen"), row
    assert _row(cutter, me) is None
    assert not any(s.name.endswith("Bowen") for s in cutter.ship.extra["crew"].sailors)
    assert "Bowen" not in _mustered(cutter) and "Bowen" in _mustered(fly)
    cut = cutter.ship.extra["crew"].complement
    pascoe = next(p for p in cutter.people.people if p.name == "Mr Pascoe")
    whole = TR.whole_name(cutter, pascoe)
    e = w.submit("transfer Mr Pascoe from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    for _ in range(40):
        w.run(60)
        if str(pascoe.hull) == str(fly.id):
            break
    assert pascoe.home == str(fly.id) and _row(fly, pascoe) is not None
    assert _row(fly, pascoe).name == whole and _row(cutter, pascoe) is None
    assert cutter.ship.extra["crew"].complement == cut - 1
    assert whole.split()[-1] not in _mustered(cutter) and whole in _mustered(fly)
    # read from his new ship's muster by his whole name, and told from her own men
    e = w.submit(f"transfer {whole} to the Sherbourne")
    assert e.kind == "company.transfer", e.text


def test_a_wound_given_after_the_move_lands_on_the_man_moved():
    """The cut's reading, item 1: after the take-up his row is his own in the Fly's muster, so
    a wound written to it is his ('Mr Bowen, wounded'), never her late master's."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    crew = fly.ship.extra["crew"]
    master = crew.posts["master"]  # her late master, who bore the id 's001' he came with
    assert master.name == "Thos. Bradley", master
    row = _row(fly, me)
    # the row his id finds is his own (his whole name), not the late master's (the last
    # round, item 5: before, a row of either man passed)
    assert row is not None and row is not master and row.name == "Adam Bowen", row
    others = [s for s in crew.sailors if s is not row]
    row.hurt = "wounded"
    said = w.submit("where is mr bowen").text
    assert "Mr Bowen, wounded" in said, said
    assert not any(s.hurt for s in others)
    # the other man stays whole: his row, his post, his name, and no wound in his reading
    assert crew.by_id[master.id] is master and crew.posts["master"] is master
    assert master.name == "Thos. Bradley" and not master.hurt and master.fit
    said = w.submit("where is mr bradley").text
    assert "wounded" not in said and "Bradley" in said, said


def test_what_she_keeps_is_counted_as_what_she_wants():
    """The cut's reading, item 2: her want is one watch at her sail-handling stations, and what
    she keeps is counted the same way, her fit hands at those stations (before, every hand off
    the quarterdeck, the idlers and the unfit among them). One more than she can spare is
    refused, the words counting her sail hands."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    want = TR.worked_by(cutter)
    sail = len(TR._sail_hands(cutter))
    spare = sail - want
    assert spare > 0 and len(TR._hands(cutter)) > sail  # idlers and others besides
    e = w.submit(f"transfer {spare + 1} hands from the Sherbourne to the Fly")
    assert e.kind == "order.rejected", e.text
    assert f"would keep {TR._number(want - 1)}" in e.text and f"wants {TR._number(want)}" in e.text
    e = w.submit(f"transfer {spare} hands from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    _until_home(w, cutter)
    assert len(TR._sail_hands(cutter)) == want


@pytest.mark.parametrize("which", ["Fly", "Sherbourne"])
def test_a_transfer_is_refused_while_either_ship_is_at_quarters(which):
    """The cut's reading, item 4 (ruled): a transfer at quarters took the man at the helm and
    billed nobody it brought; it is refused while either ship is at quarters, saying what to
    do first, nothing moved."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    ship = fly if which == "Fly" else cutter
    e = ship.submit("beat to quarters") if ship is not fly else w.submit("beat to quarters")
    w.run(60)
    quarters = ship.ship.extra.get("quarters")
    assert quarters is not None and quarters.at_quarters, e.text
    hands = len(TR._hands(cutter)), len(TR._hands(fly))
    e = w.submit("transfer two hands from the Sherbourne to the Fly")
    assert e.kind == "order.rejected", e.text
    assert f"The {which} is at quarters" in e.text and "Secure the guns, or pipe down" in e.text
    assert (len(TR._hands(cutter)), len(TR._hands(fly))) == hands


def test_the_words_of_the_cuts_reading():
    """The cut's reading, item 6: a rating none of whom is fit and free is said as such; a
    hyphened number is a count; a man aboard who may not go is told why (you yourself, her
    cook among her idlers, one of her hands)."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    e = w.submit("transfer two marines from the Fly to the Sherbourne")
    assert (
        e.kind == "order.rejected"
        and "The Fly has no marines fit and free; two were asked." in (e.text)
    ), e.text
    every, by_rating, count, rest = TR.read_counts("twenty-six hands")
    assert (count, rest) == (26, []), (count, rest)
    e = w.submit("transfer Mr Bowen from the Fly to the Sherbourne")
    assert e.kind == "order.rejected" and "You are not moved by a transfer" in e.text, e.text
    e = w.submit("transfer the cook from the Fly to the Sherbourne")
    assert e.kind == "order.rejected" and "her cook, is one of the Fly's idlers" in e.text, e.text
    hand = next(s for s in TR._sail_hands(fly))
    e = w.submit(f"transfer {hand.name} from the Fly to the Sherbourne")
    assert e.kind == "order.rejected" and "her hands go by their number" in e.text, e.text


# -- the last round, item 1: a person's post travels with his row; ids never twice -----------


def _officer_lines(hull) -> list[str]:
    return [
        x for x in hull.ship.extra["crew"].describe(hull.clock) if x.startswith(("Mr.", "Captain"))
    ]


def test_a_moved_officer_keeps_his_post_where_she_has_none_and_reads_by_his_rating_else():
    """The last round, item 1 (ruled): his post is his own and travels with his row. At the
    take-up he commands her, and holds her captain's post where nobody does ('Captain Adam
    Bowen.'); her late master keeps his. A boatswain moved to a ship that has one is carried
    by his rating ('Mr. Silas Pascoe, <his rating>.'), never 'None'."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    assert "Captain Adam Bowen." in _officer_lines(fly), _officer_lines(fly)
    assert "Mr. Thos. Bradley, master." in _officer_lines(fly)
    assert not any("Bowen" in x for x in _officer_lines(cutter))
    pascoe = next(p for p in cutter.people.people if p.name == "Mr Pascoe")
    whole = TR.whole_name(cutter, pascoe)
    e = w.submit("transfer Mr Pascoe from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    _until_home(w, cutter)
    row = fly.ship.extra["crew"].by_id[pascoe.sailor_id]
    assert row.post is None  # the Fly has her boatswain
    assert f"Mr. {whole}, {row.rating.value}." in _officer_lines(fly), _officer_lines(fly)
    assert not any("None" in x for x in _officer_lines(fly) + _officer_lines(cutter))
    assert not any(whole in x for x in _officer_lines(cutter))


def test_a_surgeon_moved_to_a_ship_with_none_is_her_surgeon():
    """The last round, item 1: run, not read. Her boatswain made her surgeon by his row's post,
    moved to the Fly (who has none): the Fly's health keeper finds him her surgeon, and the
    Sherbourne's finds none."""
    from freesail.crew.health import Health

    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    pascoe = next(p for p in cutter.people.people if p.name == "Mr Pascoe")
    crew = cutter.ship.extra["crew"]
    crew.by_id[pascoe.sailor_id].post = "surgeon"
    crew.reindex()
    assert Health(cutter).surgeon() is crew.by_id[pascoe.sailor_id]
    assert Health(fly).surgeon() is None
    e = w.submit("transfer Mr Pascoe from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    _until_home(w, cutter)
    surgeon = Health(fly).surgeon()
    assert surgeon is not None and surgeon.id == pascoe.sailor_id
    assert Health(cutter).surgeon() is None
    assert any(
        x.endswith(", surgeon.") and TR.whole_name(fly, pascoe) in x for x in _officer_lines(fly)
    )


def test_no_two_men_bear_one_id_by_way_of_a_third_ship():
    """The last round, item 1: a Sherbourne man moved to the Fly is told apart by the ship he
    came from; a third ship's man of the same id, come by the Sherbourne to the Fly, is told
    apart again, never given the id the Fly has already."""
    from freesail.world import crews as K
    from freesail.world.musters import join, take_out

    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    _wo(
        w,
        'ship: a cutter "Wren" of Britain at 50 09.8 N 5 02.2 W, bound for Falmouth, '
        "intent: bound for Falmouth",
    )
    wren, wren_hull = K.station_world(w, "Wren")
    first = next(s for s in TR._hands(cutter) if s.id in fly.ship.extra["crew"].by_id)
    sid = first.id
    take_out(cutter, [first])
    join(fly, [first], came_from=str(cutter.id))
    second = wren_hull.ship.extra["crew"].by_id[sid]
    take_out(wren_hull, [second])
    join(cutter, [second], came_from=str(wren_hull.id))
    take_out(cutter, [second])
    join(fly, [second], came_from=str(cutter.id))
    ids = [s.id for s in fly.ship.extra["crew"].sailors]
    assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
    assert first.id != second.id


def test_men_who_come_aboard_a_ship_at_quarters_are_on_her_bill():
    """The last round, item 2 (ruled): the Fly beats to quarters while the Sherbourne's boat
    has a load in her; the men who arrive are told off to her bill as her own hands left over
    are when quarters is beaten (the trimmers, the powder, the marines), none unbilled, and
    nobody already at quarters moved."""
    from freesail.crew.model import Station

    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    before = {s.id for s in TR._hands(fly)}
    e = w.submit("transfer eight hands from the Sherbourne to the Fly")
    assert e.kind == "company.transfer", e.text
    assert w.submit("beat to quarters").kind != "order.rejected"
    quarters = fly.ship.extra["quarters"]
    billed = {s.id: s.quarters for s in TR._hands(fly) if s.quarters}
    _until_home(w, cutter)
    assert quarters.at_quarters
    came = [s for s in TR._hands(fly) if s.id not in before]
    assert len(came) == 8
    unbilled = [
        s.id
        for s in fly.ship.extra["crew"].sailors
        if s.fit and s.station is not Station.QUARTERDECK and not s.quarters
    ]
    assert not unbilled, unbilled
    assert {s.id: s.quarters for s in TR._hands(fly) if s.id in billed} == billed


def test_the_last_rounds_sentences():
    """The last round, item 4: the verb by the number ('one was asked'); and 'you are not
    moved' offers taking command of her only where she is his to take up (here she is his
    own ship already)."""
    w, cutter, fly, me = cutter_and_the_fly_taken_up(", and leave the Sherbourne to Mr Pearce")
    e = w.submit("transfer one marine from the Fly to the Sherbourne")
    assert e.kind == "order.rejected", e.text
    assert e.text.endswith("The Fly has no marines fit and free; one was asked."), e.text
    e = w.submit("transfer Mr Bowen from the Fly to the Sherbourne")
    assert e.text.endswith("You are not moved by a transfer: go across in the boat yourself."), (
        e.text
    )


@pytest.mark.parametrize("stem", COMPANY_FILES)
def test_every_hand_of_every_muster_is_answered_by_his_name(stem):
    """The last round, item 4, over the data: every row of every company file's muster that is
    no person of hers, said by his name as the muster has it ('Danl. Ellicott', 'Abm.
    Russell'), is answered as the man he is (one of her idlers, or one of her hands), never
    'nobody answers'."""
    import yaml

    from freesail.api.session import make_world

    doc = yaml.safe_load((Path(__file__).parent.parent / f"data/people/{stem}.yaml").read_text())
    w = make_world(7, doc["ship"])
    me = knowledge.players_person(w)
    giver = w.players
    persons = {p.sailor_id for p in giver.people.people}
    for s in giver.ship.extra["crew"].sailors:
        if s.id in persons:
            continue
        key = " ".join(s.name.replace('"', " ").split()).lower()
        said = TR._why_not_moved(w, giver, key, s.name, me)
        assert not said.startswith("Nobody"), (stem, s.name, said)
        assert s.name in said, (stem, s.name, said)
