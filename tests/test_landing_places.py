"""Where a boat lands at each port: `landing:` in its file (carried fault 585; truth 7-1204).

`shore:` is the town's mark, and at most ports it stands on dry land: a boat steered for it took the
ground short of it. A landing is at the water's edge, and a boat comes to it from the anchorage."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.chart import load_chart
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.ports import load_port, port_files
from freesail.world.tide import load_tide
from tests.test_ports import at_anchor_in
from tools.landing_places import ASHORE_M, DRAWS_M, FLATS_M, STEP_M, high_water_m, written

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def ports():
    chart = load_chart("atlantic-east")
    return chart, {pid: load_port(path, chart) for pid, path in sorted(port_files().items())}


def test_truth_7_1204_every_port_has_a_landing_a_boat_can_reach(ports):
    """From the anchorage by the file's own turnings, each leg straight: water a launch floats in at
    the datum all along it, by the chart's own reader, and over every charted danger within forty
    metres of it; and dry ground at the highest tide within a cable of the place, or as far out as
    its file says the sand dries."""
    chart, all_of_them = ports
    tide, foul = load_tide(), []
    assert len(all_of_them) >= 127
    for pid, port in all_of_them.items():
        if port.landing is None:
            foul.append((pid, "no landing"))
            continue
        way = [port.anchorage.position, *port.landing.by, port.landing.position]
        for a, b in zip(way, way[1:], strict=False):
            if bearing_and_distance(a, b)[1] > 1.0 and chart.least_depth_along(a, b)[0] < DRAWS_M:
                foul.append((pid, "the ground", a, b))
            for f, off, _ in chart.line_passes(a, b, 40.0):
                head = f.head_above_datum_m()
                if head is not None and -head < DRAWS_M and off < 40.0:
                    foul.append((pid, f.id, round(off)))
        place, level = port.landing.position, high_water_m(tide, port.shore.position)
        out = FLATS_M if "the sand dries" in port.landing.words else ASHORE_M + 3.0 * STEP_M
        rings = [20.0 * k for k in range(1, int(out / 20.0) + 1)]
        dry = any(
            (d := chart.depth_at(destination(place, 10.0 * k, r))) is not None and d < -level
            for r in rings
            for k in range(36)
        )
        if not dry:
            foul.append((pid, "no dry ground", port.landing.words))
    assert not foul, foul


def test_a_landing_of_a_port_is_nearer_her_water_than_the_towns_mark(ports):
    """Genoa's, Arrecife's, Djidjelli's, Oristano's and Palma's, which the boats' builder named:
    each afloat, where the town's mark is dry or the land lies between."""
    chart, all_of_them = ports
    for pid in ("genoa", "arrecife", "djidjelli", "oristano", "palma"):
        landing = all_of_them[pid].landing
        assert chart.depth_at(landing.position) >= DRAWS_M, pid
        assert landing.words.startswith("the nearest the boat comes to the town's mark"), pid


def test_a_ports_file_is_written_once_and_its_landing_read(tmp_path, ports):
    """Written after `shore:` and in the place of an old one, the rest of the file as it was; a port
    with none has None; one badly given is refused by its name."""
    text = (ROOT / "data" / "ports" / "falmouth.yaml").read_text(encoding="utf-8")
    block = 'landing:\n  lat_deg: 50.1\n  lon_deg: -5.0\n  by: [[50.2, -5.1]]\n  words: "here"\n'
    once = written(text, block)
    assert written(once, block) == once and once.count("\nlanding:") == 1
    kept = [x for x in once.replace(block, "").splitlines() if x]
    assert kept == [x for x in written(text, "").splitlines() if x]
    path = tmp_path / "falmouth.yaml"
    path.write_text(once, encoding="utf-8")
    landing = load_port(path, ports[0]).landing
    assert landing.position == Position(50.1, -5.0) and landing.words == "here"
    assert landing.by == (Position(50.2, -5.1),)
    doc = yaml.safe_load(once)
    del doc["landing"]
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    assert load_port(path, ports[0]).landing is None
    path.write_text(yaml.safe_dump({**doc, "landing": {"lat_deg": 50.1}}), encoding="utf-8")
    with pytest.raises(ValueError, match="'landing' is a place"):
        load_port(path, ports[0])


def test_a_game_saved_in_port_opens_with_its_landings_and_goes_on_the_same(tmp_path):
    """A port is in every checkpoint of a game that has one, and its landing with it: the class is
    admitted (`core/checkpoint_names.py`). By the checkpoint and by the journal, the one game."""
    w = at_anchor_in({"lat_deg": 50.1620, "lon_deg": -5.0370}, heading=0.0, wind=0.0)
    path = tmp_path / "falmouth.json"
    replay.save_to_file(w, path)
    opened, how = replay.load(path, ship_factory)
    assert how == "checkpoint"
    replayed = replay.replay(replay.load_file(path), ship_factory)
    w.run(600)
    for other in (opened, replayed):
        landing = other.ports.ports["falmouth"].landing
        assert landing == w.ports.ports["falmouth"].landing and landing is not None
        other.run(600)
        assert other.log.digest() == w.log.digest()


def test_a_checkpoint_from_before_ports_had_landings_opens_with_none():
    """The kept saves were written by older builds, whose ports had no such field: it is the class's
    own, None, and the game sails on."""
    had = 0
    for path in sorted((ROOT / "tests" / "fixtures" / "saves").glob("*.checkpoint")):
        _, world = replay.read_checkpoint(path)
        ports = getattr(getattr(world, "ports", None), "ports", None) or {}
        assert all(port.landing is None for port in ports.values()), path.name
        assert all("landing" not in vars(port) for port in ports.values()), path.name
        if ports and not had:
            world.run(60)
        had += bool(ports)
    assert had >= 3
