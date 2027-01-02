"""Compose a sailing world: load a ship, attach evolutions, physics and Orders.

This is the one place that knows how the packages fit together (see
docs/dev/M1-WorkPackages.md, "Integration"). Everything else talks to the
World and the Ship through their small interfaces.
"""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any

from freesail import units
from freesail.core.world import Scenario, World
from freesail.ship.graph import Ship
from freesail.ship.loader import load_ship


def attach_systems(ship: Ship) -> Ship:
    """Give a bare Ship its evolution runner, physics stepper and order handler."""
    from freesail.evolutions.runner import Runner

    Runner(ship)  # registers itself as ship.extra["evolutions"]
    return rebind_hooks(ship)


def rebind_hooks(ship: Ship) -> Ship:
    """The ship's two hooks, the stepper and the order handler, from the runner she has
    (`ship.extra["evolutions"]`): given at composition, and again when a world is loaded
    from its checkpoint (`core.replay.read_checkpoint`), since a closure is not state."""
    from freesail.orders import handle as handle_order
    from freesail.physics import integrate

    runner = ship.extra["evolutions"]

    # Package 32e: the free tending of the fore-and-aft sheets (`trim.tend_sheets`, every
    # tick with no hands) is retired; the sheets are worked by orders and evolutions, and
    # the starter book tends them at a cadence.
    def stepper(s: Ship, dt: float, wind: Any) -> None:
        runner.step(s, dt, wind)
        integrate.step(s, dt, wind)

    ship.stepper = stepper
    ship.order_handler = handle_order
    return ship


def make_ship(path: str | Path, scenario: Scenario | None = None) -> Ship:
    # the fit of guns the scenario chose (package 70), else the file's default
    fit = getattr(scenario, "fit", None) if scenario is not None else None
    ship = attach_systems(load_ship(path, fit=fit))
    if scenario is not None:
        if getattr(scenario, "ship_name", None):
            ship.name = str(scenario.ship_name)  # the scenario's name for her (package 74)
        ship.dyn.x = scenario.ship_x
        ship.dyn.y = scenario.ship_y
        ship.dyn.heading = units.wrap_2pi(units.deg_to_rad(scenario.ship_heading_deg))
        ship.dyn.target_heading = ship.dyn.heading
        ship.dyn.u = units.knots_to_ms(scenario.ship_speed_kn)
        ship.dyn.speed = ship.dyn.u
    return ship


def make_world(seed: int, ship_path: str | Path, scenario: Scenario | None = None) -> World:
    scenario = scenario or Scenario()
    world = World(seed=seed, scenario=scenario, ship=make_ship(ship_path, scenario))
    attach_crew(world)
    return world


def _crew_of_her_nation(world: World) -> Any:
    """The crew section her company is mustered from: for a ship put on the sea of a nation, with
    that nation's names (carried fault 527: a British sloop of the corvette's build was commanded
    by Captain Salvador). The file's names where the nation has no list of its own, and for the
    scenario's own ship, whose nation is read from them."""
    from dataclasses import replace

    crew = world.ship.spec.crew
    vessel, parent = getattr(world, "vessel", None), getattr(world, "parent", None)
    if parent is None:
        return crew  # the scenario's own ship, a vessel on the sea as the others are
    if int(world.clock.tick) < int(getattr(parent, "nations_names_from", 0) or 0):
        return crew  # a game played before the rule: her people are those its log names
    names = world.nations.names_list(str(vessel.nation)) if vessel is not None else ""
    return replace(crew, names=names) if names and names != crew.names else crew


def attach_crew(world: World) -> World:
    """Muster the ship's company and attach the watch routine, if the ship file has a crew."""
    ship = world.ship
    if getattr(ship, "spec", None) is not None and ship.spec.crew is not None:
        from freesail.crew import muster
        from freesail.crew.routine import Routine
        from freesail.world.people import no_two_of_a_name, post_watches

        # The muster is a function of the seed, like everything else (spec M3 §2.4).
        stream = world.rng.stream("muster")
        before = stream.getstate()
        ship.extra["crew"] = muster(ship.spec.crew, stream, ship_name=ship.name)
        hers = _crew_of_her_nation(world)
        if hers is not ship.spec.crew:
            # the names alone, by a twin of the same draws: a list of another length moved every
            # draw after it, so that her people's skill was other people's, and her day with it
            twin = random.Random()
            twin.setstate(before)
            named = muster(hers, twin, ship_name=ship.name).sailors
            for one, same in zip(ship.extra["crew"].sailors, named, strict=True):
                one.name = same.name
            no_two_of_a_name(ship.extra["crew"], ship.spec.crew)
        # a merchantman's master and mate: the watch each heads, from her people file (package 75,
        # the lead's ruling 11 of 2026-11-13; `crew.hands.post_watch`), set only where the file
        # gives one, so that every other crew is mustered and pickled as before
        heads = post_watches(ship.spec.source)
        if heads:
            ship.extra["crew"].post_watches = heads
        ship.extra["routine"] = Routine(ship.extra["crew"], world.clock)
        # The watch bill reads the ship's time (spec M3 §3).
        ship.extra["evolutions"].clock = world.clock
    return world


def ship_factory(ship_ref: dict[str, Any], scenario: Scenario) -> Any:
    """For replay: rebuild the ship a save refers to. Point ships return None (the default).

    The crew is mustered from the World's seed, which the ship does not know yet; the
    replay calls `attach_crew` once the World exists (``ship.extra["on_world"]``), so a
    replayed voyage has the same company as the one saved (spec M3 §2.4).
    """
    if ship_ref.get("type") == "file":
        ship = make_ship(ship_ref["path"], scenario)
        ship.extra["on_world"] = attach_crew
        return ship
    return None
