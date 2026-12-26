"""Truth 7-908 e (carried fault 142): a boarded ship's checkpoint is read back, mid-fight
and after it, and sails on the same.

The fight on deck (`combat.boarding.Fight`) is one object in both ships' `extra`, kept
there when the fight is over. It held both Ships and both worlds, a hull's façade among
them, and was in no checkpoint of the census: from a game's first boarding no checkpoint
of it was read back. It is plain data now (the two ships by their ids), admitted to the
checkpoint by its tool (`tools/checkpoint_names.py --write`), and the census holds a
boarding (`boarding_world`).
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from freesail.combat import boarding as B
from freesail.core import replay

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import checkpoint_names as C  # noqa: E402


def digests(world: Any) -> dict[str, str]:
    """The log's digest of the World and of each of its hulls, by her id."""
    out = {"": world.log.digest()}
    for hid, hull in (world.__dict__.get("hulls") or {}).items():
        out[str(hid)] = hull.log.digest()
    return out


def fight_state(world: Any) -> tuple[Any, ...]:
    """The fight as both ships hold it: its count, its sides by id and as each ship's
    reading says them, and whether the two ships hold one fight."""
    f = B.fight_of(world.ship)
    assert f is not None
    hers = next(h.ship for hid, h in world.__dict__["hulls"].items() if hid == f.defender_id)
    return (
        B.fight_of(hers) is f,
        f.attacker_id,
        f.defender_id,
        f.round,
        f.over,
        f.lost_attack,
        f.lost_defence,
        # the sides by the ids alone, not by `side_of`: the attacker the World's hull of the
        # first id, the defender of the second
        world.__dict__["hulls"][f.attacker_id].ship is world.ship,
        world.__dict__["hulls"][f.defender_id].ship is hers,
        # and as each ship's reading says them (`describe`, by `side_of`; the truths 7-908 f
        # and g below hold its outcomes to the trunk's, whose fight held both ships)
        B.describe(world, world.ship)["fight"]["side"],
        B.describe(world, hers)["fight"]["side"],
    )


def read_back_and_sail_on(world: Any, path: Path) -> Any:
    """The checkpoint written and read back: every hull's log the play's, the fight as it
    stood, and both the same again after ten minutes sailed on."""
    replay.write_checkpoint(world, path)
    _, again = replay.read_checkpoint(path)  # refused on the trunk: Fight not admitted
    assert digests(again) == digests(world)
    assert fight_state(again) == fight_state(world)
    world.run(600)
    again.run(600)
    assert digests(again) == digests(world)
    assert fight_state(again) == fight_state(world)
    return again


def test_truth_7_908_e_a_boarded_ships_checkpoint_is_read_back_mid_fight_and_after(tmp_path):
    # mid-fight: the boarders on her deck, a round fought and the fight not over
    world = C.boarding_world(rounds=1)
    f = B.fight_of(world.ship)
    assert f is not None and f.round >= 1 and not f.over, f
    assert fight_state(world)[0]  # one fight, held by both ships
    assert fight_state(world)[-4:] == (True, True, "attacker", "defender")
    read_back_and_sail_on(world, tmp_path / "mid.checkpoint")
    # after it: ten minutes on the fight is decided (a French frigate at her own temper
    # holds, truth 7-181a), and the Fight is kept on both ships
    f = B.fight_of(world.ship)
    assert f is not None and f.over, (f.round, f.over)
    read_back_and_sail_on(world, tmp_path / "after.checkpoint")


# -- truths 7-908 f and g: the sides whichever hull the drivers follow ---------------------
#
# The fight finds its two ships by their ids. A hull's view of the sea (`HullView`) lacks
# her own body, so a fight looked up there while the drivers followed one of its ships lost
# that side: it took both ships for the defender, or crashed (the reader of carried fault
# 142). The figures pinned below are the trunk's at 30f89cf0, whose fight held both Ships
# and so could not lose a side: the same scene on the same seed must come out the same.


def _scene(far: bool) -> tuple[Any, Any, Any]:
    """The frigate, and a French frigate crewed with her company at quarters; with `far`,
    a British frigate crewed ten metres off the French one's beam, both two kilometres off
    the player's, and without, the player's ship ten metres off. Returns the World, the
    French frigate's hull and her neighbour's (the player's own without `far`)."""
    import math
    from datetime import datetime

    from freesail.api.session import make_world
    from freesail.core.world import Scenario
    from freesail.world import crews
    from freesail.world.geo import destination
    from freesail.world.ships import vessel_from_spec

    world = make_world(
        7,
        str(ROOT / "data" / "ships" / "frigate-36.yaml"),
        Scenario(
            start_time=datetime(1805, 6, 12, 10, 0),
            wind_from_deg=270.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 49.8, "lon_deg": -5.3},
            region="channel-west",
            ports=["falmouth", "plymouth", "brest"],
            nation="britain",
            ship_heading_deg=180.0,
            ship_speed_kn=0.0,
        ),
    )
    if not far:
        world.submit("beat to quarters")
        world.run(5)
    heading = math.degrees(float(world.ship.heading))
    first = destination(world.position, heading + 90.0, 2000.0 if far else 10.0)
    ships = [("Medusa", "france", first)]
    if far:
        ships.append(("Sparrow", "britain", destination(first, heading + 90.0, 10.0)))
    hulls = []
    for name, nation, at in ships:
        world.vessels.serial += 1
        spec = {
            "description": "frigate",
            "name": name,
            "nation": nation,
            "position": at,
            "goal": "bound for 48 30 N 5 18 W",
            "intent": "bound for 48 30 N 5 18 W",
        }
        vessel = vessel_from_spec(world, spec, world.vessels.serial)
        vessel.plan = [("lie_to", math.inf)]
        vessel.sail_state = "lying to"
        world.vessels.add(vessel)
        hull = crews.promote(world, vessel)
        hull.captain.state = "engaging"
        hull.ship.dyn.heading = float(world.ship.heading)
        hull.captain.aside = True
        hull.submit("beat to quarters")
        hulls.append(hull)
    if not far:
        world.submit("hold your fire")
    world.run(65)
    side = "starboard" if far else "port"
    for order, then in (
        (f"engage her to {side}", 0),
        ("grapple her", 0),
        ("serve out the small arms", 400),
        ("boarders away", 60),
    ):
        hulls[0].submit(order)
        world.run(then)
    return world, hulls[0], hulls[1] if far else world.players


def _sides(world: Any, attacker: Any, defender: Any) -> tuple[str, str]:
    """The sides as each ship's reading says them, `side_of`'s; the ids are checked apart."""
    return (
        B.describe(world, attacker.ship)["fight"]["side"],
        B.describe(world, defender.ship)["fight"]["side"],
    )


def test_truth_7_908_f_boarded_by_the_hull_the_drivers_follow_the_sides_hold():
    world, medusa, ours = _scene(far=False)
    f = B.fight_of(ours.ship)
    assert f is not None and (f.attacker_id, f.defender_id) == (medusa.id, ours.id)
    world.follow("Medusa")
    assert _sides(world, medusa, ours) == ("attacker", "defender")
    # the word given in the followed hull, hers: her boarders recalled, the fight repulsed
    said = world.submit("cast off the grapnels")
    assert said.kind == "ship.cast_off", said.text
    assert said.text.startswith("The boarders are recalled over the side"), said.text
    world.run(300)
    assert (f.round, f.over, f.lost_attack, f.lost_defence) == (1, "repulsed", 17, 4)


def test_truth_7_908_g_two_far_hulls_fight_as_on_the_trunk_whichever_the_drivers_follow():
    # package 149: the Medusa's guns hurt fourteen of the Sparrow's before the boarders are away,
    # as they did before it and at the same ticks, but other people of her (by lot where the shot
    # struck, not the nearest guns' crews), so that another company meets them; the fight on deck
    # is untouched.
    # Before it: (5, 29, 42), Medusa (5, 32, 44) and Sparrow (7, 44, 53), carried each.
    pins = {None: (4, "carried", 25, 33), "Medusa": (4, "carried", 29, 36)}
    pins["Sparrow"] = (6, "carried", 35, 41)
    for follow, pinned in pins.items():
        world, medusa, sparrow = _scene(far=True)
        f = B.fight_of(medusa.ship)
        assert f is not None and (f.attacker_id, f.defender_id) == (medusa.id, sparrow.id)
        if follow is not None:
            world.follow(follow)
        assert _sides(world, medusa, sparrow) == ("attacker", "defender"), follow
        world.run(600)
        assert (f.round, f.over, f.lost_attack, f.lost_defence) == pinned, follow
        assert _sides(world, medusa, sparrow) == ("attacker", "defender"), follow
