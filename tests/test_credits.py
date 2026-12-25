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
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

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
# for each file of the game's data that says it has figures under a licence that asks for a credit:
# each such source, by the name the file has for it beside the licence, and what a player must be
# shown for it (the chart's manifest apart, which is held source by source above)
CREDITED = {
    "data/tides/constituents.yaml": {
        r"TICON|PANGAEA": OWN_WORDS["ticon"],
        r"Maritimes 2025|RAM_BDD": OWN_WORDS["shom_ram"],
    },
    "data/weather/climatology.yaml": {r"Mellado-Cano": WIND, r"Meteo-France": GUSTS},
}
# and those that name such a licence of something not taken, in the words that say so
NOT_TAKEN = {
    "data/tides/streams.yaml": ("would give it and was not read by this package",),
    "data/charts/unverified-checks.yaml": (
        "No image from the series is used or committed",
        "No UKHO survey bathymetry is in the tiles",
    ),
}
ASKS_CREDIT = re.compile(r"CC[ -]BY(?![ -]NC)|Licence Ouverte|Open Government Licence")
# how far before a licence's name, in characters, its source is named
BESIDE = 160
# any licence, by its usual names or by the word alone
ANY_LICENCE = re.compile(
    r"licen[cs]|\bCC[ -]?(?:BY|0)\b|creative commons|\bODbL\b|\bOGL\b|\bL?GPL\b|\bGFDL\b", re.I
)
# How often each file of the game's data names one. **If this fails on your change:** look at what
# the new words say. Where figures are taken under a licence that asks for a credit, the credit
# goes on the tab and in the download's notice, and the source in `CREDITED`; then the count here
# moves. What it can't see is a source written down with no licence beside it at all.
SCANS_READ = (  # one each: a period chart's scan, read and not copied (CC BY-NC-SA)
    *("charts/features/catalan-coast", "charts/overrides/biscay-north/aix-basque-roads"),
    *("charts/overrides/channel-mid/st-malo", "charts/overrides/channel-west/brest-iroise"),
    *("charts/overrides/channel-west/roscoff", "charts/overrides/strait/gibraltar-algeciras"),
    *("ports/alfaques", "ports/algiers", "ports/alicante", "ports/almeria", "ports/barcelona"),
    *("ports/cartagena", "ports/ivica", "ports/malaga", "ports/oran", "ports/palamos"),
    *("ports/palma", "ports/port-mahon", "ports/rosas", "ports/tarragona"),
)
LICENCES_NAMED = {
    **{f"data/{name}.yaml": 1 for name in SCANS_READ},
    "data/charts/unverified-checks.yaml": 13,
    # the note on the scans, named: Collins's of 1693, which the Archive offers under no licence
    "data/charts/overrides/channel-mid/dartmouth-torbay.yaml": 1,
    "data/tides/constituents.yaml": 11,
    "data/tides/streams.yaml": 1,
    "data/weather/climatology.yaml": 3,
    # the word in 1805's sense: a corsair's, a smuggler's, and a signal of the telegraph's
    "data/nations.yaml": 1,
    "data/ports/roscoff.yaml": 1,
    "data/signals/britain/telegraphic.yaml": 1,
}


def _flat(text: str) -> str:
    """A file's words in one line: a licence's name may be broken over two, with a `#` between."""
    return re.sub(r"[\s#]+", " ", text)


@lru_cache
def _data_files() -> dict[str, str]:
    """The words of every file of the game's data but the grids, the chart's manifest and the
    heights' licence note, which the tests above and below hold by themselves."""
    apart = {"data/charts/manifest.yaml", "data/charts/heights/LICENCE.md"}
    files = {p.relative_to(ROOT).as_posix(): p for p in sorted((ROOT / "data").rglob("*"))}
    return {
        name: _flat(p.read_text(encoding="utf-8"))
        for name, p in files.items()
        if p.is_file() and p.suffix != ".npz" and name not in apart
    }


def _named(files: dict[str, str]) -> dict[str, int]:
    """How often each of `files` names a licence, those that name none left out."""
    counts = {name: len(ANY_LICENCE.findall(text)) for name, text in files.items()}
    return {name: n for name, n in counts.items() if n}


def unnamed(text: str, sources: Any) -> tuple[list[str], list[str]]:
    """Of a data file's words: each licence that asks for a credit with none of `sources` named
    close before it; and each of `sources` with no such licence beside it."""
    flat = _flat(text)
    before = [flat[max(0, m.start() - BESIDE) : m.end()] for m in ASKS_CREDIT.finditer(flat)]
    return (
        [b for b in before if not any(re.search(s, b) for s in sources)],
        [s for s in sources if not any(re.search(s, b) for b in before)],
    )


def test_every_licence_a_data_file_names_has_been_looked_at():
    """Fault 200's cause was that nothing looked for a licence outside the chart's manifest, and
    the first test of it looked for three by name, a source at a time. This counts them all."""
    assert _named(_data_files()) == LICENCES_NAMED


def test_a_data_file_whose_source_asks_for_a_credit_has_it_on_the_tab(manifest, tmp_path):
    """Not the chart's sources alone: the weather's were credited nowhere, as nothing looked
    outside the manifest. A licence that asks for a credit, named in a data file for a source
    `CREDITED` doesn't have there, fails here until the words that source asks for are shown."""
    found = {name: text for name, text in _data_files().items() if ASKS_CREDIT.search(text)}
    assert set(found) == set(CREDITED) | set(NOT_TAKEN)
    for name, sources in CREDITED.items():
        assert unnamed(found[name], sources) == ([], []), name
    for name, words in NOT_TAKEN.items():
        assert [w for w in words if w not in found[name]] == [], name
    page = (ROOT / "client" / "harbour.html").read_text(encoding="utf-8")
    # as a player has it: what is put in a comment is not shown, nor is a tag
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)
    credits = page.split('data-page="credits"')[1].split("</section>")[0]
    credits = html.unescape(re.sub(r"<[^>]+>", "", credits))
    # the tab: its own words, and the manifest's, which it is filled with
    tab = " ".join(credits.split()) + " " + manifest["attribution"]
    # and neither says the sources are open: one body's terms restrict reuse (nudge 324)
    assert "open sources" not in tab
    # that every source has its licence named is said with what grants no use
    assert "one list of every source whose terms do not grant the use, or are not clear" in tab
    for name, sources in CREDITED.items():
        for source, words in sources.items():
            assert [w for w in words if w not in tab] == [], (name, source)
    # the download's notice names the chart's and the tides' sources by the manifest, and says
    # the weather's itself
    bundle.licences_readme(tmp_path, [], [], "Windows (64-bit)", "licences/<its name>/")
    notice = " ".join((tmp_path / "LICENCES.txt").read_text(encoding="utf-8").split())
    assert [w for w in WIND + GUSTS if w not in notice] == []
    assert "every source whose terms do not grant the use, or are not clear" in notice


@pytest.mark.parametrize(
    "where", ["data/weather/climatology.yaml", "data/charts/features/sicily.yaml"]
)
@pytest.mark.parametrize(
    "words",
    [
        "Mellado-Cano (S1, CC-BY-4.0) and a new body's table, CC BY 4.0",
        "a new body's table, Creative Commons Attribution 4.0 International",
        "a new body's table (ODbL)",
        "a new body's table, under the Open\n# Database Licence",
        "a new body's table, data licence Germany, attribution, version 2.0",
    ],
)
def test_a_new_licensed_source_in_any_data_file_is_seen(where, words):
    """The check's own teeth, by what the reader of 64c39b6d put in and saw missed: a second
    source close after a known one, a licence spelt out or of another family, and one in the
    chart's own features."""
    files = dict(_data_files())
    files[where] += _flat("\n# from " + words + "\n")
    assert _named(files)[where] > LICENCES_NAMED.get(where, 0)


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
        "No leave of Météo-France's is recorded here.",
        # the two editions, for the year (carried fault 211): the game's figures are the first's
        "| 6 June 2025, the game's | 177.2 | 20.2 |",
        "| 6 December 2026, the open record's | 155.1 | 11.1 |",
    ):
        assert words in flat, words
    months = yaml.safe_load((ROOT / "data/weather/climatology.yaml").read_text(encoding="utf-8"))
    checks = [m["check"] for m in months["boxes"]["channel"]["months"].values()]
    # the sheet's own year, and its months as filed, each rounded to a tenth
    for knots, year in ((31, 177.2), (54, 20.2)):
        assert abs(sum(c[f"ushant_gust{knots}_days"] for c in checks) - year) < 0.15, knots
    assert flat.count("2026-12-22") >= 3
    table = " ".join((LICENCES / "shown-and-carried.md").read_text(encoding="utf-8").split())
    assert "Not credited yet" not in table and "meteo-france-fiches.md" in table
    # the table names the tab's headings as they stand there
    page = (ROOT / "client" / "harbour.html").read_text(encoding="utf-8")
    quoted = re.findall(r'the credits tab names them under "([^"]+)"', table)
    assert quoted and [h for h in quoted if f"<h3>{h}</h3>" not in page] == []
    assert "docs/references/licences/meteo-france-fiches.md" in bundle.game_files()


# the present-day pages some of the chart's features rest on (carried fault 199), by the word a
# feature's file has for each
PAGES = {
    "Wikipedia's": r"encyclopa?edia|wikipedia",
    "Trinity House's": r"(?<!Corporation of )Trinity House",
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
    assert GRANT_NOTHING in words
    # the licence's note quotes the clause as it is shown
    note = (LICENCES / "period-works.md").read_text(encoding="utf-8")
    assert words in " ".join(note.split())


# what the clause says of the pages whose terms don't grant the use (the owner's ruling of 22
# December 2026, the lead's nudge 355): what is so, and no promise that they will be replaced
GRANT_NOTHING = (
    "do not grant such use: only single facts were taken from them, such as the year a light was "
    "lit, its height or its position. The game is free and not sold, and the use of them is to be "
    "resolved if it ever goes commercial."
)
# where the features' positions are from, at the clause's end (the lead's nudge 333): what is
# said of them, and the words of the files' heads that make it so
PLACES = (
    " Many of the features' positions and heights were first set from present-day knowledge of the "
    "coast, which the files call the modern chart or map; other positions are from Wikipedia's "
    "coordinates or from the period works' own bearings, distances and tables. The positions were "
    "checked against this chart's own coast and soundings, but for a few whose entries say they "
    "were not. A place that missed its land or its water was moved, mostly by one stated rule, or "
    "kept where its sources put it, as some islets, rocks and shoals were that those soundings do "
    "not show; its entry says which. Some heights are judged from this chart's own land. No modern "
    "chart is distributed here."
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
    assert clause.endswith(GRANT_NOTHING + PLACES)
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


def test_what_the_tab_says_of_the_check_is_so_by_the_entries_own_words():
    """The clause's sentences on the check (the lead's nudges 339 and 352), each read from the
    features' entries: a few not checked, the moved mostly within the rule, and some kept where
    their sources put them. "Nearly always" and "a place that missed was moved" were nearly put
    here, and neither was so."""
    fixes, heads = {}, {}
    for p in sorted((ROOT / "data" / "charts" / "features").glob("*.yaml")):
        text = p.read_text(encoding="utf-8")
        heads[p.stem] = re.sub(r"[\s#]+", " ", re.match(r"(?:#.*\n|\s*\n)*", text)[0])
        for x in yaml.safe_load(text)["features"]:
            fixes[p.stem, x["id"]] = str(x.get("fix", ""))
    # a few whose entries say they were not checked: fewer than one in a hundred, and not none
    unchecked = [k for k, fix in fixes.items() if "not checked against" in fix]
    assert 0 < len(unchecked) < len(fixes) / 100, unchecked
    # moved, mostly by the rule at the head of channel-west: 400 m to a shoal head, 800 m else
    assert "moved by a stated rule" in heads["channel-west"]
    moved = {k: fix for k, fix in fixes.items() if re.search(r"\bmoved\b", fix)}
    farther = []
    for k, fix in moved.items():
        metres = [int(m.replace(",", "")) for m in re.findall(r"moved ([\d,]+) m\b", fix)]
        if max(metres, default=0) > (400 if re.search(r"shoal|\bhead\b", fix) else 800):
            farther.append(k)
    assert 0 < len(farther) < len(moved) / 4, (len(farther), len(moved))
    # kept where the sources put them, as the soundings do not show them
    kept = [
        k
        for k, fix in fixes.items()
        if k not in moved
        and re.search(
            r"left (?:at|where)|kept where|grid lacks|does not resolve|no shoal here", fix
        )
    ]
    assert kept
    # some heights judged from the chart's own land
    assert [n for n, h in heads.items() if "the grid's own land about the mark" in h]


# the one list's rows: how each source is written in the data's own files
LISTED = {
    # the corporation's notice of 1832 is Imray's, and "the Trinity House" no page
    "Trinity House": r"(?<!Corporation of )(?<!the )Trinity House",
    "The Lighthouse Directory": PAGES["the Lighthouse Directory's"],
    "The Maritime Archaeology Trust": PAGES["the Maritime Archaeology Trust's"],
    "eOceanic": r"eoceanic",
    "visitMyHarbour": r"visitmyharbour",
    "bateaux.com": r"bateaux\.com",
    "Ifremer": r"(?i)ifremer",
    "Figaro Nautisme": r"Figaro",
    "The Government of Jersey": r"Government of Jersey",
    "The Musée de la Pêche, Concarneau": r"Musée de la Pêche",
    "Puertos del Estado": r"Puertos del Estado|REDMAR",
    "Météo-France's sheet for Ouessant-Stiff": r"M[ée]t[ée]o-France",
    "EPSG's record 10393": r"EPSG",
    "The Armorique park's report": r"Armorique",
}


def _strings(value) -> list[str]:
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return [s for v in value for s in _strings(v)]
    return [value] if isinstance(value, str) else []


def _the_list() -> dict[str, tuple[str, str]]:
    """The one list: each source's terms, and what rests on it."""
    text = (LICENCES / "shown-and-carried.md").read_text(encoding="utf-8")
    table = text.split("## The one list:")[1]
    rows = re.findall(r"^\| \*\*(.+?)\*\* \| (.+?) \| (.+) \|$", table, flags=re.M)
    return {name: (terms, rests) for name, terms, rests in rows}


def _rests(words: str) -> dict[str, set[str]]:
    """What a row says rests on its source: each of the data's files it names (a region stands for
    its features' file), and the entries it names of each."""
    rests: dict[str, set[str]] = {}
    named = ""
    for word in re.findall(r"`([\w./-]+)`", words):
        path = word if word.startswith("data/") else f"data/charts/features/{word}.yaml"
        if (ROOT / path).is_file():
            named = path
            rests[named] = set()
        else:
            rests[named].add(word)
    return rests


def test_the_list_has_every_place_that_rests_on_a_source_whose_terms_do_not_grant_the_use():
    """The owner means to resolve these if the game ever goes commercial, so that day's list is held
    against the data: every file that names the source, and of the chart's features and the
    streams every entry that does, each in its own file, as fifteen names stand in both."""
    entries = {}
    for p in sorted((ROOT / "data" / "charts" / "features").glob("*.yaml")):
        entries[p.relative_to(ROOT).as_posix()] = yaml.safe_load(p.read_text(encoding="utf-8"))[
            "features"
        ]
    streams = "data/tides/streams.yaml"
    entries[streams] = yaml.safe_load((ROOT / streams).read_text(encoding="utf-8"))["areas"]
    words = {
        file: [(x["id"], "\n".join(_strings(x))) for x in rows] for file, rows in entries.items()
    }
    rows = _the_list()
    assert set(rows) == set(LISTED)
    for name, pattern in LISTED.items():
        rests = {
            file: {x for x, said in words.get(file, []) if re.search(pattern, said)}
            for file, text in _data_files().items()
            if re.search(pattern, text)
        }
        # a file of features whose every mention is of another body has nothing resting on it
        rests = {file: ids for file, ids in rests.items() if ids or file not in entries}
        assert _rests(rows[name][1]) == rests and rests, name
        counted = re.match(r"(?:Part of )?(\d+) (?:feature|stream)", rows[name][1])
        assert int(counted[1] if counted else 0) == sum(map(len, rests.values())), name


# what a row says of its source's terms, by the heading its own words are kept under in the note
KEPT_UNDER = {
    "Allow": "Terms that allow the use",
    "Do not grant it": "Terms that do not grant the use",
    "No": "No leave found, or terms that are not clear or not read",
}


def test_every_source_on_the_list_is_named_to_a_player_with_what_is_so_of_it(manifest, tmp_path):
    """On the tab and in the download's notice, in the same words; and each has its terms kept in a
    note that goes with the download, under the heading that says what the list says of them."""
    page = (ROOT / "client" / "harbour.html").read_text(encoding="utf-8")
    own = page.split('data-page="credits"')[1].split("</section>")[0]
    own = " ".join(html.unescape(re.sub(r"<!--.*?-->|<[^>]+>", "", own, flags=re.S)).split())
    bundle.licences_readme(tmp_path, [], [], "Windows (64-bit)", "licences/<its name>/")
    notice = " ".join((tmp_path / "LICENCES.txt").read_text(encoding="utf-8").split())
    kept = (LICENCES / "present-day-pages.md").read_text(encoding="utf-8")
    assert "docs/references/licences/present-day-pages.md" in bundle.game_files()
    for name, (terms, _) in _the_list().items():
        name = re.sub(r"^The |'s (?:sheet|record|report).*", "", name)
        name = name.replace("Armorique park", "Parc naturel régional d'Armorique")
        for shown in (own, notice):
            assert name in shown + " " + manifest["attribution"], name
        # its terms: in the note this row names, or in the present-day pages' own
        if noted := re.search(r"`([\w-]+\.md)`", terms):
            assert name in (LICENCES / noted[1]).read_text(encoding="utf-8"), name
        else:
            heading = next(h for said, h in KEPT_UNDER.items() if terms.startswith(said))
            section = kept.split(f"## {heading}\n")[1].split("\n## ")[0]
            assert re.search(rf"^\*\*(?:The )?{re.escape(name)}", section, re.MULTILINE), name
    for shown in (own, notice, manifest["attribution"]):
        assert "ingle facts were taken from them" in shown
        # the owner's own condition, which is wider than a sale of the game
        resolved = "and the use of them is to be resolved if it ever goes commercial."
        assert f"The game is free and not sold, {resolved}" in shown
    # the tides' sources, and the two named as their terms ask: one text in both places
    tides = page.split("<p>Also used for the tides")[1].split("<h3>The weather's sources</h3>")[0]
    for said in re.findall(r"<p>(.*?)</p>", "<p>Also used for the tides" + tides):
        assert html.unescape(said) in notice
    # no source is promised a replacement, to a player or in a note: the owner has asked for none
    # (the lead's nudge 357: the Spanish gauges' promise went, the last there was)
    told = {"the tab": own, "the notice": notice, "the clause": manifest["attribution"]}
    for name in ("shown-and-carried", "present-day-pages", "puertos-del-estado", "period-works"):
        told[name] = (LICENCES / f"{name}.md").read_text(encoding="utf-8")
    assert [x for x, words in told.items() if re.search(r"\breplac", words, re.IGNORECASE)] == []
    # the levels and the streams whose own source is another body's: the same words to a player and
    # in the list (nudges 358 and 360), and it is so by the data's own words
    levels = (
        "The levels of the sea at Falmouth, Plymouth and St Mary's are read from eOceanic, which "
        "credits them to the UK Hydrographic Office; eOceanic's seven streams come from that "
        "office's tidal stream atlases"
    )
    assert [
        x for x in ("the tab", "the notice", "shown-and-carried") if levels not in told[x]
    ] == []
    gauges = _flat((ROOT / "data/tides/constituents.yaml").read_text(encoding="utf-8"))
    assert "eoceanic harbour pages crediting UKHO), at Plymouth" in gauges
    streams = (ROOT / "data/tides/streams.yaml").read_text(encoding="utf-8")
    assert len(re.findall(r"\(eoceanic, from NP25[057]\)", streams)) == 7
    # what is said of the Spanish gauges in the promise's place, and that it is so
    assert "Puertos del Estado" in _the_list()
    for shown in (own, notice):
        assert "cited and kept, and Puertos del Estado is in that one list." in shown


def test_the_tab_says_of_each_source_the_same_streams_as_the_list():
    """Of the present-day pages the tab names one by one, with what is from each in brackets: the
    streams it names are those the list has, no more and no fewer (the notice's words are the same)
    """
    page = (ROOT / "client" / "harbour.html").read_text(encoding="utf-8")
    streams = "data/tides/streams.yaml"
    areas = yaml.safe_load((ROOT / streams).read_text(encoding="utf-8"))["areas"]
    names = {x["id"]: x["name"].removeprefix("the ") for x in areas}
    told = page.split("<p>Some of those are present-day pages")[1].split("</p>")[0]
    for source in ("eOceanic", "visitMyHarbour", "bateaux.com", "Ifremer", "Figaro Nautisme"):
        said = re.search(rf"\b{re.escape(source)} \(([^)]*)\)", told)[1]
        listed = _rests(_the_list()[source][1])[streams]
        if counted := re.match(r"(\w+) tidal streams", said):
            numbers = "none one two three four five six seven eight nine ten".split()
            assert numbers.index(counted[1]) == len(listed), source
        else:
            assert {x for x, name in names.items() if name in said} == listed, source


# the words a leave would be told in, and what the credits rightly say with one of them: two uses
# that a source's own terms allow, as the licences' notes have them, and four that claim no leave
LEAVE = re.compile(
    r"\b(?:leave|permi[ts]|consent|agree|authori[sz]|allow|approv|grant|cleared|courtesy"
    r"|public domain)\w*",
    re.IGNORECASE,
)
RIGHTLY_SAID = (
    "placed in the public domain by GEBCO's terms of use",
    "Wikipedia's terms leave its facts free to use",
    "no leave has been asked for these figures",
    "do not grant",
    "forbids passing its figures on in any form without Météo-France's leave",
    "without the leave of the FreeSail authors",
)


def test_no_leave_is_claimed_to_a_player(manifest, tmp_path):
    """No source's leave is on record beyond what its own terms allow, so neither the tab nor the
    notice may say or hint that one has given it. **What this doesn't catch:** a claim in none of
    these words ("is content with this"); and, which is no claim of leave, an untrue figure or name
    written in both places, which only the whole text held word for word would catch."""
    page = (ROOT / "client" / "harbour.html").read_text(encoding="utf-8")
    own = page.split('data-page="credits"')[1].split("</section>")[0]
    bundle.licences_readme(tmp_path, [], [], "Windows (64-bit)", "licences/<its name>/")
    for told in (
        html.unescape(re.sub(r"<!--.*?-->|<[^>]+>", "", own, flags=re.DOTALL)),
        (tmp_path / "LICENCES.txt").read_text(encoding="utf-8"),
        manifest["attribution"],
    ):
        words = " ".join(told.split())
        for said in RIGHTLY_SAID:
            words = words.replace(said, "")
        assert LEAVE.findall(words) == []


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
