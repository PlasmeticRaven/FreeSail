"""A hull for every boat (the owner, 1 January 2027: "can we ensure each ship has at least one
functioning boat hull, preferably making the implementation for any boat to be launched as a hull
at the same time to avoid a double implementation"): each boat of each ship's list has a file of
her own, by the ships' tool's rule from her kind and her length where no pattern is she, and is
manned by the one road there is (`boats.man_boat`). Forty-four boats had none, and ten ships no
boat that had.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

from freesail.ship.loader import load_ship
from tests.test_brains import world_at

ROOT = Path(__file__).resolve().parents[1]
SHIPS = ROOT / "data" / "ships"
CARRIERS = sorted(p.stem for p in SHIPS.glob("*.yaml") if not p.stem.startswith("boat-"))
BOATS = sorted(p.stem for p in SHIPS.glob("boat-*.yaml"))
PATTERNS = ("boat-yawl-16", "boat-cutter-23", "boat-launch-25", "boat-cutter-28", "boat-launch-31")
FINE = ("cutter", "pinnace", "barge")

sys.path.insert(0, str(ROOT / "tools"))


def _hers(stem: str) -> dict[str, float]:
    d = yaml.safe_load((SHIPS / f"{stem}.yaml").read_text("utf-8"))
    hull, (mast, _yard), (lug,) = d["hull"], d["spars"], d["sails"]
    return {
        "length": hull["length_waterline_m"],
        "draught": hull["draught_m"],
        "side": hull["deck_height_m"],
        "weight": hull["displacement_kg"],
        "mast": mast["height_m"],
        "lug": lug["area_m2"],
        "speed": hull["hull_speed_kn"],
        "oars": d["oars"]["number"],
    }


def boats_files_taken_out(old, new):
    """Old beside new, for the tests that hold a ship's file to what git had: each of her boats
    that had no file of its own has one now, one key and no other, the file there; the keys taken
    out of `new`, and whose they were."""
    given = []
    for was, now in zip(old["boats"], new["boats"], strict=True):
        if "file" not in was:
            assert (ROOT / now.pop("file")).is_file(), now["id"]
            given.append(now["id"])
    return given


@pytest.mark.parametrize("ship", CARRIERS)
def test_every_boat_of_every_ship_is_manned_pulls_away_and_comes_back(ship):
    """Each in her turn: her people in her, a boat's length and oars as the ship's list has them,
    pulling at a boat's pace, and hoisted in again."""
    w = world_at(49.9, -5.6, f"data/ships/{ship}.yaml")
    w.run(5)
    own, listed = w.own, w.ship.spec.boats
    w.ship.dyn.speed = 0.0
    assert listed
    for b in listed:
        told = w.submit(f"go to {b.name}")
        assert w.own is not own, (b.name, told.text)
        assert w.ship.spec.oars.number == b.oars, b.name
        # the patterns serve a boat a foot or four shorter, as the ships' lists have had them
        long_ft = w.ship.spec.hull.length_waterline_m / 0.3048
        assert -0.2 <= long_ft - b.length_ft <= 4.1, (b.name, long_ft)
        for order in ("out oars", "give way", "steer south"):
            w.submit(order)
        w.run(60)
        assert 2.5 < w.ship.dyn.speed * 1.944 < 4.5, b.name
        w.submit("come alongside")
        for _ in range(40):
            if w.own is own:
                break
            w.run(15)
        assert w.own is own, b.name


# the boat each ship sends where none is named: the largest that takes no more than a third of her
# company, and where every one takes more, the smallest she has
UNNAMED = {
    "bilander": "long_boat",
    "brig": "launch",
    "coastguard-tartane": "boat",
    "corvette-20": "launch",
    "cutter": "boat",
    "frigate-36": "launch",
    "hermaphrodite-brig": "long_boat",
    "lugger": "boat",
    "merchant-brig": "jolly_boat",
    "merchant-xebec": "boat",
    "polacre": "jolly_boat",
    "polacre-of-war": "long_boat",
    "privateer-schooner": "long_boat",
    "razee-44": "launch",
    "seventy-four": "launch",
    "sixty-four": "launch",
    "smack": "boat",
    "tartane": "boat",
    "three-decker": "launch",
    "topsail-schooner": "long_boat",
    "xebec": "launch",
}


def test_the_boat_nobody_has_named_is_the_largest_her_people_can_spare():
    """With a hull for every boat, "go to the boat" put seven of a merchant brig's sixteen in her
    long-boat, which had none before and was passed over for her jolly boat. Called for by her
    name the long-boat is had."""
    from types import SimpleNamespace

    from freesail.world.boats import boat_named

    got = {}
    for ship in CARRIERS:
        hull = SimpleNamespace(ship=load_ship(f"data/ships/{ship}.yaml"))
        got[ship] = boat_named(hull, "the boat").id
        assert boat_named(hull, "").id == got[ship]
        for b in hull.ship.spec.boats:
            assert boat_named(hull, b.name).id == (got[ship] if b.name == "the boat" else b.id)
    assert got == UNNAMED


def test_the_files_are_the_boats_the_ships_list_and_no_other():
    asked = {
        Path(b.file).stem for s in CARRIERS for b in load_ship(f"data/ships/{s}.yaml").spec.boats
    }
    assert set(BOATS) == asked | set(PATTERNS)


def test_a_boat_by_rule_lies_between_her_neighbours_and_the_patterns_are_as_they_were():
    """By kind and length on the lines through the five patterns: in each family every figure
    grows with the length, and the rule at a pattern's own length is the pattern's within a tenth:
    the patterns themselves are filed by hand, and the rule writes none of them."""
    import gen_ships as g

    for fine in (True, False):
        family = sorted(
            (s for s in BOATS if (s.split("-")[1] in FINE) is fine),
            key=lambda s: _hers(s)["length"],
        )
        rows = [_hers(s) for s in family]
        for a, b, name in zip(rows, rows[1:], family[1:], strict=False):
            for k in ("weight", "mast", "lug", "side", "speed"):
                assert b[k] >= a[k] * 0.999, (name, k, a[k], b[k])
            assert b["draught"] >= a["draught"] - 0.101, name  # filed to a tenth of a metre
    for row in g.BOAT_PATTERNS:
        ruled = g.boat_by_rule(row[1], row[3], row[7])
        for k in (4, 5, 8, 9):
            assert ruled[k] == pytest.approx(row[k], rel=0.1), (row[0], k)
        # and her weight, for the box of her length, breadth and draught as filed, is theirs
        assert ruled[6] / g.ft(ruled[5]) == pytest.approx(row[6] / g.ft(row[5]), rel=0.01), row[0]


SAVES = ROOT / "tests" / "fixtures" / "saves"


@pytest.mark.parametrize(
    "save",
    [
        "m5c-cutter-tick34091",
        "m5c-b-harpy-tick602100",
        "pre-ruling-13-razee-as-razeed-1795",
    ],
)
def test_a_game_saved_before_them_has_them_when_it_is_opened_and_says_so(save):
    """Player A: a checkpoint of before refused `go to the jolly boat`, "has no file of her own",
    for as long as the game was played, and the owner's long games open by the checkpoint. Kept
    saves of three ships, written by older builds: each boat is manned from the opened game."""
    from freesail.core import replay
    from freesail.world import boats

    path = SAVES / f"{save}.checkpoint"
    header, world = replay.read_checkpoint(path)
    listed = [b.name for b in world.ship.spec.boats]
    (said,) = [w for w in header["given"] if "could be taken as a vessel" in w]
    assert f"every boat of the {world.ship.name} can be now" in said, said
    for name in listed:
        _header, world = replay.read_checkpoint(path)
        world.ship.dyn.u = world.ship.dyn.v = 0.0  # hove to, for a boat is not hoisted out of way
        hull, told = boats.man_boat(world, world.own, name)
        assert boats.is_boat(hull) and hull.ship.spec.oars.number > 0, told
    # and one saved now has nothing to be given, nor is anything said
    w = world_at(49.9, -5.6, "data/ships/cutter.yaml")
    from freesail.core.gained import give_what_is_missing

    assert not [t for t in give_what_is_missing(w) if "could be taken" in t]


@pytest.mark.parametrize(
    "ship, order, boat, where",
    [
        ("merchant-brig", "tow her with the long-boat to the N", "the long-boat", "to the N"),
        ("frigate-36", "tow her with the barge to the NE", "the barge", "to the NE"),
        ("frigate-36", "tow her with the cutter", "the first cutter", "ahead"),
        ("frigate-36", "tow her with the jolly boat right ahead", "the jolly boat", "ahead"),
        ("frigate-36", "tow her with the boat to the NE", "the launch", "to the NE"),
        ("frigate-36", "tow her to the NE", "the launch", "to the NE"),
    ],
)
def test_the_boat_that_tows_is_the_one_named(ship, order, boat, where):
    """Player A: `tow her with the long-boat to the N` was read as a bearing and refused, and
    `tow her with the cutter` sent the launch."""
    w = world_at(49.9, -5.6, f"data/ships/{ship}.yaml")
    w.run(5)
    w.ship.dyn.u = w.ship.dyn.v = 0.0
    told = w.submit(order)
    assert told.kind == "boat.towing", told.text
    assert told.text.startswith(f"{boat[:1].upper()}{boat[1:]} hoisted out and manned for the tow")
    assert f"she pulls {where}" in told.text


def test_a_towing_boat_she_has_not_got_and_a_bearing_that_is_none_are_said():
    w = world_at(49.9, -5.6, "data/ships/frigate-36.yaml")
    w.run(5)
    w.ship.dyn.u = w.ship.dyn.v = 0.0
    assert "No boat of hers answers to 'gig'" in w.submit("tow her with the gig to the N").text
    told = w.submit("tow her with the barge to the moon")
    assert "'to the moon' is not a bearing to tow her on" in told.text


@pytest.mark.parametrize(
    "order, said",
    [
        # THIS ROW CHANGED, OLD BESIDE NEW (package 151's join with the boats' bundle; the lead's
        # ruling of 1 January 2027, 19:47, on the owner's word of 31 December 2026, "every boat
        # of a ship being usable as it's own thing", and carried fault 521). OLD: the launch
        # went in the cutter's place and the log said so:
        #     ("send the cutter ashore",
        #      "'go to the first cutter' takes the first cutter out manned."),
        # NEW: the first cutter herself goes, and nothing is said, for nothing was put in her
        # place; the row says which boat is away.
        ("send the cutter ashore", None),
        ("send the gig ashore", "She carries no gig."),
        ("send the launch ashore", None),
        ("send the boat ashore", None),
    ],
)
def test_an_errand_says_which_boat_goes_where_another_was_named(order, said):
    """One boat stood for all in the script's errands (the owner, 5 December 2026), when one
    alone had a hull, and `send the cutter ashore` sent the launch and did not say so. Every
    boat has her hull since, and the owner's word of 31 December 2026 is that each is usable as
    her own thing (the lead's ruling of 1 January 2027): THE BOAT NAMED IN THE ORDER IS THE
    BOAT SENT. What this test protects is held: no boat goes in another's place in silence.
    Where the order names a boat she has, that boat goes; where it names one she has not, it is
    refused (as no order she understands, where no form of the order has the name); where it
    names none, nothing was put in another's place."""
    from tests.test_ports import CARRICK_ROAD, at_anchor_in

    w = at_anchor_in(CARRICK_ROAD)
    began = len(w.log)
    told = w.submit(order)
    if order == "send the cutter ashore":
        assert told.kind != "order.rejected", told.text
        assert w.dealings.boat.away and w.dealings.boat.boat_name == "the first cutter"
    lines = [e.text for e in list(w.log)[began:] if e.kind == "boat.stands"]
    if told.kind == "order.rejected":
        assert "gig" in order  # no form of the order has her name
        return
    want = (
        []
        if said is None
        else [f"The launch goes: she stands for all her boats in an errand. {said}"]
    )
    assert lines == want


@pytest.mark.parametrize("ship", CARRIERS)
def test_a_boat_of_hers_can_carry_her_kedge(ship):
    """Package 151, weighing a kedge against the boat: the merchant xebec's one boat, a yawl of a
    tenth of a ton, could not take her own kedge of 120 kg."""
    spec = load_ship(SHIPS / f"{ship}.yaml").spec
    kedges = [a.weight_kg for a in spec.ground_tackle.anchors if a.kind == "kedge"]
    assert kedges and min(kedges) <= 1000.0 * max(b.tons for b in spec.boats)


def test_a_tow_in_hand_is_turned_by_the_boat_that_has_it_and_by_no_other():
    """Carried fault 541's order, with the boat named (the fourth merge's and this, joined)."""
    w = world_at(49.9, -5.6, "data/ships/frigate-36.yaml")
    w.run(5)
    w.ship.dyn.u = w.ship.dyn.v = 0.0
    assert w.submit("tow her with the barge to the NE").kind == "boat.towing"
    w.run(30)
    told = w.submit("tow her with the barge to the E")
    assert told.kind == "boat.towing" and "she pulls to the E" in told.text, told.text
    assert "she pulls to the SE" in w.submit("tow her with the boat to the SE").text
    told = w.submit("tow her with the cutter to the S")
    assert told.kind == "order.rejected" and "The barge is towing her already" in told.text


@pytest.mark.parametrize("where", ["on her deck", "in her boat", "an observer"])
def test_the_load_names_the_players_ship_and_no_other(where):
    """Player A: a French frigate under British colours, "a frigate" to the lookout, was named the
    Gloire by the line said as the save was opened. Every ship has her boats' files all the same."""
    from freesail.core.gained import give_what_is_missing
    from tests.test_tow import _with_a_consort

    w, harpy = _with_a_consort()
    w.hulls[harpy.id].vessel.signals.colours.nation = "france"
    ship = w.own
    if where == "in her boat":
        assert w.submit("go to the boat").kind == "person.aboard"
    elif where == "an observer":
        w.followed = None
    boats = [b for s in (ship.ship, harpy.ship) for b in s.spec.boats]
    for b in boats:
        b.file = None
    for s in (ship.ship, harpy.ship):
        del s.__dict__["guns"]  # and as she was before ships carried guns (carried fault 625)
    said = give_what_is_missing(w)
    assert all(b.file for b in boats) and ship.ship.guns == harpy.ship.guns == {}
    if where == "an observer":
        assert said == []
        return
    guns, boats_said = said
    assert guns.endswith(f"before ships carried guns: the {ship.ship.name} carries none.")
    assert f"every boat of the {ship.ship.name} can be now" in boats_said, said
    assert not any(harpy.ship.name in t for t in said)


def test_the_load_says_which_of_her_boats_is_left_out():
    from freesail.core.gained import give_what_is_missing

    w = world_at(49.9, -5.6, "data/ships/frigate-36.yaml")
    *_others, last = w.ship.spec.boats
    for b in w.ship.spec.boats:
        b.file = None
    last.length_ft += 1.0  # no boat of her file's today
    (said,) = [t for t in give_what_is_missing(w) if "could be taken as a vessel" in t]
    assert f"every boat of the {w.ship.name} but {last.name} can be now" in said, said
