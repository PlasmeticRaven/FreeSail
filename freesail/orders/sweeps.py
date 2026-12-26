"""A ship's own sweeps in the order grammar (package 90, the lead's nudge 180, X5): `out sweeps`
and `in sweeps`, with their synonyms (`data/vocabulary.yaml`), known and refused in words.

A player who knows the xebec carries sixteen sweeps was told "'out sweeps' is not an order this
ship understands. An order begins with a verb such as set, take in, ..." and sent hunting
through verbs (her report §15.2). The orders are now the grammar's, and each is refused as a
seaman would say it: what she carries, read from her file (`ShipSpec.sweeps` and her fit's own
`sweeps`), that they are kept lashed inboard, and what she does instead (the lead's nudge 303,
should 5; the words offered by the xebec's builder). No reason is given, for none would be true:
her people's bill has men at the sweeps. A ship that files none is told she carries none, as one
with no fishing gear or no marines is (`orders.fishing`, `orders.fight`). No sweep is worked, no
man is called and nothing of hers changes: step A7 builds the thrust, the men and the orders'
work (Design-Package90-Engine.md §5), and these words are replaced by it.
"""

from __future__ import annotations

from typing import Any

from freesail.combat.guns import count_words
from freesail.orders.errors import OrderError
from freesail.orders.grammar import Order

# The orders of the sweeps the grammar knows (`data/vocabulary.yaml`), handed here by
# `verbs.execute`. A7's `give way` and `easy all` are a boat's orders today, and stay so.
OUT_SWEEPS = "out sweeps"
IN_SWEEPS = "in sweeps"
SWEEP_VERBS = frozenset({OUT_SWEEPS, IN_SWEEPS})

# What a ship with sweeps is told: they are not worked, and what she does meanwhile.
KEPT_INBOARD = "kept lashed inboard this cruise; in a calm she lies at her drift till a wind comes"


def sweeps_carried(ship: Any) -> int:
    """The sweeps she carries as she is fitted: her fit's own number where the file has fits
    (`FitSpec.sweeps`, none on a fit that lists none), the `sweeps:` section's where it has
    none; none where the file has no `sweeps:`."""
    spec = getattr(ship, "spec", None)
    section = getattr(spec, "sweeps", None)
    if section is None:
        return 0
    fit = getattr(ship, "fit_spec", None)
    if fit is not None:
        return int(fit.sweeps or 0)
    return int(section.number)


def execute(ship: Any, order: Order) -> tuple[str, str, dict[str, Any]]:
    """`out sweeps` and `in sweeps`, refused in words: always an `OrderError`."""
    n = sweeps_carried(ship)
    if n <= 0:
        spec = getattr(ship, "spec", None)
        if getattr(spec, "oars", None) is not None:
            raise OrderError("She carries no sweeps: a boat pulls her oars ('give way').")
        if getattr(ship, "fit", None) and getattr(spec, "sweeps", None) is not None:
            raise OrderError("She carries no sweeps as she is now fitted.")
        raise OrderError("She carries no sweeps.")
    men = int(ship.spec.sweeps.men_each)
    raise OrderError(
        f"Her {count_words(n)} sweeps, {count_words(men)} men to each, are {KEPT_INBOARD}."
    )
