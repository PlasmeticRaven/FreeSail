# What each source asks to be shown, and what goes with the data

The chart's sources as `tools/build_charts.py` names them (`SOURCES`), read against each licence
kept beside this note. This is a reading of the texts for the project and not legal advice.

**Where the game shows the notices:** the sources go, whole, into one credits section a player
can open, out of the way of play (the owner's word of 2026-12-11): the **credits** tab of the
game's harbour, which shows the manifest's `attribution` whether a game is in play or not.
Beside the data, in the repository and in every download, go:
- the manifest (`data/charts/manifest.yaml`), with each source's licence, attribution,
  retrieval and checksums;
- the licence texts under `docs/references/licences/`;
- `data/charts/heights/LICENCE.md`.

**No source asks for more than that.** None asks that its notice be drawn on the chart or with
the data on screen, that a link be live, or that a logo be shown (the Copernicus licence gives
no right to a logo, and none is used).

| Source | What it asks to be SHOWN to the public, and how | What must GO WITH the data when passed on | Does a credits section, with the notices beside the data, meet it? |
|---|---|---|---|
| **GEBCO_2025 Grid** (public domain; `gebco-terms-of-use.md`) | "Acknowledge the source of The GEBCO Grid", in the form its documentation gives: "GEBCO Compilation Group (2025) GEBCO 2025 Grid (doi:...)". No manner is set. | Nothing beyond the acknowledgement. Also: no suggestion of official status or endorsement, no misrepresentation, and not for navigation (a disclaimer). | Yes. The acknowledgement stands in the attribution with its clause, "placed in the public domain by GEBCO's terms of use; not to be used for navigation" (the lead's list of 2026-12-12, e). |
| **EMODnet Bathymetry DTM 2024** (CC BY 4.0; `cc-by-4.0.txt`) | Section 3(a)(1): the creator and the attribution they designate; the licence named, with its text or its URI; and that the material was modified, if it was. Section 3(a)(2): "in any reasonable manner based on the medium, means, and context", and the URI "to the extent reasonably practicable". | The same notices, retained (3(a)(1)(A)). No added terms or technological measures that restrict the licence's rights (2(a)(5)(B)). | Yes. The attribution now names the licence with its URI as text, and says the data were resampled to the chart's grids and merged with other sources (the lead's list of 21:25). Its text is beside the data. The URI need not be a live link. |
| **Copernicus DEM GLO-30** (`copernicus-dem-glo-30.md`) | Article 6(a)/(b): "inform the General Public of the source" by the notice, for adapted data "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". No manner is set. 6(d): no impression of endorsement. | 6(c): the liability sentence, "in a licence or any legal warning or notice covering their distribution". 6(e): whoever passes the data on is bound by the same. Article 7's indemnity binds the user. | Yes. The notice and the liability sentence stand in the attribution (the credits section), with the licence named (COP-DEM-GLO-30-F) and the change said, in the manifest and in `data/charts/heights/LICENCE.md` beside the tiles, which is the notice the data go out under in the repository and in every download. |
| **TICON** (CC BY 4.0; `cc-by-4.0.txt`), the tide's constants in `data/tides/constituents.yaml`, which give the highest tide the heights are held above and the raise to the chart's datum | As for EMODnet: the creators and their citation, the licence named with its URI, and the change (the gauges' constants interpolated between them). | The same notices, retained; no added terms. | Yes. Its attribution, the licence and the change, stands in the attribution (the manifest's source `ticon`). |
| **Shom, Références Altimétriques Maritimes (RAM)**, 2025 edition (Licence Ouverte 2.0; `licence-ouverte-2.0.md`), the French gauges' mean levels in the same file | "Mentionner la paternité de l'Information": its source, the Shom and the RAM, and **the date of its last update**. The Shom's own record of the RAM sets the form: "Shom, 2025. Références Altimétriques Maritimes, https://dx.doi.org/10.17183/MAREE_COURANTS_RAM". | The same mention; no suggestion of the Shom's endorsement. | Yes. The attribution gives the Shom's citation word for word, the edition, the licence, the change and the date (the manifest's source `shom_ram`). The date is the record's own, its revision of 6 June 2024 (`MAREE_COURANTS_RAM` in the Shom's catalogue at services.data.shom.fr, read 2026-12-22). The 2025 edition's description of its contents, dated July 2025, says the edition brought minor changes and the DOI. |
| **Ordnance Survey, the triangulation archive** (OGL v3.0; `ogl-3.0.md`): twenty-three heights in `tests/test_heights.py`, which the land's heights are checked against | The provider's own statement where it gives one, and a link to the licence where possible. The Ordnance Survey's: "Contains OS data © Crown copyright [and database right] [year]". The licence's rights end without it. | The same statement; no suggestion of official status or endorsement. | Yes. The statement, with the licence's address, stands in the attribution (the manifest's source `os_trig_archive`). |
| **IGN, the geodetic sheets** (Licence Ouverte, the first version; `licence-ouverte-1.0.md`): eight heights in the same file | The source, at the least the producer's name, and **the date of its last update**. | The same mention; no suggestion of IGN's endorsement. | Yes. The attribution names IGN, its record's title and that record's last update, 30 November 2026 (the manifest's source `ign_geodesy`). The sheet itself names no licence; its record does (`docs/references/Charts.md`, "The named heights"). |
| **IGN, RGE ALTI** (Licence Ouverte 2.0; `licence-ouverte-2.0.md`): one height in the same file | The source and **the date of its last update**. | As above. | Yes. The attribution names IGN, RGE ALTI and its last update, 1 October 2026 (the manifest's source `ign_rge_alti`). |
| **SHOM HOMONIM** (Licence Ouverte 2.0; `licence-ouverte-2.0.md`) | Not in the data: named in the build and not fetched. Were it used, it would ask that the source and the date of its last update be mentioned. | | Nothing is shown today, as nothing is used. |
| **SHOM-IGN Histolitt** (`shom-ign-histolitt.md`) | Not in the data: named and not fetched. Were it used, "© IGN-Shom 2009" would be shown. | | Nothing is shown today, as nothing is used. |

**The period charts and pilots** the features and patches are transcribed from are a source of
their own in the manifest (`period_charts_and_pilots`), out of copyright by their age
(`period-works.md`), and named in the attribution's last sentence. Their scans are not
distributed, and the facts read from them are not licensed matter (`docs/references/Charts.md`:
"the image is licensed; the facts on it are not"). So each source named in the manifest has
its licence named there, and a test checks it of each.

**Not every source is in the manifest yet.** The mean sea levels of most of the Spanish tide
gauges, and the datum of the chart's patch of the bay of Cadiz, are read from Puertos del Estado's
REDMAR reports, whose terms restrict their reuse (`puertos-del-estado.md`), and other figures of
the tides are from works the repository names where it uses them. The credits tab and the
download's notice say so.

**CC BY 4.0's items "if supplied"** (section 3(a)(1)(A)): the licensee retains, where the
licensor supplied them with the material, (i) the creator's identification and the attribution
the licensor asks for, (ii) a copyright notice, (iii) a notice that refers to the licence, (iv) a
notice that refers to the disclaimer of warranties, and (v) a URI or hyperlink to the material,
as far as reasonably practicable. For EMODnet and TICON:
- **(i)** the citation each asks for, kept in the attribution word for word;
- **(ii) and (iv):** the records kept here of what each supplies (its citation, in the manifest
  and `docs/references/Charts.md`) hold no copyright notice and no disclaimer of its own; were
  either found with the data, it is retained beside the licence text. The licence's own
  disclaimer (its section 5) goes with its text beside the data;
- **(iii)** the licence named with its URI, in the attribution;
- **(v)** each one's DOI, in the attribution, as text.

## The chart's and the tides' sources whose terms do not grant the use, or are unclear

The owner, 22 December 2026: "FreeSail is a free, and basically hobby project. If it ever goes commercial, and it would
probably only be by the selling of content expansions, not the base game, we will resolve the sources in question, but
for now, we release with them in." So each is cited and kept, and is listed here with what rests on it, to be found on
that day. All of it is single figures; no image, table or passage is held.

| source | its terms | what rests on it |
|---|---|---|
| eOceanic's harbour pages, giving the UKHO's mean heights and summaries of the Admiralty's tidal stream atlases NP250, NP255 and NP257 | do not grant it: "personal, non-commercial use only ... must not be reproduced, distributed, or modified without express written consent"; the UKHO allows no reproduction without permission (both read 2026-12-22) | the mean levels at Newlyn, Devonport and St Mary's (`data/tides/constituents.yaml`); seven stream areas: Falmouth's entrance and approaches, the Manacles, the Lizard, the Start, Scilly and the Land's End, Scilly (`data/tides/streams.yaml`) |
| Puertos del Estado, REDMAR's reports (`puertos-del-estado.md`) | do not grant it without written leave (read 2026-12-22) | the mean levels of nineteen Spanish gauges (`data/tides/constituents.yaml`); the low water of the bay of Cadiz's patch (`data/charts/overrides/portugal/cadiz-bay.yaml`) |
| visitMyHarbour, bateaux.com and Ifremer | refuse reuse, by the lead's reading of 2026-12-22; their pages were not read for this note | the streams of Carrick Road, the Four, the Goulet and the Fromveur, in part (`data/tides/streams.yaml`) |
| Figaro Nautisme; the Parc naturel régional d'Armorique's document on the Rade de Brest (2014) | not read | the Fromveur's rate, in part; the rade's own stream (the same file) |
| the Internet Archive, for the scans of period works | unclear for a game: access is "for scholarship and research purposes only" (`scans-read.md`) | the period charts and pilots read there, all out of copyright by their age; which, is in `docs/references/Charts.md` and `scans-read.md` |
| of these, the Archive's own scan of Greenvile Collins, *Great Britain's Coasting Pilot*, 1693 (`bim_early-english-books-1641-1700_great-britains-coasting_collins-grenville_1693`) | unclear, as the row above: the item names no licence and no rights holder | the soundings of eleven rivers and pools at Falmouth and Plymouth, the flat under Pendennis, the foreshore of the Royal William Yard (`data/charts/overrides/channel-west/falmouth-helford.yaml` and `plymouth-cawsand.yaml`), and fourteen of the named waters' bands (`tools/chart_waters.yaml`) |
| the David Rumsey Map Collection's scans of Bellin, at the Internet Archive and on the collection's own pages: 1764 (Rumsey 6903.538, the Isle of Bas; 6903.359, Plymouth; 6903.572, the Charente) and 1773 (12066.036, the coast about Brest) | open for a use that is not commercial: CC BY-NC-SA 3.0, the credit asked for; "contact ... for commercial use" (`scans-read.md`, which has the collection's other, wider words) | the depths of Roscoff's patches, the marks of the channel of Bas and their names (`roscoff.yaml`, `features/channel-west.yaml`); the Penfeld, the Aulne, the shore of St Marc and Île Longue's outline, 27 points read off by hand (`brest-iroise.yaml`, `data/charts/ground/channel-west.yaml`); the road of Aix's three depths (`overrides/biscay-north/aix-basque-roads.yaml`); of Plymouth's, nothing |

What would take the place of the first two from open sources is worked out in `docs/design/Report-Package147.md`,
"Fault 179's measure".
