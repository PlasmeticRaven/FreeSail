"""Package 95 (docs/design/Design-SailByName.md): the sail by her name.

One resolver for a sail named in words (`world.lookout.Lookout.sail_named`), read as the
lookout's own line backwards: a name the deck knows over all; the kind by the words made out
of her, the quarter, the bearing and the distance, each narrowing the sails in sight; the
closer where more than one remains. Used by `make her out`, `the glass on`, `hail the`, `the
bearing of`, `give chase`, `pull for` and `send the boat to the <ship>`. Truths 7-395 to
7-397 and 7-399 are in tests/test_known_truths.py, calling here.
"""

from __future__ import annotations

import math
import re
from pathlib import Path

import pytest

from freesail.core import replay
from freesail.world.geo import destination
from freesail.world.lookout import read_sail_words
from freesail.world.ships import vessel_from_spec
from tests.test_known_truths import _gerrans_world

FIXTURES = Path(__file__).resolve().parent / "fixtures"

# Three sails about the frigate off the Lizard, all lying to, in daylight: two brig-sloops
# of war and a merchant brig, and a fourth brig-sloop far on the bow (the bearing, the
# distance and the nearest-of-kind rule each pick another sail).
NEAR = (
    # id, name, description, nation, bearing (true), miles
    ("swift", "Swift", "brig-sloop", "britain", 200.0, 0.30),
    ("raven", "Raven", "brig-sloop", "france", 45.0, 0.36),
    ("nancy", "Nancy", "merchant brig", "britain", 115.0, 0.25),
    ("wasp", "Wasp", "brig-sloop", "britain", 47.0, 1.9),
)


def sails_about(sails=NEAR, hour: int = 11, settle_s: int = 120):
    """The frigate (heading north, lying to by the scenario) with the sails placed about
    her by true bearing and miles, made out by the tops as the distance allows."""
    world = _gerrans_world(ship="data/ships/frigate-36.yaml", lat=49.80, lon=-5.0, hour=hour)
    for vid, name, description, nation, bearing, nm in sails:
        world.vessels.serial += 1
        v = vessel_from_spec(
            world,
            {
                "id": vid,
                "description": description,
                "name": name,
                "nation": nation,
                "position": destination(world.position, bearing, nm * 1852.0).to_dict(),
                "goal": "bound for 49 48 N 4 30 W",
            },
            world.vessels.serial,
        )
        v.plan = [("lie_to", math.inf)]
        world.vessels.add(v)
    world.run(settle_s)
    return world


def _id_of(world, e) -> str:
    return str(e.data.get("id") or "")


def _relative(world, vid: str) -> str:
    """The lookout's words for where a sail lies from the head, as `the strangers` say."""
    for item in world.readings["strangers"]["items"]:
        if item["id"] == vid:
            return item["relative"]
    raise AssertionError(f"{vid} not in sight")


def _point(world, vid: str) -> str:
    for item in world.readings["strangers"]["items"]:
        if item["id"] == vid:
            return item["bearing"]
    raise AssertionError(f"{vid} not in sight")


def _judged_nearest(world, *vids: str) -> str:
    """Of the sails named, the one the lookout judges the nearest, which is what the deck knows."""
    judged = {str(s.feature.modern): s.judged_m for s in world.lookout.sightings}
    return min(vids, key=judged.__getitem__)


# ---------------------------------------------------------------------------
# The words read
# ---------------------------------------------------------------------------


def test_the_lookouts_line_is_read_back_into_its_clauses_commas_or_none():
    said = read_sail_words("the brig on the larboard quarter, bearing NE by N, distant a mile")
    assert said is not None
    assert said.name == "brig" and said.kind == ("brig",)
    assert said.quarter == ("quarter", "larboard")
    assert abs(said.bearing_deg - 33.75) < 1e-9
    assert abs(said.distance_m - 1852.0) < 1e-9
    same = read_sail_words("brig on the larboard quarter bearing ne by n distant a mile")
    assert same == said
    loose = read_sail_words("the sail bearing NE, four cables off, right ahead")
    assert loose.name == "" and loose.kind == () and loose.quarter == ("ahead", None)
    assert abs(loose.bearing_deg - 45.0) < 1e-9 and abs(loose.distance_m - 4 * 185.2) < 1e-9
    beam = read_sail_words("the schooner abeam to port")
    assert beam.kind == ("schooner",) and beam.quarter == ("beam", "larboard")
    war = read_sail_words("the French man-of-war distant two leagues")
    assert war.kind == ("french", "war") and abs(war.distance_m - 6 * 1852.0) < 1e-9
    assert read_sail_words("the Raven").name == "raven"


# ---------------------------------------------------------------------------
# Truth 7-395: the narrowing, four cases
# ---------------------------------------------------------------------------


def test_the_kind_by_the_words_made_out_picks_her_over_a_nearer_sail():
    """The kind: 'the brig-sloop' is no rig word of the old reading (refused before); every
    word of it among the words made out of her, the nearer merchant brig left aside."""
    world = sails_about()
    assert _relative(world, "nancy") and _relative(world, "swift")
    e = world.submit("the glass on the brig-sloop")
    assert e.kind == "lookout.glass", e.text
    # the nearer brig-sloop by the lookout's judgement, and not the merchant brig
    assert _id_of(world, e) == _judged_nearest(world, "swift", "raven")
    e = world.submit("make out the merchant brig")
    assert e.kind == "lookout.made_out" and _id_of(world, e) == "nancy", e.text


def test_the_kind_and_the_quarter_pick_the_farther_of_two_alike():
    """The kind and the quarter: of the two brig-sloops near, the one on the starboard bow, where
    'make out the brig' gives the nearest of the three by the lookout's judgement."""
    world = sails_about()
    assert _relative(world, "raven") == "on the starboard bow"
    plain = world.submit("make out the brig")
    assert _id_of(world, plain) == _judged_nearest(world, "nancy", "swift", "raven")
    e = world.submit("make out the brig on the starboard bow")
    assert e.kind == "lookout.made_out" and _id_of(world, e) == "raven", e.text
    h = world.submit("hail the brig on the starboard bow: what ship is that?")
    assert h.kind in ("hail.made", "hail.answered") and h.data["id"] == "raven", h.text
    h = world.submit("hail the brig on the starboard bow what ship is that")
    assert h.data["id"] == "raven" and h.data["words"] == "what ship is that", h.text


def test_the_quarter_and_the_bearing_name_a_sail_with_no_kind_said():
    """The quarter and the bearing: 'the sail on the starboard quarter, bearing ESE' is the
    merchant brig; the bearing of her by the same words."""
    world = sails_about()
    point = _point(world, "nancy")
    where = _relative(world, "nancy")
    e = world.submit(f"make out the sail {where}, bearing {point}")
    assert e.kind == "lookout.made_out" and _id_of(world, e) == "nancy", e.text
    b = world.readings.value("bearing_of", f"the sail {where} bearing {point}")
    assert b is not None
    assert (
        abs(
            math.degrees(b)
            - next(
                i["bearing_deg"] for i in world.readings["strangers"]["items"] if i["id"] == "nancy"
            )
        )
        < 15.0
    )


def test_the_bearing_and_the_distance_pick_the_far_sail_on_the_same_bearing():
    """The bearing and the distance: the Raven and the Wasp bear NE, at a third of a mile and
    at two miles; 'distant two miles' is the Wasp, 'distant four cables' the Raven, and the
    glass, the bearing and the chase take the same words."""
    world = sails_about()
    assert _point(world, "raven") == _point(world, "wasp") == "NE"
    far = world.submit("the glass on the sail bearing NE distant two miles")
    assert far.kind == "lookout.glass" and _id_of(world, far) == "wasp", far.text
    near = world.submit("make out the sail bearing NE, distant four cables")
    assert _id_of(world, near) == "raven", near.text
    chase = world.submit("give chase to the brig bearing NE distant two miles")
    assert chase.kind == "helm.set" and "bearing NE" in chase.text, chase.text
    assert world.ship.extra.get("chase", {}).get("id", "wasp") in ("wasp", "sail:wasp")


# ---------------------------------------------------------------------------
# Truth 7-396: the closer where ambiguity remains; none refused with the strangers
# ---------------------------------------------------------------------------


def test_two_sails_answering_alike_give_the_closer_and_none_is_refused_with_the_strangers():
    world = sails_about()
    # both brig-sloops on the bow answer 'the brig-sloop bearing NE': the Raven, the closer
    e = world.submit("make out the brig-sloop bearing NE")
    assert _id_of(world, e) == "raven", e.text
    # a clause that leaves no sail is refused, the strangers' own words given
    e = world.submit("make out the brig right astern")
    assert e.kind == "order.rejected", e.text
    # one quoted form (the lead's nudge 290, `lookout.quoted_words`): was "'the brig right astern'"
    assert "Nothing in sight answers to 'brig right astern'; the strangers: " in e.text
    assert "a brig-sloop of war on the starboard bow, bearing NE" in e.text
    e = world.submit("hail the sail bearing W: what ship is that?")
    assert e.kind == "order.rejected", e.text


# ---------------------------------------------------------------------------
# Truth 7-397: a name over all
# ---------------------------------------------------------------------------


def test_a_name_over_all_against_a_nearer_sail_of_the_same_kind_and_bearing():
    """The Wasp, two miles off on the Raven's bearing, by her name: the glass, the bearing
    and make out take her though the Raven is nearer, of the same kind and quarter, and
    though the words that follow her name would give the Raven."""
    world = sails_about()
    e = world.submit("the glass on the Wasp")
    assert e.kind == "lookout.glass" and _id_of(world, e) == "wasp", e.text
    e = world.submit("make out the Wasp on the starboard bow distant four cables")
    assert _id_of(world, e) == "wasp", e.text
    assert world.readings.value("bearing_of", "the Wasp") is not None


# ---------------------------------------------------------------------------
# The boat: `pull for` and `send the boat to the <ship>` by the lookout's words
# ---------------------------------------------------------------------------


def two_brigs_by():
    """The frigate hove to; the merchant brigs Lynx a third of a mile east and Nancy a third
    of a mile west, each hove to with a captain of her own (82b's three hulls' form)."""
    from tests.test_crews import hove_to_world

    w = hove_to_world()
    for words in (
        'ship: a merchant brig "Lynx" of Britain at 49 30 N 5 29.5 W, bound for Falmouth',
        'ship "Lynx": intent bound for Falmouth',
        'ship "Lynx": order heave to for a watch',
        'ship: a merchant brig "Nancy" of Britain at 49 30 N 5 30.5 W, bound for Falmouth',
        'ship "Nancy": intent bound for Falmouth',
        'ship "Nancy": order heave to for a watch',
    ):
        e = w.world_order(words)
        assert e.data.get("result") == "done", e.text
    w.run(61)
    return w


def _bearing_of_sail(w, name: str) -> str:
    vid = w.vessels.find(name).id
    return next(i["bearing"] for i in w.readings["strangers"]["items"] if i["id"] == vid)


def test_the_boat_is_sent_to_a_sail_named_as_the_lookout_names_her_and_the_refusal_says_how():
    w = two_brigs_by()
    assert _bearing_of_sail(w, "Lynx") == "E" and _bearing_of_sail(w, "Nancy") == "W"
    # the refusal at sea names the form for a sail within a boat's pull
    e = w.submit("send the boat ashore")
    assert e.kind == "order.rejected", e.text
    assert "'send the boat to the <ship> with <persons>'" in e.text, e.text
    # the boat sent to the brig bearing E by the lookout's words, not by her name
    w.people.find("the captain")  # the company mustered
    master = next(p for p in w.own.people.people if p.id == "master")
    e = w.submit(f"send the boat to the brig bearing E with {master.name}")
    assert e.kind in ("evolution.started", "order.accepted"), e.text
    assert w.dealings.boat.away, e.text
    started = [x for x in w.log if "alongside her in some" in x.text]
    # which brig is read from the errand's own record, the Lynx's id; her people name her as
    # they make her out, never by a name not had (the lead's nudge 290; was: "Lynx" in the words)
    assert started and started[-1].data.get("ship") == w.vessels.find("Lynx").id, started
    assert "the merchant brig" in started[-1].text and "Lynx" not in started[-1].text


def test_the_manned_boat_pulls_for_the_sail_by_the_lookouts_words():
    w = two_brigs_by()
    assert w.submit("go to the launch").kind == "person.aboard"
    e = w.submit("pull for the brig bearing W")
    # her people name her as they make her out, never by a name they have not had (the lead's
    # nudge 290); which brig she pulls for is read from the coxswain's mark, the Nancy's id
    # (was: "Nancy" in the words)
    from freesail.physics.oars import oars_of

    mark = oars_of(w.hulls[w.followed].ship).pulling_for
    assert e.kind == "boat.oars" and "the merchant brig" in e.text, e.text
    assert mark.get("vessel") == w.vessels.find("Nancy").id and "Nancy" not in e.text, mark
    e = w.submit("pull for the brig bearing N")
    assert e.kind == "order.rejected" and "as the lookout names her" in e.text, e.text


# ---------------------------------------------------------------------------
# The lookout's hail of the pilot's cutter (the brig off Falmouth's lesson 2)
# ---------------------------------------------------------------------------


def test_the_lookouts_hail_of_the_pilots_cutter_is_his_hail_not_the_ports_verb():
    from freesail.agents import Reply
    from freesail.orders import stations
    from tests.test_wardroom_doors import EVERY, LOOKOUT, off_the_lizard, order, seated

    world = off_the_lizard()
    seated(
        world, LOOKOUT, [order("hail The pilot's cutter is out of sight to the westward"), Reply()]
    )
    world.run(EVERY)
    hails = [e for e in world.log if e.kind == "agent.hail"]
    assert hails and hails[0].text == (
        "The lookout, from the masthead: The pilot's cutter is out of sight to the westward"
    )
    assert not [e for e in world.log if e.kind in ("agent.refused", "order.rejected")]
    # the port's verb keeps its own words whole
    for words in ("hail the pilot", "hail the pilot's cutter", "hail for a pilot"):
        assert stations.recognises(words) is None, words
    # and the captain's `hail the pilot` at the prompt is the port's, as on the trunk
    e = off_the_lizard().submit("hail the pilot")
    assert e.kind == "order.rejected" and "There is no pilot to hail" in e.text, e.text


# ---------------------------------------------------------------------------
# Truth 7-399: the recorded passages unmoved (a proof by toggle)
# ---------------------------------------------------------------------------

# The kinds of line in which a sail is named: the lookout's, the hail's, the signals', the
# chase's helm, and every order given or refused.
NAMING_KINDS = ("lookout.", "hail.", "signal.", "helm.set", "order.", "agent.")


def _passage(path: str, minutes: int, on: bool) -> tuple[dict[str, int], list[str]]:
    """The scenario at `path` played `minutes` by its rules captains with the resolver on or
    off: the count of the log's lines by kind, and the texts of the lines that name a sail."""
    from freesail.world import lookout as L
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    was = L.SAIL_BY_NAME
    L.SAIL_BY_NAME = on
    try:
        sf = load_scenario(path)
        w = make_scenario_world(sf)
        begin(w, sf)
        for _ in range(minutes):
            w.run(60)
    finally:
        L.SAIL_BY_NAME = was
    counts: dict[str, int] = {}
    for e in w.log:
        counts[e.kind] = counts.get(e.kind, 0) + 1
    named = [f"{e.tick} {e.kind} {e.text}" for e in w.log if e.kind.startswith(NAMING_KINDS)]
    return counts, named


RECORDED = (
    # the encounter's chase after the private signal (truth 7-144), the convoy's escort and
    # her charges (7-145), the first action to its strike (7-139's ground)
    ("data/scenarios/encounter.yaml", 45),
    ("data/scenarios/convoy.yaml", 40),
    ("data/scenarios/first-action.yaml", 60),
)


def recorded_passages_name_their_sails_as_before() -> None:
    """Every line of the recorded passages that names a sail (the lookout's, the hail's, the
    signals', the chase's helm, the orders given and refused) and every count of the log's
    lines by kind is the same with the resolver on as with it off; and each passage has
    sails named in it, so that the proof is not empty. Run by truth 7-399 alone (a minute:
    six passages played)."""
    for path, minutes in RECORDED:
        on_counts, on_named = _passage(path, minutes, on=True)
        off_counts, off_named = _passage(path, minutes, on=False)
        assert on_counts == off_counts, path
        assert on_named == off_named, path
        assert sum(1 for t in on_named if " lookout." in t) >= 1, path


# ---------------------------------------------------------------------------
# Truth 7-398: the identified sail named in the rows, and forgotten when lost
# ---------------------------------------------------------------------------


def _item(world, vid: str) -> dict:
    return next(i for i in world.readings["strangers"]["items"] if i["id"] == vid)


def _move(world, vid: str, bearing: float, nm: float) -> None:
    v = world.vessels.get(vid)
    v.position = destination(world.position, bearing, nm * 1852.0)


def test_a_sail_hailed_and_answered_is_named_in_the_rows_and_forgotten_when_lost():
    """The Raven and the Swift read alike ("a brig-sloop of war") until the Raven answers
    the hail with her name: then `the strangers`, `what is in sight` and `a sail in sight`
    name her, the Swift still a brig-sloop of war, and the strangers' item carries her
    name. Lost sight of, her name goes with her; closed and made out again, she is a
    brig-sloop of war until she is spoken again. The lookout's lines are his as before."""
    world = sails_about()
    raven, swift = _item(world, "raven"), _item(world, "swift")
    assert raven["name"] is None and swift["name"] is None
    assert raven["words"].startswith("a brig-sloop of war")
    assert swift["words"].startswith("a brig-sloop of war")
    e = world.submit("hail the brig bearing NE distant two cables: what ship is that?")
    assert e.kind == "hail.answered" and "Raven" in e.data["answer"], e.text
    world.run(60)  # the next look
    raven, swift = _item(world, "raven"), _item(world, "swift")
    assert raven["name"] == "Raven" and raven["words"].startswith("the Raven, a brig-sloop of war")
    assert swift["name"] is None and swift["words"].startswith("a brig-sloop of war")
    assert "Sail ho! The Raven, a brig-sloop of war" in world.readings["in_sight"]["words"]
    near = world.readings["sail_in_sight"]
    assert any(i["words"].startswith("the Raven, ") for i in near["items"])
    # her name is the deck's to name her by now
    assert _id_of(world, world.submit("make out the Raven")) == "raven"
    # the lookout's own lines are as they were: no name in them
    assert not [x for x in world.log if x.kind.startswith("lookout.") and "Raven" in x.text]
    # lost sight of: twenty-five miles off, beyond the horizon
    _move(world, "raven", 45.0, 25.0)
    world.run(60)
    assert "raven" not in {i["id"] for i in world.readings["strangers"]["items"]}
    lost = [x for x in world.log if x.kind == "lookout.sail_lost"]
    assert lost and lost[-1].data["id"] == "raven"
    # closed again and made out: a stranger, her name not known until she is spoken
    _move(world, "raven", 45.0, 0.36)
    world.run(120)
    raven = _item(world, "raven")
    assert raven["made_out"] >= 2 and raven["name"] is None
    assert raven["words"].startswith("a brig-sloop of war"), raven["words"]


def test_a_liar_is_named_by_the_name_she_gives():
    """A French privateer cutter under British colours answers the hail with a lie: the
    deck knows her by the name she gives, not her own."""
    from tests.test_known_truths import _frigate_and_a_cutter_under_false_colours

    w, v = _frigate_and_a_cutter_under_false_colours(cables=2.0)
    w.run(60)
    said = w.submit("hail her")
    assert said.kind == "hail.answered", said.text
    w.run(60)
    item = _item(w, v.id)
    assert item["name"] and item["name"] != "Renard" and item["name"] in said.data["answer"]
    assert item["words"].startswith(f"the {item['name']}, ")


def test_a_consort_is_named_by_her_pendant_and_a_friend_by_the_private_signal():
    """A sail under our orders is named once her colours are made out; a sail that answered
    the private signal right is named as a friend; a stranger whose colours alone are made
    out keeps her nation and not her name."""
    world = sails_about(settle_s=1)
    own = world.vessel.id if getattr(world, "vessel", None) is not None else "the ship"
    world.vessels.get("swift").under_orders_of = own
    world.run(120)
    assert _item(world, "swift")["name"] == "Swift"
    nancy = _item(world, "nancy")
    assert nancy["nation"] == "britain" and nancy["name"] is None
    from freesail.world.signals import locker_of

    locker_of(world.ship).challenges["nancy"] = {"tick": 0, "verdict": "right"}
    world.run(60)
    assert _item(world, "nancy")["name"] == "Nancy"
    assert _item(world, "raven")["name"] is None  # the French brig: her colours, no name


def test_a_sail_named_reaches_the_next_sample_of_a_station_standing_by():
    """From the model's side: a captain's station held by a fake standing by a glass, a
    brig lying to within hail, made out to her colours. With nothing changed his next sample
    carries no strangers' row; the brig hailed and answering with her name, the sample after
    carries the row again with her name; lost sight of and closed again, the row comes once
    more, nameless, a stranger until she is spoken again."""
    from tests.test_known_truths import _captain_standing_by_a_glass, _samples

    w, h = _captain_standing_by_a_glass("49 48.25 N 5 36 W", "bound for the Lizard")
    brig = next(v for v in w.vessels.active() if v.name == "Two Brothers")
    brig.plan = [("lie_to", math.inf)]
    w.run(1800 + 5)
    n = len(_samples(h))
    assert "strangers" not in _samples(h)[-1]["readings"]
    brig.position = destination(w.position, 0.0, 0.2 * 1852.0)  # kept within hail
    e = w.submit("hail the brig: what ship is that?")
    assert e.kind == "hail.answered" and "Two Brothers" in e.data["answer"], e.text
    w.run(1800)
    later = _samples(h)[n:]
    told = [s["readings"].get("strangers") for s in later if "strangers" in s["readings"]]
    assert told and told[0].startswith("the Two Brothers, a "), told
    # lost sight of, and closed again: the row once more, and nameless
    brig.position = destination(w.position, 0.0, 30 * 1852.0)
    w.run(1800)
    brig.position = destination(w.position, 0.0, 0.25 * 1852.0)
    m = len(_samples(h))
    w.run(1800)
    again = [
        s["readings"].get("strangers") for s in _samples(h)[m:] if "strangers" in s["readings"]
    ]
    assert again and "Two Brothers" not in again[-1], again
    assert again[-1].startswith("a brig") or again[-1].startswith("a merchant brig"), again


def _lying_to(*sails, orders=(), nation="britain"):
    """Ships lying to about us, `sail-1` and on, each (what she is, degrees from our head, miles
    off), a look just taken of them; `orders` given first, and a quarter of an hour for them."""
    world = sails_about((), hour=8, settle_s=60)
    for order in orders:
        assert world.submit(order).kind != "order.rejected", order
    world.run(900 if orders else 0)
    world.run(59 - world.clock.tick % 60)
    head = math.degrees(world.ship.heading)
    for i, (description, off, nm) in enumerate(sails):
        world.vessels.serial += 1
        v = vessel_from_spec(
            world,
            {
                "id": f"sail-{i + 1}",
                "description": description,
                "name": f"sail-{i + 1}",
                "nation": nation if i == 0 else "britain",
                "position": destination(world.position, head + off, nm * 1852.0).to_dict(),
                "goal": "bound for 49 48 N 4 30 W",
            },
            world.vessels.serial,
        )
        v.plan = [("lie_to", math.inf)]
        world.vessels.add(v)
    world.run(1)
    return world


def test_a_sail_said_in_the_lookouts_own_words_is_not_lost_to_a_nearer():
    """The owner, 28 December 2026: "it is difficult to put the glass in the orders box exactly on
    the sail you intend, even when typing the seemingly distinct callout for it precisely". A brig
    three miles off, a point and a half on the bow, and a ship beyond her right ahead."""
    world = _lying_to(("brig-sloop", -20.0, 3.0), ("frigate", -3.0, 3.4))
    assert _relative(world, "sail-1") == "on the larboard bow"
    assert _relative(world, "sail-2") == "right ahead"
    point = _point(world, "sail-2")
    for words, hers in (
        ("a sail right ahead", "sail-2"),
        ("a ship right ahead", "sail-2"),
        (f"a sail right ahead, bearing {point}, distant three miles", "sail-2"),
        (f"a sail bearing {point}", "sail-2"),
        ("a sail on the larboard bow", "sail-1"),
        ("a brig right ahead", "sail-1"),  # the slack stands where none is said exactly
    ):
        assert _id_of(world, world.submit(f"the glass on {words}")) == hers, words


def test_the_sail_and_the_ship_are_the_one_close_by_and_never_a_speck_beyond_her():
    """A reader's play, 1 January 2027: "the sail on the starboard bow" went past a frigate at four
    cables, made out as one, to a sail three leagues beyond her, and "the ship" to a second two
    miles off: the guns were laid on the speck, and the helm put for her."""
    world = _lying_to(("frigate", 30.0, 0.4), ("frigate", 30.0, 9.0), ("frigate", 34.0, 2.0))
    assert {_relative(world, f"sail-{i}") for i in (1, 2, 3)} == {"on the starboard bow"}
    for who in ("the sail", "a sail", "the ship", "a ship", "the frigate"):
        for order in ("the glass on", "make out", "take a bearing of", "give chase to"):
            told = world.submit(f"{order} {who} on the starboard bow")
            taken = _id_of(world, told).removeprefix("sail:")
            assert taken == "sail-1", (order, who, told.text)


@pytest.mark.parametrize("who", ["the sail", "the ship"])
def test_the_guns_the_boarders_and_the_hail_go_to_the_one_close_by(who):
    """The worst of them: an enemy's frigate close on the starboard bow and a sail of ours three
    leagues beyond. The battery is laid, she is laid aboard, and she is hailed, not the speck."""
    sails = (("frigate", 35.0, 0.35), ("corvette", 38.0, 9.5))
    orders = ("beat to quarters", "clear for action")
    world = _lying_to(*sails, orders=orders, nation="france")
    assert {_relative(world, v) for v in ("sail-1", "sail-2")} == {"on the starboard bow"}
    for order in (
        f"engage {who} to leeward to starboard",
        f"hail {who} on the starboard bow: what ship is that?",
        f"lay her aboard: {who} on the starboard bow",
    ):
        told = world.submit(order)
        assert told.kind != "order.rejected", told.text
        said = f"{told.text} {told.data}"
        assert "sail-1" in said and "sail-2" not in said, (order, told.text, told.data)


def test_two_alike_are_told_apart_by_the_point_and_the_distance_the_lookout_gave():
    """Two brigs on one bow, a point and a little apart, each by her own bearing; and two on one
    point, each by how far off he judges her, where the nearer took the words of both."""
    world = _lying_to(("brig-sloop", 22.0, 1.0), ("brig-sloop", 35.0, 1.5))
    one, other = _point(world, "sail-1"), _point(world, "sail-2")
    assert one != other and _relative(world, "sail-1") == _relative(world, "sail-2")
    for point, hers in ((one, "sail-1"), (other, "sail-2")):
        told = world.submit(f"the glass on the brig on the starboard bow, bearing {point}")
        assert _id_of(world, told) == hers, told.text
    world = _lying_to(("brig-sloop", 30.0, 1.0), ("brig-sloop", 30.0, 2.0))
    point = _point(world, "sail-1")
    assert point == _point(world, "sail-2")
    for miles, hers in (("a mile", "sail-1"), ("two miles", "sail-2")):
        words = f"the brig on the starboard bow, bearing {point}, distant {miles}"
        assert _id_of(world, world.submit(f"the glass on {words}")) == hers, words


AT_QUARTERS = ("beat to quarters", "clear for action")


def _fight(*sails):
    """Ships lying to on our starboard bow, each (what she is, whose, degrees from our head, miles
    off), and our guns cleared away."""
    world = _lying_to(*((kind, off, nm) for kind, _whose, off, nm in sails), orders=AT_QUARTERS)
    for i, (_kind, whose, _off, _nm) in enumerate(sails):
        v = world.vessels.get(f"sail-{i + 1}")
        v.nation = whose
        nation = world.nations.get(whose)
        v.nation_adjective, v.flag = nation.adjective, nation.flag
        v.signals = None
    world.run(60)
    return world


def _mark_of(world):
    from freesail.combat.guns import battery_of

    return battery_of(world.ship).target


def test_the_guns_and_the_boarders_are_never_given_one_of_two_alike_but_asked_which():
    """Carried fault 565: an enemy's frigate and a friend's on one bearing and a cable or so apart,
    and the guns were laid on our own consort ten times in ten, "the mark a frigate"; the boarders
    went to whichever lay nearer. Neither is taken; each is named as she can be told; and named so
    she is taken, and the reply says who she is."""
    world = _fight(("frigate", "france", 33.0, 0.42), ("frigate", "britain", 31.0, 0.40))
    words = "the frigate on the starboard bow"
    for order in (f"engage {words} to starboard", f"lay her aboard: {words}"):
        course = world.readings["helm"]
        told = world.submit(order)
        assert told.kind == "order.rejected" and "Two sail answer to" in told.text, told.text
        assert "under French colours" in told.text and "under British colours" in told.text
        assert not _mark_of(world) and world.readings["helm"] == course
        assert "laying_aboard" not in world.ship.extra
    for whose, hers in (("French", "sail-1"), ("British", "sail-2")):
        told = world.submit(f"engage the {whose} frigate to starboard")
        assert _mark_of(world) == hers, told.text
        assert f"under {whose} colours" in told.text and "on the starboard bow" in told.text
        told = world.submit(f"lay her aboard: the {whose} frigate")
        assert _id_of(world, told) == hers and f"under {whose} colours" in told.text, told.text
    # "her" is the nearest enemy that may be fought, as it was
    told = world.submit("engage her to starboard")
    assert _mark_of(world) == "sail-1" and "under French colours" in told.text


def test_a_ship_is_named_by_the_colours_she_shows_now():
    """Made out under British colours, she hauls them down and hoists French (a ruse, and no
    other ship in sight): she is the French frigate to an order as she is to the strangers' list,
    and the British one no longer."""
    from freesail.world.signals import vessel_locker

    world = _lying_to(("frigate", 33.0, 0.4))
    assert _id_of(world, world.submit("the glass on the British frigate")) == "sail-1"
    colours = vessel_locker(world.vessels.get("sail-1")).colours
    colours.nation, colours.adjective = "france", "French"
    world.run(60)
    assert "French colours" in world.readings["strangers"]["items"][0]["words"]
    assert _id_of(world, world.submit("the glass on the French frigate")) == "sail-1"
    assert world.submit("the glass on the British frigate").kind == "order.rejected"


def test_a_friend_close_by_is_never_taken_for_an_enemy_however_far_beyond():
    """ "The ship on the starboard bow", our friend at four cables and an enemy three miles beyond
    her: the near one is not plainly meant, being a friend, and it is asked which. With an enemy in
    her place she is meant, and taken."""
    words = "the ship on the starboard bow"
    for near, taken in (("britain", None), ("france", "sail-1")):
        world = _fight(("frigate", near, 33.0, 0.4), ("frigate", "france", 35.0, 3.0))
        for order in (f"engage {words} to starboard", f"lay her aboard: {words}"):
            told = world.submit(order)
            assert (told.kind == "order.rejected") == (taken is None), (near, told.text)
        assert (_mark_of(world) or None) == taken


@pytest.mark.parametrize(
    "sails, taken",
    [
        ((("frigate", "france", 33.0, 0.4), ("frigate", "france", 35.0, 1.6)), "sail-1"),
        ((("frigate", "france", 33.0, 0.4), ("frigate", "france", 35.0, 0.55)), ""),
        ((("frigate", "britain", 33.0, 0.4), ("frigate", "france", 35.0, 1.0)), ""),
        ((("frigate", "britain", 33.0, 0.4), ("brig-sloop", "france", 35.0, 1.6)), ""),
    ],
    ids=(
        "an enemy close by and another far beyond",
        "two enemies near one another",
        "a friend close by and an enemy beyond",
        "a friend, and no other frigate",
    ),
)
def test_which_is_asked_unless_one_is_plainly_meant(sails, taken):
    """One near, and every other more than twice as far, is the one meant; but never our friend for
    an enemy beyond her, nor where she alone answers (the lead, 1 January 2027: before, she was
    taken then, and the reply said whose she was)."""
    world = _fight(*sails)
    told = world.submit("engage the frigate on the starboard bow to starboard")
    assert (_mark_of(world) or "") == taken, told.text
    assert (told.kind == "order.rejected") == (not taken), told.text
    if taken:
        whose = "French" if sails[0][1] == "france" else "British"
        assert f"under {whose} colours" in told.text, told.text


def test_every_order_goes_by_the_distance_the_lookout_judges_and_never_the_true():
    """The boarders went by the true distance and the guns by the lookout's. Here he has the near
    one far and the far one near: the deck knows nothing else, and every order takes the one he
    would say is the nearer."""
    from dataclasses import replace

    world = _fight(("frigate", "france", 33.0, 0.4), ("frigate", "france", 35.0, 0.9))
    judged = {"sail-1": 3000.0, "sail-2": 700.0}
    look = world.lookout
    look.sightings = [
        replace(s, estimate_m=judged.get(str(s.feature.modern), s.estimate_m))
        for s in look.sightings
    ]
    words = "the frigate on the starboard bow"
    for order in ("the glass on", "make out", "give chase to", "lay her aboard:"):
        for said in (words, "the frigate"):
            told = world.submit(f"{order} {said}")
            assert _id_of(world, told) == "sail-2", (order, said, told.text)
    world.submit(f"engage {words} to starboard")
    assert _mark_of(world) == "sail-2"


def test_a_friend_who_fits_the_enemys_old_line_is_asked_about_and_never_taken():
    """The play reader's worse case (1 January 2027): two frigates alike, an enemy's and a friend's,
    at five cables; the order is given in the lookout's line for the enemy, who has closed to two
    since it was read. She no longer fits the distance said and the friend does, who was taken 17
    times in 19. It is asked which; and by her colours the friend may still be named. (Since the
    lead's rule of the same day a whole line that was never the enemy's takes the friend herself;
    the enemy's line of then is kept here, as the lookout had it.)"""
    world = _fight(("frigate", "france", 33.0, 0.5), ("frigate", "britain", 31.0, 0.5))
    world.lookout._keep_lines(world)
    line = (
        f"the frigate on the starboard bow, bearing {_point(world, 'sail-1')}, distant five cables"
    )
    _bear(world, sail_1=33.0, sail_2=world.lookout.sail_of("sail-1").bearing_deg)
    _judge(world, sail_1=340.0, sail_2=930.0)
    for order in (f"engage {line} to starboard", f"lay her aboard: {line}"):
        here = replay.trial_copy(world, raising=True)
        told = here.submit(order)
        assert told.kind == "order.rejected" and "Two sail answer to" in told.text, told.text
        assert "under French colours" in told.text and "under British colours" in told.text
        assert not _mark_of(here) and "laying_aboard" not in here.ship.extra
    told = world.submit("engage the British frigate to starboard")
    assert _mark_of(world) == "sail-2", told.text


@pytest.mark.parametrize("who", ["the ship", "the sail", "the frigate"])
def test_the_boarders_go_to_the_one_the_question_was_not_asked_of(who):
    """ "The ship" alone, with no quarter said, was to the chase a sail the lookout calls "a ship":
    a stranger three miles off, past the frigate at four cables."""
    world = _fight(("frigate", "france", 33.0, 0.4), ("frigate", "france", 35.0, 3.0))
    told = world.submit(f"lay her aboard: {who}")
    assert _id_of(world, told) == "sail-1", told.text


@pytest.mark.parametrize("nearer", ["the friend", "the enemy"])
def test_a_sail_found_by_her_colours_or_her_name_is_the_one_every_order_goes_to(nearer):
    """The play reader's must on 9c4fd5e7e: an enemy's frigate and a friend's on one bow, the
    lookout's line the same for both but for the colours, and `lay her aboard: the French frigate`
    went to the British one wherever she was the nearer: the sail found was put back into his line
    for her, which has neither her colours nor her name, and the chase found again by that. Every
    order goes to the one that is named, by her colours and by her name, the guns' and the
    boarders' reply says whose colours she wears, and the keys read each order as it is carried
    out."""
    from dataclasses import replace

    from freesail.orders.sails import named

    world = _fight(("frigate", "france", 33.0, 0.40), ("frigate", "britain", 31.0, 0.40))
    look = world.lookout
    judged = dict(zip(("sail-2", "sail-1"), (720.0, 760.0), strict=True))
    if nearer == "the enemy":
        judged = {"sail-1": 720.0, "sail-2": 760.0}
    look.sightings = [
        replace(s, estimate_m=judged.get(str(s.feature.modern), s.estimate_m))
        for s in look.sightings
    ]
    lines = [i["words"].split(":")[0] for i in world.readings["strangers"]["items"]]
    assert lines[0] == lines[1], lines
    hers = {"sail-1": ("French", "Renard"), "sail-2": ("British", "Amelia")}
    for vid, (_whose, name) in hers.items():
        world.vessels.get(vid).name = name
        known = {"name": name, "how": "hail", "tick": world.clock.tick}
        look.__dict__.setdefault("_sail_ident", {})[f"sail:{vid}"] = known
    for vid, (whose, name) in hers.items():
        for who in (f"the {whose} frigate", f"the {name}"):
            for order in (
                "lay her aboard: {}",
                "give chase to {}",
                "make out {}",
                "the glass on {}",
                "engage {} to starboard",
            ):
                line = order.format(who)
                assert named(world.ship, line) == [vid], line
                told = world.submit(line)
                got = _mark_of(world) if order.startswith("engage") else _id_of(world, told)
                assert got == vid, (line, told.text)
                if order.startswith(("lay", "engage")):
                    assert f"under {whose} colours" in told.text, told.text


PLAIN_FORMS = ("lay her aboard", "lay the enemy aboard", "stand by to board", "board and carry her")


def _shows(world, vid, nation, adjective, state):
    from freesail.world.signals import vessel_locker

    colours = vessel_locker(world.vessels.get(vid)).colours
    colours.nation, colours.adjective, colours.state = nation, adjective, state
    world.run(60)


def test_her_with_no_sail_named_is_the_ship_the_guns_are_laid_on():
    """Player A's scene (1 January 2027): the enemy under false colours on the bow, a true friend a
    little nearer abeam. The guns were on the enemy, and `lay her aboard`, as the primer teaches it,
    laid the helm for the friend, the nearest stranger. In each plain form, before she shows her
    own colours and after, she is the ship engaged; and with nobody engaged and every sail under
    a friend's colours nobody is taken."""
    world = _fight(("frigate", "france", 33.0, 0.60), ("frigate", "britain", 90.0, 0.55))
    _shows(world, "sail-1", "britain", "British", "false")
    for form in PLAIN_FORMS:
        told = world.submit(form)
        assert told.kind == "order.rejected" and "No enemy is made out" in told.text, told.text
    world.submit("engage the British frigate on the starboard bow to starboard")
    assert _mark_of(world) == "sail-1"
    for nation, whose, state in (("britain", "British", "false"), ("france", "French", "shown")):
        _shows(world, "sail-1", nation, whose, state)
        for form in PLAIN_FORMS:
            told = world.submit(form)
            assert _id_of(world, told) == "sail-1", (form, told.text)
            assert f"under {whose} colours" in told.text, told.text


def test_her_with_no_ship_engaged_is_the_chase_or_one_plainly_meant_or_is_asked():
    """Two enemies near one another: which is asked. The one in chase is she; one known for an
    enemy by the private signal is one under any colours; and of a friend and one enemy the enemy,
    though the friend is the nearer."""
    world = _fight(("frigate", "france", 33.0, 0.40), ("brig-sloop", "france", 80.0, 0.50))
    told = world.submit("lay her aboard")
    assert told.kind == "order.rejected" and "may be meant by 'her'" in told.text, told.text
    assert "a frigate" in told.text and "a brig" in told.text
    world.submit("give chase to the brig")
    assert _id_of(world, world.submit("lay her aboard")) == "sail-2"
    world = _fight(("frigate", "france", 33.0, 0.60), ("frigate", "britain", 90.0, 0.30))
    assert _id_of(world, world.submit("lay her aboard")) == "sail-1"
    _shows(world, "sail-1", "britain", "British", "false")
    world.lookout.__dict__["_chases"] = {}
    assert world.submit("lay her aboard").kind == "order.rejected"
    world.captain.recognised = {"sail-1": {"enemy": True}}
    assert _id_of(world, world.submit("lay her aboard")) == "sail-1"


def test_a_stranger_under_a_friends_colours_is_taken_only_where_the_deck_knows_her_an_enemy():
    """The lead's condition (1 January 2027): the only sail near, under British colours and not
    known either way, is not taken by "her"; named by them, she is. Known for an enemy by
    the hail she is taken under any colours, though she hoists ours; and one that answered the
    private signal is a friend until she fires on us."""
    world = _fight(("frigate", "france", 33.0, 0.40))
    _shows(world, "sail-1", "britain", "British", "false")
    told = world.submit("lay her aboard")
    assert told.kind == "order.rejected" and "name the sail to board her" in told.text, told.text
    assert "Only a friend answers" in world.submit("lay her aboard: the frigate").text
    assert _id_of(world, world.submit("lay her aboard: the British frigate")) == "sail-1"
    for known, taken in (({"enemy": True}, True), ({"enemy": False}, False)):
        world.lookout.__dict__["_chases"] = {}
        world.captain.recognised = {"sail-1": known}
        told = world.submit("lay her aboard")
        assert (told.kind != "order.rejected") is taken, (known, told.text)
    world.captain._fired_on_by = lambda sid: sid == "sail-1"
    assert _id_of(world, world.submit("lay her aboard")) == "sail-1"


def _judge(world, **metres):
    """The lookout's guess of each sail set, metres (`sail_1=720.0`), and her true distance with
    it."""
    from dataclasses import replace

    want = {k.replace("_", "-"): v for k, v in metres.items()}
    world.lookout.sightings = [
        replace(s, estimate_m=want[s.feature.modern], distance_m=want[s.feature.modern])
        if s.feature.modern in want
        else s
        for s in world.lookout.sightings
    ]
    world.lookout.__dict__["_chases"] = {}


BOW = "the frigate on the starboard bow"


@pytest.mark.parametrize("times, asked", [(1.0, True), (1.9, True), (2.1, False), (4.0, False)])
def test_twice_as_far_is_where_the_nearer_enemy_is_plainly_meant(times, asked):
    """The lead's ruling, at its bounds: another as like her less than twice as far off by the
    lookout's judgement, and it is asked which; more, and the near one is meant."""
    world = _fight(("frigate", "france", 33.0, 0.40), ("frigate", "france", 31.0, 0.40))
    _judge(world, sail_1=700.0, sail_2=700.0 * times + 1.0)
    for order in (f"engage {BOW} to starboard", f"lay her aboard: {BOW}"):
        told = world.submit(order)
        assert (told.kind == "order.rejected") is asked, told.text
        if not asked:
            assert (_mark_of(world) if "engage" in order else _id_of(world, told)) == "sail-1"


def test_a_struck_ship_is_never_taken_nor_asked_about_by_the_guns_or_the_boarders():
    """Two enemies alike, the nearer struck: the other is she, in words, as the nearer and as
    "her"; and the struck one alone is refused, and said to have struck."""
    world = _fight(("frigate", "france", 33.0, 0.40), ("frigate", "france", 31.0, 0.40))
    _judge(world, sail_1=700.0, sail_2=760.0)
    world.vessels.get("sail-1").struck = True
    for who in (f": {BOW}", ": the nearer frigate", ""):
        world.lookout.__dict__["_chases"] = {}
        assert _id_of(world, world.submit(f"lay her aboard{who}")) == "sail-2", who
    world.submit(f"engage {BOW} to starboard")
    assert _mark_of(world) == "sail-2"
    world.vessels.get("sail-2").struck = True
    for order in (f"lay her aboard: {BOW}", f"engage {BOW} to starboard"):
        told = world.submit(order)
        assert told.kind == "order.rejected" and "struck her colours" in told.text, told.text


def test_a_sail_that_shows_no_colours_is_asked_about_beside_an_enemy():
    """She may be a friend. Left alone by an enemy's old line, or the nearer of two, she is asked
    about, and never taken by "her"; alone in sight and named she is taken, as any is."""
    world = _fight(("frigate", "france", 33.0, 0.40), ("frigate", "britain", 31.0, 0.40))
    _shows(world, "sail-2", "", "", "none")
    line = f"{BOW}, bearing {_point(world, 'sail-2')}, distant five cables"
    _judge(world, sail_1=930.0, sail_2=1500.0)
    world.lookout._keep_lines(world)  # the enemy's line, and then the other's
    _judge(world, sail_1=330.0, sail_2=930.0)
    for order in (f"engage {line} to starboard", f"lay her aboard: {line}"):
        told = replay.trial_copy(world, raising=True).submit(order)
        assert told.kind == "order.rejected" and "not made out" in told.text, told.text
    _judge(world, sail_1=3000.0, sail_2=700.0)
    for order in (f"engage {BOW} to starboard", f"lay her aboard: {BOW}", "lay her aboard"):
        told = world.submit(order)
        assert told.kind == "order.rejected" and "not made out" in told.text, told.text
    alone = _fight(("frigate", "britain", 33.0, 0.40))
    _shows(alone, "sail-1", "", "", "none")
    assert "No enemy is made out" in alone.submit("lay her aboard").text
    alone.submit(f"engage {BOW} to starboard")
    assert _mark_of(alone) == "sail-1"


def test_two_enemies_alike_in_every_word_are_told_by_the_nearer_and_the_farther():
    """No colours, bearing nor distance parted them, so that no words could fight either; the
    question says the words that do, and every order has them."""
    world = _fight(("frigate", "france", 33.0, 0.40), ("frigate", "france", 33.0, 0.40))
    _judge(world, sail_1=720.0, sail_2=760.0)
    told = world.submit(f"engage {BOW} to starboard")
    # (old: "by her colours, her bearing or her distance, or as": none of the three told them)
    assert told.kind == "order.rejected" and "say which, as the nearer or the farther." in told.text
    for who, hers in (
        ("the nearer", "sail-1"),
        ("the nearer frigate", "sail-1"),
        ("the nearer of the two", "sail-1"),
        ("the farther", "sail-2"),
        ("the farther frigate on the starboard bow", "sail-2"),
        ("the second nearest", "sail-2"),
    ):
        world.submit(f"engage {who} to starboard")
        assert _mark_of(world) == hers, who
        for order in ("lay her aboard: {}", "give chase to {}", "make out {}", "the glass on {}"):
            told = world.submit(order.format(who))
            assert _id_of(world, told) == hers, (order, who, told.text)
    assert world.submit("engage the third nearest to starboard").kind == "order.rejected"


def test_a_key_of_a_sail_in_sight_never_fails_the_guns_nor_the_boarders():
    """The play reader's count: an enemy ordered by her own key was not given 8 times in 36 to the
    guns and 12 to the boarders, the words the door puts for it answering to two. Alike in every
    word, and near or far of one another, each key goes to her own, by every order."""
    from freesail.api import sail_keys as K

    world = _fight(("frigate", "france", 33.0, 0.40), ("frigate", "france", 33.0, 0.40))
    for a, b in ((720.0, 760.0), (760.0, 720.0), (700.0, 900.0), (700.0, 1900.0), (1900.0, 700.0)):
        for vid in ("sail-1", "sail-2"):
            for order in ("engage {} to starboard", "lay her aboard: {}", "give chase to {}"):
                _judge(world, sail_1=a, sail_2=b)
                line, refused = K.door_order(world, order.format(K.key_of(world, vid)))
                assert refused is None, (a, b, order, refused)
                told = world.submit(line)
                got = _mark_of(world) if "engage" in order else _id_of(world, told)
                assert got == vid, (a, b, line, told.text)


def _bear(world, **degrees):
    """The bearing each sail is seen on."""
    from dataclasses import replace

    want = {k.replace("_", "-"): v % 360.0 for k, v in degrees.items()}
    world.lookout.sightings = [
        replace(s, bearing_deg=want[s.feature.modern]) if s.feature.modern in want else s
        for s in world.lookout.sightings
    ]


@pytest.mark.parametrize("scene", ["under our colours", "drawn abeam", "gone astern, a neutral by"])
def test_an_enemys_line_of_a_minute_ago_is_never_our_friends_now(scene):
    """Player A's scenes (1 January 2027): the order in the enemy's line of a minute or two ago,
    she having closed since. Under British colours, or drawn abeam, she answered to no part of it,
    and our friend, who lay now where she had been, was taken unasked. It is asked which, and both
    are named."""
    friend = "denmark" if "neutral" in scene else "britain"
    world = _fight(("frigate", "france", 33.0, 0.50), ("frigate", friend, 120.0, 0.50))
    if scene == "under our colours":
        _shows(world, "sail-1", "britain", "British", "false")
    _judge(world, sail_1=930.0, sail_2=930.0)
    world.lookout._keep_lines(world)
    line = f"{BOW}, bearing {_point(world, 'sail-1')}, distant five cables"
    was = {s.feature.modern: s.bearing_deg for s in world.lookout.sightings}
    off = {"under our colours": 2.0, "drawn abeam": 60.0}.get(scene, 150.0)
    _bear(world, sail_1=was["sail-1"] + off, sail_2=was["sail-1"])
    _judge(world, sail_1=380.0, sail_2=930.0)
    for order in (f"engage {line} to starboard", f"lay her aboard: {line}"):
        here = replay.trial_copy(world, raising=True)
        told = here.submit(order)
        assert told.kind == "order.rejected" and "Two sail answer to" in told.text, told.text
        assert not _mark_of(here) and "laying_aboard" not in here.ship.extra
        # asked about once (the lead, 1 January 2027): given again, it is the answer, and hers
        # whose line it was as the question told them
        assert here.submit(order).kind != "order.rejected"


def test_words_that_were_one_enemys_line_are_not_given_to_another_who_has_come_there():
    """Two enemies: the one he read of has drawn aft, and the other is on that bow now, by the
    slack of the words alone. It is asked which; by her own line of now she is taken."""
    world = _fight(("frigate", "france", 33.0, 0.50), ("frigate", "france", 120.0, 0.50))
    _judge(world, sail_1=930.0, sail_2=930.0)
    world.lookout._keep_lines(world)
    line = f"{BOW}, bearing {_point(world, 'sail-1')}, distant five cables"
    was = {s.feature.modern: s.bearing_deg for s in world.lookout.sightings}
    _bear(world, sail_1=was["sail-1"] + 90.0, sail_2=was["sail-1"] + 8.0)
    _judge(world, sail_1=930.0, sail_2=1120.0)
    told = world.submit(f"engage {line} to starboard")
    assert told.kind == "order.rejected" and "Two sail answer to" in told.text, told.text
    now = f"{BOW}, bearing {_point(world, 'sail-2')}, distant six cables"
    world.submit(f"engage {now} to starboard")
    assert _mark_of(world) == "sail-2"


def test_with_the_guns_on_an_enemy_a_merchant_brig_of_ours_is_not_taken_by_her_place():
    """Player A's convoy: the guns on the French brig-sloop, `engage the brig on the starboard bow
    to starboard` laid them on a merchant brig of our own, and they fired."""
    world = _fight(("brig-sloop", "france", 100.0, 0.30), ("merchant brig", "britain", 33.0, 0.40))
    world.submit("engage the French brig to starboard")
    assert _mark_of(world) == "sail-1"
    for who in ("the brig on the starboard bow", "the merchant brig", "the nearer merchant brig"):
        for order in (f"engage {who} to starboard", f"lay her aboard: {who}"):
            here = replay.trial_copy(world, raising=True)  # with nothing asked before
            told = here.submit(order)
            assert told.kind == "order.rejected" and _mark_of(here) == "sail-1", told.text
    assert "say 'the British merchant brig'" in told.text, told.text


def test_our_own_consort_is_taken_only_as_ours(monkeypatch):
    """By her kind, her place, her colours and her bare name the order is not given, and it says
    whose she is. Called ours she is taken, and the reply says so."""
    from freesail.world import lookout

    world = _fight(("brig-sloop", "britain", 33.0, 0.40))
    harpy, ours = world.vessels.get("sail-1"), lookout._ours
    harpy.name = "Harpy"
    monkeypatch.setattr(
        lookout, "_ours", lambda w, v, own: "our own consort" if v is harpy else ours(w, v, own)
    )
    for who in ("the brig", "the nearer", "the British brig-sloop", "the Harpy"):
        for order in (f"engage {who} to starboard", f"lay her aboard: {who}"):
            told = world.submit(order)
            assert told.kind == "order.rejected" and "our own consort" in told.text, told.text
    told = world.submit("engage our consort the Harpy to starboard")
    assert _mark_of(world) == "sail-1" and "our own consort" in told.text, told.text
    told = world.submit("lay her aboard: our consort the Harpy")
    assert _id_of(world, told) == "sail-1" and "our own consort" in told.text, told.text


def test_what_is_said_of_a_struck_ship_is_an_order_the_game_takes():
    """`take possession of her`, which the refusal to board her names."""
    from freesail.orders.grammar import parse
    from freesail.orders.vocabulary import load_vocabulary

    world = _fight(("frigate", "france", 33.0, 0.40))
    world.vessels.get("sail-1").struck = True
    told = world.submit("lay her aboard: the frigate").text
    assert "'take possession of her' sends an officer to her." in told
    order = parse(world.ship, "take possession of her", load_vocabulary())
    assert order.verb == "take possession of"
    assert "did you mean" not in world.submit("take possession of her").text


def test_the_ship_the_guns_are_laid_on_is_meant_wherever_she_answers_and_nothing_is_asked():
    """Player A's count: of 84 askings 60 came with the guns on the enemy already: "the frigate",
    said again of the ship he is fighting. Asked the first time, and not after; but words that are
    not hers, or that say another, are as they were."""
    world = _fight(("frigate", "france", 33.0, 0.40), ("frigate", "britain", 100.0, 0.50))
    for order in ("engage the frigate to starboard", "lay her aboard: the frigate"):
        assert "Two sail answer to" in world.submit(order).text
    world.submit("engage the French frigate to starboard")
    assert _mark_of(world) == "sail-1"
    for minutes in range(10):  # every four minutes, the friend now the nearer and now not
        _judge(world, sail_1=720.0, sail_2=500.0 + 90.0 * minutes)
        for order in ("engage the frigate to starboard", "engage the ship to starboard"):
            told = world.submit(order)
            assert told.kind != "order.rejected" and _mark_of(world) == "sail-1", told.text
        assert _id_of(world, world.submit("lay her aboard: the frigate")) == "sail-1"
    _judge(world, sail_1=720.0, sail_2=500.0)
    assert world.submit("engage the nearer frigate to starboard").kind == "order.rejected"
    world.submit("engage the British frigate to starboard")
    assert _mark_of(world) == "sail-2"


def test_her_is_the_mark_he_was_asked_a_side_for_though_she_flies_our_colours():
    """`engage the frigate` was answered "to which side? Say 'engage her to starboard'", and that
    was refused: no enemy in sight, for she showed false colours."""
    world = _fight(("frigate", "france", 33.0, 0.40))
    _shows(world, "sail-1", "", "", "none")
    told = world.submit("engage the frigate")
    assert "Say 'engage her to starboard'" in told.text
    told = world.submit("engage her to starboard")
    assert told.kind != "order.rejected" and _mark_of(world) == "sail-1", told.text


def test_one_known_for_ours_is_not_chased_by_her_kind_and_her_place(monkeypatch):
    """Player A: "Gave chase to a frigate on the starboard bow" was our consort the Medusa. The
    nearest stranger that answers is chased; where she alone does, the order is not given; and
    named as ours she is, and the reply says so."""
    from freesail.world import lookout

    world = _fight(("frigate", "france", 33.0, 0.60), ("frigate", "britain", 31.0, 0.40))
    medusa, ours = world.vessels.get("sail-2"), lookout._ours
    medusa.name = "Medusa"
    monkeypatch.setattr(
        lookout, "_ours", lambda w, v, own: "our own consort" if v is medusa else ours(w, v, own)
    )
    assert _id_of(world, world.submit(f"give chase to {BOW}")) == "sail-1"
    alone = _fight(("frigate", "britain", 31.0, 0.40))
    medusa = alone.vessels.get("sail-1")
    medusa.name = "Medusa"
    told = alone.submit(f"give chase to {BOW}")
    assert told.kind == "order.rejected" and "our own consort" in told.text, told.text
    assert "say 'our consort the Medusa' if you mean her" in told.text, told.text
    told = alone.submit("give chase to our consort the Medusa")
    assert _id_of(alone, told) == "sail-1" and ", a ship of ours" in told.text, told.text


def test_a_neutral_alone_is_taken_and_one_under_our_own_colours_is_not():
    """Truth 7-141: firing on a sail not at war with us is told of and not refused. The refusal of
    a friend who alone answers is for our own side; a neutral is asked about where an enemy may be
    meant, and where none may she is taken, and the reply says whose she is."""
    for nation, taken in (("denmark", True), ("britain", False)):
        world = _fight(("frigate", nation, 33.0, 0.40))
        for order in (f"engage {BOW} to starboard", f"lay her aboard: {BOW}"):
            told = world.submit(order)
            assert (told.kind != "order.rejected") == taken, (nation, told.text)
            assert not taken or "under Danish colours" in told.text, told.text
    world = _fight(("frigate", "denmark", 33.0, 0.40), ("frigate", "france", 100.0, 0.50))
    assert "Two sail answer to" in world.submit(f"engage {BOW} to starboard").text
    _judge(world, sail_1=500.0, sail_2=900.0)
    asked = replay.trial_copy(world, raising=True)
    del world.lookout.__dict__["_asked"]
    told = world.submit("engage the nearer frigate to starboard")  # and the French one farther off
    assert told.kind == "order.rejected" and "say 'the Danish frigate'" in told.text, told.text
    asked.submit("engage the nearer frigate to starboard")  # but in answer to the question: she
    assert _mark_of(asked) == "sail-1"


# -- a question that is asked is answerable in the words it asks for (the lead, 1 January 2027) ----


def _two_british(**judged):
    """An enemy under British colours and a true British ship, alike in kind and colours."""
    world = _fight(("frigate", "france", 33.0, 0.50), ("frigate", "britain", 120.0, 0.50))
    _shows(world, "sail-1", "britain", "British", "false")
    _judge(world, **(judged or {"sail_1": 1120.0, "sail_2": 930.0}))
    world.lookout._keep_lines(world)
    return world


def _line(world, vid):
    """A sail's whole line, as the lookout has it now."""
    i = next(i for i in world.readings["strangers"]["items"] if i["id"] == vid)
    return f"the frigate {i['relative']}, bearing {i['bearing']}, distant {i['estimate']}"


def _given(world, order, who):
    """Whom an order is given of, in a copy of the game: (her id or None, what was said)."""
    here = world if order is None else replay.trial_copy(world, raising=True)
    told = here.submit(order.format(who))
    if told.kind == "order.rejected":
        return here, None, told.text
    return here, _mark_of(here) if "engage" in order else _id_of(here, told), told.text


def _offered(text):
    """The words a question or a refusal offers."""
    return re.findall(r"'((?:the|our) [^']+)'", text.rsplit("say ", 1)[-1])


FIGHT = ["engage {} on both sides", "lay her aboard: {}"]


@pytest.mark.parametrize("order", FIGHT)
def test_an_enemy_under_our_colours_is_taken_by_her_line_and_in_answer_to_the_question(order):
    """Player A's fight: the Gloire had shifted to British colours near our own frigate, and her
    own line, "the farther frigate" and "the British frigate" were each asked about again, so that
    the guns were never laid. Her line is hers alone, and takes her; named in answer she is taken;
    and asked twice, the question gives words that do name each."""
    world = _two_british()
    assert _given(world, order, _line(world, "sail-1"))[1] == "sail-1"  # and nothing asked before
    asked, whom, said = _given(world, order, "the frigate")
    assert whom is None and "Two sail answer to" in said
    assert "say which, by her bearing or her distance, or as the nearer or the farther." in said
    for answer, hers in (
        (_line(world, "sail-1"), "sail-1"),
        ("the farther frigate", "sail-1"),
        ("the farther", "sail-1"),
        ("the nearer frigate", "sail-2"),
        (_line(world, "sail-2"), "sail-2"),
    ):
        assert _given(asked, order, answer)[1] == hers, answer
    twice, whom, again = _given(asked, order, "the British frigate")
    assert whom is None and again != said and "say which" not in again
    offered = _offered(again)
    assert [_given(twice, order, words)[1] for words in offered] == ["sail-2", "sail-1"], offered


def test_words_offered_for_a_friend_who_alone_answers_do_name_her():
    """ "The farther frigate", nothing asked before, was met by "say 'the British frigate' if you
    mean her", which was asked about in its turn."""
    world = _two_british()
    for order in FIGHT:
        here, whom, said = _given(world, order, "the farther frigate")
        assert whom is None and "Only a friend answers to" in said
        (words,) = _offered(said)
        assert _given(here, order, words)[1] == "sail-1", said


def test_a_question_asks_for_nothing_that_does_not_tell_them_apart():
    """On one bearing at one distance under one nation's colours, they are told by the nearer
    alone, and that is all it asks for."""
    world = _two_british(sail_1=930.0, sail_2=940.0)
    _bear(world, sail_1=40.0, sail_2=40.0)
    for order in FIGHT:
        asked, whom, said = _given(world, order, "the frigate")
        assert whom is None and "say which, as the nearer or the farther." in said, said
        assert _given(asked, order, "the nearer")[1] == "sail-1"
        assert _given(asked, order, "the farther")[1] == "sail-2"


def test_a_question_is_answered_by_him_it_was_asked_of_and_while_both_are_there():
    """Words that do not tell them apart are no answer when the one has gone; nor is another
    officer's order; nor one given ten minutes after."""
    world = _two_british()
    order = FIGHT[0]
    asked, _whom, _said = _given(world, order, "the frigate")
    late = replay.trial_copy(asked, raising=True)
    late.lookout.__dict__["_asked"]["tick"] -= 600
    assert _given(late, order, "the farther frigate")[1] is None
    other = replay.trial_copy(asked, raising=True)
    other.submit(order.format("the farther frigate"), actor="officer")
    assert not _mark_of(other)
    done = replay.trial_copy(asked, raising=True)
    for _ in range(2):  # and the words that answered it do so again
        done.submit("lay her aboard: the farther frigate")
        assert next(iter(done.lookout.__dict__["_chases"])) == "sail:sail-1"
    told = done.submit("lay her aboard: the nearer frigate")
    assert "Only a friend answers to" in told.text, told.text  # answered, it is closed to others
    gone = replay.trial_copy(asked, raising=True)
    gone.lookout.sightings = [s for s in gone.lookout.sightings if s.feature.modern != "sail-1"]
    told = gone.submit(order.format("the frigate"))
    assert not _mark_of(gone) and "Only a friend answers to" in told.text, told.text


def test_our_consort_is_taken_in_answer_only_as_ours(monkeypatch):
    """Told of in the question, she is still no mark for the guns by her line or as the nearer;
    the refusal gives the words that are hers."""
    world = _two_british()
    look = type(world.lookout)
    surely = look.surely_ours
    monkeypatch.setattr(
        look,
        "surely_ours",
        lambda self, w, v: "ours" if getattr(v, "id", "") == "sail-2" else surely(self, w, v),
    )
    asked, whom, _said = _given(world, FIGHT[0], "the frigate")
    assert whom is None
    for answer in ("the nearer frigate", _line(world, "sail-2")):
        here, whom, said = _given(asked, FIGHT[0], answer)
        assert whom is None and "Only a friend answers to" in said, said
    assert _given(asked, FIGHT[0], "the farther frigate")[1] == "sail-1"


@pytest.mark.slow
@pytest.mark.parametrize("name", ["fa", "fd", "fe", "ff"])
def test_in_player_as_four_fights_the_enemy_is_had_by_every_way_of_naming_her(name):
    """Player A's four fights of 1 January 2027, nothing forced: the French Gloire, under British
    colours of her own choosing, near our consort or a true British frigate, as soon as her colours
    are made out. By her line she was never had; by every way the question offers she is."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario(str(FIXTURES / "fault565" / f"{name}.yaml"))
    world = make_scenario_world(sf)
    begin(world, sf)
    for _minute in range(60):  # (at dusk, `fe`, they are not seen for the first half hour)
        world.run(60)
        items = world.readings["strangers"]["items"]
        hers = next((i for i in items if i["id"] == "gloire"), {})
        alike = len(items) == 2 and all("frigate" in i["known"] for i in items)
        if alike and hers.get("nation") == "britain":  # (`ff`: after some minutes under her own)
            break
    assert hers.get("nation") == "britain"  # the ruse
    near = min(items, key=lambda i: world.lookout.sail_of(i["id"]).judged_m)["id"] == "gloire"
    rank = "the nearer frigate" if near else "the farther frigate"
    lines = [_line(world, i["id"]) for i in items]
    for order in FIGHT:
        asked, whom, said = _given(world, order, "the frigate")
        assert whom is None and "Two sail answer to" in said, said
        assert _given(asked, order, rank)[1] == "gloire"
        if len(set(lines)) == 2:
            assert _given(asked, order, _line(world, "gloire"))[1] == "gloire"
        twice, whom, again = _given(asked, order, "the frigate")
        assert whom is None and again != said
        got = [_given(twice, order, words)[1] for words in _offered(again)]
        assert len(got) == 2 and "gloire" in got and len(set(got)) == 2, (again, got)


@pytest.mark.parametrize(
    "miles, asked", [(0.34, False), (1.2, True), (2, True), (3, True), (5, True)]
)
def test_the_ship_engaged_gone_far_off_is_not_meant_unasked_with_an_enemy_alongside(miles, asked):
    """The play reader's scene: the guns laid on a French frigate that has drawn away, and a second
    come up to three and a half cables on the same bow. "The frigate" was the one five miles off,
    to the guns and the boarders, and nothing was asked. While she is the near one, or no more than
    twice as far, nothing is."""
    world = _fight(("frigate", "france", 33.0, 0.50), ("frigate", "france", 30.0, 0.34))
    _judge(world, sail_1=600.0, sail_2=1500.0)
    world.submit("engage the nearer frigate to starboard")
    assert _mark_of(world) == "sail-1"
    _judge(world, sail_1=miles * 1852.0, sail_2=650.0)
    for order in (*FIGHT, "lay her aboard"):
        here, whom, said = _given(world, order, "the frigate")
        if not asked:
            assert whom == "sail-1" and "Two sail" not in said, said
            continue
        assert "Two sail" in said and "The order is given for none of them" in said, said
        assert _mark_of(here) == "sail-1" and "laying_aboard" not in here.ship.extra
        answer = "lay her aboard: {}" if "{}" not in order else order
        assert _given(here, answer, "the nearer frigate")[1] == "sail-2"
        assert _given(here, answer, "the farther frigate")[1] == "sail-1"


def test_a_friend_alongside_does_not_make_the_ship_engaged_asked_about():
    """The guns on an enemy a mile off and our own frigate two cables from us: it is the enemy."""
    world = _fight(("frigate", "france", 33.0, 0.50), ("frigate", "britain", 30.0, 0.34))
    world.submit("engage the French frigate to starboard")
    _judge(world, sail_1=1900.0, sail_2=380.0)
    for order in (*FIGHT, "lay her aboard"):
        assert _given(world, order, "the frigate")[1] == "sail-1"


@pytest.mark.parametrize("nation", ["denmark", "britain"])
def test_the_guns_on_a_friend_do_not_make_her_the_one_meant_when_an_enemy_comes_up(nation):
    """Player A: the guns once on a neutral, "the frigate" stayed the Dane when an enemy came up,
    and the boarders steered for her. With no enemy by, nothing is asked of the ship engaged."""
    shown = {"denmark": "Danish", "britain": "British"}[nation]
    world = _fight(("frigate", nation, 33.0, 0.40), ("frigate", "france", 60.0, 0.60))
    world.submit(f"engage the {shown} frigate to starboard")
    assert _mark_of(world) == "sail-1"
    _judge(world, sail_1=720.0, sail_2=1100.0)
    for order in (*FIGHT, "lay her aboard"):
        here, whom, said = _given(world, order, "the frigate")
        assert "Two sail" in said and "The order is given for none of them" in said, said
        answer = "lay her aboard: {}" if "{}" not in order else order
        assert _given(here, answer, "the French frigate")[1] == "sail-2"
    world = _fight(("frigate", nation, 33.0, 0.40), ("frigate", nation, 60.0, 0.60))
    world.submit(f"engage the nearer {shown} frigate to starboard")
    assert _mark_of(world) == "sail-1"  # and only another friend by
    for order in FIGHT:
        assert _given(world, order, "the frigate")[1] == "sail-1"


@pytest.mark.parametrize("order", FIGHT)
def test_an_order_only_read_asks_nothing_and_answers_nothing(order):
    """The page's keys and the door's refusals read which sail an order would be of, giving none
    (`orders.sails.named`): nobody was asked, so that "the farther frigate" given next is no
    answer; and a question that is open stays so."""
    from freesail.api import sail_keys
    from freesail.orders import sails
    from freesail.ship.stub import OrderError

    world = _two_british()
    with pytest.raises(OrderError, match="Two sail answer to"):
        sails.named(world.ship, order.format("the frigate"))
    assert "_asked" not in world.lookout.__dict__
    assert _given(world, order, "the farther frigate")[1] is None
    asked, _whom, _said = _given(world, order, "the frigate")
    kept = dict(asked.lookout.__dict__["_asked"])
    with sail_keys._as_the_giver(asked, "captain"):  # as the door reads it
        assert sails.named(asked.ship, order.format("the farther frigate")) == ["sail-1"]
    assert asked.lookout.__dict__["_asked"] == kept
    assert _given(asked, order, "the nearer frigate")[1] == "sail-2"


def test_the_guns_are_not_laid_on_a_neutral_for_the_enemy_shut_in_behind_the_land():
    """Carried fault 565 joined with package 154's land: of a Frenchman and a Dane, both brigs, it
    is asked which; with the Frenchman behind the Lizard the Dane alone answered, and was taken."""
    from datetime import datetime

    from freesail import units
    from freesail.orders.errors import OrderError
    from freesail.orders.gunnery import _mark
    from freesail.world.geo import Position, destination
    from freesail.world.ships import vessel_from_spec
    from tests.test_known_truths import _sea_at

    w = _sea_at(
        49.97, -5.24, "data/ships/frigate-36.yaml", datetime(1805, 6, 12, 10, 0), climatology=True
    )
    places = {"Marie": ("france", 49.955, -5.22), "Dane": ("denmark", 49.95, -5.25)}
    ships = {}
    for name, (nation, lat, lon) in places.items():
        w.vessels.serial += 1
        spec = {
            "description": "merchant brig",
            "name": name,
            "nation": nation,
            "position": Position(lat, lon),
            "goal": "bound for Falmouth",
        }
        ships[name] = w.vessels.add(vessel_from_spec(w, spec, w.vessels.serial))

    def look():
        w.clock.tick += 60
        w.lookout.look(w)

    look()
    with pytest.raises(OrderError, match="Two sail answer to"):
        _mark(w.ship, "the brig")
    ships["Marie"].position = Position(49.97, -5.17)
    look()
    assert w.lookout.shut_in(ships["Marie"].id)
    with pytest.raises(OrderError, match="is shut in behind the land, last seen bearing"):
        _mark(w.ship, "the brig")
    asked, sail = w.lookout.meant("the brig", w)  # the boarders ask by the same
    assert asked.endswith("SE.") and sail is None
    # the Dane by her own colours is the one meant
    assert _mark(w.ship, "the Danish merchant brig")[0] == str(ships["Dane"].id)
    # a stranger come to the very bearing she was lost on is refused by it, for it may be the
    # other that is meant; by her own whole line, with her distance, she is taken
    lost = w.lookout.last_place_of(str(ships["Marie"].id))[1]
    ships["Dane"].position = destination(w.position, lost, 2.5 * units.NAUTICAL_MILE)
    look()
    (item,) = w.lookout.strangers(w, 0.0)["items"]
    with pytest.raises(OrderError, match="is shut in behind the land"):
        _mark(w.ship, f"the brig bearing {item['bearing']}")
    hers = f"the brig {item['relative']}, bearing {item['bearing']}, distant {item['estimate']}"
    assert _mark(w.ship, hers)[0] == str(ships["Dane"].id)
