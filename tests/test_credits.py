"""The credits' sources, read with no browser (carried fault 179), so that every push checks them:
`tests/test_page_credits.py` opens the tab itself in Chromium, in the slow tier, and the cloud's
fast tier has no browser (carried fault 145).

What the tab names is the manifest's `attribution` (`data/charts/manifest.yaml`), one block of
words. It was held only against the build tool's own list, so a source left out of both was
missed. Here the manifest's sources are read, and each in use is asked for in the block, in what
the harbour gives the page with a chart in play and with none, and among the licences that go
with the game."""

from __future__ import annotations

import html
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


# the credit each source sets for itself, word for word from its own page (all read 2026-12-22):
# GEBCO's grid page, the Copernicus DEM's licence (its notice for data adapted), PANGAEA's page
# of the data set ("Always quote citation above when using data!") and Shom's catalogue record of
# the RAM. The Licence Ouverte asks the date of the last update besides: that record's revision.
# With them, the words a licence asks for besides (CC BY 4.0, 3(a)(1)(B) and (C): the licence
# with its address, and the change made), so that they can't be dropped unseen either;
# EMODnet's and the Copernicus DEM's are held in truth 7-961.
CC_BY = (
    "licensed under the Creative Commons Attribution 4.0 International licence "
    "(CC BY 4.0, https://creativecommons.org/licenses/by/4.0/)"
)
OWN_WORDS = {
    "gebco_2025": (
        "GEBCO Compilation Group (2025) GEBCO 2025 Grid "
        "(doi:10.5285/37c52e96-24ea-67ce-e063-7086abc05f29)",
    ),
    "copernicus_dem_glo30": (
        "roduced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and "
        "Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all "
        "rights reserved",
    ),
    "ticon": (
        "Piccioni, Gaia; Dettmering, Denise; Bosch, Wolfgang; Seitz, Florian (2018): TICON: "
        "Tidal Constants based on GESLA sea-level records from globally distributed tide gauges "
        "(data) [dataset]. PANGAEA, https://doi.org/10.1594/PANGAEA.896587, Supplement to: "
        "Piccioni, G et al. (2019): TICON: TIdal CONstants based on GESLA sea-level records from "
        "globally located tide gauges. Geoscience Data Journal, 6(2), 97-104, "
        "https://doi.org/10.1002/gdj3.72",
        CC_BY,
        "changed here: selected gauges' constants interpolated between the gauges",
    ),
    "shom_ram": (
        "Shom, 2025. Références Altimétriques Maritimes, "
        "https://dx.doi.org/10.17183/MAREE_COURANTS_RAM",
        "last updated 6 June 2024",
        "Licence Ouverte 2.0",
        "changed here: the French gauges' mean levels taken for the tide",
    ),
}


@pytest.mark.parametrize("sid", OWN_WORDS)
def test_a_source_that_sets_its_own_credit_is_credited_in_its_own_words(manifest, sid):
    said = manifest["sources"][sid]["attribution"]
    for words in OWN_WORDS[sid]:
        assert words in said


# the weather's sources, which are not the chart's and so in no manifest: PANGAEA's citation of the
# winds' four data sets (each page read 2026-12-22), the licence and the change (carried fault 200)
WIND = (
    "Mellado-Cano, Javier; Barriopedro, David; García-Herrera, Ricardo; Trigo, Ricardo M (2019): "
    "Monthly wind directional indices based on ships logbooks observations, WI, EI, SI and NI "
    "[datasets]. PANGAEA, https://doi.org/10.1594/PANGAEA.906066, "
    "https://doi.org/10.1594/PANGAEA.906063, https://doi.org/10.1594/PANGAEA.906065 and "
    "https://doi.org/10.1594/PANGAEA.906064, In supplement to: Mellado-Cano, J et al. (2020): New "
    "observational insights into the atmospheric circulation over the Euro-Atlantic sector since "
    "1685. Climate Dynamics, 54(1-2), 823-841, https://doi.org/10.1007/s00382-019-05029-z",
    CC_BY,
    "changed here: averaged by month, over 1750 to 1854 for west and east winds and 1795 to 1815 "
    "for south and north",
)
# Meteo-France's days of gusts at Ushant (carried fault 202): the source, the edition the figures
# are of, the licence, the record's own date, and that the two texts contradict each other (the
# owner, 22 December 2026: "we keep them, and state the contradiction with the credit")
GUSTS = (
    "Météo-France, Fiche climatologique, Ouessant-Stiff (station 29155005), the edition of 6 June "
    "2025, its winds of 1995 to 2020",
    "under the Licence Ouverte 2.0. Météo-France's record of these sheets, "
    "https://www.data.gouv.fr/datasets/fiches-climatologiques, was last updated on 6 December 2026",
    "contradict each other: the sheet's own foot forbids passing its figures on in any form "
    "without Météo-France's leave, and Météo-France's record of the same sheets gives them under "
    "that open licence",
    "docs/references/licences/meteo-france-fiches.md",
)
# for each file of the game's data, the chart's own folder apart, that says it has figures under
# a licence that asks for a credit: each such source, by the name the file has for it beside the
# licence, and what a player must be shown for it
CREDITED = {
    "data/tides/constituents.yaml": {
        r"TICON|PANGAEA": OWN_WORDS["ticon"],
        r"Maritimes 2025|RAM_BDD": OWN_WORDS["shom_ram"],
    },
    "data/weather/climatology.yaml": {r"Mellado-Cano": WIND, r"Meteo-France": GUSTS},
}
ASKS_CREDIT = re.compile(r"CC[ -]BY(?![ -]NC)|Licence Ouverte|Open Government Licence")
# how far before a licence's name, in characters, its source is named
BESIDE = 160


def unnamed(text: str, sources: Any) -> tuple[list[str], list[str]]:
    """Of a data file's words: each licence that asks for a credit with none of `sources` named
    close before it; and each of `sources` with no such licence beside it."""
    flat = re.sub(r"[\s#]+", " ", text)
    before = [flat[max(0, m.start() - BESIDE) : m.end()] for m in ASKS_CREDIT.finditer(flat)]
    return (
        [b for b in before if not any(re.search(s, b) for s in sources)],
        [s for s in sources if not any(re.search(s, b) for b in before)],
    )


def test_a_data_file_whose_source_asks_for_a_credit_has_it_on_the_tab(manifest, tmp_path):
    """Not the chart's sources alone: the weather's were credited nowhere, as nothing looked
    outside the manifest. A licence that asks for a credit, named in a data file for a source
    `CREDITED` doesn't have there, fails here until the words that source asks for are shown."""
    found = {
        p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
        for p in sorted((ROOT / "data").rglob("*"))
        if p.suffix in (".yaml", ".json", ".md", ".txt", ".orders")
        and (ROOT / "data" / "charts") not in p.parents
    }
    found = {name: text for name, text in found.items() if ASKS_CREDIT.search(text)}
    assert set(found) == set(CREDITED)
    for name, text in found.items():
        assert unnamed(text, CREDITED[name]) == ([], []), name
    page = (ROOT / "client" / "harbour.html").read_text(encoding="utf-8")
    # as a player has it: what is put in a comment is not shown, nor is a tag
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)
    credits = page.split('data-page="credits"')[1].split("</section>")[0]
    credits = html.unescape(re.sub(r"<[^>]+>", "", credits))
    # the tab: its own words, and the manifest's, which it is filled with
    tab = " ".join(credits.split()) + " " + manifest["attribution"]
    # and neither says the sources are open: one body's terms restrict reuse (nudge 324)
    assert "open sources" not in tab
    for name, sources in CREDITED.items():
        for source, words in sources.items():
            assert [w for w in words if w not in tab] == [], (name, source)
    # the download's notice names the chart's and the tides' sources by the manifest, and says
    # the weather's itself
    bundle.licences_readme(tmp_path, [], [], "Windows (64-bit)", "licences/<its name>/")
    notice = " ".join((tmp_path / "LICENCES.txt").read_text(encoding="utf-8").split())
    assert [w for w in WIND + GUSTS if w not in notice] == []


def test_a_second_licensed_source_in_a_data_file_already_known_is_missed_by_name():
    """The check's own teeth, a file at a time: a licence put in beside a source that isn't known
    there is the one found, and a source gone from the file is said to be gone."""
    for name, sources in CREDITED.items():
        text = (ROOT / name).read_text(encoding="utf-8")
        planted = text + "\n" + "# a figure" * 40 + "\n# from the table of a new body, CC BY 4.0\n"
        strays, gone = unnamed(planted, sources)
        assert len(strays) == 1 and "the table of a new body" in strays[0] and gone == []
        assert unnamed("# nothing taken from anyone", sources) == ([], list(sources))


def test_the_two_texts_on_meteo_frances_sheet_are_kept_and_neither_is_left_out():
    """Both, in their own words, with the page each is from and the day it was read; and the
    licences' table no longer says the figures are uncredited."""
    note = (LICENCES / "meteo-france-fiches.md").read_text(encoding="utf-8")
    flat = re.sub(r"[\s>]+", " ", note)
    for words in (
        "La vente, redistribution ou rediffusion des informations reçues en l'état ou sous forme "
        "de produits dérivés est strictement interdite sans l'accord de METEO-FRANCE",
        "https://donneespubliques.meteofrance.fr/FichesClim/FICHECLIM_29155005.pdf",
        '"Licence Ouverte / Open Licence version 2.0"',
        "https://www.data.gouv.fr/datasets/fiches-climatologiques",
        "They contradict each other.",
    ):
        assert words in flat, words
    assert flat.count("2026-12-22") >= 3
    table = " ".join((LICENCES / "shown-and-carried.md").read_text(encoding="utf-8").split())
    assert "Not credited yet" not in table and "meteo-france-fiches.md" in table
    assert "docs/references/licences/meteo-france-fiches.md" in bundle.game_files()


# the present-day pages some of the chart's features rest on (carried fault 199), by the word a
# feature's file has for each
PAGES = {
    "Wikipedia's": r"encyclopa?edia|wikipedia",
    "Trinity House's": r"Trinity House, '|\(Trinity House\)",
    "the Lighthouse Directory's": r"Lighthouse Directory",
    "the Maritime Archaeology Trust's": r"Maritime Archaeology Trust",
}


def test_the_tab_says_which_present_day_pages_the_features_rest_on(manifest):
    """The period works' clause claimed every feature for them. It names each of the four that a
    feature or a patch cites, and none that they no longer do. A page of a fifth body isn't
    known here: it is to be entered in `PAGES` and in the clause."""
    charts = ROOT / "data" / "charts"
    held = [*charts.glob("features/*.yaml"), *charts.glob("overrides/*/*.yaml")]
    files = "\n".join(p.read_text(encoding="utf-8") for p in sorted(held))
    cited = "\n".join(x for x in files.splitlines() if not x.startswith("#"))
    words = manifest["sources"]["period_charts_and_pilots"]["attribution"]
    for page, pattern in PAGES.items():
        assert bool(re.search(pattern, cited)) == (page in words), page
    assert "most of them from the period charts and pilots" in words
    assert "Their terms have not yet been gone through." in words
    # the licence's note quotes the clause as it is shown
    note = (LICENCES / "period-works.md").read_text(encoding="utf-8")
    assert words in " ".join(note.split())


# where the features' positions are from, at the clause's end (the lead's nudge 333): what is
# said of them, and the words of the files' heads that make it so
PLACES = (
    " Many of the features' positions and heights were first set from present-day knowledge of the "
    "coast, which the files call the modern chart or map; other positions are from Wikipedia's "
    "coordinates or from the period works' own bearings, distances and tables. The positions were "
    "checked against this chart's own coast and soundings; no modern chart is distributed here."
)
FIRST_PLACED = {
    "the modern chart": r"modern chart",
    "the modern map": r"modern map",
    "Wikipedia's coordinates": r"encyclopaedia's coordinates",
    "the period works' bearings and distances": r"bearings? and distances?",
    "the period works' tables": r"Smyth's table",
}
# the one head that says the positions were checked and not where they were first placed from
UNSAID = {"tyrrhenian.yaml"}


def test_the_tab_says_where_the_features_positions_are_from_as_every_files_head_does(manifest):
    """A sentence true of most files' heads was nearly put here. Each head is read: that the
    positions were checked against the chart, and that they were first placed from something the
    clause names."""
    clause = manifest["sources"]["period_charts_and_pilots"]["attribution"]
    assert clause.endswith("Their terms have not yet been gone through." + PLACES)
    assert PLACES in manifest["attribution"]
    heads = {}
    for p in sorted((ROOT / "data" / "charts" / "features").glob("*.yaml")):
        head = re.match(r"(?:#.*\n|\s*\n)*", p.read_text(encoding="utf-8"))[0]
        heads[p.name] = re.sub(r"[\s#]+", " ", head)
    assert heads
    unsaid = set()
    for name, head in heads.items():
        said = re.search(r"[Pp]ositions (?:are )?in the modern frame.{0,400}?checked against", head)
        assert said, f"{name}: its head doesn't say its positions were checked against the chart"
        placed = re.search(r"first placed (?:from|FROM MEMORY).*", said[0])
        if placed is None:
            unsaid.add(name)
        else:
            known = "|".join([*FIRST_PLACED.values(), "MEMORY", "pilot's bearing"])
            assert re.search(known, placed[0]), f"{name}: {placed[0]}"
    assert unsaid == UNSAID
    for what, pattern in FIRST_PLACED.items():
        assert any(re.search(pattern, head) for head in heads.values()), what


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
