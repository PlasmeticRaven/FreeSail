"""Who is put a hail, and who is woken by it (carried faults 346 and 320; the owner's play of
24 December 2026: a director standing by for a hail was not woken by the captain's hail, nor by
his officer's, to a ship with no station; and a hail to the player's own ship with nobody awake
at her deck stations gets silence, the hailer told nothing).

The scenes: the frigate hove to off the Lizard and the merchant brig Nancy two cables from her,
hove to by the director's hand, each hail given as an order by the player, by an officer at his
word, or by a model at the other ship's captain's station. Every station is the scripted fake's,
and what came of each is read from the ships' logs and from the turns the fakes were sent, never
from the functions that chose it.

**The first report** (`docs/design/Report-Package90-Hails.md`): the tests named in `SHOWS` below
show the faults and FAIL until the mend; every other here passes on the trunk and is what the mend
must keep.
"""

from __future__ import annotations

import json

import pytest

from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call, reply
from freesail.agents import director as D
from freesail.agents.agent import captain, officer
from freesail.core import replay
from freesail.world import crews as K
from tests.test_crews import hove_to_world
from tests.test_director import seat_director
from tests.test_people import _behind

# The tests that show the faults: each fails on the trunk, and passes when the rule is built.
SHOWS = (
    "test_a_stand_by_for_a_hail_in_each_wording_taken_wakes_the_director",
    "test_a_director_standing_by_for_a_hail_is_woken_whoever_hails_and_whatever_ship",
    "test_a_natural_wording_for_a_hail_is_taken",
    "test_a_ship_whose_station_is_let_go_or_paused_answers_a_hail",
    "test_a_hail_between_two_other_ships_is_put_before_the_director",
    "test_a_hailer_is_answered_or_told_that_no_answer_came",
    "test_a_kings_ships_own_hail_wakes_a_stand_by_for_hailed",
    "test_the_director_can_answer_for_a_captain_nobody_holds",
)

NEVER = 100_000  # the interval of a policy that wakes nobody by the glass in a scene
ON_EVENTS = SamplingPolicy.in_lockstep(NEVER, "notable", "urgent")
HAIL = "hail the brig: what ship is that?"
NANCY = 'ship: a merchant brig "Nancy" of Britain at 49 30.2 N 5 30 W, bound for Falmouth'
CREWED = NANCY + ", intent: bound for Falmouth"  # with a captain of her own she is crewed near us


def _within_hail(order: str, path):
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (order, 'ship "Nancy": order heave to for a watch'):
        e = w.world_order(words)
        assert e.data.get("result") == "done", e.text
    w.run(125)  # two looks of each masthead: each ship has the other in sight
    return replay.write_checkpoint(w, path)


@pytest.fixture(scope="module")
def ships(tmp_path_factory):
    """The frigate with the Nancy two cables off, hove to, as checkpoints that each scene takes
    a fresh copy of: 'crewed', a full hull under her rules captain; 'far', a body with no hull
    and no captain. Nobody holds a station of either ship."""
    at = tmp_path_factory.mktemp("hails")
    return {
        "crewed": _within_hail(CREWED, at / "crewed.ckpt"),
        "far": _within_hail(NANCY, at / "far.ckpt"),
    }


def scene(ships, which: str = "crewed"):
    w = replay.read_checkpoint(ships[which])[1]
    return w, w.vessels.find("Nancy")


# -- the stations of the scenes ---------------------------------------------------------------


def stand_by(until: str) -> Reply:
    return reply("", call("stand_by", until=until))


def director_by(w, until: str) -> Harness:
    """A director that stands by in these words at its first turn, and only looks after."""
    h = seat_director(w, Fake([stand_by(until)], loop=False, when_done=Reply()), every=NEVER)
    w.run(2)
    return h


def seat(hull, station, act, every: int = NEVER) -> Harness:
    h = Harness(
        hull,
        station(ON_EVENTS, world=hull),
        Fake([act], loop=True),
        save=lambda _w, _why: None,
    )
    h.model_name, h.door = "the fake", "runner"
    h.start()
    return h


def seat_nancy(w, station, act) -> Harness:
    return seat(K.station_world(w, "Nancy")[1], station, act)


def once(first: Reply, then: Reply | None = None):
    """A station that does one thing at its first turn and only looks after."""
    left = [first]

    def act(_last, _turns):
        return left.pop() if left else (then or Reply())

    return act


def officer_who_hails_when_told(w) -> Harness:
    """An officer of the watch who stands by, and hails the brig when the captain tells him."""

    def act(last, _turns):
        if "speak that brig" in str(last.get("word") or ""):
            return reply("", call("submit_order", text=HAIL), call("stand_by", until="a watch"))
        return stand_by("a watch")

    return seat(w, officer, act)


def hail_from(w, who: str) -> int:
    """The hail given, by the player or by his officer at his word; the tick it was made at."""
    n = len(w.log)
    if who == "the player":
        w.submit(HAIL)
    else:
        w.submit("tell the officer of the watch speak that brig, if you please")
        w.run(1)
    made = [e for e in list(w.log)[n:] if e.kind == "hail.made"]
    assert made, [e.text for e in list(w.log)[n:]]
    return made[0].tick


# -- what is read -----------------------------------------------------------------------------


def of_kind(log, kind: str, since: int = 0):
    return [e for e in log if e.kind == kind and e.tick >= since]


def data_turns(h: Harness) -> list[dict]:
    return [t.content for t in h.turns if t.role == "data" and "tick" in t.content]


def woken(h: Harness, since: int) -> list[str]:
    """Why the station was sampled from this tick on, by the turns it was sent."""
    return [str(t.get("reason")) for t in data_turns(h) if int(t["tick"]) >= since]


# -- 346: the wordings ------------------------------------------------------------------------

# Taken by `stand_by` on the trunk, each for a hail. "a hail answered" is not among them: it is
# the control below, and wakes.
TAKEN = (
    "a hail",
    "hailed",
    "hail",
    "for a hail",
    "the next hail",
    "until hailed",
    "a hail or a watch",
    "a sail spoken",
)
# Refused on the trunk, each what a director would naturally say.
REFUSED = (
    "we are hailed",
    "a ship hails",
    "until a ship hails",
    "a ship hails us",
    "the player hails a ship",
    "the player's hail",
    "when the captain hails a ship",
    "an officer hails a ship",
    "a hail made",
    "a hail is made",
    "a hail heard",
    "a hail to another ship",
    "a hail to a ship",
    "another ship is hailed",
    "a ship is hailed",
    "any hail",
    "the hail",
)


@pytest.mark.parametrize("words", TAKEN)
def test_a_stand_by_for_a_hail_in_each_wording_taken_wakes_the_director(ships, words):
    """The owner's case: told that it stands by for a hail, the director is woken by one."""
    w, _ = scene(ships)
    dh = director_by(w, words)
    assert dh.agent.standing_by, "the wording is taken"
    at = hail_from(w, "the player")
    w.run(5)
    assert woken(dh, at), f"standing by until {words!r}, the director slept through the hail"


@pytest.mark.parametrize("words", REFUSED)
def test_a_natural_wording_for_a_hail_is_taken(ships, words):
    w, _ = scene(ships)
    dh = director_by(w, words)
    assert dh.agent.standing_by, f"{words!r} is refused"
    at = hail_from(w, "the player")
    w.run(5)
    assert woken(dh, at)


@pytest.mark.parametrize("words", ("a hail answered", "a notable event"))
def test_what_wakes_a_director_at_a_hail_on_the_trunk(ships, words):
    """The two that wake: the table's answer in the hailer's log, and any notable line."""
    w, _ = scene(ships)
    dh = director_by(w, words)
    at = hail_from(w, "the player")
    w.run(5)
    assert woken(dh, at)


def test_a_director_that_stands_by_for_nothing_is_sampled_at_a_hail(ships):
    """The hail is a notable line, and a director at its cadence is sampled on those: so one
    whose wording was refused is woken, and one whose wording was taken sleeps."""
    w, _ = scene(ships)
    dh = director_by(w, "a comet in the sky")
    assert not dh.agent.standing_by
    at = hail_from(w, "the player")
    w.run(5)
    assert "Hailed a merchant brig" in woken(dh, at)[0]


# -- 346: who hails, and whom -----------------------------------------------------------------


@pytest.mark.parametrize(
    "ship", ("far", "crewed", "let go", "paused", "asleep", "asleep, an officer awake")
)
@pytest.mark.parametrize("who", ("the player", "the officer"))
def test_a_director_standing_by_for_a_hail_is_woken_whoever_hails_and_whatever_ship(
    ships, who, ship
):
    w, v = scene(ships, "far" if ship == "far" else "crewed")
    if ship == "let go":
        _let_go(w, v)
    if ship == "paused":
        _paused(w)
    if ship.startswith("asleep"):
        _asleep(w, v, with_an_officer="officer" in ship)
    if who == "the officer":
        officer_who_hails_when_told(w)
    dh = director_by(w, "a hail")
    at = hail_from(w, who)
    w.run(5)
    assert woken(dh, at), f"hailed by {who}, a ship {ship}: the director slept through it"


def _let_go(w, v) -> Harness:
    """The Nancy's captain's station taken by a model, and stood down by its own word."""
    h = seat_nancy(w, captain, once(reply("", call("stand_down", note="Nothing in hand."))))
    w.run(2)
    assert of_kind(v.crew.log, "agent.stopped") and h.agent.released
    return h


def _paused(w) -> Harness:
    """The Nancy's captain's station held, and paused by the harness."""
    h = seat_nancy(w, captain, once(stand_by("a watch")))
    w.run(2)
    h.pause("the test")
    w.run(1)
    return h


def _asleep(w, v, with_an_officer: bool = False):
    """The Nancy's captain's station held by a model that has turned in below, tired."""
    tired, tries = [], []

    def act(_last, _turns):
        if tired and len(tries) < 3:
            tries.append(1)
            return stand_by("asleep below until called")
        return Reply() if tired else stand_by("1 minute")

    h = seat_nancy(w, captain, act)
    oh = seat_nancy(w, officer, once(stand_by("a watch"))) if with_an_officer else None
    w.run(70)
    man = v.crew.people.captain
    _behind(v.crew, man.needs, awake=30)
    tired.append(1)
    w.run(70)
    assert man.needs.asleep == "below" and man.where == "cabin"
    return h, oh


def test_a_ship_nobody_holds_answers_by_her_table(ships):
    for which in ("far", "crewed"):
        w, _ = scene(ships, which)
        at = hail_from(w, "the player")
        answered = of_kind(w.log, "hail.answered", at)
        assert answered and "The Nancy of Guernsey" in answered[0].text


@pytest.mark.parametrize("station", ("let go", "paused"))
def test_a_ship_whose_station_is_let_go_or_paused_answers_a_hail(ships, station):
    """A station stood down is nobody's: her rules captain has her again, and answers. A station
    the harness has paused has nobody at it to answer, and her book stands in (package 136's rule
    for the hail of doubt, `signalling._answers_by_table`)."""
    w, v = scene(ships)
    if station == "let go":
        _let_go(w, v)
    else:
        _paused(w)
    at = hail_from(w, "the player")
    w.run(5)
    assert of_kind(w.log, "hail.answered", at), "nobody is at her station, and nobody answers"


def test_a_captain_asleep_is_called_to_a_hail_and_an_officer_awake_hears_it(ships):
    """Heard on her deck (urgent): the rules' officer of the watch sends for a captain asleep
    below, and a model that holds the officer's station is woken himself and has the duty."""
    w, v = scene(ships)
    h, _ = _asleep(w, v)
    at = hail_from(w, "the player")
    w.run(5)
    assert of_kind(v.crew.log, "report.called", at)
    assert woken(h, at) and "within hail, hails us" in woken(h, at)[0]
    w, v = scene(ships)
    h, oh = _asleep(w, v, with_an_officer=True)
    at = hail_from(w, "the player")
    w.run(5)
    assert woken(oh, at) and "within hail, hails us" in woken(oh, at)[0]
    assert not woken(h, at) and not of_kind(v.crew.log, "report.called", at)


def test_an_officers_own_hail_does_not_end_his_own_stand_by(ships):
    """The echo a wider reading of 'a hail' must not bring in."""

    def act(last, _turns):
        if "speak that brig" in str(last.get("word") or ""):
            return reply("", call("submit_order", text=HAIL), call("stand_by", until="a hail"))
        return stand_by("a watch")

    w, _ = scene(ships)
    oh = seat(w, officer, act)
    at = hail_from(w, "the officer")
    w.run(5)
    assert oh.agent.standing_by and len(woken(oh, at)) == 1  # the captain's word, and no more


# -- 346: is the hail put before the director when it next wakes? ------------------------------


def test_the_hail_is_in_the_directors_next_sample_whatever_wakes_it(ships):
    w, _ = scene(ships)
    dh = director_by(w, "a glass")
    at = hail_from(w, "the player")
    w.run(5)
    D.player_word(w, "are you there?")
    w.run(2)
    lines = [x["kind"] for x in data_turns(dh)[-1]["log"] if int(x["tick"]) >= at]
    assert "hail.made" in lines and "hail.answered" in lines


def test_a_hail_between_two_other_ships_is_put_before_the_director():
    """A model captain hails a cutter nobody holds, fifteen miles from the player: the lines
    are in the hailer's own log, which the director is not sent."""
    from tests.test_far_hail import two_far_hulls

    w, anna, *_ = two_far_hulls(held=False)  # the brig's captain hails as he is seated
    D.set_brief(w, "quiet-passage", source="the test")
    dh = director_by(w, "a hail")
    e = anna.crew.submit("hail the Bess: what ship is that?", actor="the captain")
    assert e.kind == "hail.answered", e.text
    w.run(5)
    D.player_word(w, "are you there?")
    w.run(2)
    assert "what ship is that?" in json.dumps(data_turns(dh)[-1])


# -- 320: a hail to the player's own ship ------------------------------------------------------


def _hails_us(w) -> tuple[Harness, int]:
    """The Nancy's captain, a model, hails the frigate and stands by for her answer."""
    h = seat_nancy(
        w,
        captain,
        once(
            reply(
                "",
                call("submit_order", text="hail the frigate: what ship is that?"),
                call("stand_by", until="a hail answered, or a hail"),
            )
        ),
    )
    heard = of_kind(w.log, "hail.heard")
    assert heard and heard[-1].severity.value == "urgent", "heard on our deck"
    return h, heard[-1].tick


def _player_asleep(w) -> None:
    man = w.people.captain
    _behind(w, w.needs.take_in_hand(man), awake=30)
    assert "You turn in below" in w.submit("sleep").text


def test_a_hail_to_us_wakes_a_director_whatever_it_stands_by_for(ships):
    w, _ = scene(ships)
    dh = director_by(w, "a watch")
    _, at = _hails_us(w)
    w.run(5)
    assert woken(dh, at) and "within hail, hails us" in woken(dh, at)[0]


@pytest.mark.parametrize("player", ("asleep", "silent on deck"))
def test_a_hailer_is_answered_or_told_that_no_answer_came(ships, player):
    """The frigate hailed with nobody at her deck stations but a player asleep, or a player who
    says nothing: in the hailer's own log, within the ten minutes, an answer or a word that
    none came (the hailer's stand-by is for an answer, and it is what must end)."""
    w, v = scene(ships)
    if player == "asleep":
        _player_asleep(w)
    h, at = _hails_us(w)
    n = len(v.crew.log)
    w.run(600)
    after = [e for e in list(v.crew.log)[n:] if "hail" in e.kind or "no answer" in e.text.lower()]
    assert after, "ten minutes, and the hailer has been told nothing"
    assert not h.agent.standing_by or len(woken(h, at)) > 1


def test_a_kings_ships_own_hail_wakes_a_stand_by_for_hailed():
    """A cruiser's rules captain hails as she comes within hail ("She hails: 'What ship is
    that?'"), and an answer is waited for: a line of the sail's, and none of a hail's."""
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    dh = director_by(w, "hailed")
    oh = seat(w, officer, once(stand_by("hailed")))
    e = w.world_order(
        'ship: a cutter "Lark" of Britain at 49 30.2 N 5 30 W, cruising off the Lizard, '
        "intent: cruise off the Lizard within 5 miles"
    )
    assert e.data.get("result") == "done", e.text
    w.run(65)
    hails = [e for e in w.log if "She hails: 'What ship is that?'" in e.text]
    assert hails and w.ship.extra["hail_pending"]["words"] == "What ship is that?"
    assert woken(dh, hails[0].tick) and woken(oh, hails[0].tick)


# -- the answer, once the director is awake ----------------------------------------------------


@pytest.mark.parametrize("ship", ("far", "crewed"))
def test_the_director_can_answer_for_a_captain_nobody_holds(ships, ship):
    """`docs/agents/Harness.md` §21d: "`say as the captain of the Nancy: ...` within hail speaks
    for an unheld captain". The words are heard on our deck."""
    w, _ = scene(ships, ship)
    director_by(w, "a watch")
    at = hail_from(w, "the player")
    said = D.direct(w, 'say as the captain of the Nancy: "Good day to you, sir."', by="the test")
    assert said.startswith("Done"), said
    w.run(1)
    assert any("Good day to you, sir" in e.text for e in w.log if e.tick >= at)


def test_the_directors_hand_hails_for_a_crewed_ship_that_has_us_in_sight(ships):
    """The one road that is open: her own order, given through the director's hand."""
    w, _ = scene(ships)
    director_by(w, "a watch")
    hail_from(w, "the player")
    said = D.direct(w, 'ship "Nancy": order hail the frigate: Good day to you, sir', by="the test")
    assert said.startswith("Done"), said
    heard = of_kind(w.log, "hail.heard")
    assert heard and "Good day to you, sir" in heard[-1].text


def test_the_tests_that_show_the_faults_are_here():
    assert set(SHOWS) <= set(globals())
