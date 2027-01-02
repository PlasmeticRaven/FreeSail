"""Package 135, step 4 (the lead's ruling 4 of nudge 165, "all of it state already in the game,
served; none changes what a ship does"): each round's moment kept by the battery and served
with each gun's last fired tick, and a signal's guns fired by the game at their moments from
its words, so that the view draws what the game fired and a fresh page draws it from the state
alone."""

from __future__ import annotations

import json
import pickle
from datetime import datetime
from pathlib import Path

import pytest

from freesail.api import queries
from freesail.api.session import make_world, ship_factory
from freesail.combat import guns as G
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.world import signals as S
from freesail.world.geo import Position


def _frigate(hour: int, minute: int = 0):
    """The frigate on the plane at 50 N on 1 June 1805 (sunset 19:58)."""
    start = datetime(1805, 6, 1, hour, minute)
    return make_world(
        7, "data/ships/frigate-36.yaml", Scenario(wind_speed_kn=12.0, start_time=start)
    )


def _loads(world) -> dict[str, tuple]:
    return {
        g.id: (g.loaded, g.fired, g.run_out, g.primed, g.cast_loose)
        for g in world.ship.guns.values()
    }


def _cast_loose_and_empty(world) -> None:
    """Her guns cast loose, her hands at them, and none loaded: guns a signal's gun may be fired
    from (the lead's rule, nudge 288: a secured gun, or one loaded with shot, fires no signal)."""
    for g in world.ship.guns.values():
        g.cast_loose, g.loaded = True, None


@pytest.mark.parametrize(
    ("words", "guns"),
    [
        ("two guns and a rocket or false fire", ((0, 5), 0)),
        ("one gun and two lights abreast", ((0,), 0)),
        ("a rocket and two guns", ((4, 9), 0)),
        ("six guns slow, and two minutes after two quick", ((0, 15, 30, 45, 60, 75, 195, 197), 0)),
        ("three guns, two quick and one slow", ((0, 5, 10), 0)),
        (
            "two guns at half a minute's interval, and half a minute after two quick",
            ((0, 30, 60, 62), 0),
        ),
        (
            "five guns slow, and two minutes after one for each point altered",
            ((0, 15, 30, 45, 60, 180), 0),
        ),
        ("one gun every half hour", ((0,), 1800)),
        ("guns many times repeated, with horns, conchs, drums and bells", ((0,), 120)),
        ("two lights abreast", ((), 0)),
        ("drums beaten", ((), 0)),
    ],
)
def test_a_signals_guns_are_read_from_its_words_in_their_order(words, guns):
    """The guns' moments after the signal breaks out, as the pilot first read them for the view
    (`nightShow`): one after another in the words' order, five seconds apart, two quick,
    fifteen slow, "a minute after" from the last gun before, a rocket four seconds after what
    went before it; and the repeat while it flies."""
    assert S.guns_of(words) == guns


def test_every_book_signal_that_names_a_gun_fires_one_and_no_other_does():
    """Over every nation's night and fog book: a signal whose words name a gun fires at least
    one, at whole seconds in order from its breaking out; one that names none fires none."""
    for nation in ("basic", "britain", "france", "naples", "spain", "united-states"):
        books = S.load_books(nation)
        for entry in books.night + books.fog:
            words = entry.show or entry.fire
            times, every = S.guns_of(words)
            assert bool(times) == ("gun" in words.lower()), (nation, words)
            assert list(times) == sorted(times) and all(t >= 0 for t in times), (nation, words)
            assert every in (0, 120, 900, 1800, 3600), (nation, words)


def test_a_night_signals_guns_are_fired_by_the_game_from_her_lee_guns_and_touch_no_crew():
    """Made by night, the night book's "four guns and two lights, one over the other" fires its
    four guns at its breaking out and five seconds apart, from her guns cast loose and empty on
    her lee side, foremost first, kept as rounds of a signal and served; no gun's load, crew or
    count, nothing of her engagement and no line of the log is touched by them; hauled down, it
    fires no more."""
    w = _frigate(22)
    w.run(5)
    _cast_loose_and_empty(w)
    said = w.submit("make the signal to tack")
    assert "four guns and two lights, one over the other" in said.text
    before = _loads(w)
    lines = len(w.log)
    w.run(150)
    h = next(h for h in S.player_locker(w).flying if h.book == "night")
    battery = G.battery_of(w.ship)
    assert h.guns_fired == 4
    lee = S._signal_guns_of(w.ship, battery)
    assert lee and len({g.side for g in lee}) == 1
    assert [g.x_m for g in lee] == sorted((g.x_m for g in lee), reverse=True)
    want = [(g.id, h.breaks_out + 5 * i, 0.0, True) for i, g in enumerate(lee[:4])]
    assert list(battery.rounds) == want
    assert _loads(w) == before
    assert battery.rounds_fired == 0 and battery.last_fired_tick is None
    assert battery.opened_fire_at == {} and battery.volleys == []
    assert [e.kind for e in w.log[lines:] if e.kind.startswith("signal.")] == ["signal.made"]
    assert not [e for e in w.log[lines:] if e.kind.startswith(("guns.", "action.", "practice."))]
    # served: the rounds of the last half minute, and each gun's last fired tick
    w2 = _frigate(22)
    w2.run(5)
    _cast_loose_and_empty(w2)
    w2.submit("make the signal to tack")
    w2.run(90)
    h2 = next(h for h in S.player_locker(w2).flying if h.book == "night")
    snap = queries.snapshot(w2)
    # no round is served before it is fired (the game reader's nudge 288), by its own count
    assert snap["rounds"] and all(r["tick"] <= snap["tick"] for r in snap["rounds"])
    assert snap["rounds"] == [
        {"gun": g.id, "tick": h2.breaks_out + 5 * i, "moment": 0.0, "signal": True}
        for i, g in enumerate(lee[:4])
        if w2.clock.tick - (h2.breaks_out + 5 * i) <= G.ROUNDS_KEPT_S
    ]
    fired = {g["id"]: g.get("last_fired_tick") for g in snap["guns"]}
    assert {k: v for k, v in fired.items() if v is not None} == {
        g.id: h2.breaks_out + 5 * i for i, g in enumerate(lee[:4])
    }
    # hauled down, no more; the rounds age out of the snapshot after the smoke's life
    w.submit("haul down the signal")
    w.run(200)
    assert h.guns_fired == 4 and queries.snapshot(w)["rounds"] == []


def test_a_repeated_signal_fires_its_guns_again_while_it_flies():
    """Guns "at intervals" are fired again every two minutes while the signal flies (the
    pilot's judgement, now the game's), and no more once it is hauled down."""
    w = _frigate(22)
    w.run(5)
    _cast_loose_and_empty(w)
    tick = w.clock.tick
    h = S.Hoist(
        book="night",
        meaning="in distress",
        by="the ship",
        since=tick,
        breaks_out=tick + 1,
        shown="two guns at intervals",
    )
    S.player_locker(w).flying.append(h)
    w.run(2 * S.INTERVAL_GUN_S + 10)
    battery = G.battery_of(w.ship)
    ticks = [r[1] for r in battery.rounds if r[3]]
    start = tick + 1
    assert h.guns_fired == 6
    assert ticks[-2:] == [start + 2 * S.INTERVAL_GUN_S, start + 2 * S.INTERVAL_GUN_S + 5]
    h.down = w.clock.tick
    w.run(S.INTERVAL_GUN_S + 10)
    assert h.guns_fired == 6


def test_a_ship_with_no_gun_fires_no_signal_gun_and_is_told_so_once():
    """A boat's signal fires nothing: she has no gun, and the game makes no battery for her.
    Its line named guns, so she is told once, in true words, that they go unfired (the
    coordinating session's word on step 4: the old code said a ship without guns beats the
    drum, and said nothing)."""
    w = make_world(
        7,
        "data/ships/boat-cutter-23.yaml",
        Scenario(wind_speed_kn=8.0, start_time=datetime(1805, 6, 1, 22, 0)),
    )
    w.run(2)
    tick = w.clock.tick
    h = S.Hoist(
        book="night",
        meaning="to tack",
        by="the ship",
        since=tick,
        breaks_out=tick,
        shown="four guns and two lights, one over the other",
    )
    S.player_locker(w).flying.append(h)
    w.run(30)
    assert h.guns_fired == 0 and "battery" not in w.ship.extra
    assert queries.snapshot(w)["rounds"] == []
    told = [e for e in w.log if e.kind == "signal.unfired"]
    assert [(e.tick, e.severity.value, e.text) for e in told] == [
        (
            tick + 1,
            "notable",
            "No gun fired for the signal (four guns and two lights, one over the other): she "
            "carries no gun.",
        )
    ]


def test_a_signals_gun_due_with_every_gun_dismounted_is_told_once_and_fired_when_one_serves():
    """A signal's guns due while every gun of hers is dismounted are not fired, and she is told
    once; a gun mounted again fires what is due at the tick it is found, and the signal's later
    guns at their moments."""
    w = _frigate(22)
    w.run(5)
    _cast_loose_and_empty(w)
    for g in w.ship.guns.values():
        g.dismounted = True
    tick = w.clock.tick
    h = S.Hoist(
        book="night",
        meaning="to tack",
        by="the ship",
        since=tick,
        breaks_out=tick + 1,
        shown="three guns slow",
    )
    S.player_locker(w).flying.append(h)
    w.run(20)
    assert h.guns_fired == 0
    told = [e.text for e in w.log if e.kind == "signal.unfired"]
    assert told == [
        "No gun fired for the signal (three guns slow): every gun of hers is dismounted or wrecked."
    ]
    battery = G.battery_of(w.ship)
    first = max(w.ship.guns.values(), key=lambda g: g.x_m)
    first.dismounted = False
    found = w.clock.tick + 1
    w.run(40)
    assert h.guns_fired == 3
    assert [(r[0], r[1]) for r in battery.rounds if r[3]] == [
        (first.id, found),
        (first.id, found),
        (first.id, tick + 1 + 30),
    ]
    assert [e.text for e in w.log if e.kind == "signal.unfired"] == told


def test_the_words_of_a_signals_gun_unfired_say_why():
    """The causes in words: no gun at all, every gun dismounted or wrecked, every port shut by
    the sea (`ports`, which sets the battery's shut ports each tick from the sea at the sills),
    and by the lead's rule (nudge 288) no gun cast loose, or every gun cast loose loaded."""
    w = _frigate(22)
    battery = G.battery_of(w.ship)
    assert S._unfired_why(w.ship, None) == "she carries no gun"
    assert S._signal_guns_of(w.ship, battery) == []
    assert S._unfired_why(w.ship, battery) == "no gun of hers is cast loose to fire it"
    _cast_loose_and_empty(w)
    gun = next(iter(w.ship.guns.values()))
    gun.loaded = "round"
    assert gun not in S._signal_guns_of(w.ship, battery)
    for g in w.ship.guns.values():
        g.loaded = "round"
    assert S._unfired_why(w.ship, battery) == "every gun of hers cast loose is loaded"
    battery._shut = frozenset(w.ship.guns)
    assert S._signal_guns_of(w.ship, battery) == []
    assert S._unfired_why(w.ship, battery) == "the sea shuts every port"
    for g in w.ship.guns.values():
        g.wrecked = True
    assert S._unfired_why(w.ship, battery) == "every gun of hers is dismounted or wrecked"


def test_a_fog_signal_fires_its_own_guns_and_a_gun_to_leeward_ordered_alone_is_as_it_was():
    """The lead's nudge 248: a signal made in fog fires the guns its own words say and no shot
    with them (the gunnery's "fire a gun to leeward" it once gave the battery beside them, a
    shotted gun of the crews' at quarters, is gone), from her guns cast loose and empty. At
    quarters, every gun cast loose is loaded, and none fires a signal; she is told so once (the
    lead's rule, nudge 288). The order "fire a gun to leeward" given on its own does exactly what
    it did: the gun to leeward named once and fired by its crew when it is ready, a round of the
    action's count and not a signal's."""
    w = _frigate(10)
    w.run(5)
    _cast_loose_and_empty(w)
    battery = G.battery_of(w.ship)
    before, lines = battery.rounds_fired, len(w.log)
    said = w.submit("make the fog signal to heave to")
    assert said.kind == "signal.made" and "by gun: six guns slow, and two minutes after" in (
        said.text
    )
    w.run(300)
    h = next(h for h in S.player_locker(w).flying if h.book == "fog")
    assert h.guns_fired == len(S.guns_of(h.shown)[0]) == 8
    assert battery.single == [] and battery.rounds_fired == before
    assert not [e for e in w.log[lines:] if e.kind.startswith(("guns.", "action."))]
    assert [r[3] for r in battery.rounds] == [True] * len(battery.rounds)
    assert all(g.loaded is None for g in w.ship.guns.values())
    # at quarters, her guns cast loose and loaded by their crews: a signal fires none of them
    w.submit("beat to quarters")
    w.run(5)
    w.submit("cast loose the guns")
    w.run(200)
    assert all(g.loaded is not None for g in w.ship.guns.values() if g.cast_loose)
    lines = len(w.log)
    w.submit("make the fog signal to heave to")
    again = [x for x in S.player_locker(w).flying if x.book == "fog" and x is not h][-1]
    w.run(again.breaks_out - int(w.clock.tick) + 30)
    assert again.guns_fired == 0 and battery.rounds_fired == before
    assert [e.text for e in w.log[lines:] if e.kind == "signal.unfired"] == [
        f"No gun fired for the signal ({again.shown}): every gun of hers cast loose is loaded."
    ]
    # the order on its own, as it was (`tests/test_practice_orders.py`'s word to fire)
    said = w.submit("fire a gun to leeward")
    assert said.kind == "guns.fire"
    gun = said.data["gun"]
    w.run(5 * 60)
    assert battery.single == [] and battery.rounds_fired == before + 1
    assert battery.last_fired_tick is not None and battery.last_fired_tick > h.breaks_out
    assert battery.fired_tick[gun] == battery.last_fired_tick


def test_a_broadsides_rounds_go_from_forward_aft_within_their_tick():
    """The guns that fire in one tick are given their moments within it by the battery, from
    forward aft over `RIPPLE_S` (the pilot's ripple, now the game's); a signal's gun fired in
    the same tick keeps its own moment, a round older than `ROUNDS_KEPT_S` is let go, and the
    rounds kept are served as the battery holds them."""
    w = _frigate(12)
    w.run(45)
    now = int(w.clock.tick)
    battery = G.battery_of(w.ship)
    side = sorted((g for g in w.ship.guns.values() if g.side == "starboard"), key=lambda g: g.x_m)
    assert len({g.x_m for g in side}) == len(side) >= 4
    picked = [side[0], side[-1], side[len(side) // 2], side[1]]
    battery._round(side[-2].id, now - G.ROUNDS_KEPT_S - 1, False)
    for g in picked:
        battery._round(g.id, now, False)
    battery.signal_round(side[2].id, now)
    battery._ripple(now)
    assert [r for r in battery.rounds if r[1] < now] == []
    together = [(gid, m) for gid, t, m, sig in battery.rounds if t == now and not sig]
    assert sorted(m for _, m in together) == [0.0, 0.333, 0.667, G.RIPPLE_S]
    by_moment = [gid for gid, _ in sorted(together, key=lambda r: r[1])]
    assert by_moment == [g.id for g in sorted(picked, key=lambda g: -g.x_m)]
    assert [(gid, m) for gid, t, m, sig in battery.rounds if sig] == [(side[2].id, 0.0)]
    assert battery.fired_tick == {
        side[-2].id: now - G.ROUNDS_KEPT_S - 1,
        **{g.id: now for g in (*picked, side[2])},
    }
    snap = queries.snapshot(w)
    assert snap["rounds"] == [
        {"gun": gid, "tick": t, "moment": m, "signal": sig} for gid, t, m, sig in battery.rounds
    ]
    served = {g["id"]: g.get("last_fired_tick") for g in snap["guns"]}
    assert {k: v for k, v in served.items() if v is not None} == battery.fired_tick
    # a gun alone in its tick fires at its start
    battery._round(side[0].id, now + 1, False)
    battery._ripple(now + 1)
    assert battery.rounds[-1] == (side[0].id, now + 1, 0.0, False)


def test_an_actions_round_is_kept_with_its_guns_fired_tick():
    """A round the battery fires in an action is kept as a round of no signal at its tick, with
    its gun's last fired tick; the shot and its count are the action's as before, and once the
    smoke's life is past the round is no longer served."""
    from tests.test_signals import _a_night_action

    w = _a_night_action()
    battery = G.battery_of(w.ship)
    assert battery.rounds_fired == 1 and battery.last_fired_tick is not None
    (gid, tick, moment, signal) = battery.rounds[0]
    assert len(battery.rounds) == 1 and (tick, moment, signal) == (
        battery.last_fired_tick,
        0.0,
        False,
    )
    assert battery.fired_tick == {gid: tick} and w.ship.guns[gid].fired == 1
    snap = queries.snapshot(w)
    assert w.clock.tick - tick > G.ROUNDS_KEPT_S and snap["rounds"] == []
    served = {g["id"]: g.get("last_fired_tick") for g in snap["guns"]}
    assert {k: v for k, v in served.items() if v is not None} == {gid: tick}


def test_a_battery_and_a_hoist_pickled_before_step_4_load_and_hold_nothing_new():
    """A battery saved before step 4 holds no rounds and loads with none; a hoist that has
    fired no gun pickles without the count, so that a save from before reads as it did."""
    w = _frigate(12)
    battery = G.battery_of(w.ship)
    assert "rounds" not in battery.__dict__ and "fired_tick" not in battery.__dict__
    old = G.Battery.__new__(G.Battery)
    old.__dict__.update(battery.__dict__)
    assert old.rounds == () and old.fired_tick is None
    old._round("gun.1", 5, False)
    assert battery.rounds == () and battery.fired_tick is None
    h = S.Hoist(book="night", meaning="to tack", by="the ship", since=1, breaks_out=2, shown="x")
    assert "guns_fired" not in h.__getstate__()
    h.guns_fired = 2
    assert pickle.loads(pickle.dumps(h)).guns_fired == 2
    state = h.__getstate__()
    del state["guns_fired"]
    old_h = S.Hoist.__new__(S.Hoist)
    old_h.__dict__.update(state)
    assert old_h.guns_fired == 0


# Who hears a fog signal and how: the maker of it (the player's ship, or the first of the others),
# the others by their distance east of her in miles, how many of them are crewed, and the hearer
# (the player's own people, or the last of the others)
FOG_HEARD = {
    "by a crewed ship, unseen": ("ours", (1.5,), 3, "theirs"),
    "by our own people, unseen": ("theirs", (1.5,), 3, "ours"),
    "by a crewed ship in sight": ("ours", (0.05,), 3, "theirs"),
    "by a far ship, unseen": ("ours", (1.5,), 0, "theirs"),
    "by a far ship in sight": ("theirs", (0.5, 0.52), 1, "theirs"),
}


@pytest.mark.parametrize("guns", ("secured", "cast loose", "dismounted"))
@pytest.mark.parametrize("how", FOG_HEARD)
def test_a_signal_in_fog_is_heard_by_the_guns_fired_and_by_no_others(how, guns):
    """The lead's ruling of nudge 334: a signal's guns that were not fired are not heard, and a
    fog signal is read from the guns fired. A crewed ship in a fog makes the signal to heave to.
    With every gun dismounted she is told that none was fired for it, and nobody hears a gun or
    reads a signal, where they read her eight guns and answered them; with her guns cast loose and
    empty they read it, and not before the first is fired; and so with every gun secured, when she
    has made them ready (the lead's ruling of 1 January 2027: the fog follows the night)."""
    from freesail import units
    from freesail.world.geo import destination
    from tests.test_brains import put
    from tests.test_known_truths import CUTTER, _sea_at

    maker, miles, crewed, hearer = FOG_HEARD[how]
    w = _sea_at(
        49.5,
        -5.5,
        CUTTER,
        datetime(1805, 6, 12, 10, 0),
        climatology=True,
        sky={"weather": "fog", "visibility": "a cable"},
        crewed={"cap": crewed},
    )
    words, others = "bound for Falmouth", []
    for i, nm in enumerate(miles):
        off = destination(w.position, 90.0, nm * units.NAUTICAL_MILE)
        at = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
        others.append(
            put(w, "brig-sloop", "britain", at, words, intent=words, name=("Harpy", "Fly")[i])
        )
    w.run(60)
    assert [v.crew is not None for v in others] == [i < crewed for i in range(len(others))]
    last = others[-1]
    by = w if maker == "ours" else others[0].crew
    if guns == "cast loose":
        _cast_loose_and_empty(by)
    for g in by.ship.guns.values():
        g.dismounted = guns == "dismounted"
    began = {id(x): len(x.log) for x in (w, last.crew) if x is not None}

    def run(seconds: int) -> None:
        """The game sailed on, a far ship in sight kept where she was seen (they part else)."""
        for _ in range(seconds):
            if len(others) == 2:
                last.position = destination(others[0].position, 90.0, 0.02 * units.NAUTICAL_MILE)
            w.run(1)

    def heard() -> list[str]:
        """What the hearer's people have of it since: the signal read, or a gun by which a ship
        unseen is found."""
        to = w if hearer == "ours" else last.crew
        if to is None:
            return [x for _, x in last.story if "guns slow" in x]
        return [
            e.text
            for e in to.log[began[id(to)] :]
            if (e.kind.startswith("signal.") and "guns slow" in e.text)
            or (e.kind == "lookout.sighting" and "gun" in e.text)
        ]

    said = by.submit("make the fog signal to heave to")
    assert said.kind == "signal.made", said.text
    (h,) = [h for h in S.player_locker(by).flying if h.book == "fog"]
    run(1)
    assert (guns == "secured") == bool(h.made_ready)
    first = max(h.breaks_out, h.ready_at)  # its guns are its whole words: none at its old second
    assert (first == h.ready_at > h.breaks_out) == (guns == "secured")
    run(first - int(w.clock.tick) - 1)
    assert h.guns_fired == 0 and heard() == []  # not a gun of it yet
    run(300)
    unfired = [e for e in by.log if e.kind == "signal.unfired"]
    if guns == "dismounted":
        assert h.guns_fired == 0 and len(unfired) == 1
        assert heard() == []
    else:
        assert h.guns_fired == 8 and unfired == []
        assert any("six guns slow" in x for x in heard()), heard()


@pytest.mark.parametrize("load, fired", [("BLANK", 4), ("ROUND", 0)])
def test_a_signals_gun_is_fired_from_a_blank_cartridge_and_never_from_shot(load, fired):
    """The owner, 27 December 2026: "every gun cast loose is loaded, and if I fire a gun, it is
    loaded right away, so no gun can ever be not loaded". A blank cartridge is powder alone, which
    is what a signal's gun is fired with; a gun with shot in it fires none, as before."""
    w = _frigate(22)
    w.run(5)
    for g in w.ship.guns.values():
        g.cast_loose, g.loaded = True, G.Charge[load]
    before = _loads(w)
    w.submit("make the signal to tack")  # four guns and two lights, one over the other
    w.run(150)
    h = next(h for h in S.player_locker(w).flying if h.book == "night")
    assert h.guns_fired == fired
    assert _loads(w) == before
    assert len([e for e in w.log if e.kind == "signal.unfired"]) == (0 if fired else 1)


@pytest.mark.parametrize(
    "miles, lantern, read",
    [(0.5, True, True), (1.9, True, True), (1.9, False, True), (3.6, True, False)],
    ids=(
        "within her hull's loom",
        "by her lantern alone",
        "by the signal's own lights",
        "past a light's reach",
    ),
)
def test_a_night_signal_is_read_as_far_as_her_light_is_seen(miles, lantern, read):
    """The owner's cruise of 27 December 2026: by night, beyond a mile, a ship is made out by her
    lantern alone, a light and no sail, and the lookout read signals from a sail alone: a consort's
    captain standing by for "a signal seen" slept on at a mile and a third. Her signal is read as
    far as her light carries, her lantern's or the signal's own (carried fault 559)."""
    w, consort = _company_by_night(miles, lantern)
    began = len(consort.crew.log)
    w.submit("make the signal to tack")
    w.run(420)
    kinds = [e.kind for e in consort.crew.log[began:] if e.kind in ("signal.seen", "signal.read")]
    assert kinds == (["signal.seen", "signal.read"] if read else [])


def test_a_signal_we_cannot_read_is_sent_to_the_page_without_its_meaning():
    """Carried fault 588: the line said "a signal we cannot read: not of our book", and the data
    beside it, and `the signals` reading's, had the meaning. The game's record keeps it."""
    from freesail.api.signal_readings import _signals
    from freesail.ui.server import event_dict

    w, consort = _company_by_night(0.6, lantern=True)
    S.vessel_locker(consort).flying.append(
        S.Hoist(
            book="night",
            meaning="to tack",
            by="her",
            since=int(w.clock.tick),
            breaks_out=int(w.clock.tick),
            shown="two lights, one over the other",
            root="france",
        )
    )
    w.run(420)
    (seen,) = [e for e in w.log if e.kind == "signal.seen"]
    assert "a signal we cannot read" in seen.text
    assert seen.data["hoist"]["meaning"] == "to tack"  # the record
    sent = event_dict(seen)["data"]["hoist"]
    assert not {"meaning", "numbers", "form"} & set(sent)
    assert sent["shown"] == "two lights, one over the other"
    rows = {row["kind"]: row for row in _signals(w, None)["read"]}
    assert "meaning" not in rows["signal.seen"] and rows["signal.private"]["meaning"]


def _company_by_night(
    miles: float, lantern: bool, hour: int = 23, heaves: bool = True, near: bool = True
):
    """The cutter hove to off the Lizard in clear weather, and a brig-sloop hove to so many miles
    to the east, under her orders; her lantern lit or not. A ship hove to by an order given her
    from outside is not then her captain's to answer from, so where he is to answer she sails on
    (`heaves`)."""
    from freesail import units
    from freesail.world.geo import destination
    from tests.test_brains import put
    from tests.test_known_truths import CUTTER, _sea_at

    w = _sea_at(
        49.5,
        -5.5,
        CUTTER,
        datetime(1805, 6, 12, hour, 0),
        climatology=True,
        sky={"weather": "clear", "visibility": "the horizon"},
        crewed={"cap": 1 if near else 0},
    )
    off = destination(w.position, 90.0, miles * units.NAUTICAL_MILE)
    at = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
    words = "bound for Falmouth"
    consort = put(w, "brig-sloop", "britain", at, words, intent=words, name="Harpy")
    w.run(60)
    assert (consort.crew is not None) == near
    w.submit("heave to")
    if heaves:
        consort.crew.submit("heave to")
    if lantern:
        w.submit("hoist the stern lantern")
    return w, consort


def _said(log, began, *kinds):
    return [e.text for e in list(log)[began:] if e.kind in kinds]


@pytest.mark.parametrize("hour, answer", [(23, "one light"), (11, "the answering pendant")])
def test_a_consort_answers_by_night_with_her_books_light_and_it_reaches_us(hour, answer):
    """Carried fault 559: her captain answered our signal by night with the answering pendant, a
    flag, and she shows no lantern: at two miles nothing of it reached us. The Admiralty's Night
    Signals of 1799, No. 1, "Answer": one light; seen as far as a lantern is. By day a pendant."""
    w, consort = _company_by_night(1.9, lantern=False, hour=hour, heaves=False)
    w.world_order('ship "Harpy": under the orders of the ship')
    ours, hers = len(w.log), len(consort.crew.log)
    w.submit("make the signal to tack")
    w.run(60)  # the hands at the halyards still: nothing is up, and no light is seen
    assert not [x for x in consort.crew.lookout.sightings if x.seen_as == "light"]
    w.run(540)
    made = _said(consort.crew.log, hers, "signal.made")
    # by day in the words it always had: a day saved before replays to them (the next test)
    meaning = ": the signal seen and understood" if hour == 23 else ""
    assert made == [f"The signal is up: {answer}{meaning}."]
    told = _said(w.log, ours, "signal.answered")
    if hour == 23:
        assert S.vessel_locker(consort).lights == "none"
        assert told == ["The light answers the signal: one light."]
        # a light tells nothing of her, her rig, her nation or her name
        seen = _said(consort.crew.log, hers, "signal.seen", "signal.read")
        assert seen and all(x.startswith("The light") and "cutter" not in x for x in seen)
        # and with the signal down the light is gone
        w.run(900)
        assert not [s for s in w.lookout.sightings if s.seen_as == "light"]
    else:
        assert len(told) == 1 and told[0].endswith("hoists the answering pendant.")


def test_a_day_with_a_signal_answered_saved_before_replays_to_its_own_log(tmp_path):
    """The view's reader's must on b13e3e5e1: the answer by day was logged in other words than the
    trunk's, and such a day, saved on the trunk, parted from its play. The save was made at
    be0302cb0 by its own save call: a brig signals to tack, the frigate answers."""
    from freesail.core import replay

    at = Path(__file__).parent / "fixtures" / "fault559" / "fault559-trunk-day-answered.json"
    play = json.loads(at.with_suffix(".log.json").read_text("utf-8"))
    assert any(text == "The signal is up: the answering pendant." for _t, _k, text in play["lines"])
    save = tmp_path / at.name
    save.write_text(at.read_text("utf-8"), "utf-8")
    loaded, report = replay.load_report(save, ship_factory)
    assert report.how == "replay"
    assert [[e.tick, e.kind, e.text] for e in loaded.log] == play["lines"]
    assert loaded.log.digest() == play["digest"]


def test_a_night_signal_of_guns_alone_from_a_dark_ship_is_not_seen_and_he_is_told_so():
    """Four guns and no light, 'alter the course to starboard': with her stern dark nobody beyond
    a mile sees anything of it, and the order's own reply says so and what would serve."""
    w, consort = _company_by_night(1.9, lantern=False)
    hers = len(consort.crew.log)
    told = w.submit("make the signal to alter the course to starboard").text
    assert "No light goes with it" in told and "more than a mile off will not see it;" in told
    assert "'hoist the stern lantern' shows her." in told
    w.run(420)
    assert not _said(consort.crew.log, hers, "signal.seen", "signal.read")
    w.submit("hoist the stern lantern")
    for words in ("to alter the course to starboard", "to tack"):
        assert "No light goes with it" not in w.submit(f"make the signal {words}").text


@pytest.mark.parametrize("miles, who", [(1.9, "A light"), (0.8, "The brig-sloop of war")])
@pytest.mark.parametrize("book", ["britain", "basic"])
def test_a_light_that_answers_by_a_strangers_book_is_a_light_and_no_more(miles, who, book):
    """The view's reader's finding: a French cutter two miles off, who has not our book, was told
    "The light answers the signal". One light is an answer to who holds the book; to another it is
    what she sees, and where. By day the pendant's form is known to every navy."""
    w, consort = _company_by_night(miles, lantern=False)
    began, tick = len(w.log), int(w.clock.tick)
    S.make_answer(
        S.vessel_locker(consort), S.load_books(book), consort.id, tick, "her", light="night"
    )
    w.run(420)
    answered = _said(w.log, began, "signal.answered")
    seen = _said(w.log, began, "signal.seen", "signal.read")
    if book == "britain":
        name = "The light" if miles > 1 else who
        assert answered == [f"{name} answers the signal: one light."] and not seen
    else:
        assert not answered and len(seen) == 1
        assert seen == [f"{who} shows on the starboard bow, bearing E: one false fire."]
        # and she is not put down as having answered us, nor is there anything to answer
        assert all(x["kind"] == "signal.seen" for x in S.player_locker(w).log[-1:])


def test_a_far_ship_answers_by_night_with_a_light_by_her_captain_or_the_director():
    """A ship sailed by the plan answers by the same book as one sailed whole: by her captain's
    rule, and again by the director's order."""
    w, consort = _company_by_night(0.8, lantern=False, heaves=False, near=False)
    w.world_order('ship "Harpy": under the orders of the ship')
    began, hers = len(w.log), S.vessel_locker(consort)
    w.submit("make the signal to tack")
    w.run(600)
    told = "The brig-sloop of war answers the signal: one light."
    assert _said(w.log, began, "signal.answered") == [told]
    hers.flying, hers.answered = [], type(hers.answered)()
    _kind, text, _ = S.far_order_words(w, consort, "answer the signal")
    assert text == "The signal answered: one light: the signal seen and understood.", text
    w.run(300)
    assert _said(w.log, began, "signal.answered") == [told, told]


def test_a_signal_of_guns_alone_repeated_from_a_dark_ship_is_warned_of_as_one_made():
    """The door's reader: `repeat the signal` said nothing of it."""
    w, consort = _company_by_night(0.8, lantern=False)
    consort.crew.submit("make the signal to alter the course to starboard")
    w.run(420)
    warned = "No light goes with it, and she shows none"
    assert warned in w.submit("repeat the signal").text
    w.submit("hoist the stern lantern")
    assert warned not in w.submit("repeat the signal").text


def test_the_picture_is_given_the_light_of_an_answer_and_no_pendant():
    """The plant no test caught: the lights an answer shows by night not served to be drawn."""
    from freesail.api import viewer_flags

    w, consort = _company_by_night(0.8, lantern=False)
    for light, shown in (("night", ["one light"]), ("day", [])):
        for ship, locker in (
            (w.ship, S.player_locker(w)),
            (consort.crew.ship, S.vessel_locker(consort)),
        ):
            locker.flying, tick = [], int(w.clock.tick)
            S.make_answer(locker, S.books_for(w), "she", tick, "us", at_once=True, light=light)
            assert [x["shown"] for x in viewer_flags.night_signals(ship)] == shown


def test_each_nations_night_answer_is_by_lights_alone():
    """Her own night book's where it gives one so, else a single lantern (the American book's
    words, and the Admiralty's of 1799)."""

    answers = {root: S.night_answer(S.load_books(root)) for root in S.roots()}
    assert answers["britain"] == answers["united-states"] == "one light"
    assert answers["basic"] == "one false fire"
    for shown in answers.values():
        assert S.shows_light(shown) and not S.guns_of(shown)[0]
    lit = ("four guns and two lights, one over the other", "a rocket", "one false fire")
    dark = ("four guns", "the answering pendant", "")
    assert all(map(S.shows_light, lit)) and not any(map(S.shows_light, dark))


@pytest.mark.parametrize("near", [True, False], ids=["sailed whole", "sailed by her plan"])
@pytest.mark.parametrize(
    "miles, read", [(0.6, True), (1.4, True), (2.5, True), (3.6, False)], ids=str
)
def test_a_consort_reads_a_night_signal_as_far_however_she_is_sailed(near, miles, read):
    """Carried fault 589: past the cap of ships sailed whole a consort read no signal by night
    beyond a mile, and stood on at 1.4 and 2.5 miles while the others hove to."""
    w, consort = _company_by_night(miles, lantern=False, heaves=False, near=near)
    w.world_order('ship "Harpy": under the orders of the ship')
    w.run(120)
    began = len(w.log)
    w.submit("make the signal to heave to")
    w.run(1500)
    answered = _said(w.log, began, "signal.answered")
    assert bool(answered) == read, answered
    way = consort.crew.ship.dyn.u / 0.5144 if near else consort.speed_kn
    assert (abs(way) < 1.5) == read, way


def test_a_strangers_answering_light_is_not_what_answer_the_signal_answers():
    """Seen last, it was: her light answering another was answered, and the signal made to us was
    left. With nothing else seen there is nothing to answer."""
    w, consort = _company_by_night(0.8, lantern=False)
    hers, strange = S.vessel_locker(consort), S.load_books("basic")
    told = S.make_answer(hers, strange, consort.id, int(w.clock.tick), "her", light="night")
    w.run(420)
    assert _said(w.log, 0, "signal.seen") and told.book == "answer"
    nothing = w.submit("answer the signal")
    assert nothing.kind == "order.rejected" and "No signal has been seen" in nothing.text
    consort.crew.submit("make the signal to tack")
    w.run(600)
    (read,) = [x for x in S.player_locker(w).log if x["kind"] == "signal.read"]
    S.make_answer(hers, strange, consort.id, int(w.clock.tick), "her", light="night")
    w.run(300)
    assert S.player_locker(w).log[-1]["book"] == "answer"
    done = w.submit("answer the signal")
    assert done.kind == "signal.ordered" and read["hoist"].meaning.lower() in done.text.lower()


def _by_night_in_company(loose: bool = False, loaded: object = None):
    w, consort = _company_by_night(0.6, lantern=True)
    for g in w.ship.guns.values():
        g.cast_loose, g.loaded = loose, loaded
    return w, consort, len(consort.crew.log), len(w.log)


def _read_by(consort, began: int) -> list[str]:
    return _said(consort.crew.log, began, "signal.seen", "signal.read")


@pytest.mark.parametrize("loose", (False, True), ids=("secured", "cast loose"))
def test_a_night_signal_of_guns_alone_is_read_when_its_gun_is_fired_and_not_before(loose):
    """Carried faults 534 and 582: four guns and no light, made with every gun secured, was read by
    the next ship as four guns, and none was fired. She makes her guns ready now, says so and how
    long it is, and fires them."""
    w, consort, hers, ours = _by_night_in_company(loose)
    w.submit("make the signal to alter the course to starboard")
    (h,) = [h for h in S.player_locker(w).flying if h.book == "night"]
    w.run(1)
    told = _said(w.log, ours, "signal.guns")
    if loose:
        assert not told and not h.made_ready
    else:
        assert told == [
            f"Four guns are made ready for the signal ({h.shown}): cast loose, and loaded with "
            "powder alone, in about two minutes."
        ]
        assert len(set(h.made_ready)) == 4
        assert not any(g.cast_loose for g in w.ship.guns.values())  # she is not at quarters by it
    for _ in range(300):
        if h.guns_fired:
            break
        assert not _read_by(consort, hers)
        w.run(1)
    assert int(w.clock.tick) == max(h.breaks_out, h.ready_at)
    w.run(240)
    assert h.guns_fired == 4 and len(_read_by(consort, hers)) == 2
    assert not _said(w.log, ours, "signal.unfired")
    assert G.battery_of(w.ship).rounds_fired == 0  # no round of an action's


def test_a_night_signal_of_guns_none_of_which_can_be_fired_is_read_by_nobody():
    """Every gun of hers dismounted, and no gun to make ready; one with lights in it is read."""
    w, consort, hers, ours = _by_night_in_company()
    for g in w.ship.guns.values():
        g.dismounted = True
    w.submit("make the signal to alter the course to starboard")
    w.run(420)
    assert not _read_by(consort, hers) and not _said(w.log, ours, "signal.guns")
    assert len(_said(w.log, ours, "signal.unfired")) == 1
    w.submit("make the signal to tack")
    w.run(420)
    assert len(_read_by(consort, hers)) == 2


def test_the_shot_is_drawn_from_a_secured_gun_for_a_signal_and_put_back():
    """A ship that has been at quarters has her guns secured with the shot in them."""
    from freesail.ship.parts import magazine

    w, _consort, _hers, ours = _by_night_in_company(loaded=G.Charge.ROUND)
    pounder = float(next(iter(w.ship.guns.values())).pounder)
    was = magazine(w.ship).shot[pounder]["round"]
    w.submit("make the signal to alter the course to starboard")
    w.run(2)
    (told,) = _said(w.log, ours, "signal.guns")
    assert told.endswith("the shot drawn, and loaded with powder alone, in about six minutes.")
    assert magazine(w.ship).shot[pounder]["round"] == was + 4
    assert sum(g.loaded is None for g in w.ship.guns.values()) == 4
    w.run(420)
    (h,) = [h for h in S.player_locker(w).flying if h.book == "night"]
    assert h.guns_fired == 4


def test_a_gun_made_ready_for_a_signal_is_run_out_in_the_view_while_it_flies():
    """The view draws no flash at a gun housed behind its port (carried fault 120)."""
    w, _consort, _hers, _ours = _by_night_in_company()
    w.submit("make the signal to alter the course to starboard")
    w.run(5)
    (h,) = [h for h in S.player_locker(w).flying if h.book == "night"]

    def out() -> set[str]:
        return {g["id"] for g in queries.snapshot(w)["guns"] if g["state"] == "run out"}

    assert out() == set()
    w.run(h.ready_at - int(w.clock.tick))
    assert out() == set(h.made_ready)
    w.submit("haul down the signal")
    assert out() == set()


def test_a_rules_captains_night_signal_has_its_guns_made_ready_too():
    """A commodore by the rules has her guns secured on passage, and goes by the same rule."""
    w, consort = _company_by_night(0.6, lantern=True)
    consort.crew.submit("hoist the stern lantern")
    began, hers = len(w.log), len(consort.crew.log)
    assert not any(g.cast_loose for g in consort.crew.ship.guns.values())
    consort.crew.submit("make the signal to alter the course to starboard")
    w.run(420)
    assert len(_said(consort.crew.log, hers, "signal.guns")) == 1
    assert len(_said(w.log, began, "signal.seen", "signal.read")) == 2


def test_a_signals_guns_half_made_ready_are_kept_in_a_save(tmp_path):
    w, _consort, _hers, _ours = _by_night_in_company()
    w.submit("make the signal to alter the course to starboard")
    w.run(70)
    path = tmp_path / "half.json"
    replay.save_to_file(w, path)
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint"
    for game in (w, copy):
        game.run(200)
    assert [e.text for e in copy.log] == [e.text for e in w.log]
    (h,) = [h for h in S.player_locker(copy).flying if h.book == "night"]
    assert h.guns_fired == 4


def test_a_sea_that_shuts_every_port_leaves_no_gun_to_make_ready():
    """Secured guns are no guns to fire from behind a shut port: nothing is made ready, nothing is
    said of it, and the signal is told as unfired (nudge 334's rule)."""
    w = _frigate(22)
    battery = G.battery_of(w.ship)
    battery._shut = frozenset(w.ship.guns)
    w.submit("make the signal to alter the course to starboard")
    (h,) = [h for h in S.player_locker(w).flying if h.book == "night"]
    S._make_ready(w, h, battery, int(w.clock.tick))
    assert not h.made_ready and not [e for e in w.log if e.kind == "signal.guns"]
    assert S._unfired_why(w.ship, battery) == "the sea shuts every port"


def test_guns_made_ready_stay_so_while_her_signal_flies_and_serve_the_next():
    """They are not secured and made ready again for each signal of a fog or a night."""
    w, _consort, _hers, ours = _by_night_in_company()
    order = "make the signal to alter the course to starboard"
    w.submit(order)
    w.run(300)
    w.submit(order)
    w.run(120)
    one, two = [h for h in S.player_locker(w).flying if h.book == "night"]
    assert two.made_ready == one.made_ready and two.guns_fired == 4
    assert G.battery_of(w.ship).fired_tick[two.made_ready[0]] == two.breaks_out
    assert len(_said(w.log, ours, "signal.guns")) == 1
    # hauled down, they are secured, and made ready afresh for another
    w.submit("haul down the signal")
    w.run(2)
    w.submit(order)
    w.run(2)
    assert len(_said(w.log, ours, "signal.guns")) == 2


ALTER = "make the signal to alter the course to starboard"  # four guns, and no light


@pytest.mark.parametrize("why", ("an enemy in sight", "at quarters"))
def test_no_shot_is_drawn_for_a_signal_with_an_enemy_by(why):
    """The play reader, 1 January 2027: a ship with her guns secured and shot in them drew it from
    four, the lee side first, whatever enemy was near."""
    w, consort, hers, ours = _by_night_in_company(loaded=G.Charge.ROUND)
    if why == "at quarters":
        w.submit("beat to quarters")
        w.run(5)
        assert S._keeps_her_shot(w)
    else:
        assert not S._keeps_her_shot(w)
        v = consort  # she shows an enemy's colours, and is made out under them
        v.nation = "france"
        colours = S.vessel_locker(v).colours
        colours.nation, colours.adjective = "france", "French"
        w.run(60)
        assert S._keeps_her_shot(w)
    w.submit(ALTER)
    w.run(300)
    assert not _said(w.log, ours, "signal.guns")
    (told,) = _said(w.log, ours, "signal.unfired")
    assert told.endswith("her guns are loaded with shot.")
    assert all(g.loaded is G.Charge.ROUND for g in w.ship.guns.values())
    assert not _read_by(consort, hers)


def test_a_second_signal_waits_for_the_shot_the_first_is_drawing():
    """Two ordered together: the second said "in about two minutes" of guns whose shot was six
    minutes drawing, and fired first."""
    w, _consort, _hers, ours = _by_night_in_company(loaded=G.Charge.ROUND)
    w.submit(ALTER)
    w.run(5)
    w.submit(ALTER)
    w.run(5)
    one, two = [h for h in S.player_locker(w).flying if h.book == "night"]
    assert two.made_ready == one.made_ready and two.ready_at == one.ready_at
    assert len(_said(w.log, ours, "signal.guns")) == 1
    w.run(one.ready_at - int(w.clock.tick) - 1)
    assert one.guns_fired == two.guns_fired == 0
    w.run(60)
    assert one.guns_fired == two.guns_fired == 4


def test_a_gun_made_ready_and_loaded_with_shot_since_fires_no_signal():
    w, consort, hers, ours = _by_night_in_company()
    w.submit(ALTER)
    w.run(5)
    for g in w.ship.guns.values():
        g.cast_loose, g.loaded = True, G.Charge.ROUND
    w.run(300)
    (h,) = [h for h in S.player_locker(w).flying if h.book == "night"]
    assert h.made_ready and h.guns_fired == 0 and not _read_by(consort, hers)
    (told,) = _said(w.log, ours, "signal.unfired")
    assert told.endswith("every gun of hers cast loose is loaded.")


def test_a_signal_of_more_guns_has_the_rest_made_ready_beside_those_she_has():
    w = _frigate(22)
    w.run(5)
    tick = int(w.clock.tick)
    for shown in ("two guns", "five guns slow"):
        h = S.Hoist(book="night", meaning="x", by="the ship", since=tick, breaks_out=tick)
        h.shown = shown
        S.player_locker(w).flying.append(h)
    w.run(2)
    one, two = S.player_locker(w).flying
    assert (len(one.made_ready), len(two.made_ready)) == (2, 5)
    assert two.made_ready[:2] == one.made_ready
    told = [e.text for e in w.log if e.kind == "signal.guns"]
    assert told[1].startswith("Three more guns are made ready for the signal (five guns slow):")


@pytest.mark.parametrize("lon, seen", [(-5.17, False), (-5.275, True)], ids=["behind", "open"])
def test_a_consorts_answer_by_night_is_taken_in_the_open_and_not_through_a_headland(lon, seen):
    """Carried fault 559 joined with package 154's land: we lie close west of the Lizard by night,
    our signal up, and a consort shows her answer's light over a mile off. With the head between us
    our lookout says nothing of her and the signal stays unanswered; open of it, it is answered."""
    from tests.test_brains import put
    from tests.test_known_truths import CUTTER, _sea_at

    w = _sea_at(
        49.97,
        -5.24,
        CUTTER,
        datetime(1805, 6, 12, 23, 0),
        climatology=True,
        sky={"weather": "clear", "visibility": "the horizon"},
        crewed={"cap": 1},
    )
    words, at = "bound for Falmouth", {"lat_deg": 49.97, "lon_deg": lon}
    consort = put(w, "brig-sloop", "britain", at, words, intent=words, name="Harpy")
    w.run(60)
    for ship in (w, consort.crew):
        ship.submit("heave to")
    w.submit("make the signal to tack")
    w.run(180)
    began, tick = len(w.log), int(w.clock.tick)
    hers = S.vessel_locker(consort)
    assert hers.lights == "none" and S.player_locker(w).flying_now(tick)
    S.make_answer(hers, S.load_books("britain"), consort.id, tick, "her", light="night")
    up, lights = 0, []
    for _minute in range(10):
        w.run(60)
        up += bool(S.signal_lights(hers, int(w.clock.tick)))
        lights += [s for s in w.lookout.sightings if s.feature.modern == consort.id]
    assert up >= 2
    answered = _said(w.log, began, "signal.answered")
    if seen:
        assert {s.seen_as for s in lights} == {"light"}
        assert answered == ["The light answers the signal: one light."]
    else:
        assert not lights and not answered
        assert not [e for e in list(w.log)[began:] if e.kind.startswith("lookout.sail")]


@pytest.mark.parametrize("lon, read", [(-5.17, False), (-5.275, True)], ids=["behind", "open"])
def test_a_consort_sailed_by_her_plan_reads_no_night_signal_through_a_headland(lon, read):
    """Carried fault 589 joined with package 154's land: one rule answers for the far ship too.
    She is within a light's reach on both sides of the Lizard, and reads it on the open one."""
    from tests.test_brains import put
    from tests.test_known_truths import CUTTER, _sea_at

    w = _sea_at(
        49.97,
        -5.24,
        CUTTER,
        datetime(1805, 6, 12, 23, 0),
        climatology=True,
        sky={"weather": "clear", "visibility": "the horizon"},
        crewed={"cap": 0},
    )
    words, at = "bound for Falmouth", {"lat_deg": 49.97, "lon_deg": lon}
    consort = put(w, "brig-sloop", "britain", at, words, intent=words, name="Harpy")
    w.run(60)
    assert consort.crew is None
    w.submit("heave to")
    w.world_order('ship "Harpy": under the orders of the ship')
    w.submit("make the signal to heave to")
    for _minute in range(10):
        consort.position = Position(49.97, lon)
        w.run(60)
    assert S.signal_lights(S.player_locker(w), int(w.clock.tick))
    seen = [x for x in S.vessel_locker(consort).log if x["kind"].startswith("signal.")]
    assert bool(seen) == read, seen


def test_a_light_that_opens_of_a_ship_shut_in_is_not_known_for_hers():
    """Carried fault 588 joined with package 154's land: a sail lost behind a head is kept for half
    an hour, and opened as herself. If it is her light alone that opens, her hull too far
    to be seen by night, the lookout has a light and no more, and its key is not the sail's."""
    from freesail.api import sail_keys
    from tests.test_brains import put
    from tests.test_known_truths import CUTTER, _sea_at

    w = _sea_at(
        49.97,
        -5.24,
        CUTTER,
        datetime(1805, 6, 12, 23, 0),
        climatology=True,
        sky={"weather": "clear", "visibility": "the horizon"},
        crewed={"cap": 0},
    )
    near = Position(49.97, -5.255)
    words, at = "bound for Falmouth", {"lat_deg": near.lat_deg, "lon_deg": near.lon_deg}
    consort = put(w, "brig-sloop", "britain", at, words, intent=words, name="Harpy")
    w.run(60)
    S.vessel_locker(consort).lights = "stern lantern"
    for lon, seen_as in ((-5.255, "sail"), (-5.17, ""), (-5.275, "light")):
        for _minute in range(2):
            consort.position = Position(49.97, lon)
            w.run(60)
        now = [s.seen_as for s in w.lookout.sightings if s.feature.modern == consort.id]
        assert now == ([seen_as] if seen_as else [])
        key = sail_keys.key_of(w, consort.id)
        if seen_as == "sail":
            hers = key
        elif not seen_as:
            assert w.lookout.shut_in(consort.id) and key == hers
        else:
            assert not w.lookout.shut_in(consort.id) and key != hers
