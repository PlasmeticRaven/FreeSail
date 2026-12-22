"""The floor of waking (package 139, first step): the scenes the owner agreed, from play.

Each scene is built here with scripted stations (the fake: no model is seated or asked
anything, and nothing reaches the network) and reads what happened from the ship's log, a
station's sample or the door's answer, never from the function that chose it. The owner's
principle: "a false-alarm wake is better than a slept-through event"; the owner's rule: a
notable event wakes every station but the director, "only toggled off with a warning".

Scene 7 (the quiet watch) and the count are in `tests/test_floor_count.py`; scene 12 (the
clock given back) in `tests/test_clock_given_back.py`.
"""

from __future__ import annotations

import math
from datetime import datetime
from typing import Any

import pytest

from freesail import units
from freesail.agents import floor
from freesail.agents.agent import SamplingPolicy, captain, officer, watcher
from freesail.agents.fake import Fake
from freesail.agents.harness import Harness
from freesail.agents.model import DATA
from freesail.core.events import Severity
from tests.test_agents import call, reply

A_MILE = units.NAUTICAL_MILE


# ---------------------------------------------------------------------------
# What the scenes share
# ---------------------------------------------------------------------------


def seat(world: Any, until: str | list, make=captain, every: int | None = None, **kw) -> Harness:
    """A scripted station on `world` (a World or a hull) that stands by for `until` and,
    woken, stands by for the same again; `until` a list is its stand-bys in order, the last
    kept. Sampled on notable and urgent lines, and at no glass unless `every` says one."""
    said = [until] if isinstance(until, str) else list(until)
    script = [reply("", call("stand_by", until=u)) for u in said]
    fake = Fake(script[:-1], when_done=script[-1]) if len(script) > 1 else Fake(script, loop=True)
    st = make(SamplingPolicy.in_lockstep(every, "notable", "urgent"), world=world, **kw)
    h = Harness(world, st, fake, save=lambda _w, _why: None)
    h.model_name, h.door = "the fake", "runner"
    h.start()
    return h


def wakes(h: Harness, since: int = 0) -> list[tuple[int, str]]:
    """Each time the station was woken from a stand-by, from its ship's own log: the tick
    and the reason as the log's line has it (`agent.resumed`)."""
    return [
        (e.tick, str(e.data["reason"]))
        for e in h.world.log
        if e.kind == "agent.resumed" and e.actor == h.actor and e.tick >= since
    ]


def answers(h: Harness) -> list[str]:
    """The game's answers to the station's stand-bys that were taken, in order, as the
    harness keeps them for the doors (`Harness.stood_results`)."""
    return [str(results[-1].get("result")) for _, results in h.stood_results]


def notices(h: Harness) -> list[str]:
    out: list[str] = []
    for t in h.turns:
        if t.role == DATA and "tool_results" not in t.content:
            out.extend(str(n) for n in t.content.get("notices") or ())
    return out


def the_frigate(where=(49.5, -5.5)):
    from tests.test_brains import world_at

    return world_at(*where)


def an_action_in_sight(
    until: str, third_at_m: float = 4 * units.CABLE, run: bool = True, state: str = "idle"
):
    """The player's cutter firing on a French cutter two and a half cables off her beam,
    and a third cutter, British and crewed, `third_at_m` off the other beam with a scripted
    captain standing by for `until`. Returns the world, the third ship's hull, her
    captain's harness and the tick the fire was ordered at."""
    from freesail.api.session import make_world
    from tests.test_known_truths import (
        CUTTER,
        SEED,
        _a_cutter_crewed,
        _action_scenario,
        _guns_ready,
    )

    w = make_world(SEED, CUTTER, _action_scenario())
    _guns_ready(w)
    heading = float(w.ship.heading)
    v, enemy = _a_cutter_crewed(w, math.degrees(heading) + 90.0, 450.0)
    enemy.ship.dyn.heading = heading
    _, third = _a_cutter_crewed(w, math.degrees(heading) - 90.0, third_at_m, nation="britain")
    third.captain.state = state
    w.submit("hold your fire")
    w.run(65)
    w.submit("engage her to starboard")
    w.run(1)
    h = seat(third, until)
    t0 = int(w.clock.tick)
    w.submit("fire as they bear")
    if run:
        w.run(1500)  # the quarter of an hour, and on until the firing has ceased
    return w, third, h, t0


def _tired(world: Any, hours: float = 16.0) -> None:
    """Her captain sixteen hours on his feet, so that he may turn in (a man rested within
    the hour is refused his cot)."""
    n = world.needs.take_in_hand(world.people.captain)
    n.awake_h, n.at = hours, int(world.clock.tick)


def firing_lines(hull: Any, since: int = 0) -> list[Any]:
    return [e for e in hull.log if e.kind.startswith("lookout.firing") and e.tick >= since]


# ---------------------------------------------------------------------------
# Scene 1: the frigate that saw no gun (the owner's note 21 of 10 December)
# ---------------------------------------------------------------------------

SIX_NAMED_THINGS = (
    "eight bells, or a sail sighted, or a signal read, or hailed, or a wind shift, or the "
    "boat alongside"
)


@pytest.fixture(scope="module")
def the_long_action():
    return an_action_in_sight(SIX_NAMED_THINGS)


def test_scene_1_a_captain_who_named_no_fight_is_woken_at_the_first_fire_and_told(
    the_long_action,
):
    """A captain stands by for six named things, none of them a fight between others; a
    ship opens on another four cables off. She is woken at the first fire and told what
    her people see; a quarter of an hour on she has been woken again only at a change or
    the bound; and her log holds the action."""
    w, third, h, t0 = the_long_action
    lines = firing_lines(third, t0)
    assert lines, "nothing of the fight is in the third ship's log"
    opening = lines[0]
    assert opening.severity is Severity.NOTABLE and opening.data["phase"] == "opens"
    assert opening.tick - t0 <= 10, "the opening is said when the first gun fires"
    assert "has opened fire on" in opening.text and opening.data["firer"]
    # no id of the game's in the line or its data: the ships as her lookout names them
    assert "sail:" not in opening.text and not any(
        isinstance(x, str) and ("sail:" in x or x.startswith("v")) and " " not in x
        for x in opening.data.values()
    )
    woke = wakes(h, t0)
    assert woke and woke[0][0] - opening.tick <= 1
    assert woke[0][1] == f"a notable event: {opening.text}"
    # nothing she named came; every later wake is the firing's, at a change or the bound
    changes = {e.tick for e in lines if e.data["phase"] != "goes on"}
    last = woke[0][0]
    for tick, reason in woke[1:]:
        if "has struck her colours" in reason:
            continue  # the strike, urgent: a change of its own
        assert "fire" in reason or "firing" in reason, reason
        at_a_change = any(0 <= tick - c <= 1 for c in changes)
        assert at_a_change or tick - last >= floor.SPANS[0], (tick, last, reason)
        last = tick
    assert len(woke) <= 5, woke
    # her log holds the action: a line a minute while it went on
    going = [e for e in lines if e.data["phase"] == "goes on"]
    assert len(going) >= 5 and all(e.severity is Severity.ROUTINE for e in going)
    # and the shooter's and the target's own lines are not doubled on their logs
    assert not firing_lines(w, t0)


def test_scene_1_the_firing_is_also_an_event_a_station_can_name():
    """What a station names always wakes it: the firing in sight named, every line of it."""
    w, third, h, t0 = an_action_in_sight("the firing in sight", run=False)
    w.run(200)
    lines = firing_lines(third, t0)
    assert len(lines) >= 3
    woke = wakes(h, t0)
    assert len(woke) == len(lines)
    assert all(reason == "the firing in sight" for _, reason in woke)


# ---------------------------------------------------------------------------
# Scene 8: the long action, said nothing; every round asked; a span of its own
# ---------------------------------------------------------------------------


def test_scene_8_said_nothing_she_is_woken_at_the_opening_each_change_and_the_bound(
    the_long_action,
):
    w, third, h, t0 = the_long_action
    lines = firing_lines(third, t0)
    woke = [(t, r) for t, r in wakes(h, t0) if "struck her colours" not in r]
    going = [e.tick for e in lines if e.data["phase"] == "goes on"]
    bound = [t for t, r in woke if r.startswith("a thing that goes on, the firing in sight")]
    # the first uninvited repeat five minutes after the opening's wake, and no sooner
    assert bound and bound[0] - woke[0][0] >= floor.SPANS[0]
    assert bound[0] - woke[0][0] < floor.SPANS[0] + 120
    # between the wakes the lines were gathered: far more lines than wakes
    assert len(going) > 2 * len(bound)
    # and the next wake carries the count of what was gathered
    carried = [n for n in notices(h) if n.startswith("Not woken for, and gathered")]
    assert carried and "the firing in sight" in carried[0]
    # and at a change: the firing ceasing wakes her at its own line
    ceased = [e for e in lines if e.data["phase"] == "ceased"]
    assert ceased and ceased[0].severity is Severity.NOTABLE
    assert any(t - ceased[0].tick in (0, 1) and "ceased" in r for t, r in woke), woke


def test_scene_8_having_asked_for_every_round_she_is_woken_at_every_line_of_it():
    w, third, h, t0 = an_action_in_sight("eight bells; keep me told at every line", run=False)
    w.run(420)
    lines = firing_lines(third, t0)
    woke = wakes(h, t0)
    assert len(lines) >= 6 and len(woke) == len(lines)
    assert "at every line of it, as you asked" in answers(h)[0]


def test_scene_8_having_asked_for_a_span_of_her_own_she_is_woken_at_that_span():
    w, third, h, t0 = an_action_in_sight("eight bells; keep me told every 2 minutes", run=False)
    w.run(500)
    going = [t for t, r in wakes(h, t0) if r.startswith("a thing that goes on")]
    assert len(going) >= 3
    first = wakes(h, t0)[0][0]
    gaps = [b - a for a, b in zip([first, *going], going, strict=False)]
    assert all(120 <= g < 180 for g in gaps), gaps
    assert "every 2 minutes as you asked" in answers(h)[0]


# ---------------------------------------------------------------------------
# Scene 2: the schooner off the Lizard (the owner's note 44)
# ---------------------------------------------------------------------------


def test_scene_2_the_land_close_aboard_wakes_the_officer_whatever_he_stood_by_for():
    """The officer of the watch, with the deck, stands by "until eight bells, or the change
    of the watch, or a light seen, or an urgent event". By night the land, lost in the murk
    since her landfall, is seen again nine cables off: the lookout's line is notable (it was
    routine, being no landfall), and it wakes him. A watcher without the deck, standing by
    for a bell, is woken by the same line: the floor's."""
    from tests.test_lookout import off_the_shore, point_ship_world

    w = point_ship_world(off_the_shore(0.9 * A_MILE), start=datetime(1805, 6, 19, 23, 40))
    h = seat(
        w,
        "eight bells, or the change of the watch, or a light seen, or an urgent event",
        make=officer,
    )
    h.give_deck()
    watch = seat(w, "eight bells", make=watcher)
    w.run(2)
    assert h.agent.standing_by and h.agent.has_deck and watch.agent.standing_by
    # the land lost to sight since the landfall (a feature unseen half an hour is hailed
    # again when it is found, `LOOKOUT_REPEAT_MIN`): the lookout's next look finds it
    w.lookout._announced.clear()
    t0 = int(w.clock.tick)
    w.run(60)
    hails = [
        e
        for e in w.log
        if e.kind == "lookout.sighting" and e.tick >= t0 and "close aboard" in e.text
    ]
    assert hails, [e.text for e in w.log if e.kind == "lookout.sighting"]
    assert hails[0].severity is Severity.NOTABLE and not hails[0].data["landfall"]
    assert wakes(h, t0), "the officer slept through the land close aboard"
    assert wakes(h, t0)[0][0] - hails[0].tick <= 1
    woke = wakes(watch, t0)
    assert woke and "close aboard" in woke[0][1] and woke[0][1].startswith("a notable event: ")


def test_scene_2_land_seen_beyond_the_close_aboard_mile_is_hailed_at_its_old_weight():
    from tests.test_lookout import off_the_shore, point_ship_world

    w = point_ship_world(off_the_shore(2.0 * A_MILE))
    shore = [e for e in w.log if e.kind == "lookout.sighting" and "The land about" in e.text]
    assert shore and "close aboard" not in shore[0].text
    # the landfall's own rule stands: notable as the first land, not for its distance
    assert shore[0].data["landfall"] or shore[0].severity is Severity.ROUTINE


# ---------------------------------------------------------------------------
# Scene 3: the visitor on the quarterdeck (the owner's note 42)
# ---------------------------------------------------------------------------


def test_scene_3_a_visitors_word_to_the_seated_captain_wakes_him_and_says_who_spoke():
    from freesail.world import movement
    from tests.test_knowledge import _with_the_brig_x

    w, b, hull = _with_the_brig_x()
    h = seat(hull, "the boat alongside, or hailed, or a report, or a glass")
    w.run(2)
    assert h.agent.standing_by
    bowen = w.people.captain
    movement.put_aboard(w, bowen, hull, place="quarterdeck")
    t0 = int(w.clock.tick)
    e = w.submit("say to the captain: good morning to you, are you the captain, sir?")
    assert e.kind == "person.spoke", e.text
    w.run(2)
    woke = wakes(h, t0)
    assert woke and woke[0][0] - t0 <= 2, "the captain's stand-by swallowed the word"
    assert woke[0][1] == f"a word from {bowen.name}, a visitor"
    sample = [t.content for t in h.turns if t.role == DATA and t.content.get("word")][-1]
    assert bowen.name in sample["word"] and "a visitor" in sample["word"]
    assert "to you: good morning to you" in sample["word"]


# ---------------------------------------------------------------------------
# Scene 4: the captain who turned in, at far detail (the owner's note 45)
# ---------------------------------------------------------------------------


def _a_far_captain_turned_in():
    from tests.test_crews import _held_far_cutter, hove_to_world

    w = hove_to_world()
    v, crew = _held_far_cutter(w, "49 40 N 5 40 W")
    _tired(crew)
    h = seat(crew, ["asleep below until called", "eight bells"])
    w.run(2)
    assert crew.shape == "far" and h.agent.standing_by
    assert h.agent.stand_by.words == "asleep below until called"
    return w, crew, h


def test_scene_4_a_captain_at_far_detail_who_turns_in_wakes_rested():
    w, crew, h = _a_far_captain_turned_in()
    t0 = int(w.clock.tick)
    for _ in range(12):
        w.run(3600)
        if wakes(h, t0):
            break
    woke = wakes(h, t0)
    assert woke, "he slept twelve hours and was never sampled"
    assert woke[0][1] == "you woke, rested"
    assert crew.shape == "far", "she was at far detail throughout"


def test_scene_4_and_a_call_wakes_him_before():
    from freesail.world import reports

    w, crew, h = _a_far_captain_turned_in()
    w.run(600)
    t0 = int(w.clock.tick)
    assert not wakes(h, t0)
    assert reports.send_for_the_captain(crew, "a strange sail closing", "lookout.closing")
    w.run(2)
    woke = wakes(h, t0)
    assert woke and woke[0][1].startswith("sent for: ")


# ---------------------------------------------------------------------------
# Scene 5: the officer sent for (the owner's note 19)
# ---------------------------------------------------------------------------


def test_scene_5_an_officer_sent_for_is_woken_at_once_and_told_when_he_has_come():
    w = the_frigate()
    h = seat(w, "a sail sighted, or a wind shift", make=officer)
    w.submit("go below")  # the captain to his cabin, where he sends for him
    w.run(120)
    assert h.agent.standing_by
    t0 = int(w.clock.tick)
    e = w.submit("send for the first lieutenant")
    assert e.kind == "person.sent_for" and e.data.get("due_tick"), e.text
    w.run(1)
    woke = wakes(h, t0)
    assert woke and woke[0][0] - t0 <= 1
    assert woke[0][1].startswith("you are sent for: ")
    w.run(600)
    came = [e for e in w.log if e.kind == "person.came" and e.tick >= t0]
    assert came, "he never came"
    woke = wakes(h, t0)
    assert len(woke) >= 2 and woke[1][0] - came[0].tick <= 1
    assert woke[1][1].startswith("you have come where you were sent for: ")


# ---------------------------------------------------------------------------
# Scene 6: the hoist
# ---------------------------------------------------------------------------


def _a_frigate_in_sight(nation: str):
    from tests.test_brains import put

    w = the_frigate()
    other = put(
        w,
        "frigate",
        nation,
        "49 29 N 5 31 W",
        "bound for Brest",
        name="Medea",
        intent="bound for Brest",
    )
    w.run(120)
    return w, other


def test_scene_6_a_signal_read_wakes_a_station_that_did_not_name_it():
    from freesail.world import signals as S

    w, other = _a_frigate_in_sight("britain")
    h = seat(w, "eight bells, or a wind shift")
    w.run(2)
    t0 = int(w.clock.tick)
    kind, text, _ = S.far_order_words(w, other, "make the signal: enemy in sight")
    assert kind == "signal.made", text
    w.run(300)
    read = [e for e in w.log if e.kind == "signal.read" and e.tick >= t0]
    assert read and read[0].severity is Severity.NOTABLE
    woke = [r for _, r in wakes(h, t0)]
    assert any(r == f"a notable event: {read[0].text}" for r in woke), woke


def test_scene_6_a_signal_seen_and_not_read_wakes_it_too_and_says_it_could_not_be_read():
    from freesail.world import signals as S

    w, other = _a_frigate_in_sight("spain")
    h = seat(w, "eight bells, or a wind shift")
    w.run(2)
    t0 = int(w.clock.tick)
    kind, text, _ = S.far_order_words(w, other, "make the signal: general chase")
    assert kind == "signal.made", text
    w.run(300)
    seen = [e for e in w.log if e.kind == "signal.seen" and e.tick >= t0]
    assert seen and seen[0].severity is Severity.NOTABLE
    assert "a signal we cannot read: not of our book" in seen[0].text
    assert not [e for e in w.log if e.kind == "signal.read" and e.tick >= t0]
    woke = [r for _, r in wakes(h, t0)]
    assert any(r == f"a notable event: {seen[0].text}" for r in woke), woke


# ---------------------------------------------------------------------------
# Scene 9: the floor lowered
# ---------------------------------------------------------------------------


def _a_notable_line(w: Any, text: str = "The sky clouds over from the westward.") -> None:
    w.record(Severity.NOTABLE, "weather.sky", text)


def test_scene_9_the_floor_lowered_with_the_warning_for_one_stand_by_only():
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, ["eight bells; not to be called for less", "eight bells"], make=watcher)
    w.run(2)
    said = answers(h)[0]
    assert said.startswith(
        "Standing by until eight bells; not to be called for less; you will be sampled then."
    )
    assert floor.LOWERED_WARNING in said
    assert "Keep the floor on unless you are absolutely sure nothing is happening" in said
    assert h.agent.stand_by.lowered
    # a notable line does not wake it
    t0 = int(w.clock.tick)
    _a_notable_line(w)
    w.run(5)
    assert not wakes(h, t0) and h.agent.standing_by
    # a word to it does
    w.submit("tell the watcher keep a good lookout to leeward")
    w.run(2)
    woke = wakes(h, t0)
    assert len(woke) == 1 and woke[0][1].startswith("a word from")
    # its next stand-by stands on the floor again: nothing lowered is remembered
    assert h.agent.standing_by and not h.agent.stand_by.lowered
    assert "the floor" in answers(h)[1] and floor.LOWERED_WARNING not in answers(h)[1]
    t1 = int(w.clock.tick)
    _a_notable_line(w, "The sky clears to the northward.")
    w.run(2)
    woke = wakes(h, t1)
    assert woke and woke[0][1] == "a notable event: The sky clears to the northward."


def test_scene_9_an_urgent_line_wakes_it_through_the_floor_lowered():
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "eight bells; not to be called for less", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    _a_notable_line(w)
    w.run(2)
    assert not wakes(h, t0)
    w.record(Severity.URGENT, "ship.aback", "Taken aback! The sails are flat against the masts.")
    w.run(2)
    woke = wakes(h, t0)
    assert woke and woke[0][1].startswith("an urgent event: Taken aback")


def test_scene_9_a_clause_that_cannot_be_read_is_refused_with_the_forms_that_can():
    from tests.test_agents import frigate_world, stationed

    w = frigate_world()
    h, _, _ = stationed(w, ["Aye."])
    said = h.stand_by("eight bells; and leave me be")
    assert said.startswith("'and leave me be' is not a clause a stand-by reads.")
    for form in floor.CLAUSE_FORMS:
        assert form in said
    assert not h.agent.standing_by
    said = h.stand_by("eight bells; keep me told every 5 seconds")
    assert "gives no span a stand-by can keep" in said and not h.agent.standing_by


# ---------------------------------------------------------------------------
# Scene 10: the director is not woken by the floor
# ---------------------------------------------------------------------------


def test_scene_9_clauses_that_would_make_the_answer_untrue_are_refused():
    """Two of the lead's reader's: the floor lowered and a thing told oftener ask opposite
    things, and a station that names 'a notable event' is woken by every one whatever it
    lowers; each is refused in words, and nothing is changed."""
    from tests.test_agents import frigate_world, stationed

    w = frigate_world()
    h, _, _ = stationed(w, ["Aye."])
    for until, said in (
        (
            "eight bells; not to be called for less; keep me told at every line",
            "'not to be called for less' and 'keep me told at every line' ask opposite things",
        ),
        (
            "eight bells; keep me told every 2 minutes; not to be called for less",
            "'not to be called for less' and 'keep me told every ...' ask opposite things",
        ),
        (
            "a notable event; not to be called for less",
            "'a notable event' and 'not to be called for less' cannot both be asked",
        ),
        (
            "eight bells, or a notable event; not to be called for less",
            "'a notable event' and 'not to be called for less' cannot both be asked",
        ),
    ):
        refused = h.stand_by(until)
        assert refused.startswith(said), refused
        assert refused.endswith("Nothing was changed: you are not standing by.")
        assert not h.agent.standing_by
    assert h.stand_by("a notable event").startswith("Standing by until a notable event")


def test_scene_10_the_director_is_not_woken_by_the_floor():
    from tests.test_director import directed, seat_director

    w = directed()
    h = seat_director(w, [reply("", call("stand_by", until="a watch"))])
    w.run(2)
    assert h.agent.standing_by
    t0 = int(w.clock.tick)
    _a_notable_line(w)
    w.run(60)
    assert h.agent.standing_by and not wakes(h, t0)
    # its stand-by's answer says nothing of a floor, and it takes no clause
    assert "the floor" not in answers(h)[0]
    assert h.stand_by("a watch; not to be called for less").startswith(
        "The director's stand-by takes no clause"
    )


# ---------------------------------------------------------------------------
# Scene 11: the sleeper below
# ---------------------------------------------------------------------------


def _firing_seen(w: Any, close: bool = False) -> Any:
    """The lookout's line for guns fired by two other ships, as `world.firing` writes it:
    beyond the close-aboard mile, or inside it."""
    from freesail.world import firing

    return w.record(
        Severity.NOTABLE,
        firing.FIRING_CLOSE if close else firing.FIRING,
        "The sail on the larboard bow has opened fire on the sail right ahead.",
        data={
            "phase": "opens",
            "firer": "The sail on the larboard bow",
            "target": "The sail right ahead",
            "bearing": "SE",
        },
    )


def _captain_asleep_and_lieutenant_with_the_deck():
    w = the_frigate()
    lieutenant = seat(w, "eight bells", make=officer)
    lieutenant.give_deck()
    _tired(w)
    cap = seat(w, ["asleep below until called", "eight bells"])
    w.run(2)
    assert cap.agent.standing_by and cap.agent.stand_by.words == "asleep below until called"
    assert lieutenant.agent.standing_by and lieutenant.agent.has_deck
    return w, cap, lieutenant


def test_scene_11_the_sleeper_is_not_woken_by_the_hoist_or_the_distant_guns():
    w, cap, lieutenant = _captain_asleep_and_lieutenant_with_the_deck()
    said = answers(cap)[0]
    assert "Not waking you: the floor's notable events" in said
    assert "whoever has the deck is woken by them and may call you" in said
    t0 = int(w.clock.tick)
    _firing_seen(w)
    w.run(2)
    assert not wakes(cap, t0), "the sleeper was woken by guns beyond the mile"
    woke = wakes(lieutenant, t0)
    assert woke and woke[0][1].startswith("a notable event: The sail on the larboard bow")
    t1 = int(w.clock.tick)
    w.record(
        Severity.NOTABLE,
        "signal.read",
        "The frigate's signal is No. 16, engage the enemy more closely.",
        data={"id": "x", "hoist": {"book": "day", "numbers": [16]}, "read": True},
    )
    w.run(2)
    assert not wakes(cap, t0)
    assert any("signal is No. 16" in r for _, r in wakes(lieutenant, t1))


def test_scene_11_and_the_lieutenant_may_call_him():
    from freesail.agents import tools

    w, cap, lieutenant = _captain_asleep_and_lieutenant_with_the_deck()
    t0 = int(w.clock.tick)
    said = tools.call(
        w, lieutenant.station.name, "submit_order", {"text": "call the captain: guns to the SE"}
    )
    assert "call" in str(said).lower() or "sends for" in str(said).lower(), said
    w.run(2)
    woke = wakes(cap, t0)
    assert woke and woke[0][1].startswith("sent for: ")


def test_scene_11_firing_inside_the_close_aboard_mile_wakes_the_sleeper_of_itself():
    w, cap, lieutenant = _captain_asleep_and_lieutenant_with_the_deck()
    t0 = int(w.clock.tick)
    _firing_seen(w, close=True)
    w.run(2)
    woke = wakes(cap, t0)
    # asleep in his cabin he has the sound of it, not what only the deck could see (the
    # lead's reader's S3); the lieutenant on deck has the lookout's whole sentence
    assert woke and woke[0][1] == "woken: Guns, close aboard."
    told = [
        line.get("text")
        for t in cap.turns
        if t.role == DATA and "tool_results" not in t.content
        for line in t.content.get("log") or ()
    ]
    assert "Guns, close aboard." in told and not any("has opened fire" in str(x) for x in told)
    seen = wakes(lieutenant, t0)
    assert seen and seen[0][1].startswith(
        "a notable event: The sail on the larboard bow has opened fire on the sail right ahead."
    )


def test_scene_11_all_hands_called_again_in_the_same_words_wakes_the_sleeper_each_time():
    """The lead's reader's first must: a sleeper's own kinds are not things that go on. All
    hands called three times in the same words, a hundred seconds apart, wakes the master
    asleep below three times (it did on the trunk; the floor's gathering had made it once);
    so do a gun and the drum written twice each in the same words."""
    from freesail.agents.agent import master

    w = the_frigate()
    n = w.needs.take_in_hand(w.people.find("the master"))
    n.awake_h, n.at = 16.0, int(w.clock.tick)  # tired enough to be let turn in each time
    h = seat(w, "asleep below until called", make=master)
    w.run(2)
    assert h.agent.standing_by and h.agent.stand_by.words == "asleep below until called"
    t0 = int(w.clock.tick)
    for _ in range(3):
        w.submit("call all hands")
        w.run(50)
        w.submit("pipe down")
        w.run(50)
    called = [e.text for e in w.log if e.kind == "crew.all_hands" and e.tick >= t0]
    assert len(called) == 3 and len(set(called)) == 1, called  # the same words each time
    woke = [r for _, r in wakes(h, t0) if r.startswith("woken: All hands!")]
    assert len(woke) == 3, wakes(h, t0)
    t1 = int(w.clock.tick)
    for kind, text in (("guns.salute", "A gun fired in salute."), ("quarters.beat", "The drum.")):
        for _ in range(2):
            w.record(Severity.NOTABLE, kind, text)
            w.run(120)
    woke = [r for _, r in wakes(h, t1) if r.startswith("woken: ")]
    assert woke == ["woken: A gun fired in salute."] * 2 + ["woken: The drum."] * 2, woke


def test_the_close_aboard_mile_of_the_firing_is_the_lookouts_own():
    """A real opening four cables off is the close kind; a mile and a half off, the plain."""
    from freesail.world import firing

    w, third, h, t0 = an_action_in_sight("eight bells", run=False)
    w.run(30)
    assert firing_lines(third, t0)[0].kind == firing.FIRING_CLOSE
    w, third, h, t0 = an_action_in_sight("eight bells", third_at_m=1.5 * A_MILE, run=False)
    w.run(30)
    assert firing_lines(third, t0)[0].kind == firing.FIRING


# ---------------------------------------------------------------------------
# Scene 13: the ship aground and kedged off
# ---------------------------------------------------------------------------


def _touch(w: Any, where: str = "forward", rising: bool = True, speed_kn: float = 0.0) -> Any:
    """The ground's own line for a touch (`world.ground`), with its data."""
    from freesail.world.chart import Grounding

    touched = Grounding(2.7, 3.4, where, "sand")
    tide = "the tide rising" if rising else "the tide falling"
    way = "no way" if speed_kn < 0.5 else f"{speed_kn:g} knots"
    return w.record(
        Severity.URGENT,
        "ship.aground",
        f"{touched.words.rstrip('.')}; she struck at {way}, heeling 1 degrees, {tide}.",
        data=touched.to_dict()
        | {"tick": int(w.clock.tick), "speed_kn": speed_kn, "rising": rising, "rock": False},
    )


def test_scene_13_aground_and_kedged_off_she_wakes_at_the_first_touch_and_each_change():
    """One grounding woke every station 72 times, at each touch, many "at no way", while
    she was being kedged off. The first touch wakes; the same thing touching again is
    gathered and wakes at a change (the tide turns, she strikes harder) or at the bound;
    the count is carried by the next wake."""
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "eight bells, or the pumps suck", make=officer)
    h.give_deck()
    w.run(2)
    t0 = int(w.clock.tick)
    wheres = ("forward", "aft", "amidships")
    touches: list[int] = []
    for i in range(40):  # a touch every two minutes for an hour and twenty minutes
        _touch(w, wheres[i % 3], rising=i < 30)
        touches.append(int(w.clock.tick))
        w.run(120)
    woke = [(t - t0, r) for t, r in wakes(h, t0) if "taken the ground" in r]
    assert woke[0][0] <= 1 and woke[0][1].startswith("an urgent event: She has taken the ground")
    turn = touches[30] - t0  # the tide turned at this touch: a change
    at = [t for t, _ in woke]
    assert any(abs(t - turn) <= 1 for t in at), (turn, at)
    # not at each touch: the bound's doubling (5, 10, 20 minutes, then a glass) and the turn
    assert len(woke) <= 8, woke
    before = [t for t in at if t < turn]
    gaps = [b - a for a, b in zip(before, before[1:], strict=False)]
    assert gaps[:3] == sorted(gaps[:3]) and gaps[0] >= floor.SPANS[0], gaps
    assert all(g >= s for g, s in zip(gaps, floor.SPANS, strict=False)), gaps
    carried = [n for n in notices(h) if "the ship touching the ground" in n]
    assert carried and carried[0].startswith("Not woken for, and gathered while you stood by: ")
    # a harder strike is a change too
    t1 = int(w.clock.tick)
    _touch(w, "forward", rising=False, speed_kn=3.0)
    w.run(2)
    assert any("she struck at 3 knots" in r for _, r in wakes(h, t1))


def test_scene_13_another_urgent_line_is_never_gathered():
    """Only the kinds the table names are gathered: every other urgent line wakes each time."""
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "eight bells", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    for _ in range(3):
        w.record(Severity.URGENT, "ship.aback", "Taken aback!")
        w.run(30)
    assert len(wakes(h, t0)) == 3


# ---------------------------------------------------------------------------
# The stand-by says truly what will end it, and the wake what ended it (item 5)
# ---------------------------------------------------------------------------


def test_the_wake_names_the_one_condition_that_came_and_not_the_whole_list():
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "2 minutes, or a wind shift, or the captain called", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    w.run(130)
    woke = wakes(h, t0)
    assert woke and woke[0][1] == (
        "2 minutes have passed (one of: 2 minutes have passed, or a wind shift, or the "
        "captain called)"
    )


def test_the_stand_bys_answer_names_the_floor_and_what_will_not_wake_it():
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "a sail sighted", make=watcher)
    w.run(2)
    said = answers(h)[0]
    assert said.startswith("Standing by until a sail sighted; you will be sampled then.")
    assert "a notable event that reaches you where you are (the floor)" in said
    assert "an urgent event, a word or a question to you, a call" in said
    assert "and eight bells if nothing has come" in said
    assert "after 5, 10 and 20 minutes, then every 30" in said
    assert "Not waking you: routine lines, and words out of your hearing." in said
    assert len(said) < 520, "short"
    # and whole, for a watcher without the deck (the changed tests that held the old answer
    # whole now hold its first words; the whole is held here)
    assert said == (
        "Standing by until a sail sighted; you will be sampled then. Also ending it, whatever "
        "you named: a notable event that reaches you where you are (the floor), an urgent "
        "event, a word or a question to you, a call; and eight bells if nothing has come. A "
        "thing that goes on wakes you at its first line, at each change, and after 5, 10 and "
        "20 minutes, then every 30. Not waking you: routine lines, and words out of your "
        "hearing."
    )


def test_every_event_wait_has_a_bound_with_the_deck_or_without():
    """An officer off watch (ashore, in the owner's save) stood by for events with no bound
    and was left 4 h 12 min, through the noon's eight bells: the wait ends at eight bells."""
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "a message, or a letter", make=officer)
    w.run(2)
    assert not h.agent.has_deck and h.agent.stand_by.bound == "eight bells"
    t0 = int(w.clock.tick)
    for _ in range(5):
        w.run(3600)
        if wakes(h, t0):
            break
    woke = wakes(h, t0)
    assert woke and woke[0][1] == "eight bells, and a message, or a letter has not come"


def test_a_wait_for_a_report_is_refused_to_the_station_that_would_make_it():
    """A model officer of the watch stood by for "a report" in 32 of 36 stand-bys: the
    rules' officer writes none while the station is held."""
    w = the_frigate()
    h = seat(w, "a glass", make=officer)
    said = h.stand_by("the change of the watch, or a wind shift, or a report")
    assert said.startswith("No report will come to the officer of the watch")
    assert "'call the captain'" in said and "a sail sighted" in said
    assert "Nothing was changed" in said
    # with nobody at the officer's station the captain's wait for a report can come
    w2 = the_frigate()
    cap = seat(w2, "a glass")
    assert cap.stand_by("a report, or a glass").startswith("Standing by until a report")


def test_a_wait_for_the_boats_report_is_refused_with_all_her_company_aboard():
    w = the_frigate()
    h = seat(w, "a glass")
    said = h.stand_by("the boat's report, or a message")
    assert said.startswith("The boat's report will not come to the captain as she is")
    assert "'the boat alongside'" in said


def test_a_station_told_a_thing_while_awake_is_not_woken_by_its_repeat():
    """The first touch came while its turn was open: the next, a minute after it stood by,
    is a repeat of a thing it was told, and is gathered."""
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "eight bells", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    _touch(w)
    w.run(2)  # woken, told, standing by again
    assert len(wakes(h, t0)) == 1 and h.agent.standing_by
    _touch(w, "aft")
    w.run(30)
    assert len(wakes(h, t0)) == 1


# ---------------------------------------------------------------------------
# What the independent reader found, each mended and kept
# ---------------------------------------------------------------------------


def _late(world: Any, make=watcher) -> Harness:
    """A station whose replies come late, as every door's do: the test hands them in."""
    from freesail.agents.remote import RemoteModel

    st = make(SamplingPolicy.on_events(), world=world)
    h = Harness(world, st, RemoteModel(), save=lambda _w, _why: None)
    h.model_name, h.door = "a made-up model", "api"
    h.start()
    return h


def test_a_notable_line_that_falls_while_the_model_is_answering_wakes_its_stand_by():
    """Every door answers late. A notable line that fell after the model was shown its turn
    and before its reply came was folded into a turn it had already answered: its stand-by
    is ended at once by it, said so. A line the reply's own order writes is not looked at."""
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = _late(w)
    assert h.open_sample is not None
    w.run(5)
    _a_notable_line(w)  # while the model is still answering
    w.run(5)
    h.deliver(reply("", call("stand_by", until="eight bells")))
    t0 = int(w.clock.tick)
    w.run(2)
    woke = wakes(h, t0)
    assert woke and woke[0][1].startswith(
        "a notable event: The sky clouds over from the westward."
    ), woke
    assert "while your call was on its way" in woke[0][1]
    # answered again with the line read, it stands by and is left in peace
    h.deliver(reply("", call("stand_by", until="eight bells")))
    w.run(30)
    assert h.agent.standing_by and len(wakes(h, t0)) == 1


@pytest.mark.parametrize(
    "until",
    ["eight bells", "eight bells; not to be called for less", "asleep below until called"],
    ids=["plain", "lowered", "turned_in"],
)
def test_a_call_that_comes_while_the_reply_is_on_its_way_wakes_whatever_was_lowered(until):
    """The lead's reader's second must. The captain below, his sample open; the officer of
    the watch sends for him; then the reply that stands by is handed in. A call is among
    what can never be lowered, and the lowered answer says so: the stand-by ends at once
    by it, plain, lowered or turned in."""
    from freesail.world import reports
    from tests.test_agents import frigate_world

    w = frigate_world()
    _tired(w)
    w.submit("go below")
    w.run(60)
    h = _late(w, make=captain)
    assert h.open_sample is not None
    w.run(5)
    assert reports.send_for_the_captain(w, "a strange sail closing", "lookout.closing")
    w.run(5)
    h.deliver(reply("", call("stand_by", until=until)))
    t0 = int(w.clock.tick)
    w.run(2)
    woke = wakes(h, t0)
    assert woke and woke[0][1].startswith("sent for: "), (woke, answers(h))
    assert "while your call was on its way" in woke[0][1]
    assert h.open_sample is not None and not h.agent.standing_by


def test_a_sleepers_own_kinds_are_looked_back_for_while_the_reply_is_on_its_way():
    """With it: all hands piped while the reply that turns in was on its way wakes the one
    turning in at once; a notable line of the deck's in the same moments does not."""
    from tests.test_agents import frigate_world

    for line, wakes_him in ((("crew.all_hands", "All hands!"), True), (None, False)):
        w = frigate_world()
        _tired(w)
        w.submit("go below")
        w.run(60)
        h = _late(w, make=captain)
        w.run(5)
        if line is None:
            _a_notable_line(w)
        else:
            w.record(Severity.NOTABLE, *line)
        w.run(5)
        h.deliver(reply("", call("stand_by", until="asleep below until called")))
        t0 = int(w.clock.tick)
        w.run(2)
        woke = wakes(h, t0)
        if wakes_him:
            assert woke and woke[0][1].startswith("woken: All hands!"), woke
            assert "while your call was on its way" in woke[0][1]
        else:
            assert not woke and h.agent.standing_by, woke


def test_an_officer_sent_for_while_the_reply_is_on_its_way_is_woken_at_the_sending():
    """The reader's S1 (item 4 (a)): sent for while the reply was on its way, the officer's
    stand-by ends at the sending, not a minute later at the coming; and again at the coming."""
    from tests.test_agents import frigate_world

    w = frigate_world()
    w.submit("go below")
    w.run(120)
    h = _late(w, make=officer)
    assert h.open_sample is not None
    w.run(5)
    e = w.submit("send for the first lieutenant")
    assert e.kind == "person.sent_for" and e.data.get("due_tick"), e.text
    w.run(2)
    h.deliver(reply("", call("stand_by", until="a sail sighted; not to be called for less")))
    t0 = int(w.clock.tick)
    w.run(2)
    woke = wakes(h, t0)
    assert woke and woke[0][1].startswith("you are sent for: "), woke
    assert "while your call was on its way" in woke[0][1]
    h.deliver(reply("", call("stand_by", until="a sail sighted; not to be called for less")))
    w.run(600)
    assert any(r.startswith("you have come where you were sent for: ") for _, r in wakes(h, t0))


def test_she_floats_and_her_next_touch_is_a_first_again():
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "eight bells", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    for _ in range(2):
        _touch(w)
        w.run(60)
        w.record(Severity.NOTABLE, "ship.afloat", "She is off, and afloat again.")
        w.run(60)
    reasons = [r for _, r in wakes(h, t0)]
    assert len([r for r in reasons if "taken the ground" in r]) == 2, reasons
    assert len([r for r in reasons if "afloat again" in r]) == 2, reasons


def test_a_lowered_stand_by_does_not_spend_the_next_ones_first_wake():
    """Nothing lowered is remembered: after a stand-by left through an action, the next
    stand-by on the floor is woken by the action's next line, not at the end of a span the
    station never had."""
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, ["10 minutes; not to be called for less", "eight bells"], make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    _firing_seen(w)

    def a_minute_of_it(shots: int) -> None:
        w.run(60)
        w.record(
            Severity.ROUTINE,
            "lookout.firing",
            f"The sail on the larboard bow still fires on the sail right ahead: {shots} shot "
            "in the minute.",
            data={"phase": "goes on", "shots": shots},
        )

    for _ in range(9):  # nine minutes of it, slept through as asked
        a_minute_of_it(2)
    assert not wakes(h, t0)
    t1 = int(w.clock.tick)
    for _ in range(3):  # the ten minutes run out; it stands by again, on the floor
        a_minute_of_it(3)
    assert h.agent.standing_by and not h.agent.stand_by.lowered
    woke = [(t, r) for t, r in wakes(h, t1) if r.startswith("a thing that goes on")]
    assert woke and woke[0][1].startswith("a thing that goes on, the firing in sight"), wakes(h, t1)
    assert woke[0][0] - t1 <= 130, "by the action's next line, not a span later"


def test_a_change_sets_the_bound_back_to_five_minutes():
    """The doubling bound (five minutes, ten, twenty) is set back to five by a change: after
    the wakes at five and fifteen minutes of an action, another ship opening fire wakes the
    station at its line, and the next uninvited wake is five minutes after that, not twenty.
    (The lead's reader planted the loss of this and no test caught it.)"""
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "eight bells", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    _firing_seen(w)

    def minutes_of_it(n: int) -> None:
        for _ in range(n):
            w.run(60)
            w.record(
                Severity.ROUTINE,
                "lookout.firing",
                "The sail on the larboard bow still fires on the sail right ahead: 2 shot in "
                "the minute.",
                data={"phase": "goes on", "shots": 2},
            )

    minutes_of_it(17)
    going = [t - t0 for t, r in wakes(h, t0) if r.startswith("a thing that goes on")]
    assert len(going) == 2, wakes(h, t0)
    assert 300 <= going[0] < 420 and 600 <= going[1] - going[0] < 720, going
    t1 = int(w.clock.tick)
    w.record(
        Severity.NOTABLE,
        "lookout.firing",
        "The sail right ahead has opened fire on the sail on the larboard bow.",
        data={
            "phase": "opens",
            "firer": "The sail right ahead",
            "target": "The sail on the larboard bow",
            "bearing": "SE",
        },
    )
    w.run(2)
    changed = wakes(h, t1)
    assert len(changed) == 1 and changed[0][1].startswith("a notable event: The sail right ahead")
    minutes_of_it(8)
    after = [t - t1 for t, r in wakes(h, t1) if r.startswith("a thing that goes on")]
    assert len(after) == 1 and 300 <= after[0] < 420, (
        after,
        "twenty minutes had the change not set it back",
    )


def test_guns_beyond_sight_and_hearing_are_not_told_on_a_third_ships_log():
    """A crewed third ship twenty miles from the action, beyond her lookout's sight and
    beyond the hearing of guns by day, is told nothing of it, and her captain is not woken.
    (The lead's reader planted guns heard at any distance and no test of the floor's caught
    it.)"""
    from freesail.combat import far_action

    far = 20 * A_MILE
    assert far > far_action.GUNS_HEARD_NM * A_MILE
    w, third, h, t0 = an_action_in_sight(
        "eight bells", third_at_m=far, run=False, state="hove to for weather"
    )
    w.run(180)
    assert [e for e in w.log if e.kind == "action.fired" and e.tick >= t0], "nobody fired"
    assert not firing_lines(third, t0), [e.text for e in firing_lines(third, t0)]
    assert not wakes(h, t0)


def test_a_sail_taken_aback_is_a_thing_of_its_own_and_wakes_at_its_first_line():
    """The lead's ruling of 22 December: `sail.backed` is never the ship's handling. Two
    sails taken aback a second apart each wake a station standing by, in the midst of sail
    being set (the convoy's watch had them at 5524 and 5525); the same sail said aback again
    within the five minutes is the same thing, gathered and told at the bound."""
    from tests.test_agents import frigate_world

    assert "sail.backed" in floor.THINGS
    w = frigate_world()
    h = seat(w, "eight bells", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)

    def aback(sail: str, name: str) -> None:
        w.record(Severity.NOTABLE, "sail.backed", f"{name} taken aback.", subject=sail)

    w.record(Severity.NOTABLE, "sail.set", "Set the jib.", subject="jib")
    w.run(1)
    aback("fore_course", "Fore course")
    w.run(1)
    aback("fore_topsail", "Fore topsail")
    w.run(2)
    woke = [r for _, r in wakes(h, t0) if "taken aback" in r]
    assert woke == [
        "a notable event: Fore course taken aback.",
        "a notable event: Fore topsail taken aback.",
    ], wakes(h, t0)
    t1 = int(w.clock.tick)
    w.run(60)
    aback("fore_course", "Fore course")
    w.run(2)
    assert not wakes(h, t1), "the same sail said again within the span is the same thing"
    w.run(300)
    aback("fore_course", "Fore course")
    w.run(2)
    again = wakes(h, t1)
    assert len(again) == 1 and again[0][1].startswith(
        "a thing that goes on, a sail taken aback: Fore course taken aback."
    ), again


# ---------------------------------------------------------------------------
# A run of sail-handling gathered into one wake (the owner's word of 22 December 2026)
# ---------------------------------------------------------------------------


def _handled(w: Any, kind: str, text: str, actor: str = "sim", subject: str | None = None) -> Any:
    return w.record(Severity.NOTABLE, kind, text, actor=actor, subject=subject)


def _an_order(w: Any, what: str) -> Any:
    return _handled(
        w, "order.accepted", f"By the captain, beating: {what}.", actor="captain's rule 'beating'"
    )


def _a_standing_order(w: Any) -> Any:
    return _handled(
        w,
        "order.accepted",
        "By standing order 'trim to the course': trimming sails.",
        actor="standing order 'trim to the course'",
    )


THE_HANDLING = (
    ("sail.set", "Set the jib."),
    ("sail.set", "Set the fore topsail."),
    ("yard.braced", "Braced eight yards to the wind; 57° from square."),
    ("sail.reefed", "Reefed the fore topsail; now set, 1 reef."),
    ("sail.taken_in", "Took in the mainsail; hanging in the gear."),
    (
        "evolution.waiting",
        "Bracing the yards: not hands enough for all at once; the watch takes them in turn.",
    ),
)


def _a_watcher_standing_by(until: str = "eight bells"):
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, until, make=watcher)
    w.run(2)
    return w, h, int(w.clock.tick)


def test_handling_point_1_an_order_always_wakes_and_opens_a_spell():
    """The order's own line wakes; the handling that follows it is gathered while the spell
    lasts, every line still on the log; and the next wake carries the count."""
    w, h, t0 = _a_watcher_standing_by()
    _an_order(w, "shortening sail (the squadron's book)")
    w.run(2)
    assert [r for _, r in wakes(h, t0)] == [
        "a notable event: By the captain, beating: shortening sail (the squadron's book)."
    ]
    for kind, text in THE_HANDLING:
        w.run(40)
        _handled(w, kind, text)
    _a_standing_order(w)
    w.run(2)
    assert len(wakes(h, t0)) == 1, wakes(h, t0)
    # only the waking is gathered: each line is on the log as written, at its own weight
    logged = [e.text for e in w.log if e.tick >= t0 and e.severity is Severity.NOTABLE]
    assert all(text in logged for _, text in THE_HANDLING)
    # five minutes' quiet ends the spell; the next wake carries what was gathered
    w.run(floor.SPELL_QUIET_S)
    _a_notable_line(w)
    w.run(2)
    assert len(wakes(h, t0)) == 2
    carried = [n for n in notices(h) if n.startswith("Not woken for, and gathered")]
    assert carried and "7 more lines of the ship's handling" in carried[-1], carried


def test_handling_point_1_an_order_inside_a_spell_wakes_and_so_does_its_countermand():
    """The two orders of the convoy's watch that a plain spell would have slept through
    (the signal to the ships astern, the private signal to a strange sail) are orders, and
    wake in the midst of the handling; an order countermanded inside the spell wakes too,
    though said in the same words as before."""
    w, h, t0 = _a_watcher_standing_by()
    _an_order(w, "shortening sail (the squadron's book)")
    w.run(30)
    _handled(w, *THE_HANDLING[3])
    w.run(30)
    _an_order(w, "making the signal the ships astern to make more sail (the squadron's book)")
    w.run(30)
    _handled(w, *THE_HANDLING[4])
    w.run(30)
    _an_order(w, "showing the private signal to vengeur (a strange sail within signal distance)")
    w.run(30)
    _an_order(w, "setting plain sail (the squadron's book)")  # the countermand
    w.run(30)
    _handled(w, *THE_HANDLING[0])
    w.run(30)
    _an_order(w, "shortening sail (the squadron's book)")  # and back, in the first's words
    w.run(2)
    woke = [r.removeprefix("a notable event: By the captain, beating: ") for _, r in wakes(h, t0)]
    assert woke == [
        "shortening sail (the squadron's book).",
        "making the signal the ships astern to make more sail (the squadron's book).",
        "showing the private signal to vengeur (a strange sail within signal distance).",
        "setting plain sail (the squadron's book).",
        "shortening sail (the squadron's book).",
    ], wakes(h, t0)


def test_handling_point_2_a_spell_no_order_opened_wakes_at_its_first_line_only():
    """The handling with no order before it (a standing order firing, the watch trimming):
    its first line wakes, the rest are gathered while no five minutes pass quiet; after five
    minutes' quiet the next line is a first again."""
    w, h, t0 = _a_watcher_standing_by()
    _a_standing_order(w)
    for kind, text in THE_HANDLING:
        w.run(60)
        _handled(w, kind, text)
    w.run(floor.SPELL_QUIET_S - 2)  # two seconds short of five minutes' quiet
    _handled(w, "sail.set", "Set the spanker.")
    w.run(2)
    assert [r for _, r in wakes(h, t0)] == [
        "a notable event: By standing order 'trim to the course': trimming sails."
    ], wakes(h, t0)
    t1 = int(w.clock.tick)
    w.run(floor.SPELL_QUIET_S)
    _handled(w, "sail.set", "Set the flying jib.")
    w.run(2)
    assert [r for _, r in wakes(h, t1)] == ["a notable event: Set the flying jib."]


def test_handling_point_2_a_station_that_asked_to_be_kept_told_is_told_within_the_spell():
    w, h, t0 = _a_watcher_standing_by("eight bells; keep me told at every line")
    _a_standing_order(w)
    for kind, text in THE_HANDLING[:3]:
        w.run(40)
        _handled(w, kind, text)
    w.run(2)
    assert len(wakes(h, t0)) == 4, wakes(h, t0)
    assert wakes(h, t0)[-1][1].startswith("a thing that goes on, the ship's handling: ")


def test_handling_point_3_a_sail_taken_aback_is_never_gathered_with_the_handling():
    w, h, t0 = _a_watcher_standing_by()
    _an_order(w, "setting plain sail (the squadron's book)")
    w.run(20)
    _handled(w, *THE_HANDLING[0])
    w.run(20)
    aback = _handled(w, "sail.backed", "Fore course taken aback.", subject="fore.course")
    assert floor.handling_role(aback) is None and "sail.backed" not in floor.HANDLING_KINDS
    w.run(1)
    _handled(w, "sail.backed", "Fore topsail taken aback.", subject="fore.topsail")
    w.run(2)
    assert [r for _, r in wakes(h, t0)][1:] == [
        "a notable event: Fore course taken aback.",
        "a notable event: Fore topsail taken aback.",
    ], wakes(h, t0)


def test_handling_point_4_all_hands_and_everything_else_wake_within_a_spell_as_before():
    w, h, t0 = _a_watcher_standing_by()
    _an_order(w, "shortening sail (the squadron's book)")
    w.run(20)
    _handled(w, *THE_HANDLING[3])
    w.run(20)
    _handled(w, "crew.all_hands", "All hands! (to reef the fore topsail)")
    w.run(20)
    _handled(w, "signal.made", "The signal is up: No. 20, the ships astern to make more sail.")
    w.run(20)
    _handled(w, *THE_HANDLING[4])
    w.run(20)
    w.record(Severity.URGENT, "ship.aback", "Taken aback! The sails are flat against the masts.")
    w.run(2)
    woke = [r for _, r in wakes(h, t0)][1:]
    assert woke == [
        "a notable event: All hands! (to reef the fore topsail)",
        "a notable event: The signal is up: No. 20, the ships astern to make more sail.",
        "an urgent event: Taken aback! The sails are flat against the masts.",
    ], wakes(h, t0)


def test_a_spell_left_through_lowered_is_not_remembered_by_the_next_stand_by():
    """Nothing lowered is remembered: a run of handling a lowered stand-by was left through
    is no spell to the stand-by after it, which is woken by the run's next line."""
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, ["2 minutes; not to be called for less", "eight bells"], make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    _a_standing_order(w)
    for kind, text in THE_HANDLING[:2]:
        w.run(30)
        _handled(w, kind, text)
    assert not wakes(h, t0)
    w.run(70)  # the two minutes run out; it stands by again, on the floor
    assert h.agent.standing_by and not h.agent.stand_by.lowered
    t1 = int(w.clock.tick)
    _handled(w, *THE_HANDLING[2])
    w.run(2)
    assert [r for _, r in wakes(h, t1)] == [
        "a notable event: Braced eight yards to the wind; 57° from square."
    ], wakes(h, t1)


def test_the_span_asked_is_for_more_than_the_floor_gives_never_less():
    from tests.test_agents import frigate_world, stationed

    w = frigate_world()
    h, _, _ = stationed(w, ["Aye."])
    said = h.stand_by("eight bells; keep me told every 4 hours")
    assert "gives no span a stand-by can keep" in said and "never more seldom" in said
    assert not h.agent.standing_by
    assert h.stand_by("eight bells; keep me told every 5 minutes").startswith("Standing by")


def test_two_sails_hailed_in_the_same_words_are_two_things_and_a_strain_grown_worse_wakes():
    from tests.test_agents import frigate_world

    w = frigate_world()
    h = seat(w, "eight bells", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    for sail in ("ship-1", "ship-2"):
        w.record(
            Severity.NOTABLE,
            "lookout.sighting",
            "Sail ho! A sail on the larboard bow, bearing S, distant five miles.",
            data={"id": sail, "seen_as": "sail"},
        )
        w.run(60)
    assert len(wakes(h, t0)) == 2
    t1 = int(w.clock.tick)
    for words in ("working under the press of sail.", "bending like a whip."):
        w.record(
            Severity.NOTABLE,
            "strain.warning",
            f"The fore royal mast {words}",
            subject="fore-royal-mast",
        )
        w.run(60)
    assert len(wakes(h, t1)) == 2, wakes(h, t1)


def test_item_4e_the_captain_gone_below_and_come_on_deck_wake_the_stations_on_deck():
    """Truth 7-1055's neighbour (item 4 (e)): the captain's going below and coming on deck
    were routine lines, and an officer standing by slept on; they are notable. The deck
    given is notable already, and wakes the watcher who was not given it."""
    w = the_frigate()
    deck = seat(w, "eight bells", make=officer)
    watch = seat(w, "eight bells", make=watcher)
    w.run(2)
    t0 = int(w.clock.tick)
    e = w.submit("go below")
    assert e.kind == "captain.below" and e.severity is Severity.NOTABLE
    w.run(2)
    assert any("went below" in r for _, r in wakes(deck, t0)), wakes(deck, t0)
    assert any("went below" in r for _, r in wakes(watch, t0))
    t1 = int(w.clock.tick)
    e = w.submit("come on deck")
    assert e.kind == "captain.on_deck" and e.severity is Severity.NOTABLE
    w.run(2)
    assert wakes(deck, t1) and wakes(watch, t1)
    t2 = int(w.clock.tick)
    w.submit("you have the deck")
    w.run(2)
    assert deck.agent.has_deck
    assert any(r.startswith("a notable event: ") for _, r in wakes(watch, t2)), wakes(watch, t2)


def test_scene_9_danger_with_the_deck_and_a_call_wake_through_the_floor_lowered():
    from freesail.world import reports

    w = the_frigate()
    h = seat(w, "a sail sighted; not to be called for less")
    w.run(2)
    assert h.agent.has_deck and h.agent.stand_by.lowered
    said = answers(h)[0]
    assert "Your wait ends at eight bells if nothing has come." in said
    t0 = int(w.clock.tick)
    _a_notable_line(w)
    w.run(2)
    assert not wakes(h, t0)
    w.record(
        Severity.NOTABLE,
        "ship.lifting",
        "Her sails are lifting: she is too near the wind.",
    )
    w.run(2)
    woke = wakes(h, t0)
    assert woke and woke[0][1].startswith("a notable event that speaks of danger: ")
    # and a call, to a captain below with the floor lowered
    w2 = the_frigate()
    cap = seat(w2, ["a glass; not to be called for less", "eight bells"])
    w2.submit("go below")
    w2.run(5)
    assert cap.agent.standing_by
    t1 = int(w2.clock.tick)
    assert reports.send_for_the_captain(w2, "a strange sail closing", "lookout.closing")
    w2.run(2)
    assert any(r.startswith("sent for: ") for _, r in wakes(cap, t1)), wakes(cap, t1)
