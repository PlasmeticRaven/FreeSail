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
from types import SimpleNamespace

import pytest
from rig_fixtures import write_ship

from freesail import units
from freesail.api import queries, viewer_ships
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions import sweep_scripts as S
from freesail.evolutions.scripts import close_hauled_true_angle, closest_she_is_steered
from freesail.orders import station
from freesail.orders.vocabulary import load_vocabulary
from freesail.physics.oars import sweeps_carried
from freesail.ship.parts import HelmMode
from tests.test_lateen_gale import xebec_shape_doc

VOCAB = load_vocabulary()
OUT_FORMS = ("out sweeps", *VOCAB.verbs["out sweeps"].synonyms)
IN_FORMS = ("in sweeps", *VOCAB.verbs["in sweeps"].synonyms)
XEBEC = Path("data/ships/xebec.yaml")
BRIG = Path("data/ships/brig.yaml")
LYING = "Her sixteen sweeps out, three men to each, lying on their sweeps: 'give way' pulls her."
PULLED = "Her sixteen sweeps out, three men to each, giving way together."


def _world(path=XEBEC, knots: float = 0.0):
    """In the forenoon watch, the idlers on deck."""
    at_ten = datetime(1805, 6, 1, 10, 0)
    sc = Scenario(wind_from_deg=0.0, wind_speed_kn=knots, start_time=at_ten)
    return make_world(7, path, sc)


def sweeps_taken_out(new) -> tuple[int, dict[str, int]]:
    """Old beside new, for the tests that hold a ship's file to what git had before step A7: her
    `sweeps` section, and the number on each fit that ships them, taken out of `new`; the section's
    number and those fits, for the test to name."""
    fits = new["armament"]["fits"]
    shipped = {name: fit.pop("sweeps") for name, fit in fits.items() if "sweeps" in fit}
    return new.pop("sweeps")["number"], shipped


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


# The committed files that list sweeps (docs/design/Report-Package90-Sweeps.md's table; the
# owner's V-g72): how many, and whether she ships them as her file is fitted by default. The
# lugger's and the topsail schooner's default is no guns, the coaster's and the trader's.
LISTS_SWEEPS = {
    "xebec": (16, True),
    "brig": (16, True),
    "cutter": (8, True),
    "privateer-schooner": (12, True),
    "hermaphrodite-brig": (22, True),
    "corvette-20": (14, True),
    "polacre-of-war": (12, True),
    "coastguard-tartane": (24, True),
    "lugger": (18, False),
    "topsail-schooner": (12, False),
    "frigate-36": (20, False),
}


@pytest.mark.parametrize("path", sorted(Path("data/ships").glob("*.yaml")), ids=lambda p: p.stem)
def test_every_committed_ship_says_what_sweeps_she_carries(path):
    """The truth of 'carries none': every committed file that lists no sweeps says so, a boat that
    she pulls her oars, a ship that lists them and is fitted without that she has none so fitted;
    and one that ships them (`LISTS_SWEEPS`) gets them out, and is served them for the views under
    a name of their own, never a boat's `oars`. Old, until A7: the xebec alone listed any, and was
    refused them with the words that they were kept lashed inboard this cruise; the ten others said
    "She carries no sweeps." """
    world = _world(path)
    result = world.submit("out sweeps")
    snapshot = queries.snapshot(world)
    listed, shipped = LISTS_SWEEPS.get(path.stem, (0, False))
    assert getattr(world.ship.spec.sweeps, "number", 0) == listed, path
    if shipped:
        assert result.kind == "order.accepted"
        assert snapshot["sweeps"]["number"] == listed
        assert "oars" not in snapshot
        return
    assert result.kind == "order.rejected" and "sweeps" not in snapshot
    boat = getattr(world.ship.spec, "oars", None) is not None
    said = ": a boat pulls her oars ('give way')." if boat else "."
    said = " as she is now fitted." if listed else said
    assert result.text == f"Order not carried out ('out sweeps'): She carries no sweeps{said}"


@pytest.mark.parametrize("stem", sorted(LISTS_SWEEPS))
def test_every_fit_of_a_ship_that_lists_sweeps_may_be_had_with_them_and_without(stem):
    """The owner's V-g72, "it should at least be optional to have them": a fit's words with "with
    sweeps" or "without sweeps" after them, chosen where a fit is chosen, her guns the fit's own;
    "with sweeps" alone is her file's default fit with them; and who lists the fits is given the
    other way each may be had."""
    from freesail.ship.loader import load_ship
    from freesail.ship.schema import sweeps_options

    path, listed = f"data/ships/{stem}.yaml", LISTS_SWEEPS[stem][0]
    spec = load_ship(path).spec
    for fit in (*spec.armament.fits, "unarmed"):
        plain = load_ship(path, fit)
        for words, number in (("with sweeps", listed), ("without sweeps", 0)):
            chosen = load_ship(path, f"{fit}, {words}")
            assert sweeps_carried(chosen) == number, (fit, words)
            assert list(chosen.guns) == list(plain.guns) and chosen.fit == plain.fit
    assert sweeps_carried(load_ship(path, "with sweeps")) == listed
    for other in sweeps_options(spec):
        assert sweeps_carried(load_ship(path, other)) != sweeps_carried(
            load_ship(path, other.rpartition(", ")[0])
        )


def test_a_frigate_asked_to_ship_sweeps_is_pulled_by_them_far_and_near():
    """The option in play: a scenario's fit "amazon class 1795, with sweeps" gives the frigate her
    twenty, and she makes near two knots in a calm; a ship whose file lists none is refused them by
    name as she is loaded."""
    from freesail.ship.schema import ShipFileError
    from freesail.world.ships import sweeps_kn_of

    fit, path = "amazon class 1795, with sweeps", "data/ships/frigate-36.yaml"
    sc = Scenario(wind_speed_kn=0.0, start_time=datetime(1805, 6, 1, 10, 0), fit=fit)
    world = make_world(7, path, sc)
    world.submit("sweep her")
    world.run(1800)
    assert _sweeps(world).manned == 20 and len(world.ship.guns) == 40
    assert 1.5 < units.ms_to_knots(world.ship.dyn.u) < 3.0
    assert 1.5 < sweeps_kn_of(path, fit) < 3.0 and sweeps_kn_of(path) == 0.0
    with pytest.raises(ShipFileError, match="her file lists no sweeps"):
        make_world(7, "data/ships/smack.yaml", Scenario(fit="unarmed, with sweeps"))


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


def test_another_ships_sweeps_are_served_while_they_are_out_and_not_laid_in():
    """Of a ship in sight the views are given her sweeps while they are out (how many, how many
    manned, the stroke) and nothing of them laid in, by which a brig of war would be told from a
    merchant brig at three miles (the wall of `tests/test_ships_in_sight.py`); and never how tired
    her men are. A privateer xebec in a calm, by her captain's rules, seen from a brig."""
    xebec = {
        "id": "xebec",
        "description": "privateer xebec",
        "name": "Esperanza",
        "nation": "spain",
        "position": {"lat_deg": 49.60, "lon_deg": -5.416},
        "goal": "cruising off the Lizard within 40 miles",
        "intent": "cruise for prizes off the Lizard within 40 miles",
        "colours": "shown",
    }
    sc = Scenario(
        start_time=datetime(1801, 7, 21, 7, 0),
        position={"lat_deg": 49.60, "lon_deg": -5.40},
        latitude_deg=49.6,
        region="channel-west",
        nation="britain",
        wind_from_deg=270.0,
        wind_speed_kn=1.0,
        gustiness=0.0,
        variability=0.0,
        papers={"chart": {"year": 1804}, "almanac": 1801},
        ships=[xebec],
    )
    world = make_world(7, Path("data/ships/brig.yaml"), sc)
    world.run(60)
    (seen,) = queries.snapshot(world)["ships"]
    assert "sweeps" not in seen["snap"]
    world.run(900)
    (seen,) = queries.snapshot(world)["ships"]
    assert seen["snap"]["sweeps"] == {"number": 16, "out": True, "manned": 16, "stroke": 1.0}


def test_another_ships_sweeps_are_counted_no_further_than_her_lines(pulled):
    """How many and how many manned, to 1,500 metres, as a boat's oars are; what the lookout says of
    her further off is his to say. Old: at any range she was seen (the chart's reader)."""
    near, far = (
        viewer_ships._awake_snap(pulled, pulled.own, m, made_out=2).get("sweeps")
        for m in (viewer_ships.LINES_M, viewer_ships.LINES_M + 1.0)
    )
    assert near["manned"] == 16 and far is None


# -- a course against the wind, in a calm at her sweeps --------------------------------------------

# No wind, its last air from the north: a course she could not lie by it.
TOO_NEAR = "steer 20"


@pytest.mark.parametrize(
    "orders",
    [
        ("sweep her", TOO_NEAR),
        (TOO_NEAR, "sweep her"),
        (TOO_NEAR, 300, "sweep her"),
        ("out sweeps", TOO_NEAR, 300, "give way"),
        ("steer 60", 60, TOO_NEAR, "sweep her"),
        ("sweep her", 400, TOO_NEAR),
    ],
    ids=["with them", "before them", "long before", "before the stroke", "the later", "after"],
)
def test_a_course_ordered_before_the_sweeps_pull_is_taken_up_when_they_do(orders):
    """Old: judged by a wind there was not ("lies too near the wind to be laid; she is kept full and
    by"), and when they pulled she went where the air of her own way sent her (the play reader's
    must: seventeen runs of twenty-four, and the brig lost). The last two were right before."""
    world = _world(BRIG)
    for order in orders:
        if isinstance(order, int):
            world.run(order)
        else:
            assert world.submit(order).kind != "order.rejected", order
    world.run(1200)
    dyn = world.ship.dyn
    assert dyn.helm_mode is HelmMode.HEADING
    assert abs(units.rad_to_deg(units.wrap_pi(dyn.heading)) - 20.0) < 3.0


def test_the_deck_is_told_the_course_is_held_and_when_it_is_given():
    world = _world(BRIG)
    world.submit("sweep her")
    world.submit(TOO_NEAR)
    assert _said(world, "helm.order")[-1].endswith(
        "NNE (20°) is held till her sweeps pull, and given her then: there is too little wind to "
        "lay it by. Helm ordered: keep her full and by."
    )
    world.run(400)
    assert _said(world, "helm.course_given") == [
        "Her sweeps pull her: NNE (20°) is steered. Helm ordered: steer NNE (20°)."
    ]


@pytest.mark.parametrize("later", ["steer 100", "bear away two points", "keep her full and by"])
def test_a_later_word_to_the_helm_is_the_one_she_keeps(later):
    """A course she could not lie is kept for her sweeps only while it is the last she was given."""
    world = _world(knots=6.0)
    world.submit("set plain sail")
    world.run(600)
    world.submit(TOO_NEAR)
    assert world.ship.extra["course_for_her_sweeps"] == 20.0
    world.submit(later)
    assert "course_for_her_sweeps" not in world.ship.extra


@pytest.mark.parametrize("stem", ["cutter", "privateer-schooner", "brig", "xebec"])
def test_by_the_wind_a_ship_with_sweeps_is_sailed_as_one_without(stem, monkeypatch):
    """Her sweeps never touched, in a working breeze, and given courses she cannot lie: every line
    of her hour is the same with the course kept for her sweeps as with none kept. The cutter in the
    first draft of it had her mainsail kept off her and lay aback, for the course was held where the
    making of sail reads it."""
    from freesail.orders import navigation

    def hour():
        sc = Scenario(wind_from_deg=0.0, wind_speed_kn=10.0, ship_heading_deg=15.0)
        world = make_world(7, Path(f"data/ships/{stem}.yaml"), sc)
        for order, seconds in (
            ("steer 50", 0),
            ("set plain sail", 1500),
            ("steer 30", 600),
            ("put her about", 900),
            ("steer 340", 600),
        ):
            world.submit(order)
            world.run(seconds)
        return [(e.tick, e.kind, e.text) for e in world.log], world.ship.dyn.state()

    kept = hour()
    monkeypatch.setattr(navigation, "hold_for_her_sweeps", lambda ship, course: None)
    assert kept == hour()


def test_by_the_wind_the_course_waits_for_a_calm():
    """Kept for her sweeps, a course she cannot lie is not steered for while she has a wind to sail
    by, though they pull; it is when the wind leaves her. Old: never."""
    sc = Scenario(wind_from_deg=0.0, wind_speed_kn=5.0, ship_heading_deg=70.0, ship_speed_kn=2.0)
    world = make_world(7, BRIG, sc)
    world.submit("set the topsails")
    world.run(900)
    world.submit("sweep her")
    world.submit(TOO_NEAR)
    world.run(400)
    assert _sweeps(world).pulling and world.ship.dyn.helm_mode is HelmMode.FULL_AND_BY
    world.wind.base_speed = 0.0
    world.run(1800)
    assert abs(units.rad_to_deg(units.wrap_pi(world.ship.dyn.heading)) - 20.0) < 3.0


def test_full_and_by_in_a_calm_her_sweeps_pull_her_as_her_head_lies():
    """With no course given her there is no wind to be full by, and she is steadied; old, she was
    steered by the air of her own way, and went round."""
    world = _world()
    world.submit("keep her full and by")
    world.submit("sweep her")
    world.run(200)
    head = world.ship.dyn.heading
    world.run(1200)
    assert any("No wind to keep her full by" in t for t in _said(world))
    assert abs(units.wrap_pi(world.ship.dyn.heading - head)) < units.deg_to_rad(5.0)


def test_the_brig_off_the_manacles_is_saved_by_either_order_of_the_two():
    """The reader's scene: 50.03 N 5.05 W, two in the morning, no wind, the stream setting her on.
    Left alone she was on the rock within two hours; `sweep her` and `steer 150` together put her
    ashore at two knots. Now she is a mile and a half clear in an hour, whichever is said first."""
    from tests.test_ports import world_at

    at = {"lat_deg": 50.03, "lon_deg": -5.05}
    two = datetime(1805, 6, 14, 2, 0)
    for orders in (("sweep her", "steer 150"), ("steer 150", "sweep her")):
        world = world_at(at, "data/ships/brig.yaml", 0.0, start=two, wind=180.0, wind_kn=0.0)
        for order in orders:
            world.submit(order)
        world.run(3600)
        assert not world.ship.extra.get("aground")
        assert world.position.lat_deg < 50.008, orders


def _with_a_sail(wind_from: float, intent: str = "", ship: str = "brig", lon: float = -5.45):
    """In the brig, or another, in a flat calm off the Lizard, with a sail two miles to the west."""
    other = {
        "id": "other",
        "description": "privateer xebec" if intent else "merchant brig",
        "name": "Esperanza",
        "nation": "spain",
        "position": {"lat_deg": 49.60, "lon_deg": lon},
        "goal": "cruising off the Lizard within 40 miles"
        if intent
        else "bound from Brest for Falmouth",
        "intent": intent or "bound for Falmouth",
        "colours": "shown",
    }
    sc = Scenario(
        start_time=datetime(1801, 7, 21, 7, 0),
        position={"lat_deg": 49.60, "lon_deg": -5.40},
        latitude_deg=49.6,
        region="channel-west",
        nation="britain",
        wind_from_deg=wind_from,
        wind_speed_kn=0.0,
        gustiness=0.0,
        variability=0.0,
        papers={"chart": {"year": 1804}, "almanac": 1801},
        ships=[other],
    )
    return make_world(7, Path(f"data/ships/{ship}.yaml"), sc)


def _bears(world) -> tuple[float, float]:
    """Where the sail of `_with_a_sail` bears, and how far off she is."""
    from freesail.world.geo import bearing_and_distance

    sail = next(v for v in world.vessels.vessels if v.name == "Esperanza")
    return bearing_and_distance(world.position, sail.position)


@pytest.mark.parametrize("first", ["the chase", "the sweeps", "the sweeps pulling"])
def test_a_chase_in_a_calm_is_steered_for_where_she_bears(first):
    """Old: "as near the wind as she will lie", with no wind at all, 55 degrees off her."""
    world = _with_a_sail(wind_from=260.0, ship="xebec")
    world.run(60)
    orders = ["sweep her", "give chase"] if first != "the chase" else ["give chase", "sweep her"]
    world.submit(orders[0])
    world.run(400 if first == "the sweeps pulling" else 0)
    world.submit(orders[1])
    world.run(900)
    bearing, _ = _bears(world)
    head = units.rad_to_deg(world.ship.dyn.heading)
    assert world.ship.dyn.helm_mode is HelmMode.HEADING
    assert abs((head - bearing + 180.0) % 360.0 - 180.0) < 15.0


def test_an_enemy_at_her_sweeps_comes_down_on_a_becalmed_ship_whatever_wind_last_blew():
    """The reader's scene: a privateer xebec three miles to the east of a becalmed merchantman. Old:
    with the last air from the south-west she steered 33 degrees off her and was a third of a mile
    off yet in an hour and a half, or pulled away "chasing" from a brig of war."""
    world = _with_a_sail(
        225.0, "cruise for prizes off the Lizard within 40 miles", "merchant-brig", -5.3232
    )
    world.run(90 * 60)
    assert _bears(world)[1] < units.CABLE


def test_whoever_judges_a_course_against_the_wind_has_the_one_answer(pulled):
    """`scripts.steered_anywhere` is the one place that answers for a ship pulled in a calm, so that
    the next to ask has it too: no other module reads the sweeps for it, and the chase, the station
    and the pilot ask how near she may be *steered*, never how near she lies. Here the station's
    own course, dead to the last of the wind, as she pulls and as she lies on them."""
    assert closest_she_is_steered(pulled.ship) < 0.0
    assert station._course_clamped(pulled, 0.0) == (0.0, "")
    pulled.submit("lie on your sweeps")
    assert closest_she_is_steered(pulled.ship) == close_hauled_true_angle(pulled.ship)
    assert station._course_clamped(pulled, 0.0)[1] == ", as near the wind as she will lie"
    root = Path("freesail")
    asks = {p.name for p in root.rglob("*.py") if "pulled_in_a_calm" in p.read_text("utf-8")}
    assert asks == {"scripts.py", "sweep_scripts.py"}
    for name in ("orders/station.py", "world/dealings.py"):
        assert "close_hauled_true_angle" not in (root / name).read_text("utf-8"), name


def test_put_about_at_her_sweeps_in_a_calm_she_is_turned_by_the_helm(pulled):
    """Old: a tack, with no wind to go about by, which missed stays."""
    told = pulled.submit("put her about")
    assert told.text.startswith("Put about: her sweeps turn her, there being no wind to do it.")
    pulled.run(900)
    assert pulled.ship.dyn.helm_mode is HelmMode.HEADING
    assert not [e for e in pulled.log if e.kind in ("ship.missed_stays", "ship.aback")]


# -- where they are not wanted ---------------------------------------------------------------------


def _anchored_from_her_sweeps(where: dict[str, float]):
    """The brig pulled to her berth in a calm, her anchor let go with the sweeps out yet, the men
    lying on them (old: still pulling)."""
    from tests.test_ports import world_at

    ten = datetime(1805, 6, 14, 10, 0)
    world = world_at(
        where, "data/ships/brig.yaml", 340.0, start=ten, wind_kn=0.0, ports=["falmouth"]
    )
    world.captain.set_intent("bound for Plymouth")
    world.submit("sweep her")
    world.run(400)
    world.submit("let go the best bower")
    world.run(300)
    assert world.at_anchor and _sweeps(world).out and not _sweeps(world).pulling
    return world


@pytest.mark.parametrize(
    ("where", "state"),
    [
        ({"lat_deg": 50.1631, "lon_deg": -5.0345}, "in port"),
        ({"lat_deg": 50.07, "lon_deg": -5.02}, "at anchor"),
    ],
)
def test_a_captain_at_anchor_lays_them_in(where, state):
    """Old: never, and she was pulled round her anchor as long as she lay there (the chart's
    reader: eight hours and twenty minutes)."""
    world = _anchored_from_her_sweeps(where)
    world.submit("captain: carry on")
    world.run(300)
    assert world.captain.state == state
    assert not _sweeps(world).out and not S.men_at(world.ship)
    assert f"By the captain, {state}: laying the sweeps in (they are not wanted)." in [
        e.text for e in world.log
    ]


def test_a_captain_in_distress_lays_them_in():
    from freesail.world.captains import Perception
    from tests.test_ports import world_at

    world = world_at({"lat_deg": 49.6, "lon_deg": -5.4}, "data/ships/brig.yaml", wind_kn=0.0)
    world.captain.set_intent("bound for Falmouth")
    world.run(60)
    world.submit("sweep her")
    world.run(400)
    world.captain.state = "in distress"
    world.captain._work(Perception.read(world), [])
    world.run(200)
    assert not _sweeps(world).out


def test_at_her_anchor_they_lie_whoever_has_her():
    """The lead's rule: laid in, or lying, while she comes to her anchor and lies at it. `sweep her`
    there is refused with the order that serves; they may be got out to lie ready; and as she is
    got under way they pull. Old: pulled round her anchor, a player was told of it once."""
    world = _anchored_from_her_sweeps({"lat_deg": 50.1631, "lon_deg": -5.0345})
    why = "she lies at her anchor ('get under way' weighs it)"
    for order in ("give way", "sweep her"):
        text = world.submit(order).text
        assert text == f"Order not carried out ('{order}'): The sweeps are no help: {why}."
    world.submit("in sweeps")
    world.run(240)
    assert not _sweeps(world).out
    text = world.submit("sweep her").text
    assert text == f"Order not carried out ('sweep her'): The sweeps would be no help: {why}."
    world.submit("out sweeps")
    world.run(400)
    assert _sweeps(world).out and not _sweeps(world).pulling
    world.submit("get under way")
    world.run(30)
    assert world.submit("give way").kind == "ship.sweeps"
    world.run(60)
    assert _sweeps(world).pulling


def test_a_captain_about_another_thing_at_his_anchor_lays_them_in():
    """The play reader: a brig anchored by the player's order and given back to her captain pulled
    at her anchor for two and a half hours, 'investigating a stranger'."""
    from freesail.world.captains import Perception

    world = _anchored_from_her_sweeps({"lat_deg": 50.1631, "lon_deg": -5.0345})
    world.captain.state = "investigating a stranger"
    world.captain._sweeps(Perception.read(world))
    world.run(240)
    assert not _sweeps(world).out


def _off_falmouth(stem: str, wind_from: float = 110.0, knots: float = 2.5, swept: bool = True):
    """Under plain sail in a light air off Falmouth's outer road, pulled by her sweeps or not."""
    from tests.test_ports import world_at

    nine = datetime(1805, 6, 14, 9, 0)
    where, path = {"lat_deg": 50.118, "lon_deg": -4.985}, f"data/ships/{stem}.yaml"
    world = world_at(where, path, 20.0, 1.0, nine, wind_from, knots)
    world.submit("set plain sail")
    world.run(300)
    if swept:
        world.submit("sweep her")
    world.submit("steer 20")
    world.run(900)
    assert ("sweeps" in world.ship.extra and _sweeps(world).pulling) == swept
    return world


def _let_go_after(world, order: str = "come to an anchor", most_s: int = 900) -> int | None:
    """The seconds from the order to the anchor let go."""
    told = world.clock.tick
    assert world.submit(order).kind == "order.accepted"
    for _ in range(most_s):
        world.tick()
        if world.at_anchor:
            return world.clock.tick - told
    return None


@pytest.mark.parametrize("stem, old_min", [("brig", 10), ("xebec", 12), ("cutter", 11)])
def test_come_to_an_anchor_the_men_lie_on_their_sweeps_and_she_lets_go(stem, old_min):
    """The chart's reader: pulled on, she never lost her way, and let go only when the work's seven
    minutes were out (`old_min`, from the order); in a narrow road that is the shore. Her helm is
    down at the order, for it is not her sails that drive her, and she lets go within five minutes.
    """
    world = _off_falmouth(stem)
    since = len(world.log)
    assert _let_go_after(world) <= 300 < old_min * 60
    said = "The men lie on the sweeps: she is coming to her anchor. 'In sweeps' frees their hands."
    assert _said(world, since=since)[0] == said and not _sweeps(world).pulling
    steps = _said(world, "evolution.step", since)
    assert next(i for i, t in enumerate(steps) if t.startswith("Helm down for")) < next(
        i for i, t in enumerate(steps) if t.startswith(("Let go the topsail", "Brail up"))
    )


def test_from_her_sweeps_she_heads_the_stream_and_no_sail_is_kept(monkeypatch):
    """The stronger, of a light air and a stream (Luce 1866 p. 573). Rounded to for the wind, three
    of twelve sent into Falmouth on the flood were set on the banks; and the spanker kept, the wind
    aft, drove her on at nine tenths of a knot. One without sweeps comes to the wind as she did,
    under her spanker."""
    from freesail.physics.integrate import water_velocity

    heads = {}
    for swept in (True, False):
        world = _off_falmouth("brig", wind_from=250.0, swept=swept)
        world.submit("come to an anchor")
        world.run(200)
        ship = world.ship
        heads[swept] = units.rad_to_deg(ship.dyn.target_heading)
        assert ship.sails["main.spanker"].is_set is not swept
        east, north = water_velocity(ship)
    from_deg = units.rad_to_deg(units.wrap_2pi(units.math.atan2(-east, -north)))
    assert abs(heads[True] - from_deg) < 15.0 and heads[False] == pytest.approx(250.0, abs=1.0)


def test_standing_back_for_good_water_she_is_pulled_again(monkeypatch):
    """The cast short at the letting go, she stands back for the water she decided in, and that is
    under her sweeps: the men give way again, and lie on them again as she rounds to."""
    from freesail.evolutions import scripts

    world, real, casts = _off_falmouth("brig"), scripts.too_little_water, []

    def short(ship, depth):
        casts.append(depth)
        return "the lead gives three fathoms" if len(casts) == 1 else real(ship, depth)

    monkeypatch.setattr(scripts, "too_little_water", short)
    world.submit("come to an anchor")
    since = len(world.log)
    for _ in range(420):
        world.tick()
        if casts:
            break
    assert _said(world, since=since)[-1].startswith("Give way again at the sweeps: ")
    assert _sweeps(world).pulling
    for _ in range(1200):
        world.tick()
        if world.at_anchor:
            break
    assert world.at_anchor and not _sweeps(world).pulling


@pytest.mark.parametrize(
    "order, why, without, old",
    [
        ("heave to", "she is heaving to", 0.59, 1.46),
        ("lie a-try", "she is being laid a-try", 1.10, 1.88),
        ("back and fill", "she is backing and filling", 0.77, 1.51),
        ("let go the best bower", "her anchor is let go", 0.36, 0.82),
        ("lay out the kedge ahead", "the boat is laying out the kedge", 1.30, 1.89),
    ],
)
def test_every_work_that_wants_her_way_off_has_the_men_lie_on_them(order, why, without, old):
    """The must's kin, by the one rule (`Script.wants_her_stopped`). The brig's way in knots five
    minutes after the order: `without` sweeps, and `old`, pulled on. She has it off her now as she
    would without them, and they are refused while the work is in hand."""
    world = _off_falmouth("brig", wind_from=250.0)
    since = len(world.log)
    world.submit(order)
    world.run(30)
    assert _said(world, since=since)[0].startswith(f"The men lie on the sweeps: {why}.")
    refused = world.submit("give way").text
    assert refused == f"Order not carried out ('give way'): The sweeps are no help: {why}."
    world.run(270)
    knots = units.ms_to_knots(world.ship.dyn.u)
    assert knots == pytest.approx(without, abs=0.15) and knots < old - 0.4
    assert not _sweeps(world).pulling


def test_a_work_given_up_the_men_lie_on_them_still_and_the_deck_is_told():
    """She is neither anchored nor hove to, and nothing pulls her: said once, with the order."""
    world = _off_falmouth("brig")
    world.submit("come to an anchor")
    world.run(60)
    since = len(world.log)
    world.submit("belay coming to anchor")
    world.run(120)
    told = "The men lie on the sweeps still: 'give way' pulls her on."
    assert _said(world, since=since) == [told]
    assert world.submit("give way").kind == "ship.sweeps" and _sweeps(world).pulling


def _last_legs_into_falmouth(stem: str, wind_from: float):
    """Her captain bound in on the flood in two and a half knots, his plan begun at the outer road,
    as the chart's reader set them on."""
    from tests.test_ports import world_at

    two = datetime(1805, 6, 14, 14, 0)
    where, path = {"lat_deg": 50.095, "lon_deg": -5.005}, f"data/ships/{stem}.yaml"
    world = world_at(where, path, 340.0, 1.0, two, wind_from, 2.5, ports=["falmouth"])
    world.submit("set plain sail")
    world.captain.set_intent("bound for Falmouth")
    world.run(420)
    legs = world.captain.legs
    world.captain.leg_i = next(i for i, leg in enumerate(legs) if "outer road" in leg.words)
    world.captain._shape_leg(why="on the last legs")
    return world


def test_a_captain_at_his_sweeps_asks_no_leg_of_the_wind():
    """The fifteenth place that judged one by it: the way in, leg by leg (six points). Old: the brig
    bound north in a north wind never gave the pilot the conn, and struck on the Black Rock."""
    from freesail.world.captains import Perception

    world = _last_legs_into_falmouth("brig", wind_from=0.0)
    world.run(900)
    captain, seen = world.captain, Perception.read(world)
    last = captain.legs[-1]
    assert _sweeps(world).pulling
    assert captain._leg_serves(last, seen) and captain._entry_stop_for(seen) is None
    world.submit("lie on your sweeps")
    assert not captain._leg_serves(last, seen)


def test_her_helm_is_kept_for_her_anchor_though_the_pilot_gives_her_a_course():
    """Coming to her anchor in Falmouth from her sweeps, she was given a course for his mark by the
    pilot each few minutes, over the helm put down to bring her to. She did not head the stream;
    stood back, she was steered away from the water she stood back for; and she never let go. He
    gives them still; her helm is kept, and the deck is told so once."""
    world = _last_legs_into_falmouth("brig", 270.0)
    # she is told to anchor after 198 minutes, for the pilot's cutter comes to her at a light air's
    # pace (carried fault 578); while far ships ran in one he was aboard sooner, and it was 132
    for _ in range(240 * 60):
        world.tick()
        if any(i.evo.id == "come_to_anchor" for i in world.ship.extra["evolutions"].instances):
            break
    told, since = world.clock.tick, len(world.log)
    while not world.at_anchor and world.clock.tick < told + 900:
        world.tick()
    assert world.at_anchor and world.clock.tick - told <= 300
    said = [e.text for e in list(world.log)[since:]]
    assert any(text.startswith("The pilot: starboard ") for text in said)
    assert sum(t.startswith("She is coming to her anchor: her helm is kept for") for t in said) == 1


def test_to_steer_her_elsewhere_the_anchoring_is_belayed():
    """A player's own course while she comes to is not taken over it either, and she is told why;
    given when the anchoring is given up, it is."""
    world = _off_falmouth("brig")
    world.submit("come to an anchor")
    world.run(60)
    down = world.ship.dyn.target_heading
    world.submit("steer 20")
    world.run(5)
    steps = _said(world, "evolution.step")
    assert world.ship.dyn.target_heading == down
    assert steps[-1].startswith("She is coming to her anchor: her helm is kept for")
    world.submit("belay coming to anchor")
    world.submit("steer 20")
    world.run(5)
    assert units.rad_to_deg(world.ship.dyn.target_heading) == pytest.approx(20.0)


def test_a_boat_wanted_over_the_side_names_the_order_that_takes_her_way_off():
    """Old: "heave to or come to an anchor", and a ship of lateens will not heave to."""
    from freesail.world import boats

    world = _off_falmouth("xebec")
    hull = SimpleNamespace(ship=world.ship)
    said = boats.way_on_her(hull)
    assert said.endswith("'lie on your sweeps' before the boat is hoisted out."), said
    world.submit("lie on your sweeps")
    said = boats.way_on_her(hull)
    assert said.endswith("heave to or come to an anchor before the boat is hoisted out."), said


def test_when_it_blows_the_men_lie_on_them(pulled):
    """By the bound that refuses `give way`. Old: brig, cutter and xebec pulled on for an hour in 28
    to 32 knots, and `out sweeps` sent more hands to them in 38."""
    pulled.wind.base_speed = units.knots_to_ms(25.0)
    pulled.run(120)
    assert not _sweeps(pulled).pulling
    assert _said(pulled)[-1] == (
        "The men lie on the sweeps: it blows too fresh, and the sea would not let them be worked. "
        "'In sweeps' lays them in."
    )
    assert pulled.submit("out sweeps").text == (
        "Order not carried out ('out sweeps'): The sweeps are out already, and no help: it blows "
        "too fresh, and the sea would not let them be worked."
    )


def test_the_two_orders_are_said_as_work_in_plain_words():
    """Old: a captain's "ining sweeps", and "Nothing in hand or waiting is outing sweeps"."""
    from freesail.standing.runtime import said_as_done

    world = _world()
    assert said_as_done(world.ship, "in sweeps") == "laying the sweeps in"
    assert said_as_done(world.ship, "out sweeps") == "getting the sweeps out"
    world.submit("set the mainsail")
    told = world.submit("belay out sweeps").text
    assert "Nothing in hand or waiting is getting the sweeps out" in told


SAVES = Path(__file__).resolve().parent / "fixtures" / "saves"


@pytest.mark.parametrize("where", ["on her deck", "in her boat", "an observer"])
def test_the_load_names_the_players_ship_and_no_other(where):
    """Old: every ship near by her true name, a French brig under British colours among them, and
    that she carried sweeps (the play reader). Each is given hers all the same."""
    from freesail.core.gained import give_what_is_missing
    from tests.test_tow import _with_a_consort

    world, harpy = _with_a_consort()
    world.hulls[harpy.id].vessel.signals.colours.nation = "france"
    own = world.own
    if where == "in her boat":
        assert world.submit("go to the boat").kind == "person.aboard"
    elif where == "an observer":
        world.followed = None
    ships = [s for s in (own.ship, harpy.ship) if s.spec.sweeps is not None]
    for s in ships:
        s.spec.sweeps = None
    said = [t for t in give_what_is_missing(world) if "own sweeps could be got out" in t]
    assert ships and all(s.spec.sweeps is not None for s in ships)
    hers = own.ship in ships and sweeps_carried(own.ship) and where != "an observer"
    assert len(said) == bool(hers), said
    if said:
        assert f"the {own.ship.name} has hers now ('out sweeps')." in said[0]
        assert harpy.ship.name not in said[0]


@pytest.mark.parametrize(
    ("save", "carried"),
    [
        ("m5c-b-harpy-tick602100", 16),  # a brig, saved before ships had guns or fits
        ("pre-75-cutter-guns-cast-loose", 8),  # a cutter with her fit
        ("m5c-c-37d-officer-tick5400", 0),  # a frigate: hers by choice, and no choice was made
        ("pre-75-bilander-eight-under-sail", 0),  # no sweeps in her file
    ],
)
def test_a_game_saved_before_a_ships_sweeps_has_them_when_it_is_opened_and_says_so(save, carried):
    """Kept saves of four ships, written by older builds: she has what her file says now, by her
    fit, and the load says so of one that carries some; she gets them out. Old: "She carries no
    sweeps" for as long as the game was played."""
    header, world = replay.read_checkpoint(SAVES / f"{save}.checkpoint")
    assert sweeps_carried(world.ship) == carried
    said = [w for w in header["given"] if "sweeps" in w]
    assert len(said) == bool(carried)
    told = world.submit("out sweeps")
    if not carried:
        assert "carries no sweeps" in told.text, told.text
        return
    assert f"the {world.ship.name} has hers now ('out sweeps')." in said[0]
    assert told.kind == "order.accepted", told.text
    world.run(900)
    assert _sweeps(world).out and _sweeps(world).number == carried


def test_a_game_saved_with_her_sweeps_is_given_nothing(pulled_file):
    """One saved now has what it had, a choice of fit with it, and nothing is said."""
    header, world = replay.read_checkpoint(pulled_file)
    assert not [w for w in header["given"] if "sweeps" in w]
    assert _sweeps(world).manned == 16
