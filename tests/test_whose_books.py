"""Every man carries whose books he is on, and it goes with him (package 151; S-B's successor;
the lead's ruling of 1 January 2027 on five musts of two players' play of 33599466b).

The mark that a man in our watches was the Juno's was a list kept beside our boat: dropped as
the boat left to take them home and not put again when she was recalled; not read by the draw
for a loan, which lent the Juno her own men back as ours; not carried into a boat that was then
lost. It is on the man now (`Sailor.books`), and every count here is read off the men.

Each scene is the player's, by orders. After every step `whole` adds up both ships: nobody
twice, nobody lost, nobody on the wrong books.
"""

from __future__ import annotations

import json

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
from freesail.world.musters import books_of
from tests.test_hands_lent_and_taken_off import COMPANY, beside, boat_home, hands, said


def _muster(hull) -> list:
    return list(hull.ship.extra["crew"].sailors)


def _afloat(hull) -> list:
    """The hands in her boat and told off for it: out of every muster, and somebody's."""
    boat = hull.dealings.boat
    return list(boat.hands) + [s for load, _ in boat.loads for s in load]


def whole(ships, belong: dict[str, int]) -> dict[str, int]:
    """Nobody twice, nobody lost, nobody on the wrong books: every man is in one muster or one
    boat; a man in the muster of the ship whose books he is on carries no mark; and each ship's
    own (in her muster unmarked, and wherever they carry her books) are as many as she began
    with. Returns how many are in each ship's muster."""
    seen: set[int] = set()
    owned = {str(h.id): 0 for h in ships}
    for h in ships:
        for s in _muster(h):
            assert id(s) not in seen, f"{s.name} is twice"
            seen.add(id(s))
            assert books_of(s) != str(h.id), f"{s.name} is marked another's in his own ship"
            owned[books_of(s) or str(h.id)] += 1
        for s in _afloat(h):
            assert id(s) not in seen, f"{s.name} is in a boat and a muster"
            seen.add(id(s))
            assert books_of(s), f"{s.name} is in the boat on nobody's books"
            owned[books_of(s)] += 1
    assert owned == belong, (owned, belong)
    return {str(h.id): len(_muster(h)) for h in ships}


def _two():
    w, _vessel, juno = beside("a frigate", "Juno")
    assert w.world_order(COMPANY.format("Juno")).data.get("result") == "done"
    ships = (w.players, juno)
    belong = {str(h.id): hands(h) for h in ships}
    whole(ships, belong)
    return w, juno, ships, belong


def _order(w, words: str) -> str:
    out = w.submit(words)
    assert out.kind != "order.rejected", (words, out.text)
    return out.text


def _lies_home(w, ships, belong, ticks: int = 3000) -> None:
    """The boat home, and not away again in the next fifty minutes."""
    boat_home(w)
    for _ in range(ticks // 30):
        w.run(30)
        assert not w.dealings.boat.away, "she went out again"
    whole(ships, belong)


@pytest.mark.parametrize(
    "order",
    [
        "send the boat to the Juno for twenty hands",
        "send the boat to the Juno for her people",
        "send the boat to the Juno for our hands",
    ],
    ids=["twenty hands", "her people", "our hands"],
)
def test_a_boat_sent_to_take_hands_off_is_recalled_and_is_not_sent_again(order):
    """Player B's must 1: recalled while she pulls, she came alongside and went away again in
    the same second, four times for four recalls. Recalled, she is home and stays."""
    w, juno, ships, belong = _two()
    if "our hands" in order:
        _order(w, "send the boat to the Juno with fifteen hands")
        boat_home(w)
        whole(ships, belong)
    before = {str(h.id): hands(h) for h in ships}
    _order(w, order)
    w.run(150)
    assert "recalled from her errand to the Juno" in _order(w, "recall the boat")
    whole(ships, belong)
    _lies_home(w, ships, belong)
    assert {str(h.id): hands(h) for h in ships} == before


def test_recalled_while_she_pulls_back_with_a_load_she_brings_it_and_is_not_sent_again():
    """The same must, its other half: with the first twelve in her and eight to come she was
    "pulling back already", and went again. She brings the twelve, and the eight stay."""
    w, juno, ships, belong = _two()
    ours, hers = hands(w.players), hands(juno)
    _order(w, "send the boat to the Juno for twenty hands")
    for _ in range(400):
        if len(w.dealings.boat.hands) == 12:
            break
        w.run(10)
    whole(ships, belong)
    told = _order(w, "recall the boat")
    assert "is not sent again for" in told, told
    _lies_home(w, ships, belong)
    assert (hands(w.players), hands(juno)) == (ours + 12, hers - 12)
    assert len(w.dealings.hands_here_of(juno.id)) == 12


def test_her_hands_going_home_recalled_are_hers_in_our_watches_still():
    """Player B's must 2: twelve of hers in our watches, sent home and the boat recalled: they
    were in our watches with no mark, "None of the Juno's hands are in our watches", and she
    twelve short for good. They are hers still, our list says so, and the next boat takes
    them home."""
    w, juno, ships, belong = _two()
    ours, hers = hands(w.players), hands(juno)
    _order(w, "send the boat to the Juno for twelve hands")
    boat_home(w)
    whole(ships, belong)
    _order(w, "send the boat to the Juno with her hands")
    w.run(120)
    whole(ships, belong)
    _order(w, "recall the boat")
    _lies_home(w, ships, belong)
    assert (hands(w.players), hands(juno)) == (ours + 12, hers - 12)
    assert len(w.dealings.hands_here_of(juno.id)) == 12
    listed = w.submit("the people").text
    assert "Twelve hands of the Juno's are in her watches, on their own ship's books." in listed
    assert said(w, "company.taken_off")[-1].startswith("Twelve hands of the Juno's came aboard")
    _order(w, "send the boat to the Juno with her hands")
    _lies_home(w, ships, belong)
    assert (hands(w.players), hands(juno)) == (ours, hers) and not w.dealings.hands_of


@pytest.mark.parametrize("whose", ["hers", "ours"])
def test_men_in_a_boat_that_is_lost_are_counted_and_said_to_both_decks(whose):
    """Player B's must 3: twelve of the Juno's in our boat pulling back, and the boat swamped:
    both logs silent of them, and the two ships mustering twelve fewer. The same with ours
    coming home. They are picked up (no drowning is invented), counted, and each deck told."""
    w, juno, ships, belong = _two()
    if whose == "ours":
        _order(w, "send the boat to the Juno with ten hands")
        boat_home(w)
        _order(w, "send the boat to the Juno for our hands")
        n = 10
    else:
        _order(w, "send the boat to the Juno for twelve hands")
        n = 12
    for _ in range(400):
        if len(w.dealings.boat.hands) == n:
            break
        w.run(10)
    assert len(w.dealings.boat.hands) == n
    whole(ships, belong)
    assert w.world_order("aboard: the boat swamped").data.get("result") == "done"
    w.run(30)
    whole(ships, belong)
    assert not w.dealings.boat.hands and w.dealings.boat.lost
    lost = said(w.players, "boat.lost")[-1]
    assert "picked up by" in lost, lost
    up = [t for h in ships for t in said(h, "company.picked_up")]
    assert up, "nobody was told who was picked up"
    where = {str(h.id): len(h.dealings.hands_here_of(o.id)) for h, o in (ships, ships[::-1])}
    if whose == "hers" and where[str(w.players.id)] == n:
        # picked up by us: hers in our watches, on her books, and her deck told so
        assert any(
            t.startswith("Twelve of ours, in the Amazon's boat")
            for t in said(juno, "company.picked_up")
        ), up


def test_a_loan_passes_over_the_other_ships_men_and_everybody_is_home_by_the_words():
    """Player A's must 1: twenty of hers taken off, twenty lent, her hands sent home, our hands
    fetched: "everybody is home by the words", and the musters were 274 and 254, ten of the
    Juno's ours for good: the draw for the loan took her own men and lent them back as ours.
    The loan is of ours alone, and both ships end as they began."""
    w, juno, ships, belong = _two()
    ours, hers = hands(w.players), hands(juno)
    _order(w, "send the boat to the Juno for twenty hands")
    boat_home(w)
    whole(ships, belong)
    _order(w, "send the boat to the Juno with twenty hands")
    boat_home(w)
    whole(ships, belong)
    # twenty of hers with us, twenty of ours with her, and none of hers gone back as ours
    assert len(w.dealings.hands_here_of(juno.id)) == 20
    assert len(juno.dealings.hands_here_of(w.players.id)) == 20
    assert (hands(w.players), hands(juno)) == (ours, hers)
    _order(w, "send the boat to the Juno with her hands")
    boat_home(w)
    whole(ships, belong)
    _order(w, "send the boat to the Juno for our hands")
    boat_home(w)
    assert whole(ships, belong) == belong
    assert not w.dealings.hands_of and not juno.dealings.hands_of


def test_a_prizes_crew_is_counted_as_it_is_and_ours_in_her_are_ours():
    """Player A's must 2: a prize of ours, eight hands and a prize master in her. Ten hands
    lent her, and `the prize` said "a prize crew of eight"; `for her hands` brought our own
    eight off as "of the Fly's ... on their own ship's books"; `for her people` the prize master
    too, and `the prize` said eight still with nobody in her. Her crew is counted by the men in
    her, they are on our books in her and out of her, and she has no hands of her own."""
    from freesail.combat import action

    w, _vessel, hull = beside("a merchant brig", "Fly", nation="France")
    action.strike(hull, False, "to the frigate")  # (struck by the test's hand)
    assert w.submit("take possession of her").kind == "prize.taken"
    w.run(5)
    ships = (w.players, hull)
    crew = len(_muster(hull))
    belong = {str(w.players.id): hands(w.players) + crew, str(hull.id): 0}
    whole(ships, belong)
    assert f"a prize crew of {_words(crew)} and" in w.submit("the prize").text
    _order(w, "send the boat to the Fly with ten hands")
    _away_and_home(w)
    whole(ships, belong)
    assert f"a prize crew of {_words(crew + 10)} and" in w.submit("the prize").text
    master = hull.people.captain
    for what in ("hands", "people"):
        refused = w.submit(f"send the boat to the Fly for her {what}")
        assert refused.kind == "order.rejected", refused.text
        assert f"is a prize: she has no {what} of her own to take off" in refused.text
    assert master.aboard and str(master.hull) == str(hull.id)
    assert len(_muster(hull)) == crew + 10 and not w.dealings.boat.away
    _order(w, "send the boat to the Fly for ten of our hands")
    _away_and_home(w)
    whole(ships, belong)
    assert f"a prize crew of {_words(crew)} and" in w.submit("the prize").text
    assert "lent to the Fly, came home in the boat" in said(w, "company.came_back")[-1]
    assert not said(w, "company.taken_off")


def _away_and_home(w) -> None:
    """This scene's orders are taken at the next second, and the boat is first hoisted out."""
    for _ in range(60):
        if w.dealings.boat.away:
            break
        w.run(5)
    boat_home(w)


def _words(n: int) -> str:
    from freesail.crew.model import number_words

    return number_words(n)


def _state(w) -> tuple:
    juno = K.station_world(w, "Juno")[1]
    kinds = ("company.lent", "company.taken_off", "company.went", "company.came_back")
    kinds += ("boat.returning",)
    return (
        hands(w.players),
        hands(juno),
        len(juno.dealings.hands_here_of(w.players.id)),
        len(w.dealings.hands_here_of(juno.id)),
        len(w.dealings.boat.hands),
        bool(w.dealings.boat.away),
        [e.text for hull in (w.players, juno) for e in hull.log if e.kind in kinds],
    )


@pytest.mark.parametrize("case", ["taking off", "her hands going home"])
def test_a_save_after_a_recall_goes_on_to_the_same_end_by_all_three_roads(tmp_path, case):
    """Saved with the boat recalled and pulling back (with twelve of hers in her, eight left in
    the Juno; or with her twelve going home and brought back): read by the checkpoint and
    replayed by the transcripts and by the acts, each copy stands where the game stood and
    ends where it ends: the boat home and not sent again, the men on their own ship's books."""
    w, juno, ships, belong = _two()
    if case == "taking off":
        _order(w, "send the boat to the Juno for twenty hands")
        for _ in range(400):
            if len(w.dealings.boat.hands) == 12:
                break
            w.run(10)
    else:
        _order(w, "send the boat to the Juno for twelve hands")
        boat_home(w)
        _order(w, "send the boat to the Juno with her hands")
        w.run(120)
    _order(w, "recall the boat")
    w.run(20)
    middle = _state(w)
    assert middle[5] is True and middle[4] == 12, middle
    data = json.loads(json.dumps(w.save()))
    copies = [replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "mid.ckpt"))[1]]
    copies += [
        replay.replay(data, ship_factory, road=road)
        for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS)
    ]
    for copy in copies:
        assert _state(copy) == middle
    _lies_home(w, ships, belong)
    end = _state(w)
    assert end[5] is False and end[3] == 12 and end[4] == 0, end
    for copy in copies:
        boat_home(copy)
        copy.run(3000)
        assert _state(copy) == end
        theirs = (copy.players, K.station_world(copy, "Juno")[1])
        whole(theirs, {str(h.id): belong[str(g.id)] for h, g in zip(theirs, ships, strict=True)})


def test_the_hands_in_her_boat_when_she_founders_come_aboard_us_and_are_said():
    """Player A's should on (6) and (7) together: her boat pulling for us with twelve hands on
    loan when she founders: our muster stayed 264 and no line told of them, where two named
    people in the same boat come aboard. They come into our watches, our deck is told, and
    they carry her books."""
    w, juno, _ships, _belong = _two()
    ours = hands(w.players)
    with w.as_hull(juno):
        sent = w.submit("send the boat to the Amazon with twenty hands")
    assert sent.kind != "order.rejected", sent.text
    w.run(200)
    in_boat = len(juno.dealings.boat.hands)
    assert in_boat == 12
    jid = str(juno.id)
    with w.as_hull(juno):
        juno.water._founder(juno.water.state, w.clock.tick)  # (her end by the test's hand)
    for _ in range(40):
        if jid not in w.hulls:
            break
        w.run(10)
    assert jid not in w.hulls
    assert hands(w.players) == ours + 12
    assert len(w.dealings.hands_here_of(jid)) == 12
    told = said(w.players, "person.off_her_boat")
    assert (
        len(told) == 1
        and "alongside: twelve hands of hers come into our watches, on her books." in told[0]
    ), told
    assert "The Juno has gone down behind them." in told[0]


def _founder(w, juno) -> None:
    jid = str(juno.id)
    with w.as_hull(juno):
        juno.water._founder(juno.water.state, w.clock.tick)  # (her end by the test's hand)
    for _ in range(40):
        if jid not in w.hulls:
            return
        w.run(10)
    raise AssertionError("she never went")


def test_our_man_in_her_boat_when_she_founders_comes_aboard_with_hers():
    """Player A's should at 7db3ffae2: OUR lieutenant in her boat when she founders stayed "in
    the boat" for good, with no line and no order to reach him, where one of hers beside him
    came aboard. Whoever her boat has comes aboard the ship she was pulling for."""
    w, juno, _ships, _belong = _two()
    ours = w.players.stations.holder("officer of the watch")
    with w.as_hull(juno):
        sent = w.submit(f"send the boat to the Amazon with the gunner for {ours.name}")
    assert sent.kind != "order.rejected", sent.text
    for _ in range(200):
        if ours.where == "boat" and ours.hull is None:
            break
        w.run(10)
    assert ours.where == "boat" and ours.hull is None, (ours.where, ours.hull)
    _founder(w, juno)
    assert str(ours.hull) == str(w.players.id) and ours.aboard
    told = said(w.players, "person.off_her_boat")
    # (her gunner she had put aboard us on the way out: he is a visitor here already)
    assert len(told) == 1 and f"{ours.name}, {ours.role}, comes aboard" in told[0], told
    assert "on the quarterdeck" in w.submit(f"where is {ours.name}").text


@pytest.mark.parametrize(
    "words",
    [
        "send the boat to the Juno for Mr Pope",
        "send the boat to the Juno with ten hands",
        "send the boat to the other frigate with Mr Pearce",
    ],
)
def test_a_boat_sent_to_a_ship_that_is_not_there_is_refused_and_never_goes_to_the_quay(words):
    """Players A and B: after the Juno was gone `send the boat to the Juno for <name>` was
    taken, and the launch went to the quay at Falmouth "for the prices"."""
    w, juno, _ships, _belong = _two()
    _founder(w, juno)
    w.run(600)
    refused = w.submit(words)
    assert refused.kind == "order.rejected", refused.text
    assert "the boat is not sent" in refused.text, refused.text
    w.run(120)
    assert not w.dealings.boat.away


def test_a_lost_boat_is_not_sent_to_another_ship_and_does_not_sail_again():
    """Carried fault 15's new road (player B's evening): the boat stove, `send the boat ashore`
    was refused, but `send the boat to the <ship> with Mr Pearce` was taken, and when she was
    back she was "at the booms", whole, and could be manned. Refused as the shore refuses. (Since
    carried fault 682 one boat lost is that boat alone, and another of hers goes: she loses them all
    here, and the one named of them first.)"""
    from freesail.world.boats import boats_she_has

    w, juno, _ships, _belong = _two()
    first = boats_she_has(w.ship)[0].name
    while boats_she_has(w.ship):
        assert w.world_order("aboard: the boat stove").data.get("result") == "done"
        w.run(5)
        named = w.submit(f"send {first} to the Juno with ten hands")
        assert named.kind == "order.rejected" and "is lost" in named.text, named.text
    assert w.dealings.boat.lost
    who = w.players.stations.holder("officer of the watch")
    for words in (
        f"send the boat to the Juno with {who.name}",
        "send the boat to the Juno with ten hands",
    ):
        refused = w.submit(words)
        assert refused.kind == "order.rejected", refused.text
        assert "is lost" in refused.text and "a new one is the yard's" in refused.text
    w.run(600)
    assert w.dealings.boat.lost and not w.dealings.boat.away and who.aboard


def test_606_an_officer_sent_by_his_post_is_fetched_by_it():
    """Carried fault 606 (player B's evening, on the copy before this line): `send the boat to
    the Raven for the first lieutenant` was refused, though `where is` had him there and by his
    name the boat went. Whose he is is asked first, and then who (`People.find_of`)."""
    w, juno, _ships, _belong = _two()
    _order(w, "send the boat to the Juno with the first lieutenant")
    w.run(5)
    boat_home(w)
    him = next(p for p in w.registry.aboard(str(juno.id)) if str(p.home) == str(w.players.id))
    assert him.role == "first lieutenant"
    _order(w, "send the boat to the Juno for the first lieutenant")
    w.run(5)
    boat_home(w)
    assert str(him.hull) == str(w.players.id) and him.aboard


def test_an_old_saves_prize_crew_are_given_their_books_at_the_load(tmp_path):
    """Player A's must B on 4e66a5657: a save from before whose books a man is on was kept on
    the man, a prize in company, opened by its checkpoint: her prize crew were on no books;
    `for our hands` found none of ours in her, and `for her hands` named the order just
    refused. Given their captor's books at the load, they are had back by the boat."""
    from freesail.combat import action
    from freesail.core import replay

    w, _vessel, hull = beside("a merchant brig", "Fly", nation="France")
    action.strike(hull, False, "to the frigate")  # (struck by the test's hand)
    assert w.submit("take possession of her").kind == "prize.taken"
    w.run(5)
    crew = len(_muster(hull))
    ours = hands(w.players)
    for man in _muster(hull):
        man.__dict__.pop("books", None)  # (as a build from before it saved them)
    assert not hull.dealings.hands_here_of(w.players.id)
    old = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "old.ckpt"))[1]
    prize = K.station_world(old, "Fly")[1]
    assert len(prize.dealings.hands_here_of(old.players.id)) == crew
    sent = old.submit("send the boat to the Fly for our hands")
    assert sent.kind != "order.rejected", sent.text
    _away_and_home(old)
    assert hands(old.players) == ours + crew and not _muster(prize)
    assert "lent to the Fly, came home in the boat" in said(old.players, "company.came_back")[-1]


def test_the_shipped_prize_home_has_our_eight_in_her_and_her_own_below():
    """Player A's must C on 4e66a5657: `data/scenarios/prize-home.yaml`, untouched, two minutes
    in: the log said "Mr Ward and 8 hands aboard her", and `the prize` "a prize crew of 16":
    taken before she was a full ship, made one she had her own whole company for a crew, on no
    books, her own captain commanding her, and our eight in no ship's muster."""
    from freesail.world import prizes as P
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/prize-home.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(121)  # possession is taken at two minutes
    (prize,) = [v for v in w.sea_vessels.vessels if P.record_of(v)]
    hull, rec = prize.crew, P.record_of(prize)
    men = _muster(hull)
    assert len(men) == rec["crew"] == 8 and {books_of(s) for s in men} == {str(w.players.id)}
    assert P.prisoners_of(hull.ship).count == rec["prisoners"] == 16
    assert not (w.players.ship.extra.get("prize_crews") or {})
    master = hull.people.captain
    assert master.name == rec["master"] and str(master.hull) == str(hull.id)
    assert "with a prize crew of eight and 16 prisoners" in w.submit("the prize").text
    whole(
        {w.players: 0, hull: 0}.keys(), {str(w.players.id): hands(w.players) + 8, str(hull.id): 0}
    )


def test_a_loan_refused_leaves_every_man_as_he_was():
    """Player A's must on 3451ec99d: the boat away already, `send the boat to the Juno with
    fifty hands` is refused ("away already"), and the men it had told off were marked all the
    same: "150 hands of the Amazon's are in her watches, on their own ship's books" aboard the
    Amazon herself, and with the boat home "only thirty-two hands of ours are fit and at no
    work to lend". An order refused changes no man."""
    w, juno, ships, belong = _two()
    _order(w, "send the boat to the Juno for twenty hands")
    for _ in range(3):
        out = w.submit("send the boat to the Juno with fifty hands")
        assert out.kind == "order.rejected" and "away already" in out.text, out.text
        whole(ships, belong)  # no man of ours marked in his own ship
        assert all(not books_of(s) for s in _muster(w.players))
    assert "own ship's books" not in w.submit("the people").text
    boat_home(w)
    whole(ships, belong)
    # and the fifty are there to lend when the boat is home
    _order(w, "send the boat to the Juno with her hands")
    boat_home(w)
    _order(w, "send the boat to the Juno with fifty hands")
    boat_home(w)
    whole(ships, belong)
    assert len(juno.dealings.hands_here_of(w.players.id)) == 50


def test_our_own_men_are_never_another_ships_in_our_own_watches():
    """The same must, for a game saved after it: men in our own muster carrying our own ship's
    id (as the refused loan left them; set here as such a save has them, there being no order
    that does it now) are ours: not said to be another ship's, and there to lend."""
    w, juno, ships, belong = _two()
    own = str(w.players.id)
    marked = [s for s in _muster(w.players) if not s.post][:150]
    for s in marked:
        s.books = own
    assert "own ship's books" not in w.submit("the people").text
    _order(w, "send the boat to the Juno with fifty hands")
    boat_home(w)
    whole(ships, belong)
    assert len(juno.dealings.hands_here_of(own)) == 50
    assert all(not books_of(s) for s in _muster(w.players))
