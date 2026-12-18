# Copernicus DEM GLO-30: the licence of the land's height model

Read on 2026-12-11 (package 147) in the provider's document "Copernicus Contributing Mission
Data Access Licence" (issue date 21/02/2025), its section **"Licence for Copernicus DEM instance
COP-DEM-GLO-30-F Global 30m Full, Free & Open"** ("Licence for the use of the Copernicus
WorldDEM-30").

- **Where it was read:** the PDF
  `https://dataspace.copernicus.eu/sites/default/files/media/files/2025-06/copernicus_contributing_mission_data_access_v2_cop_dem_licenses.pdf`,
  499,914 bytes, SHA-256 `bb4a01dcd7f61acefa81c9ccd76af975e12096158169acf0d7b5c44c26c8701f`.
- **How it was found:** the Copernicus Data Space Ecosystem's page for the Copernicus DEM links to
  it. The open bucket's readme (`https://copernicus-dem-30m.s3.amazonaws.com/readme.html`) points
  to the provider's page for the licence.
- **Not kept here:** the document itself. Its articles are quoted below where the chart's data
  must meet them.

## What it grants (Articles 3 to 5)

Worldwide and without limitation in time, non-exclusive and free of charge:
- (a) reproduction;
- (b) distribution;
- (c) communication to the general public;
- (d) adaptation, modification and combination with other data and information.

The Copernicus WorldDEM-30 is a digital surface model with a horizontal sampling of 30 m: buildings
and trees are part of it. The finer WorldDEM-10 is under a separate licence and is not used.

## What it requires (Article 6), and how the chart meets it

| Article 6 | Its words | How the chart meets it |
|---|---|---|
| (b) Data adapted or modified carry a notice | "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved" | The heights layer is the model adapted (raised to the chart's datum, cut to the chart's land). The notice stands in the manifest's source entry `copernicus_dem_glo30` and in its `attribution`. That block goes to the client in `/api/chart`'s answer (`Chart.attribution()`), for the game's credits section, out of the way of play (the owner's word of 2026-12-11); the section is not yet built (the lead's fault 98, with the page's builders), so the notice does not yet reach a player in the running game. |
| (c) The liability sentence, in the licence or legal notice the data go out under | "The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30" | The chart's data go out under the manifest's attribution block, the chart's legal notice ("not for navigation"), with the game. The sentence stands there, beside the notice. |
| (d) No impression of endorsement | the user must not convey that its activities are officially endorsed by the provider, the licensor or any body in charge of the Copernicus programme | Nothing in the game or the chart says or implies such endorsement. |
| (e) The same obligations on any subsequent user granted the right to distribute | a subsequent user must be bound by the obligations above | They travel with the data: the notice and the sentence are in the manifest beside every listed heights tile. |

## What else it says

- **Article 7, warranty and liability, whole:** "The Copernicus WorldDEM-30 is made available to
  the Users 'as is'. The User uses it under its own responsibility. Neither the Licensor nor any
  other legal entities in charge of the Copernicus programme or the delivery of Copernicus data
  and information under the Copernicus programme nor the Provider may be held liable for any type
  of damages resulting from the use of the Copernicus WorldDEM-30. The User will protect the
  Licensor and these legal entities and the Provider against any liability claim resulting from
  its use of the Copernicus WorldDEM-30."
  - **The indemnity** (its last sentence) binds whoever uses the data: the project, and by 6(e)
    whoever it passes them to. It is stated in `data/charts/heights/LICENCE.md`.
- **Article 9, IPRs and related rights, whole:**
  - "The Intellectual Property Rights (IPRs) and related rights attached to the Copernicus
    WorldDEM-30 does not belong to Copernicus, the Licensor was granted the right to sublicense
    the use of the Copernicus WorldDEM-30 by the Provider. The Provider has not relinquished the IPR and related rights it or its licensors holds on the
    Copernicus WorldDEM™-30 and the User is not receiving any IPR titles on the Copernicus
    WorldDEM-30 through this Licence."
  - **The trade marks:** "This Licence does not confer any right to the use of the Provider's
    trademarks or logos unless explicitly authorized by the Provider. The use of the trade mark
    WorldDEM is authorised when used in the context of these terms and conditions and referring
    to Copernicus WorldDEM-30." And: "The use of the Copernicus trademark is authorised under the
    terms and conditions set out in the trademark licence available on the copernicus.eu website."
    The chart names "Copernicus WorldDEM-30" in the notice and the source's entry only, as these
    terms allow; it uses no logo.
  - The licence's footnote: "Copernicus is a trade mark owned by the European Union, WorldDEM is a
    trade mark owned by Airbus Defence and Space GmbH."
  - "Neither the Licensor nor the Provider will claim any IPRs recognised under International
    treaties or under the European Union law as obtained by the User through his own work while
    exercising the use rights granted in this licence."
- **Article 6(e) and the package's own licence:** the repository's code is under MIT, but the
  heights layer goes out under this licence's terms, not MIT's: `data/charts/heights/LICENCE.md`
  says so beside the tiles. The wider question (the code's licence and the content's) is the
  owner's and is before the owner.
- **Termination:** a breach lets the licensor end the licence, and every right under it.

## The data as used

- **The tiles:** the open bucket `copernicus-dem-30m`, one cloud-optimised GeoTIFF a degree.
- **The fetch:** each tile's name, URL, bytes, SHA-256 and retrieval date are recorded in the
  manifest's source entry. The tiles themselves are never committed.
- **The reader:** `tools/dem_reader.py`. The build is `tools/build_heights.py`.
