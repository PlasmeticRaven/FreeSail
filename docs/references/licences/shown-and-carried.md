# What each source asks to be shown, and what goes with the data

The sources of the chart and the tides, as `tools/build_charts.py` names them (`SOURCES`), and the
weather's two, read against each licence kept beside this note. This is a reading of the texts for
the project and not legal advice.

**Where the game shows the notices:** the sources go, whole, into one credits section a player
can open, out of the way of play (the owner's word of 2026-12-11): the **credits** tab of the
game's harbour, which shows the manifest's `attribution`, and the weather's two sources in its own
words, whether a game is in play or not.
Beside the data, in the repository and in every download, go:
- the manifest (`data/charts/manifest.yaml`), with each source's licence, attribution,
  retrieval and checksums;
- the licence texts under `docs/references/licences/`;
- `data/charts/heights/LICENCE.md`.

**No licence here asks for more than that,** but the foot of Météo-France's sheet asks for its
leave, which is not recorded (the table, and `meteo-france-fiches.md`). None asks that its notice
be drawn on the chart or with the data on screen, that a link be live, or that a logo be shown (the
Copernicus licence gives no right to a logo, and none is used).

| Source | What it asks to be SHOWN to the public, and how | What must GO WITH the data when passed on | Does a credits section, with the notices beside the data, meet it? |
|---|---|---|---|
| **GEBCO_2025 Grid** (public domain; `gebco-terms-of-use.md`) | "Acknowledge the source of The GEBCO Grid", in the form its documentation gives: "GEBCO Compilation Group (2025) GEBCO 2025 Grid (doi:...)". No manner is set. | Nothing beyond the acknowledgement. Also: no suggestion of official status or endorsement, no misrepresentation, and not for navigation (a disclaimer). | Yes. The acknowledgement stands in the attribution with its clause, "placed in the public domain by GEBCO's terms of use; not to be used for navigation" (the lead's list of 2026-12-12, e). |
| **EMODnet Bathymetry DTM 2024** (CC BY 4.0; `cc-by-4.0.txt`) | Section 3(a)(1): the creator and the attribution they designate; the licence named, with its text or its URI; and that the material was modified, if it was. Section 3(a)(2): "in any reasonable manner based on the medium, means, and context", and the URI "to the extent reasonably practicable". | The same notices, retained (3(a)(1)(A)). No added terms or technological measures that restrict the licence's rights (2(a)(5)(B)). | Yes. The attribution now names the licence with its URI as text, and says the data were resampled to the chart's grids and merged with other sources (the lead's list of 21:25). Its text is beside the data. The URI need not be a live link. |
| **Copernicus DEM GLO-30** (`copernicus-dem-glo-30.md`) | Article 6(a)/(b): "inform the General Public of the source" by the notice, for adapted data "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". No manner is set. 6(d): no impression of endorsement. | 6(c): the liability sentence, "in a licence or any legal warning or notice covering their distribution". 6(e): whoever passes the data on is bound by the same. Article 7's indemnity binds the user. | Yes. The notice and the liability sentence stand in the attribution (the credits section), with the licence named (COP-DEM-GLO-30-F) and the change said, in the manifest and in `data/charts/heights/LICENCE.md` beside the tiles, which is the notice the data go out under in the repository and in every download. |
| **TICON** (CC BY 4.0; `cc-by-4.0.txt`), the tide's constants in `data/tides/constituents.yaml`, which give the highest tide the heights are held above and the raise to the chart's datum | As for EMODnet: the creators and their citation, the licence named with its URI, and the change (the gauges' constants interpolated between them). | The same notices, retained; no added terms. | Yes. Its attribution, the licence and the change, stands in the attribution (the manifest's source `ticon`). |
| **Shom, Références Altimétriques Maritimes (RAM)**, 2025 edition (Licence Ouverte 2.0; `licence-ouverte-2.0.md`), the French gauges' mean levels in the same file | "Mentionner la paternité de l'Information": its source, the Shom and the RAM, and **the date of its last update**. The Shom's own record of the RAM sets the form: "Shom, 2025. Références Altimétriques Maritimes, https://dx.doi.org/10.17183/MAREE_COURANTS_RAM". | The same mention; no suggestion of the Shom's endorsement. | Yes. The attribution gives the Shom's citation word for word, the edition, the licence, the change and the date (the manifest's source `shom_ram`). The date is the record's own, its revision of 6 June 2024 (`MAREE_COURANTS_RAM` in the Shom's catalogue at services.data.shom.fr, read 2026-12-22). The 2025 edition's description of its contents, dated July 2025, says the edition brought minor changes and the DOI. |
| **Historic England, the National Heritage List for England** (OGL v3.0; `ogl-3.0.md`): the places of two castles in `data/charts/features/channel-mid.yaml`, and of the house a leading line's bearing is taken to in `channel-west.yaml` | The provider's own statement, by its open data terms: "© Historic England [year]. Contains Ordnance Survey data © Crown copyright and database right [year]", and a link to the licence where possible. | The same statement; no suggestion of official status or endorsement. | Yes. The statement, with the licence's address, stands in the attribution (the manifest's source `historic_england_nhle`). |
| **Ordnance Survey, the triangulation archive** (OGL v3.0; `ogl-3.0.md`): twenty-three heights in `tests/test_heights.py`, which the land's heights are checked against | The provider's own statement where it gives one, and a link to the licence where possible. The Ordnance Survey's: "Contains OS data © Crown copyright [and database right] [year]". The licence's rights end without it. | The same statement; no suggestion of official status or endorsement. | Yes. The statement, with the licence's address, stands in the attribution (the manifest's source `os_trig_archive`). |
| **IGN, the geodetic sheets** (Licence Ouverte, the first version; `licence-ouverte-1.0.md`): eight heights in the same file | The source, at the least the producer's name, and **the date of its last update**. | The same mention; no suggestion of IGN's endorsement. | Yes. The attribution names IGN, its record's title and that record's last update, 30 November 2026 (the manifest's source `ign_geodesy`). The sheet itself names no licence; its record does (`docs/references/Charts.md`, "The named heights"). |
| **IGN, RGE ALTI** (Licence Ouverte 2.0; `licence-ouverte-2.0.md`): one height in the same file | The source and **the date of its last update**. | As above. | Yes. The attribution names IGN, RGE ALTI and its last update, 1 October 2026 (the manifest's source `ign_rge_alti`). |
| **Monthly wind directional indices**, Mellado-Cano and others, 2019 (CC BY 4.0; `cc-by-4.0.txt`), four data sets on PANGAEA (906063 to 906066), whose averages by month are the Channel's shares of wind in `data/weather/climatology.yaml` | As for TICON: the creators and their citation ("Always quote citation above when using data!", each data set's page, read 2026-12-22), the licence named with its URI, and the change. | The same notices, retained; no added terms. | Yes. They are the weather's and not the chart's, so not in the chart's manifest: the credits tab names them under "The weather's sources", and the download's notice (`LICENCES.txt`) names them too, each with PANGAEA's citation, the licence and the change. |
| **Météo-France's climate sheet for Ouessant-Stiff** (station 29155005), the edition of 6 June 2025, whose days of gusts at Ushant are in `data/weather/climatology.yaml` (`meteo-france-fiches.md`) | **Two texts that contradict each other.** Météo-France's record of the sheets on data.gouv.fr gives them under the Licence Ouverte 2.0: the source and the date of its last update named. The sheet's own foot forbids passing them on in any form without Météo-France's leave. | Under the licence, the same mention, and no suggestion of Météo-France's endorsement. | The licence, yes: the credits tab and the download's notice name Météo-France, the sheet, its date and the record's. The foot, no: no leave of Météo-France's is recorded here. Both places say that the two contradict each other (the owner's word, 2026-12-22). |
| **SHOM HOMONIM** (Licence Ouverte 2.0; `licence-ouverte-2.0.md`) | Not in the data: named in the build and not fetched. Were it used, it would ask that the source and the date of its last update be mentioned. | | Nothing is shown today, as nothing is used. |
| **SHOM-IGN Histolitt** (`shom-ign-histolitt.md`) | Not in the data: named and not fetched. Were it used, "© IGN-Shom 2009" would be shown. | | Nothing is shown today, as nothing is used. |

**The period charts and pilots** most of the features and patches are transcribed from are a source
of their own in the manifest (`period_charts_and_pilots`), out of copyright by their age
(`period-works.md`), and named in the attribution's last sentences, which name too the present-day
pages that some of the features rest on, and say which of them grant no such use
(`present-day-pages.md`). Their scans are not
distributed, and the facts read from them are not licensed matter (`docs/references/Charts.md`:
"the image is licensed; the facts on it are not"). So each source named in the manifest has
its licence named there, and a test checks it of each.

**Not every source is in the manifest yet.** The mean sea levels of most of the Spanish tide
gauges, and the datum of the chart's patch of the bay of Cadiz, are read from Puertos del Estado's
REDMAR reports, whose terms restrict their reuse (`puertos-del-estado.md`), and other figures of
the tides are from works the repository names where it uses them. The four present-day pages that
some of the chart's features rest on have no entry of their own (`present-day-pages.md`), and the
weather's two sources are no part of the chart, so not in its manifest. The credits tab and the
download's notice say so, and name the weather's two themselves.

## The one list: every source whose terms do not grant the use, or are unclear

**The owner's ruling** (22 December 2026; `docs/gates/README.md`, point 7): FreeSail is free and a
hobby project; these sources are cited and kept, and **they are to be resolved "if it ever goes
commercial"** (the owner's words). This is the list for that day. It covers the chart, the tides, the
weather, the ports and the fishing grounds. The words of each one's terms are in
`present-day-pages.md`, but where another note is named. Each row names the data's files that have
the source, and in the chart's features (named by their region) and the tidal streams each entry that
rests on it. A test (`tests/test_credits.py`) holds both against the data itself.

| Source | Its terms | What rests on it |
|---|---|---|
| **Trinity House** | Do not grant it | 21 features. `channel-mid`: `berry-head`, `portland-high-light`, `portland-low-light`, `portland-bill-light`, `durlston-head`, `anvil-point-light`, `needles-cliff-light`, `needles-light`, `hurst-light`, `st-catherines-point`, `st-catherines-oratory`, `casquets-lights`. `channel-west`: `lizard-lights`, `st-anthony-light`, `eddystone`, `longships-light`, `wolf-rock`, `wolf-rock-light`, `st-agnes-light`, `bishop-rock-light`, `round-island-scilly` |
| **The Lighthouse Directory** | Do not grant it | 9 features. `biscay-south`: `cordouan-light`, `igueldo-light`, `machichaco-light-1852`, `cabo-mayor-light-1839`, `penas-light-1852`, `estaca-light-1850`, `hercules-light`, `vilano-light-1854`, `finisterre-light-1853` |
| **The Maritime Archaeology Trust** | No leave found | 3 features. `channel-east`: `nab-light`, `owers-light`, `north-goodwin-light` |
| **eOceanic** | Do not grant it | 7 streams. `data/tides/streams.yaml`: `falmouth-entrance`, `the-manacles`, `falmouth-approaches`, `the-lizard`, `start-point`, `scilly-and-lands-end`, `scilly`. The mean sea levels of three gauges in `data/tides/constituents.yaml`: St Mary's, Newlyn (from Falmouth's) and Devonport (from Plymouth's). The levels of the sea at Falmouth, Plymouth and St Mary's are read from eOceanic, which credits them to the UK Hydrographic Office; eOceanic's seven streams come from that office's tidal stream atlases (NP250, NP255 and NP257, by the entries' own words). That office's terms may bind them all too, and they grant no reuse without its written permission |
| **visitMyHarbour** | Do not grant it | 1 stream. `data/tides/streams.yaml`: `carrick-road` |
| **bateaux.com** | Do not grant it | 2 streams. `data/tides/streams.yaml`: `chenal-du-four`, `the-goulet` |
| **Ifremer** | Do not grant it | Part of 2 streams. `data/tides/streams.yaml`: `the-fromveur` (its neaps) and `rade-de-brest` (the way of its flood, which the park's report gives after a study of 1996, Salomon and Breton) |
| **Figaro Nautisme** | Not read; Le Figaro's bar a substantial extraction | Part of 1 stream, its springs. `data/tides/streams.yaml`: `the-fromveur` |
| **The Government of Jersey** | Not clear: they allow copies for research, private study and use within an organisation | St Helier's mean sea level in `data/tides/constituents.yaml`, marked UNVERIFIED there |
| **The Musée de la Pêche, Concarneau** | None found | The sardine fishing of south Brittany, in `data/fishing/biscay-north.yaml` and `data/fishing/channel-west.yaml` |
| **Puertos del Estado** | Restrict reuse (`puertos-del-estado.md`) | The mean sea levels of most of the Spanish gauges, in `data/tides/constituents.yaml`, and the datum of the chart's patch of the bay of Cadiz, in `data/charts/overrides/portugal/cadiz-bay.yaml`. The notes of seven ports quote them: `data/ports/alicante.yaml`, `data/ports/barcelona.yaml`, `data/ports/cabras.yaml`, `data/ports/cadiz.yaml`, `data/ports/santa-cruz-de-tenerife.yaml`, `data/ports/tarragona.yaml`, `data/ports/valencia.yaml` |
| **Météo-France's sheet for Ouessant-Stiff** | Two texts that contradict each other (`meteo-france-fiches.md`) | The days of gusts at Ushant, in `data/weather/climatology.yaml` |
| **EPSG's record 10393** | Allow it, but not "for profit" | The Portuguese chart datum below the Cascais datum: one gauge in `data/tides/constituents.yaml`, `data/ports/lisbon.yaml` and `data/ports/setubal.yaml` |
| **The Armorique park's report** | Allow a quotation; not clear that they cover the report | 1 stream. `data/tides/streams.yaml`: `rade-de-brest` |

**Two features rest on no source that can be named,** but on what the files call the modern chart:
`padstow` and `le-four-light` (`period-works.md`).

**The scans of period works are on the list too.** The works are out of copyright by their age, and
only figures and words are read from them; no image is held. It is the terms of whoever put the scan
up that are unclear for a game, or open for a use that is not commercial. The test above does not
read these three rows.

| The scans | their terms | what rests on them |
|---|---|---|
| the Internet Archive, for the scans of period works | unclear for a game: access is "for scholarship and research purposes only" (`scans-read.md`) | the period charts and pilots read there, all out of copyright by their age; which, is in `docs/references/Charts.md` and `scans-read.md` |
| of these, the Archive's own scan of Greenvile Collins, *Great Britain's Coasting Pilot*, 1693 (`bim_early-english-books-1641-1700_great-britains-coasting_collins-grenville_1693`) | unclear, as the row above: the item names no licence and no rights holder | the soundings of eleven rivers and pools at Falmouth and Plymouth, the flat under Pendennis, the foreshore of the Royal William Yard (`data/charts/overrides/channel-west/falmouth-helford.yaml` and `plymouth-cawsand.yaml`), the soundings of the Dart (`data/charts/overrides/channel-mid/dartmouth-torbay.yaml`), and fifteen of the named waters' bands (`tools/chart_waters.yaml`) |
| the David Rumsey Map Collection's scans of Bellin, at the Internet Archive and on the collection's own pages: 1764 (Rumsey 6903.538, the Isle of Bas; 6903.359, Plymouth; 6903.572, the Charente) and 1773 (12066.036, the coast about Brest) | open for a use that is not commercial: CC BY-NC-SA 3.0, the credit asked for; "contact ... for commercial use" (`scans-read.md`, which has the collection's other, wider words) | the depths of Roscoff's patches, the marks of the channel of Bas and their names (`roscoff.yaml`, `features/channel-west.yaml`); the Penfeld, the Aulne, the shore of St Marc and Île Longue's outline, 27 points read off by hand (`brest-iroise.yaml`, `data/charts/ground/channel-west.yaml`); the road of Aix's three depths (`overrides/biscay-north/aix-basque-roads.yaml`); of Plymouth's, nothing |
| the National Library of Scotland's scan of the Ordnance Survey's six-inch map, second edition (Cornwall) | the map is out of copyright by its age; the scan's terms not read: the library's own page of them refuses an automatic reader. By a search's account it offers most scans of such maps under CC BY, and says so on each sheet's own record, which was not seen | one place, the Black Rock's (`features/channel-west.yaml`), measured by eye; no picture of the scan is carried |

**One place that rests on no source:** Feock house, the far mark of Falmouth's western leading line
(`features/channel-west.yaml`, `falmouth-western-channel`). It is laid by judgement at Feock, on
the bearing White prints, for no source read names it. The six-inch Ordnance sheet was read by eye as a
check, in the scan of the last row above; it has no such house, and nothing of it is taken for this place.

What would take the place of eOceanic's levels and of Puertos del Estado's from open sources is
worked out in `docs/design/Report-Package147.md`, "Fault 179's measure".

**CC BY 4.0's items "if supplied"** (section 3(a)(1)(A)): the licensee retains, where the
licensor supplied them with the material, (i) the creator's identification and the attribution
the licensor asks for, (ii) a copyright notice, (iii) a notice that refers to the licence, (iv) a
notice that refers to the disclaimer of warranties, and (v) a URI or hyperlink to the material,
as far as reasonably practicable. For EMODnet, TICON and the wind indices:
- **(i)** the citation each asks for, kept in the attribution word for word;
- **(ii) and (iv):** the records kept here of what each supplies (its citation, in the manifest
  and `docs/references/Charts.md`) hold no copyright notice and no disclaimer of its own; were
  either found with the data, it is retained beside the licence text. The licence's own
  disclaimer (its section 5) goes with its text beside the data;
- **(iii)** the licence named with its URI, in the attribution;
- **(v)** each one's DOI, in the attribution, as text.
