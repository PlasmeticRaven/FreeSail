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
| **Monthly wind directional indices**, Mellado-Cano and others, 2019 (CC BY 4.0; `cc-by-4.0.txt`), four data sets on PANGAEA (906063 to 906066), whose averages by month are the Channel's shares of wind in `data/weather/climatology.yaml` | As for TICON: the creators and their citation ("Always quote citation above when using data!", each data set's page, read 2026-12-22), the licence named with its URI, and the change. | The same notices, retained; no added terms. | Yes. They are the weather's and not the chart's, so not in the chart's manifest: the credits tab names them under "The weather's sources", and the download's notice (`LICENCES.txt`) names them too, each with PANGAEA's citation, the licence and the change. |
| **Météo-France's climate sheet for Ouessant-Stiff** (station 29155005), the edition of 6 June 2025, whose days of gusts at Ushant are in `data/weather/climatology.yaml` (`meteo-france-fiches.md`) | **Two texts that contradict each other.** Météo-France's record of the sheets on data.gouv.fr gives them under the Licence Ouverte 2.0: the source and the date of its last update named. The sheet's own foot forbids passing them on in any form without Météo-France's leave. | Under the licence, the same mention, and no suggestion of Météo-France's endorsement. | The licence, yes: the credits tab and the download's notice name Météo-France, the sheet, its date and the record's. The foot, no: no leave of Météo-France's is recorded here. Both places say that the two contradict each other (the owner's word, 2026-12-22). |
| **SHOM HOMONIM** (Licence Ouverte 2.0; `licence-ouverte-2.0.md`) | Not in the data: named in the build and not fetched. Were it used, it would ask that the source and the date of its last update be mentioned. | | Nothing is shown today, as nothing is used. |
| **SHOM-IGN Histolitt** (`shom-ign-histolitt.md`) | Not in the data: named and not fetched. Were it used, "© IGN-Shom 2009" would be shown. | | Nothing is shown today, as nothing is used. |

**The period charts and pilots** most of the features and patches are transcribed from are a source
of their own in the manifest (`period_charts_and_pilots`), out of copyright by their age
(`period-works.md`), and named in the attribution's last sentences, which name too the present-day
pages that some of the features rest on, and say that those pages' terms have not yet been gone
through. Their scans are not
distributed, and the facts read from them are not licensed matter (`docs/references/Charts.md`:
"the image is licensed; the facts on it are not"). So each source named in the manifest has
its licence named there, and a test checks it of each.

**Not every source is in the manifest yet.** The mean sea levels of most of the Spanish tide
gauges, and the datum of the chart's patch of the bay of Cadiz, are read from Puertos del Estado's
REDMAR reports, whose terms restrict their reuse (`puertos-del-estado.md`), and other figures of
the tides are from works the repository names where it uses them. The four present-day pages that
some of the chart's features rest on have no entry of their own (`period-works.md`), and the
weather's two sources are no part of the chart, so not in its manifest. The credits tab and the
download's notice say so, and name the weather's two themselves.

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

