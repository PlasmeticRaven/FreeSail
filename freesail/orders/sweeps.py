"""A ship's own sweeps in the order grammar (package 90, step A7;
docs/design/Design-Ship-Xebec.md §6).

    out sweeps            her sweeps run out and manned, the men lying on them (an evolution:
                          data/evolutions/out_sweeps.yaml); given again with the sweeps out and
                          short of hands, more hands to them
    give way              the full stroke; with the sweeps in, they are got out first
    easy all              half the stroke, the same
    lie on your sweeps    the stroke stopped, the sweeps out and the men at them
    in sweeps             laid in, and the men free (data/evolutions/in_sweeps.yaml)

`give way`, `easy all` and `lie on your sweeps` are the boat's words too (`orders.boat`, which
hands them here on a ship with sweeps), and the law of both is one (`physics/oars.py`). A ship that
carries none is refused in words, as one with no fishing gear is.
"""

from __future__ import annotations

from typing import Any

from freesail.combat.guns import count_words
from freesail.orders.errors import OrderError
from freesail.orders.grammar import Order
from freesail.physics.oars import EASY, FULL, LYING_ON, sweeps_carried

Result = tuple[str, str, dict[str, Any]]

OUT_SWEEPS = "out sweeps"
IN_SWEEPS = "in sweeps"
SWEEP_VERBS = frozenset({OUT_SWEEPS, IN_SWEEPS})
# The strokes, which are the boat's verbs on a ship with sweeps.
STROKES = {"give way": FULL, "easy all": EASY, "lie on your oars": LYING_ON}
# The boat's words that a ship with sweeps takes for them.
BOATS_WORDS = frozenset({*STROKES, "out oars", "boat your oars", "pull for"})
# `out sweeps` said so gets them out and pulls at once.
PULLS = frozenset({"sweep her"})


def execute(ship: Any, order: Order) -> Result:
    """`out sweeps` and `in sweeps`."""
    carries(ship)
    if order.verb == IN_SWEEPS:
        return _in(ship)
    return _out(ship, FULL if order.verb_phrase in PULLS else None)


def by_the_boats_words(ship: Any, verb: str) -> Result:
    """The boat's words on a ship that carries sweeps: her oars are her sweeps."""
    if verb == "pull for":
        raise OrderError(
            "'Pull for' is the boat's order. Under her sweeps a ship is steered as she always is: "
            "'steer' a course, and 'give way'."
        )
    if verb == "out oars":
        return _out(ship, None)
    if verb == "boat your oars":
        return _in(ship)
    return stroke(ship, verb)


def stroke(ship: Any, verb: str) -> Result:
    """`give way`, `easy all` and `lie on your sweeps` on a ship that carries sweeps."""
    from freesail.evolutions import sweep_scripts as S

    sweeps, pull = ship.extra.get("sweeps"), STROKES[verb]
    work = _in_hand(ship)
    if work is not None and work.evo.id == "in_sweeps":
        raise OrderError("The hands are laying the sweeps in; belay that first, or wait for it.")
    if sweeps is None or not sweeps.out:
        if work is not None:
            work.script.params["stroke"] = pull
            how = "lie on them" if pull <= LYING_ON else "give way" if pull >= FULL else "pull easy"
            return "ship.sweeps", f"The hands will {how} as the sweeps are out.", _data(ship)
        if pull <= LYING_ON:
            raise OrderError("The sweeps are in; 'out sweeps' gets them out.")
        return _out(ship, pull)
    if pull > LYING_ON:
        if why := S.not_now(ship):
            raise OrderError(f"The sweeps are no help: {why}.")
        if sweeps.manned <= 0 and not S.man_them(ship):
            raise OrderError("There is nobody at the sweeps, and no hand on deck to spare.")
    sweeps.stroke = pull
    said = {FULL: "Give way together", EASY: "Easy all", LYING_ON: "Lie on your sweeps"}[pull]
    return "ship.sweeps", f"{said}: {S.state_words(ship)}.", _data(ship)


def _out(ship: Any, pull: float | None) -> Result:
    from freesail.evolutions import sweep_scripts as S
    from freesail.orders.verbs import runner_of

    sweeps, work = ship.extra.get("sweeps"), _in_hand(ship)
    if work is not None:
        doing = (
            "getting the sweeps out already"
            if work.evo.id == "out_sweeps"
            else ("laying the sweeps in; belay that first, or wait for it")
        )
        raise OrderError(f"The hands are {doing}.")
    if sweeps is not None and sweeps.out:
        if pull is not None:
            return stroke(ship, "give way")
        if why := S.not_now(ship, to_pull=False):
            raise OrderError(f"The sweeps are out already, and no help: {why}.")
        came = S.man_them(ship)
        if not came:
            short = sweeps.manned < sweeps.number
            why = "and there is no hand on deck to spare" if short else "and all manned"
            raise OrderError(f"The sweeps are out already, {why}.")
        said = f"{count_words(came)} hand{'s' if came != 1 else ''} more to the sweeps"
        return "ship.sweeps", f"{said[:1].upper()}{said[1:]}: {S.state_words(ship)}.", _data(ship)
    if why := S.not_now(ship, pull is not None):
        raise OrderError(f"The sweeps would be no help: {why}.")
    params = {} if pull is None else {"stroke": pull}
    return _start(ship, runner_of(ship), "out_sweeps", params)


def _in(ship: Any) -> Result:
    from freesail.orders.verbs import runner_of

    sweeps, work = ship.extra.get("sweeps"), _in_hand(ship)
    if work is not None and work.evo.id == "in_sweeps":
        raise OrderError("The hands are laying the sweeps in already.")
    if work is not None:
        raise OrderError("The hands are getting the sweeps out; 'belay the sweeps' stops them.")
    if sweeps is None or not sweeps.out:
        raise OrderError("The sweeps are in already.")
    return _start(ship, runner_of(ship), "in_sweeps", {})


def _start(ship: Any, runner: Any, evo: str, params: dict[str, Any]) -> Result:
    text = runner.start(ship, evo, "her", params)
    return (
        "evolution.started",
        text,
        {
            "verb": evo.replace("_", " "),
            "level": 1,
            "subjects": ["her"],
            "evolutions": [{"evolution": evo, "subject": "her", "params": params}],
            "failed": [],
        },
    )


def _in_hand(ship: Any) -> Any:
    """Her sweeps being got out or laid in now, or waiting to be; None."""
    runner = (getattr(ship, "extra", None) or {}).get("evolutions")
    return next(
        (i for i in getattr(runner, "instances", ()) if i.evo.id in ("out_sweeps", "in_sweeps")),
        None,
    )


def carries(ship: Any) -> None:
    if sweeps_carried(ship) > 0:
        return
    spec = getattr(ship, "spec", None)
    if getattr(spec, "oars", None) is not None:
        raise OrderError("She carries no sweeps: a boat pulls her oars ('give way').")
    if getattr(getattr(spec, "sweeps", None), "number", 0) > 0:
        raise OrderError("She carries no sweeps as she is now fitted.")
    raise OrderError("She carries no sweeps.")


def _data(ship: Any) -> dict[str, Any]:
    from freesail.evolutions.sweep_scripts import men_at

    sweeps = ship.extra["sweeps"] if "sweeps" in ship.extra else None
    return {
        "sweeps": int(sweeps.manned) if sweeps else 0,
        "of": sweeps_carried(ship),
        "men": len(men_at(ship)),
        "out": bool(sweeps and sweeps.out),
        "stroke": float(sweeps.stroke) if sweeps else 0.0,
        "hours": round(float(sweeps.hours), 2) if sweeps else 0.0,
    }
