"""The needs' orders (spec M7b §19, §20; package 54).

    eat                       the person eats: at a table where there is one (the cabin,
                              the gunroom, the galley, ashore), else a biscuit and a piece
                              of cheese brought up from the stores
    drink                     at the scuttle-butt on deck, or where he is; his beer when
                              the water is foul or expended
    drink the foul water      the water found foul, drunk all the same: it gripes him
    sleep                     the player turns in below until his next order, an urgent
                              line, or he wakes rested (a model's station turns in with
                              `stand by, asleep below until called`)
    how am I                  his needs in words, and when he last ate, drank and slept
    short allowance           the captain's: the people at half the whole, every man
    whole allowance           alike (the Regulations' Art. III), and back

The first five are a person's own (object `needs`, which every station's domain allows):
the person is the one whose station gives the order (`world.needs.NeedsKeeper.person_of`),
and the answer is his alone, never a line of the log (`core.world.UNLOGGED_KINDS`). The
allowance is the ship's, the captain's to give, and its line says it with the people's
temper (`crew.victuals.set_allowance`).
"""

from __future__ import annotations

from typing import Any

from freesail.orders.errors import OrderError
from freesail.orders.grammar import Order
from freesail.orders.prompt import world_of

__all__ = ["execute"]

Result = tuple[str, str, dict[str, Any]]

# The model's own way to turn in, said when a model's station orders `sleep`.
MODEL_SLEEP_WORDS = (
    "A station turns in with its own stand-by: stand_by('asleep below until called'). You "
    "sleep below until you are called, an urgent line wakes you, and you wake of yourself "
    "when you are rested."
)


def execute(ship: Any, order: Order) -> Result:
    world = world_of(ship)
    verb = order.verb
    if world is None or getattr(world, "needs", None) is None:
        if verb in ("short allowance", "whole allowance"):
            raise OrderError("She keeps no stores to put the people to an allowance of.")
        raise OrderError("Nobody here eats, drinks or sleeps: the ship is not in a world.")
    data: dict[str, Any] = {"verb": verb, "level": 1}
    if verb in ("short allowance", "whole allowance"):
        from freesail.crew import victuals

        text, more = victuals.set_allowance(world, short=verb == "short allowance")
        return "stores.allowance", text, data | more
    actor = str((getattr(ship, "extra", None) or {}).get("order_actor") or "captain")
    in_a_boat = _in_a_boat(world, actor, verb)
    if in_a_boat is not None:
        return "needs.answer", in_a_boat[0], data | {"person": in_a_boat[1]}
    keeper = world.needs
    person, holder = keeper.person_of(actor)
    data["person"] = person.name
    if verb == "go below to the surgeon":
        # package 73 (spec M7 §16a): the holder hurt gives the deck and goes below
        health = getattr(world, "health", None)
        if health is None:
            raise OrderError("There is no surgeon's cockpit in this ship.")
        text = health.go_below_to_the_surgeon(person, holder)
        return "needs.answer", text, data | {"place": person.where}
    if verb == "eat":
        text = keeper.eat(person, holder)
    elif verb == "drink":
        text = keeper.drink(person, holder)
    elif verb == "drink the foul water":
        text = keeper.drink(person, holder, foul_water=True)
    elif verb == "sleep":
        if holder is not None and getattr(holder, "model_name", "") != "the player":
            text = MODEL_SLEEP_WORDS
        else:
            text = keeper.turn_in(person, holder)
    elif verb == "how am i":
        text = keeper.how(person, holder)
    else:
        raise OrderError(f"'{verb}' is not an order of the needs this ship knows.")
    return "needs.answer", text, data


def _in_a_boat(world: Any, actor: str, verb: str) -> tuple[str, str] | None:
    """The needs of one who has gone down into a ship's boat manned as a hull (carried fault 167).
    A boat keeps nobody's needs but her own crew's; whoever went down into her is kept by the ship
    he came from (`NeedsKeeper.minds`). So `how am I` is answered by that ship's keeper, and a meal,
    a drink and a berth are refused in words that say where they are to be had. The words said at
    the boat's prompt were taken as her coxswain's, and it was he that ate. None for a hull that is
    no boat, and for one of the boat's own crew."""
    from freesail.world import movement

    boat = getattr(world, "own", None)
    if boat is None or not movement.is_boat_hull(boat):
        return None
    person = movement.person_of_actor(world, actor)
    if person is None or str(getattr(person, "hull", "") or "") != str(boat.id):
        return None
    home = movement.hull_of(world, str(getattr(person, "home", "") or ""))
    if home is None or home is boat:
        return None
    if verb == "how am i":
        from freesail.api.readings import station_line

        held = movement.harness_of(world, person) or movement.seat_of_person(world, person)
        seat = held[1] if held is not None else None
        said = home.needs.how(person, seat)
        # his own line as the boat says it (where he is, and whose she is), then his needs
        station = seat.station.name if seat is not None else None
        _line, _, rest = said.partition("\n")
        return f"{station_line(world, station, person)}\n{rest}".rstrip(), person.name
    raise OrderError(
        f"You are in {movement.hull_name(boat)}: nothing is served out in a boat, and nobody "
        f"turns in in her. {movement.home_from_the_boat(world, boat, person)}"
    )
