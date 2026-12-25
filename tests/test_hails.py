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
if one is seated, is told and may speak for him. A hailer who gets no answer in five minutes
is told so." (`docs/design/Report-Package90-Hails.md`.)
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
from tests.test_brains import put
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
    h = seat_nancy(w, captain, once(stand_by("a glass")))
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
        seat(K.station_world(w, "Bess")[1], captain, once(stand_by("a glass")))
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
    h = seat_nancy(w, captain, once(stand_by("a glass")))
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
    ],
)
def test_what_a_stand_by_that_speaks_of_a_hail_means(words, at_a_ship, above):
    assert SR.hail_meant(words, above=False) == at_a_ship
    assert SR.hail_meant(words, above=True) == above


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


# -- 320: the deck answers, and the hailer is told -------------------------------------------------

FROM_HER = "hail the frigate: "


def hailed_by_nancy(w, words: str = "what ship is that?", until: str = "a hail answered"):
    """The Nancy's captain, a model, hails the frigate and stands by for her answer: his harness,
    and the tick of it."""
    act = once(
        reply("", call("submit_order", text=FROM_HER + words), call("stand_by", until=until))
    )
    h = seat_nancy(w, captain, act)
    return h, of_kind(w.log, "hail.heard")[-1].tick


def _player_asleep(w) -> None:
    man = w.people.captain
    _behind(w, w.needs.take_in_hand(man), awake=30)
    assert "You turn in below" in w.submit("sleep").text


def _player_below(w) -> None:
    assert w.submit("go below").kind != "order.rejected"
    w.run(60)
    assert w.people.effective_place(w.people.captain) == "cabin"


def _player_asleep_on_deck(w) -> None:
    """So long without sleep that he drops where he stands, on his own quarterdeck."""
    man = w.people.captain
    _behind(w, w.needs.take_in_hand(man), awake=60)
    w.run(61)
    assert man.needs.asleep == "where he is"
    assert w.people.effective_place(man) == "quarterdeck"


OURS = "His Majesty's ship Amazon. And what ship is that?"


@pytest.mark.parametrize("away", (_player_asleep, _player_below, _player_asleep_on_deck))
def test_the_officer_of_the_watch_answers_with_her_name_for_a_captain_not_on_deck(ships, away):
    """Fault 320's own case: nobody at her deck stations but a player asleep, or below. The
    officer answers in the same second, on her log as his and on the hailer's as hers; her
    captain is called; and the captain may say more."""
    w, v = scene(ships)
    away(w)
    h, at = hailed_by_nancy(w)
    ours = of_kind(w.log, "hail.answered", at)
    assert [e.text for e in ours] == [f"Mr Pearce answers the hail: '{OURS}'."]
    hers = of_kind(v.crew.log, "hail.answered", at)
    assert any(f"answers the hail: '{OURS}'" in e.text for e in hers)
    w.run(5)
    assert of_kind(w.log, "report.called", at)
    assert w.ship.extra["hail_pending"]["from"] == v.id  # `say to her: ...`
    w.run(420)
    assert not of_kind(v.crew.log, "hail.unanswered")


@pytest.mark.parametrize("bed", ("from the deck", "gone below first"))
@pytest.mark.parametrize("road", ("hailed by order", "a ship's first hail"))
def test_the_officer_has_answered_before_the_line_that_wakes_the_captain(
    ships, road, bed, monkeypatch
):
    """Who has her deck is asked as the hail comes. The player asleep below, turned in from the
    deck or gone below first and turned in from his cabin, and the hail's own line wakes him and
    has him on the quarterdeck in that second (a stand-in for the sleep's mend, which wakes a
    sleeper by any urgent line and calls him up from either bed): her officer has answered with
    her name all the same, by either road of a hail. The next hail finds him there, and is left
    to him."""
    w, v = scene(ships)
    man = w.people.captain
    if bed == "gone below first":
        _player_below(w)
    _player_asleep(w)
    assert w.people.effective_place(man) == "cabin"
    record = w.record

    def wakes_him(severity, kind, *args, **kwargs):
        e = record(severity, kind, *args, **kwargs)
        if e.severity.value == "urgent" and man.needs.asleep:
            w.needs.wake(man, None, "")
            man.where = "quarterdeck"
        return e

    monkeypatch.setattr(w, "record", wakes_him)
    n = len(w.log)
    if road == "hailed by order":
        hailed_by_nancy(w)
    else:
        _a_cutter_closes(w)
        w.run(65)
    said = [e.text for e in list(w.log)[n:] if e.kind == "hail.answered"]
    assert said == [f"Mr Pearce answers the hail: '{OURS}'."]
    assert not man.needs.asleep and w.people.effective_place(man) == "quarterdeck"
    n = len(w.log)
    e = v.crew.submit(FROM_HER + "whither bound?", actor="the captain")
    assert e.kind != "order.rejected", e.text
    later = [e.kind for e in list(w.log)[n:] if e.kind.startswith("hail.")]
    assert "hail.heard" in later and "hail.answered" not in later


def test_a_captain_ashore_hears_nothing_of_a_hail_and_his_officer_answers_it():
    """The frigate at her anchor in Carrick Road and the player landed at Falmouth, hailed by a
    cutter whose captain a model holds: Mr Pearce answers with her name; nobody is sent for, for
    there is nobody aboard to send for; and of the hail and its answer the player's own play log
    shows nothing, where he stands."""
    from freesail.world import knowledge
    from tests.test_ports import CARRICK_ROAD, at_anchor_in

    w = at_anchor_in(CARRICK_ROAD)
    company = "in company with the ship"
    station = "patrol off the Lizard within 5 miles"  # a captain of her own, for the seat
    put(w, "cutter", "britain", "50 10.1 N 5 02 W", company, intent=station, name="Lark")
    bid: list[int] = []

    def act(_last, _turns):
        if bid:
            bid.pop()
            hail = call("submit_order", text="hail the frigate: what ship is that?")
            return reply("", hail, call("stand_by", until="a hail answered"))
        return stand_by("a glass")

    crew = K.station_world(w, "Lark")[1]
    h = seat(crew, captain, act)
    man = w.people.captain
    assert w.submit("go ashore").kind != "order.rejected"
    for _ in range(60):
        w.run(60)
        if man.where == "shore":
            break
    assert man.where == "shore" and not man.aboard
    at = w.clock.tick
    bid.append(1)
    h.add_word("hail her now", "a word")
    w.run(5)
    lines = [e for e in w.log if e.tick >= at and e.kind.startswith(("hail.", "report."))]
    assert [e.text for e in lines] == [
        "A cutter, within hail, hails us: 'what ship is that?'.",
        f"Mr Pearce answers the hail: '{OURS}'.",
    ]
    ashore, seat_of = knowledge.players_senses(w), knowledge.players_station(w)
    assert not any(knowledge.hears(w, ashore, e, seat_of) for e in lines)
    assert any(f"answers the hail: '{OURS}'" in e.text for e in of_kind(crew.log, "hail.answered"))


def test_the_officer_gives_her_name_and_nothing_more(ships):
    """Asked whence, whither and to heave to, he says who she is; no sail is moved for him. And a
    merchantman's mate tells a stranger neither her voyage nor her cargo."""
    w, _ = scene(ships)
    _player_asleep(w)
    n = len(w.log)
    hailed_by_nancy(w, "whence and whither bound? Heave to, I am sending a boat")
    said = [e for e in list(w.log)[n:] if e.kind == "hail.answered"]
    assert [e.data["answer"] for e in said] == [OURS]
    assert not [e for e in list(w.log)[n:] if e.kind == "order.accepted"]
    w, v = scene(ships)
    _asleep(w, v)
    e = w.submit("hail the brig: what ship is that, and what cargo?")
    assert e.data["answer"] == "The Nancy of Guernsey."


def test_a_person_awake_on_her_deck_is_left_to_answer_and_nobody_speaks_for_him(ships):
    """The player on deck; and a model that holds the officer's station while the captain sleeps,
    who is woken and answers with his own hail."""
    w, _ = scene(ships)
    _, at = hailed_by_nancy(w)
    w.run(5)
    assert not of_kind(w.log, "hail.answered", at)

    def act(last, _turns):
        if "hails us" in json.dumps(last, default=str) and not answered:
            answered.append(1)
            return reply("", call("submit_order", text="hail the brig: the Amazon, frigate"))
        return stand_by("a watch")

    answered: list[int] = []
    w, v = scene(ships)
    seat(w, officer, act)
    _player_asleep(w)
    _, at = hailed_by_nancy(w)
    w.run(5)
    assert not of_kind(w.log, "hail.answered", at)
    assert "the Amazon, frigate" in of_kind(v.crew.log, "hail.heard", at)[-1].text


def test_nobody_of_hers_awake_on_deck_the_officers_station_held_too(ships):
    """The Nancy's captain and her officer both models, both asleep below: the deck answers, and
    sends for her captain, whom no officer of the rules' is there to call."""
    w, v = scene(ships)
    h, _ = _asleep(w, v)
    oh = seat_nancy(w, officer, once(stand_by("a watch")))
    w.run(61)
    mate = v.crew.stations.holder("officer of the watch")
    v.crew.needs.sleep_below(mate)
    assert mate.needs.asleep == "below" and oh.started
    at = hail_from(w, "the player")
    w.run(3)
    assert of_kind(v.crew.log, "hail.answered", at)[0].text == (
        "The deck answers the hail: 'The Nancy of Guernsey.'."
    )
    assert of_kind(v.crew.log, "report.called", at) and woken(h, at)


def test_under_colours_not_her_own_nobody_answers_for_her_captain_and_the_hailer_is_told(ships):
    w, v = scene(ships)
    assert w.submit("hoist French colours").kind == "colours.changed"
    _player_asleep(w)
    _, at = hailed_by_nancy(w)
    w.run(5)
    assert not of_kind(w.log, "hail.answered", at) and of_kind(w.log, "report.called", at)
    w.run(400)
    assert of_kind(v.crew.log, "hail.unanswered", at)


def test_a_hailer_who_gets_no_answer_in_five_minutes_is_told_and_his_wait_is_ended(ships):
    """The player awake on deck and silent. Told on the hailer's own log, once, in the minute after
    the five; and his stand-by for an answer, which could never come, is ended by it."""
    w, v = scene(ships)
    h, at = hailed_by_nancy(w)
    w.run(at + 299 - w.clock.tick)
    assert not of_kind(v.crew.log, "hail.unanswered") and h.agent.standing_by
    w.run(62)
    told = of_kind(v.crew.log, "hail.unanswered")
    assert [e.text for e in told] == ["A frigate makes no answer to our hail."]
    assert told[0].severity.value == "notable" and at + 300 <= told[0].tick < at + 361
    w.run(1)
    assert "no answer to a hail" in woken(h, told[0].tick)[0]
    w.run(600)
    assert len(of_kind(v.crew.log, "hail.unanswered")) == 1


def test_a_hail_answered_within_the_five_minutes_is_not_said_to_be_unanswered(ships):
    w, v = scene(ships)
    _, at = hailed_by_nancy(w)
    w.run(200)
    assert w.submit("say to her: the Amazon, sir, for Falmouth").kind.startswith("hail.")
    w.run(400)
    assert not of_kind(v.crew.log, "hail.unanswered")


def test_a_player_who_hails_a_silent_ship_is_told_once_however_often_he_hails(ships):
    """A model holds her, and is awake on her deck, and says nothing: three hails in as many
    minutes, and one line for the five."""
    w, _ = scene(ships)
    seat_nancy(w, captain, once(stand_by("a glass")))
    for _ in range(3):
        w.submit(HAIL)
        w.run(60)
    w.run(360)
    told = of_kind(w.log, "hail.unanswered")
    assert len(told) == 1 and "makes no answer to our hail." in told[0].text


def test_no_answer_fires_no_standing_order_for_an_answer(ships):
    w, _ = scene(ships)
    seat_nancy(w, captain, once(stand_by("a glass")))
    e = w.submit('standing order "it": at a hail answered then heave the lead')
    assert e.kind != "order.rejected", e.text
    w.submit(HAIL)
    w.run(420)
    assert of_kind(w.log, "hail.unanswered")
    assert not [e for e in w.log if e.actor == "standing order 'it'"]


# -- a King's ship's own first hail ----------------------------------------------------------------


def _a_cutter_closes(w, intent: str = "cruise off the Lizard within 5 miles") -> None:
    e = w.world_order(
        'ship: a cutter "Lark" of Britain at 49 30.2 N 5 30 W, cruising off the Lizard, '
        f"intent: {intent}"
    )
    assert e.data.get("result") == "done", e.text


def test_a_kings_ships_own_first_hail_is_a_hail_as_any_other():
    """A cutter's rules captain hails as she comes within hail: on our log as a hail, urgent,
    after the sail's own line; whoever stands by for "hailed" is woken; and it is kept for our
    answer. The player on deck: nobody answers for him."""
    w = hove_to_world()
    D.set_brief(w, "quiet-passage", source="the test")
    dh = director_by(w, "hailed")
    oh = seat(w, officer, once(stand_by("hailed")))
    _a_cutter_closes(w)
    w.run(65)
    kinds = [e.kind for e in w.log if e.kind in ("sail.within_hail", "hail.heard")]
    assert kinds == ["sail.within_hail", "hail.heard"]
    heard = of_kind(w.log, "hail.heard")[0]
    assert heard.severity.value == "urgent"
    assert heard.text == "The cutter, within hail, hails us: 'What ship is that?'."
    assert woken(dh, heard.tick) and woken(oh, heard.tick)
    assert not of_kind(w.log, "hail.answered")
    assert w.ship.extra["hail_pending"]["words"] == "What ship is that?"


def test_a_kings_ships_first_hail_is_answered_by_whoever_has_our_deck():
    """The player asleep, her officer; her rules captain commanding her, her book."""
    w = hove_to_world()
    _player_asleep(w)
    _a_cutter_closes(w)
    w.run(65)
    assert [e.text for e in of_kind(w.log, "hail.answered")] == [
        f"Mr Pearce answers the hail: '{OURS}'."
    ]
    w = hove_to_world()
    assert w.world_order("captain: intent cruise off the Lizard within 10 miles").data["result"]
    assert w.captain.commands
    _a_cutter_closes(w)
    w.run(65)
    said = of_kind(w.log, "hail.answered")
    assert len(said) == 1 and said[0].text == f"Answered the cutter's hail: '{OURS}'."


def test_a_ship_whose_captain_a_model_holds_makes_no_hail_he_did_not_give():
    """The first hail is her rules captain's: with a model at his station she comes within hail,
    and is told of as before, and says nothing till he does."""
    w = hove_to_world()
    _a_cutter_closes(w)
    seat(K.station_world(w, "Lark")[1], captain, once(stand_by("a glass")))
    w.run(65)
    within = of_kind(w.log, "sail.within_hail")
    assert within and "She hails" not in within[0].text
    assert not of_kind(w.log, "hail.heard") and "hail_pending" not in w.ship.extra


def test_the_silence_the_decks_answer_and_a_first_hail_are_the_same_by_every_road_of_a_load():
    """The Nancy's captain hails back a player who says nothing, is told so, and hails again with
    the player below, whose officer answers; then a cutter's first hail: the same logs by the
    transcripts and by the acts."""
    w = hove_to_world()
    for words in (CREWED, 'ship "Nancy": order heave to for a watch'):
        assert w.world_order(words).data.get("result") == "done"
    w.run(125)
    v = w.vessels.find("Nancy")

    def act(last, _turns):
        why = str(last.get("reason") or "")
        if "hails us" in why or "no answer to a hail" in why:
            hail = call("submit_order", text="hail the frigate: what ship is that?")
            return reply("", hail, call("stand_by", until="a hail answered"))
        return stand_by("a glass")

    seat_nancy(w, captain, act)
    w.submit(HAIL)
    w.run(120)
    w.submit("go below")
    w.run(260)
    ours, hers = w.log, v.crew.log
    assert len(of_kind(hers, "hail.unanswered")) == 1
    assert [e.data["by"] for e in of_kind(ours, "hail.answered") if e.data.get("own")]
    _a_cutter_closes(w)
    w.run(130)
    assert len(of_kind(ours, "hail.heard")) == 3
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        got = (copy.log.digest(), copy.vessels.find("Nancy").crew.log.digest())
        assert got == (ours.digest(), hers.digest()), road


def _gone_visiting(w, v):
    """The Nancy's captain, a model, sent aboard the frigate in his own boat, and there still: his
    station gone with him as a visitor's."""
    sent: list[int] = []

    def act(_last, _turns):
        if not sent:
            sent.append(1)
            order = f"send the boat to the {w.ship.name} with the captain"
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
    assert [e.data["answer"] for e in of_kind(v.crew.log, "hail.answered", at)] == [
        "The Nancy of Guernsey."  # out of his ship: her name, by her officer, and no more
    ]
    assert not woken(dh, at) and "whose captain nobody holds" not in json.dumps(data_turns(dh))
    said = D.direct(w, 'say as the captain of the Nancy: "Good day."', by="the test")
    assert said.startswith("Refused, by the rule of reach: the captain of the Nancy is held by a")


@pytest.mark.parametrize("visitor", ("awake", "asleep"))
def test_a_visitor_aboard_her_is_none_of_hers_and_has_not_her_deck(ships, visitor):
    """The Nancy's captain aboard the frigate, awake on her quarterdeck or asleep aboard her, and
    the player asleep below: a cutter hails the frigate, and Mr Pearce answers for her."""
    w, v = scene(ships)
    _, man = _gone_visiting(w, v)
    if visitor == "asleep":
        _behind(w, w.needs.take_in_hand(man), awake=60)
        w.run(61)
        assert man.needs.asleep
    else:
        assert w.people.effective_place(man) == "quarterdeck" and not man.needs.asleep
    _player_asleep(w)
    here = w.vessels.find("Nancy").position
    put(w, "cutter", "britain", here, "bound for Falmouth", "bound for Falmouth", name="Lark")
    w.run(125)  # her masthead has looked, and has us
    crew = K.station_world(w, "Lark")[1]
    n = len(w.log)
    e = crew.submit("hail the frigate: what ship is that?", actor="the captain")
    assert e.kind == "hail.answered", e.text
    said = [e.text for e in list(w.log)[n:] if e.kind.startswith("hail.")]
    assert said[-1] == f"Mr Pearce answers the hail: '{OURS}'."


def test_a_visiting_captain_is_his_holders_in_every_boat_he_goes_in(ships):
    """The local reader's second must (nudge 555). From his own deck to ours and home again, the
    player hailing his ship at each stage. On his own deck the answer is left to him. Out of his
    ship, whether his station is his own yet (the boat out) or a visitor's (aboard us, and in the
    boat home), her officer answers with her name and no more (carried fault 320, the lead's third
    answer: "asleep, below or out of the ship"). And at no stage is the director told that nobody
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

    def stage(visiting: bool, aboard_her: bool = False) -> None:
        assert h.visiting is visiting
        at = hail_from(w, "the player")
        w.run(2)
        said = [e.data["answer"] for e in of_kind(v.crew.log, "hail.answered", at)]
        assert said == ([] if aboard_her else ["The Nancy of Guernsey."]), man.where
        assert bool(of_kind(w.log, "hail.answered", at)) is not aboard_her, man.where
        assert not woken(dh, at)
        said = D.direct(w, 'say as the captain of the Nancy: "Good day."', by="the test")
        assert said.startswith("Refused, by the rule of reach: the captain of the Nancy is held")

    stage(visiting=False, aboard_her=True)
    order(f"send the boat to the {w.ship.name} with the captain")
    until(lambda: man.where == "boat")
    stage(visiting=False)  # the boat out
    until(lambda: man.hull == w.own.id)
    stage(visiting=True)  # aboard us
    order("come aboard")
    until(lambda: man.where == "boat")
    stage(visiting=True)  # the boat home
    until(lambda: man.hull == v.id)
    stage(visiting=False, aboard_her=True)


def test_a_captain_in_his_own_manned_boat_has_left_his_ship_to_answer_for_herself(ships):
    """The boat is a hull of her own while she is manned, and he a visitor's station in her."""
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
        "Mr Bradley, the master, on the quarterdeck: Good day to you."
    ]
    assert w.submit("send the boat to the Nancy with Mr Bradley").kind == "order.accepted"
    until(lambda: man.where == "boat")
    in_the_boat()
    until(lambda: man.hull == v.id)
    aboard_her()
