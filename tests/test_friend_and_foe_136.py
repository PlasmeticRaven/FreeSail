"""Package 136: friend and foe, and the fight's small words (docs/design/Report-Package136.md),
truths 7-880 to 7-899.

Each truth here reads the ship's state or the log by itself: none asks the function that chose
the answer what the answer should be. The scenes are the package's own (the owner's saves are not
in the repository): a frigate between a French corvette and a French sixty-four, off the Lizard,
the wind steady from the north.
"""

from __future__ import annotations

import math
import textwrap

import pytest

from freesail import units
from freesail.world.geo import bearing_and_distance

# A frigate heading east at four knots; a French corvette close aboard to the south (within
# musket shot, 74 m, when `near` is given), a French sixty-four a mile to the north-east.
SCENE = """
name: Package 136's scene, a frigate between a corvette and a sixty-four
seed: 7
start: 1805-06-12T10:00
position: {{lat_deg: 49.50, lon_deg: -5.50}}
region: channel-west
nation: britain
ship:
  file: data/ships/frigate-36.yaml
  heading_deg: 90
  speed_kn: 4
  glass: true
intent: keep the station off the Lizard within 10 miles
wind:
  from_deg: 0
  knots: 10
  gustiness: 0.0
  variability: 0.0
papers:
  chart: {{year: 1804}}
  almanac: 1805
ports: [falmouth, plymouth, brest]
standing_orders:
  - data/standing_orders/starter.orders
ships:
  - {{id: renard, description: corvette, name: Renard, nation: france,
     position: {corvette}, goal: "cruising off the Lizard within 10 miles",
     intent: "cruise off the Lizard within 10 miles", colours: shown, heading_deg: 90}}
  - {{id: chevalier, description: sixty-four, name: Chevalier, nation: france,
     position: 49 30.9 N 5 28.0 W, goal: "cruising off the Lizard within 10 miles",
     intent: "cruise off the Lizard within 10 miles", colours: shown, heading_deg: 90}}
"""
CORVETTE_NEAR = "49 29.96 N 5 29.95 W"  # 74 m abeam to starboard: within musket shot (91 m)
CORVETTE_OFF = "49 29.75 N 5 29.6 W"  # two cables and a half on the starboard bow


def _scene(tmp_path, corvette: str = CORVETTE_OFF):
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    path = tmp_path / "scene136.yaml"
    path.write_text(textwrap.dedent(SCENE.format(corvette=corvette)))
    sf = load_scenario(str(path))
    w = make_scenario_world(sf)
    begin(w, sf)
    return w


def _at_quarters(w) -> None:
    """Beat to quarters and cast loose the guns, and wait till they are cast loose."""
    w.run(120)
    assert w.submit("beat to quarters").kind == "crew.quarters"
    w.submit("cast loose the guns")
    for _ in range(10):
        w.run(60)
        if any(e.kind == "guns.cast_loose" for e in w.log):
            return
    raise AssertionError("the guns were never cast loose")


def _glass_on_her(w) -> None:
    """The glass on the ship of the line, so that the deck knows her rate: until it does, she is
    'a ship of the line' and no more, and 'a sixty-four' names nothing the deck has made out."""
    said = w.submit("the glass on the ship of the line")
    assert said.kind == "lookout.glass", said.text
    w.run(60)


def _musketry(w):
    return w.ship.extra.get("musketry")


def _strike_her(w, vid: str) -> None:
    """The corvette strikes (the scene's cause: her colours hauled down by the game's own strike
    on her hull, as a world order strikes a ship)."""
    from freesail.combat import action

    v = w.vessels.get(vid)
    assert v.crew is not None and v.crew.shape == "full", "the corvette is a crewed hull"
    action.strike(v.crew, False, "to the guns")
    v.struck = True


# -- 7-880: her own colours struck, the marines and the small arms hold -----------------------


def test_truth_7_880_her_own_strike_holds_the_marines_and_no_musket_is_fired_after(tmp_path):
    """The owner's note 14 ("after colours were struck, musketry seemed to continue"): the
    marines firing by volley at a corvette within musket shot; the colours are struck. From the
    strike the marines and the small-arms men hold (the ship's own state), no line of musketry is
    logged after it, and the strike's line says the small arms fall silent with the guns. On the
    trunk the marines stayed at 'volley' and fired at the corvette four minutes after the strike
    (the scene, the trunk at 88b5477: "The marines fire by volley (one this minute) ... at a
    corvette" at 780 s, the strike at 540 s)."""
    w = _scene(tmp_path, CORVETTE_NEAR)
    _at_quarters(w)
    w.submit("engage the corvette on both sides")
    w.submit("hold your fire")
    assert w.submit("marines fire by volley").kind == "marines.fire"
    w.run(120)
    assert _musketry(w).mode == "volley"
    said = w.submit("strike the colours")
    struck_at = int(w.clock.tick)
    assert "the small arms" in said.text, said.text
    assert (_musketry(w).mode, _musketry(w).small_arms_mode) == ("hold", "hold")
    w.run(300)
    after = [e for e in w.log if e.kind == "action.musketry" and e.tick > struck_at]
    assert after == [], [e.text for e in after]
    lines = [e.text for e in w.log if e.kind == "action.struck" and e.tick >= struck_at]
    assert any("the guns and the small arms fall silent" in t for t in lines), lines


# -- 7-881: the enemy's colours struck, the marines laid on her hold --------------------------


def test_truth_7_881_the_enemys_strike_holds_the_marines_laid_on_her(tmp_path):
    """The other way round: the corvette the marines fire on strikes. From the minute her strike
    is seen the marines and the small arms hold, and no musket is fired at her after it (the
    trunk held the guns and left the marines at 'volley')."""
    w = _scene(tmp_path, CORVETTE_NEAR)
    _at_quarters(w)
    w.submit("engage the corvette on both sides")
    w.submit("hold your fire")
    w.submit("marines fire by volley")
    w.run(120)
    assert _musketry(w).mode == "volley"
    _strike_her(w, "renard")
    struck_at = int(w.clock.tick)
    w.run(300)
    seen = [e for e in w.log if e.kind == "action.enemy_struck" and e.tick >= struck_at]
    assert seen, "her strike is seen"
    assert (_musketry(w).mode, _musketry(w).small_arms_mode) == ("hold", "hold")
    after = [e for e in w.log if e.kind == "action.musketry" and e.tick > struck_at]
    assert after == [], [e.text for e in after]


# -- 7-882: engage by name, through the lookout's one reader of a sail named -----------------


def _quarter_of(w, vid: str) -> str:
    """'the larboard bow' and the like: where the sail bears from the ship's head, by the test's
    own sectors (the bow from 1 to 4 points off, the beam 6 to 10, the quarter 12 to 15)."""
    v = w.vessels.get(vid)
    bearing, _ = bearing_and_distance(w.position, v.position)
    rel = (bearing - units.rad_to_deg(float(w.ship.heading)) + 180.0) % 360.0 - 180.0
    side = "starboard" if rel > 0 else "larboard"
    pts = abs(rel) / 11.25
    if 1.0 <= pts <= 4.0:
        return f"the {side} bow"
    if 6.0 <= pts <= 10.0:
        return f"the {side} beam"
    if 12.0 <= pts <= 15.0:
        return f"the {side} quarter"
    pytest.skip(f"the sixty-four bears {pts:.1f} points off, between the sectors")
    return ""


@pytest.mark.parametrize(
    "words",
    [
        "engage a ship of the line on both sides",
        "engage the ship of the line on both sides",
        "engage a sixty-four on both sides",
        "engage a sixty four on both sides",
        "engage the sixty-four on both sides",
        "engage sixty-four on both sides",
    ],
)
def test_truth_7_882_a_ship_of_the_line_and_a_sixty_four_are_the_sixty_four(tmp_path, words):
    """The owner's note 22: 'engage a ship of the line' took the nearer corvette (a frigate's
    word 'ship' inside it), and 'a sixty-four' in every spelling was refused in words that
    listed a sixty-four in sight. Every spelling takes the sixty-four for the battery's mark."""
    w = _scene(tmp_path)
    _at_quarters(w)
    _glass_on_her(w)
    said = w.submit(words)
    assert said.kind == "guns.engage", said.text
    from freesail.combat.guns import battery_of

    assert battery_of(w.ship).target == "chevalier", said.text


def test_truth_7_882_b_her_quarter_is_her_place_and_not_a_side_of_the_guns(tmp_path):
    """'engage the sixty four on the larboard bow' was answered "Engage her to which side?",
    the quarter's side word read as the guns'. Named by the quarter she is on, she is the mark
    and the guns' side is the one said after it; named by a quarter she is not on, the order is
    refused, and the refusal gives every stranger with her quarter."""
    w = _scene(tmp_path)
    _at_quarters(w)
    _glass_on_her(w)
    where = _quarter_of(w, "chevalier")
    said = w.submit(f"engage the sixty four on {where} to larboard")
    assert said.kind == "guns.engage", said.text
    from freesail.combat.guns import battery_of

    b = battery_of(w.ship)
    assert (b.target, b.engaged) == ("chevalier", "larboard"), said.text
    wrong = where.replace("larboard", "STAR").replace("starboard", "larboard")
    wrong = wrong.replace("STAR", "starboard")
    refused = w.submit(f"engage the sixty four on {wrong} to starboard")
    assert refused.kind == "order.rejected", refused.text
    assert "which side" not in refused.text
    assert f"a sixty-four on {where}" in refused.text, refused.text
    assert b.target == "chevalier" and b.engaged == "larboard"


def test_truth_7_882_c_a_struck_ship_is_never_the_mark_by_name(tmp_path):
    """A struck ship could be taken as the mark by name. The corvette struck, 'engage the
    corvette' (and her name, and 'a ship of the line', which took her on the trunk) never lays the
    guns on her: named alone she is refused in words that say she has struck."""
    w = _scene(tmp_path)
    _at_quarters(w)
    _strike_her(w, "renard")
    w.run(60)
    from freesail.combat.guns import battery_of

    b = battery_of(w.ship)
    for words in ("engage the corvette on both sides", "engage renard on both sides"):
        said = w.submit(words)
        assert said.kind == "order.rejected", said.text
        assert "has struck her colours" in said.text, said.text
        assert b.target is None
    said = w.submit("engage a ship of the line on both sides")
    assert said.kind == "guns.engage" and b.target == "chevalier", said.text


# -- 7-883: the roll said is cleared by 'fire on any roll' ------------------------------------


@pytest.mark.parametrize(
    "clear",
    ["fire on any roll", "fire level", "fire at the level", "fire on either roll"],
)
def test_truth_7_883_the_roll_is_cleared(tmp_path, clear):
    """The owner's note 25: nothing cleared 'fire on the up roll' or 'fire on the down roll'.
    The order's own form 'fire on any roll' clears it, and so do the words the owner reached for
    ('fire level', 'fire at the level'): the battery waits for no roll, as before one was said."""
    from freesail.combat.guns import battery_of

    w = _scene(tmp_path)
    _at_quarters(w)
    b = battery_of(w.ship)
    assert b.roll_doctrine is None
    assert w.submit("fire on the up roll").kind == "guns.roll"
    assert b.roll_doctrine == "up"
    said = w.submit(clear)
    assert said.kind == "guns.roll", said.text
    assert b.roll_doctrine is None


def test_truth_7_883_b_the_vocabularys_uproll_and_downroll_are_read(tmp_path):
    """Two of the vocabulary's own synonyms were refused ("Fire on which roll?"): 'uproll' and
    'downroll' are the up and the down roll; 'fire as they bear on any roll' clears the roll and
    sets the firing as they bear; 'fire on the roll' alone is still asked which."""
    from freesail.combat.guns import FireMode, battery_of

    w = _scene(tmp_path)
    _at_quarters(w)
    b = battery_of(w.ship)
    assert w.submit("fire on the uproll").kind == "guns.roll"
    assert b.roll_doctrine == "up"
    assert w.submit("fire on the downroll").kind == "guns.roll"
    assert b.roll_doctrine == "down"
    w.submit("hold your fire")
    said = w.submit("fire as they bear on any roll")
    assert said.kind == "guns.roll", said.text
    assert b.roll_doctrine is None and b.mode is FireMode.AS_THEY_BEAR
    asked = w.submit("fire on the roll")
    assert asked.kind == "order.rejected" and "which roll" in asked.text
    assert math.isfinite(float(w.clock.tick))
