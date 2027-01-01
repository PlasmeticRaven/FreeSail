"""Package 149's truths, 7-1060 to 7-1077: who is hurt by a shot, by lot and by where it struck;
and double shot made real (the owner's two asks of 19 December 2026; carried faults 155 and 156).

The checks read the muster, the quarter bill, the log and the magazine by themselves, and never
ask `combat.places` where a person stands: that is the rule under test.
"""

from __future__ import annotations

import collections
import math
from types import SimpleNamespace

import pytest

from freesail.api.session import make_world
from freesail.combat import hits as HITS
from freesail.combat import places
from freesail.combat import small_arms as SA
from freesail.combat.guns import Aim, FireMode, Firer, Target, battery_of
from freesail.core import replay
from freesail.crew.model import Station
from freesail.crew.quarters import quarters_of
from freesail.ship.loader import load_ship
from freesail.ship.parts import Charge, magazine
from tests.test_known_truths import CUTTER, FRIGATE, SEED, _a_cutter_crewed, _action_scenario

COCKPIT = {"surgeon", "purser", "gunner", "carpenter"}
SHIPS = "data/ships/"


def at_quarters(ship: str, seed: int = SEED):
    w = make_world(seed, ship, _action_scenario())
    quarters_of(w.ship).beat(w.clock.tick)
    return w


def hurt_by(w, hits: int, x_m: float, where: str, **more) -> list:
    """The people hurt by so many hits there, each hit on a whole company: the hurt are made
    fit again after it, so that every hit finds the same people standing."""
    keeper = HITS.damage_of(w.ship)
    rng = w.rng.stream("gunnery")
    out = []
    crew = w.ship.extra["crew"]
    at = {s.id: s.at for s in crew.sailors}
    for _ in range(hits):
        HITS._casualties(w.ship, keeper, 1.0, x_m, where, rng, w.clock.tick, **more)
        out += keeper.minute_men
        for s in keeper.minute_men:
            s.fit, s.hurt, s.wound, s.at = True, "", "", at[s.id]
        keeper.minute_men = []
    return out


def on_a_gun(w, s) -> str | None:
    """The deck of the gun the quarter bill told this hand off to, by the bill's own key."""
    if not s.quarters.startswith("gun:"):
        return None
    return next(g.deck for g in w.ship.guns.values() if g.pair_key == s.quarters)


# -- who is hurt ----------------------------------------------------------------------------------


def test_truth_7_1060_the_quarterdecks_hurt_are_drawn_by_lot_and_the_captain_is_not_the_first():
    """Three hundred hits across a frigate's after deck at quarters, a whole company under each:
    of the quarterdeck's own five (the captain, the first lieutenant, the master and the two at
    the helm) each takes about a fifth, where on the trunk the captain took every one; and nobody
    of the cockpit, the magazine or the wings is among the hurt."""
    w = at_quarters(FRIGATE)
    hurt = hurt_by(w, 300, -17.0, "deck")
    row = collections.Counter(
        s.post or "helm"
        for s in hurt
        if s.post in ("captain", "first lieutenant", "master") or s.quarters == "helm"
    )
    n = sum(row.values())
    assert 0.12 < n / len(hurt) < 0.29, (n, len(hurt))  # the share, a fifth, kept
    for who in ("captain", "first lieutenant", "master"):
        assert 0.08 < row[who] / n < 0.35, row
    assert 0.25 < row["helm"] / n < 0.58, row  # the two of them
    assert not [s.post for s in hurt if s.post in COCKPIT]


def test_truth_7_1061_a_frigates_hurt_are_the_people_of_the_place_that_was_struck():
    """The owner's word: shots to the rigging and across the deck hurt those on deck, shots to
    the hull and between wind and water those below. In a frigate at quarters: a hit across the
    deck or aloft hurts no hand of a gun of the covered upper deck; a hit in the hull above water
    hurts none of the quarterdeck's or the forecastle's guns, no trimmer and not the captain; one
    under water hurts the powder's, the carpenter's and the surgeon's people alone."""
    w = at_quarters(FRIGATE)
    for where in ("deck", "rigging"):
        hurt = hurt_by(w, 120, 3.0, where)
        assert len(hurt) > 60
        assert not [s for s in hurt if on_a_gun(w, s) == "upper"], where
        assert not [s for s in hurt if s.quarters in ("powder", "surgeon", "carpenter")], where
        assert not [s.post for s in hurt if s.post in COCKPIT], where
    hurt = hurt_by(w, 200, -5.0, "hull")
    assert [s for s in hurt if on_a_gun(w, s) == "upper"]
    assert {on_a_gun(w, s) for s in hurt} <= {"upper", None}
    assert not [s for s in hurt if s.quarters in ("trimmers", "helm") or s.post == "captain"]
    hurt = hurt_by(w, 200, -5.0, "hull", below=True)
    assert len(hurt) > 100 and not [s for s in hurt if on_a_gun(w, s)]
    assert {s.quarters for s in hurt if not s.post} <= {"powder", "surgeon", "carpenter"}
    assert {s.post for s in hurt if s.post} <= COCKPIT | {"master-at-arms"}


def test_truth_7_1061_b_near_the_strike_is_likelier_than_far_and_a_gun_struck_hurts_its_own_deck():
    """A shot through the side by the frigate's No. 2 gun hurts its crew and its neighbours'
    more than the after guns'; and a gun struck on the covered deck hurts that deck's people,
    one on the quarterdeck nobody of it."""
    w = at_quarters(FRIGATE)
    guns = [g for g in w.ship.guns.values() if g.deck == "upper" and g.side == "starboard"]
    guns.sort(key=lambda g: -g.x_m)
    hurt = hurt_by(w, 200, guns[1].x_m, "hull")
    crews = collections.Counter(s.quarters for s in hurt if on_a_gun(w, s))
    near = sum(crews[g.pair_key] for g in guns[:4])
    far = sum(crews[g.pair_key] for g in guns[-4:])
    assert near > 5 * max(far, 1), crews
    hurt = hurt_by(w, 100, guns[-1].x_m, "gun", deck="upper")
    hands = [s for s in hurt if not s.post]
    assert hands and all(on_a_gun(w, s) == "upper" for s in hands)
    assert "captain" not in {s.post for s in hurt}  # aft, but under the quarterdeck
    hurt = hurt_by(w, 100, -10.0, "gun", deck="quarterdeck")
    assert hurt and not [s for s in hurt if on_a_gun(w, s) == "upper"]


def test_truth_7_1062_a_cutters_guns_crews_are_on_the_deck_her_side_shelters():
    """A cutter has one deck: a shot through her side above the water hurts mostly the crews of
    her guns and the hands on deck, her four powder men no likelier a head than they; one under
    the water falls on those below at four to one a head."""
    w = at_quarters(CUTTER)
    crew = w.ship.extra["crew"]
    below = [s for s in crew.sailors if s.quarters in ("powder", "carpenter", "surgeon")]
    share = len(below) / len([s for s in crew.sailors if s.fit])

    def of_below(hurt) -> float:
        return sum(s in below for s in hurt) / len(hurt)

    above_water = of_below(hurt_by(w, 400, 0.0, "hull"))
    under_water = of_below(hurt_by(w, 400, 0.0, "hull", below=True))
    assert 0.03 < above_water < 2.0 * share, (above_water, share)
    assert under_water > 1.8 * above_water, (under_water, above_water)


@pytest.mark.parametrize(
    ("file", "covered"),
    [
        ("frigate-36", {"upper"}),
        ("razee-44", {"upper"}),
        ("sixty-four", {"lower", "upper"}),
        ("seventy-four", {"lower", "upper"}),
        ("three-decker", {"lower", "middle", "upper"}),
        ("bilander", set()),
        ("brig", set()),
        ("coastguard-tartane", set()),
        ("corvette-20", set()),
        ("cutter", set()),
        ("hermaphrodite-brig", set()),
        ("lugger", set()),
        ("merchant-brig", set()),
        ("polacre", set()),
        ("polacre-of-war", set()),
        ("privateer-schooner", set()),
        ("smack", set()),
        ("tartane", set()),
        ("topsail-schooner", set()),
        ("boat-launch-31", set()),
    ],
)
def test_truth_7_1063_below_is_read_from_her_own_decks(file, covered):
    """Which gun decks are covered, by each ship file's profile."""
    assert places.covered_decks(load_ship(f"{SHIPS}{file}.yaml")) == covered


@pytest.mark.parametrize(("above", "covered"), [(1.4, set()), (2.0, {"upper"})])
def test_truth_7_1063_b_a_deck_raised_a_step_covers_nobody(above, covered):
    """A hull made for the rule: a deck the whole length over her guns, at a step's height and at
    a deck's."""
    lines = (
        ("upper", ((-10.0, 1.0), (10.0, 1.0))),
        ("quarterdeck", ((-10.0, 1.0 + above), (10.0, 1.0 + above))),
    )
    profile = SimpleNamespace(decks_m=lines, ports_m=(("upper", ()),))
    ship = SimpleNamespace(spec=SimpleNamespace(hull=SimpleNamespace(profile=profile)))
    assert places.covered_decks(ship) == covered


class Counted:
    """A stream that counts what is drawn of it."""

    def __init__(self, stream):
        self.stream, self.n = stream, 0

    def random(self):
        self.n += 1
        return self.stream.random()


@pytest.mark.parametrize("where", ["deck", "hull", "rigging", "gun"])
def test_truth_7_1064_the_lot_draws_on_neither_the_gunnerys_stream_nor_the_healths(where):
    """What a hit draws of the gunnery's stream is the number hurt and a draw a man for the
    killed, as before the lot; of the health's, one a man for the quarterdeck's share on the
    after deck and two a man for each wound, as before it. The lot has a stream of its own."""
    w = at_quarters(FRIGATE)
    keeper = HITS.damage_of(w.ship)
    counted = Counted(w.rng.stream("gunnery"))
    health = w.rng._streams["health"] = Counted(w.rng.stream("health"))
    names = set(w.rng.stream_names())
    for _ in range(20):
        g0, h0 = counted.n, health.n
        killed0, wounded0 = keeper.killed, keeper.wounded
        n = HITS._casualties(w.ship, keeper, 2.0, -17.0, where, counted, w.clock.tick)
        killed, wounded = keeper.killed - killed0, keeper.wounded - wounded0
        assert killed + wounded == n
        assert counted.n - g0 == (n + 1) + n  # the Poisson draw's n + 1, and the killed
        assert health.n - h0 == 2 * wounded + (n if where in ("deck", "gun") else 0)
    assert set(w.rng.stream_names()) - names == {"casualties"}


def test_truth_7_1065_a_place_with_nobody_left_in_it_does_not_spare_the_ship_her_hurt():
    """With every hand below down, a shot under water still hurts as many: they are drawn from
    whoever is fit; and a ship that sails in no World draws her lot without the gunnery's."""
    w = at_quarters(CUTTER)
    for s in w.ship.extra["crew"].sailors:
        if s.quarters in ("powder", "carpenter", "surgeon"):
            s.fit = False
    frigate = at_quarters(FRIGATE)
    for s in frigate.ship.extra["crew"].sailors:
        if s.quarters in ("powder", "carpenter", "surgeon") or s.station is Station.QUARTERDECK:
            s.fit = False
    for world in (w, frigate):
        assert len(hurt_by(world, 40, 0.0, "hull", below=True)) > 20
    frigate.ship.extra.pop("standing")  # no World by it (`orders.prompt.world_of`)
    counted = Counted(frigate.rng.stream("gunnery"))
    keeper = HITS.damage_of(frigate.ship)
    n = sum(HITS._casualties(frigate.ship, keeper, 3.0, 0.0, "deck", counted, t) for t in range(9))
    assert n > 9 and counted.n == 2 * n + 9


def test_truth_7_1066_a_musket_ball_finds_the_deck_and_the_tops_and_nobody_in_the_cockpit():
    """The musketry reads the same rule: the people it can hit are none of the cockpit's, the
    magazine's, the powder's or the covered gun deck's, and the quarterdeck's five are first."""
    w = at_quarters(FRIGATE)
    quarterdeck, deck = SA.exposed_to_musketry(w.ship)
    assert sorted(s.post or s.quarters for s in quarterdeck) == [
        "captain",
        "first lieutenant",
        "helm",
        "helm",
        "master",
    ]
    assert not [s.post for s in deck if s.post in COCKPIT | {"captain", "second lieutenant"}]
    assert not [s for s in deck if s.quarters in ("powder", "surgeon", "carpenter")]
    assert {on_a_gun(w, s) for s in deck} == {"quarterdeck", "forecastle", None}
    assert sum(s.quarters == "trimmers" for s in deck) == 44


# -- double shot ----------------------------------------------------------------------------------


def laid_on(w, body, range_m: float, charge: Charge):
    """A ship's starboard battery cast loose, loaded and laid on a mark at the range: her
    battery, and a function that ticks it one second."""
    battery = battery_of(w.ship)
    battery.engaged, battery.target, battery.target_words = "starboard", "her", "a brig"
    battery.mode, battery.aim, battery.charge = FireMode.AS_THEY_BEAR, Aim.HULL, charge
    for g in w.ship.guns.values():
        g.cast_loose = True
    quarters = quarters_of(w.ship)
    rng = w.rng.stream("gunnery")
    beam = float(w.ship.hull.spec.beam_m)
    firer = Firer(0.0, 0.0, 0.0, 1.0, beam / 2.0, 0.0, None)

    def tick(t: int) -> None:
        mark = Target("her", "a brig", math.pi / 2, range_m, 0.0, 44.0, 0.0, None, body, None)
        quarters.tick()
        battery.tick(1.0, quarters, firer, mark, rng, t, HITS.resolve_shot)

    return battery, tick


class FarBody:
    """A far vessel's body: her damage's counts and no parts."""

    def __init__(self):
        self.damage = {}


def balls_aboard(charge: Charge, range_m: float, minutes: int = 30) -> tuple[int, int, float]:
    """(rounds fired, hits, the weight thrown aboard) by a frigate's broadside at a far body."""
    w = at_quarters(FRIGATE)
    body = FarBody()
    battery, tick = laid_on(w, body, range_m, charge)
    for t in range(1, minutes * 60 + 1):
        tick(t)
    d = body.damage
    return battery.rounds_fired, d.get("hits", 0), d.get("weight_lb", 0.0)


def test_truth_7_1067_a_double_shotted_gun_throws_two_balls_each_with_its_own_fall():
    """At pistol shot a frigate's double-shotted broadside puts near two balls aboard a round
    where round shot puts near one; two shot leave the locker and one cartridge the magazine;
    and the log says what was fired by its name and counts the balls."""
    w = at_quarters(FRIGATE)
    mag = magazine(w.ship)
    shot, filled = mag.shot[18.0]["round"], mag.cartridges[("long", 18.0)]
    enemy = at_quarters(FRIGATE, SEED + 1)
    battery, tick = laid_on(w, enemy.ship, 45.0, Charge.DOUBLE)
    lines = []
    for t in range(1, 601):
        tick(t)
        if t % 60 == 0 and battery.volleys:
            lines.append(battery.minute_line(t))
    taken = filled - mag.cartridges[("long", 18.0)]
    assert taken > 26 and shot - mag.shot[18.0]["round"] == 2 * taken
    assert HITS.damage_of(enemy.ship).hits > 1.3 * battery.rounds_fired
    for text, data in lines:
        assert " double-shotted at a brig: " in text and " shot struck her" in text, text
        assert data["double"] == data["fired"]
        assert data["struck"] + data["short"] + data["over"] + data["wide"] == 2 * data["fired"]


def test_truth_7_1068_double_shot_pays_at_pistol_shot_and_is_wasted_at_two_cables():
    """The period's limit, two to three hundred yards: at fifty yards half an hour's fire with
    double shot puts far more aboard than round shot's, at two cables less, and past eight
    tenths of the gun's throw both its balls fall short. A far body counts each
    ball by its own weight, as the near ship takes each."""
    near = balls_aboard(Charge.DOUBLE, 45.0), balls_aboard(Charge.ROUND, 45.0)
    assert near[0][1] > 1.4 * near[1][1], near
    assert near[0][0] < near[1][0], near  # and slower: two shot to load
    assert near[0][2] / near[0][1] == pytest.approx(near[1][2] / near[1][1], rel=0.1)
    off = balls_aboard(Charge.DOUBLE, 370.0), balls_aboard(Charge.ROUND, 370.0)
    assert off[0][1] < off[1][1], off
    # an 18-pounder throws some 1,830 m; nine tenths of it is beyond the double's reach
    w = at_quarters(FRIGATE)
    battery, tick = laid_on(w, FarBody(), 1650.0, Charge.DOUBLE)
    for t in range(1, 301):
        tick(t)
    _, data = battery.minute_line(300)
    assert data["fired"] == battery.rounds_fired > 0  # never silent
    assert data["short"] == 2 * data["fired"]
    assert balls_aboard(Charge.ROUND, 1650.0)[1] > 0


def test_truth_7_1069_every_wording_the_vocabulary_lists_loads_double_shot():
    """'Double shot the guns' was answered "Load with round shot" (carried fault 156)."""
    w = at_quarters(CUTTER)
    battery = battery_of(w.ship)
    for g in w.ship.guns.values():
        g.cast_loose = True
    for words in (
        "double shot the guns",
        "double-shot the guns",
        "load double",
        "load with double shot",
        "load the guns with double shot",
    ):
        battery.charge = Charge.ROUND
        e = w.submit(words)
        assert e.text.startswith("Load with double shot"), (words, e.text)
        assert battery.charge is Charge.DOUBLE
        assert "loading with double shot" in w.readings.words("guns"), words
    for words in ("load double round shot", "load the guns double shotted"):
        battery.charge = Charge.ROUND
        w.submit(words)
        assert battery.charge is Charge.DOUBLE, words
    battery.charge = Charge.CHAIN
    e = w.submit("double shot the guns with grape")
    assert "Double shot is two round shot" in e.text and battery.charge is Charge.CHAIN
    w.submit("load the guns")
    assert battery.charge is Charge.ROUND
    w.submit('standing order "close": when the range is under 1 cables then double shot the guns')
    assert any("double shot the guns" in e.text for e in w.log)


def test_truth_7_1070_the_gunner_says_when_the_locker_has_not_two_a_gun():
    """One round shot left for the 12-pounder carronades: the gun loads with it, and the
    gunner says why, once, in words that do not call round shot wanting."""
    w = at_quarters(CUTTER)
    magazine(w.ship).shot[12.0]["round"] = 1
    battery, tick = laid_on(w, FarBody(), 5000.0, Charge.DOUBLE)
    for t in range(1, 120):
        tick(t)
    w.run(1)  # what the ship noted is written to the log
    said = [e.text for e in w.log if e.kind == "guns.magazine_empty"]
    assert said[0] == (
        "The gunner has not two round shot a gun left for the 12-pounder carronades: "
        "they load with round shot."
    )
    assert [g.loaded for g in w.ship.guns.values()].count(Charge.ROUND) == 1
    assert Charge.DOUBLE not in {g.loaded for g in w.ship.guns.values()}


# -- the save -------------------------------------------------------------------------------------


def test_truth_7_1071_a_fight_with_double_shot_saved_and_loaded_twice_is_the_same_fight(tmp_path):
    """Two cutters at half a cable, the King's double-shotted: saved in the middle of it, loaded
    and fought on, saved and loaded again, the logs of both ships are the played fight's."""
    w = make_world(SEED, CUTTER, _action_scenario(wind_kn=6.0))
    v, enemy = _a_cutter_crewed(w, 90.0, 90.0, fit="long guns")
    w.run(10)
    for world, target, side in ((w, v.id, "larboard"), (enemy, "the ship", "starboard")):
        quarters_of(world.ship).beat(world.clock.tick)
        for g in world.ship.guns.values():
            g.cast_loose = True
        b = battery_of(world.ship)
        b.target, b.engaged, b.mode = target, side, FireMode.AS_THEY_BEAR
    battery_of(w.ship).charge = Charge.DOUBLE

    def told(world) -> list[tuple[int, str]]:
        hull = next(x for x in world.vessels.vessels if x.id == v.id).crew
        return [(e.tick, e.text) for log in (world.log, hull.log) for e in log]

    w.run(130)
    assert any("double-shotted" in text for _, text in told(w))
    replay.write_checkpoint(w, tmp_path / "a")
    _, again = replay.read_checkpoint(tmp_path / "a")
    for world in (w, again):
        world.run(70)
    assert told(again) == told(w)
    replay.write_checkpoint(again, tmp_path / "b")
    _, third = replay.read_checkpoint(tmp_path / "b")
    for world in (w, third):
        world.run(120)
    assert told(third) == told(w)


# -- the rules as a real shot meets them, and the ones the reader found unguarded ------------------


class Fixed:
    """A stream that gives these draws, then a middling one."""

    def __init__(self, *draws):
        self.draws = list(draws)

    def random(self):
        return self.draws.pop(0) if self.draws else 0.5


def shots_at(w, draws: tuple, n: int, charge=Charge.ROUND, range_m=200.0, gun_deck="upper"):
    """N shots resolved on her by `resolve_shot`, each given these draws first; the people hurt
    by them, a whole company under each, and the numbers hurt by each."""
    firer = at_quarters(FRIGATE, SEED + 2)
    battery = battery_of(firer.ship)
    battery.aim = Aim.HULL
    gun = next(g for g in firer.ship.guns.values() if g.deck == gun_deck and g.side == "starboard")
    mark = Target("x", "her", 0.0, range_m, math.pi / 2, 44.0, 0.0, None, w.ship, None)
    keeper = HITS.damage_of(w.ship)
    at = {s.id: s.at for s in w.ship.extra["crew"].sailors}
    hurt, numbers = [], []
    for i in range(n):
        HITS.resolve_shot(battery, gun, charge, mark, high=False, rng=Fixed(*draws), tick=i)
        hurt += keeper.minute_men
        numbers.append(len(keeper.minute_men))
        for s in keeper.minute_men:
            s.fit, s.hurt, s.wound, s.at = True, "", "", at[s.id]
        keeper.minute_men = []
    return hurt, numbers


def test_truth_7_1072_a_shot_under_water_and_a_gun_struck_tell_the_lot_where_they_struck():
    """Through `resolve_shot` itself: a shot drawn between wind and water hurts nobody at a gun;
    the same shot drawn above it hurts the gun deck's; one that strikes a covered gun hurts that
    deck's people alone."""
    # the hull; amidships; below or above (0.12 of them are below); then the men
    under, _ = shots_at(at_quarters(FRIGATE), (0.1, 0.5, 0.0), 40)
    w = at_quarters(FRIGATE)
    assert len(under) > 30 and not [s for s in under if on_a_gun(w, s)]
    above, _ = shots_at(w, (0.1, 0.5, 0.9), 40)
    assert {on_a_gun(w, s) for s in above} == {"upper", None}
    # the deck (0.55 to 0.80 of the shares); by the after upper gun; on a gun; its carriage only
    guns = [g for g in w.ship.guns.values() if g.deck == "upper"]
    x = min(g.x_m for g in guns) / float(w.ship.hull.length) + 0.5
    struck, _ = shots_at(w, (0.7, x, 0.99, 0.0, 0.99), 60)
    hands = [s for s in struck if not s.post]
    assert len(hands) > 30 and {on_a_gun(w, s) for s in hands} == {"upper"}


def test_truth_7_1072_b_a_gun_struck_with_nobody_at_quarters_hurts_the_people_below():
    """Fired into before the beat, a frigate's gun deck has the watch below about it, and nobody
    of the watch on deck or the quarterdeck is hurt by a shot that strikes a gun there."""
    w = make_world(SEED, FRIGATE, _action_scenario())
    crew = w.ship.extra["crew"]
    on_deck = {s.id for s in crew.on_deck(w.clock.ship_time)}
    hurt = hurt_by(w, 120, 0.0, "gun", deck="upper")
    assert len(hurt) > 60 and not [s for s in hurt if s.id in on_deck or s.post == "captain"]
    hurt = hurt_by(w, 120, 0.0, "deck")
    assert not [s for s in hurt if s.id not in on_deck and s.station is not Station.QUARTERDECK]


def test_truth_7_1073_a_volley_of_musketry_fells_nobody_below():
    """Muskets fired, not the list asked: ten minutes of a frigate's marines' volleys at another
    kept at thirty metres, and every one hit is of her deck, her tops or her upper works."""
    w, enemy = at_quarters(FRIGATE), at_quarters(FRIGATE, SEED + 1)
    quarters_of(w.ship).marines_to_arms()
    SA.musketry_of(w.ship).mode = "volley"
    mark = Target("x", "her", math.pi / 2, 30.0, 0.0, 44.0, 0.0, None, enemy.ship, None)
    rng = w.rng.stream("gunnery")
    billed = {s.id: (s.quarters, on_a_gun(enemy, s)) for s in enemy.ship.extra["crew"].sailors}
    for t in range(1, 601):
        SA.tick(w, w.ship, mark, None, t, rng)
    balls = [s for s in enemy.ship.extra["crew"].sailors if s.hurt]
    assert len(balls) >= 25 and all("musket ball" in s.hurt_how for s in balls)
    for s in balls:
        quarters, deck = billed[s.id]
        assert deck != "upper" and quarters not in ("powder", "carpenter", "surgeon"), s
        assert s.post not in COCKPIT | {"second lieutenant", "third lieutenant"}


def test_truth_7_1077_the_gunnerys_stream_runs_the_same_whoever_of_the_quarterdeck_has_fallen():
    """Four minutes of the same volleys at a frigate with her quarterdeck standing and with every
    one of its people down, others standing on her deck to the end of both: the gunnery's
    stream stands at the same place after both."""
    after, struck = [], []
    for fallen in (False, True):
        w, enemy = at_quarters(FRIGATE), at_quarters(FRIGATE, SEED + 1)
        people = enemy.ship.extra["crew"].sailors
        row = [s for s in people if s.post in ("captain", "first lieutenant", "master")]
        row += [s for s in people if s.quarters == "helm"]
        assert len(row) == 5
        for s in row if fallen else ():
            s.hurt, s.fit = "grave", False
        quarters_of(w.ship).marines_to_arms()
        SA.musketry_of(w.ship).mode = "volley"
        mark = Target("x", "her", math.pi / 2, 30.0, 0.0, 44.0, 0.0, None, enemy.ship, None)
        rng = w.rng.stream("gunnery")
        for t in range(1, 241):
            SA.tick(w, w.ship, mark, None, t, rng)
        after.append(rng.getstate())
        struck.append(sum("musket ball" in s.hurt_how for s in people))
    assert min(struck) >= 20 and after[0] == after[1], struck


def test_truth_7_1074_a_double_shotted_ball_strikes_the_softer_and_is_the_sooner_spent():
    """Seven tenths of a round shot's chance to dismount a gun, and half the men hurt beyond
    twice the double's own point blank, where round shot is not yet spent."""
    # the deck, amidships, no boat, a gun; the dismounting's draw between the two chances: an
    # 18-pound ball on an 18-pounder of the ship's own weight
    w = at_quarters(FRIGATE)
    gun = next(g for g in w.ship.guns.values() if g.deck == "upper")
    p = 0.5 * 18.0 / gun.weight_cwt
    gone = {}
    for charge in (Charge.ROUND, Charge.DOUBLE):
        her = at_quarters(FRIGATE)
        shots_at(her, (0.7, 0.5, 0.99, 0.0, 0.85 * p), 1, charge)
        gone[charge] = sum(g.dismounted for g in her.ship.guns.values())
    assert gone == {Charge.ROUND: 1, Charge.DOUBLE: 0}
    # twice a long 18-pounder's point blank is some 695 m, and eight tenths of it 556: at 620 a
    # draw that hurts a man at the whole mean and none at the half (exp(-1.5) and exp(-0.75))
    draws = (0.1, 0.5, 0.9, 0.9, 0.35, 0.0)
    assert shots_at(w, draws, 1, Charge.ROUND, 620.0)[1] == [1]
    assert shots_at(w, draws, 1, Charge.DOUBLE, 620.0)[1] == [0]


def test_truth_7_1075_a_carronades_two_balls_part_the_sooner_and_a_swivel_takes_one():
    """At a hundred and fifty metres a frigate's 32-pounder carronades put fewer balls aboard a
    round with two shot than with one, where a long 18-pounder's two still pay;
    a swivel ordered double shot loads one round shot."""
    aboard = collections.Counter()
    for charge in (Charge.ROUND, Charge.DOUBLE):
        w = at_quarters(FRIGATE)
        body = FarBody()
        battery, tick = laid_on(w, body, 150.0, charge)
        for g in w.ship.guns.values():
            if g.kind != "carronade":
                g.cast_loose = False
        for t in range(1, 2401):
            tick(t)
        aboard[charge] = body.damage["hits"] / battery.rounds_fired
    assert aboard[Charge.DOUBLE] < 0.95 * aboard[Charge.ROUND], aboard
    cutter = make_world(SEED, "data/ships/privateer-schooner.yaml", _action_scenario())
    quarters_of(cutter.ship).beat(0)
    battery, tick = laid_on(cutter, FarBody(), 5000.0, Charge.DOUBLE)
    for t in range(1, 200):
        tick(t)
    loaded = {(g.kind, g.loaded) for g in cutter.ship.guns.values() if g.loaded}
    assert ("swivel", Charge.ROUND) in loaded and ("carronade", Charge.DOUBLE) in loaded
    assert ("swivel", Charge.DOUBLE) not in loaded


def test_truth_7_1076_topmen_lent_hands_and_the_lieutenants_are_hurt_where_they_are():
    """Aloft a topman's risk is twice another's on deck; a gun's hand lent to the sails is on
    deck and one at the pumps is not; the three-decker's fifth and ninth lieutenants fight on
    deck and her second below it."""
    w = at_quarters(FRIGATE)
    trimmers = [s for s in w.ship.extra["crew"].sailors if s.quarters == "trimmers"]
    tops = [s for s in trimmers if s.station.value.endswith("_top")]
    hurt = collections.Counter(s.id for s in hurt_by(w, 900, 0.0, "rigging"))
    aloft = sum(hurt[s.id] for s in tops) / len(tops)
    others = sum(hurt[s.id] for s in trimmers if s not in tops) / (len(trimmers) - len(tops))
    assert 1.5 < aloft / others < 2.6, (aloft, others)
    hands = [s for s in w.ship.extra["crew"].sailors if on_a_gun(w, s) == "upper"]
    for s in hands[:60]:
        s.at = "a sail evolution"
    for s in hands[60:120]:
        s.at = "pumps"
    ids = {s.id for s in hurt_by(w, 300, 0.0, "rigging")}
    assert ids & {s.id for s in hands[:60]} and not ids & {s.id for s in hands[60:]}
    three = at_quarters(f"{SHIPS}three-decker.yaml")
    posts = {s.post for s in hurt_by(three, 1500, 0.0, "rigging") if s.post}
    assert {"fifth lieutenant", "ninth lieutenant"} <= posts, posts
    assert "second lieutenant" not in posts
