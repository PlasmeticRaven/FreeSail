# What each source asks to be shown, and what goes with the data

The chart's sources as `tools/build_charts.py` names them (`SOURCES`), read against each licence
kept beside this note. This is a reading of the texts for the project and not legal advice.

**Where the game shows the notices:** the sources go, whole, into one credits section a player
can open, out of the way of play (the owner's word of 2026-12-11). It is built by the page's
builders from the `attribution` that `/api/chart` serves, and is not yet built (the lead's
carried fault 98). Beside the data, in the repository and in every download, go:
- the manifest (`data/charts/manifest.yaml`), with each source's licence, attribution,
  retrieval and checksums;
- the licence texts under `docs/references/licences/`;
- `data/charts/heights/LICENCE.md`.

**No source asks for more than that.** None asks that its notice be drawn on the chart or with
the data on screen, that a link be live, or that a logo be shown (the Copernicus licence gives
no right to a logo, and none is used).

| Source | What it asks to be SHOWN to the public, and how | What must GO WITH the data when passed on | Does a credits section, with the notices beside the data, meet it? |
|---|---|---|---|
| **GEBCO_2025 Grid** (public domain; `gebco-terms-of-use.md`) | "Acknowledge the source of The GEBCO Grid", in the form its documentation gives: "GEBCO Compilation Group (2025) GEBCO 2025 Grid (doi:...)". No manner is set. | Nothing beyond the acknowledgement. Also: no suggestion of official status or endorsement, no misrepresentation, and not for navigation (a disclaimer). | Yes. The acknowledgement stands in the attribution, with "not for navigation". |
| **EMODnet Bathymetry DTM 2024** (CC BY 4.0; `cc-by-4.0.txt`) | Section 3(a)(1): the creator and the attribution they designate; the licence named, with its text or its URI; and that the material was modified, if it was. Section 3(a)(2): "in any reasonable manner based on the medium, means, and context", and the URI "to the extent reasonably practicable". | The same notices, retained (3(a)(1)(A)). No added terms or technological measures that restrict the licence's rights (2(a)(5)(B)). | Yes. The attribution now names the licence with its URI as text, and says the data were resampled to the chart's grids and merged with other sources (the lead's list of 21:25). Its text is beside the data. The URI need not be a live link. |
| **Copernicus DEM GLO-30** (`copernicus-dem-glo-30.md`) | Article 6(a)/(b): "inform the General Public of the source" by the notice, for adapted data "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved". No manner is set. 6(d): no impression of endorsement. | 6(c): the liability sentence, "in a licence or any legal warning or notice covering their distribution". 6(e): whoever passes the data on is bound by the same. Article 7's indemnity binds the user. | Yes. The notice and the liability sentence stand in the attribution (the credits section), in the manifest and in `data/charts/heights/LICENCE.md` beside the tiles, which is the notice the data go out under in the repository and in every download. |
| **SHOM HOMONIM** (Licence Ouverte 2.0; `licence-ouverte-2.0.md`) | Not in the data: named in the build and not fetched. Were it used, it would ask that the source and the date of its last update be mentioned. | | Nothing is shown today, as nothing is used. |
| **SHOM-IGN Histolitt** (`shom-ign-histolitt.md`) | Not in the data: named and not fetched. Were it used, "© IGN-Shom 2009" would be shown. | | Nothing is shown today, as nothing is used. |

The period charts and pilots the features and patches are transcribed from are named in the
attribution's last sentence. Their scans are not distributed, and the facts read from them are
not licensed matter (`docs/references/Charts.md`: "the image is licensed; the facts on it are
not").
