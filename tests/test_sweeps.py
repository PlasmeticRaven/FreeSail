"""Package 90, step A7 (X5): a ship's own sweeps, got out, pulled, kept manned and laid in.

`out sweeps` and `in sweeps`, with their synonyms (`data/vocabulary.yaml`), and the boat's words for
the stroke, on a ship whose file and fit carry sweeps (`orders/sweeps.py`,
`evolutions/sweep_scripts.py`). The thrust and the men's tiring are the boats' law
(`physics/oars.py`), tested as the boats' is. A ship that files none is told she carries none, a
boat that she pulls her oars.

The xebec's own file is used, sixteen sweeps of three men; and her shape from
`tests/test_lateen_gale.py` (`xebec_shape_doc`) where a file is altered. Until A7 each order was
refused, and the refusals are named here as old.
"""

from __future__ import annotations

import tempfile
from datetime import datetime
from pathlib import Path

import pytest
from rig_fixtures import write_ship

from freesail import units
from freesail.api import queries
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions import sweep_scripts as S
from freesail.orders.vocabulary import load_vocabulary
from tests.test_lateen_gale import xebec_shape_doc

VOCAB = load_vocabulary()
OUT_FORMS = ("out sweeps", *VOCAB.verbs["out sweeps"].synonyms)
IN_FORMS = ("in sweeps", *VOCAB.verbs["in sweeps"].synonyms)
XEBEC = Path("data/ships/xebec.yaml")
LYING = "Her sixteen sweeps out, three men to each, lying on their sweeps: 'give way' pulls her."
PULLED = "Her sixteen sweeps out, three men to each, giving way together."


def _world(path=XEBEC, knots: float = 0.0):
    """In the forenoon watch, the idlers on deck."""
    at_ten = datetime(1805, 6, 1, 10, 0)
    sc = Scenario(wind_from_deg=0.0, wind_speed_kn=knots, start_time=at_ten)
    return make_world(7, path, sc)


def _said(world, kind: str = "ship.sweeps", since: int = 0) -> list[str]:
    return [e.text for e in list(world.log)[since:] if e.kind == kind]


def _sweeps(world):
    return world.ship.extra["sweeps"]


@pytest.fixture(scope="module")
def pulled_file(tmp_path_factory) -> Path:
    """The xebec in a flat calm, ten minutes at her sweeps."""
    world = _world()
    world.submit("sweep her")
    world.run(600)
    return replay.write_checkpoint(world, tmp_path_factory.mktemp("sweeps") / "pulled.checkpoint")


@pytest.fixture
def pulled(pulled_file):
    return replay.read_checkpoint(pulled_file)[1]


# -- the words ------------------------------------------------------------------------------------


def test_the_grammar_knows_the_sweeps_orders_by_the_forms_the_practice_takes():
    """The forms: `out sweeps` and `in sweeps`, the nudge's own words among their synonyms, and
    `ship the sweeps`, which was no order at all (nudge 888)."""
    assert {"out the sweeps", "man the sweeps", "get out the sweeps", "sweep her"} <= set(OUT_FORMS)
    assert {"ship the sweeps", "get the sweeps out", "sweeps out"} <= set(OUT_FORMS)
    assert {"in the sweeps", "lay in the sweeps", "unship the sweeps"} <= set(IN_FORMS)


@pytest.mark.parametrize("order", OUT_FORMS)
def test_every_form_gets_her_sweeps_out_and_manned(order):
    """Old, until A7: "Her sixteen sweeps, three men to each, are kept lashed inboard this cruise;
    in a calm she lies at her drift till a wind comes." """
    world = _world()
    assert world.submit(order).kind == "order.accepted"
    world.run(200)
    sweeps = _sweeps(world)
    assert sweeps.out and sweeps.manned == 16 and len(S.men_at(world.ship)) == 48
    assert _said(world) == [PULLED if order == "sweep her" else LYING]


@pytest.mark.parametrize("order", IN_FORMS)
def test_every_form_lays_her_sweeps_in_and_frees_the_men(pulled, order):
    """Old, until A7: the same refusal as the sweeps out. The stroke stops at the order."""
    assert pulled.submit(order).kind == "order.accepted"
    pulled.run(2)
    assert _sweeps(pulled).stroke == 0.0
    pulled.run(120)
    assert not _sweeps(pulled).out and not S.men_at(pulled.ship)
    assert _said(pulled)[-1] == "The sweeps are in and lashed, and the men at them free."
    again = pulled.submit(order)
    assert again.text == f"Order not carried out ('{order}'): The sweeps are in already."


def test_the_boats_words_for_the_stroke_are_hers():
    """`give way` with the sweeps in gets them out and pulls; `easy all`, `lie on your sweeps`. Old:
    "'give way' is the boat's order: this hull has no oars. ..." """
    world = _world()
    assert world.submit("lie on your sweeps").text.endswith(
        "The sweeps are in; 'out sweeps' gets them out."
    )
    assert world.submit("give way").kind == "order.accepted"
    world.run(200)
    assert _said(world) == [PULLED] and _sweeps(world).stroke == 1.0
    world.submit("easy all")
    assert _sweeps(world).stroke == 0.5
    world.submit("lie on your sweeps")
    assert _sweeps(world).stroke == 0.0 and len(S.men_at(world.ship)) == 48
    assert "'steer' a course, and 'give way'" in world.submit("pull for the shore").text


def test_the_sweeps_got_out_may_be_belayed_and_laid_in_likewise(pulled):
    """`belay the sweeps`: half out they go in again, half in they stay out."""
    world = _world()
    world.submit("out sweeps")
    world.run(30)
    assert world.submit("belay the sweeps").kind != "order.rejected"
    world.run(5)
    assert not S.men_at(world.ship) and "sweeps laid in again" in _said(world, "work.belayed")[0]
    pulled.submit("in sweeps")
    pulled.run(30)
    pulled.submit("belay the sweeps")
    pulled.run(5)
    assert _sweeps(pulled).out and len(S.men_at(pulled.ship)) == 48


# -- who carries them -----------------------------------------------------------------------------


def test_a_fit_that_ships_no_sweeps_says_so(tmp_path):
    """Her file with sweeps, her fit with none: she carries none as she is fitted. Old: "She
    carries no sweeps as she is fitted: her fit '...' lists none." """
    doc = xebec_shape_doc()
    for fit in doc["armament"]["fits"].values():
        del fit["sweeps"]
    world = _world(write_ship(doc, tmp_path, "no-sweeps"))
    assert world.submit("out sweeps").text == (
        "Order not carried out ('out sweeps'): She carries no sweeps as she is now fitted."
    )
    assert "sweeps" not in queries.snapshot(world)


# The committed files that carry sweeps: the xebec's, sixteen. Her trader, on the same hull, lists
# none.
CARRIES_SWEEPS = {"xebec": 16}


@pytest.mark.parametrize("path", sorted(Path("data/ships").glob("*.yaml")), ids=lambda p: p.stem)
def test_every_committed_ship_says_what_sweeps_she_carries(path):
    """The truth of 'carries none': every committed file that lists no sweeps says so, a boat that
    she pulls her oars; and a file that lists them (`CARRIES_SWEEPS`) gets them out, and is served
    them for the views under a name of their own, never a boat's `oars`. Old, until A7: the xebec
    refused it with the words that they were kept lashed inboard this cruise."""
    world = _world(path)
    result = world.submit("out sweeps")
    snapshot = queries.snapshot(world)
    assert (world.ship.spec.sweeps is not None) == (path.stem in CARRIES_SWEEPS), path
    if path.stem in CARRIES_SWEEPS:
        assert result.kind == "order.accepted"
        assert snapshot["sweeps"]["number"] == CARRIES_SWEEPS[path.stem]
        assert "oars" not in snapshot
        return
    assert result.kind == "order.rejected" and "sweeps" not in snapshot
    boat = getattr(world.ship.spec, "oars", None) is not None
    said = ": a boat pulls her oars ('give way')." if boat else "."
    assert result.text == f"Order not carried out ('out sweeps'): She carries no sweeps{said}"


def test_sweeps_of_none_with_no_fit_say_she_carries_none():
    """The reader's minor finding on the words' hash: a `sweeps:` section of none with no fit says
    she carries none, as a file with no section does. Before, it was told "She carries no sweeps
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
    assert str(refused.value) == "She carries no sweeps."


# -- what moves her -------------------------------------------------------------------------------


def test_a_sweep_is_the_boats_oar_with_its_men_and_no_law_of_its_own():
    """One law: each sweep an `Oars` oar of `men_each` men's pull and power, its thrust
    `oar_thrust`'s, its tiring `fatigue`'s."""
    from freesail.physics.oars import Oars, oar_thrust, sweeps_of

    ship = _world().ship
    sweeps = sweeps_of(ship)
    assert isinstance(sweeps, Oars) and (sweeps.number, sweeps.tiring_h) == (16, 3.0)
    assert (sweeps.thrust_n, sweeps.power_w) == (150.0, 180.0)
    assert oar_thrust(sweeps, 1.0) == 0.0  # laid in
    sweeps.out, sweeps.manned, sweeps.stroke = True, 16, 1.0
    assert oar_thrust(sweeps, 1.2) == pytest.approx(16 * 150.0)
    assert oar_thrust(sweeps, 1.5) == pytest.approx(16 * 180.0 / 1.5)
    sweeps.hours = 3.0
    assert oar_thrust(sweeps, 1.5) == pytest.approx(8 * 180.0 / 1.5)


def test_pulled_through_a_calm_she_is_steered_where_she_is_told_and_never_said_aback(pulled):
    """A course anywhere in a calm is the helm's, with the sails set or in; the sails against the
    masts in the air of her own way take nothing from her and are not said. Old, first played: "she
    will be taken aback", and "she has lost what way she had" at two knots."""
    pulled.submit("set plain sail")
    pulled.run(900)
    heading = (units.rad_to_deg(pulled.ship.dyn.heading) + 180.0) % 360.0
    said = pulled.submit(f"steer {heading:.0f}")
    assert said.kind == "helm.order" and "aback" not in said.text
    pulled.run(1200)
    turned = units.rad_to_deg(pulled.ship.dyn.heading) - heading
    assert abs((turned + 180.0) % 360.0 - 180.0) < 5.0
    assert units.ms_to_knots(pulled.ship.dyn.u) > 1.5
    assert not [e for e in pulled.log if e.kind == "ship.aback"]


def test_a_breeze_outruns_the_sweeps_and_they_are_refused_in_it():
    """With more way than sweeps can give the men lie on them, and say so once; got out again, or
    in a fresh breeze, they are refused with the reason."""
    world = _world()
    world.submit("sweep her")
    world.run(200)
    world.ship.dyn.u = units.knots_to_ms(6.0)
    world.run(3)
    assert _said(world)[-1] == "She outruns her sweeps, and the men lie on them."
    assert _sweeps(world).stroke == 0.0
    fresh = _world(knots=20.0)
    fresh.run(5)
    assert fresh.submit("out sweeps").text == (
        "Order not carried out ('out sweeps'): The sweeps would be no help: it blows too fresh, "
        "and the sea would not let them be worked."
    )


# -- the men --------------------------------------------------------------------------------------


def test_the_men_at_the_sweeps_are_short_from_the_sails_and_the_deck_is_told(pulled):
    """Forty-eight of her watch at the sweeps: the foresail has nine hands, and the line says where
    the rest are."""
    n = len(pulled.log)
    pulled.submit("set the foresail")
    pulled.run(5)
    assert _said(pulled, "evolution.short_handed", n) == [
        "Only nine hands to the foresail; the rest are at the sweeps."
    ]
    assert len(S.men_at(pulled.ship)) == 48


def test_at_quarters_the_guns_have_their_men_and_the_sweeps_what_is_left(pulled):
    """`beat to quarters` with the sweeps out: every man of a gun's crew goes to it, the sweeps keep
    what the guns can spare, and the deck is told both; secured, `man the sweeps` fills them."""
    ship, n = pulled.ship, len(pulled.log)
    pulled.submit("beat to quarters")
    pulled.run(180)
    quarters = ship.extra["quarters"]
    assert not [s for s in S.men_at(ship) if quarters.crews.get(s.quarters) is not None]
    assert all(c.hands for c in quarters.crews.values())
    sweeps = _sweeps(pulled)
    assert 0 < sweeps.manned < 16 and len(S.men_at(ship)) == 3 * sweeps.manned
    (line,) = _said(pulled, since=n)
    assert "go from the sweeps to their guns" in line and "of her sixteen sweeps manned" in line
    pulled.submit("secure the guns")
    pulled.run(300)
    assert "hands more to the sweeps" in pulled.submit("man the sweeps").text
    assert _sweeps(pulled).manned == 16


def test_sweeps_ordered_at_quarters_rob_no_gun():
    """Got out at quarters, they are manned from the hands the guns leave."""
    world = _world()
    world.submit("beat to quarters")
    world.run(240)
    crews = world.ship.extra["quarters"].crews
    before = {k: len(c.hands) for k, c in crews.items()}
    assert world.submit("sweep her").kind == "order.accepted"
    world.run(240)
    assert {k: len(c.hands) for k, c in crews.items()} == before
    assert _sweeps(world).out and 0 < _sweeps(world).manned < 16


def test_the_watch_coming_on_deck_relieves_the_men_at_the_sweeps():
    """At eight bells the men whose watch is below are relieved, and the sweeps are pulled by men so
    much the fresher (the boats' tiring, the hours of those who stayed)."""
    world = _world()
    world.submit("sweep her")
    world.run(2 * 3600 - 60)
    tired, first = _sweeps(world).hours, {s.id for s in S.men_at(world.ship)}
    world.run(180)
    now = {s.id for s in S.men_at(world.ship)}
    assert tired > 1.8 and _sweeps(world).hours < 0.5 * tired
    assert len(now) == 48 and len(now & first) < 24
    assert [t for t in _said(world) if "relieves" in t]


def test_a_game_with_the_sweeps_out_is_taken_up_as_it_was(pulled):
    """A trial copy of the world pulled by her sweeps runs on as she does."""
    copy = replay.trial_copy(pulled, raising=True)
    copy.run(300)
    pulled.run(300)
    assert copy.ship.dyn.u == pulled.ship.dyn.u
    assert copy.ship.extra["sweeps"] == pulled.ship.extra["sweeps"]


# -- who is told ----------------------------------------------------------------------------------


def test_her_sweeps_are_read_and_served(pulled):
    """`the sweeps` as a station reads them, and the block the views draw from: a boat's oars'
    shape, with the men to each."""
    assert pulled.readings.value("sweeps")["words"] == (
        "sixteen sweeps out, three men to each, giving way together"
    )
    block = queries.snapshot(pulled)["sweeps"]
    assert {k: block[k] for k in ("number", "out", "manned", "stroke", "men_each")} == {
        "number": 16,
        "out": True,
        "manned": 16,
        "stroke": 1.0,
        "men_each": 3,
    }
