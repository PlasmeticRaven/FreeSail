"""The razee *Indefatigable* as she is drawn within and aloft (package 135;
docs/design/Brief-Package135-Razee.md, docs/design/Show-Package135-Razee.md).

- **Nothing that sails or fights her has moved**: her file with what is only drawn taken out is the
  same, figure for figure, as a kept sum of it; her decks, which the casualties read for what is
  covered, say what they said; no gun's deck stands elsewhere.
- **Her own sheets' figures** (ZAZ2371, ZAZ2373 to ZAZ2375): her lower deck under her gun deck and
  with no port; her channels between her two rows of ports, each deadeye where the side view has it;
  her wall on the quarterdeck and none on the gun deck; what stands under her forecastle.
- **Her captain's rooms** are on her quarterdeck, under the roundhouse and abaft her mizen: a person
  walks from the cabin into the coach, the bed place and both quarter galleries, stepping down into
  these, and never out of her. Her galleries are as her side view has them, and no part of them is
  drawn across her.
- **Her gunroom** has neither bins nor tiller, twelve cabins each by its owner's name, and a person
  walks into every one of them; **her sick berth's** cots hang abaft the gun in it, clear of its way
  in. A file that gives what could not be is refused in words.
- **A save of hers from before** (a real one, of October 2026) opens with all of it from her file,
  her lower deck too, and nothing said of her decks is otherwise.
"""

from __future__ import annotations

import hashlib
import json
from types import SimpleNamespace

import pytest
import yaml
from test_inside import _guns
from test_rigging import _node, needs_node
from test_ship_gl_depth import ROOT, SHIPS, _sails_set

from freesail.combat.places import covered_decks
from freesail.core import replay
from freesail.ship.loader import load_spec, ship_from_dict
from freesail.ship.profile import deck_at, interp
from freesail.ship.schema import DRAWN_WITHIN, ShipFileError

RAZEE = "razee-44.yaml"
# of her file before package 135, by `_sailed_and_fought`
KEPT_SUM = "1a7c3fb74fdb0f455b7bcd52df1dfed3608b51ce40b4d2f8f2987981bc21ccaa"


@pytest.fixture(scope="module")
def spec():
    return load_spec(SHIPS / RAZEE)


def _sailed_and_fought(doc: dict) -> str:
    """The sum of her file with what is only drawn left out: her rooms and walls, her channels, her
    quarter galleries, and her decks, which are held by themselves below."""
    for key in DRAWN_WITHIN:
        doc["hull"].pop(key, None)
    doc["hull"]["profile"].pop("decks_m")
    doc["hull"]["profile"]["form"]["stern"].pop("galleries_m")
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


GANGS = """
  const s = P.buildSkeleton(d.graph, d.snap), r = R.rigged(d.graph, d.snap, s, false), out = {};
  r.standing.gangs.filter(g => g.side > 0 && !g.aloft).forEach(g =>
    out[g.mast] = g.lines.filter(l => l[2]).map(l => l[0][0]));
  const chains = r.standing.ropes.filter(q => q.cls === 'iron' && /^mizzen/.test(q.what || ''));
  return {out, low: Math.min(...chains.map(q => Math.min(q.a[2], q.b[2])))};
"""


@needs_node
def test_each_deadeye_is_drawn_where_her_sheet_has_it(spec, tmp_path):
    got = _node(tmp_path, _sails_set(RAZEE, True), GANGS)
    for s in spec.spars:
        if s.channel is not None:
            at = s.channel.at_m[s.channel.backstays :]  # her shrouds', fore of the backstays'
            drawn = sorted(got["out"][s.id.split(".")[0]])
            assert drawn == pytest.approx(list(at), abs=0.01), s.id
    # her mizen's chains end on the channel wale under it, over her gun ports and not across them
    sizes, ports = dict(spec.hull.profile.port_size_m), dict(spec.hull.profile.ports_m)
    assert got["low"] > max(sill for _x, sill, _hb in ports["upper"][:3]) + sizes["upper"][1]


WITHIN = """
  const I = require(d.inside), o = I.opened(d.graph, P.buildSkeleton(d.graph, d.snap)), by = {};
  o.spaces.forEach(s => by[s.id] = s);
  const G = by.gunroom, F = by.forecastle, H = d.graph.hull.gunroom_m, names = [];
  // from amidships a step at a time to each cabin's door, and in at it
  const start = G.start('gunroom').at;
  [-1, 1].forEach(sign => [H.cabins_aft, H.cabins_fore].forEach(run => {
    const long = (run[1] - run[0]) / run[4];
    for (let i = 0; i < run[4]; i++) {
      const x = run[0] + long * i;
      const inner = t => run[2] + (run[3] - run[2]) * (t - run[0]) / (run[1] - run[0]);
      let best = null;
      for (let t = x + 0.1; t < x + long - 0.1; t += 0.05) {
        let p = [t, sign * (inner(t) - 0.5), 0];
        for (let n = 0; n < 24; n++) p = G.walk(p, 0, sign * 0.05);
        if (!best || Math.abs(p[1]) > Math.abs(best[1])) best = p;
      }
      names.push([G.named(best), Math.abs(best[1]) > inner(best[0]) + 0.2]);
    }
  }));
  const f = F.made(), what = {};
  G.made().faces.concat(f.faces).forEach(q => what[q.what] = (what[q.what] || 0) + 1);
  const sick = F.start('sick berth').at;
  return {start, names, what, sick, named: F.named(sick)};
"""


@needs_node
def test_a_person_walks_into_each_of_her_twelve_cabins_by_its_owners_name(spec, tmp_path):
    got = _node(tmp_path, _guns(_sails_set(RAZEE, True), "run_out"), WITHIN)
    room = dict(spec.hull.gunroom_m)
    assert "bins" not in room and "tiller" not in room
    assert got["names"] == [
        [f"in {whose} cabin", True] for side in room["berths"] for whose in side
    ]
    assert not {"a bread bin", "the tiller", "the tiller's sweep"} & set(got["what"])
    assert got["named"] == "in her sick berth"


@pytest.mark.parametrize(
    "change, words",
    [
        (lambda d: d["hull"]["gunroom_m"]["berths"]["larboard"].pop(), "whose each cabin is"),
        (lambda d: d["hull"]["gunroom_m"].pop("pantry"), "the hull's gunroom_m is .* give each of"),
        (lambda d: d["spars"][0]["channel"]["at_m"].pop(), "give each of its 12, aft to forward"),
        (lambda d: d["spars"][0]["channel"]["at_m"].reverse(), "give each of its 12"),
        (lambda d: d["spars"][0]["channel"].update(at_m=4.0), "give each deadeye's x"),
    ],
)
def test_what_could_not_be_is_refused_in_words(change, words):
    doc = yaml.safe_load((SHIPS / RAZEE).read_text("utf-8"))
    change(doc)
    with pytest.raises(ShipFileError, match=words):
        ship_from_dict(doc, source="a test's")


def test_a_channel_with_no_places_of_its_own_is_saved_as_before_it(spec):
    frigate = load_spec(SHIPS / "frigate-36.yaml")
    assert all("at_m" not in s.channel.__getstate__() for s in frigate.spars if s.channel)
    assert all("at_m" in s.channel.__getstate__() for s in spec.spars if s.channel)


def test_a_save_of_hers_from_before_opens_with_her_rooms_and_their_decks(spec):
    save = ROOT / "tests/fixtures/saves/pre-ruling-13-razee-as-razeed-1795.checkpoint"
    saved = replay.read_checkpoint(save)[1].ship.spec
    for key in DRAWN_WITHIN:
        assert getattr(saved.hull, key) == getattr(spec.hull, key), key
    assert saved.hull.profile == spec.hull.profile  # her decks, and her stern's galleries
    assert covered_decks(SimpleNamespace(spec=saved)) == {"upper"}
    channels = {s.id: s.channel for s in spec.spars if s.channel is not None}
    assert {s.id: s.channel for s in saved.spars if s.channel is not None} == channels


CABIN = """
  const I = require(d.inside), o = I.opened(d.graph, P.buildSkeleton(d.graph, d.snap));
  const R9 = o.rooms;
  const C = o.spaces.filter(s => s.id === 'cabin')[0], seen = {}, been = new Set(), names = {};
  const key = p => Math.round(p[0] * 5) + ',' + Math.round(p[1] * 5), q = [C.start('cabin').at];
  been.add(key(q[0]));
  let out = 0;
  while (q.length) {
    const p = q.shift(), n = C.named(p);
    names[n] = Math.min(names[n] || 9, +(p[2] - R9.shape.deck(p[0])).toFixed(2));
    if (!C.holds(p)) out++;
    for (const [x, y] of [[0.2, 0], [-0.2, 0], [0, 0.2], [0, -0.2]]) {
      const to = C.walk(p, x, y);
      if (!been.has(key(to))) { been.add(key(to)); q.push(to); }
    }
  }
  const all = o.inside.faces.concat(C.made().faces)
    .filter(f => /quarter gallery/.test(f.what || ''));
  const long = f => Math.max(...f.pts.map((p, i) => Math.hypot(...p.map((v, j) =>
    v - f.pts[(i + 1) % f.pts.length][j]))));
  const xs = [].concat(...all.map(f => f.pts.map(p => p[0]))), S = R9.shape;
  return {names, out, on: S.on, mast: S.mast, cover: S.cover, galleries: all.length,
    longest: Math.max(...all.map(long)), ends: [Math.min(...xs), Math.max(...xs)],
    windows: R9.holes.filter(h => h.across).length};
"""


@needs_node
def test_her_captains_rooms_are_on_her_quarterdeck_with_her_galleries_as_her_side_view_has(
    spec, tmp_path
):
    got = _node(tmp_path, _guns(_sails_set(RAZEE, True), "run_out"), CABIN)
    assert got["on"] == "quarterdeck" and got["mast"] is None and got["cover"] is None
    assert got["out"] == 0 and got["windows"] == 5
    assert set(got["names"]) == {
        "in her great cabin",
        "in her coach",
        "in her captain's bed place",
        "in her larboard quarter gallery",
        "in her starboard quarter gallery",
    }
    # he stands at a man's height in them, and lower where he has stepped down into a gallery
    assert got["names"]["in her coach"] == pytest.approx(1.65, abs=0.01)
    assert 1.0 < got["names"]["in her larboard quarter gallery"] < 1.35
    ((_aft, fore, _low, _high),) = spec.hull.profile.form.stern.galleries_m
    taffrail = spec.hull.profile.stern_m[-1][0]  # as far aft as the quarter piece goes up
    assert got["galleries"] > 500 and got["longest"] < 1.5
    assert taffrail - 0.1 < got["ends"][0] and got["ends"][1] < fore + 0.2


@needs_node
def test_nothing_under_her_forecastle_stands_up_through_it(tmp_path):
    """Her after bitts stand under it, where the frigate's stand before hers: their knees began
    abaft them, and rose 0.4 m through the deck over."""
    over = _node(
        tmp_path,
        _guns(_sails_set(RAZEE, True), "run_out"),
        """
  const I = require(d.inside), o = I.opened(d.graph, P.buildSkeleton(d.graph, d.snap));
  const F = o.spaces.filter(s => s.id === 'forecastle')[0], S = F.shape;
  return [...new Set(F.made().faces.filter(f => f.pts.some(p => p[2] > S.head(p[0]) + 0.06))
    .map(f => f.what))];
""",
    )
    assert over == []


@needs_node
def test_no_rope_of_her_guns_comes_out_through_her_side(tmp_path):
    """The breeching's bight of her aftmost guns did, a light dash on her wale under the port, where
    her quarter draws in below it (seen by the ships session, 2 January 2027; in every picture)."""
    out = _node(
        tmp_path,
        _guns(_sails_set(RAZEE, True), "secured"),
        """
  const s = P.buildSkeleton(d.graph, d.snap), side = P.drawnSideAt(d.graph.hull), out = [];
  let ropes = 0;
  s.figures.filter(f => f.ropes).forEach(f => f.ropes().forEach(r => { ropes++;
    // all of it but its last run, over the gun
    const p = r.of === 'breeching' ? r.pts.slice(0, -1) : r.pts;
    if (p.some(q => side(q[0], q[2]) - Math.abs(q[1]) < 0.015)) out.push([f.id, r.of]); }));
  return {ropes, out};
""",
    )
    assert out["ropes"] > 100 and out["out"] == []
