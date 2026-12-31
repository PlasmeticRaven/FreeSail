"""Package 111: the chart's audit (`tools/audit_chart.py`) and its ratchet.

The audit reads the chart as the game reads it and reports, by region, water nobody owns,
the seams, the tide, the weather, the streams, the ports, the marks and the scenarios; the
known list (`tools/audit_chart_known.yaml`; before the chart session's tracks step
`data/charts/audit-known.yaml`) holds every finding of its first run, owned.
The fast tier runs the audit on its sampled grid and fails on any finding the list lacks;
the slow tier runs the full sweep and fails as well on a listed finding no longer found and
on a count above its ceiling, so that a mend takes its entry out and a new block comes in
clean or says what it adds. The checks are proved by planting: a port's mooring on the
land, a headland in the sea, a bound drawn short, a climatology with a box missing, a
scenario started ashore, a block's gauge taken away, a river's mouth raised, each found by its
check.
Truths 7-560 to 7-566 are in test_known_truths.py.
"""

from __future__ import annotations

import copy
import importlib.util
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def _tool():
    spec = importlib.util.spec_from_file_location("audit_chart", ROOT / "tools" / "audit_chart.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("audit_chart", mod)
    spec.loader.exec_module(mod)
    return mod


A = _tool()
OWNER = re.compile(r"^(package \d+[a-z]?|the lead's list)$")


@pytest.fixture(scope="module")
def sampled():
    return A.run(A.SAMPLED_STEP_DEG)


@pytest.fixture(scope="module")
def chart():
    return A.load_chart(A.CHART_NAME)


def test_the_known_list_holds_each_finding_owned():
    """Every entry its key, its place, its reason in a line and whose it is; no key twice;
    every key of one of the checks, and none of a tile's damage; the ceiling a count."""
    doc = yaml.safe_load(A.KNOWN_PATH.read_text(encoding="utf-8"))
    entries = doc["known"]
    assert entries
    keys = [e["key"] for e in entries]
    assert len(keys) == len(set(keys))
    for e in entries:
        assert set(e) >= {"key", "place", "reason", "owner"}, e
        assert e["key"][0] in A.LETTERS and e["key"][1] == "-", e["key"]
        # a tile that is not its record is mended or built again, and never known
        assert e["key"][0] != "i", e["key"]
        assert str(e["place"]).strip(), e["key"]
        reason = str(e["reason"])
        assert reason.strip() and "\n" not in reason, e["key"]
        assert OWNER.match(str(e["owner"])), e["key"]
        if "most" in e:
            assert isinstance(e["most"], int) and e["most"] >= 1, e["key"]


def test_the_sampled_audit_finds_nothing_the_known_list_lacks(sampled):
    """The ratchet, fast: every finding of the sampled grid is in the known list. A new
    finding fails here with its words; own it in the list or mend it."""
    known = A.load_known()
    new = A.unlisted(sampled, known)
    assert not new, "findings the known list lacks:\n" + "\n".join(f.line() for f in new)
    for letter in A.LETTERS:
        assert letter in sampled.seconds, letter  # every check ran


def test_the_sampled_grid_is_within_the_full_sweeps():
    """The sampled grid's points are points of the full sweep's (a quarter of a degree is
    five twentieths, centred alike), so that a finding of the fast tier's is one the full
    sweep finds too and the known list, written from the full sweep, holds it."""
    box = (36.29334, 40.56, 4.5, 8.0)
    full = {(round(a, 6), round(b, 6)) for a, b in A.grid_points(box, A.FULL_STEP_DEG)}
    some = {(round(a, 6), round(b, 6)) for a, b in A.grid_points(box, A.SAMPLED_STEP_DEG)}
    assert some and some <= full


def test_the_full_sweep_is_the_known_list_exactly():
    """The ratchet, slow: the full sweep's findings are the known list's, no more and no
    fewer, each within its ceiling: a finding mended takes its entry out."""
    audit = A.run(A.FULL_STEP_DEG)
    known = A.load_known()
    new = A.unlisted(audit, known)
    assert not new, "findings the known list lacks:\n" + "\n".join(f.line() for f in new)
    gone = sorted(set(known) - audit.keys())
    assert not gone, f"listed findings the full sweep no longer finds (take them out): {gone}"
    over = A.over_ceiling(audit, known)
    assert not over, "counts above their ceiling:\n" + "\n".join(
        f"{f.key}: {f.count} > {known[f.key]['most']}" for f in over
    )


# ---------------------------------------------------------------------------
# Each check proved by planting
# ---------------------------------------------------------------------------


def _port_file(tmp_path: Path, pid: str, edit) -> Path:
    doc = yaml.safe_load((ROOT / "data" / "ports" / f"{pid}.yaml").read_text(encoding="utf-8"))
    edit(doc)
    folder = tmp_path / "ports"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{pid}.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return folder


def test_a_mooring_on_the_land_an_unknown_nation_and_overlapping_rows_are_found(tmp_path, chart):
    """(f) Bona's mooring moved onto the town's hill, its nation one the table has not, and
    Barcelona's dated rows made to overlap: each found; the port as it is, nothing of these."""

    def bona(doc):
        doc["mooring"] = {"name": "the hill", "lat_deg": 36.885, "lon_deg": 7.735}
        doc["nation"] = "atlantis"

    folder = _port_file(tmp_path, "bona", bona)

    def barcelona(doc):
        doc["nation"][1]["since"] = "1808-02-01"

    _port_file(tmp_path, "barcelona", barcelona)
    audit = A.Audit()
    A.check_ports(audit, chart, A.Water(chart), folder)
    keys = audit.keys()
    assert "f-dry:bona:mooring" in keys
    assert "f-nation:bona:atlantis" in keys
    assert "f-dated:barcelona" in keys
    plain = A.Audit()
    A.check_ports(plain, chart, A.Water(chart), _port_file(tmp_path / "x", "bona", lambda d: None))
    assert not {k for k in plain.keys() if k.startswith(("f-dry", "f-nation", "f-dated"))}


def test_a_track_over_shallow_water_the_guard_passes_is_found(tmp_path, chart):
    """(f) The guard judges land, not depth: Plymouth's way in led over the shoal ground of
    the Sound's east side (0.9 m at the grid's datum, the leg clear of the land) is a finding
    of its least depth; Plymouth's tracks as they are, nothing (package 111's step 2b, the
    lead's ruling of 2026-11-13)."""

    def plymouth(doc):
        doc["tracks"]["from_sea"] = [
            "50 11 N 4 18 W",
            "50 18.3 N 4 08.0 W",
            "50 19.08 N 4 07.32 W",
            "cawsand-bay",
        ]

    audit = A.Audit()
    A.check_ports(audit, chart, A.Water(chart), _port_file(tmp_path, "plymouth", plymouth))
    keys = audit.keys()
    assert "f-shallow:plymouth" in keys and "f-in:plymouth" not in keys
    found = next(f for f in audit.findings if f.key == "f-shallow:plymouth")
    assert "the least 0.9 m" in found.words
    plain = A.Audit()
    A.check_ports(
        plain, chart, A.Water(chart), _port_file(tmp_path / "x", "plymouth", lambda d: None)
    )
    assert "f-shallow:plymouth" not in plain.keys()


def test_a_shoal_narrower_than_the_old_step_is_found(tmp_path, chart, monkeypatch):
    """(f) The depth along a track is the true least of the grid's surface along each leg:
    on Setúbal's way in, the leg from 38 26.02 N 9 04.46 W to 38 25.97 N 9 03.72 W crosses
    a shoal near 38 26.0 N 9 04.1 W that a sample every 20 m stepped over (it read 2.3 m),
    found by the chart session's own sampler (package 111, step 2b, the lead's ruling of
    2026-11-14). The audit reads its least, 1.13 m (old: 1.2 m, a reading every 2 m; the
    words "the least 1.2 m" are now "the least 1.1 m"); a reader stepping every 20 m in its
    place reads the same leg over 2 m, so the test fails at the old step."""
    from freesail.world.geo import bearing_and_distance, destination, parse_position

    a = parse_position("38 26.02 N 9 04.46 W")
    b = parse_position("38 25.97 N 9 03.72 W")
    ((least, where, _),) = A._least_depth(chart, a, [("to", b, "the leg")])
    assert 1.10 < least < 1.16, least
    assert 38.43 < where.lat_deg < 38.44 and -9.075 < where.lon_deg < -9.06
    audit = A.Audit()
    A.check_ports(audit, chart, A.Water(chart), _port_file(tmp_path, "setubal", lambda d: None))
    found = next(f for f in audit.findings if f.key == "f-shallow:setubal")
    assert "the least 1.1 m" in found.words, found.words

    # the old reader in the true least's place: the leg cut into its whole number of 20 m
    # steps, the ends among them (package 111's first hash)
    def stepped(self, p, q):
        bearing, dist = bearing_and_distance(p, q)
        n = max(1, int(dist / 20.0))
        reads = [(self.depth_at(destination(p, bearing, dist * k / n)), k) for k in range(n + 1)]
        d, k = min((d, k) for d, k in reads if d is not None)
        return d, destination(p, bearing, dist * k / n)

    monkeypatch.setattr(type(chart), "least_depth_along", stepped)
    ((coarse, _, _),) = A._least_depth(chart, a, [("to", b, "the leg")])
    assert coarse > 2.0, coarse


def test_a_headland_in_the_sea_and_a_rock_inland_are_found(chart):
    """(g) A headland planted in the open Sardinian sea and a rock planted on Sardinia's
    hills are found; a light-vessel afloat and a lighthouse on its rock are not."""
    from freesail.world.chart import Feature

    features = {
        "x-cape": Feature("x-cape", "headland", "Cape Nowhere", 39.0, 6.0),
        "x-rock": Feature("x-rock", "rock", "the Hill Rock", 40.0, 9.0),
        "x-lv": Feature("x-lv", "light", "the Nowhere light-vessel", 39.0, 6.1, lit={"from": 1800}),
        "seven-stones-lightvessel": chart.features["seven-stones-lightvessel"],
        "wolf-rock-light": chart.features["wolf-rock-light"],
        "wolf-rock": chart.features["wolf-rock"],
    }
    fake = SimpleNamespace(
        features=features,
        region_of={k: "test" for k in features},
        region_specs={},
        levels=chart.levels,
        elevation_at=chart.elevation_at,
    )
    audit = A.Audit()
    A.check_marks(audit, fake, A.Water(fake))
    assert audit.keys() == {"g-afloat:x-cape", "g-ashore:x-rock"}


def test_a_bound_drawn_short_leaves_water_nobody_owns(chart):
    """(a) The Sardinian sea's north bound drawn down to 40.3 N leaves the water of its
    tiles' top row nobody's; as it is, the region owns its own tiles' water to 40.56 N."""
    manifest = copy.deepcopy(A.load_manifest())
    regions = manifest["regions"]
    manifest["regions"] = {"sardinian-sea": regions["sardinian-sea"]}
    as_built = A.Audit()
    A.check_unowned(as_built, manifest)
    manifest["regions"]["sardinian-sea"]["bounds"]["north"] = 40.3
    short = A.Audit()
    A.check_unowned(short, manifest)
    before = {f.key: f.count for f in as_built.findings}
    after = {f.key: f.count for f in short.findings}
    assert after["a-unowned:sardinian-sea:north"] > before.get("a-unowned:sardinian-sea:north", 0)
    assert after["a-unowned:sardinian-sea:north"] > 10_000


def test_two_regions_claiming_the_same_water_are_found(chart):
    """(a) The bounds two regions both claim: the Ligurian sea's and the Tyrrhenian's."""
    audit = A.Audit()
    A.check_overlaps(audit, A.load_manifest(), A.Water(chart), 0.25)
    assert audit.keys() == {"a-overlap:ligurian-sea+tyrrhenian"}


def test_water_in_no_box_of_the_weather_is_found(chart):
    """(d) With the Catalan coast's box taken out of the climatology, its water lies in no
    box and takes the nearest; as the file is, it lies in its own."""
    clim = A.load_climatology()
    fake_chart = SimpleNamespace(regions=["catalan-coast"], region_bounds=chart.region_bounds)
    plain = A.Audit()
    A.check_weather(plain, fake_chart, clim, A.Water(chart), 0.25)
    assert not plain.findings
    less = SimpleNamespace(
        boxes={k: v for k, v in clim.boxes.items() if k != "catalan-coast"},
        box_at=None,
    )
    less.box_at = lambda lat, lon: type(clim).box_at(less, lat, lon)
    audit = A.Audit()
    A.check_weather(audit, fake_chart, less, A.Water(chart), 0.25)
    assert "d-no-box:catalan-coast" in audit.keys()


def test_a_block_without_its_gauge_reads_another_seas_tide(chart):
    """(c) With Barcelona's gauge taken out, the Catalan coast is no block of the tide's and
    its water the eleven's alone: beyond the reach, another sea's, a level not its sea's."""
    from freesail.world import tide as T

    c = yaml.safe_load(T.CONSTITUENTS_PATH.read_text(encoding="utf-8"))
    s = yaml.safe_load(T.STREAMS_PATH.read_text(encoding="utf-8"))
    fake_chart = SimpleNamespace(regions=["catalan-coast"], region_bounds=chart.region_bounds)
    plain = A.Audit()
    A.check_tide(plain, fake_chart, T.Tide(c, s), A.Water(chart), 0.25)
    assert not plain.findings
    c["gauges"] = [g for g in c["gauges"] if g["id"] != "barcelona"]
    audit = A.Audit()
    A.check_tide(audit, fake_chart, T.Tide(c, s), A.Water(chart), 0.25)
    assert {
        "c-far:catalan-coast",
        "c-other-sea:catalan-coast",
        "c-level:catalan-coast",
    } <= audit.keys()


def test_a_stream_area_on_the_land_is_found(chart):
    """(e) A stream area drawn over Castile holds no water."""
    from freesail.world import tide as T

    c = yaml.safe_load(T.CONSTITUENTS_PATH.read_text(encoding="utf-8"))
    s = yaml.safe_load(T.STREAMS_PATH.read_text(encoding="utf-8"))
    s["areas"].insert(
        0,
        {
            "id": "castile",
            "name": "the plain of Castile",
            "chart": "biscay-south",
            "polygon": [[42.2, -4.5], [42.2, -4.0], [42.6, -4.0], [42.6, -4.5]],
            "axis_deg": 0,
            "spring_kn": 1,
            "neap_kn": 0.5,
            "phase_h": 0,
        },
    )
    fake_chart = SimpleNamespace(regions=[], region_bounds={})
    audit = A.Audit()
    A.check_streams(audit, fake_chart, T.Tide(c, s), T.load_directions(), A.Water(chart), 0.25)
    assert [f.key for f in audit.findings] == ["e-area-land:castile"]


def test_a_scenario_started_ashore_and_a_port_with_no_file_are_found(tmp_path):
    """(h) A scenario started on Minorca's hills and naming a port with no file."""
    raw = yaml.safe_load((ROOT / "data" / "scenarios" / "bona.yaml").read_text(encoding="utf-8"))
    raw["position"] = {"lat_deg": 39.95, "lon_deg": 4.05}
    raw["ports"] = list(raw["ports"]) + ["atlantis"]
    folder = tmp_path / "scenarios"
    folder.mkdir()
    (folder / "ashore.yaml").write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    audit = A.Audit()
    A.check_scenarios(audit, folder)
    assert audit.keys() == {"h-dry:ashore", "h-port:ashore:atlantis"}


def test_the_report_is_by_region_and_marks_what_the_list_lacks(sampled):
    known = A.load_known()
    text = A.report(sampled, known)
    assert "== tyrrhenian" in text and "== seconds:" in text
    assert "\n! " not in text  # nothing unlisted


def test_a_region_with_no_sea_named_is_a_finding_and_not_the_mediterraneans(chart):
    """(c) A block whose sea the audit's table does not name is said so (`c-no-sea`) and its
    tide not judged, never held to the Mediterranean's ceiling by default (the lead's word,
    package 111): a box over the Canaries' water under a name the table does not hold, as a
    block building there would bring (the Canaries' own name the table's since package 106a)."""
    from freesail.world import tide as T

    assert "unnamed-block" not in A.SEAS
    fake_chart = SimpleNamespace(
        regions=["unnamed-block"], region_bounds={"unnamed-block": (28.0, 28.5, -16.5, -16.0)}
    )
    audit = A.Audit()
    A.check_tide(audit, fake_chart, T.load_tide(), A.Water(chart), 0.25)
    assert [f.key for f in audit.findings] == ["c-no-sea:unnamed-block"]
    named = set(A.SEAS)
    manifest = A.load_manifest()
    assert set(manifest["regions"]) | set(manifest.get("tide_regions") or {}) <= named


def test_the_known_list_lies_beside_the_tool_and_outside_the_games_data():
    """Package 111's ruling 4 (the chart session's tracks step): the known list is the
    tool's and the game never reads it, so it lies beside the tool and not under `data/`,
    whose every file the build's fingerprint hashes (`core/world.fingerprint_of`): an edit
    of the list leaves the build as it is (old: `data/charts/audit-known.yaml`)."""
    data = ROOT / "data"
    assert A.KNOWN_PATH.parent == ROOT / "tools" and data not in A.KNOWN_PATH.parents
    assert A.KNOWN_PATH.is_file() and not (data / "charts" / "audit-known.yaml").exists()
    assert A.load_known()


def test_an_unreadable_track_mark_is_an_error_at_the_load_and_a_finding(tmp_path, chart):
    """The chart session's tracks step (the lead's ruling of 2026-11-14): a track mark that is
    neither a feature nor a position in the dialect's one form was skipped by the planner
    without a word, so Augusta's, Marsaxlokk's and Syracuse's files described legs no ship
    sailed (ten marks in degrees, minutes and seconds). It is now an error at the load, in
    words naming the file and the mark, and in the audit a finding of its own (`f-mark`)."""
    from freesail.world.ports import UnreadableMark, load_port

    def dms(doc):
        doc["tracks"]["to_sea"] = ["37 11 42 N 15 12 36 E", "37 10 12 N 15 15 36 E"]

    path = _port_file(tmp_path, "augusta", dms)
    with pytest.raises(UnreadableMark, match="'37 11 42 N 15 12 36 E'"):
        load_port(next(path.glob("augusta.yaml")), chart)
    audit = A.Audit()
    A.check_ports(audit, chart, A.Water(chart), path)
    assert "f-mark:augusta" in audit.keys() and "f-load:augusta" not in audit.keys()
    plain = A.Audit()
    A.check_ports(
        plain, chart, A.Water(chart), _port_file(tmp_path / "x", "augusta", lambda d: None)
    )
    assert "f-mark:augusta" not in plain.keys()


def test_no_ports_way_in_goes_on_past_its_anchor(chart):
    """The chart session's tracks step (the lead's ruling of 2026-11-14): a port's way in
    from the sea as the business plans it (`ships.approach_plan`) ends at its first anchor,
    by the same function the far body's course does (`ships.to_first_anchor`), so the plan
    the audit reads is the plan as sailed. Old: a track from the sea that reached the
    anchorage went on to the road and the inner track after it, a leg no ship sails (nine
    ports: Favignana, Le Havre, Portsmouth, San Fiorenzo, St Helier, St Malo, Torbay,
    Trapani, Weymouth)."""
    from types import SimpleNamespace

    from freesail.world.ports import load_port, port_files
    from freesail.world.ships import approach_plan

    world = SimpleNamespace(chart=chart, dealings=None)
    past = []
    for pid, path in sorted(port_files().items()):
        plan = approach_plan(world, load_port(path, chart))
        kinds = [leg[0] for leg in plan]
        if "anchor" in kinds and kinds.index("anchor") != len(kinds) - 1:
            past.append(pid)
    assert past == []


def test_truth_7_1009_the_audit_reads_every_tile_whole_against_the_manifest(tmp_path):
    """Package 147, step 4 (the lead's ruling of 2026-12-18, 23:07): check (i) reads every
    tile of the land's heights the manifest lists, whole, at a gate: the chart's own tiles
    are as recorded (no (i) finding), and a copy with one tile's byte flipped at its own
    size (which the chart's load lets by: 7-1008), one cut short and one taken away is
    found, each named. And since step 2b-ii every depth tile with them, the regions', the
    corridors' and the world's: the load checks nothing of theirs, and two harbours' records
    of a tile they share had each its own size, one of them not the disk's."""
    import copy
    import shutil

    from freesail.world.chart import CHARTS_DIR, load_manifest

    manifest = load_manifest()
    clean = A.Audit()
    A.check_tiles(clean, manifest)
    assert not clean.findings, [f.line() for f in clean.findings]
    listed = [line for line in clean.info if line.startswith("(i) ")]
    for name in (*manifest["regions"], *manifest["corridors"], "the world"):
        assert any(f"(i) {name}: " in line and "depth tiles" in line for line in listed), name
    assert any(line.startswith("(i) channel-west: ") and "heights" in line for line in listed)
    root = tmp_path / "charts"
    shutil.copytree(CHARTS_DIR / "heights", root / "heights")
    m = copy.deepcopy(manifest)
    tiles = m["regions"]["channel-west"]["heights"]["tiles"]
    key = sorted(tiles)[0]
    first, second, third = tiles[key][:3]
    path = root / "heights" / key / f"{first['name']}.npz"
    data = bytearray(path.read_bytes())
    data[len(data) // 2] ^= 0xFF
    path.write_bytes(bytes(data))
    cut = root / "heights" / key / f"{second['name']}.npz"
    cut.write_bytes(cut.read_bytes()[:100])
    (root / "heights" / key / f"{third['name']}.npz").unlink()
    # one depth tile of each kind beside them, one value changed at its own size
    m["regions"] = {"channel-west": {**m["regions"]["channel-west"]}}
    m["corridors"] = dict(list(m["corridors"].items())[:1])
    kinds = {}
    for name, spec, folder in (
        ("channel-west", m["regions"]["channel-west"], "tiles/3"),
        *((n, s, s.get("folder") or "tiles/1") for n, s in m["corridors"].items()),
        ("the world", m["world"], "tiles/0"),
    ):
        rows = spec["tiles"]["3"][:1] if name == "channel-west" else spec["tiles"][:1]
        spec["tiles"] = {"3": rows} if name == "channel-west" else rows
        whole = (CHARTS_DIR / folder / f"{rows[0]['name']}.npz").read_bytes()
        (root / folder).mkdir(parents=True, exist_ok=True)
        spoilt = bytes([*whole[: len(whole) // 2], whole[len(whole) // 2] ^ 0xFF])
        spoilt += whole[len(spoilt) :]
        (root / folder / f"{rows[0]['name']}.npz").write_bytes(spoilt)
        kinds[f"i-tiles:{name}"] = rows[0]["name"]
    found = A.Audit()
    A.check_tiles(found, m, root)
    by_key = {f.key: f for f in found.findings}
    assert set(by_key) == {"i-heights:channel-west", *kinds}
    for k, name in kinds.items():
        assert by_key[k].count == 1 and f"/{name} not its SHA-256" in by_key[k].worst[0], k
    f = by_key["i-heights:channel-west"]
    assert f.count == 3
    assert f"{key}/{first['name']} not its SHA-256" in f.worst
    assert f"{key}/{second['name']} 100 bytes, not {second['bytes']}" in f.worst
    assert f"{key}/{third['name']} not on the disk" in f.worst


# -- (k) the berths joined, and St Malo's track (package 147, carried fault 184) ----------------


def test_truth_7_1085_st_malo_is_entered_and_left_by_the_grande_porte(chart):
    """St Malo's track ran over Cézembre, on ground that dries 8.7 m, and the game's guard let no
    ship in or out: every trader the business drew for her was refused. She goes by the Grande
    Porte now (Faden 1793, p. 40, "from the west or Cape Fréhel", the beacon of the Jardin to
    larboard; White 1835, p. 85, one of the two channels navigable at low water): clear of the
    land both ways, the least on it between four and seven metres at the datum, the Jardin and
    Cézembre left on her larboard hand coming in, and her first mark from the sea beyond the
    captains' offing, where a passage can be shaped for it."""
    from freesail.world.brains import _plan_of_legs
    from freesail.world.captains import OFFING_NM, Planner
    from freesail.world.ports import load_port, port_files
    from freesail.world.ships import approach_plan, land_crossing

    world = SimpleNamespace(chart=chart, dealings=None)
    port = load_port(port_files()["st-malo"], chart)
    way_in = approach_plan(world, port)
    sea = way_in[0][1]
    out = _plan_of_legs(Planner(world)._port_track(port, "to_sea"))
    assert land_crossing(world, sea, way_in[1:]) == ""
    assert land_crossing(world, port.anchorage.position, out) == ""
    legs = A._least_depth(chart, sea, way_in[1:]) + A._least_depth(
        chart, port.anchorage.position, out
    )
    assert 4.0 <= min(d for d, _, _ in legs) <= 7.0
    assert chart.nearest_shore(sea).distance_m > OFFING_NM * 1852.0
    for name in ("le-grand-jardin", "cezembre"):
        mark = chart.feature(name).position
        near = min(
            (
                (A.bearing_and_distance(p, mark), course)
                for p, course in _along([sea] + [leg[1] for leg in way_in[1:] if leg[0] == "to"])
            ),
            key=lambda x: x[0][1],
        )
        (bearing, off), course = near
        assert off > 370.0, (name, round(off))  # two cables
        assert 0.0 < (course - bearing) % 360.0 < 180.0, name  # to larboard, coming in


def test_truth_7_1105_a_port_no_ship_can_be_made_bound_for_is_found(tmp_path, chart):
    """(f) The first mend of St Malo's track laid the whole channel in `from_sea` and never named
    her outer road, the bay of La Fresnaye. Her way in, cut at her anchor, was clear; the planner
    laid the bay after it, nine miles west over the land, and the guard at a ship's making reads
    the whole plan: none could be made bound for her, and no check said so. The track so is found;
    the bay named and the channel inside it, as the file has it, is not."""

    def whole_channel_from_sea(doc):
        tracks = doc["tracks"]
        tracks["from_sea"] = ["48 44.50 N 2 11.00 W", *tracks["in"], "st-malo-road"]
        tracks["in"] = ["st-malo-road"]
        doc.pop("track_notes")

    water = A.Water(chart)
    for edit, keys in ((whole_channel_from_sea, {"f-made:st-malo"}), (lambda doc: None, set())):
        audit = A.Audit()
        A.check_ports(audit, chart, water, _port_file(tmp_path, "st-malo", edit))
        reach = {
            f.key for f in audit.findings if f.key.split(":")[0] in ("f-in", "f-out", "f-made")
        }
        assert reach == keys


def _along(marks, step_m: float = 50.0):
    """Every `step_m` along a plan: the place, and her course there."""
    for a, b in zip(marks, marks[1:], strict=False):
        course, run = A.bearing_and_distance(a, b)
        for k in range(int(run // step_m) + 1):
            yield A.destination(a, course, k * step_m), course


class _Raised:
    """A chart with its ground raised within a box, as a rebuild raises it."""

    def __init__(self, chart, box, by_m):
        self._chart, self._box, self._by = chart, box, by_m

    def __getattr__(self, name):
        return getattr(self._chart, name)

    def _by_here(self, p):
        s, n, w, e = self._box
        return self._by if s <= p.lat_deg <= n and w <= p.lon_deg <= e else 0.0

    def elevation_at(self, p):
        e = self._chart.elevation_at(p)
        return None if e is None else e + self._by_here(p)

    def least_depth_along(self, a, b):
        """The chart's own reading, piece by piece of ten metres, each less the raise there."""
        course, run = A.bearing_and_distance(a, b)
        n = max(1, int(run // 10.0))
        at = [A.destination(a, course, run * k / n) for k in range(n)] + [b]
        got = [(self._chart.least_depth_along(p, q), p) for p, q in zip(at, at[1:], strict=False)]
        read = [(g[0] - self._by_here(p), g[1]) for g, p in got if g is not None]
        return min(read, key=lambda r: r[0]) if read else None


def test_truth_7_1086_a_berth_shut_in_by_its_rivers_mouth_is_found(tmp_path, chart):
    """(k) The Penfeld's mouth raised by three metres, as this package's step 4 raised it: Brest's
    mooring is as deep as ever and no other check of the ports says a word; the ship that lies
    there cannot leave, and this one does. The river as it is, nothing."""
    folder = _port_file(tmp_path, "brest", lambda d: None)
    tide = A.T.load_tide()
    shut, whole = A.Audit(), A.Audit()
    raised = _Raised(chart, (48.3800, 48.3835, -4.5000, -4.4940), 6.0)
    A.check_berths(shut, raised, tide, folder)
    A.check_berths(whole, chart, tide, folder)
    assert [f.key for f in shut.findings] == ["k-shut:brest:mooring"]
    assert whole.findings == []


def test_truth_7_1106_a_listed_berth_whose_way_shoals_further_is_found_again(tmp_path, chart):
    """(k) The Alfaques are listed for a mouth of 5.5 m, a tenth of a metre too little. With the
    ground of it raised by thirty the key and the count are the same; the entry's depth is not, and
    the listing answers for it no longer. The mouth as it is, and a listing with no depth said."""
    folder, tide = _port_file(tmp_path, "alfaques", lambda d: None), A.T.load_tide()
    key, known = "k-shut:alfaques:anchorage", A.load_known()
    walled, whole = A.Audit(), A.Audit()
    A.check_berths(walled, _Raised(chart, (40.55, 40.65, 0.60, 0.80), 30.0), tide, folder)
    A.check_berths(whole, chart, tide, folder)
    assert [f.key for f in walled.findings] == [f.key for f in whole.findings] == [key]
    assert [f.key for f in A.over_ceiling(walled, known)] == [key]
    assert A.over_ceiling(whole, known) == []
    entry = {k: v for k, v in known[key].items() if k != "least_m"}
    assert [f.key for f in A.over_ceiling(whole, {key: entry})] == [key]


def test_truth_7_1106b_a_mooring_is_asked_for_no_more_than_its_file_lets_in(tmp_path, chart):
    """(k) Barcelona's way in holds 2.1 m, and a ship of her file's twelve feet is shut in. Let the
    file say six feet, and the ship that lies there comes and goes: no finding, though the berth
    itself would float a deeper."""
    tide = A.T.load_tide()
    for feet, keys in ((6, []), (12, ["k-shut:barcelona:mooring"])):
        audit = A.Audit()
        A.check_berths(
            audit,
            chart,
            tide,
            _port_file(
                tmp_path, "barcelona", lambda d, ft=feet: d["mooring"].update(deep_draught_ft=ft)
            ),
        )
        assert [f.key for f in audit.findings] == keys, feet


def test_truth_7_1086b_a_berth_whose_way_out_goes_round_is_no_finding(tmp_path, chart, monkeypatch):
    """(k) Santander's way to her outer road, sought by the water alone (her own track taken from
    the file), goes round outside the first box it is sought in: the box is widened before a berth
    is said to be shut in, and without that she is a finding."""
    folder = _port_file(tmp_path, "santander", lambda d: d.pop("tracks"))
    tide = A.T.load_tide()
    wide, narrow = A.Audit(), A.Audit()
    A.check_berths(wide, chart, tide, folder)
    assert wide.findings == []
    assert wide.info == ["(k) 1 berths tried for the ship that lies there"]
    monkeypatch.setattr(A, "BERTH_PAD_MOST_DEG", A.BERTH_PAD_LEAST_DEG)
    A.check_berths(narrow, chart, tide, folder)
    assert [f.key for f in narrow.findings] == ["k-shut:santander:anchorage"]
