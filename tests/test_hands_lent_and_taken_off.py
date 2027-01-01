"""Hands LENT to another ship, and hands and people TAKEN OFF her, by the boat (package 151;
carried fault 516, step S-B; the owner's frigate cruise of 26 to 31 December 2026; standard case
5, played end to end by orders).

"Currently another ship cannot do anything to repair or directly save another, I could take on
her named people": four hours went in ferrying officers while a sinking frigate's hands stayed at
her pumps, and between two King's ships nothing lent or took a hand. By the boat's own order:
`send the boat to the <ship> with forty hands` LENDS them (into her watches, on our books, never
turned over); `... for our hands` calls them home; `... for forty hands | her hands | her
people` takes hands and named people OFF her, a load at a time; `... with her hands` sends them
home. Whose word takes hands out of another ship is the lead's ruling of 31 December: her own
captain's always; ours only where she is ours to man, or her captain is the rules' and she is of
our side and in company with us, or she is making water beyond her pumps; never from a captain
somebody holds, who is asked instead; never from a neutral or an enemy.

The scene: our frigate at anchor in Falmouth's outer road, and another vessel brought to an
anchor two cables off (at anchor, that the two do not drift apart while the boat plies).
"""

from __future__ import annotations

import json

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
from tests.test_ports import FALMOUTH_OUTER, at_anchor_in

COMPANY = 'squadron: "the inshore squadron" of Britain under the ship with the {}, keep the road'


def beside(kind: str, name: str, nation: str = "Britain"):
    w = at_anchor_in(FALMOUTH_OUTER)
    here = w.position

    def dm(x, pos, neg):
        return f"{int(abs(x))} {(abs(x) - int(abs(x))) * 60:.2f} {pos if x >= 0 else neg}"

    place = f"{dm(here.lat_deg + 0.002, 'N', 'S')} {dm(here.lon_deg, 'E', 'W')}"
    for words in (
        f'ship: {kind} "{name}" of {nation} at {place}, bound for Falmouth, '
        "intent: bound for Falmouth",
        f'ship "{name}": order come to an anchor',
    ):
        assert w.world_order(words).data.get("result") == "done", words
    w.run(600)
    vessel, hull = K.station_world(w, name)
    return w, vessel, hull


def hands(hull) -> int:
    return len(hull.ship.extra["crew"].sailors)


def boat_home(w) -> None:
    for _ in range(400):
        if not w.dealings.boat.away:
            return
        w.run(30)
    raise AssertionError("the boat never came home")


def said(hull, kind) -> list[str]:
    return [e.text for e in hull.log if e.kind == kind]


def test_516_hands_lent_go_in_loads_stay_on_our_books_and_come_home_by_our_word():
    """Fifteen hands lent to the Juno: two loads, into her watches, marked ours; her log says a
    loan and no articles; her list counts them as ours. `for our hands` brings all fifteen
    home; both musters are whole and nothing is left marked."""
    w, _vessel, juno = beside("a frigate", "Juno")
    ours, hers = hands(w.players), hands(juno)
    sent = w.submit("send the boat to the Juno with fifteen hands")
    assert sent.kind != "order.rejected", sent.text
    boat_home(w)
    assert (hands(w.players), hands(juno)) == (ours - 15, hers + 15)
    assert len(juno.dealings.hands_here_of(w.players.id)) == 15
    lent = said(juno, "company.lent")
    assert len(lent) == 2 and "Twelve hands came aboard from the Amazon, lent" in lent[0], lent
    assert all("on their own ship's books still" in t and "articles" not in t for t in lent)
    assert said(juno, "company.came_aboard") == []  # no turning over was said
    with w.as_hull(juno):
        listed = w.submit("the people").text
    # (her deck has had no name for us: we are "the frigate" to it)
    assert "Fifteen hands of the frigate's are in her watches, on their own ship's books." in listed
    home = w.submit("send the boat to the Juno for our hands")
    assert home.kind != "order.rejected", home.text
    boat_home(w)
    assert (hands(w.players), hands(juno)) == (ours, hers)
    assert not juno.dealings.hands_here_of(w.players.id) and not juno.dealings.hands_of
    assert "lent to the Juno, came home in the boat" in said(w, "company.came_back")[-1]
    none = w.submit("send the boat to the Juno for our hands")
    assert none.kind == "order.rejected" and "None of our hands are lent to the Juno" in none.text


def test_516_a_loan_that_would_leave_us_unable_to_be_worked_is_refused():
    """More hands than she can spare: refused in words, the boat at the booms, nobody moved."""
    w, _vessel, juno = beside("a frigate", "Juno")
    ours, hers = hands(w.players), hands(juno)
    many = w.submit("send the boat to the Juno with two hundred hands")
    assert many.kind == "order.rejected", many.text
    assert "to be worked. Lend fewer" in many.text or "are fit and at no work" in many.text
    assert (hands(w.players), hands(juno)) == (ours, hers) and not w.dealings.boat.away
    crew = w.ship.extra["crew"]
    from freesail.world.transfer import _sail_hands, worked_by

    spare = len(_sail_hands(w.players)) - worked_by(w.players) + 1  # one more than she can spare
    fit = len([x for x in crew.sailors if x.fit and x.at is None and not x.post])
    assert spare <= fit, (spare, fit)
    one_too_many = w.submit(f"send the boat to the Juno with {spare} hands")
    assert one_too_many.kind == "order.rejected", one_too_many.text
    assert "to be worked. Lend fewer" in one_too_many.text, one_too_many.text
    assert (hands(w.players), hands(juno)) == (ours, hers) and not w.dealings.boat.away


def test_516_hands_taken_off_a_ship_in_company_are_in_our_watches_and_go_home():
    """The Juno of our side and in company with us, her captain the rules': twenty of her hands
    taken off by our boat in two loads, in our watches and on her books; our list says so.
    `with her hands` sends them home."""
    w, _vessel, juno = beside("a frigate", "Juno")
    assert w.world_order(COMPANY.format("Juno")).data.get("result") == "done"
    ours, hers = hands(w.players), hands(juno)
    sent = w.submit("send the boat to the Juno for twenty hands")
    assert sent.kind != "order.rejected", sent.text
    boat_home(w)
    assert (hands(w.players), hands(juno)) == (ours + 20, hers - 20)
    off = said(w, "company.taken_off")
    assert len(off) == 2 and off[0].startswith("Twelve hands of the Juno's came aboard"), off
    assert said(juno, "company.went")[0] == "Twelve hands went down into the Amazon's boat."
    listed = w.submit("the people").text
    assert "Twenty hands of the Juno's are in her watches, on their own ship's books." in listed
    back = w.submit("send the boat to the Juno with her hands")
    assert back.kind != "order.rejected", back.text
    boat_home(w)
    assert (hands(w.players), hands(juno)) == (ours, hers) and not w.dealings.hands_of
    assert "hands of the Juno's" not in w.submit("the people").text


def test_516_whose_word_takes_hands_out_of_another_ship():
    """A sound ship of our side, not in company: refused, her hands her captain's to lend. Her
    captain held by somebody (the holding put on her by the test's hand): refused, and HE is
    told what is asked and how he gives it. A ship of another nation: neither taken from nor
    lent to. Nothing moves in any of them."""
    w, vessel, juno = beside("a frigate", "Juno")
    ours, hers = hands(w.players), hands(juno)
    sound = w.submit("send the boat to the Juno for twenty hands")
    assert sound.kind == "order.rejected", sound.text
    assert "not under our orders nor in company with us, and is in no distress" in sound.text
    type(vessel).captain_seated, was = (lambda self: True), type(vessel).captain_seated
    try:
        held = w.submit("send the boat to the Juno for her hands")
    finally:
        type(vessel).captain_seated = was
    assert held.kind == "order.rejected" and "her hands are his to give" in held.text, held.text
    asked = said(juno, "company.asked")
    assert asked == [
        "The Amazon asks for her hands by her boat. They are yours to give: 'send the boat to "
        "the Amazon with <so many> hands' lends them, in your own boat."
    ], asked
    assert (hands(w.players), hands(juno)) == (ours, hers) and not w.dealings.boat.away
    w, _vessel, lugger = beside("a lugger", "Vengeur", nation="France")
    for order, why in (
        ("send the boat to the Vengeur for her hands", "is not of our side: her hands are her own"),
        ("send the boat to the Vengeur with ten hands", "no hands of ours are lent to her"),
    ):
        e = w.submit(order)
        assert e.kind == "order.rejected" and why in e.text, e.text
    assert not w.dealings.boat.away


def test_516_case_5_a_brigs_people_taken_off_as_she_sinks_are_aboard_us_when_she_is_gone():
    """Standard case 5, end to end. The brig Nancy, sound, keeps her people (refused). The water
    gains on her beyond her pumps (her well's record marked by the test's hand: a leak is a long
    scene): `send the boat to the Nancy for her people` takes them off, load after load, her
    named people first and her master the last of all. She goes down: every one of them is
    aboard us still, her officers by name and her hands in our watches."""
    w, _vessel, nancy = beside("a merchant brig", "Nancy")
    ours = hands(w.players)
    her_hands = len([x for x in nancy.ship.extra["crew"].sailors if not x.post])
    named = list(nancy.people.all)
    master = nancy.people.captain
    sound = w.submit("send the boat to the Nancy for her people")
    assert sound.kind == "order.rejected" and "is in no distress" in sound.text, sound.text
    nancy.water.state.pumps_lost_tick = w.clock.tick
    sent = w.submit("send the boat to the Nancy for her people")
    assert sent.kind != "order.rejected", sent.text
    came: list[str] = []
    for _ in range(400):
        for p in named:
            if p.hull == w.players.id and p.name not in came:
                came.append(p.name)
        if len(came) == len(named) and not w.dealings.boat.away:
            break
        w.run(30)
    assert came[-1] == master.name and len(came) == len(named), came
    assert hands(w.players) == ours + her_hands
    assert len(w.dealings.hands_here_of(nancy.id)) == her_hands
    with w.as_hull(nancy):
        nancy.water._founder(nancy.water.state, w.clock.tick)
    w.run(70)
    assert str(nancy.id) not in w.hulls
    assert all(p.hull == w.players.id and not p.dead for p in named)
    assert hands(w.players) == ours + her_hands
    listed = w.submit("the people").text
    assert f"{master.name}, master of the Nancy, a visitor aboard" in listed, listed
    assert "hands of the Nancy's are in her watches, on their own ship's books." in listed
    assert [e.text for e in w.log if e.kind == "person.lost"] == []


def test_516_hands_lent_to_a_ship_that_sinks_are_told_to_our_deck_by_their_number():
    """The lead's ruling of 1 January 2027. Fifteen of ours lent to the Juno, and she goes down
    (`Water._founder`, in the test's hand): our deck is told, by their number, that they are
    lost with her; our muster is the fifteen short, and nothing of hers is left marked."""
    from freesail.world.water import WaterState

    w, _vessel, juno = beside("a frigate", "Juno")
    ours = hands(w.players)
    assert w.submit("send the boat to the Juno with fifteen hands").kind != "order.rejected"
    boat_home(w)
    assert len(juno.dealings.hands_here_of(w.players.id)) == 15
    with w.as_hull(juno):
        juno.water._founder(WaterState(), w.clock.tick)
    w.run(70)
    assert str(juno.id) not in w.hulls
    assert said(w, "company.lost") == ["Fifteen of ours lent to the Juno are lost with her."]
    assert hands(w.players) == ours - 15


def _books(w) -> tuple:
    """What a loan or a taking off comes to, in counts and in the words both decks were told."""
    juno = K.station_world(w, "Juno")[1]
    kinds = ("company.lent", "company.taken_off", "company.went", "company.came_back")
    return (
        hands(w.players),
        hands(juno),
        len(juno.dealings.hands_here_of(w.players.id)),
        len(w.dealings.hands_here_of(juno.id)),
        bool(w.dealings.boat.away),
        [e.text for hull in (w.players, juno) for e in hull.log if e.kind in kinds],
    )


@pytest.mark.parametrize(
    "order, there",
    [
        ("send the boat to the Juno with fifteen hands", 2),
        ("send the boat to the Juno for twenty hands", 3),
    ],
    ids=["a loan", "a taking off"],
)
def test_516_a_save_in_the_middle_of_a_loan_or_a_taking_off_goes_on_to_the_same_end(
    tmp_path, order, there
):
    """The lead's asking of 02:56 on 1 January. The boat has carried her first load of twelve
    and is away for the rest when the game is saved. Read back by the checkpoint, and replayed
    by the transcripts and by the acts, each copy stands where the game stood (the twelve
    moved, the rest owed) and, run on, ends as the game ends: every hand where the order meant,
    both musters the same, the same words told to both decks, the boat home."""
    w, _vessel, juno = beside("a frigate", "Juno")
    assert w.world_order(COMPANY.format("Juno")).data.get("result") == "done"
    ours, hers = hands(w.players), hands(juno)
    assert w.submit(order).kind != "order.rejected"
    for _ in range(400):
        if _books(w)[there]:
            break
        w.run(10)
    middle = _books(w)
    assert middle[there] == 12 and middle[4] is True and len(middle[5]) in (1, 2), middle
    data = json.loads(json.dumps(w.save()))
    copies = [replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "mid.ckpt"))[1]]
    copies += [
        replay.replay(data, ship_factory, road=road)
        for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS)
    ]
    for copy in copies:
        assert _books(copy) == middle
    boat_home(w)
    end = _books(w)
    whole = 15 if "with" in order else 20
    assert end[4] is False and abs(end[0] - ours) == whole and end[0] + end[1] == ours + hers
    for copy in copies:
        boat_home(copy)
        assert _books(copy) == end
