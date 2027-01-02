"""The razee *Indefatigable* as she is drawn within and aloft (package 135;
docs/design/Brief-Package135-Razee.md, docs/design/Show-Package135-Razee.md).

- **Nothing that sails or fights her has moved**: her file with what is only drawn taken out is the
  same, figure for figure, as a kept sum of it; her decks, which the casualties read for what is
  covered, say what they said; no gun's deck stands elsewhere.
- **Her own sheets' figures** (ZAZ2371, ZAZ2373 to ZAZ2375): her lower deck under her gun deck and
  with no port; her channels between her two rows of ports, with the deadeyes the side view shows;
  her wall on the quarterdeck and none on the gun deck; what stands under her forecastle.
"""

from __future__ import annotations

import hashlib
import json
from types import SimpleNamespace

import pytest
import yaml
from test_ship_gl_depth import SHIPS

from freesail.combat.places import covered_decks
from freesail.ship.loader import load_spec
from freesail.ship.profile import deck_at, interp
from freesail.ship.schema import DRAWN_WITHIN

RAZEE = "razee-44.yaml"
# of her file before package 135, by `_sailed_and_fought`
KEPT_SUM = "061f51a548f5eb1ea13d90697c7bca7e0561b1085938d213554e34df8deee48c"


@pytest.fixture(scope="module")
def spec():
    return load_spec(SHIPS / RAZEE)


def _sailed_and_fought(doc: dict) -> str:
    """The sum of her file with what is only drawn left out: her rooms and walls, her channels, and
    her decks, which are held by themselves below."""
    for key in DRAWN_WITHIN:
        doc["hull"].pop(key, None)
    doc["hull"]["profile"].pop("decks_m")
    for spar in doc["spars"]:
        spar.pop("channel", None)
    return hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()


def test_nothing_that_sails_or_fights_her_has_moved(spec):
    doc = yaml.safe_load((SHIPS / RAZEE).read_text("utf-8"))
    decks = dict(doc["hull"]["profile"]["decks_m"])
    assert _sailed_and_fought(doc) == KEPT_SUM
    # her decks where they were, each only carried on to its end
    assert decks["upper"][:3] == [[-23.16, 1.72], [0.0, 1.39], [19.81, 1.63]]
    assert decks["quarterdeck"][1:] == [[-23.16, 3.9], [-1.71, 3.68]]
    assert decks["forecastle"][:2] == [[11.73, 3.75], [19.81, 3.81]]
    assert covered_decks(SimpleNamespace(spec=spec)) == {"upper"}
    # and the uppermost deck where any gun of hers stands, to the centimetre
    before = SimpleNamespace(
        decks_m=tuple(
            (word, pts)
            for word, pts in (
                ("upper", ((-23.16, 1.72), (0.0, 1.39), (19.81, 1.63))),
                ("quarterdeck", ((-23.16, 3.9), (-1.71, 3.68))),
                ("forecastle", ((11.73, 3.75), (19.81, 3.81))),
                ("roundhouse", ((-26.61, 5.99), (-23.16, 6.01), (-17.28, 5.93))),
            )
        )
    )
    guns = [gun for fit in spec.armament.fits.values() for gun in fit.guns]
    assert guns
    for gun in guns:
        was, now = deck_at(before, gun.x_m), deck_at(spec.hull.profile, gun.x_m)
        assert now == pytest.approx(was, abs=0.011), gun.id


def test_her_lower_deck_lies_under_her_gun_deck_and_has_no_port(spec):
    profile = spec.hull.profile
    decks = dict(profile.decks_m)
    low, gun = decks["lower"], decks["upper"]
    assert gun[0][0] < low[0][0] and low[-1][0] <= gun[-1][0]
    for x in (p[0] for p in low):
        assert interp(low, x) < 0.0  # a berth deck: under her water
        assert 2.0 < interp(gun, x) - interp(low, x) < 2.4, x
    assert "lower" not in dict(profile.ports_m)


def test_her_channels_lie_between_her_rows_of_ports_with_her_sheets_deadeyes(spec):
    hull, profile = spec.hull, spec.hull.profile
    masts = {s.id.split(".")[0]: s for s in spec.spars if s.channel is not None}
    # ten, ten and seven shrouds, and the backstays' deadeyes abaft them (ZAZ2371)
    assert {m: (s.channel.shrouds, s.channel.backstays) for m, s in masts.items()} == {
        "fore": (10, 2),
        "main": (10, 3),
        "mizzen": (7, 2),
    }
    sizes = dict(profile.port_size_m)
    for name, over, under in (
        ("fore", "upper", "forecastle"),
        ("main", "upper", "quarterdeck"),
        ("mizzen", "quarterdeck", None),
    ):
        ch = masts[name].channel
        z = hull.deck_height_m + ch.height_m
        for x, sill, _hb in dict(profile.ports_m)[over]:
            if ch.aft_m < x < ch.fore_m:
                assert sill + sizes[over][1] < z, (name, x)
        for x, sill, _hb in dict(profile.ports_m)[under] if under else ():
            if ch.aft_m < x < ch.fore_m:
                assert z < sill, (name, x)


def test_she_is_walled_before_her_captains_rooms_and_nowhere_on_her_gun_deck(spec):
    walls = dict(spec.hull.bulkheads_m)
    roundhouse = dict(spec.hull.profile.decks_m)["roundhouse"]
    assert walls["upper"] == ()
    (wall,) = walls["quarterdeck"]
    assert 0.0 < roundhouse[-1][0] - wall < 0.1  # under the breast of the deck over them


def test_what_stands_under_her_forecastle_is_in_its_order_and_within_her(spec):
    room, profile = dict(spec.hull.galley_m), spec.hull.profile
    decks = dict(profile.decks_m)
    fore_mast = next(s.x_m for s in spec.spars if s.id == "fore.mast")
    along = [
        decks["forecastle"][0][0],
        *room["bitts_aft"][:2],
        room["stove"][0],
        room["funnel"][0],
        room["stove"][1],
        *room["bitts_fore"][:2],
        fore_mast,
        room["bowsprit_heel"][0],
        *room["manger"][:2],
        decks["upper"][-1][0],
    ]
    assert along == sorted(along)
    # the sick berth's canvas clear of the gun in her twelfth port and of the fore bitts
    gun = dict(profile.ports_m)["upper"][11][0]
    assert gun + 0.7 < room["sick_berth"][0]
    assert room["bitts_fore"][2] < room["sick_berth"][2]
