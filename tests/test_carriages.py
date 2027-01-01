"""The colour of a set of guns' carriages (the owner's V-g80, 1 January 2027): a set a navy supplied
is red-carriaged, every other has plain wood. It is the set's own word, `carriages` of a fit in her
file, written by the generator from `NAVY_SUPPLIED`; it goes with the guns whoever holds the ship,
it is drawn and read by nothing else, and a stranger's is not told before her colours are made out.
"""

from __future__ import annotations

import copy
import importlib.util
import pickle
import sys
from pathlib import Path

import pytest
import yaml
from test_view_action import _state
from test_view_geometry import needs_node, run_js

from freesail.api import queries, viewer_guns, viewer_ships
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.gained import give_what_is_missing
from freesail.ship.loader import load_ship, load_spec, spec_from_dict
from freesail.ship.schema import CARRIAGES, ShipFileError
from tests.test_ships_in_sight import _with_a_cutter

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted((ROOT / "data" / "ships").glob("*.yaml"))
FRIGATE = "data/ships/frigate-36.yaml"
# a real save of the razee, written long before a set said anything of its carriages
OLD_RAZEE = ROOT / "tests/fixtures/saves/pre-ruling-13-razee-as-razeed-1795.checkpoint"


def _sets() -> dict[tuple[str, str], str | None]:
    """Every set of guns of every file, by file and name, and what it says of its carriages."""
    out = {}
    for path in FILES:
        armament = load_spec(path).armament
        for name, fit in (armament.fits if armament is not None else {}).items():
            out[path.stem, name] = fit.carriages
    return out


def test_the_sets_a_navy_supplied_are_red_and_no_other_says_a_word():
    """The files against the generator's own table, so that neither is changed without the other."""
    tools = ROOT / "tools"
    sys.path.insert(0, str(tools))
    try:
        found = importlib.util.spec_from_file_location(
            "gen_ships_for_carriages", tools / "gen_ships.py"
        )
        gen = importlib.util.module_from_spec(found)
        found.loader.exec_module(gen)
    finally:
        sys.path.remove(str(tools))
    navy = {(stem, fit) for stem, fits in gen.NAVY_SUPPLIED.items() for fit in fits}
    sets = _sets()
    assert navy and navy <= set(sets)
    assert {k for k, word in sets.items() if word is not None} == navy
    assert {word for word in sets.values()} == {None, "red"}
    # a navy's and a private set of one hull are apart, as the owner's word has it: the set's
    assert sets["topsail-schooner", "musquidobit 1813"] == "red"
    assert sets["topsail-schooner", "letter of marque"] is None
    assert sets["xebec", "cazador 1759"] == "red" and sets["xebec", "privateer"] is None


def test_a_word_that_is_no_finish_is_refused_in_words():
    doc = yaml.safe_load((ROOT / FRIGATE).read_text(encoding="utf-8"))
    fit = doc["armament"]["fits"]["amazon class 1795"]
    for word in CARRIAGES:
        fit["carriages"] = word
        assert spec_from_dict(copy.deepcopy(doc), "s.yaml").armament.fit().carriages == word
    fit["carriages"] = "scarlet"
    with pytest.raises(ShipFileError, match=r"'s carriages are 'scarlet'; say one of wood, red"):
        spec_from_dict(doc, "s.yaml")


def test_a_set_saved_before_the_word_is_given_it_and_nothing_is_said(tmp_path):
    """The razee's real save: her set has no word in it as written, has the file's once opened, and
    the load says nothing of it; saved again and opened, she has it still."""
    _header, world = replay.read_checkpoint(OLD_RAZEE)
    assert world.ship.fit == "as razeed 1795"
    assert world.ship.fit_spec.carriages == "red"
    assert not [line for line in _header["given"] if "carriage" in line.lower()]
    vars(world.ship.fit_spec).pop("carriages")
    for fit in world.ship.spec.armament.fits.values():
        vars(fit).pop("carriages", None)
    assert viewer_guns.carriages(world.ship) == {}
    assert not [line for line in give_what_is_missing(world) if "carriage" in line.lower()]
    assert viewer_guns.carriages(world.ship) == {"carriages": "red"}
    path = replay.write_checkpoint(world, tmp_path / "again.checkpoint")
    assert replay.read_checkpoint(path)[1].ship.fit_spec.carriages == "red"


def test_a_private_set_is_pickled_as_it_was_before_the_word():
    fit = load_spec("data/ships/privateer-schooner.yaml").armament.fit()
    assert "carriages" not in fit.__getstate__()
    assert pickle.loads(pickle.dumps(fit)) == fit


def test_her_own_snapshot_says_it_beside_her_guns_and_a_private_ships_says_nothing():
    w = make_world(7, FRIGATE)
    assert queries.snapshot(w)["carriages"] == "red"
    assert "carriages" not in queries.snapshot(make_world(7, "data/ships/merchant-brig.yaml"))
    assert "carriages" not in queries.snapshot(make_world(7, "data/ships/privateer-schooner.yaml"))


def test_a_strangers_carriages_are_told_with_her_colours_and_no_sooner():
    """What her flags wait for, her carriages wait for: until the lookout has made out her colours,
    a cutter of the Admiralty's fit is served nothing that would tell her from a privateer's."""
    w, v = _with_a_cutter(6.0)
    w.run(60)
    ship = v.crew.ship
    assert ship.fit_spec.carriages == "red"
    for level in (0, 1):
        snap = viewer_ships._awake_snap(w, v.crew, 900.0, level)
        assert "carriages" not in snap and snap["flags"] == []
    assert viewer_ships._awake_snap(w, v.crew, 900.0, 2)["carriages"] == "red"


def test_a_prize_keeps_the_carriages_she_was_taken_with():
    """The word is the set's: nothing of who holds her is asked."""
    ship = load_ship(FRIGATE)
    ship.name = "Amazone"
    assert viewer_guns.carriages(ship) == {"carriages": "red"}
    private = load_ship("data/ships/privateer-schooner.yaml")
    assert viewer_guns.carriages(private) == {}


@needs_node
def test_every_gun_of_a_navys_set_is_drawn_on_red(tmp_path):
    """Long guns, carronades, swivels' stocks and a pivot's slide alike; her iron as it was; and
    with no word said, no class of it on any of them."""
    for path in ("data/ships/xebec.yaml", "data/ships/privateer-schooner.yaml", FRIGATE):
        for word in ("red", None):
            data = _state(path, "run out")
            if word:
                data["snap"]["carriages"] = word
            got = run_js(
                tmp_path,
                data,
                """
              const figs = P.buildSkeleton(d.graph, d.snap).figures.filter(f => f.kind === 'gun');
              const of = (wood) => [...new Set(figs.filter(f => (f.part === 'carriage') === wood)
                .map(f => f.cls.split(' ').slice(1).join(' ')))];
              return [of(true), of(false)];
            """,
            )
            assert got == [[word or ""], [""]], (path, word)
