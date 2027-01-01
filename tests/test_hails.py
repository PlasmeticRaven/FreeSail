"""Who is put a hail, and who is woken by it (carried faults 346 and 320; the owner's play of
24 December 2026: a director standing by for a hail was not woken by the captain's hail, nor by
his officer's, to a ship with no station; and a hail to the player's own ship with nobody awake
at her deck stations gets silence, the hailer told nothing).

The scenes: the frigate hove to off the Lizard and the merchant brig Nancy two cables from her,
hove to by the director's hand, each hail given as an order by the player, by an officer at his
word, or by a model at the other ship's captain's station. Every station is the scripted fake's,
and what came of each is read from the ships' logs and from the turns the fakes were sent, never
from the functions that chose it.

The rule (taken by the lead, nudge 516): "A hail is heard by everyone on the deck it reaches, and
is answered by whoever has that deck and is awake there. Where a model or the player holds that
person, nobody answers for him. Where nobody holds him, her book answers for him, and the director,
if one is seated, is told and may speak for him." The rest of it (a deck whose captain is not awake
on it, a hailer told that no answer came, and a King's ship's own first hail) writes new lines and
is the second hash's, with its scenes (`docs/design/Report-Package90-Hails.md`).
"""

from __future__ import annotations

import json

import pytest

from freesail.agents import Fake, Harness, Reply, SamplingPolicy, call, reply
from freesail.agents import director as D
from freesail.agents import tools as T
from freesail.agents.agent import captain, officer
from freesail.api import signal_readings as SR
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world import crews as K
from tests.test_crews import hove_to_world
from tests.test_director import seat_director
from tests.test_people import _behind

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

# Taken by `stand_by` before the mend, each for a hail, and each slept through one. "a hail
# answered" is not among them: it woke, and is below.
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
# Refused before the mend, each what a director would naturally say.
REFUSED = (
    "we are hailed",
    "a ship hails",
    "until a ship hails",
    "a ship hails us",
    "the player hails a ship",
    "the player's hail",
    "when the captain hails a ship",
    "an officer hails a ship",
    "the officer of the watch hails a ship",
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
def test_what_woke_a_director_at_a_hail_before_wakes_it_still(ships, words):
    """The two that wake: the table's answer in the hailer's log, and any notable line."""
    w, _ = scene(ships)
    dh = director_by(w, words)
    at = hail_from(w, "the player")
    w.run(5)
    assert woken(dh, at)


def test_a_director_that_stands_by_for_nothing_is_sampled_at_a_hail(ships):
    """A director whose wording was refused stays at its cadence, and is sampled at the hail."""
    w, _ = scene(ships)
    dh = director_by(w, "a comet in the sky")
    assert not dh.agent.standing_by
    at = hail_from(w, "the player")
    w.run(5)
    assert len(woken(dh, at)) == 1  # the word and the notable line are one sample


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


# -- 346: the hail put before the director -----------------------------------------------------


@pytest.mark.parametrize("until", ("a watch", "a hail"))
def test_a_hail_to_a_ship_nobody_holds_is_a_word_whatever_the_director_stands_by_for(ships, until):
    """Told who hails, whom, what was said and what her book answered, with the way to speak for
    her captain; the lines of the log come with it."""
    for which in ("far", "crewed"):
        w, _ = scene(ships, which)
        dh = director_by(w, until)
        at = hail_from(w, "the player")
        w.run(5)
        assert woken(dh, at) == ["a hail to the Nancy, whose captain nobody holds"]
        turn = data_turns(dh)[-1]
        assert turn["word"].startswith(
            "At 10:02 the captain hails the Nancy (a merchant brig, deep laden), whose captain "
            "nobody holds: 'what ship is that?'. Her book answered for him: 'The Nancy of Guernsey"
        )
        assert "say as the captain of the Nancy: <his words>" in turn["word"]
        kinds = [x["kind"] for x in turn["log"] if int(x["tick"]) >= at]
        assert "hail.made" in kinds and "hail.answered" in kinds


def test_a_hail_to_a_ship_somebody_holds_wakes_only_a_director_that_stands_by_for_one(ships):
    """A model asleep holds her captain, and is called to the hail: the director is not asked to
    speak for him, and is woken only where it stands by for hails."""
    for until, wakes in (("a watch", False), ("a hail", True)):
        w, v = scene(ships)
        h, _ = _asleep(w, v)
        dh = director_by(w, until)
        at = hail_from(w, "the player")
        w.run(5)
        assert bool(woken(dh, at)) is wakes and woken(h, at)
        assert "whose captain nobody holds" not in json.dumps(data_turns(dh))


@pytest.fixture(scope="module")
def two_far(tmp_path_factory):
    """The brig Anna and the cutter Bess a cable apart, fifteen miles from the player, each with
    a rules captain of her own (`tests/test_far_hail.py`), and nobody at a station of either."""
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (
        'ship: a merchant brig "Anna" of Britain at 49 45 N 5 30 W, bound for Falmouth',
        'ship: a cutter "Bess" of Britain at 49 45.1 N 5 30 W, bound for Falmouth',
        'ship "Anna": intent bound for Falmouth',
        'ship "Bess": intent bound for Falmouth',
        'ship "Anna": order heave to for a watch',
        'ship "Bess": order heave to for a watch',
    ):
        assert w.world_order(words).data.get("result") == "done"
    w.run(121)
    return replay.write_checkpoint(w, tmp_path_factory.mktemp("two") / "far.ckpt")


def _anna_talks(w, name: str = "Anna") -> tuple:
    """Her captain a model who hails the Bess each time he is bid ('hail her' in a word), and does
    nothing else; and the bidding, which gives the tick of the hail."""

    def act(last, _turns):
        if "hail her" in str(last.get("word") or ""):
            return reply("", call("submit_order", text="hail the Bess: what ship is that?"))
        return Reply()

    _, hull = K.station_world(w, name)
    h = seat(hull, captain, act)

    def made_by_her() -> list:  # the hail's own lines, and not the order's after them
        return [e for e in of_kind(hull.log, "hail.made") if e.actor == "sim"]

    def hails() -> int:
        n = len(made_by_her())
        h.add_word("hail her", "a word")
        w.run(2)
        made = made_by_her()
        assert len(made) == n + 1, [e.text for e in made]
        return made[-1].tick

    return h, hails


def _stands_by_again(w, dh) -> None:
    """The director woken by a word of the player's, and standing by for a watch once more."""
    dh.model = Fake([stand_by("a watch")], loop=False, when_done=Reply())
    D.player_word(w, "carry on")
    w.run(2)
    assert dh.agent.standing_by


def _at(tick: int) -> str:
    return f"At 10:{tick // 60:02d} "


def test_three_hails_of_one_talk_wake_the_director_once_and_none_is_lost(two_far):
    """The lead's rule (nudge 520), and its measure: the first of three wakes it, the other two
    do not, and both are before it at its next waking, in order, each with its time."""
    w = replay.read_checkpoint(two_far)[1]
    _, hails = _anna_talks(w)
    dh = director_by(w, "a watch")
    first = hails()
    assert woken(dh, first) == ["a hail to the Bess, whose captain nobody holds"]
    word = data_turns(dh)[-1]["word"]
    assert word.startswith(_at(first)) and ", of the Anna, hails the Bess (a cutter)" in word
    _stands_by_again(w, dh)
    w.run(120)
    second = hails()
    w.run(180)
    third = hails()
    assert not woken(dh, second)
    _stands_by_again(w, dh)  # whatever wakes it next
    heard = data_turns(dh)[-1]["heard"]
    assert [x[: len(_at(0))] for x in heard] == [_at(second), _at(third)]
    assert all(
        "hails the Bess (a cutter), whose captain nobody holds: 'what ship" in x for x in heard
    )
    w.run(first + D.TALK_S - w.clock.tick)  # ten minutes from the hail that woke it: a new talk
    again = hails()
    assert woken(dh, again)
    # and the ten minutes begin again from that one: the next of the new talk is only heard
    _stands_by_again(w, dh)
    w.run(again + D.TALK_S - 60 - w.clock.tick)
    assert not woken(dh, hails())
    w.run(again + D.TALK_S - w.clock.tick)
    assert woken(dh, hails())


def test_the_hails_of_a_turn_are_in_the_order_they_were_made_and_the_one_that_woke_it_marked(
    two_far,
):
    """The play's reader's first should: of the hails of one talk, the one that wakes the director
    stood before the older ones it had only heard. Now they are before it in the order they were
    made, each once, with its time, and the one that woke it is the last and says so."""
    w = replay.read_checkpoint(two_far)[1]
    _, hails = _anna_talks(w)
    dh = director_by(w, "a watch")
    first = hails()
    assert data_turns(dh)[-1]["word"].endswith("none is owed. (This hail woke you.)")
    _stands_by_again(w, dh)
    ticks = []
    for _ in range(3):
        w.run(100)
        ticks.append(hails())
    assert not woken(dh, ticks[0])
    w.run(first + D.TALK_S - w.clock.tick)
    ticks.append(hails())
    assert woken(dh, ticks[-1])
    turn = data_turns(dh)[-1]
    lines = turn["word"].split("\n")
    assert [x[: len(_at(0))] for x in lines] == [_at(t) for t in ticks]
    assert [x.endswith("(This hail woke you.)") for x in lines] == [False, False, False, True]
    assert "hails the Bess" not in json.dumps(turn.get("heard"))
    # and two of one minute, about the director's own words, are told apart by their order
    _stands_by_again(w, dh)
    older = hails()
    D.direct(w, 'say as the captain of the Bess: "The Bess, for Falmouth."', by="t")
    newer = hails()
    lines = data_turns(dh)[-1]["word"].split("\n")
    assert [x[: len(_at(0))] for x in lines] == [_at(older), _at(newer)]
    assert [x.endswith("(This hail woke you.)") for x in lines] == [False, True]


def test_another_captains_hail_to_the_same_ship_is_another_talk(two_far):
    """The ten minutes are of two ships: a second captain's first hail to the Bess wakes."""
    w = replay.read_checkpoint(two_far)[1]
    lark = 'ship: a cutter "Lark" of Britain at 49 45.2 N 5 30 W, bound for Falmouth'
    for words in (lark, 'ship "Lark": intent bound for Falmouth'):
        assert w.world_order(words).data.get("result") == "done"
    w.run(61)
    _, annas = _anna_talks(w)
    _, larks = _anna_talks(w, "Lark")
    dh = director_by(w, "a watch")
    for hails, wakes in ((annas, True), (larks, True), (annas, False), (larks, False)):
        assert bool(woken(dh, hails())) is wakes
        _stands_by_again(w, dh)


def test_a_second_hail_wakes_a_director_that_stands_by_for_hails_or_has_a_word_waiting(two_far):
    w = replay.read_checkpoint(two_far)[1]
    _, hails = _anna_talks(w)
    dh = director_by(w, "a watch")
    hails()
    dh.model = Fake([stand_by("a ship hails")], loop=False, when_done=Reply())
    D.player_word(w, "carry on")
    w.run(2)
    assert woken(dh, hails())
    # and one that comes while a word waits joins it, before the director in the same turn
    _stands_by_again(w, dh)
    D.player_word(w, "are you there?")
    e = K.station_world(w, "Anna")[1].submit("hail the Bess: what news?", actor="the captain")
    assert e.kind == "hail.answered", e.text
    w.run(1)
    word = data_turns(dh)[-1]["word"]
    assert word.index("are you there?") < word.index("'what news?'")


def test_a_hail_that_answers_the_directors_own_words_wakes_it(two_far):
    """Her captain spoken for by the director: the talk is its own, and each answer to it wakes."""
    w = replay.read_checkpoint(two_far)[1]
    _, hails = _anna_talks(w)
    dh = director_by(w, "a watch")
    hails()
    _stands_by_again(w, dh)
    said = D.direct(w, 'say as the captain of the Bess: "The Bess, for Falmouth. And you?"', by="t")
    assert said.startswith("Done: the captain of the Bess hailed the Anna") and "an answer" in said
    assert woken(dh, hails())
    _stands_by_again(w, dh)
    assert not woken(dh, hails()), "and not the one after it, which answers nothing"


def test_every_hail_from_the_players_own_ship_wakes(ships):
    """The owner's standing word: a false-alarm wake is better than a slept-through event."""
    w, _ = scene(ships)
    dh = director_by(w, "a watch")
    before = len(woken(dh, 0))
    for n in range(1, 4):
        dh.model = Fake([stand_by("a watch")], loop=False, when_done=Reply())
        w.submit(HAIL)
        w.run(5)
        assert len(woken(dh, 0)) == before + n and dh.agent.standing_by


def test_a_hail_between_two_ships_that_nobody_holds_wakes_the_director_too(ships):
    """The Nancy hails a cutter by the director's hand, given at the prompt: none of it is in the
    director's own log, and it is told as of any hail to a ship nobody holds."""
    w, _ = scene(ships)
    lark = 'ship: a cutter "Lark" of Britain at 49 30.4 N 5 30 W, bound for Falmouth'
    assert w.world_order(lark).data.get("result") == "done"
    w.run(125)
    dh = director_by(w, "a watch")
    n = len(w.log)
    e = w.world_order('ship "Nancy": order hail the Lark: what ship is that?')
    assert e.data.get("result") == "done", e.text
    w.run(3)
    assert not [e for e in list(w.log)[n:] if e.kind.startswith("hail.")]
    assert woken(dh, e.tick) == ["a hail to the Lark, whose captain nobody holds"]
    assert "of the Nancy, hails the Lark (a cutter), whose captain" in data_turns(dh)[-1]["word"]


def test_a_hail_from_another_ship_to_one_somebody_holds_wakes_only_a_stand_by_for_hails(two_far):
    for until, wakes in (("a watch", False), ("a ship hails", True)):
        w = replay.read_checkpoint(two_far)[1]
        _, hails = _anna_talks(w)
        seat(K.station_world(w, "Bess")[1], captain, once(stand_by("a watch")))
        dh = director_by(w, until)
        assert bool(woken(dh, hails())) is wakes
        if wakes:
            assert data_turns(dh)[-1]["word"].endswith(
                "hails the Bess (a cutter): 'what ship is that?'. (This hail woke you.)"
            )


def test_a_hail_of_doubt_to_a_ship_nobody_holds_is_told_as_any_other(tmp_path):
    """A frigate's rules captain, four miles from the player, hails a revenue cutter who made no
    answer to his private signal (package 136's scene, its two ships moved off from ours): given
    by no order, and in no log of the director's."""
    from tests.test_friend_and_foe_136 import _challenge_world

    pair = """  - {id: amethyst, description: frigate, name: Amethyst, nation: britain,
     position: 49 33.5 N 5 30.0 W, goal: "patrolling off the Lizard within 10 miles",
     intent: "keep the station off the Lizard within 10 miles", colours: shown, heading_deg: 180}
  - {id: sherbourne, description: revenue cutter, name: Sherbourne, nation: britain,
     position: 49 34.0 N 5 28.0 W, goal: "cruising off the Lizard within 10 miles",
     intent: "cruise off the Lizard within 10 miles", colours: shown, heading_deg: 270}"""
    w = _challenge_world(tmp_path, pair)
    D.set_brief(w, "quiet-passage", source="the test")
    dh = director_by(w, "a watch")
    for _ in range(15):
        w.run(60)
        if of_kind(w.vessels.get("amethyst").crew.log, "hail.made"):
            break
    w.run(2)
    said = "the Amethyst (a frigate) hails the Sherbourne (a revenue cutter), whose captain nobody"
    words = [str(t.get("word")) for t in data_turns(dh)]
    assert any(said in x and "Her book answered for him: '" in x for x in words), words


def test_two_rules_captains_out_of_sight_wake_a_director_that_stands_by_for_hails():
    """The standard exchange of two far captains, who speak each other as they meet: no order's,
    and the only hails of the sea's own business. Told to a director that asked for hails."""
    for until, wakes in (("a watch", False), ("a hail", True)):
        w = hove_to_world()
        D.set_brief(w, "quiet-passage", source="the test")
        dh = director_by(w, until)
        for words in (
            'ship: a cutter "Lark" of Britain at 49 45 N 5 30 W, cruising off the Lizard, '
            "intent: cruise off the Lizard within 20 miles",
            'ship: a merchant brig "Anna" of Britain at 49 45.2 N 5 30 W, bound for Falmouth, '
            "intent: bound for Falmouth",
        ):
            assert w.world_order(words).data.get("result") == "done"
        for _ in range(10):
            w.run(60)
            if "lark" in str(w.vessels.find("Anna").brain.spoken_ids).lower() or woken(dh, 2):
                break
        lark, anna = w.vessels.find("Lark"), w.vessels.find("Anna")
        assert anna.id in lark.brain.spoken_ids or lark.id in anna.brain.spoken_ids
        w.run(2)
        assert bool(woken(dh, 2)) is wakes, data_turns(dh)[-1]
        assert not of_kind(w.log, "sail.spoke")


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


def test_a_hail_to_us_wakes_a_director_whatever_it_stands_by_for(ships):
    w, _ = scene(ships)
    dh = director_by(w, "a watch")
    _, at = _hails_us(w)
    w.run(5)
    assert woken(dh, at) and "within hail, hails us" in woken(dh, at)[0]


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


def test_her_captains_words_answer_the_ship_that_hailed_her_and_an_answer_costs_no_act(ships):
    w, v = scene(ships)
    director_by(w, "a watch")
    acts = D.budget_of(w).acts
    hail_from(w, "the player")
    for form, cost in (
        ('say as the captain of the Nancy: "From Guernsey, sir."', 0),
        ("say as the Nancy's captain: And a fair wind to you.", 1),  # unasked: an act
    ):
        said = D.direct(w, form, by="the test")
        assert said.startswith("Done: the captain of the Nancy hailed the Amazon"), said
        assert D.budget_of(w).acts == acts + cost
        acts = D.budget_of(w).acts
    heard = of_kind(w.log, "hail.heard")
    assert [e.severity.value for e in heard] == ["urgent"] * 2
    assert "within hail, hails us: 'From Guernsey, sir.'" in heard[0].text
    assert w.ship.extra["hail_pending"]["from"] == v.id  # `say to her: ...` answers
    assert any("Hailed the Amazon by the trumpet: 'From Guernsey" in e.text for e in v.crew.log)


def test_nobody_speaks_as_a_captain_somebody_holds_nor_beyond_hail(ships):
    order = 'say as the captain of the Nancy: "Good day."'
    w, v = scene(ships)
    h = seat_nancy(w, captain, once(stand_by("a watch")))
    w.run(2)
    said = D.direct(w, order, by="the test")
    assert said.startswith("Refused, by the rule of reach: the captain of the Nancy is held by a")
    assert not of_kind(w.log, "hail.heard")
    h.pause("the test")  # a paused station is its holder's still: her book speaks, and no other
    w.run(1)
    assert D.direct(w, order, by="the test").startswith("Refused, by the rule of reach")
    # the player's own captain is his, by any of his names
    for who in ("the captain of the Amazon", "the Amazon's captain", "the captain"):
        said = D.direct(w, f'say as {who}: "Good day."', by="the test")
        assert not said.startswith("Done"), said
    # and beyond the trumpet's reach
    w, _ = scene(ships, "far")
    far = 'ship: a cutter "Lark" of Britain at 49 35 N 5 30 W, bound for Falmouth'
    assert w.world_order(far).data.get("result") == "done"
    said = D.direct(w, 'say as the captain of the Lark: "Good day."', by="the test")
    assert "beyond hail" in said and not of_kind(w.log, "hail.heard")


def test_a_dry_run_says_what_her_captains_words_would_do_and_does_nothing(ships):
    w, _ = scene(ships)
    director_by(w, "a watch")
    n = len(w.log)
    order = 'say as the captain of the Nancy: "Good day."'
    said = str(T.call(w, "director", "world_order", {"text": order, "dry_run": True}))
    assert "the captain of the Nancy hailed the Amazon" in said, said
    assert not [e for e in list(w.log)[n:] if e.kind.startswith("hail.")]


# -- the words --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "words, at_a_ship, above",
    [
        ("hailed", "hailed", "a hail"),
        ("we are hailed", "hailed", "a hail"),
        ("a ship hails us", "hailed", "a hail"),
        ("a ship hails", "a hail", "a hail"),
        ("the player hails a ship", "a hail", "a hail"),
        ("any hail", "a hail", "a hail"),
        ("a ship is spoken", "a hail", "a hail"),
        ("our hail is answered", "a hail answered", "a hail answered"),
        ("she answers the hail", "a hail answered", "a hail answered"),
        ("a ship within hail", "a sail within hail", "a sail within hail"),
        ("a ship in hailing distance", "a sail within hail", "a sail within hail"),
        ("the lookout hails the deck", "a hail from the masthead", "a hail from the masthead"),
        ("the pilot hails", "the pilot's hail", "the pilot's hail"),
        # no hail, or more than a hail: not read as one, and refused as before
        ("no hail", None, None),
        ("a hail within 10 minutes", None, None),
        ("a hail and a strain warning", None, None),
        ("a hail before eight bells", None, None),
        ("a comet in the sky", None, None),
        # the opposite of a hail (the local reader's first should)
        ("out of hailing distance", None, None),
        ("out of hail", None, None),
        ("beyond hail", None, None),
        ("she leaves hailing distance", None, None),
        ("a hail unanswered", None, None),
        ("a hail goes unanswered", None, None),
        ("a hail is refused", None, None),
        ("the hails stop", None, None),
        # a sail near enough to be spoken, which was read as a hail (the play's reader's should)
        ("near enough to hail", "a sail within hail", "a sail within hail"),
        ("close enough to hail", "a sail within hail", "a sail within hail"),
        ("when she can be hailed", "a sail within hail", "a sail within hail"),
        ("when we can hail her", "a sail within hail", "a sail within hail"),
        ("a ship in hail", "a sail within hail", "a sail within hail"),
        ("hailing range", "a sail within hail", "a sail within hail"),
        # and words that no list of opposites had
        ("a hail missed", None, None),
        ("a hail declined", None, None),
        ("a hail withdrawn", None, None),
        ("the hail dies away", None, None),
        ("too distant to hail", None, None),
        ("the brig draws away from hail", None, None),
        ("the brig stops hailing", None, None),
        ("a hail of shot", None, None),
        ("the enemy leaves hail", None, None),
        ("the enemy never hails us", None, None),
        ("the enemy not within hail", None, None),
        ("nobody's hailing", None, None),
        ("the missed hails", None, None),
    ],
)
def test_what_a_stand_by_that_speaks_of_a_hail_means(words, at_a_ship, above):
    assert SR.hail_meant(words, above=False) == at_a_ship
    assert SR.hail_meant(words, above=True) == above


SAYINGS = {
    "a hail": (
        *("a hail", "any hail", "the next hail", "my hail", "the captain's hail", "hailing"),
        *("a hail made", "a hail is heard", "a hail comes", "a hail by trumpet"),
        *("a hail from the Nancy", "a hail to another ship", "a hail between two ships"),
        *("a ship hails", "someone hails", "the Nancy hails", "a merchant brig hails another"),
        *("the captain of the Nancy hails", "the player's ship hails", "a ship is hailing"),
        *("the player hails a ship", "the officer of the watch hails the Nancy"),
        *("a ship is hailed", "the Nancy is hailed by the player", "a ship is spoken"),
        *("the enemy hails", "the French frigate hails another", "we hail a ship"),
    ),
    "hailed": ("hailed", "we are hailed", "a ship hails us", "the Nancy hails our ship"),
    "a hail answered": (
        *("a hail answered", "our hail is answered", "an answer to our hail"),
        *("she answers the hail", "the Nancy replies to our hail"),
    ),
    "a sail within hail": (
        *("a sail within hail", "within hail", "the brig comes within hail of us"),
        *("at hailing distance", "a ship in hailing distance", "she is near enough to hail"),
        *("she can be hailed", "we can hail her", "near enough to hail another"),
        *("the enemy nears hail", "the brig's inside hail", "the Nancy reaches hailing distance"),
    ),
    "a hail from the masthead": ("the lookout hails the deck", "a hail from the masthead"),
    "the pilot's hail": ("the pilot hails", "the pilot's hail"),
}


@pytest.mark.parametrize("event", SAYINGS)
def test_a_hail_is_stood_by_for_in_a_whole_saying_and_one_word_more_is_refused(event):
    """The one rule of it: what is not the whole of a saying is not read as one, whatever the
    word is, for it may turn the saying round. So no list of such words is kept."""
    for said in SAYINGS[event]:
        for lead in ("", "when "):
            assert SR.hail_meant(lead + said, above=False) == event, lead + said
        for more in ("missed", "no more", "too late", "zyx", "and a shower", "within the hour"):
            assert SR.hail_meant(f"{said} {more}", above=False) is None, f"{said} {more}"


@pytest.mark.parametrize(
    "who", ("the enemy", "the merchant", "the French", "the brig's", "another")
)
def test_nothing_stands_between_a_ship_and_her_hail_but_the_words_of_a_saying(who):
    """The play's reader's must (nudge 593), and the whole of its shape: after a kind of ship any
    one word was read as her name, so that "the enemy never hails us" was a hail to us."""
    between = (
        *("not", "never", "no longer", "hardly", "seldom", "just out of", "past", "beyond"),
        *("leaves", "quits", "loses", "refuses", "ignores", "misses", "stops", "unable to"),
    )
    ends = (
        *("hail", "hails", "hailed", "hailing", "is hailed", "hails us", "is hailing"),
        *("within hail", "in hail", "at hailing distance", "can hail us", "near enough to hail"),
    )
    for word in between:
        for end in ends:
            assert SR.hail_meant(f"{who} {word} {end}", above=False) is None, (who, word, end)


@pytest.mark.parametrize(
    "until",
    (
        *("near enough to hail", "she can be hailed", "a ship in hail"),
        # the reader's six, each of which left an officer asleep till noon
        *("the enemy nears hail", "the enemy inside hail", "the brig's near hail"),
        *("the Nancy's inside hail", "the merchant nears hail", "at hail"),
    ),
)
def test_an_officer_who_asks_for_a_sail_near_enough_to_hail_is_woken_as_she_comes(until):
    """Played: taken for a hail, the words left him asleep as a cutter came within hail of him."""
    w = hove_to_world()
    oh = seat(w, officer, once(stand_by(until)))
    e = w.world_order(
        'ship: a cutter "Lark" of Britain at 49 30.2 N 5 30 W, bound for Falmouth, '
        "intent: bound for Falmouth"
    )
    assert e.data.get("result") == "done", e.text
    w.run(65)
    within = of_kind(w.log, "sail.within_hail")
    assert within and not of_kind(w.log, "hail.made")
    assert woken(oh, within[0].tick)


def test_the_stand_by_says_what_it_listens_for(ships):
    """The answer a station is given: any hail, or one to this ship; and nothing of hails where
    it stands by for something else."""
    w, _ = scene(ships)
    dh = director_by(w, "a watch")
    oh = seat(w, officer, once(stand_by("a watch")))
    for h, until, said in (
        (dh, "we are hailed", "until a hail (any hail, by any ship to any other)"),
        (oh, "a ship hails", "until a hail (any hail: made from this ship, or heard on her deck)"),
        (oh, "we are hailed", "until hailed (a hail to this ship)"),
        (oh, "a sail sighted", "until a sail sighted"),
    ):
        assert f"Standing by {said}" in h.stand_by(until)


def test_a_stand_by_for_the_opposite_of_a_hail_is_refused_and_said_so(ships):
    """Refused as on the trunk, at the director's station and at the ship's own: neither is left
    asleep for an event it did not ask for."""
    w, _ = scene(ships)
    for h in (director_by(w, "a watch"), seat(w, officer, once(stand_by("a watch")))):
        for until in ("out of hailing distance", "the brig is beyond hail", "a hail unanswered"):
            said = h.stand_by(until)
            assert "Standing by" not in said, said
            assert h.agent.stand_by.words == "a watch"


def test_a_ships_own_station_is_woken_by_a_hail_and_by_hailed_as_it_asked(ships):
    """On her own deck 'a hail' is the captain's too, and 'hailed' is one made to her."""
    for until, wakes in (("a hail", True), ("a sail spoken", True), ("hailed", False)):
        w, _ = scene(ships)
        oh = seat(w, officer, once(stand_by(until)))
        w.run(1)
        at = hail_from(w, "the player")
        w.run(3)
        assert bool(woken(oh, at)) is wakes, until
        if not wakes:
            _hails_us(w)
            w.run(3)
            assert "hails us" in woken(oh, at)[0]


@pytest.mark.parametrize("event", ("a hail", "a sail spoken", "hailed"))
def test_a_standing_order_fires_at_a_hail_heard_and_not_at_the_ships_own(ships, event):
    """`at a hail then ...` was written for a hail heard: the captain's own, or his officer's,
    fires none of her orders, as a station's own voice ends no stand-by of its own."""
    w, _ = scene(ships)
    e = w.submit(f'standing order "the hail": at {event} then heave the lead')
    assert e.kind != "order.rejected", e.text
    officer_who_hails_when_told(w)

    def fired() -> int:
        return len([e for e in w.log if e.actor == "standing order 'the hail'"])

    for who in ("the player", "the officer"):
        hail_from(w, who)
        w.run(5)
        assert not fired(), who
    _hails_us(w)
    w.run(5)
    assert fired()


def test_a_standing_order_at_a_hail_hears_none_between_two_other_ships(ships, tmp_path):
    """`at a hail` is a hail to her (the play's reader's second should, and the lead's word). Not
    one given as an order close by, which her log has nothing of; nor two rules captains speaking
    each other in her lookout's sight, which is a line of her log and wakes a stand-by for a
    hail, but is nothing said to her."""
    from tests.test_friend_and_foe_136 import _challenge_world

    order = 'standing order "the hail": at a hail then heave the lead'

    def fired(w) -> list:
        return [e for e in w.log if e.actor == "standing order 'the hail'"]

    w, _ = scene(ships)
    lark = 'ship: a cutter "Lark" of Britain at 49 30.4 N 5 30 W, bound for Falmouth'
    assert w.world_order(lark).data.get("result") == "done"
    w.run(125)
    assert w.submit(order).kind != "order.rejected"
    e = w.world_order('ship "Nancy": order hail the Lark: what ship is that?')
    assert e.data.get("result") == "done", e.text
    w.run(5)
    assert not fired(w)
    pair = """  - {id: amethyst, description: frigate, name: Amethyst, nation: britain,
     position: 49 50.0 N 5 30.0 W, goal: "patrolling off the Lizard within 10 miles",
     intent: "keep the station off the Lizard within 10 miles", colours: shown, heading_deg: 180}
  - {id: sherbourne, description: revenue cutter, name: Sherbourne, nation: britain,
     position: 49 50.5 N 5 28.0 W, goal: "cruising off the Lizard within 10 miles",
     intent: "cruise off the Lizard within 10 miles", colours: shown, heading_deg: 270}"""
    w = _challenge_world(tmp_path, pair)
    w.submit("heave to")
    assert w.submit(order).kind != "order.rejected"
    oh = seat(w, officer, once(stand_by("a hail")))
    for _ in range(40):
        w.run(60)
        if of_kind(w.log, "sail.spoke"):
            break
    spoke = of_kind(w.log, "sail.spoke")
    w.run(2)
    assert spoke and woken(oh, spoke[0].tick) and not fired(w)


# -- the roads of a load ------------------------------------------------------------------------


def test_the_hail_the_word_and_the_answer_are_the_same_by_every_road_of_a_load(ships):
    """The player's hail, the director woken, her captain's words given for him by the director's
    own tool, and the officer's hail after it: the same logs, and the same director's log, by the
    checkpoint, by the transcripts and by the acts."""
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    for words in (CREWED, 'ship "Nancy": order heave to for a watch'):
        assert w.world_order(words).data.get("result") == "done"
    w.run(125)
    answer = 'say as the captain of the Nancy: "Good day to you, sir."'

    def act(last, _turns):
        if "whose captain nobody holds" in str(last.get("word") or ""):
            return reply("", call("world_order", text=answer), call("stand_by", until="a watch"))
        return stand_by("a hail")

    dh = seat_director(w, Fake([act], loop=True), every=NEVER)
    officer_who_hails_when_told(w)
    w.run(2)
    hail_from(w, "the player")
    w.run(5)
    hail_from(w, "the officer")
    w.run(60)
    assert len(of_kind(w.log, "hail.heard")) == 2 and len(woken(dh, 126)) == 2
    data = json.loads(json.dumps(w.save()))
    want = (w.log.digest(), w.vessels.find("Nancy").crew.log.digest(), D.log_lines(w))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        got = (copy.log.digest(), copy.vessels.find("Nancy").crew.log.digest(), D.log_lines(copy))
        assert got == want, road


def test_a_checkpoint_loaded_goes_on_as_the_game_did(ships, tmp_path):
    w, _ = scene(ships)
    director_by(w, "a hail")
    copy = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "a.ckpt"))[1]
    for world in (w, copy):
        hail_from(world, "the player")
        world.run(30)
    assert copy.log.digest() == w.log.digest()
    assert D.log_lines(copy) == D.log_lines(w)


def _gone_visiting(w, v):
    """The Nancy's captain, a model, sent aboard the frigate in his own boat, and there still: his
    station gone with him as a visitor's."""
    sent: list[int] = []

    def act(_last, _turns):
        if not sent:
            sent.append(1)
            order = "send the boat to the frigate with the captain"
            return reply("", call("submit_order", text=order), call("stand_by", until="a glass"))
        return stand_by("a glass")

    h = seat_nancy(w, captain, act)
    man = v.crew.people.captain
    for _ in range(60):
        w.run(60)
        if man.hull == w.own.id:
            break
    assert man.hull == w.own.id and h.visiting and "captain" not in v.crew.agents
    return h, man


def test_a_ship_whose_captain_is_gone_visiting_is_answered_for_and_he_is_nobodys_to_speak_for(
    ships,
):
    """His station is with him aboard the frigate, and a model holds it: his ship answers a hail
    by whoever is aboard her, as before he left; and the director is not told that nobody holds
    him, nor may it speak for him."""
    w, v = scene(ships)
    _, man = _gone_visiting(w, v)
    dh = director_by(w, "a watch")
    at = hail_from(w, "the player")
    w.run(5)
    answered = of_kind(w.log, "hail.answered", at)
    assert answered and "The Nancy of Guernsey" in answered[0].text, "his ship is silent"
    assert not woken(dh, at) and "whose captain nobody holds" not in json.dumps(data_turns(dh))
    said = D.direct(w, 'say as the captain of the Nancy: "Good day."', by="the test")
    assert said.startswith("Refused, by the rule of reach: the captain of the Nancy is held by a")


def test_a_visiting_captain_is_his_holders_in_every_boat_he_goes_in(ships):
    """The local reader's second must (nudge 555). From his own deck to ours and home again, the
    player hailing his ship at each stage: she answers by her book while his station is a
    visitor's, aboard us and in the boat home till he is on his own deck. At home, and in the boat
    OUT, the station is his own yet and the answer is left to him, as it was on the trunk before the
    hails: that is not a fault to be mended here. And at no stage is the director told that nobody
    holds him, nor let speak for him."""
    w, v = scene(ships)
    bid: list[str] = []

    def act(_last, _turns):
        if bid:
            return reply(
                "", call("submit_order", text=bid.pop()), call("stand_by", until="a glass")
            )
        return stand_by("a glass")

    h = seat_nancy(w, captain, act)
    man = v.crew.people.captain
    dh = director_by(w, "a watch")

    def order(words: str) -> None:
        bid.append(words)
        h.add_word("as you were bid", "a word")

    def until(there) -> None:
        for _ in range(120):
            w.run(10)
            if there():
                return
        raise AssertionError(f"{man.where} {man.hull}")

    def stage(visiting: bool) -> None:
        assert h.visiting is visiting
        at = hail_from(w, "the player")
        w.run(2)
        assert bool(of_kind(w.log, "hail.answered", at)) is visiting, man.where
        assert not woken(dh, at)
        said = D.direct(w, 'say as the captain of the Nancy: "Good day."', by="the test")
        assert said.startswith("Refused, by the rule of reach: the captain of the Nancy is held")

    stage(visiting=False)  # on his own deck
    order("send the boat to the frigate with the captain")
    until(lambda: man.where == "boat")
    stage(visiting=False)  # the boat out
    until(lambda: man.hull == w.own.id)
    stage(visiting=True)  # aboard us
    order("come aboard")
    until(lambda: man.where == "boat")
    stage(visiting=True)  # the boat home
    until(lambda: man.hull == v.id)
    stage(visiting=False)


def test_a_visitor_who_stands_down_leaves_his_ship_to_her_book_and_himself_to_the_director(ships):
    """The local reader's third must (nudge 579). The Nancy's captain, a model, is aboard us
    visiting, and his model stands down there: nobody holds him, nor her. She answers a hail by her
    book, as she did while he was held; and the director is woken by it, is told her answer, where
    he is, and that nobody holds him, and may speak for him where he stands."""
    w, v = scene(ships)
    h, man = _gone_visiting(w, v)
    dh = director_by(w, "a watch")
    h.stand_down("his model's day is done", by="the test")
    assert h.agent.released and man.hull == w.own.id
    at = hail_from(w, "the player")
    w.run(5)
    answered = of_kind(w.log, "hail.answered", at)
    assert answered and "The Nancy of Guernsey" in answered[0].text, "his ship is silent"
    assert woken(dh, at) == ["a hail to the Nancy, whose captain nobody holds"]
    told = data_turns(dh)[-1]["word"]
    assert "Her book answered for him: 'The Nancy of Guernsey" in told
    assert f"He is not aboard her: {man.name} is aboard the {w.ship.name}" in told
    said = D.direct(w, 'say as the captain of the Nancy: "Good day to you."', by="the test")
    assert said.startswith(f"Done: {man.name} spoke on the quarterdeck"), said
    # and so she does when he is home again, with nobody at his station
    assert w.submit(f"send the boat to the Nancy with {man.name}").kind == "order.accepted"
    for _ in range(120):
        w.run(10)
        if man.hull == v.id:
            break
    assert man.hull == v.id
    at = hail_from(w, "the player")
    w.run(5)
    assert of_kind(w.log, "hail.answered", at), "his ship is silent, and he aboard her"


def test_a_captain_in_his_own_manned_boat_has_left_his_ship_to_answer_for_herself(ships):
    """The boat is a hull of her own while she is manned, and he in her, away from his ship: her
    commander since carried fault 167's mend (old: "and he a visitor's station in her")."""
    w, v = scene(ships)
    go = reply("", call("submit_order", text="go to the boat"), call("stand_by", until="a glass"))
    h = seat_nancy(w, captain, once(go))
    dh = director_by(w, "a watch")
    w.run(30)
    man = v.crew.people.captain
    assert h.visiting and man.hull not in (None, v.id, w.own.id)
    at = hail_from(w, "the player")
    w.run(2)
    assert of_kind(w.log, "hail.answered", at) and not woken(dh, at)
    said = D.direct(w, 'say as the captain of the Nancy: "Good day."', by="the test")
    assert said.startswith("Refused, by the rule of reach: the captain of the Nancy is held")


def test_a_captain_the_game_holds_is_spoken_for_from_where_he_stands(ships):
    """The play's reader's third should, from his own deck to ours and home again. The director is
    told where he is. Aboard her, he is heard by her trumpet; in the boat, out and home, by nobody;
    and aboard us he speaks on our quarterdeck, where he stands, and not from the brig he has left.
    His ship answers a hail by her book throughout."""
    w, v = scene(ships)
    dh = director_by(w, "a watch")
    man = v.crew.people.captain
    # the name this was written with: her people are named from her own nation's list since
    # package 153 (fault 527), and her captain drew another
    man.name = "Mr Bradley"
    words = 'say as the captain of the Nancy: "Good day to you."'

    def until(there) -> None:
        for _ in range(120):
            w.run(10)
            if there():
                return
        raise AssertionError(f"{man.where} {man.hull}")

    def said_of_him() -> tuple[str, str, list]:
        """What the director is told of him, what comes of speaking for him, and what is heard."""
        at = hail_from(w, "the player")
        w.run(2)
        assert of_kind(w.log, "hail.answered", at)
        told, n = data_turns(dh)[-1]["word"].split("\n")[-1], len(w.log)
        done = D.direct(w, words, by="the test")
        return told, done, [e for e in list(w.log)[n:] if e.kind != "world.order"]

    def aboard_her() -> None:
        told, done, heard = said_of_him()
        assert "He is yours to speak for if you will, while she is within hail" in told
        assert done.startswith("Done: the captain of the Nancy hailed the Amazon")
        assert [e.kind for e in heard] == ["hail.heard"]

    def in_the_boat() -> None:
        told, done, heard = said_of_him()
        assert "He is not aboard her: Mr Bradley is in the boat, and nobody speaks for him" in told
        assert "nobody can hear Mr Bradley: he is in the boat" in done and not heard

    aboard_her()
    out = f'ship "Nancy": order send the boat to the {w.ship.name} with the captain'
    assert w.world_order(out).data.get("result") == "done"
    until(lambda: man.where == "boat")
    in_the_boat()
    until(lambda: man.hull == w.own.id)
    told, done, heard = said_of_him()
    assert (
        "Mr Bradley is aboard the Amazon, on the quarterdeck. You may speak for him there" in told
    )
    assert done.startswith("Done: Mr Bradley spoke on the quarterdeck") and "an answer" not in done
    assert [e.text for e in heard] == [
        "Mr Bradley, the master of the Nancy, on the quarterdeck: Good day to you."
    ]
    assert w.submit("send the boat to the Nancy with Mr Bradley").kind == "order.accepted"
    until(lambda: man.where == "boat")
    in_the_boat()
    until(lambda: man.hull == v.id)
    aboard_her()
