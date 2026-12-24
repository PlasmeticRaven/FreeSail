"""Build the chart data of `data/charts/` from its sources (`SOURCES`) and the hand-made period
files (spec M5 §10; the study `docs/design/ChartData.md` §5.4; package 32).

    python tools/build_charts.py [--cache DIR] [--region channel-west] [--world]
                                 [--atlantic] [--corridor atlantic-corridor]
                                 [--check channel-west] [--skip-fetch] [--report FILE]

Run by a developer, never by the game. Since package 38 (spec M6 §26) the manifest holds
more than one region and the charts over them: `--region` builds one region and leaves
every other region's tiles and manifest entry as they were; `--corridor` builds the
corridor at level 1 from GEBCO over the voyage's whole water (32 N to 51 N, 20 W to 1 W),
which is committed under its own folder; `--check` prints the checks a block must pass
(`Build.check_region`; docs/dev/ChartBlocks.md) without fetching or building; `CHARTS`
names the charts and the regions each holds, and the manifest's `charts:` lists those
that are built. The steps of a region's build, as the study lists them:

1. **Fetch** each source of the region's recipe into a cache outside the repository
   (`--cache`, default `.cache/charts` under the repository root, which git ignores),
   recording the URL, the date and the checksum for the manifest, and refusing any
   source whose licence is not in `ALLOWED_LICENCES` (public domain, CC BY, Licence
   Ouverte, OGL, LGPL, and named per-source permissions; ODbL is not in the list).
   GEBCO_2025's area extract comes from GEBCO's grid subsetting application by its
   queue API; GEBCO's eight global GeoTIFF tiles from CEDA's archive; EMODnet's DTM 2024
   by its ERDDAP service as classic netCDF subsets.
2. **Resample** to the level grids with numpy alone (no GDAL or rasterio is installed on
   the build machine; the readers for ESRI ASCII, classic netCDF and plain TIFF are
   below): EMODnet (elevation relative to lowest astronomical tide) for level 2 and the
   coast, GEBCO (relative to mean sea level) for levels 0 and 1 and under everything.
3. **Overrides**: rasterise each period polygon at levels 2 and 3 with its depth turned
   to metres below chart datum by the sheet's unit and datum, and splice the period
   shoreline where an override says so (Plymouth without the breakwater; Falmouth
   without the docks). Where an override and the modern grid disagree in open water by
   more than `OVERRIDE_TOLERANCE_M`, the place is printed.
4. **Derive** the distance-to-shore field (a chamfer transform of the land mask at levels
   2 and 3), a per-tile minimum depth, and the 0.25° feature index.
5. **Write** the tiles, then the coast as drawn from the tiles just written
   (`tools/build_coast.py`, package 147, step 3: the datum's line), the manifest with the
   attribution block (sent to the page in `/api/chart`'s answer, and shown in the credits
   tab of the game's harbour), and a report.

The tiles are `tiles/<level>/<south_sec>_<west_sec>.npz`, named by their south-west
corner in integer arc-seconds (an integer at every level, since a tile's span is 512
cells of a whole or half arc-second), so the game finds a tile by integer arithmetic on
the position (C §5.5). Each holds `elevation` as int16 in the level's unit (decimetres
at levels 2 and 3; metres at levels 0 and 1, where the abyss is beyond an int16 of
decimetres), positive up and relative to the level's datum, `NODATA` where unknown, and
at levels 2 and 3 `dist`, the distance to the nearest shore in north-south cells as
uint16. The runtime reads them with numpy and nothing else (`freesail/world/chart.py`).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import re
import struct
import sys
import time
import urllib.error
import urllib.request
import warnings
import zipfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
CHARTS_DIR = ROOT / "data" / "charts"
DEFAULT_CACHE = ROOT / ".cache" / "charts"
LICENCE_DIR = ROOT / "docs" / "references" / "licences"

# The levels (C §5.2): the cell in arc-seconds, and the unit the int16 holds.
LEVELS: dict[int, dict[str, Any]] = {
    # The world in two-metre steps with its land clipped at fifty metres above the sea:
    # the picture of the globe keeps its coast and loses its mountains, and the level's
    # 153 tiles compress to about 26 MB instead of 40 (measured; the study's "about 25").
    0: {
        "cell_sec": 150.0,
        "unit_m": 2.0,
        "land_clip_m": 50.0,
        "use": "the world's picture and coarse depth",
    },
    1: {"cell_sec": 30.0, "unit_m": 1.0, "use": "the Atlantic: passages and landfalls"},
    2: {"cell_sec": 3.0, "unit_m": 0.1, "use": "a region: coast and approaches"},
    3: {"cell_sec": 0.5, "unit_m": 0.1, "use": "harbour patches"},
}
TILE = 512
NODATA = -32768
# The nautical mile as a minute of arc: the metres in a second of latitude (freesail.units).
M_PER_SEC_LAT = 1852.0 / 60.0

# Where an override and the modern grid disagree in open water by more than this, the
# tool prints the place (C §5.4 step 3): a real change or a misread fathom.
OVERRIDE_TOLERANCE_M = 3.0
# the marks' ground (package 147, 2b-i): a new land cell stands this far over the world's
# highest tide there (rule 4, the build's floor)
GROUND_OVER_TIDE_M = 0.1
# the ground file's entries that are land (`tools/marks_ground.py`)
GROUND_KINDS = ("bodies", "trims", "outlines", "shores")
# A way's bed (package 147, step 2b-ii): the river's own water, by the land model, no farther than
# this from the way's line (JUDGEMENT: wider than any river the sheets sound by a line), and the
# height of the banks its sheet stipples as drying, as a part of the mean level (JUDGEMENT)
WAY_REACH_M = 400.0
WAY_BANK_OF_MEAN_LEVEL = 0.5

FATHOM_M = 1.8288  # six feet of 0.3048 m
# The brasse of the Dépôt de la Marine: five pieds du roi of 0.3248 m (C §3.3, marked
# unverified there: 1.624 m; the sheet's own legend is read when a French override is
# built, and the override records the unit it used). UNVERIFIED still (package 147, step 4).
BRASSE_M = 1.624
# How sure a sheet's low water over the chart's datum is (`datum_above_sure`, package 147,
# step 4): read in a source by this work; read in a source by another (the tide study);
# from memory of the modern tables; or a judgement (another port's figure, a neighbour's
# gauge, the amplitudes).
DATUM_SURE = ("VERIFIED", "AT SECOND HAND", "FROM MEMORY", "JUDGEMENT")
UNIT_M = {"metres": 1.0, "m": 1.0, "fathoms": FATHOM_M, "feet": 0.3048, "brasses": BRASSE_M}
# The braza of Tofiño's sheets (package 39d): six pies de Castilla, the sheet's own note
# ("brazas de seis pies de Castilla cada una"; Tofiño 1789, 'Plano del Puerto de Cadiz'),
# the pie a third of the vara of Burgos, 0.835905 m, so 1.6718 m (the vara's length from
# memory of the standard tables, marked so in the Cadiz override)
UNIT_M["brazas"] = 2 * 0.835905

# ---------------------------------------------------------------------------
# Sources and licences (C §2, §6)
# ---------------------------------------------------------------------------

# Licence ids the tiles may carry (C §5.4 step 1). The text of each is kept under
# docs/references/licences/ and named in the manifest. Not here, on purpose: ODbL.
ALLOWED_LICENCES: dict[str, str] = {
    "public-domain": "public domain",
    "CC-BY-4.0": "Creative Commons Attribution 4.0 International",
    "Licence-Ouverte-1.0": "Licence Ouverte / Open Licence (Etalab, October 2011)",
    "Licence-Ouverte-2.0": "Licence Ouverte / Open Licence 2.0 (Etalab)",
    "OGL-3.0": "Open Government Licence v3.0",
    "LGPL-3.0": "GNU Lesser General Public License v3.0",
    "SHOM-IGN-Histolitt": "SHOM-IGN Histolitt conditions (named per-source permission)",
    "Copernicus-DEM-GLO-30-F": (
        "Licence for Copernicus DEM instance COP-DEM-GLO-30-F Global 30m Full, Free & Open"
    ),
    "public-domain-by-age": "out of copyright by their age",
    "EPSG-terms-of-use": "EPSG Dataset Terms of Use (IOGP, revised 8 April 2016)",
}

SOURCES: dict[str, dict[str, Any]] = {
    "gebco_2025": {
        "name": "GEBCO_2025 Grid",
        "licence": "public-domain",
        "licence_text": "docs/references/licences/gebco-terms-of-use.md",
        "attribution": (
            "GEBCO Compilation Group (2025) GEBCO 2025 Grid "
            "(doi:10.5285/37c52e96-24ea-67ce-e063-7086abc05f29), placed in the public domain "
            "by GEBCO's terms of use; not to be used for navigation."
        ),
        "datum": "mean sea level",
        "home": "https://www.gebco.net/data-products/gridded-bathymetry-data/gebco2025-grid",
        "used_for": ["level 0 (the world)", "level 1 (the Atlantic)", "the land under level 2"],
    },
    "emodnet_dtm_2024": {
        "name": "EMODnet Bathymetry DTM 2024",
        "licence": "CC-BY-4.0",
        "licence_text": "docs/references/licences/cc-by-4.0.txt",
        "attribution": (
            "EMODnet Bathymetry Consortium (2024): EMODnet Digital Bathymetry (DTM 2024), "
            "https://doi.org/10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1, licensed under "
            "the Creative Commons Attribution 4.0 International licence (CC BY 4.0, "
            "https://creativecommons.org/licenses/by/4.0/); changed here: resampled to the "
            "chart's grids and merged with other sources. Do not use for navigation."
        ),
        "datum": "lowest astronomical tide",
        "home": "https://emodnet.ec.europa.eu/en/emodnet-bathymetry-dtm-2024-release",
        "used_for": ["level 2 (the region's depth and coast)", "level 3 (the harbour patches)"],
    },
    "shom_homonim": {
        "name": "SHOM MNT bathymétrique de façade Atlantique (projet HOMONIM), 100 m",
        "licence": "Licence-Ouverte-2.0",
        "licence_text": "docs/references/licences/licence-ouverte-2.0.md",
        "attribution": (
            "Shom, MNT bathymétrique de façade Atlantique (projet HOMONIM), Licence Ouverte 2.0"
        ),
        "datum": "lowest astronomical tide (the PBMA package) or mean sea level (the NM package)",
        "home": "https://www.data.gouv.fr/en/datasets/mnt-bathymetrique-de-facade-atlantique-projet-homonim-1",
        "used_for": ["the French cross-check (not fetched in this build: see the manifest)"],
    },
    "histolitt": {
        "name": "SHOM-IGN Histolitt coastline",
        "licence": "SHOM-IGN-Histolitt",
        "licence_text": "docs/references/licences/shom-ign-histolitt.md",
        "attribution": "© IGN-Shom 2009",
        "datum": "highest astronomical tide (the shoreline)",
        "home": "https://www.data.gouv.fr/fr/datasets/shom-ign-trait-de-cote-histolitt-r",
        "used_for": [
            "the French shoreline where needed (not fetched in this build: see the manifest)"
        ],
    },
    # package 147: the land's heights for the view, written by tools/build_heights.py into a
    # layer of their own (data/charts/heights/), never into the tiles above; this tool
    # fetches nothing of it and carries its fetches from the last manifest
    "copernicus_dem_glo30": {
        "name": "Copernicus DEM GLO-30 Public (the Copernicus WorldDEM-30), 2021 release",
        "licence": "Copernicus-DEM-GLO-30-F",
        "licence_text": "docs/references/licences/copernicus-dem-glo-30.md",
        "attribution": (
            "Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence "
            "and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; "
            "all rights reserved. The organisations in charge of the Copernicus programme by "
            "law or by delegation do not incur any liability for any use of the Copernicus "
            "WorldDEM-30. Used under the Licence for Copernicus DEM instance COP-DEM-GLO-30-F "
            "Global 30m Full, Free & Open; changed here: held only on the chart's land above "
            "the highest tide, raised to the chart's datum and the modern works taken out "
            "near the ports."
        ),
        "datum": "the EGM2008 geoid (raised to the chart's datum by the build)",
        "home": "https://registry.opendata.aws/copernicus-dem/",
        "used_for": ["the land's heights layer (tools/build_heights.py), for the view"],
    },
    # package 147, step 2 (the lead's list of 2026-12-12, e): the tide's own sources, held
    # by hand in data/tides and fetched by neither tool, which give the highest tide the
    # heights are held above and the raise to the chart's datum; and the period works the
    # features and overrides are mostly taken from. `held` says where each is kept, in place
    # of a fetch.
    "ticon": {
        "name": "TICON: TIdal CONstants based on GESLA sea-level records",
        "licence": "CC-BY-4.0",
        "licence_text": "docs/references/licences/cc-by-4.0.txt",
        # the citation as PANGAEA gives it for the data set and asks to have quoted (its page,
        # read 2026-12-22): the data's own title and year, then the paper they go with
        "attribution": (
            "Piccioni, Gaia; Dettmering, Denise; Bosch, Wolfgang; Seitz, Florian (2018): "
            "TICON: Tidal Constants based on GESLA sea-level records from globally distributed "
            "tide gauges (data) [dataset]. PANGAEA, https://doi.org/10.1594/PANGAEA.896587, "
            "Supplement to: Piccioni, G et al. (2019): TICON: TIdal CONstants based on GESLA "
            "sea-level records from globally located tide gauges. Geoscience Data Journal, "
            "6(2), 97-104, https://doi.org/10.1002/gdj3.72; licensed under the Creative "
            "Commons Attribution 4.0 International licence (CC BY 4.0, "
            "https://creativecommons.org/licenses/by/4.0/); changed here: selected gauges' "
            "constants interpolated between the gauges."
        ),
        "datum": "the gauge's mean level",
        "home": "https://doi.org/10.1594/PANGAEA.896587",
        "used_for": [
            "the tide (data/tides/constituents.yaml): the highest tide the heights are held "
            "above, and the raise to the chart's datum"
        ],
        "held": "held by hand in data/tides/constituents.yaml (read 2026-10-01 and after)",
    },
    "shom_ram": {
        "name": "Shom, Références Altimétriques Maritimes (RAM), 2025 edition",
        "licence": "Licence-Ouverte-2.0",
        "licence_text": "docs/references/licences/licence-ouverte-2.0.md",
        # the citation in the form Shom's catalogue record asks for, and the date of the last
        # update, which the Licence Ouverte asks for: that record's revision date
        # (services.data.shom.fr, the record MAREE_COURANTS_RAM, read 2026-12-22)
        "attribution": (
            "Shom, 2025. Références Altimétriques Maritimes, "
            "https://dx.doi.org/10.17183/MAREE_COURANTS_RAM (the RAM, 2025 edition), last "
            "updated 6 June 2024 by its record in Shom's catalogue, Licence Ouverte 2.0; "
            "changed here: the French gauges' mean levels taken for the tide."
        ),
        "datum": "chart datum (zéro hydrographique)",
        "home": "https://dx.doi.org/10.17183/MAREE_COURANTS_RAM",
        "used_for": ["the French gauges' mean levels in data/tides/constituents.yaml"],
        "held": (
            "held by hand in data/tides/constituents.yaml (read 2026-10-09, 2026-10-10 and "
            "2026-10-29; the record, read 2026-12-22, dates the data 2024-06-06 and the whole "
            "product's download 2025-08-25)"
        ),
    },
    # package 147, step 2b-ii (carried fault 179): the tide's other sources whose terms allow the
    # use. The others are cited and kept by the owner's ruling of 2026-12-22 and have no entry here,
    # as no licence in ALLOWED_LICENCES covers them: eOceanic's levels and streams, Puertos del
    # Estado's levels and Cadiz datum, and the rest of the one list of such sources, with what rests
    # on each (docs/references/licences/shown-and-carried.md). The credits tab and the download's
    # notice name them to a player in their own words.
    "epsg": {
        "name": "EPSG Geodetic Parameter Dataset, record 10393",
        "licence": "EPSG-terms-of-use",
        "licence_text": "docs/references/licences/epsg-terms-of-use.md",
        "attribution": (
            "The EPSG Geodetic Parameter Dataset is owned by IOGP, the International Association "
            "of Oil and Gas Producers, and used under its Terms of Use; from its record 10393 "
            "the height of the Cascais vertical datum above the Portuguese chart datum is taken "
            "for the tide at Cascais and Lagos."
        ),
        "datum": "the Portuguese chart datum (Zero Hidrográfico)",
        "home": "https://epsg.org/",
        "used_for": ["the mean levels at Cascais and Lagos in data/tides/constituents.yaml"],
        "held": "held by hand in data/tides/constituents.yaml (read 2026-10-10)",
    },
    "period_tides": {
        "name": "The period works the tide tables and the streams are taken from",
        "licence": "public-domain-by-age",
        "licence_text": "docs/references/licences/period-works.md",
        "attribution": (
            "The master's tide tables and the period's words on the streams are taken from "
            "Steel (1794), Moore (1799), Bowditch (1802), Whewell (1833) and the works named in "
            "data/tides, out of copyright by their age."
        ),
        "datum": "each work's own",
        "home": "docs/references/Tides.md",
        "used_for": [
            "the establishments (data/tides/establishments.yaml)",
            "the streams' directions (data/tides/streams.yaml)",
        ],
        "held": "transcribed by hand into data/tides",
    },
    "period_charts_and_pilots": {
        "name": "The period charts and pilots most of the features and overrides are taken from",
        "licence": "public-domain-by-age",
        "licence_text": "docs/references/licences/period-works.md",
        "attribution": (
            "The harbours' and the rivers' soundings in the western Channel are Greenvile "
            "Collins's (Great Britain's Coasting Pilot, 1693), Bellin's (Petit Atlas Maritime, "
            "1764, and 5e carte particulière des costes de Bretagne, 1773), Faden's (Le Petit "
            "Neptune François, 1793), White's (1835) and Imray's (1874). "
            "The features and harbour patches are set down by hand, most of them from the "
            "period charts and pilots named in data/charts/features and data/charts/overrides, "
            "which are out of copyright by their age; their scans are not distributed here. "
            "Some, most of them lights, rest wholly or partly on present-day pages. "
            "Wikipedia's terms leave its facts free to use. Trinity House's, the Lighthouse "
            "Directory's and the Maritime Archaeology Trust's pages do not grant such use: only "
            "single facts were taken from them, such as the year a light was lit, its height or "
            "its position. The game is free and not sold, and the use of them is to be resolved "
            "if it ever goes commercial. Many of the "
            "features' positions and heights were first set from present-day knowledge of the "
            "coast, which the files call the modern chart or map; other positions are from "
            "Wikipedia's coordinates or from the period works' own bearings, distances and "
            "tables. The positions were checked against this chart's own coast and soundings, "
            "but for a few whose entries say they were not. A place that missed its land or its "
            "water was moved, mostly by one stated rule, or kept where its sources put it, as "
            "some islets, rocks and shoals were that those soundings do not show; its entry says "
            "which. Some heights are judged from this chart's own land. No modern chart is "
            "distributed here."
        ),
        "datum": "each work's own, as each patch says",
        "home": "docs/references/Charts.md",
        "used_for": ["the features (data/charts/features)", "the patches (data/charts/overrides)"],
        "held": "transcribed by hand into data/charts/features and data/charts/overrides",
    },
    # package 147 (the Dart's own step): the places of a few of the period's marks that no sheet of
    # the period gives to better than a cable, read in a register of today
    "historic_england_nhle": {
        "name": "Historic England, the National Heritage List for England",
        "licence": "OGL-3.0",
        "licence_text": "docs/references/licences/ogl-3.0.md",
        "attribution": (
            "© Historic England 2026. Contains Ordnance Survey data © Crown copyright and "
            "database right 2026. The National Heritage List for England, used under the Open "
            "Government Licence v3.0, "
            "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/: the "
            "places of the castles of Dartmouth and Kingswear, and of Killiganoon House."
        ),
        "datum": "none: places alone (the National Grid)",
        "home": "https://historicengland.org.uk/listing/the-list/",
        "used_for": [
            "the places of two marks (data/charts/features/channel-mid.yaml)",
            "a leading line's bearing (data/charts/features/channel-west.yaml)",
        ],
        "held": "read by hand into the features (read 2026-12-23, the terms with them)",
    },
    # package 147 (the second reading of step 4): the surveyed heights the land's heights are
    # checked against. None is in the tiles; the figures stand in tests/test_heights.py, and go
    # out with the tree, so each source is named with the words its licence asks for.
    "os_trig_archive": {
        "name": "Ordnance Survey, the complete triangulation archive (CSV of 2015-09-17)",
        "licence": "OGL-3.0",
        "licence_text": "docs/references/licences/ogl-3.0.md",
        "attribution": (
            "Contains OS data © Crown copyright and database right 2026 (the triangulation "
            "archive), used under the Open Government Licence v3.0, "
            "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/: the "
            "heights of twenty-three pillars and stations, to check the land's heights against."
        ),
        "datum": "Newlyn's (St Martin's Head the Isles of Scilly's own)",
        "home": "https://www.ordnancesurvey.co.uk/geodesy-positioning/legacy-data/trig-search",
        "used_for": ["the checks of the land's heights (tests/test_heights.py); none in the tiles"],
        "held": "read by hand into tests/test_heights.py (read 2026-12-18; the terms 2026-12-22)",
    },
    "ign_geodesy": {
        "name": "IGN, Fiches signalétiques des points géodésiques et des repères de nivellement",
        "licence": "Licence-Ouverte-1.0",
        "licence_text": "docs/references/licences/licence-ouverte-1.0.md",
        "attribution": (
            "Institut national de l'information géographique et forestière (IGN), Fiches "
            "signalétiques des points géodésiques et des repères de nivellement, last updated 30 "
            "November 2026 by their record on data.gouv.fr, Licence Ouverte: the heights of "
            "eight sites, to check the land's heights against."
        ),
        "datum": "NGF-IGN69",
        "home": "https://www.data.gouv.fr/datasets/"
        "fiches-signaletiques-des-points-geodesiques-et-des-reperes-de-nivellement",
        "used_for": ["the checks of the land's heights (tests/test_heights.py); none in the tiles"],
        "held": "read by hand into tests/test_heights.py (read 2026-12-18; the terms 2026-12-22)",
    },
    "ign_rge_alti": {
        "name": "IGN, RGE ALTI, by the altimetry service",
        "licence": "Licence-Ouverte-2.0",
        "licence_text": "docs/references/licences/licence-ouverte-2.0.md",
        "attribution": (
            "Institut national de l'information géographique et forestière (IGN), RGE ALTI, last "
            "updated 1 October 2026 by its record on data.gouv.fr, Licence Ouverte 2.0: the "
            "height of the Île de Batz, to check the land's heights against."
        ),
        "datum": "NGF-IGN69",
        "home": "https://www.data.gouv.fr/datasets/rge-alti-r",
        "used_for": ["the checks of the land's heights (tests/test_heights.py); none in the tiles"],
        "held": "read by hand into tests/test_heights.py (read 2026-12-18; the terms 2026-12-22)",
    },
}

# The sources the attribution block names, in its order (the manifest's `attribution`)
ATTRIBUTED = (
    "gebco_2025",
    "emodnet_dtm_2024",
    "copernicus_dem_glo30",
    "ticon",
    "shom_ram",
    "epsg",
    "period_charts_and_pilots",
    "period_tides",
    "historic_england_nhle",
    "os_trig_archive",
    "ign_geodesy",
    "ign_rge_alti",
)


def source_record(sid: str, fetched: list[dict[str, Any]], status: str | None = None) -> dict:
    """A source's entry in the manifest: its words from `SOURCES`, its fetches, and its
    status (where it is held, for a source neither tool fetches). Both tools write every
    source through this, so a source's words are the same whichever tool wrote last."""
    s = SOURCES[sid]
    if status is None:
        status = s.get("held") or ("fetched" if fetched else "not fetched in this build")
    return {
        "name": s["name"],
        "licence": s["licence"],
        "licence_name": ALLOWED_LICENCES[s["licence"]],
        "licence_text": s["licence_text"],
        "attribution": s["attribution"],
        "datum": s["datum"],
        "home": s["home"],
        "used_for": s["used_for"],
        "fetched": fetched,
        "status": status,
    }


# The manifest's head, the words above its YAML: what it is, and what its `build_hash` is
MANIFEST_HEAD = (
    "# The chart data's manifest (spec M5 §10; C §5.2), written by tools/build_charts.py.\n"
    "# Every source with its licence, attribution, URL, retrieval date and checksum; the\n"
    "# regions and their tiles; the attribution block, sent in /api/chart's answer and shown\n"
    "# in the credits tab of the game's harbour. build_hash: the hash of the last\n"
    "# FULL build by this tool (its code, the features, the overrides, the marks' ground, the\n"
    "# tide's table and the sources' fetches); a heights build leaves it.\n"
)


def attribution_text() -> str:
    """The attribution block (the manifest's `attribution`, sent to the client in
    `/api/chart`'s answer and shown in the credits tab of the game's harbour, by the owner's
    word of 2026-12-11): the sources the
    chart's data are made from, the period sources, and (package 147) the land's height
    model's notice and the liability sentence its licence requires in the notice the data
    go out under."""
    return "The chart's data are not for navigation. " + " ".join(
        SOURCES[sid]["attribution"] for sid in ATTRIBUTED
    )


# ---------------------------------------------------------------------------
# The regions' recipes
# ---------------------------------------------------------------------------

# The form a block fills (spec M6 §26; package 38; docs/dev/ChartBlocks.md), one entry a
# region. Every key is read:
#   title      the region in words, for the manifest and the browser's chart
#   bounds     the region's bounds in degrees (south, north, west, east): the level-2
#              tiles that meet them are built whole, and the block's features must lie
#              within them (`check_region`)
#   fetch      the EMODnet subset fetched: the bounds widened so that the tiles that meet
#              them are covered whole (a quarter of a degree about is enough)
#   harbours   the level-3 harbour patches (C §5.2: 15' x 15' each), as tile groups, each
#              a box; a port file's road or an override's sheet names one. A patch whose
#              land the grid smears (EMODnet silent over its shores, GEBCO's fill under
#              mean sea level there) may take `fill_raise: eleven` (package 93): within its
#              box GEBCO's fill keeps the eleven's raise until a sheet is read with its
#              datum, said in the recipe's comment; Agincourt Sound the one case
#   sources    the ids of `SOURCES` the region's tiles are cut from, in the order they are
#              laid (the first for the depth and the coast, the next under it where the
#              first has nothing); each must carry a licence in `ALLOWED_LICENCES`
#   fill_to_chart_datum
#              (package 39a; false where absent, and since package 147's step 4 every
#              recipe sets it, channel-west the last: fault 149, a hole in EMODnet off
#              Roscoff read 4.6 m of water where the ground dries; `test_chart` holds it)
#              GEBCO's fill under EMODnet, the land mostly, raised from mean sea level to
#              the chart's datum by the world's mean level (`mean_level_grid`: since
#              package 93 the level the world's tide gives each cell, the block's own
#              gauges within its bounds, the eleven alone outside every block); a block
#              on a coast of large tides sets it, or its low land floods at high water
#   fill_mean_level_m
#              (package 39d; optional) with `fill_to_chart_datum`, the raise is this one
#              figure, the block's own mean level above its chart datum from its own
#              sources, instead of the world's blend: made while the block's gauges were
#              held (docs/dev/ChartBlocks.md), when the world's mean level over a block was
#              a far gauge's (over Portugal Le Conquet's 3.98 to 4.38 m, against the
#              coast's 2.0); since package 89 the world's tide is the block's own, and no
#              recipe sets it (package 93 took it out of Biscay south's and Portugal's)
#   coarse_of_harbours
#              (package 147; false where absent) a level-2 cell whole on a harbour patch, this
#              region's or a neighbour's, is what most of the patch's ground under it is
#              (`coarse_of_fine`): the harbours' hills stand and their rivers run in the grid the
#              view reads from afar. Every region sets it as it is next built; a region that
#              does is built again after a neighbour whose patch lies under its edge
#   skip_dry_tiles
#              (package 39d; optional, false where absent) a level-2 tile with no cell at
#              or below the chart's datum (all land: the interior of Portugal and Spain)
#              is computed with the block, so that the field knows its shore, and is not
#              written or listed; a query there falls back to the corridor, which has the
#              land as land. Portugal's 72 such tiles were 7.6 MB of its 21.7
# The tile lists, and the seam (package 39a): the level-2 tiles are on one grid for every
# region, so a region's edge column may be its neighbour's; a tile another region of the
# manifest lists is that region's, computed with the block (the distance field sees the
# shore across the seam) but not written, listed or drawn again (`tiles_listed_elsewhere`;
# the build prints `tiles another region lists: n kept`). The `fetch` box must cover the
# tiles whole, the seam's column and the harbours' tiles included (`--check` says).
# Beside the recipe a block adds `data/charts/features/<region>.yaml`, the overrides under
# `data/charts/overrides/<region>/` and lists the region in a chart of `CHARTS`. The
# checks a block must pass are printed by `python tools/build_charts.py --check <region>`
# and at every build of the region.
REGIONS: dict[str, dict[str, Any]] = {
    "channel-west": {
        "title": "The western Channel and the Western Approaches, Falmouth to Ushant",
        "bounds": {"south": 48.0, "north": 51.0, "west": -7.0, "east": -3.0},
        # the EMODnet subset fetched: the tiles that meet the bounds, whole
        "fetch": {"south": 47.75, "north": 51.25, "west": -7.30, "east": -2.50},
        # the level-3 harbour patches (C §5.2: 15' x 15' each), as tile groups
        "harbours": {
            "falmouth-helford": {"south": 50.02, "north": 50.27, "west": -5.22, "east": -4.90},
            "plymouth-cawsand": {"south": 50.28, "north": 50.42, "west": -4.28, "east": -4.05},
            "scilly": {"south": 49.85, "north": 49.99, "west": -6.42, "east": -6.22},
            "brest-iroise": {"south": 48.25, "north": 48.42, "west": -4.85, "east": -4.40},
            # package 35b: Roscoff's harbour and the channel of the Isle of Bas
            "roscoff": {"south": 48.71, "north": 48.76, "west": -4.07, "east": -3.95},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # package 147, step 4 (fault 149; the lead's ruling of 2026-12-18, 23:07): GEBCO's
        # fill raised to the chart's datum by the world's mean level, as every other
        # block's. Unraised, a hole in EMODnet read GEBCO's mean-sea-level depth against
        # the datum, some 3 to 5 m too deep: 129,841 level-3 cells of the five harbours
        # that dry when raised read as water, the brig of fault 149 put on 4.6 m that dries
        "fill_to_chart_datum": True,
        # package 147, the harbours' rule: twelve marks sank and five rivers filled from afar
        "coarse_of_harbours": True,
    },
    # package 39a (spec M6 §26, block 1): abutting channel-west at 3 W exactly; the south
    # bound lowered from the brief's 49 N to 48.5 N so that St Malo and its approaches
    # (48.6 to 48.7 N) are the block's (docs/dev/ChartBlocks.md, the worked example)
    "channel-mid": {
        "title": "The Channel east, Lyme Bay to the Needles, the Channel Islands and St Malo",
        "bounds": {"south": 48.5, "north": 51.0, "west": -3.0, "east": -1.0},
        # the level-2 tiles that meet the bounds span 48.24 to 51.23 N and 3.36 to 0.80 W
        # (the seam's column, 3.36 to 2.93 W, is channel-west's and is not written, but
        # it is computed, so that the distance field knows the shore across the seam);
        # Dartmouth's level-3 tiles reach 3.64 W
        # (`--check` prints whether the box covers the tiles whole)
        "fetch": {"south": 48.15, "north": 51.30, "west": -3.70, "east": -0.70},
        # the level-3 harbour patches; Dartmouth and Torbay lie west of the bounds, in
        # channel-west's water, where channel-west lists no level-3 tile: the patch and its
        # marks are this block's (the bounds' check takes a harbour's box as the block's)
        "harbours": {
            "dartmouth-torbay": {"south": 50.30, "north": 50.50, "west": -3.62, "east": -3.47},
            "portland-weymouth": {"south": 50.50, "north": 50.64, "west": -2.50, "east": -2.38},
            "guernsey": {"south": 49.40, "north": 49.52, "west": -2.60, "east": -2.42},
            "jersey": {"south": 49.15, "north": 49.23, "west": -2.22, "east": -2.05},
            "alderney": {"south": 49.68, "north": 49.75, "west": -2.28, "east": -2.15},
            "st-malo": {"south": 48.60, "north": 48.70, "west": -2.12, "east": -1.98},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill (the land) raised from mean sea level to the chart's datum by the
        # world's mean level: St Malo's is 6.8 m above LAT, and the low land read as
        # drying ground covered at high water without it (`mean_level_grid`)
        "fill_to_chart_datum": True,
    },
    # package 39b: Biscay north, abutting channel-west at 48 N exactly. The southern and
    # eastern bounds are lowered from 46 N and 1 W to 45.9 N and 0.9 W so that Rochefort
    # on the Charente (45.94 N, 0.96 W) and the river's mouth lie within them: the tiles
    # are the same (the row from 45.68 N and the column to 0.80 W meet 46 N and 1 W
    # already). The northern row of level-2 tiles (47.81 to 48.24 N) is channel-west's
    # west of 2.93 W and is not written again (the seam rule, `tiles_listed_elsewhere`);
    # the fetch box covers it whole all the same, so that the block's distance field and
    # coast near 48 N read EMODnet and not GEBCO's fill (package 38's datum finding).
    "biscay-north": {
        "title": "Biscay north, the Raz de Sein to the Pertuis d'Antioche",
        "bounds": {"south": 45.9, "north": 48.0, "west": -5.0, "east": -0.9},
        "fetch": {"south": 45.6, "north": 48.3, "west": -5.15, "east": -0.7},
        "harbours": {
            "lorient-port-louis": {"south": 47.66, "north": 47.76, "west": -3.42, "east": -3.30},
            "belle-ile-palais": {"south": 47.33, "north": 47.37, "west": -3.18, "east": -3.12},
            "quiberon": {"south": 47.46, "north": 47.55, "west": -3.12, "east": -3.00},
            "loire-paimboeuf": {"south": 47.24, "north": 47.31, "west": -2.25, "east": -2.00},
            "la-rochelle": {"south": 46.13, "north": 46.17, "west": -1.24, "east": -1.14},
            "aix-basque-roads": {"south": 45.97, "north": 46.08, "west": -1.32, "east": -1.08},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # package 93: GEBCO's fill raised to the chart's datum by the world's mean level, the
        # block's own gauges' (3.06 to 4.23 m within the bounds); built without it by 39b,
        # beside 39a, its marshes behind the dykes read as ground that dries and flooded at
        # high water springs (docs/dev/ChartBlocks.md, "GEBCO's fill")
        "fill_to_chart_datum": True,
    },
    # package 39c: Biscay south and Galicia, abutting biscay-north at 45.9 N exactly and
    # the Portuguese block at 42.0 N. The western bound is moved from the brief's 9.0 W to
    # 9.33 W, the column's own edge, so that Cape Finisterre (9.27 W), Touriñán and Cape
    # Vilán lie within it: the tiles are the same (the column from 9.33 W meets 9.0 W
    # already). The tiles that meet the bounds span 41.84 to 46.11 N and 9.33 to 0.80 W;
    # the northern row's ten from 5.12 W east are biscay-north's and the southern row's
    # two that hold water at 9.33 to 8.48 W are portugal's, merged first (the seam rule):
    # computed, not written.
    "biscay-south": {
        "title": "Biscay south and Galicia, the Gironde to the Minho",
        "bounds": {"south": 42.0, "north": 45.9, "west": -9.33, "east": -0.9},
        "fetch": {"south": 41.8, "north": 46.15, "west": -9.4, "east": -0.75},
        "harbours": {
            "royan-verdon": {"south": 45.54, "north": 45.64, "west": -1.10, "east": -0.98},
            "santander": {"south": 43.42, "north": 43.49, "west": -3.84, "east": -3.75},
            "gijon": {"south": 43.53, "north": 43.57, "west": -5.70, "east": -5.64},
            "ferrol": {"south": 43.44, "north": 43.50, "west": -8.34, "east": -8.20},
            "corunna": {"south": 43.34, "north": 43.40, "west": -8.42, "east": -8.36},
            "vigo": {"south": 42.20, "north": 42.28, "west": -8.80, "east": -8.66},
            "bayona": {"south": 42.10, "north": 42.14, "west": -8.88, "east": -8.82},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised to the chart's datum by the world's mean level, the block's
        # own gauges' since package 89 (2.48 to 3.88 m within the bounds: SHOM's RAM's NM
        # 2.48 at Arcachon, 2.53 at Boucau-Bayonne, 3.33 at Le Verdon; the Spanish gauges'
        # levels unread, the eleven's in the blend over Galicia). Package 39c's one figure,
        # `fill_mean_level_m: 2.5`, was made while the gauges were held and the world's
        # level the Channel's blend; package 93 took it out for the rule
        "fill_to_chart_datum": True,
        # the box takes in Castile, León and the Landes: their dry tiles are the corridor's
        "skip_dry_tiles": True,
    },
    # package 39d (spec M6 §26, block 4): Portugal and Cadiz, abutting biscay-south at
    # 42.0 N and the Strait at 36.4 N exactly (Cadiz and its bay, 36.45 to 36.64 N, the
    # block's; Trafalgar, 36.18 N, the Strait's), 10 W to 6 W. The level-2 tiles that meet
    # the bounds span 36.29 to 42.27 N and 10.19 to 5.92 W: the northern row (41.84 to
    # 42.27 N) and the southern (36.29 to 36.72 N) straddle the neighbours' bounds, and
    # the region the manifest lists first keeps them (the seam rule; at this build neither
    # neighbour is in the manifest, so the block writes them, and the lead keeps one
    # listing at the merge). The fetch box covers the tiles whole.
    "portugal": {
        "title": "Portugal and Cadiz, the Minho to the bay of Cadiz",
        "bounds": {"south": 36.4, "north": 42.0, "west": -10.0, "east": -6.0},
        "fetch": {"south": 36.2, "north": 42.35, "west": -10.3, "east": -5.8},
        # one per port of the block (the port files' roads), the Tagus from Cascais road
        # to the town
        "harbours": {
            "oporto-douro": {"south": 41.12, "north": 41.17, "west": -8.71, "east": -8.60},
            "lisbon-tagus": {"south": 38.62, "north": 38.72, "west": -9.45, "east": -9.09},
            "setubal": {"south": 38.46, "north": 38.53, "west": -8.94, "east": -8.85},
            "lagos": {"south": 37.06, "north": 37.12, "west": -8.70, "east": -8.63},
            "faro": {"south": 36.95, "north": 37.03, "west": -7.98, "east": -7.85},
            "cadiz-bay": {"south": 36.45, "north": 36.64, "west": -6.40, "east": -6.18},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised to the chart's datum by the world's mean level, the block's
        # own gauges' since package 89 (1.54 to 2.36 m within the bounds: Cascais 2.00,
        # Huelva 1.96 above LAT). Package 39d's one figure, `fill_mean_level_m: 2.0` (the
        # Instituto Hidrográfico's Zero Hidrográfico, EPSG 10393), was made while the
        # gauges were held and the world's level Le Conquet's 3.98 to 4.38 m; package 93
        # took it out for the rule (docs/dev/TuningNotes.md, packages 39d and 93)
        "fill_to_chart_datum": True,
        # half the block's level-2 tiles are the land of Portugal and Spain, with no water
        # in them: not written (the corridor answers there; the brief's 18 MB a region)
        "skip_dry_tiles": True,
    },
    # package 39e: Madeira and the Western Islands, two regions standing alone in the ocean
    # inside the corridor (spec M6 §26, block 5, widened by decision 44), no other region's
    # tile within a degree of either. Madeira: Funchal and its open road, Porto Santo, the
    # Desertas. The level-2 tiles that meet the bounds span 31.60 to 33.73 N and 17.87 to
    # 15.73 W; the fetch covers them whole (`--check`).
    "madeira": {
        "title": "Madeira, Porto Santo and the Desertas",
        # package 111, the lead's ruling: the bounds to the tiles' own edges (was 32 to 33.5 N,
        # 17.5 to 16 W), so that the island's gauge serves the water its tiles answer
        "bounds": {"south": 31.60001, "north": 33.73333, "west": -17.86666, "east": -15.73334},
        "fetch": {"south": 31.5, "north": 33.85, "west": -17.95, "east": -15.65},
        "harbours": {
            "funchal": {"south": 32.62, "north": 32.66, "west": -16.95, "east": -16.87},
            "porto-santo": {"south": 33.03, "north": 33.07, "west": -16.37, "east": -16.30},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised by the world's mean level (docs/dev/ChartBlocks.md): over the
        # islands the world's tide is the nearest gauge's alone while the block's gauges
        # are held, and the fill stands as high above that tide as above the sea's
        "fill_to_chart_datum": True,
    },
    # package 106a: the Canaries, the seven islands with their channels, Alegranza, the
    # Roque del Este and Lobos; a hair inside the level-2 tile edges (package 104: a bound
    # on an edge takes in a row or a column more; the brief's 27.33 to 29.47 N and 18.29 to
    # 13.17 W were 91 tiles, these 60). Over the coarse layer beside the corridor
    # (`atlantic-south`), which answers the sea about them. The harbours: a level-3 patch
    # for each port's road from EMODnet, no override (no period plan read with its datum:
    # the port files say `datum: unverified`). The tide: the block's seven gauges (TICON,
    # the levels from Puertos del Estado's REDMAR reports), so the fill is raised by its own
    # water, 1.2 to 1.6 m.
    "canaries": {
        "title": "The Canary Islands",
        "bounds": {"south": 27.33334, "north": 29.46666, "west": -18.29332, "east": -13.17334},
        "fetch": {"south": 27.28, "north": 29.52, "west": -18.35, "east": -13.12},
        "harbours": {
            "santa-cruz-de-tenerife": {
                "south": 28.45,
                "north": 28.50,
                "west": -16.26,
                "east": -16.21,
            },
            "orotava": {"south": 28.405, "north": 28.43, "west": -16.57, "east": -16.53},
            "las-palmas": {"south": 28.09, "north": 28.16, "west": -15.44, "east": -15.40},
            "arrecife": {"south": 28.945, "north": 28.975, "west": -13.565, "east": -13.52},
            "santa-cruz-de-la-palma": {
                "south": 28.665,
                "north": 28.695,
                "west": -17.78,
                "east": -17.75,
            },
            "san-sebastian-de-la-gomera": {
                "south": 28.08,
                "north": 28.10,
                "west": -17.12,
                "east": -17.10,
            },
            "cabras": {"south": 28.49, "north": 28.51, "west": -13.87, "east": -13.85},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        "fill_to_chart_datum": True,
    },
    # package 106a: the Salvages, by one level-2 tile (29.89 to 30.32 N, 16.16 to 15.73 W)
    # rather than the Canaries' bound carried up to them (24 tiles and 2.15 MB more): the
    # Great Salvage, the Great and Little Pitons and their reefs. No gauge of their own: by
    # package 104's ruling served by Santa Cruz de Tenerife's and Funchal's.
    "salvages": {
        "title": "The Salvages",
        "bounds": {"south": 29.89334, "north": 30.31999, "west": -16.15999, "east": -15.73334},
        "fetch": {"south": 29.84, "north": 30.37, "west": -16.21, "east": -15.68},
        "harbours": {},
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        "fill_to_chart_datum": True,
    },
    # package 39e: the Western Islands (the Azores), 36.5 to 40 N and 31.5 to 24.5 W: the
    # nine islands, Flores and Corvo at the western bound, Santa Maria and the Formigas at
    # the south-east. The level-2 tiles that meet the bounds span 36.29 to 40.13 N and
    # 31.52 to 24.27 W (153 tiles, most of them the deep sea between the islands).
    "azores": {
        "title": "The Western Islands (the Azores)",
        # package 111, the lead's ruling: the bounds to the tiles' own edges (was 36.5 to 40 N,
        # 31.5 to 24.5 W), so that the islands' gauges serve the water their tiles answer
        "bounds": {"south": 36.29334, "north": 40.13333, "west": -31.51999, "east": -24.26667},
        "fetch": {"south": 36.2, "north": 40.25, "west": -31.6, "east": -24.15},
        "harbours": {
            "angra": {"south": 38.63, "north": 38.67, "west": -27.25, "east": -27.19},
            "ponta-delgada": {"south": 37.72, "north": 37.75, "west": -25.70, "east": -25.63},
            "horta-pico": {"south": 38.50, "north": 38.56, "west": -28.65, "east": -28.50},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        "fill_to_chart_datum": True,
    },
    # package 39f: the Strait, abutting `portugal` (package 39d) at 36.4 N exactly, so that
    # Cadiz and its bay are that block's and Cape Trafalgar this one's. The level-2 tiles
    # that meet the bounds span 35.44 to 36.72 N and 6.77 to 4.64 W; the northern row
    # (36.29 to 36.72 N) west of 5.92 W meets `portugal`'s bounds too, and is the region's
    # that the manifest lists first (the seam rule, `tiles_listed_elsewhere`): built here
    # while `portugal` was not in the manifest, kept as `portugal`'s since its merge (the
    # two tiles 2/130656_-24384 and 2/130656_-22848; the build prints "2 kept").
    "strait": {
        "title": "The Strait, Cape Trafalgar and Cape Spartel to Gibraltar and Ceuta",
        "bounds": {"south": 35.5, "north": 36.4, "west": -6.5, "east": -5.0},
        "fetch": {"south": 35.35, "north": 36.8, "west": -6.85, "east": -4.55},
        "harbours": {
            "gibraltar-algeciras": {"south": 36.04, "north": 36.19, "west": -5.46, "east": -5.33},
            "tarifa": {"south": 35.995, "north": 36.02, "west": -5.62, "east": -5.595},
            "ceuta": {"south": 35.88, "north": 35.91, "west": -5.33, "east": -5.28},
            "tangier": {"south": 35.77, "north": 35.80, "west": -5.83, "east": -5.78},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised by the world's mean level, NOT by the block's own
        # (`fill_mean_level_m` tried at the merge with 39d and refused): over the Strait the
        # world's tide is the nearest far gauge's alone, Le Conquet's (mean level 3.98 m,
        # high water springs some 7 m above the datum), while the block's gauges are held,
        # so the land must stand above that high water; and the Strait's shore where
        # EMODnet has nothing is GEBCO's mixed cells of the shore itself, not estuaries:
        # raised by 0.6 m (the Strait's own level, judgement from its gauges) Tarifa's
        # island, the capes and 25 marks of the land fell in the water. When the gauges
        # are blended the recipe takes the key and the region is rebuilt
        # (docs/dev/TuningNotes.md, package 39f)
        "fill_to_chart_datum": True,
        # one level-2 tile of the block is all land (36.29 to 36.72 N, 5.92 to 5.49 W, the
        # hills of Medina Sidonia): computed for the field, not written, the corridor's
        "skip_dry_tiles": True,
    },
    # package 79b: the Channel's east block, the Wight to Dunkirk, abutting `channel-mid`
    # (package 39a) at 1 W exactly. The level-2 tiles that meet the bounds span 48.67 to
    # 51.65 N and 1.23 W to 2.61 E; the western column (1.23 to 0.80 W) from 48.67 to
    # 51.23 N is channel-mid's (the seam rule, `tiles_listed_elsewhere`): computed with
    # the block, so that the field knows the Wight's and Portsmouth's shores, and not
    # written. Spithead and Poole lie in channel-mid's bounds, where it lists no level-3
    # tile: their patches and marks are this block's, as Dartmouth's were 39a's (the
    # bounds' check takes a harbour's box as the block's). Poole's level-3 tiles reach
    # 2.08 W, so the fetch box does too (`--check`).
    "channel-east": {
        "title": "The Channel east, the Wight and Spithead to the Downs, Dover and Dunkirk",
        "bounds": {"south": 49.0, "north": 51.5, "west": -1.0, "east": 2.5},
        "fetch": {"south": 48.55, "north": 51.75, "west": -2.15, "east": 2.75},
        "harbours": {
            "spithead": {"south": 50.66, "north": 50.86, "west": -1.24, "east": -1.02},
            "poole": {"south": 50.63, "north": 50.73, "west": -2.05, "east": -1.90},
            "downs": {"south": 51.15, "north": 51.35, "west": 1.37, "east": 1.62},
            "dover": {"south": 51.08, "north": 51.14, "west": 1.27, "east": 1.38},
            "le-havre": {"south": 49.38, "north": 49.52, "west": 0.0, "east": 0.30},
            "boulogne": {"south": 50.70, "north": 50.76, "west": 1.53, "east": 1.62},
            "calais": {"south": 50.94, "north": 51.00, "west": 1.78, "east": 1.90},
            "dunkirk": {"south": 51.02, "north": 51.10, "west": 2.20, "east": 2.42},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised to the chart's datum by the world's mean level: Dover is
        # among the eleven gauges, so over this block the world's tide is the coast's own
        # blend and not a far gauge's (docs/dev/ChartBlocks.md, "GEBCO's fill")
        "fill_to_chart_datum": True,
    },
    # package 79c: the Mediterranean's west, the Strait's east bound to Cape Palos and
    # Cartagena, and Barbary from Ceuta's east to Oran, abutting `strait` (package 39f) at
    # 5 W exactly and `balearics` (below) at 0.05 E: the block was one region of 57.5 MB,
    # past the brief's 40, and the lead ruled it two (docs/dev/TuningNotes.md, package 79c,
    # step 1). The level-2 tiles that meet the bounds span 34.59 to 40.56 N and 5.07 W to
    # 0.05 E (14 rows, 12 columns); the western column (5.07 to 4.64 W) from 35.44 to
    # 36.72 N is strait's (the seam rule, `tiles_listed_elsewhere`): computed with the
    # block, so that the field knows Ceuta's and Gibraltar's shores, and not written. The
    # eastern column (0.37 W to 0.05 E) meets `balearics`' bounds too and is this
    # region's, built first. The coast north of Cape Palos (Alicante, Valencia) lies within
    # the box and is tiles without marks: a later block's.
    "mediterranean-west": {
        "title": "The Mediterranean west, the Strait to Cartagena and Barbary to Oran",
        "bounds": {"south": 35.0, "north": 40.5, "west": -5.0, "east": 0.05},
        "fetch": {"south": 34.45, "north": 40.7, "west": -5.2, "east": 0.2},
        "harbours": {
            "malaga": {"south": 36.62, "north": 36.76, "west": -4.50, "east": -4.33},
            "almeria": {"south": 36.77, "north": 36.86, "west": -2.52, "east": -2.40},
            "cartagena": {"south": 37.53, "north": 37.62, "west": -1.05, "east": -0.92},
            "oran": {"south": 35.69, "north": 35.76, "west": -0.74, "east": -0.60},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised by the world's mean level, as the Strait's is: the block's
        # gauges are held, so over the Mediterranean the world's tide is a far gauge's
        # (docs/dev/ChartBlocks.md, "GEBCO's fill", package 39f), and the land must stand
        # above that tide's high water
        "fill_to_chart_datum": True,
    },
    # package 79c: the Balearics and the Barbary coast from Oran's east to Algiers and on to
    # 4.5 E, the block's second region by the lead's ruling, abutting `mediterranean-west`
    # at 0.05 E. The level-2 tiles that meet the bounds span 34.59 to 40.56 N and 0.37 W to
    # 4.75 E (14 rows, 12 columns); the western column (0.37 W to 0.05 E) is
    # mediterranean-west's (the seam rule): computed with the block and not written. The
    # Algerian coast east of 4.5 E is a later block's.
    "balearics": {
        "title": "The Balearics, and Barbary from Mostaganem to Algiers",
        # package 89: the north bound at the tiles' edge, 40.56 N, where the Gulf of Lion's
        # begins (40.5 before, the strip between answering to no block's tide; no tile moved)
        "bounds": {"south": 35.0, "north": 40.56, "west": 0.05, "east": 4.5},
        "fetch": {"south": 34.45, "north": 40.7, "west": -0.5, "east": 4.9},
        "harbours": {
            "palma": {"south": 39.48, "north": 39.59, "west": 2.55, "east": 2.75},
            "port-mahon": {"south": 39.85, "north": 39.91, "west": 4.24, "east": 4.33},
            "ivica": {"south": 38.86, "north": 38.93, "west": 1.38, "east": 1.50},
            "algiers": {"south": 36.75, "north": 36.82, "west": 3.02, "east": 3.12},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # as mediterranean-west's: the world's mean level, the block's gauges held
        "fill_to_chart_datum": True,
    },
    # package 79d: the Gulf of Lion, the Roussillon to Nice and Villefranche (the lead's
    # ruling on step 1: the Gulf split at the column edge 7.73 E, its east part the region
    # `ligurian-sea`). The level-2 tiles that meet the bounds span 40.56 to 44.83 N and
    # 2.61 to 7.73 E (120 tiles, 12 columns by 10 rows). The south bound is the row edge
    # 40.56 N (the ruling's second item), where `balearics` (package 79c) ends: the two
    # blocks' tiles meet at that row, so that no open water between them answers nothing
    # (Mahon to Toulon sails through it). The east bound stops short of the column edge
    # 7.7333 E so that the column beyond is `ligurian-sea`'s, the seam between the two.
    "gulf-of-lion": {
        "title": "The Gulf of Lion, the Roussillon and Provence to Nice and Villefranche",
        # package 111, the lead's ruling: the east bound at its column's edge (7.73333 E,
        # within it; was 7.73), meeting the Ligurian sea's west (7.73334 E)
        "bounds": {"south": 40.56, "north": 44.5, "west": 3.0, "east": 7.73333},
        "fetch": {"south": 40.45, "north": 44.95, "west": 2.5, "east": 7.85},
        "harbours": {
            "toulon": {"south": 43.02, "north": 43.13, "west": 5.85, "east": 6.05},
            "marseille": {"south": 43.25, "north": 43.33, "west": 5.27, "east": 5.39},
            "hyeres": {"south": 42.98, "north": 43.12, "west": 6.12, "east": 6.42},
            "villefranche": {"south": 43.67, "north": 43.72, "west": 7.28, "east": 7.35},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised by the world's mean level, as the Strait's: the block's gauges
        # are held, so the world's tide over it is the nearest far gauge's (the build prints
        # the figures) and the land must stand above that tide's high water
        "fill_to_chart_datum": True,
    },
    # package 79d: the Ligurian sea and Corsica, Genoa to Leghorn, the Tuscan islands and
    # Elba, Corsica whole and the Maddalena with Agincourt Sound (the Gulf's east part by
    # the lead's ruling). The level-2 tiles that meet the bounds span 40.99 to 44.83 N and
    # 7.73 to 11.15 E (72 tiles, 8 columns by 9 rows); the west column abuts
    # `gulf-of-lion`'s at 7.73 E. The south row (40.99 to 41.41 N) holds the Maddalena and
    # Sardinia's north shore; `tyrrhenian`, built after, meets these tiles and keeps them
    # this block's (the boundary at the row edge 40.99 N west of 11.15 E).
    "ligurian-sea": {
        "title": "The Ligurian sea, Genoa and Leghorn, Elba, Corsica and the Maddalena",
        # package 111, the lead's ruling: the west bound at its column's edge (7.73334 E,
        # within it; was 7.74), meeting the Gulf's east, and the east bound at its tiles'
        # edge (11.1466 E, as the coast of Tunis's; was 11.0)
        "bounds": {"south": 41.0, "north": 44.5, "west": 7.73334, "east": 11.1466},
        "fetch": {"south": 40.85, "north": 44.95, "west": 2.5, "east": 11.3},
        "harbours": {
            "genoa": {"south": 44.38, "north": 44.43, "west": 8.86, "east": 8.96},
            "leghorn": {"south": 43.50, "north": 43.60, "west": 10.20, "east": 10.33},
            "porto-ferrajo": {"south": 42.79, "north": 42.84, "west": 10.29, "east": 10.36},
            "san-fiorenzo": {"south": 42.66, "north": 42.75, "west": 9.24, "east": 9.33},
            "ajaccio": {"south": 41.85, "north": 41.94, "west": 8.68, "east": 8.80},
            # package 93, the lead's ruling of 2026-10-30: EMODnet has no sounding over the
            # shores of the islands about the Sound, and GEBCO's fifteen seconds smear them
            # three to six metres under mean sea level; the eleven's raise (6.83 m) stood
            # them up as land, the block's own water (0.53 m) lays them under and opens a
            # harbour the real islands close. The patch keeps the eleven's raise within its
            # box until a sheet is read with its datum (Ryves's survey of 1802 as the
            # Admiralty engraved it, Smyth's of the 1820s, or the Derrotero's plan)
            "agincourt-sound": {
                "south": 41.17,
                "north": 41.27,
                "west": 9.36,
                "east": 9.48,
                "fill_raise": "eleven",
            },
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # as gulf-of-lion's (the fetch box the first build's, which covers the tiles whole)
        "fill_to_chart_datum": True,
    },
    # package 79d: the Tyrrhenian, Sardinia south of 40.99 N, the Roman coast from Monte
    # Argentario by Civita Vecchia and the Tiber to Gaeta and the Pontine islands, the bay of
    # Naples and south to Cape Palinuro. The level-2 tiles that meet the bounds span 38.43 to
    # 42.69 N and 7.73 to 15.84 E (190 tiles, 19 columns by 10 rows); the 32 of them north of
    # the row edge 40.99 N and west of the column edge 11.15 E are `ligurian-sea`'s (the
    # Maddalena, Corsica's south, Elba and the Tuscan coast), kept so by the seam rule ("32
    # kept"): the boundary between the two regions. The north-east corner reaches the
    # Adriatic's shore about Ortona and Pescara, a later block's water in this block's tiles;
    # the south row (38.43 to 38.85 N) holds the sea north of the Lipari islands, which with
    # Sicily and the Strait of Messina are a later block.
    "tyrrhenian": {
        "title": "The Tyrrhenian, Sardinia, Civita Vecchia, Gaeta and the bay of Naples",
        "bounds": {"south": 38.5, "north": 42.5, "west": 8.0, "east": 15.83999},
        "fetch": {"south": 38.3, "north": 42.85, "west": 7.6, "east": 16.0},
        "harbours": {
            "cagliari": {"south": 39.14, "north": 39.23, "west": 9.05, "east": 9.18},
            "alghero": {"south": 40.53, "north": 40.62, "west": 8.18, "east": 8.33},
            "civita-vecchia": {"south": 42.06, "north": 42.11, "west": 11.75, "east": 11.81},
            "gaeta": {"south": 41.19, "north": 41.24, "west": 13.54, "east": 13.61},
            "naples": {"south": 40.78, "north": 40.87, "west": 14.17, "east": 14.30},
            "ponza": {"south": 40.88, "north": 40.93, "west": 12.93, "east": 12.98},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        "fill_to_chart_datum": True,
    },
    # package 101: the Catalan coast, the hole in the chart north of `balearics` and west of
    # `gulf-of-lion` closed: the main from the Alfaques by the Ebro's delta, Tarragona and
    # Barcelona to Blanes and Tossa. The south bound is `balearics`' north bound exactly
    # (40.56 N, the row edge: its tiles end there), the east bound `gulf-of-lion`'s west
    # bound exactly (3.0 E). The level-2 tiles that meet the bounds span 40.56 to 42.27 N
    # and 0.05 to 3.04 E (4 rows, 7 columns); the east column (2.61 to 3.04 E) is
    # gulf-of-lion's (the seam rule, `tiles_listed_elsewhere`): computed with the block,
    # so that the field knows the shore from Blanes to Tossa, and not written ("4 kept").
    # East of 1 W no corridor lies under the block, so every other tile is written, land
    # and sea alike (package 79c's finding). The west bound on the land (0.3 E, inside the
    # column from 0.05 E: the Ebro to Amposta and Tortosa held), the north on the land
    # (41.9 N, inside the row to 42.27 N: Montseny and Montserrat held).
    "catalan-coast": {
        "title": "The Catalan coast, the Alfaques and the Ebro to Tarragona, Barcelona and Blanes",
        "bounds": {"south": 40.56, "north": 41.9, "west": 0.3, "east": 3.0},
        "fetch": {"south": 40.45, "north": 42.4, "west": -0.05, "east": 3.15},
        "harbours": {
            "barcelona": {"south": 41.33, "north": 41.42, "west": 2.12, "east": 2.24},
            "tarragona": {"south": 41.03, "north": 41.14, "west": 1.09, "east": 1.28},
            # the Alfaques and the Ebro's delta whole: EMODnet has no sounding over the
            # delta's land and lagoons, and GEBCO's fifteen seconds lay that flat ground
            # under mean sea level, so that the block's own water (0.2 m) floods it from
            # Amposta to the Fangal (the first build's sweep: 34,401 cells, the ten largest
            # all here). Package 93's rule for a shore the grid smears: the patch keeps the
            # eleven's raise within its box until a sheet is read with its datum (Tofino's
            # 'Carta esferica desde Cabo Oropesa a Cabo de Creux' of 1786 is too small a
            # scale; Heather's 'Le Sofa Bay' of 1814 is the plan wanted, under its licence)
            "alfaques": {
                "south": 40.56,
                "north": 40.83,
                "west": 0.55,
                "east": 0.92,
                "fill_raise": "eleven",
            },
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised by the world's mean level, the rule's (`mean_level_grid`):
        # the block's own gauges within its bounds once they are read (Barcelona's and
        # Tarragona's), the land standing above that tide's high water
        "fill_to_chart_datum": True,
    },
    # package 104: the Sardinian sea, the open water between Minorca and Sardinia, and the
    # Algerian coast from Cape Carbon by Bougie, Djidjelli, the Seven Capes, Collo and Stora
    # to Bona and Cape Rosa. The hole as the lead measured it is shaped like an L; this is
    # its upright, `tunis-coast` its foot. The west bound is `balearics`' east bound exactly
    # (4.5 E: its column 4.32 to 4.75 E stays balearics' by the seam rule, "10 kept"), the
    # north `gulf-of-lion`'s south bound and row edge (40.56 N: `tiles_over` starts on it,
    # so no row of the Gulf's is taken in), the east `tyrrhenian`'s west bound exactly (8.0
    # E: the column 7.73 to 8.16 E is the Tyrrhenian's north of the row edge 38.4267 N, "5
    # kept", and this block's south of it, where the Tyrrhenian's tiles end). The south
    # bound lies 0.7 m north of the row edge 36.2933 N (36.29333...: a bound below the edge,
    # as the brief's 36.2933 is by 3.7 m, takes in the row beneath, all land),
    # on the land behind the Kabyle coast. The level-2 tiles that meet the bounds span
    # 36.29 to 40.56 N and 4.32 to 8.16 E (10 rows, 9 columns, 75 the block's own). East of
    # 1 W no corridor lies under the regions, so every tile is written.
    "sardinian-sea": {
        "title": "The Sardinian sea, and Barbary from Bougie by Collo and Stora to Bona",
        "bounds": {"south": 36.29334, "north": 40.56, "west": 4.5, "east": 8.0},
        "fetch": {"south": 36.15, "north": 40.7, "west": 4.2, "east": 8.3},
        "harbours": {
            "bougie": {"south": 36.70, "north": 36.80, "west": 5.02, "east": 5.14},
            "djidjelli": {"south": 36.78, "north": 36.86, "west": 5.70, "east": 5.82},
            "collo": {"south": 36.96, "north": 37.04, "west": 6.52, "east": 6.62},
            "stora": {"south": 36.86, "north": 36.95, "west": 6.83, "east": 6.95},
            "bona": {"south": 36.84, "north": 36.98, "west": 7.72, "east": 7.84},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised by the world's mean level, the rule's (`mean_level_grid`)
        "fill_to_chart_datum": True,
    },
    # package 104: the coast from La Calle by Tabarka, the Galita, Cape Blanc and Bizerta
    # to Porto Farina, the Gulf of Tunis with La Goletta, and Cape Bon with the Skerki bank:
    # the foot of the L. The north bound is `tyrrhenian`'s south bound exactly (38.5 N: the
    # row 38.43 to 38.85 N is the Tyrrhenian's, "8 kept"), the west `sardinian-sea`'s east
    # bound (8.0 E: the column 7.73 to 8.16 E south of 38.43 N is the Sardinian sea's,
    # built first, "5 kept" more). The south bound as the Sardinian sea's, 0.7 m inside the
    # row edge; the east bound 7 m inside the column edge 11.14667 E (a bound on the edge
    # takes in the column beyond it, package 79d's finding), east of Cape Bon. The level-2
    # tiles that meet the bounds span 36.29 to 38.85 N and 7.73 to 11.15 E (6 rows, 8
    # columns, 35 the block's own). Everything south of 38.43 N and east of 11.15 E (the
    # Sicilian channel, Pantellaria, Sicily's south and west) is a later block's.
    "tunis-coast": {
        "title": "The coast of Tunis, La Calle and Tabarka to Bizerta, the Goletta and Cape Bon",
        "bounds": {"south": 36.29334, "north": 38.5, "west": 8.0, "east": 11.1466},
        "fetch": {"south": 36.15, "north": 38.95, "west": 7.6, "east": 11.3},
        "harbours": {
            "la-calle": {"south": 36.87, "north": 36.93, "west": 8.40, "east": 8.48},
            "tabarka": {"south": 36.93, "north": 37.00, "west": 8.72, "east": 8.80},
            "bizerta": {"south": 37.15, "north": 37.32, "west": 9.78, "east": 9.95},
            "porto-farina": {"south": 37.10, "north": 37.20, "west": 10.12, "east": 10.28},
            "la-goletta": {"south": 36.76, "north": 36.87, "west": 10.17, "east": 10.38},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # as sardinian-sea's
        "fill_to_chart_datum": True,
    },
    # package 105: Sicily and Malta, the chart south of 38.5 N and east of Cape Bon: all
    # Sicily with the Egadi, Lipari and Vulcano, the Sicilian channel with Pantellaria,
    # Linosa and Lampedusa, Malta and Gozo, the Faro of Messina and Calabria's toe to Cape
    # Spartivento. The north bound is `tyrrhenian`'s south bound exactly (38.5 N: the row
    # 38.43 to 38.85 N is the Tyrrhenian's west of 15.84 E, "12 kept", and this block's
    # east of it), the west `tunis-coast`'s east bound exactly (11.1466 E, 7 m inside the
    # column edge 11.14667: the column 10.72 to 11.15 E is the coast of Tunis's from 36.29 N
    # to 38.43 N, "5 kept", and this block's south of 36.29 N, where nobody's tiles were,
    # three tiles of the gulf of Hammamet outside the bounds). The south bound 0.7 m inside
    # the row edge 35.01333 N, the east 4 m inside the column edge 16.69333 E (package 104's
    # finding: a bound past an edge takes in a row or a column more). The level-2 tiles that
    # meet the bounds span 35.01 to 38.85 N and 10.72 to 16.69 E (9 rows, 14 columns, 109
    # the block's own).
    "sicily": {
        "title": "Sicily and Malta, the Faro of Messina, the Sicilian channel and the islands",
        "bounds": {"south": 35.01334, "north": 38.5, "west": 11.1466, "east": 16.69332},
        "fetch": {"south": 34.95, "north": 38.95, "west": 10.65, "east": 16.75},
        "harbours": {
            # step 2: Malta, eastern Sicily and the Strait (the boxes JUDGEMENT from the
            # modern map, each round the road, the harbour and its approach)
            "valletta": {"south": 35.875, "north": 35.915, "west": 14.48, "east": 14.54},
            "marsaxlokk": {"south": 35.81, "north": 35.85, "west": 14.53, "east": 14.58},
            "st-pauls-bay": {"south": 35.93, "north": 35.97, "west": 14.38, "east": 14.43},
            "gozo-mgarr": {"south": 36.01, "north": 36.04, "west": 14.28, "east": 14.32},
            "syracuse": {"south": 37.03, "north": 37.09, "west": 15.25, "east": 15.31},
            "augusta": {"south": 37.17, "north": 37.26, "west": 15.17, "east": 15.26},
            "catania": {"south": 37.47, "north": 37.52, "west": 15.07, "east": 15.12},
            "faro": {"south": 38.08, "north": 38.29, "west": 15.54, "east": 15.73},
            "milazzo": {"south": 38.19, "north": 38.28, "west": 15.21, "east": 15.27},
            # step 3: the west, the south coast and the islands
            "palermo": {"south": 38.10, "north": 38.15, "west": 13.34, "east": 13.40},
            "trapani": {"south": 37.91, "north": 38.04, "west": 12.30, "east": 12.53},
            "marsala": {"south": 37.77, "north": 37.82, "west": 12.41, "east": 12.46},
            "sciacca": {"south": 37.49, "north": 37.52, "west": 13.06, "east": 13.10},
            "girgenti": {"south": 37.27, "north": 37.30, "west": 13.51, "east": 13.55},
            "licata": {"south": 37.08, "north": 37.11, "west": 13.92, "east": 13.96},
            "terranova": {"south": 37.05, "north": 37.08, "west": 14.23, "east": 14.27},
            "passaro": {"south": 36.67, "north": 36.71, "west": 15.11, "east": 15.16},
            "lipari": {"south": 38.36, "north": 38.49, "west": 14.93, "east": 15.00},
            "pantellaria": {"south": 36.82, "north": 36.85, "west": 11.92, "east": 11.96},
            "lampedusa": {"south": 35.49, "north": 35.52, "west": 12.59, "east": 12.63},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        # GEBCO's fill raised by the world's mean level, the rule's (`mean_level_grid`):
        # the block's gauges (decided before the build, the lead's ruling of 2026-11-11)
        "fill_to_chart_datum": True,
    },
    # package 106b: Morocco's Atlantic coast, Cape Spartel to Cape Juby, as four regions
    # (the chart session's ruling on the measure: the coast runs diagonally, and one box a
    # region held a triangle of open sea; four boxes split at the row edges 34.16 N, 31.6 N
    # and 29.46666 N hold the coast and two tile columns seaward, about forty miles). The
    # open sea west of their bounds is the coarse layers' (the corridor north of 31.9 N,
    # `atlantic-south` south of it). Each bound a hair inside its tile edge, or on a
    # neighbour's: `morocco-larache`'s north is the Strait's 35.5 N (its tiles of the row
    # 35.44 to 35.87 N east of 6.77 W are the Strait's, "2 kept"), `morocco-noun`'s west the
    # Canaries' east (13.17334 W; their column 13.6 to 13.17 W is theirs, "5 kept"), and
    # `morocco-mogador`'s south `morocco-noun`'s north (29.46666 N; the row below is the
    # Noun's, built first). The harbours: a level-3 patch for each port's road from EMODnet,
    # no override (no period plan read with its datum: the port files say `datum:
    # unverified`). The tide: no gauge on the coast; by the rule for a block with none the
    # Atlantic neighbours' nearest serve it (Cadiz and Huelva the northern two, Arrecife and
    # Puerto de Cabras the southern), so the fill is raised by that water. The dry tiles are
    # skipped where a coarse layer answers; `morocco-sallee`, whose southern row east of
    # 9.34 W no layer holds, writes every tile.
    "morocco-larache": {
        "title": "Morocco's Atlantic coast north: Cape Spartel to Mamora, Arzila and Larache",
        "bounds": {"south": 34.16, "north": 35.5, "west": -7.62666, "east": -5.92001},
        # the measure's fetch over the northern half (the tiles 34.16 to 35.87 N, 7.63 to
        # 5.92 W lie within it)
        "fetch": {"south": 31.5, "north": 35.97, "west": -10.72, "east": -5.82},
        "harbours": {
            "larache": {"south": 35.17, "north": 35.23, "west": -6.20, "east": -6.13},
            "mamora": {"south": 34.24, "north": 34.29, "west": -6.72, "east": -6.64},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        "fill_to_chart_datum": True,
        "skip_dry_tiles": True,
    },
    "morocco-sallee": {
        "title": "Morocco's Atlantic coast: Sallee and Rabat to Cape Cantin and Safi",
        "bounds": {"south": 31.6, "north": 34.16, "west": -10.61332, "east": -6.34668},
        "fetch": {"south": 31.5, "north": 35.97, "west": -10.72, "east": -5.82},
        "harbours": {
            "sallee-rabat": {"south": 34.01, "north": 34.06, "west": -6.88, "east": -6.80},
            "fedala": {"south": 33.69, "north": 33.73, "west": -7.43, "east": -7.36},
            "dar-el-beida": {"south": 33.59, "north": 33.63, "west": -7.66, "east": -7.58},
            "mazagan": {"south": 33.23, "north": 33.28, "west": -8.55, "east": -8.48},
            "safi": {"south": 32.28, "north": 32.33, "west": -9.29, "east": -9.22},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        "fill_to_chart_datum": True,
        # every tile written: its row 31.6 to 32.03 N east of 9.34 W lies under no coarse
        # layer (the corridor's data begins at 31.9 N, `atlantic-south` ends at 9.34 W),
        # and the world's level is not committed, so a dry tile left out there answers
        # nothing (package 79b's rule)
    },
    "morocco-mogador": {
        "title": "Morocco's Atlantic coast: Mogador, Cape Ghir and Santa Cruz of Agadir",
        "bounds": {"south": 29.46666, "north": 31.6, "west": -11.03999, "east": -9.33334},
        "fetch": {"south": 27.23, "north": 31.7, "west": -13.7, "east": -9.23},
        "harbours": {
            "mogador": {"south": 31.48, "north": 31.53, "west": -9.81, "east": -9.75},
            "agadir": {"south": 30.39, "north": 30.45, "west": -9.68, "east": -9.59},
        },
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        "fill_to_chart_datum": True,
        "skip_dry_tiles": True,
    },
    "morocco-noun": {
        "title": "Morocco's Atlantic coast south: the Sus and the Wad Noun to Cape Juby",
        "bounds": {"south": 27.33334, "north": 29.46666, "west": -13.17334, "east": -9.33334},
        "fetch": {"south": 27.23, "north": 31.7, "west": -13.7, "east": -9.23},
        "harbours": {},
        "sources": ["emodnet_dtm_2024", "gebco_2025"],
        "fill_to_chart_datum": True,
        "skip_dry_tiles": True,
    },
}

# The corridor (spec M6 §26; package 38; the owner's ruling 5): level 1 from GEBCO over
# the voyage's whole water, 32 N to 51 N and 20 W to 1 W at 30", built by `--corridor`
# and COMMITTED under `tiles/1/<name>/` (the one level-1 folder git keeps: .gitignore),
# so that a clone plays the voyage where no region is built yet. The recipe's form is a
# region's less the harbours: the bounds, the fetch box, the datum (mean sea level, as
# the level has it: GEBCO's own) and the source.
CORRIDORS: dict[str, dict[str, Any]] = {
    "atlantic-corridor": {
        "title": "The corridor: the Western Approaches, Biscay and the Iberian coast to Madeira",
        "level": 1,
        "bounds": {"south": 32.0, "north": 51.0, "west": -32.0, "east": -1.0},
        "fetch": {"south": 31.9, "north": 51.1, "west": -32.1, "east": -0.9},
        "datum": "mean sea level",
        "source": "gebco_2025",
        "folder": "tiles/1/atlantic-corridor",
    },
    # package 106a: the ocean carried south to the Canaries' own row of the level-1 grid
    # (25.2 to 29.47 N), from 22.13 W (Hierro's west point is 18.16 W) to the African
    # coast, and the water between 29.47 and 31.9 N that the corridor's south row holds as
    # NODATA (beyond its fetch): the Salvages and the passage from Madeira. A second layer
    # BESIDE the first (`beside`), not the first widened: widening rewrote every one of the
    # corridor's 48 tiles (its distance field is taken at the block's middle latitude, and
    # its half-metre ties broke the other way; docs/dev/TuningNotes.md, 106a). A tile whose
    # name the first lists is written in this layer's own folder, NODATA wherever the
    # first's committed tile has data, and the runtime fills the first's NODATA from it
    # (`chart.Level`); where the first answers, it answers alone. The north bound is where
    # the first's data begins (its fetch's south, 31.9 N), below Madeira's south bound, so
    # that the tide's open edges (`tide.charted_bounds`) see no charted water beyond it.
    # The fetch reaches 33.8 N so that the field knows Madeira's and Morocco's shores.
    "atlantic-south": {
        "title": "The ocean south: from Madeira to the Canaries and the African coast",
        "level": 1,
        "bounds": {"south": 25.2001, "north": 31.9, "west": -22.13, "east": -9.34},
        "fetch": {"south": 25.1, "north": 33.83, "west": -22.23, "east": -9.23},
        "datum": "mean sea level",
        "source": "gebco_2025",
        "folder": "tiles/1/atlantic-south",
        "beside": "atlantic-corridor",
    },
    # package 112: the ocean carried south from the Canaries' row to the Cape Verde
    # Islands' (12.4 to 25.2 N), from the column from 26.4 W (Santo Antao's west point is
    # 25.36 W) to the African coast; it shares no tile with the layers before it
    "atlantic-verde": {
        "title": "The ocean south: the Canaries' row to the Cape Verde Islands",
        "level": 1,
        "bounds": {"south": 12.4001, "north": 25.1999, "west": -26.3999, "east": -9.34},
        "fetch": {"south": 12.3, "north": 25.3, "west": -26.5, "east": -9.23},
        "datum": "mean sea level",
        "source": "gebco_2025",
        "folder": "tiles/1/atlantic-verde",
        "beside": "atlantic-south",
    },
}

# The tide's regions (package 94): bounds and no tiles, for the gauges' membership alone
# (`freesail/world/tide.py`'s `region_bounds`: a gauge's `block:` names a region of the
# chart or one of these). The build builds nothing of them and writes them into the
# manifest whole at every build, so that a region's rebuild keeps them. `solent`: the
# Solent, Spithead and Poole bay, for Bournemouth's and Portsmouth's gauges (package 39a's,
# held until package 94), the bounds judgement from the gauges' places and the Wight's
# shores: from 2.2 W (St Alban's Head's west, Bournemouth twelve miles inside) to 1 W
# (the Channel east's bound), and from 50.62 N (south of the Wight's north shore and of
# the Needles, Spithead nine miles inside; north of 50.6 N, where truth 7-282 holds the
# eleven's water a mile west of 1 W) to 51 N (channel-mid's north bound).
TIDE_REGIONS: dict[str, dict[str, Any]] = {
    "solent": {
        "title": "The Solent, Spithead and Poole bay: a tide region, no tiles",
        "bounds": {"south": 50.62, "north": 51.0, "west": -2.2, "east": -1.0},
    },
    # package 105: the three tiles of sicily's west column south of tunis-coast's bounds
    # (the gulf of Hammamet and the Sahel to Monastir), which no region's bounds hold, read
    # the block's own six gauges (the lead's note of 2026-11-13, after package 111's audit)
    "gulf-of-hammamet": {
        "title": "The gulf of Hammamet and the Sahel to Monastir: a tide region, no tiles",
        "bounds": {"south": 35.01334, "north": 36.29334, "west": 10.72, "east": 11.1466},
    },
    # package 105: the strip of sicily's top tile row north of its bounds and east of
    # tyrrhenian's last column, which no region's bounds hold, likewise
    "calabria-north": {
        "title": "Calabria from Pizzo to the gulf of Squillace: a tide region, no tiles",
        "bounds": {"south": 38.5, "north": 38.85333, "west": 15.84, "east": 16.69332},
    },
    # package 111, the lead's ruling: the sea west of the Asinara, the piece of the
    # Tyrrhenian's tiles west of its bound (8 E) between the Sardinian sea's north bound
    # (40.56 N) and the Ligurian sea's south (41 N), east of the Gulf's (7.73334 E), which no
    # region's bounds hold; served by Porto Torres and Carloforte, so that its tide is the
    # sea's and not the eleven's (Saint-Malo's M2 of 3.7 m there before)
    "asinara-west": {
        "title": "The sea west of the Asinara: a tide region, no tiles",
        "bounds": {"south": 40.56, "north": 41.0, "west": 7.73334, "east": 8.0},
    },
}

# The charts (spec M6 §26; package 38): each names the regions it holds, in the order
# their features are indexed and their coasts drawn, and the corridor under them. A
# region named here and not yet built is left out of the manifest's chart with a note;
# a block adds its region here when its tiles are built (docs/dev/ChartBlocks.md).
CHARTS: dict[str, dict[str, Any]] = {
    "atlantic-east": {
        "title": (
            "The Channel, Biscay and the Iberian coast to Madeira, the Strait, the "
            "Mediterranean west and the Balearics, the Catalan coast, the Gulf of Lion and "
            "the Tyrrhenian, the Sardinian sea and the coast of Tunis"
        ),
        "regions": [
            "channel-west",
            "channel-mid",
            "channel-east",  # package 79b
            "biscay-north",
            "biscay-south",  # package 39c
            "portugal",  # package 39d
            # package 39e: the islands, after the coast's blocks
            "madeira",
            "azores",
            # package 39f: the Strait, the voyage's last (its own line, so that the four
            # blocks' additions merge as lines)
            "strait",
            # package 79c: the Mediterranean west in two regions (the lead's ruling)
            "mediterranean-west",
            "balearics",
            # package 79d: the Gulf of Lion and the Tyrrhenian, the Mediterranean's north
            "gulf-of-lion",
            "ligurian-sea",
            "tyrrhenian",
            # package 101: the Catalan coast, the hole between the Balearics and the Gulf
            "catalan-coast",
            # package 104: the Sardinian sea and the coast of Tunis, the L-shaped hole
            "sardinian-sea",
            "tunis-coast",
            # package 105: Sicily and Malta
            "sicily",
            # package 106a: the Canaries and the Salvages, over the ocean carried south
            "canaries",
            "salvages",
            # package 106b: Morocco's Atlantic coast, north to south
            "morocco-larache",
            "morocco-sallee",
            "morocco-mogador",
            "morocco-noun",
        ],
        # package 112: the coarse layers as one ordered list (freesail/world/chart.py): at
        # each level the first that lists a tile answers in it, a later one filling only
        # its NODATA (the corridor, then 106a's layer beside it, then the ocean south to
        # the Cape Verde Islands); the Mediterranean's layers come with the seas (its step
        # 3: laid now, their bounds made the Gulf of Lion's and Biscay's edges open to the
        # eleven's taper, the chart session's ruling of 2026-11-14)
        "layers": ["atlantic-corridor", "atlantic-south", "atlantic-verde"],
    },
}

# Level 0 (package 112, the lead's ruling of 2026-11-13): the Atlantic and the
# Mediterranean, 70 S to 75 N and 100 W to 40 E, COMMITTED under tiles/0/ (63 tiles, about
# 11 MB); the rest of the world is not. Each tile is the GEBCO cells of its own place
# decimated and clipped, nothing read across a tile's edge (no distance field at this
# level), so widening the box to the globe later writes the other tiles and moves no tile
# laid now (measured: the 63 tiles of the box byte for byte the world's build's).
WORLD = {"level": 0, "south": -70.0, "north": 75.0, "west": -100.0, "east": 40.0}
ATLANTIC = {"level": 1, "south": -60.0, "north": 70.0, "west": -100.0, "east": 20.0}

# A corridor tile's blocks of cells whose shoalest sounding is kept beside the tile's
# (package 38): 32 cells of 30" are about 30 km, so the grounding check's short-circuit
# holds over the open sea of a tile that holds a coast somewhere in its four degrees.
CORRIDOR_MIN_BLOCK = 32

# The shore swept for GEBCO's fill (spec M5 §33 item 16; package 38): where EMODnet has
# no value and GEBCO's fill under it reads water shallower than this, the cell may be a
# town or a rock the fifteen-second cell straddled (Roscoff's town read a metre of water
# in package 35b). The sweep prints the places, clustered by this many degrees.
FILL_SWEEP_SHALLOW_M = 3.0
FILL_SWEEP_CELL_DEG = 0.05
# The references' form (docs/references/README.md, "How to cite in data files"): a work
# and its year ("White 1835, 'Coast of England', p. 16"), or one of the named modern
# references the Channel's file uses; a source in neither form is printed by the check.
REFERENCE_FORMS = ("Trinity House", "encyclopaedia", "Modern chart", "The study", "RMG", "SHOM")

GEBCO_APP = "https://download.gebco.net"
GEBCO_ZIP_URL = (
    "https://dap.ceda.ac.uk/bodc/gebco/global/gebco_2025/ice_surface_elevation/geotiff/"
    "gebco_2025_geotiff.zip"
)
EMODNET_ERDDAP = "https://erddap.emodnet.eu/erddap/griddap/bathymetry_dtm_2024.nc"


# ---------------------------------------------------------------------------
# Fetching
# ---------------------------------------------------------------------------


@dataclass
class Fetched:
    path: Path
    url: str
    retrieved: str
    sha256: str
    bytes: int

    def record(self) -> dict[str, Any]:
        return {
            "url": self.url,
            "retrieved": self.retrieved,
            "sha256": self.sha256,
            "bytes": self.bytes,
            "file": self.path.name,
        }


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def _today() -> str:
    return dt.date.today().isoformat()


def fetch_url(url: str, path: Path, skip: bool, log: Any) -> Fetched:
    """Fetch `url` to `path` unless it is cached (or `skip` says not to fetch at all)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = path.with_suffix(path.suffix + ".fetched")
    if path.exists() and path.stat().st_size > 0:
        retrieved = stamp.read_text().strip() if stamp.exists() else _today()
        log(f"  cached: {path.name} ({path.stat().st_size:,} bytes)")
    elif skip:
        raise SystemExit(f"--skip-fetch and {path.name} is not in the cache; fetch it first")
    else:
        log(f"  fetching {url}")
        t0 = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": "FreeSail chart build (urllib)"})
        with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as f:
            while True:
                chunk = r.read(1 << 22)
                if not chunk:
                    break
                f.write(chunk)
        retrieved = _today()
        stamp.write_text(retrieved)
        log(f"  {path.stat().st_size:,} bytes in {time.time() - t0:.0f} s")
    return Fetched(path, url, retrieved, sha256_of(path), path.stat().st_size)


def fetch_gebco_extract(box: dict[str, float], cache: Path, skip: bool, log: Any) -> Fetched:
    """GEBCO's area extract in ESRI ASCII from the subsetting app's queue API (read from
    the app's client script: POST /api/queue with a basket, poll /api/queue/status, GET
    /api/queue/download)."""
    box = {k: round(float(v), 2) for k, v in box.items()}
    name = (
        f"gebco_2025_s{box['south']:.2f}_n{box['north']:.2f}_w{box['west']:.2f}"
        f"_e{box['east']:.2f}_ascii.zip"
    )
    path = cache / "gebco" / name
    url = f"{GEBCO_APP}/api/queue (gebco_2025_global, ascii, {box})"
    if path.exists() and path.stat().st_size > 0:
        return fetch_url(url, path, skip, log)
    if skip:
        raise SystemExit(f"--skip-fetch and {name} is not in the cache")
    log(f"  asking {GEBCO_APP} for the extract {box}")
    grids = _get_json(f"{GEBCO_APP}/api/grids")
    formats = _get_json(f"{GEBCO_APP}/api/formats")
    grid = next(g for g in grids if g["name"] == "gebco_2025_global")
    source = next(s for s in grid["data_sources"] if s["name"] == "gebco_2025")
    fmt = next(f for f in formats if f["name"] == "ascii")
    basket = {
        "id": "0",
        "email": None,
        "submission_date": dt.datetime.now().isoformat(timespec="seconds"),
        "processing_status": "new",
        "items": [
            {
                "id": 0,
                "grid_id": grid["id"],
                "data_source_ids": [source["id"]],
                "formats": [fmt["id"]],
                "left": box["west"],
                "right": box["east"],
                "top": box["north"],
                "bottom": box["south"],
            }
        ],
    }
    req = urllib.request.Request(
        f"{GEBCO_APP}/api/queue",
        data=json.dumps(basket).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        basket_id = json.load(r)["basketId"]
    t0 = time.time()
    while True:
        status = _get_json(f"{GEBCO_APP}/api/queue/status/{basket_id}")
        if status.get("status") == "finished":
            break
        if status.get("error"):
            raise SystemExit(f"GEBCO's queue refused the extract: {status}")
        if time.time() - t0 > 1800:
            raise SystemExit("GEBCO's queue did not finish in half an hour")
        time.sleep(10)
    return fetch_url(f"{GEBCO_APP}/api/queue/download/{basket_id}", path, skip, log)


def _get_json(url: str, tries: int = 4) -> Any:
    """A JSON answer from GEBCO's app, asked again after a reset (package 39e: the proxy
    reset one poll of the queue's status in a run, and the build fell over with it)."""
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except (urllib.error.URLError, ConnectionError) as e:
            if attempt == tries - 1:
                raise
            print(f"  {url}: {e}; asking again", flush=True)
            time.sleep(10 * (attempt + 1))
    raise AssertionError("unreachable")


def fetch_emodnet(var: str, box: dict[str, float], cache: Path, skip: bool, log: Any) -> Fetched:
    """A classic-netCDF subset of EMODnet's DTM 2024 from its ERDDAP griddap service."""
    name = (
        f"emodnet_dtm2024_{var}_{box['south']:.2f}_{box['north']:.2f}_"
        f"{box['west']:.2f}_{box['east']:.2f}.nc"
    )
    url = (
        f"{EMODNET_ERDDAP}?{var}%5B({box['south']}):({box['north']})%5D"
        f"%5B({box['west']}):({box['east']})%5D"
    )
    return fetch_url(url, cache / "emodnet" / name, skip, log)


# ---------------------------------------------------------------------------
# Readers: ESRI ASCII, classic netCDF, plain TIFF
# ---------------------------------------------------------------------------


@dataclass
class Grid:
    """A regular grid of cell-centred values: `south`/`west` are the outer corner in
    degrees, `cell` the cell in degrees, `values` rows south to north (row 0 is the
    southernmost), columns west to east; NaN where unknown."""

    south: float
    west: float
    cell: float
    values: np.ndarray  # float32, rows south-north

    @property
    def rows(self) -> int:
        return self.values.shape[0]

    @property
    def cols(self) -> int:
        return self.values.shape[1]

    @property
    def north(self) -> float:
        return self.south + self.rows * self.cell

    @property
    def east(self) -> float:
        return self.west + self.cols * self.cell

    def sample(self, lats: np.ndarray, lons: np.ndarray) -> np.ndarray:
        """Bilinear values at the cell-centre coordinates `lats` (a vector, south to
        north) x `lons` (a vector), separably; NaN outside the grid or where a corner is
        unknown. Returns an array of shape (len(lats), len(lons))."""
        fr = (lats - self.south) / self.cell - 0.5
        fc = (lons - self.west) / self.cell - 0.5
        r0 = np.floor(fr).astype(np.int64)
        c0 = np.floor(fc).astype(np.int64)
        wr = (fr - r0).astype(np.float32)
        wc = (fc - c0).astype(np.float32)
        r0c = np.clip(r0, 0, self.rows - 1)
        r1c = np.clip(r0 + 1, 0, self.rows - 1)
        c0c = np.clip(c0, 0, self.cols - 1)
        c1c = np.clip(c0 + 1, 0, self.cols - 1)
        v = self.values
        top = v[r1c][:, c0c] * (1 - wc)[None, :] + v[r1c][:, c1c] * wc[None, :]
        bottom = v[r0c][:, c0c] * (1 - wc)[None, :] + v[r0c][:, c1c] * wc[None, :]
        out = bottom * (1 - wr)[:, None] + top * wr[:, None]
        # nearest where a corner is unknown, so the shore is not eaten by NaN
        nearest = v[np.clip(np.rint(fr).astype(np.int64), 0, self.rows - 1)][
            :, np.clip(np.rint(fc).astype(np.int64), 0, self.cols - 1)
        ]
        out = np.where(np.isnan(out), nearest, out)
        outside = (fr < -0.5) | (fr > self.rows - 0.5)
        out[outside, :] = np.nan
        outside_c = (fc < -0.5) | (fc > self.cols - 0.5)
        out[:, outside_c] = np.nan
        return out.astype(np.float32)


def read_esri_ascii(path: Path) -> Grid:
    """An ESRI ASCII raster (six header lines, rows north to south) as a Grid."""
    with open(path, encoding="ascii") as f:
        header: dict[str, float] = {}
        for _ in range(6):
            key, value = f.readline().split()
            header[key.lower()] = float(value)
        values = np.loadtxt(f, dtype=np.float32)
    ncols, nrows = int(header["ncols"]), int(header["nrows"])
    assert values.shape == (nrows, ncols), values.shape
    cell = header["cellsize"]
    if "xllcorner" in header:
        west, south = header["xllcorner"], header["yllcorner"]
    else:
        west, south = header["xllcenter"] - cell / 2, header["yllcenter"] - cell / 2
    nodata = header.get("nodata_value", -9999.0)
    values[values == nodata] = np.nan
    return Grid(south, west, cell, values[::-1].copy())


def read_netcdf_classic(path: Path) -> dict[str, Any]:
    """A classic netCDF file (CDF-1, CDF-2 or CDF-5, as ERDDAP writes them): the
    dimensions, the variables' attributes and their data as numpy arrays."""
    with open(path, "rb") as f:
        data = f.read()
    magic, version = data[:3], data[3]
    if magic != b"CDF" or version not in (1, 2, 5):
        raise ValueError(f"{path}: not a classic netCDF file")
    offset_size = 8 if version in (2, 5) else 4
    pos = 4

    def u32() -> int:
        nonlocal pos
        v = struct.unpack(">I", data[pos : pos + 4])[0]
        pos += 4
        return v

    def u64() -> int:
        nonlocal pos
        v = struct.unpack(">Q", data[pos : pos + 8])[0]
        pos += 8
        return v

    def count() -> int:
        return u64() if version == 5 else u32()

    def name() -> str:
        nonlocal pos
        n = count()
        s = data[pos : pos + n].decode("utf-8")
        pos += n + (-n) % 4
        return s

    types = {
        1: ("b", 1),
        2: ("S", 1),
        3: (">i2", 2),
        4: (">i4", 4),
        5: (">f4", 4),
        6: (">f8", 8),
        7: (">u1", 1),
        8: (">u2", 2),
        9: (">u4", 4),
        10: (">i8", 8),
        11: (">u8", 8),
    }

    def values() -> Any:
        nonlocal pos
        typ = u32()
        n = count()
        dtype, size = types[typ]
        raw = data[pos : pos + n * size]
        pos += n * size + (-(n * size)) % 4
        if typ == 2:
            return raw.decode("utf-8", errors="replace")
        return np.frombuffer(raw, dtype=dtype, count=n)

    def attributes() -> dict[str, Any]:
        tag = u32()
        n = count()
        out: dict[str, Any] = {}
        if tag == 0:
            return out
        for _ in range(n):
            key = name()
            out[key] = values()
        return out

    count()  # numrecs
    tag = u32()
    ndims = count()
    dims: list[tuple[str, int]] = []
    if tag == 10:
        for _ in range(ndims):
            dims.append((name(), count()))
    attributes()  # global attributes
    tag = u32()
    nvars = count()
    variables: dict[str, Any] = {}
    if tag == 11:
        for _ in range(nvars):
            vname = name()
            nd = count()
            dimids = [count() for _ in range(nd)]
            attrs = attributes()
            typ = u32()
            vsize = count()
            begin = u64() if offset_size == 8 else u32()
            dtype, size = types[typ]
            shape = tuple(dims[i][1] for i in dimids)
            n = int(np.prod(shape)) if shape else 1
            arr = np.frombuffer(data, dtype=dtype, count=n, offset=begin).reshape(shape)
            variables[vname] = {"attrs": attrs, "data": arr, "dims": [dims[i][0] for i in dimids]}
            del vsize
    return {"dims": dict(dims), "variables": variables}


def emodnet_grid(path: Path, var: str) -> Grid:
    """An ERDDAP subset of EMODnet's DTM as a Grid (rows south to north)."""
    nc = read_netcdf_classic(path)
    lat = nc["variables"]["latitude"]["data"].astype(np.float64)
    lon = nc["variables"]["longitude"]["data"].astype(np.float64)
    v = nc["variables"][var]["data"].astype(np.float32)
    if lat[0] > lat[-1]:
        lat, v = lat[::-1], v[::-1]
    cell = float(np.round((lat[-1] - lat[0]) / (len(lat) - 1), 12))
    return Grid(float(lat[0] - cell / 2), float(lon[0] - cell / 2), cell, np.ascontiguousarray(v))


class Tiff:
    """The little a plain GeoTIFF needs: one image, one sample, int16 or float32,
    stripped or tiled, uncompressed or deflate, with the pixel scale and the tie point.
    Enough for GEBCO's tiles and extracts; not a general TIFF reader."""

    TYPES = {
        1: ("B", 1),
        2: ("c", 1),
        3: ("H", 2),
        4: ("I", 4),
        5: ("II", 8),
        11: ("f", 4),
        12: ("d", 8),
        16: ("Q", 8),
    }

    def __init__(self, f: Any):
        self.f = f
        head = f.read(8)
        self.order = "<" if head[:2] == b"II" else ">"
        if head[2:4] not in (b"\x2a\x00", b"\x00\x2a"):
            raise ValueError("not a classic TIFF")
        ifd = struct.unpack(self.order + "I", head[4:8])[0]
        f.seek(ifd)
        n = struct.unpack(self.order + "H", f.read(2))[0]
        self.tags: dict[int, Any] = {}
        entries = [struct.unpack(self.order + "HHII", f.read(12)) for _ in range(n)]
        for tag, typ, cnt, val in entries:
            fmt, size = self.TYPES.get(typ, ("B", 1))
            total = size * cnt
            if total <= 4:
                raw = struct.pack(self.order + "I", val)[:total]
            else:
                f.seek(val)
                raw = f.read(total)
            if typ == 2:
                self.tags[tag] = raw.rstrip(b"\0").decode("latin-1")
            elif typ == 5:
                self.tags[tag] = [a / b for a, b in struct.iter_unpack(self.order + "II", raw)]
            else:
                self.tags[tag] = list(struct.unpack(self.order + fmt * cnt, raw))
        self.width = self.tags[256][0]
        self.height = self.tags[257][0]
        self.bits = self.tags[258][0]
        self.compression = self.tags.get(259, [1])[0]
        self.sample_format = self.tags.get(339, [1])[0]
        self.predictor = self.tags.get(317, [1])[0]
        if self.tags.get(277, [1])[0] != 1:
            raise ValueError("one sample per pixel only")
        if self.sample_format == 2 and self.bits == 16:
            self.dtype = np.dtype(self.order + "i2")
        elif self.sample_format == 3 and self.bits == 32:
            self.dtype = np.dtype(self.order + "f4")
        elif self.sample_format == 1 and self.bits == 16:
            self.dtype = np.dtype(self.order + "u2")
        else:
            raise ValueError(f"sample format {self.sample_format} at {self.bits} bits")
        scale = self.tags.get(33550)
        tie = self.tags.get(33922)
        self.cell = float(scale[0]) if scale else None
        self.west = float(tie[3]) if tie else None
        self.north = float(tie[4]) if tie else None
        nodata = self.tags.get(42113)
        self.nodata = float(nodata) if nodata not in (None, "") else None

    def _block(self, offset: int, count: int, shape: tuple[int, int]) -> np.ndarray:
        self.f.seek(offset)
        raw = self.f.read(count)
        if self.compression in (8, 32946):
            raw = zlib.decompress(raw)
        elif self.compression != 1:
            raise ValueError(f"compression {self.compression} is not read here")
        arr = np.frombuffer(raw, dtype=self.dtype, count=shape[0] * shape[1]).reshape(shape)
        if self.predictor == 2:
            arr = np.cumsum(arr, axis=1, dtype=arr.dtype)
        return arr

    def rows(self, r0: int, r1: int) -> np.ndarray:
        """Rows r0 to r1 (top-down, as the file has them) as an array."""
        if 322 in self.tags:  # tiled
            tw, th = self.tags[322][0], self.tags[323][0]
            offsets, counts = self.tags[324], self.tags[325]
            across = math.ceil(self.width / tw)
            out = np.empty((r1 - r0, self.width), dtype=self.dtype)
            for ty in range(r0 // th, math.ceil(r1 / th)):
                for tx in range(across):
                    k = ty * across + tx
                    tile = self._block(offsets[k], counts[k], (th, tw))
                    y0, y1 = max(r0, ty * th), min(r1, (ty + 1) * th)
                    x1 = min(self.width, (tx + 1) * tw)
                    out[y0 - r0 : y1 - r0, tx * tw : x1] = tile[
                        y0 - ty * th : y1 - ty * th, : x1 - tx * tw
                    ]
            return out
        rps = self.tags.get(278, [self.height])[0]
        offsets, counts = self.tags[273], self.tags[279]
        out = np.empty((r1 - r0, self.width), dtype=self.dtype)
        for s in range(r0 // rps, math.ceil(r1 / rps)):
            rows_here = min(rps, self.height - s * rps)
            strip = self._block(offsets[s], counts[s], (rows_here, self.width))
            y0, y1 = max(r0, s * rps), min(r1, s * rps + rows_here)
            out[y0 - r0 : y1 - r0] = strip[y0 - s * rps : y1 - s * rps]
        return out


def decimate_tiff(path: Path, factor: int, log: Any) -> Grid:
    """A GEBCO GeoTIFF tile decimated by `factor` (the block mean, NaN-aware) as a Grid,
    read strip by strip so that a 933 MB tile needs no more memory than its output."""
    with open(path, "rb") as f:
        t = Tiff(f)
        out_rows, out_cols = t.height // factor, t.width // factor
        out = np.empty((out_rows, out_cols), dtype=np.float32)
        step = factor * 16
        for r0 in range(0, out_rows * factor, step):
            r1 = min(r0 + step, out_rows * factor)
            block = t.rows(r0, r1).astype(np.float32)
            if t.nodata is not None:
                block[block == t.nodata] = np.nan
            b = block.reshape((r1 - r0) // factor, factor, out_cols, factor)
            with np.errstate(invalid="ignore"):
                out[r0 // factor : r1 // factor] = np.nanmean(b, axis=(1, 3))
        cell = t.cell * factor
        south = t.north - t.height * t.cell
        west = t.west
    log(f'  {path.name}: {t.width}x{t.height} at {t.cell * 3600:.1f}" -> {out_cols}x{out_rows}')
    return Grid(south, west, cell, out[::-1].copy())


# ---------------------------------------------------------------------------
# The level grids and tiles
# ---------------------------------------------------------------------------


def tile_span_sec(level: int) -> float:
    return LEVELS[level]["cell_sec"] * TILE


def tile_corner_sec(level: int, lat: float, lon: float) -> tuple[int, int]:
    """The south-west corner, in integer arc-seconds, of the tile under a point."""
    span = tile_span_sec(level)
    ty = math.floor((lat + 90.0) * 3600.0 / span)
    tx = math.floor((lon + 180.0) * 3600.0 / span)
    return int(round(-90 * 3600 + ty * span)), int(round(-180 * 3600 + tx * span))


def tile_name(south_sec: int, west_sec: int) -> str:
    return f"{south_sec}_{west_sec}"


def tiles_over(
    level: int, south: float, north: float, west: float, east: float
) -> list[tuple[int, int]]:
    """The tiles of a level that meet a box, as (south_sec, west_sec) corners."""
    span = tile_span_sec(level)
    s0, w0 = tile_corner_sec(level, south, west)
    out = []
    s = s0
    while s < north * 3600.0:
        w = w0
        while w < east * 3600.0:
            out.append((int(round(s)), int(round(w))))
            w += span
        s += span
    return out


def cell_centres(level: int, south_sec: int, west_sec: int) -> tuple[np.ndarray, np.ndarray]:
    cell = LEVELS[level]["cell_sec"] / 3600.0
    lats = south_sec / 3600.0 + (np.arange(TILE) + 0.5) * cell
    lons = west_sec / 3600.0 + (np.arange(TILE) + 0.5) * cell
    return lats, lons


def to_int16(values: np.ndarray, unit_m: float) -> np.ndarray:
    scaled = np.rint(values / unit_m)
    out = np.where(np.isnan(scaled), NODATA, np.clip(scaled, -32767, 32767)).astype(np.int16)
    return out


# A tile's zip entries carry this date, not the time of the write (package 39e): numpy's
# `savez_compressed` stamps each entry with the clock, so a rebuild of the same arrays
# came out with other bytes and byte-identity proved nothing. From package 39e on every
# tile the tool writes goes through `save_tile`, and the same arrays give the same bytes;
# the tiles written before it keep their bytes until they are rebuilt.
TILE_ZIP_DATE = (1980, 1, 1, 0, 0, 0)


def save_tile(path: Path, **arrays: Any) -> bool:
    """A tile as numpy's compressed `.npz` (one `<name>.npy` entry an array, deflated, as
    `np.load` reads it), every entry dated TILE_ZIP_DATE so that the file is a function of
    its arrays alone. A tile already on disk holding the same arrays (names, types, shapes
    and values) is left as it is (package 147, 2b-i): a rebuild rewrites only what it
    changes, and the tiles written by an earlier writer (numpy's own `savez`, whose zip
    entries differ in their headers) keep their bytes. Written beside and moved into its
    place, so that a build that dies leaves the old tile or the new and never a part of
    one. True when the file was written."""
    if path.exists() and _same_arrays(path, arrays):
        return False
    part = path.with_suffix(".part")
    with zipfile.ZipFile(part, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for key, value in arrays.items():
            info = zipfile.ZipInfo(f"{key}.npy", date_time=TILE_ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            with z.open(info, "w") as f:
                np.lib.format.write_array(f, np.asanyarray(value), allow_pickle=False)
    part.replace(path)
    return True


def sealed(record: dict[str, Any], path: Path) -> dict[str, Any]:
    """A tile's manifest record with its bytes and SHA-256 as the file on the disk has them
    (package 147: a depth tile's record held its size alone, and nothing checked that; the
    audit's check (i) reads every tile against both)."""
    return {**record, "bytes": path.stat().st_size, "sha256": sha256_of(path)}


def names_taken(region: str, every: dict[str, list[dict[str, Any]]]) -> list[str]:
    """The other names (`also`) that two features share, one of them the region's: a feature's of
    this region that another has, of any region, by its id, its name, its modern name or an `also`
    of its own; and a feature's of another region that one of this region's has. Matched as an
    order's is (`Chart.find_feature`), which would give the name to one without a word."""
    from freesail.world.chart import _name_key

    owners: dict[str, set[tuple[str, str]]] = {}
    for where, features in every.items():
        for f in features:
            words = [
                f["id"].replace("-", " "),
                f.get("name"),
                f.get("modern"),
                *(f.get("also") or []),
            ]
            for word in words:
                if word:
                    owners.setdefault(_name_key(str(word)), set()).add((where, f["id"]))
    out = []
    for where, features in every.items():
        for f in features:
            for word in f.get("also") or []:
                others = owners.get(_name_key(str(word)), set()) - {(where, f["id"])}
                if where != region:
                    others = {o for o in others if o[0] == region}
                if others:
                    whose = ", ".join(fid for _, fid in sorted(others))
                    of = "" if where == region else f", of {where},"
                    out.append(f"{f['id']}'s{of} '{word}' ({whose})")
    return out


def seal_kept(name: str, records: list[dict[str, Any]], folder: Path) -> list[dict[str, Any]]:
    """The records of tiles this build did not write: each checked against the SHA-256 it
    holds, the build stopped at one that differs (sealing it again would pass damage off as
    the tile); one that holds none, listed before the checksums were, is given it."""
    out = []
    for t in records:
        path = folder / f"{t['name']}.npz"
        now = sealed(t, path)
        if t.get("sha256") and now["sha256"] != t["sha256"]:
            raise SystemExit(
                f"{path}: listed by {name}, and not its SHA-256; bring the tile back "
                "(git checkout) or build its region again"
            )
        out.append(now)
    return out


def _same_arrays(path: Path, arrays: dict[str, Any]) -> bool:
    """Whether the tile at `path` holds exactly these arrays (NaN equal to NaN)."""
    try:
        with np.load(path, allow_pickle=False) as z:
            if set(z.files) != set(arrays):
                return False
            for key, value in arrays.items():
                a, b = z[key], np.asanyarray(value)
                if a.dtype != b.dtype or a.shape != b.shape:
                    return False
                if not np.array_equal(a, b, equal_nan=a.dtype.kind == "f"):
                    return False
    except Exception:  # a damaged file fails in the zip's, zlib's or numpy's own ways: not the same
        return False
    return True


def undifferenced(values: np.ndarray) -> np.ndarray:
    """The elevation as written undone (`differenced`; int16 wraps exactly), as the
    runtime reads it (`chart.Tile.load`)."""
    return np.cumsum(values.view(np.uint16), axis=1, dtype=np.uint16).view(np.int16)


def differenced(values: np.ndarray) -> np.ndarray:
    """Horizontal differencing (TIFF's predictor 2) before compression: a sea floor
    that changes by decimetres between neighbours compresses to a third of the size of
    the values themselves. The runtime undoes it with a cumulative sum at load
    (`freesail.world.chart.Tile.load`); int16 wraps and unwraps exactly."""
    d = np.diff(values.astype(np.int32), axis=1, prepend=0)
    return (d & 0xFFFF).astype(np.uint16).view(np.int16)


# ---------------------------------------------------------------------------
# The distance to the shore (C §5.4 step 4): a chamfer transform in metres
# ---------------------------------------------------------------------------


def distance_field(land: np.ndarray, cell_ns_m: float, cell_ew_m: float) -> np.ndarray:
    """The distance in metres from each cell to the nearest land cell: a two-pass
    chamfer transform with the metric lengths of the axial, diagonal and knight moves
    (Borgefors' 5-7-11 mask with true lengths; its error against the Euclidean is about
    two per cent at the worst angle). Rows are swept in Python, each row's in-row
    propagation done by a running minimum, so a region of seventeen million cells takes
    seconds. Land cells read 0; cells with no land anywhere read the field's ceiling."""
    rows, cols = land.shape
    big = np.float32(1e9)
    d = np.where(land, np.float32(0.0), big).astype(np.float32)
    a, b = np.float32(cell_ew_m), np.float32(cell_ns_m)
    c = np.float32(math.hypot(cell_ew_m, cell_ns_m))
    k1 = np.float32(math.hypot(2 * cell_ew_m, cell_ns_m))  # two across, one up
    k2 = np.float32(math.hypot(cell_ew_m, 2 * cell_ns_m))  # one across, two up
    idx = np.arange(cols, dtype=np.float32)

    def in_row(row: np.ndarray) -> np.ndarray:
        # left to right then right to left: d[c] = min_k (d[k] + a |c - k|)
        left = np.minimum.accumulate(row - a * idx) + a * idx
        right = (np.minimum.accumulate((row + a * idx)[::-1]) - a * idx[::-1])[::-1]
        return np.minimum(left, right)

    def shifted(row: np.ndarray, by: int) -> np.ndarray:
        out = np.full_like(row, big)
        if by > 0:
            out[by:] = row[:-by]
        elif by < 0:
            out[:by] = row[-by:]
        else:
            out[:] = row
        return out

    for r in range(rows):  # forward: from the rows below (south)
        row = d[r]
        if r >= 1:
            p = d[r - 1]
            row = np.minimum(row, p + b)
            row = np.minimum(row, shifted(p, 1) + c)
            row = np.minimum(row, shifted(p, -1) + c)
            row = np.minimum(row, shifted(p, 2) + k1)
            row = np.minimum(row, shifted(p, -2) + k1)
        if r >= 2:
            q = d[r - 2]
            row = np.minimum(row, shifted(q, 1) + k2)
            row = np.minimum(row, shifted(q, -1) + k2)
        d[r] = in_row(row)
    for r in range(rows - 1, -1, -1):  # backward: from the rows above (north)
        row = d[r]
        if r + 1 < rows:
            p = d[r + 1]
            row = np.minimum(row, p + b)
            row = np.minimum(row, shifted(p, 1) + c)
            row = np.minimum(row, shifted(p, -1) + c)
            row = np.minimum(row, shifted(p, 2) + k1)
            row = np.minimum(row, shifted(p, -2) + k1)
        if r + 2 < rows:
            q = d[r + 2]
            row = np.minimum(row, shifted(q, 1) + k2)
            row = np.minimum(row, shifted(q, -1) + k2)
        d[r] = in_row(row)
    return d


# ---------------------------------------------------------------------------
# The coast (C §5.2): the zero contour of the elevation as polylines, the marching squares
# and the chaining that `tools/build_coast.py` draws a region's coast with
# ---------------------------------------------------------------------------


def contour_segments(
    values: np.ndarray, lats: np.ndarray, lons: np.ndarray, margin: float = 0.0
) -> np.ndarray:
    """The zero contour of a cell-centred field by marching squares with linear
    interpolation: an array of segments (n, 2, 2) as (lon, lat) pairs. Cells with an
    unknown corner give no segment. `margin`: each crossing is kept that fraction of a cell
    from either cell's centre (package 147, step 3: beside a high bank the crossing falls
    on the water cell's centre, and two shores either side of one cell of water met)."""
    v = values
    rows, cols = v.shape
    known = ~np.isnan(v)
    inside = (v > 0.0) & known
    # the four corners of each 2x2 window: sw, se, ne, nw
    sw, se = inside[:-1, :-1], inside[:-1, 1:]
    ne, nw = inside[1:, 1:], inside[1:, :-1]
    ok = known[:-1, :-1] & known[:-1, 1:] & known[1:, 1:] & known[1:, :-1]
    case = (sw * 1 + se * 2 + ne * 4 + nw * 8) & 15
    active = ok & (case != 0) & (case != 15)
    ii, jj = np.nonzero(active)
    if len(ii) == 0:
        return np.zeros((0, 2, 2))
    vsw, vse = v[ii, jj], v[ii, jj + 1]
    vne, vnw = v[ii + 1, jj + 1], v[ii + 1, jj]

    def cross(v0: np.ndarray, v1: np.ndarray) -> np.ndarray:
        d = v1 - v0
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(d != 0.0, -v0 / d, 0.5)
        return np.clip(t, margin, 1.0 - margin)

    lat0, lat1 = lats[ii], lats[ii + 1]
    lon0, lon1 = lons[jj], lons[jj + 1]
    # the crossing on each edge: bottom (sw-se), right (se-ne), top (nw-ne), left (sw-nw)
    bottom = np.stack([lon0 + cross(vsw, vse) * (lon1 - lon0), lat0], axis=1)
    right = np.stack([lon1, lat0 + cross(vse, vne) * (lat1 - lat0)], axis=1)
    top = np.stack([lon0 + cross(vnw, vne) * (lon1 - lon0), lat1], axis=1)
    left = np.stack([lon0, lat0 + cross(vsw, vnw) * (lat1 - lat0)], axis=1)
    edges = {"b": bottom, "r": right, "t": top, "l": left}
    # marching squares: which edges each case joins (the saddles 5 and 10 below, always
    # to the water)
    table: dict[int, list[tuple[str, str]]] = {
        1: [("l", "b")],
        2: [("b", "r")],
        3: [("l", "r")],
        4: [("r", "t")],
        6: [("b", "t")],
        7: [("l", "t")],
        8: [("t", "l")],
        9: [("t", "b")],
        11: [("t", "r")],
        12: [("r", "l")],
        13: [("r", "b")],
        14: [("b", "l")],
    }
    c = case[ii, jj]
    out = []
    for k, pairs in table.items():
        m = c == k
        if not m.any():
            continue
        for e0, e1 in pairs:
            out.append(np.stack([edges[e0][m], edges[e1][m]], axis=1))
    # the saddles (two land corners across a diagonal, two of water across the other) are
    # resolved to the water, whatever the centre's mean (package 147, step 3): the land
    # corners are cut off each by its own segment, so the water stays joined and a chart's
    # drawn coast never closes a passage its tiles hold open (the centre's mean joined the
    # land at 70 such places in channel-west's harbours alone)
    for k in (5, 10):
        m = c == k
        if not m.any():
            continue
        if k == 5:  # sw and ne inside: each cut off
            pairs = [("l", "b"), ("t", "r")]
        else:  # se and nw inside: each cut off
            pairs = [("b", "r"), ("l", "t")]
        for e0, e1 in pairs:
            out.append(np.stack([edges[e0][m], edges[e1][m]], axis=1))
    return np.concatenate(out, axis=0)


def chain_segments(segments: np.ndarray, precision: float = 1e-7) -> list[np.ndarray]:
    """Join segments end to end into polylines (closed where they close)."""
    n = len(segments)
    if n == 0:
        return []
    keys = np.round(segments / precision).astype(np.int64)
    ends: dict[tuple[int, int], list[int]] = {}
    for i in range(n):
        for e in (0, 1):
            ends.setdefault((int(keys[i, e, 0]), int(keys[i, e, 1])), []).append(i)
    used = np.zeros(n, dtype=bool)
    lines: list[np.ndarray] = []
    for start in range(n):
        if used[start]:
            continue
        used[start] = True
        line = [segments[start, 0], segments[start, 1]]
        # extend forward from the end, then backward from the start
        for direction in (1, 0):
            while True:
                tip = line[-1] if direction == 1 else line[0]
                key = (int(round(tip[0] / precision)), int(round(tip[1] / precision)))
                nxt = None
                for i in ends.get(key, ()):
                    if not used[i]:
                        nxt = i
                        break
                if nxt is None:
                    break
                used[nxt] = True
                k0 = (int(keys[nxt, 0, 0]), int(keys[nxt, 0, 1]))
                other = segments[nxt, 1] if k0 == key else segments[nxt, 0]
                if direction == 1:
                    line.append(other)
                else:
                    line.insert(0, other)
        lines.append(np.array(line))
    return lines


def simplify(points: np.ndarray, tolerance: float) -> np.ndarray:
    """Douglas-Peucker on a polyline of (x, y) in degrees, `tolerance` in degrees of
    the same scale (the caller scales longitude by cos(lat) first if it cares)."""
    if len(points) < 3:
        return points
    keep = np.zeros(len(points), dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        p, q = points[i], points[j]
        seg = q - p
        length2 = float(seg @ seg)
        mid = points[i + 1 : j]
        if length2 == 0.0:
            dist = np.hypot(mid[:, 0] - p[0], mid[:, 1] - p[1])
        else:
            t = np.clip(((mid - p) @ seg) / length2, 0.0, 1.0)
            proj = p + t[:, None] * seg
            dist = np.hypot(mid[:, 0] - proj[:, 0], mid[:, 1] - proj[:, 1])
        k = int(np.argmax(dist))
        if dist[k] > tolerance:
            keep[i + 1 + k] = True
            stack.append((i, i + 1 + k))
            stack.append((i + 1 + k, j))
    return points[keep]


# ---------------------------------------------------------------------------
# GEBCO's fill raised to the chart's datum (package 39a)
# ---------------------------------------------------------------------------

TIDES_CONSTITUENTS = ROOT / "data" / "tides" / "constituents.yaml"
# The grain of the mean level's grid the fill is raised by: the level varies over tens of
# miles, so a twentieth of a degree is fine and the grid is small.
FILL_LEVEL_CELL_DEG = 0.05


def mean_level_grid(box: dict[str, float], eleven_only: bool = False) -> Grid:
    """Mean sea level above the chart's datum over a box, as the world's tide gives it, on a
    grid of FILL_LEVEL_CELL_DEG: at each cell's centre `Tide.constants_at`
    (`freesail/world/tide.py`) itself, **one source of truth** (package 93, the lead's
    ruling): the gauges that serve the cell (package 89's membership by the regions'
    bounds, 94's rule of the seams), the seam's taper within a block's open edge (94), the
    level the blend of the gauges that have one, the eleven's where none has; outside
    every block the eleven alone, as every tile there was built. Nothing here reads the
    manifest or the gauges a second time. GEBCO's heights are about mean sea level and the
    regions' levels about LAT: where GEBCO fills a region's cells (the land, mostly), its
    height plus this is the height above the datum the world's tide is reckoned from, so
    that a low shore stands as high above the world's high water as it does above the
    sea's (package 39a: at St Malo, whose mean level is 6.8 m above the datum, the low land
    behind the town read as drying ground and was covered at high water). With
    `eleven_only` the world's tide with the eleven alone, the raise every tile was built by
    before package 93 (a harbour patch's `fill_raise: eleven`, below `REGIONS`)."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from freesail.world import tide as world_tide
    from freesail.world.geo import Position

    if eleven_only:
        doc = yaml.safe_load(TIDES_CONSTITUENTS.read_text(encoding="utf-8"))
        tide = world_tide.Tide(
            {**doc, "gauges": [g for g in doc["gauges"] if not g.get("block")]}, {"areas": []}
        )
    else:
        tide = world_tide.load_tide(TIDES_CONSTITUENTS)
    cell = FILL_LEVEL_CELL_DEG
    south = math.floor(box["south"] / cell) * cell - cell
    west = math.floor(box["west"] / cell) * cell - cell
    rows = int(math.ceil((box["north"] - south) / cell)) + 2
    cols = int(math.ceil((box["east"] - west) / cell)) + 2
    values = np.zeros((rows, cols), dtype=np.float32)
    for r in range(rows):
        lat = south + (r + 0.5) * cell
        for c in range(cols):
            values[r, c] = tide.constants_at(Position(lat, west + (c + 0.5) * cell))[0]
    return Grid(south, west, cell, values)


# ---------------------------------------------------------------------------
# Overrides (C §5.2, §5.4 step 3): the period's polygons rasterised
# ---------------------------------------------------------------------------


@dataclass
class Patch:
    override: str
    name: str
    kind: str  # "depth", "drying", "land", "sea"
    polygon: np.ndarray  # (n, 2) of (lat, lon)
    elevation_m: float  # relative to chart datum, positive up
    source: str
    note: str = ""


def load_overrides(region: str) -> tuple[list[Patch], list[dict[str, Any]]]:
    """Every override file of a region as patches with their elevation in metres
    relative to chart datum, and the files' own records for the manifest."""
    folder = CHARTS_DIR / "overrides" / region
    patches: list[Patch] = []
    records: list[dict[str, Any]] = []
    for path in sorted(folder.glob("*.yaml")) if folder.exists() else []:
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        # the sheet's low water above the chart's datum: stated, or the check refuses the
        # file (package 39b: a missing key read as 0.0 passed the check unstated). One rule
        # for every sheet (package 147, step 4; the owner's "consistent"): the height the
        # file states, the modern tables' low water of springs over the modern chart datum
        # at the place, never the game's own tide's low water there: the tiles stand on the
        # modern surveys' datum, and the game's tide is a model checked against it (over
        # the Strait it holds Le Conquet's level, the audit's c-level finding). How sure the
        # height is goes beside it (`datum_above_sure`), and the check refuses a file
        # without it.
        stated = doc.get("datum_above_chart_datum_m")
        above = float(stated) if isinstance(stated, (int, float)) else 0.0
        sure = str(doc.get("datum_above_sure") or "").strip()
        for p in doc.get("patches") or []:
            kind = str(p.get("kind", "depth"))
            # a file may read a second sheet, sounded in another unit (Bellin's brasses in a
            # file of Faden's fathoms): the patch says so
            unit = UNIT_M[str(p.get("units") or doc.get("units", "fathoms")).lower()]
            if kind == "depth":
                # a sounding d taken at the sheet's low water, which stands `above` over the
                # chart's datum, lies at above - d (package 147, step 4: fault 130; it was
                # built at -(d + above), every such patch 2 x above too deep)
                elevation = above - float(p["depth"]) * unit
            elif kind == "drying":
                elevation = float(p["drying_height"]) * unit + above
            elif kind == "land":
                elevation = float(p.get("height_m", 5.0))
            elif kind == "sea":
                elevation = above - float(p["depth"]) * unit
            else:
                raise SystemExit(f"{path}: patch kind {kind!r} is not depth, drying, land or sea")
            poly = np.array([[float(a), float(b)] for a, b in p["polygon"]], dtype=np.float64)
            if len(poly) < 3:
                raise SystemExit(f"{path}: patch {p.get('name')!r} needs three points")
            patches.append(
                Patch(
                    path.stem,
                    str(p.get("name", "")),
                    kind,
                    poly,
                    elevation,
                    str(p.get("source") or doc.get("source") or ""),
                    str(p.get("note", "")),
                )
            )
        records.append(
            {
                "file": f"overrides/{region}/{path.name}",
                "sheet": doc.get("sheet"),
                "source": doc.get("source"),
                "units": doc.get("units"),
                "datum": doc.get("datum"),
                "datum_above_chart_datum_m": stated if isinstance(stated, (int, float)) else None,
                "datum_above_sure": sure or None,
                "control_points": doc.get("control_points"),
                "patches": len(doc.get("patches") or []),
                **({"ways": len(doc["ways"])} if doc.get("ways") else {}),
            }
        )
    return patches, records


@dataclass
class Way:
    """A river or a channel as its sheet sounds it: a line with the soundings along it."""

    id: str
    override: str
    name: str
    line: np.ndarray  # (n, 2) of (lat, lon), from the open water inward
    at_m: np.ndarray  # how far along the line each sounding stands, metres
    elevation_m: np.ndarray  # each sounding's ground, relative to chart datum, positive up
    width_m: float


def load_ways(region: str) -> list[Way]:
    """Every override file's `ways` (package 147, step 2b-ii): a river, a creek or a channel cut
    along its own line, each piece of it at the sheet's own sounding there, the pieces parted at
    the midpoints between the soundings (the rule of the road of Aix: a corridor under one depth,
    its least, was shoaler than its sheet over most of its length). `line` runs from the open
    water inward, `[lat, lon]` a bend and `[lat, lon, depth]` a sounding, in the file's units and
    above its low water as a patch's depth is; `units` on the way overrides the file's. The first
    and the last points are soundings."""
    folder = CHARTS_DIR / "overrides" / region
    out: list[Way] = []
    for path in sorted(folder.glob("*.yaml")) if folder.exists() else []:
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        stated = doc.get("datum_above_chart_datum_m")
        above = float(stated) if isinstance(stated, (int, float)) else 0.0
        for w in doc.get("ways") or []:
            unit = UNIT_M[str(w.get("units") or doc.get("units", "fathoms")).lower()]
            rows = w["line"]
            if len(rows) < 2 or len(rows[0]) != 3 or len(rows[-1]) != 3:
                raise SystemExit(f"{path}: way {w.get('id')!r} wants a sounding at both its ends")
            line = np.array([[float(r[0]), float(r[1])] for r in rows], dtype=np.float64)
            along = np.concatenate(([0.0], np.cumsum(_steps_m(line))))
            sounded = [k for k, r in enumerate(rows) if len(r) == 3]
            out.append(
                Way(
                    str(w["id"]),
                    path.stem,
                    str(w.get("name", "")),
                    line,
                    along[sounded],
                    np.array([above - float(rows[k][2]) * unit for k in sounded]),
                    float(w["width_m"]),
                )
            )
    return out


def _steps_m(line: np.ndarray) -> np.ndarray:
    """The length of each leg of a line of (lat, lon), metres."""
    ns = np.diff(line[:, 0]) * 3600.0 * M_PER_SEC_LAT
    ew = np.diff(line[:, 1]) * 3600.0 * M_PER_SEC_LAT
    return np.hypot(ns, ew * np.cos(np.radians((line[:-1, 0] + line[1:, 0]) / 2)))


def off_the_way(
    line: np.ndarray, lats: np.ndarray, lons: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For the grid of centres `lats` x `lons`: how far each lies from a line of (lat, lon),
    how far along the line its nearest point stands, metres, and whether it lies abreast of the
    line (its nearest point is no end of it)."""
    k = 3600.0 * M_PER_SEC_LAT
    kx = k * math.cos(math.radians(float(line[:, 0].mean())))
    y, x = np.meshgrid(lats * k, lons * kx, indexing="ij")
    far = np.full(y.shape, np.inf)
    along = np.zeros(y.shape)
    abreast = np.zeros(y.shape, dtype=bool)
    done = 0.0
    legs = list(zip(line, line[1:], strict=False))
    for n, (a, b) in enumerate(legs):
        ay, ax, by, bx = a[0] * k, a[1] * kx, b[0] * k, b[1] * kx
        length = math.hypot(by - ay, bx - ax)
        if length == 0.0:
            continue
        t = ((y - ay) * (by - ay) + (x - ax) * (bx - ax)) / length**2
        inner = np.clip(t, 0.0, 1.0)
        d = np.hypot(y - ay - inner * (by - ay), x - ax - inner * (bx - ax))
        nearer = d < far
        far[nearer] = d[nearer]
        along[nearer] = done + inner[nearer] * length
        beside = ((t >= 0.0) | (n > 0)) & ((t <= 1.0) | (n < len(legs) - 1))
        abreast[nearer] = beside[nearer]
        done += length
    return far, along, abreast


def way_ground(way: Way, along: np.ndarray) -> np.ndarray:
    """The ground of a way so far along it: the sounding nearest along the line."""
    mid = (way.at_m[:-1] + way.at_m[1:]) / 2
    return way.elevation_m[np.searchsorted(mid, along)]


def apply_ways(
    elevation: np.ndarray,
    lats: np.ndarray,
    lons: np.ndarray,
    ways: list[Way],
    beds: dict[str, dict[str, Any]],
    written: np.ndarray,
    log: Any,
) -> tuple[np.ndarray, np.ndarray]:
    """The ways over a block of cells. The channel, `width_m` across and never narrower than the
    level's own cell from corner to corner (so that it is joined at every level), takes the
    sheet's soundings. Where the ground file holds the way's bed (`waters`, the river's own bed
    between its banks by the land model; `tools/marks_ground.py`), the channel keeps within it,
    and the rest of the bed abreast of the way lies no deeper than the channel there and no
    higher than its bank: half the mean level, dry at the low water of springs and covered at
    half tide (JUDGEMENT: the sheets stipple these banks as drying and give no height). A bank
    is never laid in the channel of a way before it: a pool's bed opens into its river's, and
    Sutton Pool's shoaled the Cattewater's mouth by two fathoms. Where two channels cross the
    deeper stands, whichever comes first in the file: a boat's gut does not fill the river."""
    out = elevation.copy()
    cut = np.zeros(elevation.shape, dtype=bool)  # the channels of the ways so far
    cell_ns = float(lats[1] - lats[0]) * 3600.0 * M_PER_SEC_LAT
    cell_ew = float(lons[1] - lons[0]) * 3600.0 * M_PER_SEC_LAT
    for way in ways:
        pad = max(way.width_m, WAY_REACH_M) * 1.2 / (3600.0 * M_PER_SEC_LAT)
        lat0, lat1 = way.line[:, 0].min() - pad, way.line[:, 0].max() + pad
        shrink = math.cos(math.radians(float(way.line[:, 0].mean())))
        lon0, lon1 = way.line[:, 1].min() - pad / shrink, way.line[:, 1].max() + pad / shrink
        r0, r1 = int(np.searchsorted(lats, lat0)), int(np.searchsorted(lats, lat1))
        c0, c1 = int(np.searchsorted(lons, lon0)), int(np.searchsorted(lons, lon1))
        if r1 - r0 < 1 or c1 - c0 < 1:
            continue
        sl = (slice(r0, r1), slice(c0, c1))
        far, along, abreast = off_the_way(way.line, lats[r0:r1], lons[c0:c1])
        corner = math.hypot(cell_ns, cell_ew * shrink) / 2 + 0.01
        channel = far <= max(way.width_m / 2, corner)
        ground = way_ground(way, along)
        sub = out[sl]
        bed = bed_mask(beds.get(way.id), lats[r0:r1], lons[c0:c1])
        n_bank = 0
        if bed is not None:
            channel &= bed | (far <= corner)
            bank = bed & abreast & ~channel & ~cut[sl]
            top = (
                np.asarray(
                    mean_level_grid(
                        {
                            "south": float(lats[r0]),
                            "north": float(lats[r1 - 1]),
                            "west": float(lons[c0]),
                            "east": float(lons[c1 - 1]),
                        }
                    ).sample(lats[r0:r1], lons[c0:c1]),
                    dtype=float,
                )
                * WAY_BANK_OF_MEAN_LEVEL
            )
            was = np.where(np.isfinite(sub), sub, np.inf)
            sub[bank] = np.minimum(np.maximum(was, ground), top)[bank]
            written[sl][bank] = True
            n_bank = int(bank.sum())
        crossed = channel & cut[sl]
        ground = np.where(crossed, np.fmin(ground, sub), ground)
        sub[channel] = ground[channel]
        written[sl][channel] = True
        cut[sl] |= channel
        if channel.any() or n_bank:
            log(f"    the way {way.id}: {int(channel.sum())} cells of channel, {n_bank} of bank")
    return out, written


def load_beds(region: str) -> dict[str, dict[str, Any]]:
    """The beds of the region's ways, by the way's id: the ground file's `waters`, level-3 runs."""
    path = CHARTS_DIR / "ground" / f"{region}.yaml"
    if not path.exists():
        return {}
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    out = {}
    for e in doc.get("waters") or []:
        if sum(b - a + 1 for _, a, b in e["runs"]) != e.get("cells"):
            raise SystemExit(
                f"{path}: {e.get('id')}: its runs do not hold its {e.get('cells')} cells"
            )
        out[str(e["id"])] = e
    return out


def bed_mask(entry: dict[str, Any] | None, lats: np.ndarray, lons: np.ndarray) -> np.ndarray | None:
    """A bed's runs over a block of level-3 cells; None at another level, or with no bed."""
    cell = LEVELS[3]["cell_sec"]
    if entry is None or abs(float(lats[1] - lats[0]) * 3600.0 - cell) > 1e-6:
        return None
    row0 = int(round((lats[0] * 3600.0 - cell / 2 + 90 * 3600) / cell))
    col0 = int(round((lons[0] * 3600.0 - cell / 2 + 180 * 3600) / cell))
    mask = np.zeros((len(lats), len(lons)), dtype=bool)
    for r, a, b in entry["runs"]:
        i = r - row0
        lo, hi = max(a - col0, 0), min(b - col0, len(lons) - 1)
        if 0 <= i < len(lats) and lo <= hi:
            mask[i, lo : hi + 1] = True
    return mask


def load_ground(region: str) -> list[dict[str, Any]]:
    """The region's marks' ground (`data/charts/ground/<region>.yaml`, package 147, 2b-i):
    each entry's runs of level-3 cells (`tools/marks_ground.py` derives them)."""
    path = CHARTS_DIR / "ground" / f"{region}.yaml"
    if not path.exists():
        return []
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    out = []
    for e in [e for k in GROUND_KINDS for e in doc.get(k) or []]:
        runs = e.get("runs") or []
        if sum(b - a + 1 for _, a, b in runs) != e.get("cells"):
            raise SystemExit(
                f"{path}: {e.get('id')}: its runs do not hold its {e.get('cells')} cells"
            )
        out.append(e)
    return out


def ground_of(ground: list[dict[str, Any]], level: int) -> list[dict[str, Any]]:
    """The entries of a region's ground that a level's tiles hold: a harbour patch's at level 3,
    and an islet's outside every patch (`level: 2`) at level 2."""
    return [e for e in ground if int(e.get("level", 3)) == level]


def ground_outside(
    ground: list[dict[str, Any]], tiles: list[tuple[int, int]], level: int = 3
) -> dict[str, int]:
    """The listed cells that lie in none of the level's `tiles` (south, west, seconds), counted
    by entry: ground no build would lay."""
    cell = LEVELS[level]["cell_sec"]
    at: dict[int, list[int]] = {}
    for south, west in tiles:
        row, col = round((south + 90 * 3600) / cell), round((west + 180 * 3600) / cell)
        at.setdefault(int(row) // TILE, []).append(int(col) // TILE)
    out: dict[str, int] = {}
    for e in ground:
        n = 0
        for r, a, b in e["runs"]:
            inside = sum(
                max(min(b, (k + 1) * TILE - 1) - max(a, k * TILE) + 1, 0)
                for k in set(at.get(r // TILE, ()))
            )
            n += b - a + 1 - inside
        if n:
            out[str(e["id"])] = n
    return out


def apply_ground(
    ground: list[dict[str, Any]],
    elevation: np.ndarray,
    lats: np.ndarray,
    lons: np.ndarray,
    written: np.ndarray,
    log: Any,
    level: int = 3,
) -> tuple[np.ndarray, np.ndarray]:
    """The marks' ground over a block of its level: each listed cell land at the world's highest
    tide and a decimetre (the build's floor, rule 4: the heights layer holds its ground), or
    as high as the chart has it already where that is more (the ground raises, and never
    lowers), written as an override's cell is. Cells outside the block are another block's."""
    ground = ground_of(ground, level)
    if not ground:
        return elevation, written
    cell = LEVELS[level]["cell_sec"]
    row0 = int(round((lats[0] * 3600.0 - cell / 2 + 90 * 3600) / cell))
    col0 = int(round((lons[0] * 3600.0 - cell / 2 + 180 * 3600) / cell))
    rows, cols = elevation.shape
    mask = np.zeros(elevation.shape, dtype=bool)
    for e in ground:
        n = 0
        for r, a, b in e["runs"]:
            i = r - row0
            lo, hi = max(a - col0, 0), min(b - col0, cols - 1)
            if 0 <= i < rows and lo <= hi:
                mask[i, lo : hi + 1] = True
                n += hi - lo + 1
        if n:
            log(f"    the marks' ground: {e['id']}, {n} cells")
    if not mask.any():
        return elevation, written
    import build_heights

    box = {
        "south": float(lats[0]),
        "north": float(lats[-1]),
        "west": float(lons[0]),
        "east": float(lons[-1]),
    }
    tide = np.asarray(build_heights.highest_tide_grid(box).sample(lats, lons), dtype=float)
    out = elevation.copy()
    out[mask] = np.fmax(out[mask], tide[mask] + GROUND_OVER_TIDE_M)
    return out, written | mask


def coarse_of_fine(
    elevation: np.ndarray, south_sec: int, west_sec: int, fine: list[tuple[int, int, np.ndarray]]
) -> tuple[np.ndarray, np.ndarray]:
    """Level 2's block with the harbours' ground in it (package 147, the harbours' rule): a cell
    that lies whole on a harbour patch is what most of the ground under it is, the median of the
    patch's cells there, land or water, and never a sounding of its own. (Where half of it is land
    and half water it stands midway between the two middle heights, which is neither's.) `fine` is
    each patch's block (its south and west corner in seconds, its elevations). Returns the new block
    and the cells so taken. A patch had been cut and raised at level 3 alone, so from beyond two
    kilometres, where the view reads level 2, its hills sank and its rivers were filled.

    And no piece of land is lost for being small: one that stands over the highest tide and is
    the most of no cell keeps the cell that holds the most of it, at its own height there, if it
    is a quarter of a cell or more in all (`SMALLEST_FROM_AFAR`; the Pierre Blanche, 16 cells)."""
    out = elevation.copy()
    taken = np.zeros(elevation.shape, dtype=bool)
    cell, small = LEVELS[2]["cell_sec"], LEVELS[3]["cell_sec"]
    n = round(cell / small)
    for south, west, ground in fine:
        # the first coarse row and column whole on the patch, and how many
        i0 = max(math.ceil((south - south_sec) / cell), 0)
        j0 = max(math.ceil((west - west_sec) / cell), 0)
        fi = round((i0 * cell + south_sec - south) / small)
        fj = round((j0 * cell + west_sec - west) / small)
        rows = min((ground.shape[0] - fi) // n, elevation.shape[0] - i0)
        cols = min((ground.shape[1] - fj) // n, elevation.shape[1] - j0)
        if rows <= 0 or cols <= 0:
            continue  # another region's patch, beside this block
        part = ground[fi : fi + rows * n, fj : fj + cols * n]
        under = part.reshape(rows, n, cols, n).transpose(0, 2, 1, 3).reshape(rows, cols, n * n)
        most = np.median(under, axis=2)
        most = _small_pieces(part, most, south_sec + i0 * cell, west_sec + j0 * cell)
        known = np.isfinite(most)
        block = out[i0 : i0 + rows, j0 : j0 + cols]
        block[known] = most[known]
        taken[i0 : i0 + rows, j0 : j0 + cols] |= known
    return out, taken


# the least piece of land seen from afar (`coarse_of_fine`), as a part of a coarse cell's ground: a
# quarter, some 45 m by 30. By its own size, and not by what lies in one cell, or one across four
# cells would be lost where one within a cell is kept. JUDGEMENT: a cell is 93 m by 60, and a lesser
# rock would be drawn many times its size
SMALLEST_FROM_AFAR = 0.25


def _small_pieces(part: np.ndarray, most: np.ndarray, south: float, west: float) -> np.ndarray:
    """`coarse_of_fine`'s second line: `most` with a cell for each piece of land in `part` that
    has none."""
    import build_heights
    import marks_ground

    rows, cols = most.shape
    n = part.shape[0] // rows
    cell = LEVELS[2]["cell_sec"]
    lats = (south + (np.arange(rows) + 0.5) * cell) / 3600.0
    lons = (west + (np.arange(cols) + 0.5) * cell) / 3600.0
    box = {"south": lats[0], "north": lats[-1], "west": lons[0], "east": lons[-1]}
    tide = np.asarray(build_heights.highest_tide_grid(box).sample(lats, lons), dtype=float)
    wide = np.ones((n, n))
    land = part > np.kron(tide, wide)
    out = most.copy()
    rest = land & ~marks_ground._flood(land, land & (np.kron(out > tide, wide) > 0), True)
    while True:
        held = rest.reshape(rows, n, cols, n).sum(axis=(1, 3))
        i, j = np.unravel_index(int(held.argmax()), held.shape)
        if held[i, j] == 0:
            return out
        block = np.zeros_like(rest)
        block[i * n : (i + 1) * n, j * n : (j + 1) * n] = True
        piece = marks_ground._flood(land, rest & block, True)
        if piece.sum() >= SMALLEST_FROM_AFAR * n * n:
            out[i, j] = np.median(part[rest & block])
        rest &= ~piece


def tile_elevation(path: Path) -> np.ndarray:
    """A built tile's elevations in metres, NaN where it knows nothing."""
    from freesail.world.chart import Tile

    t = Tile.load(path)
    return np.where(t.elevation == t.nodata, np.nan, t.elevation * t.unit_m)


def harbours_elsewhere(
    region: str, others: dict[str, Any] | None = None, folder: Path | None = None
) -> list[tuple[int, int, np.ndarray]]:
    """The harbour patches of the last manifest's other regions as `coarse_of_fine` takes them,
    read from their tiles: a patch may lie under its neighbour's level 2 (Dartmouth's, the middle
    Channel's, under the western Channel's edge). NaN where a patch has no tile or knows nothing."""
    if others is None:
        others = _last_manifest().get("regions") or {}
    folder = folder or CHARTS_DIR / "tiles" / "3"
    span = round(tile_span_sec(3))
    out = []
    for other, spec in others.items():
        patches: dict[str, list[dict[str, Any]]] = {}
        for t in (spec.get("tiles") or {}).get("3") or [] if other != region else []:
            patches.setdefault(str(t.get("harbour")), []).append(t)
        for records in patches.values():
            south, west = (min(int(t[k]) for t in records) for k in ("south_sec", "west_sec"))
            north, east = (max(int(t[k]) for t in records) for k in ("south_sec", "west_sec"))
            shape = ((north - south) // span * TILE + TILE, (east - west) // span * TILE + TILE)
            block = np.full(shape, np.nan)
            for t in records:
                i = (int(t["south_sec"]) - south) // span * TILE
                j = (int(t["west_sec"]) - west) // span * TILE
                block[i : i + TILE, j : j + TILE] = tile_elevation(folder / f"{t['name']}.npz")
            out.append((south, west, block))
    return out


def point_in_polygon(lats: np.ndarray, lons: np.ndarray, poly: np.ndarray) -> np.ndarray:
    """An even-odd test of the grid of cell centres `lats` x `lons` against a polygon
    of (lat, lon) vertices: a boolean array (len(lats), len(lons))."""
    inside = np.zeros((len(lats), len(lons)), dtype=bool)
    n = len(poly)
    LAT, LON = np.meshgrid(lats, lons, indexing="ij")
    for i in range(n):
        y0, x0 = poly[i]
        y1, x1 = poly[(i + 1) % n]
        if y0 == y1:
            continue
        cond = (LAT > min(y0, y1)) & (LAT <= max(y0, y1))
        xcross = x0 + (LAT - y0) * (x1 - x0) / (y1 - y0)
        inside ^= cond & (LON < xcross)
    return inside


def apply_patches(
    elevation: np.ndarray, lats: np.ndarray, lons: np.ndarray, patches: list[Patch], log: Any
) -> tuple[np.ndarray, np.ndarray]:
    """Rasterise the patches over a tile's elevation (metres, positive up); returns the
    new elevation and a mask of the cells an override wrote. Prints the places where a
    depth patch and the modern grid disagree in open water beyond OVERRIDE_TOLERANCE_M."""
    out = elevation.copy()
    written = np.zeros(elevation.shape, dtype=bool)
    lat_min, lat_max = lats[0], lats[-1]
    lon_min, lon_max = lons[0], lons[-1]
    for p in patches:
        if (
            p.polygon[:, 0].max() < lat_min
            or p.polygon[:, 0].min() > lat_max
            or p.polygon[:, 1].max() < lon_min
            or p.polygon[:, 1].min() > lon_max
        ):
            continue
        # only the cells under the polygon's box are tested
        r0 = int(np.searchsorted(lats, p.polygon[:, 0].min()))
        r1 = int(np.searchsorted(lats, p.polygon[:, 0].max())) + 1
        c0 = int(np.searchsorted(lons, p.polygon[:, 1].min()))
        c1 = int(np.searchsorted(lons, p.polygon[:, 1].max())) + 1
        sub = point_in_polygon(lats[r0:r1], lons[c0:c1], p.polygon)
        if not sub.any():
            continue
        mask = np.zeros(elevation.shape, dtype=bool)
        mask[r0:r1, c0:c1] = sub
        if p.kind == "depth":
            modern = elevation[mask]
            sea = modern[(modern < 0) & ~np.isnan(modern)]
            if len(sea):
                diff = float(np.nanmean(sea) - p.elevation_m)
                if abs(diff) > OVERRIDE_TOLERANCE_M:
                    log(
                        f"  note: {p.override}/{p.name}: the period depth is "
                        f"{-p.elevation_m:.1f} m, the modern grid {-np.nanmean(sea):.1f} m "
                        f"(a difference of {diff:+.1f} m)"
                    )
        out[mask] = p.elevation_m
        written |= mask
    return out, written


# ---------------------------------------------------------------------------
# Features (C §5.2): checked, indexed
# ---------------------------------------------------------------------------

FEATURE_KINDS = frozenset(
    {
        "headland",
        "island",
        "rock",
        "ledge",
        "bank",
        "shoal",
        "drying",
        "tower",
        "castle",
        "church",
        "beacon",
        "mill",
        "light",
        "place",
        "anchorage",
        "road",
        "transit",
        "bottom",
        "mark",
        "hill",
        "town",
    }
)


def load_features(region: str) -> tuple[list[dict[str, Any]], Path]:
    path = CHARTS_DIR / "features" / f"{region}.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else {}
    features = list((doc or {}).get("features") or [])
    seen: set[str] = set()
    for f in features:
        for key in ("id", "kind", "name", "lat_deg", "lon_deg", "source", "says"):
            if key not in f:
                raise SystemExit(f"{path}: feature {f.get('id')!r} lacks {key!r}")
        if f["kind"] not in FEATURE_KINDS:
            raise SystemExit(f"{path}: feature {f['id']!r} kind {f['kind']!r} unknown")
        if f["id"] in seen:
            raise SystemExit(f"{path}: feature id {f['id']!r} given twice")
        seen.add(f["id"])
        if not str(f["source"]).strip():
            raise SystemExit(f"{path}: feature {f['id']!r} cites no source")
    return features, path


INDEX_CELL_DEG = 0.25


def index_cell(lat: float, lon: float) -> str:
    return f"{math.floor(lat / INDEX_CELL_DEG)},{math.floor(lon / INDEX_CELL_DEG)}"


def build_index(features: list[dict[str, Any]]) -> dict[str, Any]:
    cells: dict[str, list[str]] = {}
    for f in features:
        cells.setdefault(index_cell(float(f["lat_deg"]), float(f["lon_deg"])), []).append(f["id"])
    return {"cell_deg": INDEX_CELL_DEG, "cells": dict(sorted(cells.items()))}


# ---------------------------------------------------------------------------
# The build
# ---------------------------------------------------------------------------


class Build:
    def __init__(self, cache: Path, skip_fetch: bool, report: list[str]):
        self.cache = cache
        self.skip_fetch = skip_fetch
        self.no_ground = False
        self.report = report
        self.fetched: dict[str, list[Fetched]] = {k: [] for k in SOURCES}
        self.manifest: dict[str, Any] = {}

    def log(self, line: str) -> None:
        print(line, flush=True)
        self.report.append(line)

    # -- the region ----------------------------------------------------------------

    def build_region(self, region: str) -> dict[str, Any]:
        recipe = REGIONS[region]
        b = recipe["bounds"]
        fb = recipe["fetch"]
        self.log(f"Region {region}: {recipe['title']}")
        self.log("Fetching the sources:")
        gebco = fetch_gebco_extract(
            {
                "south": fb["south"] - 0.1,
                "north": fb["north"] + 0.1,
                "west": fb["west"] - 0.1,
                "east": fb["east"] + 0.1,
            },
            self.cache,
            self.skip_fetch,
            self.log,
        )
        self.fetched["gebco_2025"].append(gebco)
        emod = fetch_emodnet("elevation", fb, self.cache, self.skip_fetch, self.log)
        emod_max = fetch_emodnet("elevation_max", fb, self.cache, self.skip_fetch, self.log)
        self.fetched["emodnet_dtm_2024"] += [emod, emod_max]
        self.log("Reading them:")
        with zipfile.ZipFile(gebco.path) as z:
            asc = next(n for n in z.namelist() if n.endswith(".asc"))
            with z.open(asc) as f:
                tmp = self.cache / "gebco" / asc
                tmp.write_bytes(f.read())
        g_gebco = read_esri_ascii(tmp)
        g_emod = emodnet_grid(emod.path, "elevation")
        g_emod_max = emodnet_grid(emod_max.path, "elevation_max")
        self.log(
            f'  GEBCO {g_gebco.cols}x{g_gebco.rows} at {g_gebco.cell * 3600:.1f}"; '
            f'EMODnet {g_emod.cols}x{g_emod.rows} at {g_emod.cell * 3600:.2f}"'
        )
        patches, override_records = load_overrides(region)
        features, features_path = load_features(region)
        self.log(
            f"  {len(patches)} override patches in {len(override_records)} files; "
            f"{len(features)} features"
        )
        self.check_region(region, features, override_records)
        # level 2: the region whole
        out: dict[str, Any] = {
            "title": recipe["title"],
            "bounds": dict(b),
            "levels": [2, 3],
            "tiles": {},
            "coast": f"coast/{region}.geojson",
            "features": f"features/{region}.yaml",
            "index": f"features/{region}.index.json",
            "overrides": override_records,
            "harbours": recipe["harbours"],
        }
        ground = [] if self.no_ground else load_ground(region)
        if ground:
            # the marks' ground (package 147, 2b-i): the file and each entry's count. A build
            # without it lists none, and tools/marks_ground.py derives it from such a one alone
            out["ground"] = {
                "file": f"ground/{region}.yaml",
                "cells": {e["id"]: e["cells"] for e in ground},
            }
        # the region's tile lists, and the seam: a tile another region lists is that
        # region's, computed with this block but neither written again nor listed here
        tiles2 = tiles_over(2, b["south"], b["north"], b["west"], b["east"])
        harbour_tiles = {
            hname: tiles_over(3, hb["south"], hb["north"], hb["west"], hb["east"])
            for hname, hb in recipe["harbours"].items()
        }
        lost = ground_outside(
            ground_of(ground, 3), [t for ts in harbour_tiles.values() for t in ts]
        )
        if lost:
            raise SystemExit(f"{region}: the marks' ground lies in no harbour patch: {lost} cells")
        taken = tiles_listed_elsewhere(region)
        own2 = [(s, w) for s, w in tiles2 if f"2/{tile_name(s, w)}" not in taken]
        lost = ground_outside(ground_of(ground, 2), own2, 2)
        if lost:
            raise SystemExit(
                f"{region}: the marks' ground lies in no tile of its own: {lost} cells"
            )
        kept = sum(f"2/{tile_name(s, w)}" in taken for s, w in tiles2) + sum(
            f"3/{tile_name(s, w)}" in taken for ts in harbour_tiles.values() for s, w in ts
        )
        self.log(f"  tiles another region lists: {kept} kept (theirs; not written, not listed)")
        fill_level = None
        if recipe.get("fill_to_chart_datum") and recipe.get("fill_mean_level_m") is not None:
            # the block's own mean level, one figure (package 39d)
            level_m = float(recipe["fill_mean_level_m"])
            fill_level = mean_level_grid(fb)
            fill_level.values[:] = level_m
            self.log(
                f"  GEBCO's fill raised to the chart's datum by the block's own mean level, "
                f"{level_m:.2f} m (the recipe's fill_mean_level_m)"
            )
            out["fill_mean_level_m"] = level_m
        elif recipe.get("fill_to_chart_datum"):
            fill_level = mean_level_grid(fb)
            self.log(
                f"  GEBCO's fill raised to the chart's datum by the world's mean level, "
                f"{float(fill_level.values.min()):.2f} to {float(fill_level.values.max()):.2f} m"
            )
        if fill_level is not None:
            # absent where the grid's fill stands as fetched, as every region built without
            # it is listed (a rebuild of one lists it as the others are)
            out["fill_to_chart_datum"] = True
        # a harbour patch whose land the grid smears keeps the eleven's raise until a sheet
        # is read (`fill_raise: eleven`, package 93): its cells as they were built
        kept_fill: list[tuple[dict[str, float], Grid]] = []
        if fill_level is not None:
            eleven = None
            for hname, hb in recipe["harbours"].items():
                if hb.get("fill_raise") == "eleven":
                    eleven = eleven or mean_level_grid(fb, eleven_only=True)
                    kept_fill.append((hb, eleven))
                    self.log(
                        f"  harbour patch {hname}: GEBCO's fill raised by the eleven's mean "
                        "level within its box (fill_raise: eleven, until a sheet is read)"
                    )
        if recipe.get("skip_dry_tiles"):
            out["skip_dry_tiles"] = True
        # the harbours first: the region's own grid takes the ground under it from theirs, where
        # the recipe says so (`coarse_of_harbours`); a region built before the rule does not
        fine: list[tuple[int, int, np.ndarray]] = []
        level3: list[dict[str, Any]] = []
        for hname, ts in harbour_tiles.items():
            self.log(f"  harbour patch {hname}")
            level3 += self._build_level(
                3,
                ts,
                g_emod,
                g_emod_max,
                g_gebco,
                patches,
                False,
                region,
                harbour=hname,
                taken=taken,
                fill_level=fill_level,
                kept_fill=kept_fill,
                keep=fine,
            )
        if recipe.get("coarse_of_harbours"):
            out["coarse_of_harbours"] = True
            fine += harbours_elsewhere(region)
        else:
            fine = []
        out["tiles"]["2"] = self._build_level(
            2,
            tiles2,
            g_emod,
            g_emod_max,
            g_gebco,
            patches,
            True,
            region,
            taken=taken,
            fill_level=fill_level,
            kept_fill=kept_fill,
            skip_dry=bool(recipe.get("skip_dry_tiles")),
            fine=fine,
        )
        # a tile two harbours of the region share is written by both, the last one's standing:
        # each lists it as it is on the disk
        out["tiles"]["3"] = [
            sealed(t, CHARTS_DIR / "tiles" / "3" / f"{t['name']}.npz") for t in level3
        ]
        # the coast as drawn, from the tiles just written (package 147, step 3,
        # `tools/build_coast.py`): the datum's line
        import build_coast

        lines: list[str] = []
        build_coast.write_region(region, out, lines)
        for line in lines:
            self.log(line)
        out["coast"] = build_coast.path(region)
        # the index
        index_path = CHARTS_DIR / "features" / f"{region}.index.json"
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(json.dumps(build_index(features), indent=0), encoding="utf-8")
        kinds: dict[str, int] = {}
        for f in features:
            kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
        self.log("  features by kind: " + ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())))
        out["feature_count"] = len(features)
        out["features_by_kind"] = dict(sorted(kinds.items()))
        return out

    def _build_level(
        self,
        level: int,
        tiles: list[tuple[int, int]],
        g_emod: Grid,
        g_emod_max: Grid,
        g_gebco: Grid,
        patches: list[Patch],
        sweep_fill: bool,
        region: str,
        harbour: str | None = None,
        taken: frozenset[str] | set[str] = frozenset(),
        fill_level: Grid | None = None,
        kept_fill: list[tuple[dict[str, float], Grid]] | None = None,
        skip_dry: bool = False,
        fine: list[tuple[int, int, np.ndarray]] | None = None,
        keep: list[tuple[int, int, np.ndarray]] | None = None,
    ) -> list[dict[str, Any]]:
        """The tiles of one level over the region or a harbour patch: EMODnet sampled,
        GEBCO under it where EMODnet is unknown, the overrides written, the distance
        field derived over the whole block (so a shore beyond a tile's edge counts), and
        each tile written with its minimum depth. A tile in `taken` ('<level>/<name>',
        another region's: the seam) is computed with the block and is not written,
        listed or drawn in the coast. With `skip_dry` (the recipe's `skip_dry_tiles`), a
        tile all of whose cells stand above the datum is computed and not written or
        listed either (package 39d). `fine` holds the harbours' blocks a level-2 cell takes its
        ground from (`coarse_of_fine`); `keep` is given this block's, for that."""
        cell_sec = LEVELS[level]["cell_sec"]
        unit_m = LEVELS[level]["unit_m"]
        souths = sorted({s for s, _ in tiles})
        wests = sorted({w for _, w in tiles})
        rows = len(souths) * TILE
        cols = len(wests) * TILE
        south0, west0 = souths[0], wests[0]
        lats = south0 / 3600.0 + (np.arange(rows) + 0.5) * cell_sec / 3600.0
        lons = west0 / 3600.0 + (np.arange(cols) + 0.5) * cell_sec / 3600.0
        self.log(f"  level {level}: {len(tiles)} tiles, {cols}x{rows} cells")
        elev = g_emod.sample(lats, lons)
        under = g_gebco.sample(lats, lons)
        # GEBCO under everything: where EMODnet is unknown (the land, mostly) GEBCO's
        # height relative to mean sea level stands. Read against LAT that height is LOW
        # by mean sea level's height above LAT (package 39a: the low land behind St Malo
        # was drying ground, covered at high water); a recipe with `fill_to_chart_datum`
        # raises it by the world's mean level there (`mean_level_grid`)
        if fill_level is not None:
            raise_m = fill_level.sample(lats, lons)
            for box, grid in kept_fill or []:
                # within a `fill_raise: eleven` patch's box, by the cell's centre
                inside = ((lats >= box["south"]) & (lats <= box["north"]))[:, None] & (
                    (lons >= box["west"]) & (lons <= box["east"])
                )[None, :]
                raise_m = np.where(inside, grid.sample(lats, lons), raise_m)
            under = under + raise_m
        unknown = np.isnan(elev)
        elev = np.where(unknown, under, elev)
        if sweep_fill:
            # the shore swept for GEBCO's fill (spec M5 §33 item 16), once, over the region
            self._sweep_fill(unknown, under, lats, lons)
        shoal = g_emod_max.sample(lats, lons)
        elev, written = apply_patches(elev, lats, lons, patches, self.log)
        if fine:
            # before the ways: a river narrower than half a coarse cell is the most of none, and
            # is cut through the harbours' ground as it is at every level
            elev, took = coarse_of_fine(elev, south0, west0, fine)
            written = written | took
            self.log(f"    {int(took.sum()):,} cells take the harbours' ground under them")
        elev, written = apply_ways(
            elev, lats, lons, load_ways(region), load_beds(region), written, self.log
        )
        if not self.no_ground:
            # the marks' ground (package 147, 2b-i), after the patches: it trims them
            elev, written = apply_ground(
                load_ground(region), elev, lats, lons, written, self.log, level
            )
        if keep is not None:
            # as the tiles hold it, so that a patch read back from them gives the same
            unit = float(np.float32(unit_m))
            keep.append(
                (south0, west0, np.where(np.isnan(elev), np.nan, to_int16(elev, unit) * unit))
            )
        shoal = np.where(written, elev, shoal)
        land = (elev > 0.0) & ~np.isnan(elev)
        mid_lat = math.radians(float(lats[rows // 2]))
        cell_ns = cell_sec * M_PER_SEC_LAT
        cell_ew = cell_ns * math.cos(mid_lat)
        t0 = time.time()
        dist = distance_field(land, cell_ns, cell_ew)
        self.log(f"    distance field in {time.time() - t0:.1f} s")
        records = []
        dry = 0
        folder = CHARTS_DIR / "tiles" / str(level)
        folder.mkdir(parents=True, exist_ok=True)
        for s, w in tiles:
            if f"{level}/{tile_name(s, w)}" in taken:
                continue  # the seam: another region's tile
            r0 = int(round((s - south0) / cell_sec))
            c0 = int(round((w - west0) / cell_sec))
            block = elev[r0 : r0 + TILE, c0 : c0 + TILE]
            if skip_dry and level == 2 and bool(land[r0 : r0 + TILE, c0 : c0 + TILE].all()):
                dry += 1
                continue  # all land (package 39d): the corridor answers there
            shoal_block = shoal[r0 : r0 + TILE, c0 : c0 + TILE]
            dblock = dist[r0 : r0 + TILE, c0 : c0 + TILE]
            sea = (block < 0.0) & ~np.isnan(block)
            if sea.any():
                shoalest = np.where(np.isnan(shoal_block), block, shoal_block)
                min_depth = float(-np.max(shoalest[sea]))
            else:
                min_depth = float("nan")
            dist_cells = np.clip(np.rint(dblock / cell_ns), 0, 65535).astype(np.uint16)
            name = tile_name(s, w)
            path = folder / f"{name}.npz"
            save_tile(
                path,
                elevation=differenced(to_int16(block, unit_m)),
                predictor=np.int16(2),
                dist=dist_cells,
                level=np.int16(level),
                unit_m=np.float32(unit_m),
                cell_sec=np.float32(cell_sec),
                south_sec=np.int64(s),
                west_sec=np.int64(w),
                nodata=np.int16(NODATA),
                min_depth_m=np.float32(min_depth),
                overridden=written[r0 : r0 + TILE, c0 : c0 + TILE],
            )
            records.append(
                sealed(
                    {
                        "name": name,
                        "south_sec": s,
                        "west_sec": w,
                        "min_depth_m": None if math.isnan(min_depth) else round(min_depth, 1),
                        "bytes": 0,
                        **({"harbour": harbour} if harbour else {}),
                    },
                    path,
                )
            )
        total = sum(r["bytes"] for r in records)
        self.log(
            f"    written: {len(records)} tiles, {total:,} bytes compressed "
            f"({len(records) * TILE * TILE * 4:,} raw)"
        )
        if skip_dry:
            self.log(f"    tiles with no water, all above the datum: {dry} not written")
        return records

    # -- the blocks' checks (spec M6 §26; package 38) ----------------------------------

    def check_region(
        self,
        region: str,
        features: list[dict[str, Any]],
        override_records: list[dict[str, Any]],
        others: dict[str, Any] | None = None,
    ) -> list[str]:
        """The checks a block must pass, printed (docs/dev/ChartBlocks.md): the recipe's
        sources carry allowed licences; every feature lies within the region's bounds;
        every feature id is unique across the manifest's regions (`others`: the last
        manifest's regions, read when not given); no other name a feature goes by (`also`) is
        another feature's, in any region; every feature's source is in the
        references' form; every harbour patch (override) states its datum and the
        datum's height above the chart's; the fetch box covers the tiles that meet the
        bounds and the harbours whole; and how many of the region's tiles another region
        lists, kept as theirs (packages 39a and 39b). A failure is a `SystemExit` in words, after
        every check has been printed; the shore's sweep for GEBCO's fill is the build's
        (`_sweep_fill`), since it needs the grids."""
        recipe = REGIONS[region]
        b = recipe["bounds"]
        failures: list[str] = []
        self.log(f"Checks for the block {region}:")
        # 1. the licences
        for sid in recipe.get("sources") or []:
            s = SOURCES.get(sid)
            if s is None:
                failures.append(f"the recipe names the source '{sid}', which SOURCES has not")
            elif s["licence"] not in ALLOWED_LICENCES:
                failures.append(f"the source {sid} carries the licence {s['licence']}, not allowed")
        if not recipe.get("sources"):
            failures.append("the recipe names no sources")
        self.log(
            f"  licences: {', '.join(recipe.get('sources') or []) or 'none'} "
            f"({'allowed' if not failures else 'FAILED'})"
        )
        # 2. the features within the bounds, or within one of the region's harbour patches
        # (package 39a: Dartmouth's patch lies in channel-west's water, where channel-west
        # has no level-3 tile; the patch and the marks it is drawn from are the block's)
        boxes = [b, *(recipe.get("harbours") or {}).values()]
        outside = [
            f["id"]
            for f in features
            if not any(
                x["south"] <= float(f["lat_deg"]) <= x["north"]
                and x["west"] <= float(f["lon_deg"]) <= x["east"]
                for x in boxes
            )
        ]
        if outside:
            failures.append(f"features outside the region's bounds: {', '.join(outside)}")
        self.log(
            f"  features within the bounds: {len(features) - len(outside)} of {len(features)}"
            f" (a harbour patch's box counts as the region's)"
        )
        # 3. the ids unique across the manifest
        if others is None:
            others = _last_manifest().get("regions") or {}
        clashes = []
        mine = {f["id"] for f in features}
        every = {region: features}
        for other, spec in others.items():
            if other == region:
                continue
            path = CHARTS_DIR / spec.get("features", f"features/{other}.yaml")
            if not path.exists():
                continue
            doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            every[other] = doc.get("features") or []
            theirs = {f["id"] for f in every[other]}
            for fid in sorted(mine & theirs):
                clashes.append(f"{fid} (also in {other})")
        if clashes:
            failures.append(f"feature ids given in another region too: {', '.join(clashes)}")
        self.log(
            f"  ids unique across the manifest's regions: "
            f"{'yes' if not clashes else 'NO, ' + str(len(clashes)) + ' clash'}"
        )
        taken = names_taken(region, every)
        if taken:
            failures.append(f"other names (`also`) that are another feature's: {', '.join(taken)}")
        named = sum(len(f.get("also") or []) for f in features)
        self.log(
            f"  other names (`also`): {named} in this block, "
            f"{'none shared' if not taken else str(len(taken)) + ' SHARED'} with another feature"
        )
        # 4. the sources in the references' form
        odd = [
            f["id"]
            for f in features
            if not re.search(r"\b1[5-9]\d\d\b|\b20\d\d\b", str(f["source"]))
            and not any(form in str(f["source"]) for form in REFERENCE_FORMS)
        ]
        if odd:
            failures.append(
                f"feature sources not in the references' form (a work and its year, or a "
                f"named reference): {', '.join(odd)}"
            )
        self.log(
            f"  sources in the references' form: {len(features) - len(odd)} of {len(features)}"
        )
        # 5. the harbour patches' datum stated, and how sure its height is (package 147,
        # step 4: one of DATUM_SURE)
        undated = [
            r["file"]
            for r in override_records
            if not str(r.get("datum") or "").strip()
            or r.get("datum_above_chart_datum_m") is None
            or r.get("datum_above_sure") not in DATUM_SURE
        ]
        if undated:
            failures.append(f"overrides without a datum stated: {', '.join(undated)}")
        self.log(
            f"  harbour patches with their datum stated: "
            f"{len(override_records) - len(undated)} of {len(override_records)}"
        )
        # 6. the fetch box covers the tiles whole (package 39a): the level-2 tiles that
        # meet the bounds, and the harbour patches' level-3 tiles, reach past the bounds by
        # up to a tile (0.43 degrees at level 2); where the fetch falls short the tiles'
        # edge is GEBCO's at mean sea level against EMODnet's LAT (package 38's finding)
        fb = recipe["fetch"]
        need = [tiles_over(2, b["south"], b["north"], b["west"], b["east"])] + [
            tiles_over(3, h["south"], h["north"], h["west"], h["east"])
            for h in (recipe.get("harbours") or {}).values()
        ]
        short = []
        for level, ts in zip([2] + [3] * (len(need) - 1), need, strict=True):
            span = tile_span_sec(level) / 3600.0
            south = min(s for s, _ in ts) / 3600.0
            west = min(w for _, w in ts) / 3600.0
            north = max(s for s, _ in ts) / 3600.0 + span
            east = max(w for _, w in ts) / 3600.0 + span
            if fb["south"] > south or fb["north"] < north or fb["west"] > west or fb["east"] < east:
                short.append(
                    f"level {level} tiles {south:.2f} to {north:.2f} N, "
                    f"{_lon_words(west, 2)} to {_lon_words(east, 2)}"
                )
        if short:
            failures.append(f"the fetch box does not cover the tiles whole: {'; '.join(short)}")
        self.log(
            f"  the fetch box covers the tiles whole: {'yes' if not short else 'NO'} "
            f"({fb['south']:g} to {fb['north']:g} N, {_lon_words(fb['west'])} to "
            f"{_lon_words(fb['east'])})"
        )
        # 7. the seam (packages 39a and 39b): a tile another region lists is that region's
        taken = tiles_listed_elsewhere(region, others)
        shared = {
            2: [
                t
                for t in tiles_over(2, b["south"], b["north"], b["west"], b["east"])
                if f"2/{tile_name(*t)}" in taken
            ],
            3: [
                t
                for hb in (recipe.get("harbours") or {}).values()
                for t in tiles_over(3, hb["south"], hb["north"], hb["west"], hb["east"])
                if f"3/{tile_name(*t)}" in taken
            ],
        }
        self.log(
            f"  tiles another region lists: {len(shared[2]) + len(shared[3])} kept "
            f"(level 2: {len(shared[2])}, level 3: {len(shared[3])}; not written, not listed)"
        )
        for line in failures:
            self.log(f"  FAILED: {line}")
        if failures:
            raise SystemExit(f"the block {region} fails its checks: {'; '.join(failures)}")
        self.log(
            "  the block passes its checks (the shore's sweep for GEBCO's fill is the build's)."
        )
        return failures

    def _sweep_fill(
        self, unknown: np.ndarray, under: np.ndarray, lats: np.ndarray, lons: np.ndarray
    ) -> None:
        """The shore swept for GEBCO's fill (spec M5 §33 item 16): the cells EMODnet
        leaves unknown where GEBCO's fill reads water shallower than FILL_SWEEP_SHALLOW_M,
        which may be a town or a rock its fifteen-second cell straddled, clustered by
        FILL_SWEEP_CELL_DEG and printed largest first (the ten largest), for the block to
        patch or to say are water."""
        suspect = unknown & (under < 0.0) & (under > -FILL_SWEEP_SHALLOW_M)
        rr, cc = np.nonzero(suspect)
        total = int(len(rr))
        if total == 0:
            self.log("  the shore swept for GEBCO's fill: nothing suspect")
            return
        keys = np.floor(lats[rr] / FILL_SWEEP_CELL_DEG).astype(np.int64) * 100000 + np.floor(
            lons[cc] / FILL_SWEEP_CELL_DEG
        ).astype(np.int64)
        cells, counts = np.unique(keys, return_counts=True)
        order = np.argsort(-counts)
        self.log(
            f"  the shore swept for GEBCO's fill: {total} cells where EMODnet has nothing and "
            f"GEBCO reads under {FILL_SWEEP_SHALLOW_M:g} m of water, in {len(cells)} places of "
            f"{FILL_SWEEP_CELL_DEG:g} degrees; the largest:"
        )
        for k in order[:10]:
            key = int(cells[k])
            lat_cell, lon_cell = divmod(key, 100000)
            if lon_cell > 50000:  # a negative longitude's cell wrapped by divmod
                lon_cell -= 100000
                lat_cell += 1
            self.log(
                f"    {int(counts[k])} cells about {(lat_cell + 0.5) * FILL_SWEEP_CELL_DEG:.2f} N, "
                f"{abs((lon_cell + 0.5) * FILL_SWEEP_CELL_DEG):.2f} "
                f"{'W' if lon_cell < 0 else 'E'}"
            )

    # -- the corridor (spec M6 §26; package 38) --------------------------------------

    def build_corridor(self, name: str) -> dict[str, Any]:
        """Level 1 over the corridor's box from GEBCO's area extract: the extract at 15"
        sampled at the level's 30" cell centres (bilinear at the shared corner of four
        cells, which is their mean), NODATA beyond the fetch box, the distance field over
        the block so that a landfall is a landfall at a headland's scale, and each tile
        written under the corridor's own folder with its minimum depth; the manifest's
        entry records the source, the licence and the checksum of the extract."""
        recipe = CORRIDORS[name]
        level = int(recipe["level"])
        b = recipe["bounds"]
        source = SOURCES[recipe["source"]]
        if source["licence"] not in ALLOWED_LICENCES:
            raise SystemExit(f"the corridor's source carries {source['licence']}, not allowed")
        self.log(f"Corridor {name}: {recipe['title']}")
        self.log("Fetching the source:")
        fetched = fetch_gebco_extract(recipe["fetch"], self.cache, self.skip_fetch, self.log)
        self.fetched[recipe["source"]].append(fetched)
        self.log("Reading it:")
        with zipfile.ZipFile(fetched.path) as z:
            asc = next(n for n in z.namelist() if n.endswith(".asc"))
            tmp = self.cache / "gebco" / asc
            if not tmp.exists():
                with z.open(asc) as f:
                    tmp.write_bytes(f.read())
        grid = read_esri_ascii(tmp)
        self.log(f'  GEBCO {grid.cols}x{grid.rows} at {grid.cell * 3600:.1f}"')
        cell_sec = LEVELS[level]["cell_sec"]
        unit_m = LEVELS[level]["unit_m"]
        tiles = tiles_over(level, b["south"], b["north"], b["west"], b["east"])
        souths = sorted({s for s, _ in tiles})
        wests = sorted({w for _, w in tiles})
        rows, cols = len(souths) * TILE, len(wests) * TILE
        south0, west0 = souths[0], wests[0]
        lats = south0 / 3600.0 + (np.arange(rows) + 0.5) * cell_sec / 3600.0
        lons = west0 / 3600.0 + (np.arange(cols) + 0.5) * cell_sec / 3600.0
        self.log(f"  level {level}: {len(tiles)} tiles, {cols}x{rows} cells")
        elev = grid.sample(lats, lons)
        land = (elev > 0.0) & ~np.isnan(elev)
        mid_lat = math.radians(float(lats[rows // 2]))
        cell_ns = cell_sec * M_PER_SEC_LAT
        cell_ew = cell_ns * math.cos(mid_lat)
        t0 = time.time()
        dist = distance_field(land, cell_ns, cell_ew)
        self.log(f"    distance field in {time.time() - t0:.1f} s")
        folder = CHARTS_DIR / str(recipe["folder"])
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*.npz"):
            old.unlink()  # the corridor is rebuilt whole
        # a layer beside another (package 106a): where the first's committed tile of the
        # same name has data, this layer writes NODATA (the first answers there alone)
        first_folder = None
        if recipe.get("beside"):
            first_folder = CHARTS_DIR / str(CORRIDORS[str(recipe["beside"])]["folder"])
        records = []
        for s, w in tiles:
            r0 = int(round((s - south0) / cell_sec))
            c0 = int(round((w - west0) / cell_sec))
            block = elev[r0 : r0 + TILE, c0 : c0 + TILE]
            dblock = dist[r0 : r0 + TILE, c0 : c0 + TILE]
            first = first_folder / f"{tile_name(s, w)}.npz" if first_folder else None
            if first is not None and first.exists():
                with np.load(first) as z:
                    known = undifferenced(z["elevation"]) != int(z["nodata"])
                block = np.where(known, np.nan, block)
                dblock = np.where(known, 0.0, dblock)
                self.log(
                    f"    {tile_name(s, w)}: beside {recipe['beside']}'s tile, "
                    f"{int(known.sum())} cells its own"
                )
            if np.all(np.isnan(block)):
                continue
            sea = (block < 0.0) & ~np.isnan(block)
            min_depth = float(-np.max(block[sea])) if sea.any() else float("nan")
            dist_cells = np.clip(np.rint(dblock / cell_ns), 0, 65535).astype(np.uint16)
            # the shoalest sounding of each block of CORRIDOR_MIN_BLOCK cells, so that the
            # grounding check's short-circuit holds over the open sea of a tile that spans
            # a coast (a corridor tile is four degrees and a quarter across)
            n = CORRIDOR_MIN_BLOCK
            blocks = block.reshape(TILE // n, n, TILE // n, n)
            sea_blocks = np.where(np.isnan(blocks) | (blocks >= 0.0), np.nan, blocks)
            with np.errstate(invalid="ignore"):
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", category=RuntimeWarning)
                    min_blocks = -np.nanmax(sea_blocks, axis=(1, 3)).astype(np.float32)
            # each block takes the shoalest of itself and its eight neighbours, so that a
            # ship at a block's edge (her ends a cell off) reads one value at the runtime
            padded = np.pad(min_blocks, 1, mode="constant", constant_values=np.nan)
            stack = np.stack(
                [
                    padded[i : i + min_blocks.shape[0], j : j + min_blocks.shape[1]]
                    for i in range(3)
                    for j in range(3)
                ]
            )
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", category=RuntimeWarning)
                min_blocks = np.nanmin(stack, axis=0).astype(np.float32)
            tname = tile_name(s, w)
            path = folder / f"{tname}.npz"
            save_tile(
                path,
                elevation=differenced(to_int16(block, unit_m)),
                predictor=np.int16(2),
                dist=dist_cells,
                level=np.int16(level),
                unit_m=np.float32(unit_m),
                cell_sec=np.float32(cell_sec),
                south_sec=np.int64(s),
                west_sec=np.int64(w),
                nodata=np.int16(NODATA),
                min_depth_m=np.float32(min_depth),
                min_blocks_m=min_blocks,
                min_block_cells=np.int16(n),
            )
            records.append(
                {
                    "name": tname,
                    "south_sec": s,
                    "west_sec": w,
                    "min_depth_m": None if math.isnan(min_depth) else round(min_depth, 1),
                    "bytes": path.stat().st_size,
                    "sha256": sha256_of(path),
                }
            )
        total = sum(r["bytes"] for r in records)
        self.log(
            f"    written: {len(records)} tiles, {total:,} bytes compressed "
            f"({len(records) * TILE * TILE * 4:,} raw with the distance field)"
        )
        return {
            "title": recipe["title"],
            "level": level,
            "bounds": dict(b),
            "fetch": dict(recipe["fetch"]),
            "datum": recipe["datum"],
            "source": recipe["source"],
            "licence": source["licence"],
            "fetched_sha256": fetched.sha256,
            "folder": recipe["folder"],
            "committed": True,
            **({"beside": recipe["beside"]} if recipe.get("beside") else {}),
            "built_by": f"python tools/build_charts.py --corridor {name}",
            "note": (
                "committed (spec M6 §26, the owner's ruling 5): the one level-1 folder the "
                "repository carries, so that a clone plays the voyage; the runtime reads these "
                "tiles under every region of a chart that names the corridor"
            )
            if not recipe.get("beside")
            else (
                f"committed beside {recipe['beside']} (package 106a): read after it, under "
                "every region of a chart that names it in `corridors_beside`; a tile both "
                "list is the first's, its NODATA cells filled from this layer's at load"
            ),
            "tiles": records,
            "bytes": total,
        }

    # -- the world and the Atlantic ----------------------------------------------------

    def build_gebco_levels(self, world: bool, atlantic: bool) -> dict[str, Any]:
        """Levels 0 and 1 from GEBCO's eight global GeoTIFF tiles: decimated by ten
        for the world (2.5'), by two for the Atlantic (30\"); the world committed, the
        Atlantic left in the tiles folder for the developer and not committed."""
        out: dict[str, Any] = {}
        if not (world or atlantic):
            return out
        self.log("The world and the Atlantic from GEBCO's global tiles:")
        z = fetch_url(
            GEBCO_ZIP_URL,
            self.cache / "gebco" / "gebco_2025_geotiff.zip",
            self.skip_fetch,
            self.log,
        )
        self.fetched["gebco_2025"].append(z)
        jobs = []
        if world:
            jobs.append((0, 10, WORLD))
        if atlantic:
            jobs.append((1, 2, ATLANTIC))
        with zipfile.ZipFile(z.path) as zf:
            names = sorted(n for n in zf.namelist() if n.endswith(".tif"))
            for level, factor, box in jobs:
                self.log(f"  level {level}: decimating by {factor}")
                grids = []
                for n in names:
                    m = re.match(
                        r"gebco_2025_n(-?[\d.]+)_s(-?[\d.]+)_w(-?[\d.]+)_e(-?[\d.]+)\.tif", n
                    )
                    north, south, west, east = (float(x) for x in m.groups())
                    if (
                        east <= box["west"]
                        or west >= box["east"]
                        or north <= box["south"]
                        or south >= box["north"]
                    ):
                        continue
                    tmp = self.cache / "gebco" / n
                    if not tmp.exists():
                        with zf.open(n) as src, open(tmp, "wb") as dst:
                            while True:
                                chunk = src.read(1 << 24)
                                if not chunk:
                                    break
                                dst.write(chunk)
                    grids.append(decimate_tiff(tmp, factor, self.log))
                out[str(level)] = self._write_gebco_level(level, grids, box)
        return out

    def _write_gebco_level(
        self, level: int, grids: list[Grid], box: dict[str, float]
    ) -> dict[str, Any]:
        cell_sec = LEVELS[level]["cell_sec"]
        unit_m = LEVELS[level]["unit_m"]
        folder = CHARTS_DIR / "tiles" / str(level)
        folder.mkdir(parents=True, exist_ok=True)
        tiles = tiles_over(level, box["south"], box["north"], box["west"], box["east"])
        records = []
        for s, w in tiles:
            lats, lons = cell_centres(level, s, w)
            block = np.full((TILE, TILE), np.nan, dtype=np.float32)
            for g in grids:
                if lats[-1] < g.south or lats[0] > g.north or lons[-1] < g.west or lons[0] > g.east:
                    continue
                # the decimated grid's cells are the level's cells exactly: take them
                r = np.rint((lats - g.south) / g.cell - 0.5).astype(np.int64)
                c = np.rint((lons - g.west) / g.cell - 0.5).astype(np.int64)
                rok = (r >= 0) & (r < g.rows)
                cok = (c >= 0) & (c < g.cols)
                sub = g.values[np.clip(r, 0, g.rows - 1)][:, np.clip(c, 0, g.cols - 1)]
                take = rok[:, None] & cok[None, :]
                block = np.where(take & np.isnan(block), sub, block)
            if np.all(np.isnan(block)):
                continue
            sea = (block < 0.0) & ~np.isnan(block)
            min_depth = float(-np.max(block[sea])) if sea.any() else float("nan")
            if not sea.any():
                continue  # tiles all land dropped: the picture keeps its coast (C §5.3)
            clip = LEVELS[level].get("land_clip_m")
            if clip is not None:
                block = np.where(block > clip, np.float32(clip), block)
            name = tile_name(s, w)
            path = folder / f"{name}.npz"
            save_tile(
                path,
                elevation=differenced(to_int16(block, unit_m)),
                predictor=np.int16(2),
                level=np.int16(level),
                unit_m=np.float32(unit_m),
                cell_sec=np.float32(cell_sec),
                south_sec=np.int64(s),
                west_sec=np.int64(w),
                nodata=np.int16(NODATA),
                min_depth_m=np.float32(min_depth),
            )
            records.append(
                {
                    "name": name,
                    "south_sec": s,
                    "west_sec": w,
                    "min_depth_m": None if math.isnan(min_depth) else round(min_depth, 1),
                    "bytes": path.stat().st_size,
                    "sha256": sha256_of(path),
                }
            )
        total = sum(r["bytes"] for r in records)
        self.log(f"    level {level}: {len(records)} tiles, {total:,} bytes compressed")
        return {"level": level, "bounds": dict(box), "tiles": records, "bytes": total}

    # -- the manifest ----------------------------------------------------------------

    def write_manifest(
        self,
        regions: dict[str, Any],
        gebco_levels: dict[str, Any],
        notes: dict[str, Any],
        corridors: dict[str, Any] | None = None,
    ) -> Path:
        """The manifest, whole: the regions and the corridors built this run beside those
        the last manifest lists and this run did not touch (package 38: a `--region` or a
        `--corridor` build leaves every other's tiles and entry as they were, their tiles
        checked present), the sources with every fetch this run made and, for a source
        this run did not fetch, the last manifest's record of it (the checksums the carried
        entries were built from), the charts over the regions present, and the notes."""
        for sid, s in SOURCES.items():
            if s["licence"] not in ALLOWED_LICENCES:
                raise SystemExit(f"source {sid} carries the licence {s['licence']}, not allowed")
        last = _last_manifest()
        regions = dict(regions)
        for name, spec in (last.get("regions") or {}).items():
            if name in regions:
                if spec.get("heights"):
                    # package 147: a region's heights layer was built on its depth tiles'
                    # land; rebuilt, the layer is dropped and must be built again
                    self.log(
                        f"The region {name} is rebuilt: its heights layer is dropped; build "
                        "it again with tools/build_heights.py."
                    )
                continue
            if name not in REGIONS:
                self.log(f"The last manifest's region {name} is not in REGIONS: dropped.")
                continue
            if not _tiles_present(spec.get("tiles") or {}, CHARTS_DIR / "tiles"):
                self.log(f"The last manifest's region {name} has tiles missing: dropped.")
                continue
            regions[name] = {
                **spec,
                "tiles": {
                    level: seal_kept(name, records or [], CHARTS_DIR / "tiles" / str(level))
                    for level, records in (spec.get("tiles") or {}).items()
                },
            }
            self.log(f"The region {name} kept as the last manifest lists it.")
        corridors = dict(corridors or {})
        for name, spec in (last.get("corridors") or {}).items():
            if name in corridors or name not in CORRIDORS:
                continue
            folder = CHARTS_DIR / str(spec.get("folder") or f"tiles/{spec.get('level', 1)}")
            if not all((folder / f"{t['name']}.npz").exists() for t in spec.get("tiles") or []):
                self.log(f"The last manifest's corridor {name} has tiles missing: dropped.")
                continue
            corridors[name] = {**spec, "tiles": seal_kept(name, spec.get("tiles") or [], folder)}
            self.log(f"The corridor {name} kept as the last manifest lists it.")
        # the order of the recipes, so that the manifest reads the same whatever was built
        regions = {k: regions[k] for k in REGIONS if k in regions}
        corridors = {k: corridors[k] for k in CORRIDORS if k in corridors}
        charts: dict[str, Any] = {}
        for cname, cspec in CHARTS.items():
            present = [r for r in cspec["regions"] if r in regions]
            absent = [r for r in cspec["regions"] if r not in regions]
            layers = [c for c in cspec.get("layers") or [] if c in corridors]
            for c in cspec.get("layers") or []:
                if c not in corridors:
                    self.log(f"The chart {cname} names the layer {c}, not built: left out.")
            charts[cname] = {
                "title": cspec["title"],
                "regions": present,
                **({"layers": layers} if layers else {}),
                **({"regions_not_built": absent} if absent else {}),
            }
        sources = {}
        last_sources = last.get("sources") or {}
        for sid, s in SOURCES.items():
            fetched = [f.record() for f in self.fetched[sid]]
            # the earlier fetches carried over, the regions' and the corridor's that this
            # run did not fetch again (package 39a: a block's build fetched the source
            # anew and the others' records were dropped, the Channel's GEBCO extract
            # among them when the corridor was built); this run's after them
            files = {f["file"] for f in fetched}
            carried = [
                f
                for f in (last_sources.get(sid) or {}).get("fetched") or []
                if f.get("file") not in files
            ]
            if fetched:
                fetched = carried + fetched
                carried = []
            status = s.get("held") or (
                "fetched"
                if fetched
                else ("fetched in an earlier build" if carried else "not fetched in this build")
            )
            sources[sid] = source_record(sid, carried + fetched, status)
        hand = (
            sorted((CHARTS_DIR / "features").glob("*.yaml"))
            + sorted((CHARTS_DIR / "overrides").glob("*/*.yaml"))
            + sorted((CHARTS_DIR / "ground").glob("*.yaml"))
            # the tide's table: the raise to the datum and the marks' ground's floor are its
            + [TIDES_CONSTITUENTS]
        )
        h = hashlib.sha256(Path(__file__).read_bytes())
        for p in hand:
            h.update(p.read_bytes())
        for sid in SOURCES:
            for f in sources[sid]["fetched"]:
                h.update(str(f["sha256"]).encode())
        attribution = attribution_text()
        world = _fetched_level(gebco_levels.get("0"), 0, WORLD, "--world", last.get("world"))
        world["tiles"] = seal_kept("the world", world["tiles"], CHARTS_DIR / "tiles" / "0")
        manifest = {
            "format": 1,
            "built": _today(),
            "tool": "tools/build_charts.py",
            "build_hash": h.hexdigest()[:16],
            "levels": {
                str(k): {
                    "cell_sec": v["cell_sec"],
                    "tile_cells": TILE,
                    "unit_m": v["unit_m"],
                    "use": v["use"],
                    "datum": SOURCES["gebco_2025"]["datum"]
                    if k < 2
                    else SOURCES["emodnet_dtm_2024"]["datum"],
                }
                for k, v in LEVELS.items()
            },
            "nodata": NODATA,
            # the charts (spec M6 §26; package 38): each the regions it holds and the
            # corridor under them; `load_chart` takes a chart's name or a region's
            "charts": charts,
            "regions": regions,
            # the corridor (package 38): level 1 over the voyage's water, committed
            "corridors": corridors,
            # the tide's regions (package 94): bounds alone, for the gauges' membership
            "tide_regions": {k: dict(v) for k, v in TIDE_REGIONS.items()},
            # the world and the Atlantic are built by --world and --atlantic on the
            # developer's machine and never committed (spec M5 §10): the manifest says so,
            # lists their tiles only when this build made them, and the runtime reads
            # only the tiles that are present
            "world": world,
            "atlantic": _fetched_level(gebco_levels.get("1"), 1, ATLANTIC, "--atlantic"),
            "sources": sources,
            "attribution": attribution,
            "notes": notes,
        }
        path = CHARTS_DIR / "manifest.yaml"
        # written beside and moved into its place at the end: a build that died between the two
        # writes left a manifest without the tide's open edges, and the next build's raise and
        # highest tide with it (package 147; up to 1.3 m and 2.8 m in channel-west)
        part = path.with_suffix(".part")

        def write() -> None:
            part.write_text(
                MANIFEST_HEAD
                + yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True, width=100),
                encoding="utf-8",
            )

        write()
        # package 112 (the lead's ruling of 2026-11-14): the tide's open edges, kept only
        # along the stretches where the chart just written answers water beyond them, so
        # that a box over the land opens no block's edge; written beside the tide regions and
        # read by the tide (and so by the fill raise) as data
        stretches = self.open_stretches(part, manifest)
        items = list(manifest.items())
        at = [k for k, _ in items].index("tide_regions") + 1
        items.insert(at, ("open_edges", stretches))
        manifest = dict(items)
        write()
        part.replace(path)
        return path

    def open_stretches(self, path: Path, manifest: dict[str, Any]) -> dict[str, Any]:
        """The tide's open edges for the manifest at `path` (`tide.candidate_edges`, package
        94's rule over the boxes), kept where the chart answers water just beyond
        (`tide.water_stretches`): the water of the manifest's first chart, or of its
        regions where it names none."""
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from freesail.world import chart as world_chart
        from freesail.world import tide as world_tide
        from freesail.world.geo import Position

        for cache in (
            world_tide._REGION_BOUNDS,
            world_tide._CHARTED_BOUNDS,
            world_tide._OPEN_STRETCHES,
        ):
            cache.pop(str(path), None)
        edges, blocks = world_tide.candidate_edges(path, TIDES_CONSTITUENTS)
        names = list(manifest.get("charts") or {}) or list(manifest.get("regions") or {})
        charts = [world_chart.Chart(n, manifest, CHARTS_DIR) for n in names[:1]]

        def is_water(lat: float, lon: float) -> bool:
            for c in charts:
                d = c.depth_at(Position(lat, lon))
                if d is not None:
                    return d > 0.0
            return False

        try:
            stretches = world_tide.water_stretches(edges, blocks, is_water)
        except world_chart.ChartError as e:
            # a tile the manifest lists and the chart cannot read stops the build, named
            raise SystemExit(f"the tide's open edges could not be read from the chart: {e}") from e
        self.log(
            f"The tide's open edges: {len(edges)} edges of the boxes, {len(stretches)} "
            "stretches facing water"
        )
        # the stretches alone: the tide reads them and nothing else (the rule is
        # `tide.water_stretches`'s, its step `tide.OPEN_EDGE_STEP_DEG`)
        return {"stretches": [list(x) for x in stretches]}


def _last_manifest() -> dict[str, Any]:
    """The manifest as it stands before this build, or {} when there is none."""
    path = CHARTS_DIR / "manifest.yaml"
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _lon_words(lon: float, places: int | None = None) -> str:
    """A longitude as the checks print it: '3.45 W', '0.5 E'."""
    v = abs(float(lon))
    words = f"{v:.{places}f}" if places is not None else f"{v:g}"
    return words + (" W" if lon < 0 else " E")


def tiles_listed_elsewhere(region: str, others: dict[str, Any] | None = None) -> set[str]:
    """The seam (packages 39a and 39b): the tiles, as '<level>/<name>', that a region of
    the last manifest other than `region` lists (`others`: its regions, read when not
    given). A level's tiles are on one grid for every region, so a region's edge column
    may meet its neighbour's bounds too; such a tile is the region's that listed it first,
    and the neighbour's build computes it with its block but neither writes it again nor
    lists it (`Build.build_region`), and the coast is not drawn over it."""
    if others is None:
        others = _last_manifest().get("regions") or {}
    out: set[str] = set()
    for other, spec in others.items():
        if other == region:
            continue
        for level, records in (spec.get("tiles") or {}).items():
            out.update(f"{level}/{t['name']}" for t in records or [])
    return out


def _tiles_present(tiles: dict[str, Any], folder: Path) -> bool:
    """Whether every tile a region's manifest entry lists is on disk."""
    for level, records in tiles.items():
        for t in records or []:
            if not (folder / str(level) / f"{t['name']}.npz").exists():
                return False
    return True


def _fetched_level(
    built: dict[str, Any] | None,
    level: int,
    box: dict[str, float],
    flag: str,
    last: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """The manifest's entry for a level the tool builds from GEBCO's global tiles: the
    Atlantic at level 1, built on the developer's machine and not committed (spec M5
    §10), and the world's level 0, committed over the Atlantic and the Mediterranean
    since package 112. Its box, the flag that builds it and its tiles when this build made
    them; for the committed world, the last manifest's tiles when this build did not and
    they are present (carried as a corridor is, so that a region's build keeps them)."""
    committed = level == 0
    entry: dict[str, Any] = {
        "level": level,
        "bounds": {k: v for k, v in box.items() if k != "level"},
        "committed": committed,
        "built_by": f"python tools/build_charts.py {flag}",
        "note": (
            "committed (package 112, the lead's ruling): the Atlantic and the Mediterranean; "
            "the runtime reads these tiles under a chart of the manifest's charts, after "
            "every layer, and never under a chart of one region; the rest of the world, "
            "built later, moves no tile laid now"
            if committed
            else "built by the tool on the developer's machine and not committed; the "
            "runtime reads the tiles that are present under tiles/<level>/ and nothing else"
        ),
    }
    if built:
        entry["tiles"] = built["tiles"]
        entry["bytes"] = built["bytes"]
    elif (
        committed
        and last
        and last.get("tiles")
        and all(
            (CHARTS_DIR / "tiles" / str(level) / f"{t['name']}.npz").exists() for t in last["tiles"]
        )
    ):
        entry["tiles"] = last["tiles"]
        entry["bytes"] = last.get("bytes")
    else:
        entry["tiles"] = []
    return entry


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "--cache", type=Path, default=DEFAULT_CACHE, help="the fetch cache, outside the repository"
    )
    ap.add_argument(
        "--region",
        action="append",
        default=None,
        help="a region to build; every other region's tiles and manifest entry are left as "
        "they are (default: every region, unless --corridor or --check is given)",
    )
    ap.add_argument(
        "--corridor",
        action="append",
        default=None,
        help="a corridor to build from GEBCO at level 1 (atlantic-corridor), committed",
    )
    ap.add_argument(
        "--check",
        action="append",
        default=None,
        help="print the checks a block must pass for a region, without fetching or building "
        "(the shore's sweep for GEBCO's fill needs the build)",
    )
    ap.add_argument("--world", action="store_true", help="build level 0 from GEBCO's global tiles")
    ap.add_argument("--atlantic", action="store_true", help="build level 1 (not committed)")
    ap.add_argument(
        "--reuse-world",
        action="store_true",
        help="keep the world level as the last manifest lists it, instead of decimating the "
        "globe again (a region's rebuild after a change of its hand-made files)",
    )
    ap.add_argument("--skip-fetch", action="store_true", help="use the cache only; refuse to fetch")
    ap.add_argument(
        "--no-ground",
        action="store_true",
        help="leave the marks' ground out: the chart tools/marks_ground.py derives it from, never "
        "one to keep (build again without this after it)",
    )
    ap.add_argument("--report", type=Path, default=None, help="write the report here too")
    ap.add_argument(
        "--notes",
        type=Path,
        default=None,
        help="a YAML file of notes for the manifest (the C §7 checks)",
    )
    args = ap.parse_args(argv)
    report: list[str] = []
    build = Build(args.cache, args.skip_fetch, report)
    build.no_ground = args.no_ground
    if args.check:
        # the block's checks alone (package 38): the hand-made files against the recipe
        # and the last manifest; nothing fetched, nothing written
        for region in args.check:
            if region not in REGIONS:
                raise SystemExit(f"no recipe for the region {region!r} in REGIONS")
            _, override_records = load_overrides(region)
            features, _ = load_features(region)
            build.check_region(region, features, override_records)
        if args.report:
            args.report.write_text("\n".join(report) + "\n", encoding="utf-8")
        return 0
    args.cache.mkdir(parents=True, exist_ok=True)
    regions = {}
    wanted = args.region
    if wanted is None and not args.corridor:
        wanted = list(REGIONS)
    for region in wanted or []:
        if region not in REGIONS:
            raise SystemExit(f"no recipe for the region {region!r} in REGIONS")
        regions[region] = build.build_region(region)
    corridors = {}
    for name in args.corridor or []:
        if name not in CORRIDORS:
            raise SystemExit(f"no recipe for the corridor {name!r} in CORRIDORS")
        corridors[name] = build.build_corridor(name)
    gebco_levels = build.build_gebco_levels(args.world, args.atlantic)
    if args.reuse_world and "0" not in gebco_levels:
        # the world level as the last manifest lists it, its tiles checked present
        last = yaml.safe_load((CHARTS_DIR / "manifest.yaml").read_text(encoding="utf-8"))
        world = (last or {}).get("world")
        present = bool(world and world.get("tiles")) and all(
            (CHARTS_DIR / "tiles" / "0" / f"{t['name']}.npz").exists() for t in world["tiles"]
        )
        if not present:
            build.log("--reuse-world: the world level is not present; the manifest says so.")
        else:
            gebco_levels["0"] = world
            for f in (last.get("sources") or {}).get("gebco_2025", {}).get("fetched", []):
                if f.get("file", "").endswith("gebco_2025_geotiff.zip"):
                    build.fetched["gebco_2025"].append(
                        Fetched(Path(f["file"]), f["url"], f["retrieved"], f["sha256"], f["bytes"])
                    )
            build.log("The world level kept as the last manifest lists it (--reuse-world).")
    notes_path = args.notes or CHARTS_DIR / "unverified-checks.yaml"
    notes = yaml.safe_load(notes_path.read_text(encoding="utf-8")) if notes_path.exists() else {}
    path = build.write_manifest(regions, gebco_levels, notes, corridors)
    build.log(f"Manifest written: {path}")
    if args.report:
        args.report.write_text("\n".join(report) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
