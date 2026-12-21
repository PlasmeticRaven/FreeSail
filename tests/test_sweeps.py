"""Package 90, the lead's nudge 180 (X5): a ship's sweeps, known to the order grammar and refused
in words.

`out sweeps` and `in sweeps`, with their synonyms (`data/vocabulary.yaml`), are orders the ship
knows (`orders/sweeps.py`). Working the sweeps is step A7's, so each is refused as the game
refuses a thing a ship holds and cannot yet work, naming what she carries; a ship that files none
is told she carries none, a boat that she pulls her oars. Nothing of hers changes.

Her shape is `tests/test_lateen_gale.py`'s (`xebec_shape_doc`): the xebec probe with sixteen
sweeps, three men to each, on her file and her fit, as the xebec's own file has them.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest
from rig_fixtures import write_ship

from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.orders.vocabulary import load_vocabulary
from tests.test_lateen_gale import xebec_shape_doc

VOCAB = load_vocabulary()
OUT_FORMS = ("out sweeps", *VOCAB.verbs["out sweeps"].synonyms)
IN_FORMS = ("in sweeps", *VOCAB.verbs["in sweeps"].synonyms)
NOT_YET = (
    "working them is not yet in the game, and in a calm she lies at her drift as any sailing "
    "ship does."
)
CARRIED = "sixteen sweeps, three men to each"


def _world(path):
    return make_world(7, path, Scenario(wind_from_deg=0.0, wind_speed_kn=1.0))


@pytest.fixture(scope="module")
def shape_file(tmp_path_factory) -> Path:
    return write_ship(xebec_shape_doc(), tmp_path_factory.mktemp("xebec-shape"), "xebec-shape")


def test_the_grammar_knows_the_sweeps_orders_by_the_forms_the_practice_takes():
    """The forms: `out sweeps` and `in sweeps`, and the nudge's own words among their synonyms."""
    assert {"out the sweeps", "man the sweeps", "get out the sweeps", "sweep her"} <= set(OUT_FORMS)
    assert {"in the sweeps", "lay in the sweeps"} <= set(IN_FORMS)


@pytest.mark.parametrize("order", OUT_FORMS + IN_FORMS)
def test_a_ship_with_sweeps_is_refused_them_in_words_naming_them(shape_file, order):
    """The truth of X5's words: each form refused, saying what she carries and that working them
    is not yet in the game; the refusal its one line, and no work begun."""
    world = _world(shape_file)
    n0 = len(world.log.all())
    result = world.submit(order)
    assert result.kind == "order.rejected"
    if order in IN_FORMS:
        said = f"Her {CARRIED}, are inboard: {NOT_YET}"
    else:
        said = f"She carries {CARRIED}, but {NOT_YET}"
    assert result.text == f"Order not carried out ('{order}'): {said}"
    world.run(30)
    assert [e.kind for e in world.log.all()[n0:] if e.kind != "clock.bell"] == ["order.rejected"]


def test_a_fit_that_ships_no_sweeps_says_so(tmp_path):
    """Her file with sweeps, her fit with none: she carries none as she is fitted."""
    doc = xebec_shape_doc()
    for fit in doc["armament"]["fits"].values():
        del fit["sweeps"]
    fit_name = next(iter(doc["armament"]["fits"]))
    result = _world(write_ship(doc, tmp_path, "no-sweeps")).submit("out sweeps")
    assert result.text == (
        "Order not carried out ('out sweeps'): She carries no sweeps as she is fitted: her fit "
        f"'{fit_name}' lists none."
    )


# The committed files that list sweeps, and what each says to `out sweeps` until they are worked
# (step A7): the xebec's, sixteen (package 90, her builder, her files on the tree; old: none). Her
# trader, on the same hull, lists none.
CARRIES_SWEEPS = {
    "xebec": (
        "She carries sixteen sweeps, three men to each, but working them is not yet in the game, "
        "and in a calm she lies at her drift as any sailing ship does."
    ),
}


@pytest.mark.parametrize("path", sorted(Path("data/ships").glob("*.yaml")), ids=lambda p: p.stem)
def test_every_committed_ship_says_what_sweeps_she_carries(path):
    """The truth of 'carries none': every committed file that lists no sweeps says so, a boat that
    she pulls her oars; and a file that lists them (`CARRIES_SWEEPS`, the xebec's) says what she
    carries and that working them is not yet in the game. Renamed when her two files reached the
    tree (her builder; old: "test_every_committed_ship_says_she_carries_none", untrue with hers on
    it)."""
    world = _world(path)
    result = world.submit("out sweeps")
    assert result.kind == "order.rejected"
    assert (world.ship.spec.sweeps is not None) == (path.stem in CARRIES_SWEEPS), path
    if path.stem in CARRIES_SWEEPS:
        said = CARRIES_SWEEPS[path.stem]
    elif getattr(world.ship.spec, "oars", None) is not None:
        said = "She carries no sweeps: a boat pulls her oars ('give way')."
    else:
        said = "She carries no sweeps: her file lists none."
    assert result.text == f"Order not carried out ('out sweeps'): {said}"


def test_sweeps_of_none_with_no_fit_say_her_file_lists_none():
    """The reader's minor finding on the words' hash: a `sweeps:` section of none with no fit says
    her file lists none, as a file with no section does. Before, it was told "She carries no sweeps
    as she is fitted: her fit '' lists none.", naming a fit she has not. No file the game loads
    reaches it today (the schema refuses sweeps of none: "the sweeps want a number, the men at
    each, a thrust, a power and hours over nought"), so the order's own reading is given a ship that
    has it."""
    from types import SimpleNamespace

    from freesail.orders import sweeps
    from freesail.orders.grammar import parse
    from freesail.ship.stub import OrderError

    world = _world(write_ship(xebec_shape_doc(), Path(tempfile.mkdtemp()), "filed-none"))
    order = parse(world.ship, "out sweeps", VOCAB)
    ship = SimpleNamespace(
        spec=SimpleNamespace(sweeps=SimpleNamespace(number=0), oars=None),
        fit=None,
        fit_spec=None,
    )
    with pytest.raises(OrderError) as refused:
        sweeps.execute(ship, order)
    assert str(refused.value) == "She carries no sweeps: her file lists none."
