# The land's heights layer: its licence

The files under this folder (`1s/`, `2/`) are the Copernicus WorldDEM-30 adapted: the land's height
model of Copernicus DEM GLO-30 Public, raised to the chart's datum and cut to the chart's own land
(package 147, `tools/build_heights.py`). They go out under the terms of the licence they were
made under, the Copernicus WorldDEM-30 licence
(COP-DEM-GLO-30-F, Free & Open), read and quoted in
`docs/references/licences/copernicus-dem-glo-30.md`.

Whoever passes these files on passes them under those terms (its Article 6(e)), and is bound with
them:

- **The notice (6(b)):** "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus
  Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all
  rights reserved".
- **The liability sentence (6(c)):** "The organisations in charge of the Copernicus programme by
  law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30."
- **No endorsement (6(d)):** nothing may convey that the user's activities are officially endorsed
  by the Provider, the Licensor or any body in charge of the Copernicus programme.
- **As is, and the indemnity (7):** the data are made available as is and used under the user's
  own responsibility, and the user protects the Licensor, the bodies in charge of the Copernicus
  programme and the Provider against any liability claim resulting from its use of the data.
- **The rights and the trade marks (9):** no IPR title in the data is given; no right to the
  Provider's trade marks or logos beyond naming the Copernicus WorldDEM-30 in these terms.
  "Copernicus is a trade mark owned by the European Union, WorldDEM is a trade mark owned by
  Airbus Defence and Space GmbH."

**Where a player reads the notice: in the credits tab of the game's harbour** (the owner's word
of 2026-12-11: the sources go whole into one credits section out of the way of play, not on the
chart). The notice and the liability sentence are in the chart's manifest
(`data/charts/manifest.yaml`, `attribution`), whose words the tab shows; the notice is given here
too, and in `docs/references/licences/copernicus-dem-glo-30.md`, beside the data in the
repository and in every download.

The chart's other sources are under their own terms. Those named in the manifest have their
licences named there. Not every source is named there yet: the datum of the chart's patch of the
bay of Cadiz, and the mean sea levels of most of the Spanish tide gauges, are read from Puertos
del Estado's REDMAR reports, whose terms restrict their reuse
(`docs/references/licences/puertos-del-estado.md`), and the present-day pages that some of the
chart's features rest on have no entry there (`docs/references/licences/period-works.md`).
