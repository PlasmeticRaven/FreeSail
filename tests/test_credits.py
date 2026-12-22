"""The credits' sources, read with no browser (carried fault 179), so that every push checks them:
`tests/test_page_credits.py` opens the tab itself in Chromium, in the slow tier, and the cloud's
fast tier has no browser (carried fault 145).

What the tab names is the manifest's `attribution` (`data/charts/manifest.yaml`), one block of
words. It was held only against the build tool's own list, so a source left out of both was
missed. Here the manifest's sources are read, and each in use is asked for in the block, in what
the harbour gives the page with a chart in play and with none, and among the licences that go
with the game."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("fastapi")

from freesail.core.world import World  # noqa: E402
from freesail.ui.harbour import Harbour  # noqa: E402
from freesail.ui.server import Driver  # noqa: E402
from freesail.world.chart import Chart, load_manifest  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import bundle  # noqa: E402

LICENCES = ROOT / "docs" / "references" / "licences"
# the manifest's word for a source named and not used
NOT_USED = "not fetched in this build"
# the sources known to be in use (22 December 2026): each may gain company, and none may go
# from the manifest while its data are in the game
KNOWN = {
    "gebco_2025",
    "emodnet_dtm_2024",
    "copernicus_dem_glo30",
    "ticon",
    "shom_ram",
    "period_charts_and_pilots",
}


@pytest.fixture(scope="module")
def manifest() -> dict[str, Any]:
    return load_manifest()


def left_out(sources: dict[str, dict], words: str) -> list[str]:
    """The sources in use that `words` do not name in their own attribution."""
    return [
        sid
        for sid, s in sources.items()
        if s["status"] != NOT_USED and (not s["attribution"] or s["attribution"] not in words)
    ]


def test_every_source_in_use_is_named_on_the_credits_tab_with_a_game_in_play_or_none(
    manifest, tmp_path, monkeypatch
):
    sources = manifest["sources"]
    in_use = {sid for sid, s in sources.items() if s["status"] != NOT_USED}
    assert in_use >= KNOWN
    # a source with a file fetched for it, or held by hand, is in use whatever its status says
    assert not [sid for sid in set(sources) - in_use if sources[sid]["fetched"]]
    # the block; the words the page is given for a chart in play; and those it is given for
    # none, from the harbour's catalogue (its lists of ships and ports, which have no part in
    # this and take twelve seconds, left empty; the manifest read once for the module)
    for name in ("kinds", "fits", "ports", "posts"):
        monkeypatch.setattr(Harbour, name, lambda self: [])
    monkeypatch.setattr("freesail.world.chart.load_manifest", lambda: manifest)
    harbour = Harbour(
        Driver(World(seed=1805)),
        settings_path=tmp_path / "settings.yaml",
        consent_records=tmp_path / "consent",
        saves_dir=tmp_path / "saves",
        started=False,
    )
    for words in (
        manifest["attribution"],
        Chart.attribution(SimpleNamespace(manifest=manifest)),
        harbour.catalogue()["chart_sources"],
    ):
        assert left_out(sources, words) == []
    # each one's licence, or the note of what binds, goes with the game
    shipped = set(bundle.game_files())
    for sid in in_use:
        assert sources[sid]["licence_name"] and sources[sid]["licence_text"] in shipped, sid


def test_a_source_dropped_from_the_words_is_missed_by_name(manifest):
    """The check's own teeth: each source in use, taken out of the words, is the one named."""
    sources, words = manifest["sources"], manifest["attribution"]
    for sid, s in sources.items():
        if s["status"] != NOT_USED:
            assert left_out(sources, words.replace(s["attribution"], "")) == [sid]


def test_shoms_levels_are_credited_in_shoms_own_form_with_the_date_its_licence_asks(manifest):
    """The Licence Ouverte asks for the source and the date of its last update; Shom's catalogue
    record of the RAM (read 2026-12-22) gives the citation's form and its revision's date."""
    said = manifest["sources"]["shom_ram"]["attribution"]
    assert (
        "Shom, 2025. Références Altimétriques Maritimes, "
        "https://dx.doi.org/10.17183/MAREE_COURANTS_RAM" in said
    )
    assert "last updated 6 June 2024" in said and "Licence Ouverte 2.0" in said


def test_no_licence_note_says_the_credits_are_unbuilt_or_that_the_manifest_has_every_source():
    """The notes the download carries, the manifest's head and the tab's own words claim no more
    than is so: the credits tab stands, and one source of the tides is in no manifest yet."""
    notes = {p: p.read_text(encoding="utf-8") for p in sorted(LICENCES.glob("*.md"))}
    beside = ROOT / "data" / "charts" / "heights" / "LICENCE.md"
    notes[beside] = beside.read_text(encoding="utf-8")
    manifest = (ROOT / "data" / "charts" / "manifest.yaml").read_text(encoding="utf-8")
    head = "".join(x for x in manifest.splitlines(keepends=True) if x.startswith("#"))
    for where, text in [*notes.items(), ("the manifest's head", head)]:
        flat = re.sub(r"[\s#]+", " ", text)
        assert "not yet built" not in flat, where
        assert "every source the chart is made from names its licence" not in flat, where
        assert "each named with its licence in the manifest" not in flat, where
    # where the two notes speak of the manifest, they say what is not in it, and where its
    # terms are noted
    for where in (LICENCES / "shown-and-carried.md", beside):
        flat = " ".join(notes[where].split())
        assert "Not every source is" in flat and "puertos-del-estado.md" in flat, where
        assert "REDMAR reports, whose terms restrict their reuse" in flat, where
    # the game's own licence is not said to cover the chart's data (the README's words, and the
    # head of LICENSE's)
    tab = " ".join((ROOT / "client" / "harbour.html").read_text(encoding="utf-8").split())
    own = tab.split("<h3>The game's own</h3>")[1]
    assert "the chart's data, and the libraries a download carries, are the work of others" in own
    assert "keep their own terms" in own
