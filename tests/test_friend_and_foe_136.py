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
    the quarter's side word read as the guns'. With a side engaged already and none said, the
    order naming her by her quarter takes her for the mark and keeps the side (the owner's own
    words, no side said: on the trunk, "Engage her to which side?"). Named by the quarter she is
    on, she is the mark and the guns' side is the one said after it; named by a quarter she is
    not on, the order is refused, and the refusal gives every stranger with her quarter."""
    w = _scene(tmp_path)
    _at_quarters(w)
    _glass_on_her(w)
    where = _quarter_of(w, "chevalier")
    from freesail.combat.guns import battery_of

    assert w.submit("engage the corvette to starboard").kind == "guns.engage"
    owners = w.submit(f"engage the sixty four on {where}")
    assert owners.kind == "guns.engage", owners.text
    assert (battery_of(w.ship).target, battery_of(w.ship).engaged) == ("chevalier", "starboard")
    said = w.submit(f"engage the sixty four on {where} to larboard")
    assert said.kind == "guns.engage", said.text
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


# =============================================================================================
# The private signal (package 136, part 1): the owner's standard of 10 December, as the lead
# ruled it that day. A rules captain never fires first on a ship that shows his own nation's
# colours: doubt makes him wary; only a hostile act makes him fight.
# =============================================================================================

# The player's frigate heading east at four knots off the Lizard, the wind north, and with her
# the ships each scene names. With `intent` her own rules captain commands her; without, the
# player holds her (her captain gives no order of his own).
CHALLENGE_SCENE = """
name: Package 136's scene of the private signal
seed: 7
start: 1805-06-12T10:00
position: {{lat_deg: 49.50, lon_deg: -5.50}}
region: channel-west
nation: britain
ship:
  file: {ship}
  heading_deg: 90
  speed_kn: 4
  glass: true
{intent}
wind:
  from_deg: 0
  knots: 10
  gustiness: 0.0
  variability: 0.0
papers:
  chart: {{year: 1804}}
  almanac: 1805
  private_signals: true
ports: [falmouth, plymouth, brest]
standing_orders:
  - data/standing_orders/starter.orders
ships:
{ships}
"""
FRIGATE = "data/ships/frigate-36.yaml"
STATION = "intent: keep the station off the Lizard within 10 miles"
# a British frigate on her station a mile to the north, standing south: she challenges the
# player's frigate when her colours are made out
AMETHYST = """  - {id: amethyst, description: frigate, name: Amethyst, nation: britain,
     position: 49 31.0 N 5 30.0 W, goal: "patrolling off the Lizard within 10 miles",
     intent: "keep the station off the Lizard within 10 miles", colours: shown, heading_deg: 180}"""


def _challenge_world(
    tmp_path, ships: str = AMETHYST, intent: str = "", ship: str = FRIGATE, seed: int = 7
):
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    path = tmp_path / "challenge136.yaml"
    text = textwrap.dedent(CHALLENGE_SCENE).format(ship=ship, intent=intent, ships=ships)
    path.write_text(text.replace("seed: 7\n", f"seed: {seed}\n", 1))
    sf = load_scenario(str(path))
    w = make_scenario_world(sf)
    begin(w, sf)
    return w


def _false_colours_world(tmp_path, intent: str = "", ships: str = AMETHYST):
    """The scene with the player's frigate a French one under British colours (the ruse; the
    lead's word of 11 December, 14:28: under false colours nothing changes): her table is French,
    so she has no reply to the British challenge, and nobody answers the hail of doubt for her
    under colours not her own but her captain."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    path = tmp_path / "challenge136f.yaml"
    path.write_text(
        textwrap.dedent(CHALLENGE_SCENE)
        .format(ship=FRIGATE, intent=intent, ships=ships)
        .replace("nation: britain\nship:", "nation: france\nship:")
    )
    sf = load_scenario(str(path))
    w = make_scenario_world(sf)
    begin(w, sf)
    assert w.submit("hoist British colours").kind == "colours.changed"
    return w


def _her_log(w, vid: str):
    v = w.vessels.get(vid)
    crew = getattr(v, "crew", None)
    return list(crew.log) if crew is not None else []


def _her_lines(w, vid: str, kind: str) -> list:
    return [e for e in _her_log(w, vid) if e.kind == kind]


def _her_states(w, vid: str) -> set[str]:
    return {str(e.data.get("state")) for e in _her_lines(w, vid, "captain.state")}


def _known(w, vid: str, of: str) -> dict:
    """What her captain knows of a ship: her hull's captain where she is crewed, else her far
    brain (the state, read by itself)."""
    v = w.vessels.get(vid)
    crew = getattr(v, "crew", None)
    cap = getattr(crew, "captain", None) if crew is not None else None
    cap = cap if cap is not None else v.brain
    return dict((cap.recognised or {}).get(of) or {})


def _no_shot_between(w, a: str, b: str) -> bool:
    from freesail.world import relations as R

    return not R.has_fired(w, a, b) and not R.has_fired(w, b, a)


# -- 7-884: a late right reply clears her (the standard's first scene) -------------------------


def test_truth_7_884_a_consort_answering_late_is_held_in_doubt_and_cleared_by_her_reply(tmp_path):
    """The standard's first scene: the private signal made to the player's frigate (the player
    holds her: her captain answers nothing of himself) and her reply made late, after the
    challenger's five minutes. The challenger holds her in doubt at the five minutes, never an
    enemy: "a man of war under our colours, held in doubt until she answers it or our hail", and
    beats to quarters; her right reply, read when it breaks out, clears her: "answers the private
    signal rightly, late: one of ours", and the hands are piped down. In the two hours nobody
    fires, and the challenger is never engaging, chasing nor evading. On the trunk the five
    minutes made her "a man of war under false colours, an enemy", and a right reply seen
    afterwards changed nothing (the owner's note 13; the ground report's scene B)."""
    w = _challenge_world(tmp_path)
    w.run(420)
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert [e.data.get("verdict") for e in judged] == ["none"], [e.text for e in judged]
    assert judged[0].data.get("doubt") is True and judged[0].data.get("enemy") is None
    assert "held in doubt" in judged[0].text and "enemy" not in judged[0].text
    assert _known(w, "amethyst", "the ship").get("enemy") is None
    assert _her_lines(w, "amethyst", "crew.quarters"), "she beats to quarters"
    said = w.submit("answer the private signal")
    assert said.kind == "signal.ordered", said.text
    w.run(300)
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert len(judged) == 2, [e.text for e in judged]
    assert judged[1].text == "The frigate answers the private signal rightly, late: one of ours."
    assert judged[1].data == {"id": "the ship", "verdict": "right", "enemy": False, "late": True}
    assert _known(w, "amethyst", "the ship")["enemy"] is False
    cleared = judged[1].tick
    w.run(7200 - int(w.clock.tick))
    # the hands she beat to quarters for the doubt are piped down when the work they are at
    # lets them go (at 1,440 s, a wear begun by her chase failing at 1,381 s; measured)
    assert [e for e in _her_lines(w, "amethyst", "crew.piped_down") if e.tick >= cleared]
    assert _no_shot_between(w, "amethyst", "the ship")
    assert not _her_states(w, "amethyst") & {"engaging", "chasing", "evading"}


DANE = """  - {id: brig, description: merchant brig, name: Frederik, nation: denmark,
     position: 49 31.0 N 5 30.0 W, goal: "bound for Falmouth",
     intent: "bound for Falmouth", colours: shown, heading_deg: 180}"""


def test_truth_7_884_b_a_reply_made_to_another_ship_counts_only_when_it_is_right(tmp_path):
    """The lead's item 4 of 11 December, 14:28: a reply flying from her is read whoever it was
    made to, so that a right one clears her (the owner's note 13: the Lynx and the razee's reply
    to the Robin); but her answer to another ship's challenge is no answer to ours, and a wrong
    one made to another ship made her an enemy at once. The player's frigate under her rules
    captain challenges a Danish merchant brig a mile off; when the challenge is up the brig flies
    a reply made to another ship (`ship-77`; put in her locker by the test as her signal hands
    would hoist it), not our table's. The captain does not count it: at the five minutes she is
    "a stranger, to be spoken", as on the trunk. On the hash first reported: "answers the
    private signal wrong: a stranger under false colours, an enemy" a minute after it flew."""
    from freesail.world import signals as S

    w = _challenge_world(tmp_path, DANE, STATION)
    locker = S.locker_of(w.ship)
    mine = None
    for _ in range(30):
        w.run(60)
        mine = next(
            (h for h in reversed(locker.made) if h.book == "private" and h.to == "brig"), None
        )
        if mine is not None and mine.breaks_out <= int(w.clock.tick):
            break
    assert mine is not None and mine.breaks_out <= int(w.clock.tick), "the challenge is up"
    w.run(60)
    now = int(w.clock.tick)
    other = S.Hoist(
        book="reply",
        meaning="the private signal's reply",
        by="brig",
        since=now,
        breaks_out=now,
        shown="a red pendant at the fore topmast head",
        to="ship-77",
    )
    w.vessels.get("brig").signals.flying.append(other)
    w.run(600)
    seen = [e for e in w.log if e.kind == "signal.private_reply"]
    assert seen and seen[0].tick == now + 60, [(e.tick, e.text) for e in seen]
    judged = [e for e in w.log if e.kind == "signal.private_judged"]
    assert [e.text for e in judged] == [
        "The merchant brig makes no answer to the private signal: a stranger, to be spoken."
    ], [(e.tick, e.text) for e in judged]
    # the five minutes from the flags' breaking out, judged at the next minute's look
    assert judged[0].tick == 60 * math.ceil((mine.breaks_out + 300) / 60)
    assert (w.captain.recognised or {}).get("brig") is None


# -- 7-885: ships of one company never judge one another by the signal ---------------------------

CONSORTS = """  - {id: robin, description: frigate, name: Robin, nation: britain,
     position: 49 29.6 N 5 30.6 W, goal: "in company with the ship",
     free_intent: "in company with the Indefatigable", colours: shown, heading_deg: 90,
     under_the_orders_of: the ship}
  - {id: lynx, description: brig-sloop, name: Lynx, nation: britain,
     position: 49 30.4 N 5 30.6 W, goal: "in company with the ship",
     free_intent: "in company with the Indefatigable", colours: shown, heading_deg: 90,
     under_the_orders_of: the ship}
  - {id: chevalier, description: corvette, name: Chevalier, nation: france,
     position: 49 33.0 N 5 18.0 W, goal: "cruising off the Lizard within 10 miles",
     intent: "cruise off the Lizard within 10 miles", colours: shown, heading_deg: 270}"""


def test_truth_7_885_ships_of_one_company_never_challenge_one_another(tmp_path):
    """The standard's second scene, the owner's "Small Convoy Encounter" rebuilt (the ground
    report's scene B): the player's razee under her rules captain, and the frigate Robin and the
    brig-sloop Lynx under her orders, a French corvette five miles off. Two hours: none of the
    three makes the private signal to another, none holds another an enemy or in doubt, nobody
    fires on a ship of her own colours, and the Lynx never evades. On the trunk the Lynx judged
    the razee an enemy at 420 s and hauled off from her own commander for the two hours."""
    w = _challenge_world(tmp_path, CONSORTS, STATION, "data/ships/razee-44.yaml")
    w.run(7200)
    company = ("the ship", "robin", "lynx")
    for a in company:
        for b in company:
            if a == b:
                continue
            assert not _known(w, a, b) if a != "the ship" else True
            assert _no_shot_between(w, a, b), (a, b)
    # a challenge read on any of the three decks, made by one of them to another of them (each
    # makes it to the corvette, and the others read that)
    logs = [w.log, _her_log(w, "robin"), _her_log(w, "lynx")]
    within = [
        e.text
        for log in logs
        for e in log
        if e.kind == "signal.private"
        and e.data.get("id") in company
        and (e.data.get("hoist") or {}).get("to") in company
    ]
    assert within == [], within
    for vid in ("robin", "lynx"):
        # she may haul off from the French corvette, a bigger class (her own rule); never from
        # a ship of her company
        hauling = [e.text for e in _her_log(w, vid) if "hauling off from" in e.text]
        assert not [t for t in hauling if "British colours" in t], (vid, hauling)
    known = w.captain.recognised
    assert not (known.get("robin") or {}).get("enemy")
    assert not (known.get("lynx") or {}).get("enemy")


def test_truth_7_885_b_a_consort_standing_towards_us_is_no_news():
    """The lead's item 3 of 11 December, 14:28: the lookout says a sail standing towards us,
    or bearing down, as she comes, and of a ship of our own company says nothing (her station,
    no news): the shipped convoy, four merchant brigs under the frigate's orders gathering
    round her as the scenario opens, two minutes. On the first form of the line the frigate's
    log said "The merchant brig on the starboard bow stands towards us." four times at 60 s."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/convoy.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    company = [v for v in w.vessels.vessels if str(getattr(v, "under_orders_of", "")) == "the ship"]
    assert len(company) == 4, [v.id for v in w.vessels.vessels]
    w.run(120)
    assert [e.text for e in w.log if e.kind == "lookout.towards"] == []


# -- 7-886: the reply goes up at once, whatever work the hands are at ----------------------------


def test_truth_7_886_the_reply_goes_up_at_once_whatever_the_hands_are_at(tmp_path):
    """The standard's third scene: the player's frigate under her own rules captain, her hands
    wearing ship when the Amethyst's private signal is read. Her captain answers it, and the
    reply breaks out the hoist's minute after his order, the wear still in hand; nothing says
    "'Make the signal' will follow ..." of it. On the trunk the reply waited behind the wear
    ("'Make the signal' will follow 'heave to', which the hands are still at", the owner's
    save), and the challenger's five minutes ran out."""
    from freesail.world import signals as S

    w = _challenge_world(tmp_path, intent=STATION)
    w.run(100)
    assert w.submit("wear ship").kind != "order.rejected"
    w.run(400)
    answering = [
        e for e in w.log if e.kind == "order.accepted" and "answering the private signal" in e.text
    ]
    assert answering, "her captain answers the challenge"
    at = answering[0].tick
    replies = [h for h in S.locker_of(w.ship).made if h.book == "reply"]
    # the hoist's own minute and its few seconds of bending on: 68 s, measured, as the same
    # reply takes with no other work in hand (the ground report's scene, 420 s to 488 s)
    assert replies and at < replies[0].breaks_out <= at + 70, (at, replies[0].breaks_out)
    wearing = [e for e in w.log if e.kind == "evolution.complete" and "wore" in e.text.lower()]
    assert not wearing or wearing[0].tick > replies[0].breaks_out, "the wear still in hand"
    # the reply waits behind nothing (her own challenge to the Amethyst still takes its turn)
    waits = [e.text for e in w.log if "will follow" in e.text and replies[0].shown in e.text]
    assert waits == [], waits
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert [e.data.get("verdict") for e in judged] == ["right"], [e.text for e in judged]


# -- 7-887: the player told of the challenge and of the hail -------------------------------------


def test_truth_7_887_the_players_log_says_the_reply_is_due_and_her_officer_answers_the_hail(
    tmp_path,
):
    """The standard's fourth scene, and the lead's item 5: a challenge made to the player's ship
    puts on her log, urgent, that her reply is due and by when (the challenger's five minutes
    from the flags' breaking out), and what a man of war makes of silence; and the hail of doubt
    made to her says, urgent, who hails. Under her own colours her officer of the watch answers
    it at once and truly, the next line of her log (the lead's word of 11 December, 14:28: "What
    ship is that?" is answered from the deck by whoever has it), and nothing is asked of the deck
    (the answer wanted, and by when, is said under colours not her own: truth 7-898). Urgent
    lines wake a held station standing by, and the due line wakes one asleep below. On the trunk
    the log said only "The frigate makes the private signal: a blue flag at the mizen topmast
    head."; on the hash first reported, the hail said "an answer is wanted" and nobody gave
    one."""
    import re
    from datetime import timedelta

    from freesail.core.events import Severity
    from freesail.world import knowledge

    w = _challenge_world(tmp_path)
    for _ in range(60):  # until the hail is heard (1,500 s, measured); the player answers neither
        w.run(60)
        if any(e.kind == "hail.heard" for e in w.log):
            break
    made = [e for e in w.log if e.kind == "signal.private"]
    due = [e for e in w.log if e.kind == "signal.private_due"]
    assert made and len(due) == 1 and due[0].tick == made[0].tick
    assert due[0].severity is Severity.URGENT
    deadline = due[0].data["due_tick"]
    challenge = [e for e in _her_log(w, "amethyst") + list(w.log) if e.kind == "signal.private"]
    when = w.clock.ship_time + timedelta(seconds=deadline - int(w.clock.tick))
    assert f"due by {when.strftime('%H:%M')}" in due[0].text, due[0].text
    assert "held in doubt" in due[0].text and "close to hail" in due[0].text
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert judged and judged[0].tick == deadline, (deadline, [e.tick for e in judged])
    assert challenge
    assert knowledge.reach_of("signal.private_due") == "wakes"
    hails = [e for e in w.log if e.kind == "hail.heard"]
    assert hails, "the Amethyst closes and hails her"
    assert hails[0].severity is Severity.URGENT
    assert hails[0].text == "A frigate, within hail, hails us: 'What ship is that?'."
    answered = [e for e in w.log if e.kind == "hail.answered" and e.tick == hails[0].tick]
    assert len(answered) == 1, [e.text for e in answered]
    assert re.fullmatch(
        r"Mr \w+ answers the hail: 'His Majesty's ship Amazon\. And what ship is that\?'\.",
        answered[0].text,
    ), answered[0].text
    assert answered[0].data["by"] == answered[0].text.split(" answers")[0]


def test_truth_7_887_b_a_challenge_not_of_her_own_service_says_no_reply_due(tmp_path):
    """The lead's item 5 of 11 December, 14:28: the reply-due line read only the challenge's
    addressee and our table, and so told a British deck that a French challenger "holds in doubt"
    a man of war who makes none (the station stranger's line 819). A challenge whose flags are
    not our own table's has no line: the player's frigate, a French one under British colours,
    her table French, challenged in the British form, is told only that the signal is made (the
    lookout's line); with her own service's challenge the line is said, as truth 7-887 has it."""
    w = _false_colours_world(tmp_path)
    w.run(600)
    made = [e for e in w.log if e.kind == "signal.private"]
    assert made and made[0].text.startswith("The frigate makes the private signal"), made
    assert [e.text for e in w.log if e.kind == "signal.private_due"] == []


def test_truth_7_887_c_the_reply_due_wakes_her_captains_station_once(tmp_path):
    """The lead's item 5: the reply-due line reached the captain's station (standing by, or asleep
    below: it wakes), and the rules' officer then sent for the captain for the same line a tick
    after (at 121 for 120), when the station had turned in below in between: woken twice. A
    station seated at the captain's place is not sent for after the line that reached it: one
    wake, and no call of it on the log."""
    from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
    from freesail.agents.agent import captain
    from tests.test_people import _behind

    w = _challenge_world(tmp_path)
    glass = reply("", call("stand_by", until="a glass"))
    sleep = reply("", call("stand_by", until="asleep below until called"))
    st = captain(SamplingPolicy.in_lockstep(600, "notable", "urgent"), world=w)
    h = Harness(w, st, Fake([glass, sleep, sleep], when_done=glass), save=lambda _w, _why: None)
    h.model_name, h.door = "the fake", "runner"
    h.start()
    w.run(60)
    _behind(w, w.people.captain.needs, awake=30)  # tired: he turns in at his next turn
    w.run(300)
    due = [e for e in w.log if e.kind == "signal.private_due"]
    assert len(due) == 1
    woken = [
        e
        for e in w.log
        if e.kind == "agent.resumed" and "The private signal is made to us" in e.text
    ]
    assert [e.tick for e in woken] == [due[0].tick], [(e.tick, e.text) for e in woken]
    called = [e for e in w.log if e.kind == "report.called" and e.data.get("of") == due[0].kind]
    assert called == [], [(e.tick, e.text) for e in called]


# -- 7-888: a silent man of war under his own colours: wary, and settled by the hail -------------

REVENUE = """  - {id: sherbourne, description: revenue cutter, name: Sherbourne, nation: britain,
     position: 49 30.5 N 5 28.0 W, goal: "cruising off the Lizard within 10 miles",
     intent: "cruise off the Lizard within 10 miles", colours: shown, heading_deg: 270}"""


def test_truth_7_888_a_silent_man_of_war_is_closed_and_hailed_and_her_answer_settles_it(tmp_path):
    """The standard's fifth scene, for a ship the table answers: a revenue cutter, a man of war
    under British colours who carries no private table (the table is a King's ship's), makes no
    answer to the player's frigate's challenge. Her captain (the player's ship under her rules
    captain) holds her in doubt, beats to quarters, closes her and hails her; she answers the
    hail as His Majesty's revenue cutter, and he holds her one of ours. In the two hours neither
    fires on the other. On the trunk silence made her "a man of war under false colours, an
    enemy"."""
    w = _challenge_world(tmp_path, REVENUE, STATION)
    w.run(7200)
    judged = [e for e in w.log if e.kind == "signal.private_judged"]
    assert judged and judged[0].data.get("doubt") is True, [e.text for e in judged]
    assert any(e.kind == "crew.quarters" and e.tick >= judged[0].tick for e in w.log)
    hailed = [e for e in w.log if e.kind == "hail.made" and e.tick > judged[0].tick]
    assert hailed, "he closes her and hails her"
    assert w.captain.recognised["sherbourne"] == {
        "nation": "britain",
        "how": "the hail",
        "enemy": False,
    }
    assert any(e.data.get("by_hail") for e in judged[1:]), [e.text for e in judged]
    assert _no_shot_between(w, "the ship", "sherbourne")
    states = {e.data.get("state") for e in w.log if e.kind == "captain.state"}
    assert not states & {"engaging", "chasing", "evading"}, states


def test_truth_7_888_b_a_man_of_war_showing_no_colours_is_held_in_doubt_and_hailed(tmp_path):
    """The lead's item 6 of 11 December, 14:28: a man of war's rig showing no colours that misses
    the reply was "an enemy at once, with no hail". By the principle she is in doubt and hailed
    like any other, and her officer answers truly, she flying nothing false. The player's frigate
    hauls down her colours and makes no answer to the Amethyst's challenge: "a man of war showing
    no colours, held in doubt"; the Amethyst beats to quarters, closes and hails her; Mr Pearce
    answers ("His Majesty's ship Amazon"); she is one of ours, the hands are piped down, and in
    the hour and a half nobody fires. On the trunk: "The frigate makes no answer to the private
    signal: an enemy." at 420 s.

    The hail is at 4800, and was at 1500 till carried fault 571: the Amethyst, wearing for her, is
    given a course led for a ship under way, and has it now when she has come round; the player's
    frigate, no sail set, loses her way meanwhile, and the Amethyst passes her six hundred metres
    off and lays her course again at the glass."""
    w = _challenge_world(tmp_path)
    assert w.submit("haul down the colours").kind == "colours.changed"
    w.run(5400)
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert [e.text for e in judged] == [
        "The frigate makes no answer to the private signal: a man of war showing no colours, "
        "held in doubt until she answers it or our hail.",
        "The frigate has answered our hail rightly: one of ours.",
    ], [e.text for e in judged]
    assert _her_lines(w, "amethyst", "crew.quarters")
    hailed = [e for e in _her_log(w, "amethyst") if e.kind == "hail.made"]
    assert hailed and judged[1].tick == hailed[0].tick + 60
    answered = [e for e in w.log if e.kind == "hail.answered" and e.tick == hailed[0].tick]
    assert [e.text for e in answered] == [
        "Mr Pearce answers the hail: 'His Majesty's ship Amazon. And what ship is that?'."
    ]
    assert [e for e in _her_lines(w, "amethyst", "crew.piped_down") if e.tick >= judged[1].tick]
    assert _no_shot_between(w, "amethyst", "the ship")


# -- 7-889: a hail answered before the signal's clock runs out closes the challenge --------------


def test_truth_7_889_a_hail_answered_before_the_clock_runs_out_clears_her(tmp_path):
    """The lead's item 3 (the owner's own case: hailed at 84, judged an enemy at 420): the
    player's frigate challenged by the Amethyst close aboard, and before the five minutes run the
    player says to her who she is. The Amethyst's captain reads it and closes the challenge: "has
    answered our hail rightly: one of ours; the private signal is not waited for"; no doubt and
    no verdict of silence is ever written over it, and she never beats to quarters for her."""
    near = AMETHYST.replace("49 31.0 N 5 30.0 W", "49 30.25 N 5 30.0 W")
    w = _challenge_world(tmp_path, near)
    w.run(200)
    said = w.submit("say to the frigate: His Majesty's ship Diana")
    assert said.kind in ("hail.answered", "hail.made"), said.text
    w.run(600)
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert [e.text for e in judged] == [
        "The frigate has answered our hail rightly: one of ours; the private signal is not "
        "waited for."
    ], [e.text for e in judged]
    assert judged[0].tick < 420
    assert _known(w, "amethyst", "the ship") == {
        "nation": "britain",
        "how": "the hail",
        "enemy": False,
    }
    assert not _her_lines(w, "amethyst", "crew.quarters")
    # the hail answered on her deck, the hailer's words lower case within the sentence (the
    # lead's item 9: "Answered A frigate's hail")
    booked = [e.text for e in _her_lines(w, "amethyst", "hail.answered")]
    assert booked == [
        "Answered a frigate's hail: 'His Majesty's ship Amethyst. And what ship is that?'."
    ], booked


# -- 7-890: a man of war in doubt of a force he could not fight: not closed, not run from --------

LONE_FRIGATE = """  - {id: amethyst, description: frigate, name: Amethyst, nation: britain,
     position: 49 31.5 N 5 30.0 W, goal: "patrolling off the Lizard within 10 miles",
     intent: "keep the station off the Lizard within 10 miles", colours: shown, heading_deg: 180}"""


def test_truth_7_890_a_lone_frigate_in_doubt_of_a_seventy_four_neither_closes_nor_runs(tmp_path):
    """The lead's item 6: a lone King's frigate whose own rule hauls her off from an enemy ship
    of the line within two leagues (the rank-4 rule) challenges the player's seventy-four, who
    makes no answer. She holds her in doubt, beats to quarters, and neither closes her
    (investigating a stranger) nor runs from her (evading): she is no enemy. In the two hours
    nobody fires."""
    w = _challenge_world(tmp_path, LONE_FRIGATE, "", "data/ships/seventy-four.yaml")
    w.run(7200)
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert judged and judged[0].data.get("doubt") is True, [e.text for e in judged]
    assert not _her_states(w, "amethyst") & {"investigating a stranger", "evading", "chasing"}
    assert _known(w, "amethyst", "the ship").get("enemy") is None
    assert _no_shot_between(w, "amethyst", "the ship")


# -- 7-891 and 7-892: the hail's five minutes for a ship a station commands -----------------------


class _LateDoor:
    """A door that answers late, as the agent API's remote model does: `reply` is "not yet", and
    the test delivers the model's reply when it chooses (`Harness.deliver`)."""

    def reply(self, turns):
        return None


def _seated_late(w):
    """The player's frigate's captain's station held by a late door, sampled on urgent lines."""
    from freesail.agents import Harness, SamplingPolicy
    from freesail.agents.agent import captain

    st = captain(SamplingPolicy.in_lockstep(None, "urgent"), 7200, world=w)
    h = Harness(w, st, _LateDoor(), save=lambda w, why: None)
    h.model_name, h.door = "the fake", "runner"
    h.start()
    return h


def _until_hailed(w, h) -> int:
    """Run a minute at a time, the station standing by for a hail at each turn it is given (an
    urgent line wakes it), until the Amethyst's hail of doubt is heard on her deck; its tick."""
    from freesail.agents.fake import call, reply

    for _ in range(60):
        w.run(60)
        heard = [e for e in w.log if e.kind == "hail.heard"]
        if heard:
            return heard[0].tick
        if h.floor == "model":
            h.deliver(reply("", call("stand_by", until="hailed")))
    raise AssertionError("never hailed")


@pytest.mark.parametrize("answer", ["answers the hail", "says nothing of the hail", "never"])
def test_truth_7_891_a_station_hailed_has_its_turn_before_her_silence_is_judged(tmp_path, answer):
    """The lead's word of 10 December on the hail's five minutes (item 7), which holds under
    colours not her own (the lead's word of 11 December, 14:28: under her own her officer
    answers at once, truth 7-892): a ship a station commands, hailed in doubt, is not judged
    silent until her captain's station has had its turn, a reply to a sample opened at or after
    the hail. The player's frigate is a French one under British colours (her table French: she
    has no reply), and her captain's station a late door (the clock runs while it thinks): its
    sample opens at the hail, and its reply comes ten minutes on, past the five. Where the reply
    answers the hail (`say to her: His Majesty's ship Diana`, the ruse), the Amethyst holds her
    one of ours; where it says nothing of the hail, she is an enemy then, and only then ("makes
    no answer to the hail either", at the first minute after the reply, not at the five
    minutes); where the door never answers, she stays in doubt, the Amethyst wary, and nobody
    fires: no cap is built on the wait. A replay of the save gives the same verdicts at the same
    ticks. (On the hash first reported the scene was her own British frigate's.)"""
    from freesail.agents.fake import call, reply

    w = _false_colours_world(tmp_path)
    h = _seated_late(w)
    hailed = _until_hailed(w, h)
    assert h.floor == "model" and h.open_sample.tick == hailed
    w.run(600)
    assert w.clock.tick == hailed + 600
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert [e.data.get("verdict") for e in judged] == ["none"], [e.text for e in judged]
    assert _known(w, "amethyst", "the ship").get("doubt") is True  # five minutes past, in doubt
    if answer != "never":
        words = (
            "say to her: His Majesty's ship Diana"
            if answer == "answers the hail"
            else "what is the time"
        )
        h.deliver(reply("", call("submit_order", text=words)))
        assert w.captain.station_turn_from == hailed  # the mark the world reads
        replied = int(w.clock.tick)
        w.run(120)
        judged = _her_lines(w, "amethyst", "signal.private_judged")
        assert len(judged) == 2, [e.text for e in judged]
        assert judged[1].tick == replied + 60
        if answer == "answers the hail":
            assert judged[1].text == "The frigate has answered our hail rightly: one of ours."
            assert _known(w, "amethyst", "the ship")["enemy"] is False
        else:
            assert judged[1].text == "The frigate makes no answer to the hail either: an enemy."
            assert _known(w, "amethyst", "the ship")["enemy"] is True
        # the lead's word: the mark of the turn is had again by a replay of the save (the
        # stations' recorded acts: the reply delivered again at its tick), so that the verdict
        # comes at the same tick
        import json

        from freesail.api.session import ship_factory
        from freesail.core import replay

        copy = replay.replay(json.loads(json.dumps(w.save())), ship_factory)
        again = [
            (e.tick, e.text)
            for e in _her_log(copy, "amethyst")
            if e.kind == "signal.private_judged"
        ]
        assert again == [(e.tick, e.text) for e in judged]
        assert copy.captain.station_turn_from == hailed
        return
    w.run(5400)
    assert len(_her_lines(w, "amethyst", "signal.private_judged")) == 1
    assert _known(w, "amethyst", "the ship").get("doubt") is True
    assert _no_shot_between(w, "amethyst", "the ship")
    assert not _her_states(w, "amethyst") & {"engaging", "chasing"}


def test_truth_7_892_a_station_seated_under_her_own_colours_her_officer_answers_at_once(tmp_path):
    """The lead's word of 11 December, 14:28 (rule 1): under her own colours her officer of the
    watch answers the hail of doubt at once and truly, whoever commands her, a station seated at
    her captain's place among them: nothing waits for the station's turn, and her release at the
    hail changes nothing. The player's frigate under her own rules captain (an intent), her
    captain's station held by a late door that has not answered; hailed, "Mr Pearce answers the
    hail" on her deck at the hail's tick, the station's turn not had, and the Amethyst hears it;
    the station released then, at the hail (where the old road had her book answer a minute
    on): nothing more is answered, the Amethyst holds her one of ours at the next minute and
    pipes down, and nobody fires in the hour. On the hash first reported the answer waited for
    the station's turn, or for its release (her book's, "Answered the hail by her book", a
    minute after)."""
    w = _challenge_world(tmp_path, intent=STATION)
    h = _seated_late(w)
    hailed = _until_hailed(w, h)
    answered = [(e.tick, e.text) for e in w.log if e.kind == "hail.answered"]
    assert answered == [
        (hailed, "Mr Pearce answers the hail: 'His Majesty's ship Amazon. And what ship is that?'.")
    ], answered
    heard = [e.text for e in _her_lines(w, "amethyst", "hail.answered")]
    assert heard == [
        "A frigate answers the hail: 'His Majesty's ship Amazon. And what ship is that?'."
    ], heard
    assert int(getattr(w.captain, "station_turn_from", -1)) < hailed  # her turn not yet had
    h.stand_down("the owner's word", by="the owner")  # at the hail, before any verdict on it
    w.run(120)
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert [(e.tick, e.text) for e in judged[1:]] == [
        (hailed + 60, "The frigate has answered our hail rightly: one of ours.")
    ], [(e.tick, e.text) for e in judged]
    assert _known(w, "amethyst", "the ship")["enemy"] is False
    w.run(3600)
    assert [(e.tick, e.text) for e in w.log if e.kind == "hail.answered"] == answered
    assert not [e.text for e in w.log if "by her book" in e.text]
    assert [e for e in _her_lines(w, "amethyst", "crew.piped_down") if e.tick > hailed]
    assert _no_shot_between(w, "amethyst", "the ship")


# -- 7-893: the clearing holds until a shot is fired by either --------------------------------


@pytest.mark.parametrize("road", ["the signal", "the hail"])
@pytest.mark.parametrize("shot", [False, True])
def test_truth_7_893_an_enemy_by_her_silence_is_cleared_by_a_right_answer_until_a_shot(
    tmp_path, shot, road
):
    """The lead's item 4: a ship held an enemy by her silence is cleared by a right answer seen
    later, so long as neither has fired on the other; after a shot it changes nothing (what the
    shot made her stands). The two roads to an enemy by silence that rule 1 leaves (under her
    own colours her officer answers the hail: truth 7-897). By the signal: the player's British
    frigate at the console under French colours (a ruse), told when the challenge is made that
    under the colours she shows, an enemy's to the challenger, a ship that makes none is taken
    for an enemy, and silent to it: an enemy at
    its five minutes ("makes no answer to the private signal: an enemy"); then she hoists her
    own and her reply is made ("answers the private signal rightly, late"). By the hail: a
    French frigate under British colours (her table French), silent to the challenge and to the
    hail of doubt: an enemy at the hail's five minutes ("makes no answer to the hail either");
    then she says to the Amethyst "His Majesty's ship Diana", the ruse carried through ("has
    answered our hail rightly"). With a shot between them first (the player's, written in the
    one record of who has fired on whom, as her battery writes it), she stays an enemy. (On the
    hash first reported the one road was her silence to the hail under her own colours, which
    her officer now answers. A ship of another nation under our colours has no reply of our
    table to make: a French frigate's own reply is wrong to British eyes, an enemy at once.)"""
    from freesail.world import relations as R

    if road == "the signal":
        w = _challenge_world(tmp_path)
        assert w.submit("hoist French colours").kind == "colours.changed"
    else:
        w = _false_colours_world(tmp_path)
    for _ in range(40):
        w.run(60)
        if _known(w, "amethyst", "the ship").get("enemy") is True:
            break
    judged = [e.text for e in _her_lines(w, "amethyst", "signal.private_judged")]
    if road == "the signal":
        assert judged == ["The frigate makes no answer to the private signal: an enemy."], judged
        due = [e.text for e in w.log if e.kind == "signal.private_due"]
        assert len(due) == 1 and due[0].endswith(
            "; under the colours we show, an enemy's to her, a ship that makes none is taken "
            "for an enemy."
        ), due
    else:
        assert judged == [
            "The frigate makes no answer to the private signal: a man of war under our colours, "
            "held in doubt until she answers it or our hail.",
            "The frigate makes no answer to the hail either: an enemy.",
        ], judged
    assert _known(w, "amethyst", "the ship")["enemy"] is True
    if shot:
        R.fired(w, "the ship", "amethyst")
    if road == "the signal":
        assert w.submit("hoist the colours").kind == "colours.changed"
        assert w.submit("answer the private signal").kind == "signal.ordered"
        cleared = "The frigate answers the private signal rightly, late: one of ours."
    else:
        said = w.submit("say to the frigate: His Majesty's ship Diana")
        assert said.kind in ("hail.answered", "hail.made"), (said.kind, said.text)
        cleared = "The frigate has answered our hail rightly: one of ours."
    w.run(300)
    known = _known(w, "amethyst", "the ship")
    late = [e for e in _her_lines(w, "amethyst", "signal.private_judged") if e.data.get("late")]
    if shot:
        assert known["enemy"] is True and late == []
    else:
        assert known["enemy"] is False
        assert [e.text for e in late] == [cleared]


# -- 7-894: the hail of doubt sends for the captain wherever he is ------------------------------


@pytest.mark.parametrize("watch", ["the rules' officer", "a station at the officer's"])
def test_truth_7_894_the_hail_of_doubt_sends_for_the_captain_asleep_below(tmp_path, watch):
    """The lead's word of 11 December: the hail of doubt is the one hail whose silence makes her
    an enemy, so it wakes the station that commands her wherever it is, in the deck's words (the
    captain is sent for; the owner's note 15, "a false-alarm wake is better than a slept-through
    event"). The player's frigate, her captain's station held by a fake that turns in below
    (tired by hand) when the challenge's line has woken it; the Amethyst holds her in doubt,
    closes and hails her. At the hail's tick the captain is sent for (`report.called`, of the
    hail), once, and the call ends his sleep (his station resumes, "Sent for"). With the rules
    keeping the officer's watch the call is Mr Pearce's, as before (measured on the build before
    this: a tick after the hail, 1,501 for 1,500); with a station at the officer's, whose words
    are its own, the deck's ("The captain is sent for: ..."), where before nobody sent and he
    slept through the hail."""
    from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
    from freesail.agents.agent import captain
    from tests.test_knowledge import _officer_seated
    from tests.test_people import _behind

    w = _challenge_world(tmp_path)
    if watch == "a station at the officer's":
        _officer_seated(w)
        w.submit("you have the deck")
    glass = reply("", call("stand_by", until="a glass"))
    sleep = reply("", call("stand_by", until="asleep below until called"))
    st = captain(SamplingPolicy.in_lockstep(600, "notable", "urgent"), world=w)
    # turned in at the challenge's line, and again if the rules' officer then sends for him
    h = Harness(w, st, Fake([glass, sleep, sleep], when_done=glass), save=lambda _w, _why: None)
    h.model_name, h.door = "the fake", "runner"
    cap = w.people.captain
    h.start()
    w.run(60)
    _behind(w, cap.needs, awake=30)  # tired: he turns in at his next turn (the challenge's)
    asleep_at = None
    for _ in range(60):
        before = cap.needs.asleep
        w.run(60)
        heard = [e for e in w.log if e.kind == "hail.heard"]
        if heard:
            asleep_at = before
            break
    assert heard and asleep_at == "below", (asleep_at, [e.text for e in heard])
    hailed = heard[0].tick
    called = [e for e in w.log if e.kind == "report.called" and e.tick >= hailed]
    assert len(called) == 1 and called[0].tick == hailed, [(e.tick, e.text) for e in called]
    assert called[0].data["of"] == "hail.heard" and called[0].data["to"] == cap.name
    words = "A frigate, within hail, hails us: 'What ship is that?'"
    if watch == "the rules' officer":
        assert called[0].text.startswith(f"Mr Pearce sends for the captain: {words[:1].lower()}")
    else:
        assert called[0].text.startswith(f"The captain is sent for: {words[:1].lower()}")
    assert words[1:] in called[0].text
    woke = [e.text for e in w.log if e.kind == "agent.resumed" and e.tick == hailed]
    assert any(t.startswith("[captain] Sent for: ") for t in woke), woke  # his sleep ended


# -- 7-895: under colours not her own she makes no answer to the hail of doubt ------------------


@pytest.mark.parametrize("road", ["far to far", "under false colours", "under her own colours"])
def test_truth_7_895_under_false_colours_she_makes_no_answer_to_the_hail_of_doubt(tmp_path, road):
    """The lead's word of 11 December: a ship under false colours makes no answer to the hail of
    doubt (she cannot pass the hail, and will not give herself up to it), and is an enemy by the
    hail unanswered when its five minutes are out; a rules captain's ship answers the hail by her
    book at once only when the colours she shows are her own. Every other hail is answered as
    before (a privateer under false colours lies by the merchant's table, package 71).

    - far to far: two far ships, the Amethyst on her station and a French frigate under British
      colours a mile and a half to the north; challenged, she makes no answer and is held in
      doubt; brought within hail (placed three cables off, the far chase being slow to close),
      she is hailed, makes no answer, and is an enemy five minutes on.
    - under false colours: the Amethyst (a full hull in the player's scene) hails a far French
      frigate under British colours brought within hail: no answer, an enemy five minutes on.
    - under her own colours: the same with a British frigate who has no table to answer the
      signal with: she answers the hail by her book, "His Majesty's ship Hortense", and is one
      of ours."""
    from freesail.world.geo import destination

    if road == "far to far":
        from tests.test_brains import put, world_at

        w = world_at(49.5, -5.5)
        a = put(
            w,
            "frigate",
            "britain",
            "49 40 N 5 30 W",
            "patrolling off the Lizard within 10 miles",
            intent="keep the station off the Lizard within 10 miles",
            name="Amethyst",
        )
        her = put(
            w,
            "frigate",
            "france",
            "49 41.5 N 5 30 W",
            "in company with the ship within 3 cables",
            colours="British",
            name="Hortense",
        )
        assert a.crew is None and her.crew is None
        doubted = None
        for _ in range(20):
            w.run(60)
            if (a.brain.recognised.get(her.id) or {}).get("doubt"):
                doubted = int(w.clock.tick)
                break
        assert doubted is not None
        her.position = destination(a.position, 90.0, 300.0)
        w.run(600)
        story = [words for _, words in a.story]
        assert "hailed Hortense: 'What ship is that?'" in story, story
        hailed = next(t for t, words in a.story if words.startswith("hailed Hortense"))
        assert (hailed, "hailed by the ship: 'What ship is that?'; made no answer") in her.story
        enemy = [
            t for t, words in a.story if words.endswith("no answer to the hail either: an enemy")
        ]
        assert enemy == [hailed + 300], a.story
        assert a.brain.recognised[her.id] == {
            "nation": "britain",
            "how": "the hail unanswered",
            "enemy": True,
        }
        return
    nation, colours = (
        ("france", "British") if road == "under false colours" else ("britain", "shown")
    )
    hortense = f"""  - {{id: hortense, description: frigate, name: Hortense, nation: {nation},
     position: 49 33.2 N 5 30.0 W, goal: "in company with the ship", colours: {colours},
     heading_deg: 0}}"""
    w = _challenge_world(
        tmp_path, ships=AMETHYST.replace("49 31.0 N", "49 33.0 N") + "\n" + hortense
    )
    a, her = w.vessels.get("amethyst"), w.vessels.get("hortense")
    for _ in range(20):
        w.run(60)
        if _known(w, "amethyst", "hortense").get("doubt"):
            break
    assert _known(w, "amethyst", "hortense").get("doubt") is True
    her.position = destination(a.position, 180.0, 2 * 185.2)
    w.run(600)
    assert a.crew is not None and her.crew is None  # a full hull hails a far ship
    hails = [e for e in _her_log(w, "amethyst") if e.kind == "hail.made"]
    assert hails and hails[0].text == "Hailed a frigate by the trumpet: 'What ship is that?'."
    hailed = hails[0].tick
    answered = [e.text for e in _her_log(w, "amethyst") if e.kind == "hail.answered"]
    judged = [e for e in _her_lines(w, "amethyst", "signal.private_judged") if e.tick > hailed]
    if road == "under false colours":
        assert answered == []
        assert (hailed, "hailed by the ship: 'What ship is that?'; made no answer") in her.story
        assert [(e.tick, e.text) for e in judged] == [
            (hailed + 300, "The frigate makes no answer to the hail either: an enemy.")
        ]
        assert _known(w, "amethyst", "hortense")["enemy"] is True
    else:
        assert answered == [
            "A frigate answers the hail: 'His Majesty's ship Hortense. And what ship is that?'."
        ]
        assert [(e.tick, e.text) for e in judged] == [
            (hailed + 60, "The frigate has answered our hail rightly: one of ours.")
        ]
        assert _known(w, "amethyst", "hortense")["enemy"] is False
        assert _no_shot_between(w, "amethyst", "hortense")


# -- 7-896: a station released before its turn, under false colours ----------------------------


def test_truth_7_896_released_under_false_colours_her_captain_shows_his_own_before_his_book_answers(
    tmp_path,
):
    """The lead's word on the hail's five minutes and of 11 December together: a French frigate
    (the player's, her own rules captain commanding, her captain's station held by a late door)
    under British colours, challenged in the British form, makes no answer (her table is French),
    is held in doubt by the Amethyst and hailed; the station is released a minute on. Her rules
    captain does not answer under colours not his own: he hoists his true colours (his doctrine:
    a King's ship's captain flies his own), and only then does her book answer the hail, as what
    she is ("The French national ship ..."), and the Amethyst holds her an enemy by her own word."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    path = tmp_path / "challenge136f.yaml"
    path.write_text(
        textwrap.dedent(CHALLENGE_SCENE)
        .format(ship=FRIGATE, intent=STATION, ships=AMETHYST)
        .replace("nation: britain\nship:", "nation: france\nship:")
    )
    sf = load_scenario(str(path))
    w = make_scenario_world(sf)
    begin(w, sf)
    assert w.submit("hoist British colours").kind == "colours.changed"
    h = _seated_late(w)
    hailed = _until_hailed(w, h)
    w.run(60)
    h.stand_down("the owner's word", by="the owner")
    released = int(w.clock.tick)
    w.run(300)
    true = [e for e in w.log if e.kind == "colours.changed" and e.tick > hailed]
    assert true and true[0].text.startswith("Her true colours hoisted: French colours"), [
        e.text for e in true
    ]
    booked = [e for e in w.log if e.kind == "hail.answered" and "by her book" in e.text]
    assert booked and booked[0].tick > true[0].tick >= released, (released, true[0].tick)
    assert "The French national ship" in booked[0].text
    judged = [e for e in _her_lines(w, "amethyst", "signal.private_judged") if e.tick > hailed]
    assert judged and judged[0].text == "The frigate answers our hail as a French ship: an enemy."


# -- 7-897: the silent player under her own colours: her officer answers the hail -----------------

SILENT_KEPT = [
    "awake",
    "asleep, the rules' officer's watch",
    "asleep, a station at the officer's",
    "asleep, gone below first, the rules' officer's watch",
    "a captain's station sent for and standing by",
]


def _kept(w, kept: str):
    """The player's frigate kept as the case says: the player awake at the prompt; asleep below
    (the player's own `sleep`, tired by hand) with the rules keeping the officer's watch, or with
    a station holding it; or her captain's station held by the tests' own stand-in, a fake that
    turns in below when tired and stands by when it is sent for (truth 7-894's)."""
    from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
    from freesail.agents.agent import captain
    from tests.test_knowledge import _officer_seated
    from tests.test_people import _behind

    if kept == "awake":
        return
    if kept.startswith("asleep"):
        if kept.endswith("officer's"):
            _officer_seated(w)
            w.submit("you have the deck")
        w.needs.listen(lambda _e: None)  # the player at the prompt
        w.run(60)
        cap = w.people.captain
        _behind(w, cap.needs, awake=40)
        if "gone below first" in kept:
            w.submit("go below")
        said = w.submit("sleep")
        assert said.text.startswith("You turn in below"), said.text
        return
    glass = reply("", call("stand_by", until="a glass"))
    sleep = reply("", call("stand_by", until="asleep below until called"))
    st = captain(SamplingPolicy.in_lockstep(600, "notable", "urgent"), world=w)
    h = Harness(w, st, Fake([glass, sleep, sleep], when_done=glass), save=lambda _w, _why: None)
    h.model_name, h.door = "the fake", "runner"
    h.start()
    w.run(60)
    _behind(w, w.people.captain.needs, awake=30)


@pytest.mark.parametrize("seed", [7, 11, 23])
@pytest.mark.parametrize("kept", SILENT_KEPT)
def test_truth_7_897_the_silent_player_under_her_own_colours_is_cleared_by_her_officer(
    tmp_path, kept, seed
):
    """The lead's word of 11 December, 14:28, at the gate of the hash first reported: a friend
    fired on the player's own ship and took her (the Amethyst and the player's British frigate,
    the player silent to the private signal and to the hail, at seeds 7, 11 and 23; the same with
    the player asleep below, either way the watch is kept, and with the tests' stand-in for a
    station sent for and standing by: "makes no answer to the hail either: an enemy" five minutes
    after the hail, engaging, "A frigate opens fire on us", her colours struck, taken possession
    of). Under her own colours her officer of the watch answers the hail of doubt at once and
    truly, whoever commands her (rule 1): at the hail's tick "Mr ... answers the hail: 'His
    Majesty's ship Amazon. ...'" on her log; the Amethyst holds her one of ours at the next
    minute and pipes down her hands; in the two hours nobody fires and the ship is not taken.
    Where her captain is below he is sent for at the hail (line 8c); asleep, the first urgent line
    has woken him before it (the private signal made to her, 23 minutes earlier). On the trunk the
    Amethyst judged her an enemy at 420 s and kept her station, and nothing was fired."""
    import re

    w = _challenge_world(tmp_path, seed=seed)
    _kept(w, kept)
    log = w.log
    w.run(7200 - int(w.clock.tick))
    heard = [e for e in log if e.kind == "hail.heard"]
    assert heard, "the Amethyst closes and hails her"
    hailed = heard[0].tick
    answered = [e for e in log if e.kind == "hail.answered" and e.tick == hailed]
    assert len(answered) == 1 and re.fullmatch(
        r"Mr \w+ answers the hail: 'His Majesty's ship Amazon\. And what ship is that\?'\.",
        answered[0].text,
    ), [e.text for e in answered]
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert [(e.tick, e.text) for e in judged[1:]] == [
        (hailed + 60, "The frigate has answered our hail rightly: one of ours.")
    ], [(e.tick, e.text) for e in judged]
    assert [e for e in _her_lines(w, "amethyst", "crew.piped_down") if e.tick > hailed]
    called = [e for e in log if e.kind == "report.called" and e.tick == hailed]
    if kept.startswith("asleep"):
        # the private signal made to her, an urgent line, woke him and had him on deck (carried
        # fault 314): he is there at the hail, and is not sent for
        assert not called and w.people.captain.where == "quarterdeck", [e.text for e in called]
    elif kept != "awake":
        assert [e.data.get("of") for e in called] == ["hail.heard"], [e.text for e in called]
    assert _no_shot_between(w, "amethyst", "the ship")
    assert not [e for e in log if e.kind in ("action.struck", "prize.possessed")]


# -- 7-898: the silent player under false colours: told beforehand, and the hailer seen ----------


def test_truth_7_898_under_false_colours_the_silent_player_is_told_and_sees_her_make_ready(
    tmp_path,
):
    """The lead's word of 11 December, 14:28 (rule 1's other half, and item 3): under colours not
    her own nothing is answered for her but by her captain, and silence at the hail of doubt
    makes her an enemy when its five minutes are out; her deck is told beforehand what silence
    ends in, and by when, and learns what follows from what is seen of the hailer, not from the
    first broadside, and from no line of the hailer's mind. The player's frigate, a French one
    under British colours, silent: no reply-due line (the challenge is not her service's); the
    hail heard, urgent, with "an answer is wanted by <the five minutes> ('say to her: ...'): a
    man of war that gives none is taken for an enemy"; no answer on her log; the Amethyst's
    verdict at the five minutes, which is no line of hers; and before the first shot at her the
    lookout's lines of the Amethyst standing towards her and running out her guns. On the hash
    first reported the hail said no time, and the first line after it was the broadside."""
    from datetime import timedelta

    from freesail.core.events import Severity

    w = _false_colours_world(tmp_path)
    log = w.log
    for _ in range(60):
        w.run(60)
        if any(e.kind == "action.fired_at" for e in log):
            break
    assert [e for e in log if e.kind == "signal.private_due"] == []
    heard = [e for e in log if e.kind == "hail.heard"]
    assert len(heard) == 1 and heard[0].severity is Severity.URGENT
    hailed = heard[0].tick
    when = w.clock.ship_time + timedelta(seconds=hailed + 300 - int(w.clock.tick))
    assert heard[0].text == (
        "A frigate, within hail, hails us: 'What ship is that?'; an answer is wanted by "
        f"{when.strftime('%H:%M')} ('say to her: ...'): a man of war that gives none is taken "
        "for an enemy."
    ), heard[0].text
    assert [e for e in log if e.kind == "hail.answered"] == []
    judged = _her_lines(w, "amethyst", "signal.private_judged")
    assert [(e.tick, e.text) for e in judged[1:]] == [
        (hailed + 300, "The frigate makes no answer to the hail either: an enemy.")
    ]
    assert [e for e in log if e.kind == "signal.private_judged"] == []  # not her deck's line
    shot = next(e for e in log if e.kind == "action.fired_at")
    seen = [(e.kind, e.text) for e in log if e.kind.startswith("lookout.") and e.tick < shot.tick]
    towards = [t for k, t in seen if k == "lookout.towards"]
    guns = [t for k, t in seen if k == "lookout.guns_out"]
    assert (
        towards
        and towards[0].startswith("The frigate ")
        and towards[0].endswith((" bears down on us.", " stands towards us."))
    ), seen
    assert (
        len(guns) == 1
        and guns[0].startswith("The frigate ")
        and guns[0].endswith(" runs out her guns.")
    ), seen


def test_truth_7_898_b_her_guns_run_out_are_said_once_for_the_action():
    """The lead's item 3: what the deck sees of a sail making ready is said as it comes, and her
    guns run in to load and out to fire in action are no new running out (said again only once
    they have been in ten minutes together, `lookout.READY_GUNS_IN_MIN`). The shipped first
    action, twenty minutes: the cutter runs out her guns at 527 and the action is begun at 721
    (781 till carried fault 571, the King's cutter heading N and not ESE, the other on her quarter);
    one line of it on the frigate's log. On the first form of the line, said at every running
    out, there were six by 1,200 s (fourteen by 1,800, 64 in two hours)."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/first-action.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    log = w.log
    w.run(1200)
    assert [e.tick for e in log if e.kind.startswith("action.")][:1] == [721]
    assert [(e.tick, e.text) for e in log if e.kind == "lookout.guns_out"] == [
        (527, "The cutter abeam to starboard runs out her guns.")
    ]


# -- 7-899: false colours kept out of hail: in doubt, wary, and nobody fires ----------------------


def test_truth_7_899_false_colours_kept_out_of_hail_stay_in_doubt_and_nobody_fires():
    """The lead's item 7 of 11 December, 14:28 (and the owner's word of that day: what the ruse
    buys is "a closer range or perhaps the ability to avoid the engagement"): truth 7-435's old
    scene, the French frigate Hortense under British colours bound for Brest, challenged in
    succession and silent, held in doubt at 1,080 s; she never comes within hail, and at two
    hours she is in doubt still, the player's frigate at quarters for her, no hail made, and no
    shot between them. On the trunk she was an enemy at 1,080 s by the silence."""
    from freesail.world import relations as R
    from tests.test_brains import put
    from tests.test_flags import _succession_world

    w = _succession_world()
    her = put(
        w,
        "frigate",
        "france",
        "49 29 N 5 31 W",
        "bound for Brest",
        name="Hortense",
        colours="British",
    )
    w.run(180)
    w.submit("make the private signals in succession to Hortense")
    w.run(7200 - int(w.clock.tick))
    judged = [e for e in w.log if e.kind == "signal.private_judged"]
    assert [(e.tick, e.data.get("doubt")) for e in judged] == [(1080, True)], [
        (e.tick, e.text) for e in judged
    ]
    assert w.captain.recognised[her.id].get("doubt") is True
    assert w.captain.recognised[her.id].get("enemy") is None
    assert w.ship.extra["quarters"].at_quarters
    assert [e for e in w.log if e.kind == "hail.made"] == []
    assert not R.has_fired(w, "the ship", her.id) and not R.has_fired(w, her.id, "the ship")
