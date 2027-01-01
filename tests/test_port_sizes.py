"""A port of its own size on a deck of ports of another (`port_own_size_m` of a hull's profile): the
36-gun frigate's carronade ports, 3 ft wide by her class's sheets with their sills low, among the
long guns' of 2 ft 3 in on one quarterdeck. The rest of a deck's ports have the deck's size, and a
file that gives none is read, drawn and pickled as it was before the key."""

from __future__ import annotations

import copy
import pickle
from pathlib import Path

import pytest
import yaml
from test_view_action import _state
from test_view_geometry import needs_node, run_js

from freesail.api import viewer_guns
from freesail.ship.loader import load_spec, spec_from_dict
from freesail.ship.schema import ShipFileError

ROOT = Path(__file__).resolve().parents[1]
FRIGATE = "data/ships/frigate-36.yaml"
WIDE = {-21.49, -12.02, -4.0}


def test_the_carronades_ports_are_the_sheets_wide_ones_and_the_long_guns_the_narrow():
    spec = load_spec(FRIGATE)
    guns = spec.armament.fit().guns
    graph = viewer_guns.served(spec.hull.profile, guns)
    quarterdeck = {p["x_m"]: p for p in graph["ports"] if p["deck"] == "quarterdeck"}
    assert len(quarterdeck) == 7
    kind = {g.x_m: g.kind for g in guns if g.deck == "quarterdeck"}
    assert {x for x, k in kind.items() if k == "carronade"} == WIDE
    for x, port in quarterdeck.items():
        size = (0.91, 0.9) if x in WIDE else (0.69, 0.71)
        assert (port["width_m"], port["depth_m"]) == size, x
    # each gun's bore at the middle of its own port
    for g in graph["guns"]:
        if g["deck"] == "quarterdeck":
            port = quarterdeck[g["x_m"]]
            assert g["axis_z_m"] == pytest.approx(port["sill_m"] + port["depth_m"] / 2, abs=1e-3)


def test_a_file_with_no_port_of_its_own_size_is_as_it_was():
    for path in sorted((ROOT / "data" / "ships").glob("*.yaml")):
        profile = load_spec(path).hull.profile
        if profile is None or path.stem == "frigate-36":
            continue
        assert profile.port_own_size_m == () and "port_own_size_m" not in profile.__getstate__()
        for deck, triples in profile.ports_m:
            for t in triples:
                assert viewer_guns.port_size(profile, deck, t[0]) == dict(profile.port_size_m)[deck]


def test_a_profile_pickled_before_the_key_reads_as_having_none():
    profile = load_spec("data/ships/brig.yaml").hull.profile
    old = pickle.loads(pickle.dumps(profile))
    vars(old).pop("port_own_size_m", None)
    deck, triples = old.ports_m[0]
    assert viewer_guns.port_size(old, deck, triples[0][0]) == dict(old.port_size_m)[deck]


@pytest.mark.parametrize(
    ("given", "words"),
    [
        ({"quarterdeck": [[-20.0, 0.9, 0.9]]}, r"at x -20, where its ports_m has none"),
        ({"quarterdeck": [[-12.02, 0.0, 0.9]]}, r"is 0 by 0\.9 m; say a width and a depth"),
        ({"quarterdeck": [[-12.02, 0.9]]}, r"port_own_size_m\.quarterdeck"),
        ({"poop": [[-12.02, 0.9, 0.9]]}, r"names the deck 'poop'"),
    ],
)
def test_a_size_for_no_port_is_refused_in_words(given, words):
    doc = copy.deepcopy(yaml.safe_load((ROOT / FRIGATE).read_text(encoding="utf-8")))
    doc["hull"]["profile"]["port_own_size_m"] = given
    with pytest.raises(ShipFileError, match=words):
        spec_from_dict(doc, "s.yaml")


@needs_node
def test_the_painted_strake_runs_true_past_the_low_ports(tmp_path):
    """Her quarterdeck's strake keeps the long guns' sills' height over the deck from end to end:
    it dipped at each carronade's port, whose sill stands 18 cm lower."""
    data = _state(FRIGATE)
    low = run_js(
        tmp_path,
        data,
        """
      const figs = P.buildSkeleton(d.graph, d.snap).figures;
      const pts = figs.filter(f => f.part === 'band' && f.side === 'starboard')
        .flatMap(f => f.pts).filter(p => p[2] > 3.6);
      const deck = d.graph.hull.profile.decks_m.quarterdeck;
      const at = (x) => { let i = 1; while (i < deck.length - 1 && deck[i][0] < x) i++;
        const a = deck[i - 1], b = deck[i];
        return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); };
      const low = {};
      pts.forEach(p => {
        const k = p[0].toFixed(2);
        low[k] = Math.min(low[k] ?? 9, p[2] - at(p[0]));
      });
      return Object.values(low);
    """,
    )
    assert len(low) > 6
    assert max(low) - min(low) < 0.08, (min(low), max(low))
