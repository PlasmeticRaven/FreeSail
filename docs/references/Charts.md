# The chart data's sources

What `data/charts/` is built from (spec M5 §10; the study `docs/design/ChartData.md`;
package 32), source by source: what was taken from each, under what licence, and where
the licence text is kept. The manifest (`data/charts/manifest.yaml`, written by
`tools/build_charts.py`) carries the same per source with the URL, the retrieval date and
the checksum of every file fetched, and the attribution block (sent to the client in
`/api/chart`'s answer for the game's credits section, not yet built: the lead's fault 98;
what each source asks shown and carried: `licences/shown-and-carried.md`). The rule
throughout is the study's: **the image is licensed; the facts on it are not.** The modern
grids are resampled into the tiles under licences that allow it; the period charts and
pilots are read, by hand, into `features/` and `overrides/` files that cite the sheet or
the page, and no scan is committed.

## The modern grids in the tiles

| Source | Taken | Licence | Text |
|---|---|---|---|
| **GEBCO_2025 Grid** (GEBCO Compilation Group, 2025; doi:10.5285/37c52e96-24ea-67ce-e063-7086abc05f29) | Level 0, the world at 2.5′, from the eight global GeoTIFF tiles at CEDA decimated by ten (the block mean, the land clipped at fifty metres above the sea), and level 1, the Atlantic at 30″: both built by the tool (`--world`, `--atlantic`) on the developer's machine and not committed (spec M5 §10); and, in the committed tiles, the land under level 2 where EMODnet has nothing. Elevation relative to mean sea level. The region's own extract (47.65 to 51.35 N, 7.4 to 2.4 W at 15″) from GEBCO's grid subsetting application. **The corridor** (package 38; spec M6 §26): level 1 at 30″ over 32 N to 51 N and 20 W to 1 W, from a second extract of the same application (31.9 to 51.1 N, 20.1 to 0.9 W at 15″, ESRI ASCII in a zip of 114 MB, retrieved 2026-10-09, its SHA-256 in the manifest beside each tile's), sampled at the level's cell centres (the mean of the four 15″ cells each sits on), with a distance-to-shore field over the block; 30 tiles, 5.9 MB compressed, **committed** under `tiles/1/atlantic-corridor/` by the owner's ruling 5, so that a clone plays the voyage. Elevation relative to mean sea level, the level's datum. | Public domain: "placed in the public domain and may be used free of charge", with the acknowledgement of the source, no suggestion of official status, and "should NOT be used for navigation". | `licences/gebco-terms-of-use.md` |
| **EMODnet Bathymetry DTM 2024** (EMODnet Bathymetry Consortium, 2024; doi:10.12770/cf51df64-56f9-4a99-b1aa-36b8d7b743a1) | Level 2, the region at 3″, and level 3, the four harbour patches at 0.5″, sampled bilinearly from the 1/16′ grid; the coast, as the zero contour of the level-2 elevation; the per-tile shoalest sounding from the grid's own per-cell maximum. Elevation relative to lowest astronomical tide, which is the chart datum of levels 2 and 3. Fetched as classic netCDF subsets from EMODnet's ERDDAP service (`bathymetry_dtm_2024`). | Creative Commons Attribution 4.0 International, with the constraint DO NOT USE FOR NAVIGATION. | `licences/cc-by-4.0.txt` |
| **SHOM MNT bathymétrique de façade Atlantique** (projet HOMONIM, 100 m) | Nothing in this build. The French cross-check the study asks for was not made: the grid is published as 7z archives and the build machine has no reader for them, and the rule that the tool adds no dependency beyond numpy and pyyaml holds. The manifest says so; the recipe is in `data/charts/unverified-checks.yaml`. | Licence Ouverte 2.0 (Etalab), as data.gouv.fr states. | `licences/licence-ouverte-2.0.md` |
| **SHOM-IGN Histolitt coastline** (the French shoreline) | Nothing in this build: the data.gouv.fr record found is a regional republication with no licence stated, and SHOM's own diffusion is behind a form. The French shore is EMODnet's. | SHOM–IGN's own conditions, to be copied verbatim when fetched. | `licences/shom-ign-histolitt.md` |
| **UKHO** | Nothing. The INSPIRE layers are under the Open Government Licence and are not needed; the survey bathymetry's licence was not read (the unverified list), and EMODnet carries the surveys. | OGL v3.0 for the INSPIRE layers. | `licences/ogl-3.0.md` |
| **OpenStreetMap** | Nothing, on purpose: ODbL is not in the allowed list (C §2). | | |
| **Copernicus DEM GLO-30 Public** (the Copernicus WorldDEM-30, 2021 release, the open bucket `copernicus-dem-30m`) | Package 147: the land's heights for the view, in a layer of their own (`data/charts/heights/`), never in the tiles above. A digital surface model at 1″, heights above the EGM2008 geoid, raised to the chart's datum by the tide's mean level, held only on land the chart has above the highest tide; read by `tools/dem_reader.py`, built by `tools/build_heights.py`. The chart's reader (`Chart.land_height_at`, `Chart.land_heights_window`) answers water, land with a built height, or land with no height built; the depth tiles' smooth fill is not a height of the land and is never served as one. Each tile fetched is in the manifest with its bytes and SHA-256; none is committed. | The Copernicus WorldDEM-30 licence (COP-DEM-GLO-30-F, Free & Open): free use, distribution and adaptation, with its notice and its liability sentence in the notice the data go out under (the manifest's attribution). | `licences/copernicus-dem-glo-30.md` |

The allowed-licence list the tool refuses against is `ALLOWED_LICENCES` in
`tools/build_charts.py`: public domain, CC BY 4.0, Licence Ouverte 2.0, OGL 3.0, LGPL 3.0
and the named per-source permission of Histolitt, and (package 147) the Copernicus WorldDEM-30
licence. The test
`tests/test_chart.py::test_every_source_in_the_manifest_has_an_allowed_licence_with_its_text_kept`
reads the manifest against it.

## The period charts and pilots in the hand-made files

Read into `data/charts/features/channel-west.yaml` (206 entries) and the five overrides of
`data/charts/overrides/channel-west/` (the fifth, Roscoff's, package 35b's), each entry
citing the work and the page in the form
of `docs/references/README.md`. The scans and the OCR texts are cached outside the
repository and never committed.

| Work | Where read | What was taken |
|---|---|---|
| Faden, *Le Petit Neptune François; or, French Coasting Pilot*, 1793 | Internet Archive `lepetitneptunefr00fade`, the OCR text, pp. 53 to 62 | The Four, the Passage du Four, the Platresses, La Valbelle and Le Tendéoc, La Helle, Conquet and the Vinotière, Blanc Sablon, St Matthew's Point and the Monks, the Black Rocks (Noires, Bossevins), Béniguet and the isles, Ushant and Keller, the Cock, the Buzec and its marks, Bertheaume road, the Bay of Brest with the Fillettes and the Mingan and their marks, the castle of Brest, Camaret road, Toulinguet and the Bellen, the Parquette, the Gouemont and the Vandrée, the Basses du Lis and the Menjan, the Pezeaux and the hay-ricks, the Bec de la Chèvre, the Iroise with its bottom, the tides of the Four, the Raz and the rade, and the soundings south-west of Ushant with their grounds. In his translation's fathoms. |
| Martin White, *Sailing Directions for the English Channel*, 1835 | Internet Archive `sailingdirectio00whitgoog`, the OCR text, pp. 13 to 35 | Scilly: St Agnes light at five leagues, the daymark, the Crim, the Bishop, the Bishop's Ridge and the Shovel, the Nun Deeps, the Poll Bank, the Gilstone, Crow Bar by the hour of tide and the Crow Rock's three heads, St Mary's Road and its berth, St Mary's Sound's leading mark, the Woolpack and the Spanish and Bartholomew ledges, Broad Sound and the Old Wreck, the North Channel, Spence's chart "minutely correct", the Seven Stones with the Pollard's position; the Lizard and its lights, the Stags, the Craggan, the Rose, the Spanam, the Beast; the Manacles, the Penwin and the Vaze and Mawnan church's mark; Falmouth's two channels and their leading marks, St Just Pool, the Gray, the Deadman, Gribbin Head; the Eddystone's stream and its oozy ground, the Hand Deeps, the East Rutts, the Gregory rock; Plymouth Sound's channels, marks and anchorage, Cawsand Bay, the Dragstone, the Knap, the Panther; the Start. |
| James F. Imray, *Sailing Directions for the English Channel*, part I, 1874 | Internet Archive `sailingdirection00unse_0`, the OCR text, pp. 75 to 108. The study called this item Imray 1848 from its catalogue date; its title page reads 1874 and its variation note 1873, and it is cited as 1874. | Falmouth: the entrance, the Black Rock, the Old Wall, the Lugo rock, St Mawes and Falmouth banks, the Governor, Carrick Road, Cross Road and St Just Pool with their depths, the outer road, the inner harbour's depths before the dredging, the docks then building, the tides; the coast to Plymouth (the Nare, the Gull rock, the Bizzies, Gwineas, Mevagissey, Fowey, the Udder rock, Looe Island); Mount's Bay (the Gear, Gwavas Lake, the Low Lee, Mousehole, the Runnelstone); the Land's End, the Longships, the Brisons, Cape Cornwall; the Seven Stones' light-vessel; Plymouth's Hamoaze. |
| Stephenson and Burn, *The Channel Pilot*, 1795 | Internet Archive `bim_eighteenth-century_the-channel-pilot-compr_stephenson-john_1795`, the OCR text | Nothing cited: the ECCO microfilm's OCR is illegible past the title page. In period exactly, and the first thing to read from the page images. |
| Serres, *The Little Sea Torch*, 1801, plate 13 | Rumsey, Internet Archive `dr_plate-13-...-11197022`, the display image | The coastal views named in `view` for the Lizard (three bearings), the Land's End, Pendennis, St Mawes, the Dodman, the Manacles and Rame Head. |
| Mackenzie senior, *A Treatise of Maritim Surveying*, 1774 | Internet Archive `bim_eighteenth-century_a-treatise-of-maritim-su_mackenzie-murdoch-fr_1774`, the OCR text, part II p. 15 | The datum statement: depths "such only as are taken at low Water in ordinary Spring-tides", and the allowances by the hour of tide. |
| Mackenzie junior, *A survey of the south coast of England from Plymouth to the Lizard*, 1773, Hurd 1809 | RMG G223:2/42, the museum's display image (1,077 by 1,280 pixels) | The Fowey inset's legend ("The Soundings are at low water Spring-tides. Tides rise 15 feet at springs. Neaps 7 or 8. Variation 22° 30′ W", 1774) and its soundings, legible; the Sound and the coast not legible at that size. The Plymouth override names it. |
| Dummer, *The harbour of Falmouth*, 1698 | RMG P/34A(37), the museum's display image (817 by 1,280 pixels) | The Roads' shape before any works; no sounding legible. The Falmouth override names it. |
| Spence, the Scilly Islands, 1792, on Hurd's sheet of 1808 | RMG rmgc-object-540451 | Not read: no display image on the museum's page. White's word for it stands. |
| Bellin, *5e carte particulière des costes de Bretagne*, 1773 | Rumsey, Internet Archive `dr_5e-carte-particuliere-des-costes-de-bretagne-12066036`, the display image (1,536 by 975 pixels) | The coast's shape and the larger names; the soundings in brasses and the legend not legible at that size; the full-resolution JPEG 2000 (14.7 MB, CC BY-NC-SA) cached and not transcribed. |
| Beautemps-Beaupré, *Le Pilote français*, I, 1822 | Défense digital library | Not opened: the site refused every connection from the build network. |
| Bellin, *Carte de l'entrée des rivières de Morlaix, de St Paul de Léon, et Isle de Bas, avec les roches, basses, et isles*, *Petit Atlas Maritime* t. V no. 51, 1764 (package 35b) | Rumsey 6903.538, Internet Archive `dr_carte-de-ientree-des-rivieres-de-morlaix-de-st-paul-de-leon-et-isle-de-ba-6903538`; read 2026-10-02 at full resolution (11,336 by 6,959 pixels) through the Rumsey collection's IIIF server, the crops cached outside the repository (CC BY-NC-SA 3.0) and none committed | Engraved south up. The town of Roscou with its church and its harbour (stippled, dry), the Chenal de Bas and its soundings in brasses (½ twice in the narrows by Roscoff, 2 and 1 east of them, 3 twice south of the island's middle, 6 off the Roche Croix, 10 and 15 at the western entrance, 12 at the Pierre Blanche), the Petite and Grande Lavandière, the Isle Verte, the Isle Ledanet and le Loup, Pointe de Pergueridre, Bloscou, the churches of N.D. de St Paul and N.D. de Bon Secours on the island, le Taureau; the scale, 1,800 toises to 1,330 pixels. No legend for the soundings: brasses at low water of springs, unverified for Bellin. Georeferenced by six control points (residuals 70 to 230 m); the Roscoff override names it and carries the road (3 brasses), the channel west of it (6), the harbour drying, the town and the Isle Verte as land. |
| Beautemps-Beaupré, *Le Pilote français*, the north coast (surveyed 1837 to 1838) (package 35b) | Gallica; the Défense digital library | Not reached: gallica.bnf.fr answered 403 to every request from the build network on 2026-10-02, and the Défense library reset the connection. Later than the period in any case; the Roscoff patch rests on Bellin's sheet and the pilots' words, as it says. |
| Faden 1793, 'Isle de Bas' and the tides of the north coast (package 35b) | the same OCR text, pp. 44 to 48 | Roscoff's free port for the rum "sold to our smugglers"; the eastern passage "at low tide no passing at all" and to be taken with a pilot; the western passage by the Lavandière and the Couillon, a man on the mizzen yard; the anchorage over against the island's great cove "in 4 fathoms at low water"; the tides W ¼ S and E ¼ N; high water at the Isle of Bas with a W by S moon. |
| La Barre, *The French Coasting Pilot*, 1825; Norie, *The New British Channel Pilot*, 1839 (package 35b) | Internet Archive `frenchcoastingp00barrgoog` (the OCR's running heads partly illegible, pp. 39 to 40) and `newbritishchann00norigoog`, p. 148 | La Barre: "Roscoff Harbour or Toum, a place well known to the English smugglers", the island road in three to four fathoms on sand; Norie: "frequented only by smugglers and fishermen", the tide till a quarter past five at full and change. |
| Imray 1874, 'Roscoff', 'Ile de Bas', and 'Scilly Islands' (package 35b) | the same OCR text, pp. 104 to 108 and 211 to 212 | Roscoff "dry at low water", the Isle de Bas's high water 4h 49m at full and change and its springs' rise of 23 feet; St Mary's Road "capable of containing a fleet of 200 sail", St Mary's Pool "where small craft anchor opposite the town", St Mary's Sound "by far the best and safest channel", the fresh water and provisions. |
| *Arrest du Conseil d'État du Roi* of 3 September 1769, on the entrepôt of tafias at Roscoff (package 35b) | Internet Archive `arrestduconsei00fran_32` (the Newberry's French pamphlets), the OCR text | The colonies' rum allowed to lie a year in bond at Roscoff for export abroad: the market file's note on the rum. |
| The French encyclopaedia's pages for Roscoff's marks (package 35b) | fr.wikipedia.org, read 2026-10-02 (the API; several requests refused for their rate) | The positions of the church of Roscoff (built 1522 to 1545, its openwork belfry since 1585), the chapel of Sainte-Anne on the Isle of Bas (the ruins of the old church of Saint-Paul-Aurélien, the sheet's St Paul), the bourg of the island and Pointe de Perharidy: the override's control points. |
| Trinity House, the lighthouse pages; the encyclopaedias' pages for the French lights | trinityhouse.co.uk; en. and fr.wikipedia.org, read 2026-09-30 | The lights' dates: the Lizard 1752, the Eddystone 1698, 1709, 1759 and 1882, the Longships 1795, St Agnes 1680 to 1911, the Bishop 1858, the Wolf 1870 (a daymark 1795), St Anthony 1835, the Start 1836, Godrevy 1859, Trevose 1847, Round Island 1887; the Stiff 1699, Saint-Mathieu 1692 and 1835, Créac'h 1863, the Pierres Noires 1872, Kermorvan 1849, the Four 1874, the Petit Minou and Portzic 1848, Sein 1839, Ar Men 1881, the Île Vierge 1845, Batz 1836, the Sept-Îles 1835, the Triagoz 1864. |

The positions of the features are the modern chart's, checked against the EMODnet coast
and moved by the rule the features file's head states; the doubtful ones say so in `fix`.
The five overrides each name their sheet, their unit, their datum, the datum correction
applied (from memory of the modern tide tables, marked unverified; Roscoff's 1.30 m is
SHOM's BMVE as the tide study quotes the RAM) and their control points.

**The rebuild of 2026-10-02 (package 35b).** The Roscoff override and its harbour group
(`roscoff` in the tool's `REGIONS`, 48.71 to 48.76 N, 4.07 to 3.95 W) were rasterised by
`python tools/build_charts.py --skip-fetch` from the sources cached on 2026-09-30 (their
checksums the manifest's, unchanged). One level-2 tile changed (`175200_-15168`, the north
coast of Léon) and four level-3 tiles were added under Roscoff; every other tile came out
byte for byte as before, the coast moved only at Roscoff, and the manifest's build hash
moved with the hand-made files and the tool's recipe. A rebuild with the same files gives
the same tiles: the tool's output is a function of its inputs.

## The Channel east (package 39a, 2026-10-09)

The region `channel-mid` (48.5 to 51 N, 3 to 1 W, abutting channel-west at 3 W; spec M6
§26, block 1), built by `python tools/build_charts.py --region channel-mid` from its own
fetches, recorded in the manifest beside the earlier ones: GEBCO_2025's area extract over
48.05 to 51.40 N and 3.80 to 0.60 W (ESRI ASCII in a zip of 2,702,066 bytes, retrieved
2026-10-09) and EMODnet's DTM 2024 `elevation` and `elevation_max` over 48.15 to 51.30 N
and 3.70 to 0.70 W (34.9 MB each, classic netCDF from the ERDDAP service, retrieved
2026-10-09), each with its SHA-256 in the manifest; licences as above (public domain;
CC BY 4.0). Thirty-five level-2 tiles (the seam's seven, channel-west's, kept theirs) and
forty-four level-3 tiles in six harbour patches; GEBCO's fill raised to the chart's datum
by the tide table's mean level (`fill_to_chart_datum`; docs/dev/ChartBlocks.md). The
features (`features/channel-mid.yaml`, 123 entries) and two overrides read from:

| Work | Where read | What was taken |
|---|---|---|
| Faden, *Le Petit Neptune François*, 1793 | the same OCR text as above, pp. 26 to 41 and 44 | Cape Barfleur's light-house of 1775, Cherbourg's road and the Isle Pelée, Cape la Hague and the Raz Blanchard; Captain Dobree's directions for Alderney (the Swinge, Burhou, Ortach, the Pierre au Vrach, the Caskets' three lights, La Chole), Guernsey (St Peter's piers, the Little and Great Russels, Brehon's pyramid, Roustel, the Great and Little Roads, the Great Bank, the Hanovaux) and Jersey (St Helier, Castle Elizabeth, St Owen's Bay, the Banc de Vielet, the Pater Nosters, the Ecreho rocks, the Minquiers); the Grand Ance, Carteret, Granville, Chausey, Mount St Michael, Cancale, St Malo's four passages and the Pierre de Rance, Cape Fréhel and its light, La Latte and the bay of La Fresnaye; Morlaix and St Pol de Léon (p. 44, in channel-west.yaml). In period exactly. |
| Martin White, *Sailing Directions for the English Channel*, 1835 | the same OCR text as above, pp. 37 to 45, 58 to 90, 91 to 167 | The Start to Portland and the Needles (Dartmouth's marks and dangers, the Shambles, the Race of Portland, West Bay, the Needles channel); the French coast from Cape la Hague to Cape Fréhel (the Trois Grunes, the Ecrehous, Chausey, St Malo's passages and roads, the Roches Douvres from Beautemps-Beaupré's remarks); the Channel Islands from his survey (the roads of Guernsey and Braye, the Russels, the Swinge, the Race's streams and their hours and rates, high water and the rise at the islands). |
| James F. Imray, *Sailing Directions for the English Channel*, part I, 1874 | the same OCR text as above, pp. 48 to 71 | The Needles and Hurst; Kimmeridge ledge, Weymouth road and harbour, Portland Bill and its lights, Portland ledge and Race (5 or 6 knots at springs), Portland road before and after the breakwater; Tor Bay and Brixham road; Dartmouth's depths in the Dart (11 and 12 fathoms within St Petrox, 10 to 3 1/2 abreast the town): the Dartmouth override. |
| Moore, *The New Practical Navigator*, 1799 | Internet Archive `bim_eighteenth-century_the-practical-navigator_moore-john-hamilton_1799`, the OCR text | The table by the moon's bearing (Weymouth, Dartmouth and Portland Road in the W group, Cape Barfleur W by N, the Caskets NW by W: the merchant's epitome, unverified against the page image); the catechism's Portland and Torbay. |
| Bellin, *St Malo et environs*, *Petit Atlas Maritime* t. V no. 44, 1764 | Rumsey 6903.531, Internet Archive `dr_st-malo-et-environs-6903531`; read 2026-10-09 at full resolution (11,273 by 6,951 pixels) through the Rumsey collection's IIIF server, the crops cached outside the repository (CC BY-NC-SA 3.0), none committed | The Rade de Ranse and its soundings (4 1/2, 5, 6, 7 brasses), the Grand and Petit Bay, l'Islet, the Pierre de Ranse, the Balise des Pourceaux, Solidor, Dinart; georeferenced by five control points (residuals 71 to 102 m): the St Malo override. |
| Bellin, *Coste de Normandie ... avec les isles de Grenesey et d'Aurigny* and *Suite de la coste de Normandie ... avec l'isle de Jersey*, *Petit Atlas Maritime* t. V nos. 39 and 40, 1764 | Rumsey 6903.526 and 6903.527, the IIIF server's overview | Coastal charts at four common leagues to the scale, their soundings in the offing; no plan of a road, no patch. |
| Trinity House, the lighthouse pages | trinityhouse.co.uk, read 2026-10-09 | Portland Bill (1716, Argand 1788, 1869, 1906), the Casquets (30 October 1724; Argand 1790; revolving 1818), the Needles (29 September 1786 on the cliff; 1859), Hurst Point (29 September 1786; 1812), St Catherine's (1838; the medieval light), Anvil Point (1881), Alderney (1912), Berry Head (1906). |
| The French encyclopaedia's pages | fr.wikipedia.org, read 2026-10-09 | Cap Fréhel's light (1702), Gatteville's (1775, 1835); the positions of the Grand and Petit Bé, Solidor, St Malo's cathedral, Fort Harbour and Cézembre (the St Malo override's control points). |
| TICON (Piccioni and others, 2019) | the zip at doi.pangaea.de, fetched again 2026-10-09 | The block's gauges by their coordinates: Weymouth, St Helier, Saint-Malo and Cherbourg (the eleven's, verified again), Bournemouth and Portsmouth (held, `data/tides/constituents.yaml`). CC BY 4.0. |
| Mackenzie's survey of the coast east of Plymouth (Hurd's engraving) | the RMG's collections search | Not found from this machine (the search answered the keywords with unrelated objects); no English sheet read for a patch. |

## Biscay north (package 39b)

The second block of spec M6 §26, `biscay-north` (45.9 N to 48 N, 5 W to 0.9 W, abutting
the Channel's region at 48 N; its southern and eastern bounds lowered a tenth from 46 N
and 1 W so that Rochefort on the Charente lies within them, at no cost in tiles). Its
tiles are cut from the same two grids as the Channel's, fetched for the region on
2026-10-09: EMODnet's DTM 2024 by its ERDDAP service (`elevation` and `elevation_max`
over 45.6 to 48.3 N, 5.15 to 0.7 W, two classic netCDF subsets of 44 MB, CC BY 4.0) and
GEBCO_2025's area extract (45.5 to 48.4 N, 5.25 to 0.6 W, ESRI ASCII, 3.6 MB, public
domain), their checksums in the manifest. 55 tiles at level 2 and 37 at level 3 in six
harbour groups (L'Orient and Port Louis, Palais, Quiberon, the Loire to Paimboeuf, La
Rochelle, the road of Aix and the Basque Road); 12.0 MB with the coast and the features.
The northern row of level-2 tiles, which straddles 48 N, is the Channel's and was
neither written again nor listed (the seam rule); its files are byte for byte as they
were.

| Work | Where read | What was taken |
|---|---|---|
| Faden, *Le Petit Neptune François*, 1793, chapter IV ('the coast of France in the Bay of Biscay'), pp. 65 to 84; 'Tides and Currents', pp. 92 to 93; Du Bocage's soundings, pp. 93 to 94; the Raz, pp. 60 to 61 | Internet Archive `lepetitneptunefr00fade`, the OCR text | The 100 marks of `features/biscay-north.yaml` and the ten of the Raz de Sein in `features/channel-west.yaml` (La Vieille and La Platte, the Livenet, the Pont de Chats and the Cornet, the Pont de Sains, the passage of the Raz in 14 or 15 fathoms, Hodierne); the directions of the five port files; the tides' hours of the epitome's new places and the rises of Faden's table (15 feet on the coast of Poitou; 18 on the south coast of Bretagne, the OCR's «8); the stream areas' sets (the Raz's flood north, the islands' north-east and south-west). In his translation's fathoms and leagues. |
| Bellin, *Carte de l'entrée de la Charente et environs de Rochefort*, *Petit Atlas Maritime* t. V no. 85, 1764 | Rumsey 6903.572 (Internet Archive `dr_carte-de-ientree-de-la-charente-et-environs-de-rochefort-6903572`), read 2026-10-09 at full resolution (5,837 by 6,920 pixels) through the Rumsey IIIF server; the crops cached outside the repository (CC BY-NC-SA 3.0) and none committed | The soundings of the road of Aix and the channel toward the Charente (5 to 10 brasses where the modern grid has 1 to 3 m), the isles, Fouras, the Palles and the names; georeferenced by five control points (residuals 230 to 600 m); the override `overrides/biscay-north/aix-basque-roads.yaml` patches the channel's middle at five brasses and its approach to the river at three. |
| Bellin's other sheets of the block, *Petit Atlas Maritime* t. V, 1764 | Rumsey 6903.553 (L'Orient and Port Louis), 6903.556 (the Morbihan and Quiberon), 6903.558 (Belle Isle), 6903.560 (the Loire to Nantes), 6903.569 (the roads of La Rochelle), through the same IIIF server | Nothing: reachable at full resolution and not transcribed; the four port files without a patch say `datum: unverified`. |
| SHOM, *Références Altimétriques Maritimes* | the WFS layer `RAM_BDD_WLD_WGS84G_WFS:ram_3857` of `services.data.shom.fr/INSPIRE/wfs`, GeoJSON, read 2026-10-09 (data.gouv.fr's record, Licence Ouverte 2.0) | The mean levels (NM) of the nine gauges held and the low water of springs (BMVE) at every port of the block: the road of Aix's patch takes the Île d'Aix's 1.00 m, VERIFIED. |
| TICON (Piccioni et al. 2019), `TICON.txt` | the zip at doi.pangaea.de (PANGAEA 896587), fetched 2026-10-09, SHA-256 7055f8ed…6514, CC BY 4.0 | Nine gauges of the block by their coordinates (Concarneau, Port-Tudy, Le Crouesty, Saint-Nazaire, Paimboeuf, the Pointe de Saint-Gildas, Les Sables-d'Olonne, La Rochelle-Pallice, the Île d'Aix): M2, S2 and N2, held out of the blend (`held_gauges`, after the Channel east's two). |
| The French encyclopaedia's pages | fr.wikipedia.org through its API, read 2026-10-09, slowly (most requests refused for their rate) | The lights' dates and positions: the Baleines (Vauban's tower 1682, replaced 1854), Chassiron (1685; its second tower 1836), Penmarch (1835), Goulphar (1836), Pen Men (1839), Penfret (1838), the Teignouse (1845), the Pilier (1829), Yeu (1830), La Vieille (1887), Tévennec (1875) and the Bec du Raz (1839); La Vieille's and Tévennec's positions and the Raz's six knots at springs; the tower of the Lanterne at La Rochelle. |

## Biscay south and Galicia (package 39c)

The third block of spec M6 §26, `biscay-south` (42.0 N to 45.9 N, 9.33 W to 0.9 W,
abutting Biscay north at 45.9 N and the Portuguese block at 42.0 N; its west moved from
the brief's 9.0 W to the tile column's edge so that Finisterre lies within, at no cost in
tiles). Its tiles are cut from the same two grids, fetched for the region on 2026-10-10:
EMODnet's DTM 2024 by its ERDDAP service (`elevation` and `elevation_max` over 41.8 to
46.15 N, 9.4 to 0.75 W, two classic netCDF subsets of 138.9 MB, CC BY 4.0) and
GEBCO_2025's area extract (41.7 to 46.25 N, 9.5 to 0.65 W, ESRI ASCII in a zip of 11.8
MB, public domain), their checksums in the manifest. 129 tiles at level 2 (the ten of the
northern row that Biscay north lists are its and the two of the southern row that
Portugal lists are Portugal's, the seam rule; the 59 with no water at the datum, inland
Castile, León and the Landes, computed and not written, `skip_dry_tiles`) and 30 at level
3 in seven harbour groups (Royan and Verdon, Santander, Gijón, Ferrol, Corunna, Vigo,
Bayona); GEBCO's fill raised by the French gauges' mean level, 2.5 m
(`fill_mean_level_m`); about 19.3 MB with the coast and the features. No override: no period sheet's datum at a Spanish port was read.

| Work | Where read | What was taken |
|---|---|---|
| Tofiño, *Derrotero de las costas de España en el Océano Atlántico, y de las Islas Azores ó Terceras*, Madrid 1789 (t. II) | Internet Archive `A302201` (the Universidad de Sevilla's copy, public domain mark), the OCR text, checked against `bub_gb_04Yq4fsvB8gC` (the Bayerische Staatsbibliothek's); fetched 2026-10-10 | The marks of `features/biscay-south.yaml` from Cabo Prior to the Minho (pp. 1 to 73) and from the river of Bayonne to Cabo Prior (pp. 131 to 189): the capes, isles, rocks and roads with their depths in brazas and their grounds, the entrances of Passages, St Sebastian, Bilbao, Santoña, Santander, Ribadeo, Ferrol, Corunna, Camariñas, Corcubión, Muros, Pontevedra and Vigo, the hours of high water and the rises in pies de Burgos (the epitome's rows), Santander's ebb of three miles an hour; the lanthorn of St Sebastian and the Tower of Hercules lit. The volume also covers Portugal to Cape Trafalgar and the Azores (for packages 39d and 39e). |
| Tofiño, *Atlas Marítimo de España*, 1789 | Internet Archive `A062039040` (the Universidad de Sevilla's copy, public domain mark), its IIIF server, read 2026-10-10; 46 sheets at about 7,500 by 5,000 pixels | The 'Plano de la rya y puerto de Ferrol' (1789) and the 'Plano del puerto de Santander' (1788) read for names and soundings (their notes: brazas of two varas castellanas at low water of spring tides); not transcribed as patches, no datum's height being read. Among its sheets also Corcubión and Pontevedra, Portugalete, Cadiz's bay and Angra. |
| Faden, *Le Petit Neptune François*, 1793, Magin's 'Sailing Instructions for the Entrance of the Gironde', pp. 84 to 88; 'Coast of Arcasson', 'Bassin d'Arcasson', 'Bayonne', 'St. Jean de Luz', pp. 89 to 92; 'Tides and Currents', p. 93 | Internet Archive `lepetitneptunefr00fade`, the OCR text | The Gironde's marks and channels, the Tower of Cordouan and its fire (the footnote, p. 85), the roads of Verdon and Royan, Arcachon's banks and road, the bar of Bayonne, St Jean de Luz and Socoa; the hours of high water. |
| The Lighthouse Directory (R. Rowlett, University of North Carolina at Chapel Hill, ibiblio.org/lighthouse), its pages for Spain's Basque Country, Cantabria, Asturias and Galicia and France's Aquitaine | read 2026-10-10 (the encyclopaedias refused every request for its rate) | The lights' years: Cordouan 1611 (the conical tower completed 1788), Monte Igueldo 1778 to 1855, the Tower of Hercules restored from 1785; not yet in 1805 Cape Mayor 1839, Estaca de Bares 1850, Machichaco 1852, Peñas 1852, Finisterre 1853, Villano 1854. |
| SHOM, *Références Altimétriques Maritimes* | the WFS layer `RAM_BDD_WLD_WGS84G_WFS:ram_3857`, GeoJSON, read 2026-10-10 (Licence Ouverte 2.0) | The mean levels (NM) of the four French gauges held (Le Verdon-sur-Mer 3.33 m, Arcachon 2.48, Boucau-Bayonne 2.53, Saint-Jean-de-Luz 2.51); the low water of springs at Le Verdon (1.05 m) and Royan (1.20 m) for Royan's port file. |
| TICON (Piccioni et al. 2019), `TICON.txt` | the zip at doi.pangaea.de, fetched 2026-10-10, SHA-256 7055f8ed…6514 (the same file), CC BY 4.0 | Eleven gauges of the block by their coordinates (Le Verdon, Arcachon, Boucau-Bayonne, Socoa, Bilbao, Santander, Gijón, Ferrol, A Coruña, Vilagarcía, Vigo): M2, S2 and N2, held out of the blend. |
## Portugal and Cadiz (package 39d)

The fourth block of spec M6 §26, `portugal` (36.4 N to 42 N, 10 W to 6 W, abutting
Biscay south at 42 N and the Strait at 36.4 N; neither neighbour built at this block's
build). Its tiles are cut from the same two grids as the others', fetched for the region on
2026-10-10: EMODnet's DTM 2024 by its ERDDAP service (`elevation` and `elevation_max` over
36.2 to 42.35 N, 10.3 to 5.8 W, two classic netCDF subsets of 102 MB, CC BY 4.0) and
GEBCO_2025's area extract (36.1 to 42.45 N, 10.4 to 5.7 W, ESRI ASCII in a zip of 8.1 MB,
public domain), their checksums in the manifest. 68 tiles at level 2 (of the 140 that meet
the bounds: the 72 all of land, Portugal's and Spain's interior, are computed for the
distance field and not written, the corridor answering there) and 48 at level 3 in six
harbour groups (the Douro, the Tagus from Cascais to Lisbon, Setúbal, Lagos, Faro, the bay
of Cadiz); GEBCO's fill under them raised to the chart's datum by the coast's own mean
level, 2.0 m (below); about 18 MB with the coast and the features.

| Work | Where read | What was taken |
|---|---|---|
| Tofiño de San Miguel, *Derrotero de las costas de España en el Océano Atlántico, y de las Islas Azores ó Terceras*, Madrid 1789 | Internet Archive `A302201` (the Universidad de Sevilla's copy), the OCR text; the copies `derroterodelasco00tofi_0` and `bub_gb_04Yq4fsvB8gC` beside it | The coast of Portugal from the Minho to Cape St Vincent (pp. 74 to 93, his frigate's survey of 1786 to 1788 with Pimentel's Portuguese directions quoted), the Berlings (pp. 83 to 84), Cape St Vincent to Trafalgar (pp. 94 to 110), the bay of Cadiz by the instruction of the King's pilots (pp. 111 to 120), San Sebastián to Trafalgar (pp. 121 to 128, the Strait's from 36.4 N): the 139 marks of `features/portugal.yaml`, the directions of the five port files, the hours of high water at Lisbon, Cadiz, San Lucar and Ayamonte and the rises at Cadiz and Ayamonte in the epitome, the lights he names (the Senhora da Luz, the Rock's lantern, the Guide, San Sebastián's). In his brazas of six Castilian feet and his leagues of twenty to the degree. In period exactly. Public domain. |
| Tofiño, *Plano del Puerto de Cadiz*, *Atlas Marítimo de España*, Madrid 1789 | Internet Archive `A062039040` (the Universidad de Sevilla's copy, Public Domain Mark), page 24, read 2026-10-10 at full resolution (7,830 by 5,061 pixels) through the Archive's IIIF service; the crops cached outside the repository and none committed | The plan's notes (the soundings in brazas of six feet, reduced to low water of springs of ten feet's range), its soundings in the inner bay and the shoals' names; georeferenced by six control points (residuals 25 to 251 m): the Cadiz override `overrides/portugal/cadiz-bay.yaml`. The atlas's other sheets of the coast (pages 20 to 23 and 28 to 29) are general charts and were not transcribed. |
| Puertos del Estado, REDMAR's reports for Huelva (`GLOB_2_3_3329`) and Bonanza (`GLOB_2_3_3333`), and the list of stations (`INT_3`) | bancodatos.puertos.es, the PDFs, read 2026-10-10 | The mean sea level and the lowest astronomical tide above each gauge's zero (Huelva 203 and 7 cm, Bonanza 173 and 19), and the observed low water of springs (47 cm at both): the two gauges' mean levels and the Cadiz patch's datum (0.40 m, Huelva's, put for Cadiz). Reused under Puertos del Estado's open-data terms (attribution). |
| EPSG's record 10393 (the Instituto Hidrográfico's transformation, revised 2023-08-07) | epsg.io, read 2026-10-10 | The Zero Hidrográfico 2.08 m below the Cascais datum in the Tagus and 2.0 m offshore: the Cascais and Lagos gauges' mean levels (judgement) and the block's fill level. |
| TICON (Piccioni et al. 2019), `TICON.txt` | the zip at store.pangaea.de (PANGAEA 896587), fetched 2026-10-10, SHA-256 7055f8ed…6514, CC BY 4.0 | Five records of the block by their coordinates: Cascais, Lagos, Huelva, Bonanza, Cadiz (held, `data/tides/constituents.yaml`); no gauge at Leixões, Lisbon or Setúbal. |
| The Portuguese and Spanish encyclopaedias' pages | pt. and es.wikipedia.org, read 2026-10-10 one page at a time (the API refused the build network for its rate) | The lights' dates and positions: the Senhora da Luz (in service 1761), the Rock (1772), the Guide (a light at the hermitage from 1523, the tower 1761), São Julião (1761), the Bugio (the tower 1775), Carvoeiro (1790), Espichel (the tower 1790), Cape St Vincent (the convent's light relit 1606, the tower 1846), the Berlenga (1842), Santa Maria (1851), Mondego (1858), Outão (built 1880), Chipiona (1867), San Sebastián's (a light at least from the sixteenth century); the castles of Cadiz's bay and Rota (the override's control points). |
| Huddart, *The Oriental Navigator*, 1794 and 1801; Imray's *Memoir of the North and South Atlantic*, 1847 (Internet Archive `bim_eighteenth-century_the-oriental-navigator-_1794`, `orientalnavigat00huddgoog`, `memoirofnorthsou00jameiala`) | the OCR texts | Nothing: the *Oriental Navigator* has Madeira and the Canaries and no Lisbon; the 1847 item is the volume of Africa and the Americas. No printed table of the Portuguese coast's winds was read, and the climatology's box stays PROVISIONAL. |
| Moore, *The New Practical Navigator*, 1799 | the OCR text read for package 39a | His table of latitudes and high water names Oporto, the Rock, Lisbon, Espichel, St Vincent and Cadiz, but its hours' column is lost in the OCR: no row taken. |
## The Strait (package 39f)

The sixth block of spec M6 §26, `strait` (35.5 N to 36.4 N, 6.5 W to 5.0 W, abutting the
block `portugal`, package 39d, at 36.4 N, so that Cadiz and its bay are that block's and
Sancti Petri, Cape Roche, Conil and Cape Trafalgar this one's). Its tiles are cut from the same two grids,
fetched for the region on 2026-10-10: EMODnet's DTM 2024 by its ERDDAP service (`elevation`
and `elevation_max` over 35.35 to 36.80 N, 6.85 to 4.55 W, two classic netCDF subsets of
12.3 MB, CC BY 4.0) and GEBCO_2025's area extract (35.25 to 36.90 N, 6.95 to 4.45 W, ESRI
ASCII, 1.4 MB, public domain), their checksums in the manifest. Twelve tiles at level 2 of
the fifteen that meet the bounds (the two of the row from 36.29 N west of 5.92 W are
`portugal`'s, merged first: the seam rule, docs/dev/ChartBlocks.md; the one east of them,
the hills of Medina, all land and not written, `skip_dry_tiles`) and fourteen at level 3 in
four harbour groups (the Bay of Gibraltar and Algeciras, Tarifa, Ceuta, Tangier); 4.0 MB
with the coast and the features. EMODnet covers the Strait's water whole (56 cells of 0.01°
where GEBCO reads sea and EMODnet nothing, all at the shore); GEBCO's fill is raised by the
world's mean level, which over the block is Le Conquet's alone (3.98 m; the block's gauges
held; the block's own level, `fill_mean_level_m`, tried at the merge with 39d and
refused: it sank Tarifa's island, docs/dev/ChartBlocks.md).

| Work | Where read | What was taken |
|---|---|---|
| Tofiño, *Derrotero de las costas de España en el Mediterráneo y su correspondiente de África*, Madrid 1787 | Internet Archive `derroterodelasco00tofi`, the OCR text, pp. 1 to 27 and the introduction (pp. LII to LVI) | The marks of `features/strait.yaml` east of Cape Trafalgar: the coast from Trafalgar to Carnero (Barbate, Zahara, the Camarinal, Cape Plata, Bolonia, Punta Paloma, Valdevaqueros, the Peña, Tarifa and its isle, the Marroquina, Guadalmesí, the Acebuche, Tolmo, the Frayle, Carnero, Pigeon Island), the Strait's dangers by his theodolite bearings (the Cabezos, Arroyo del Puerco, the rock of Valdevaqueros, the Pearl), the Bay of Algeciras and Gibraltar (Getares, San García, the Green Island, Algeciras and the Galera, the Palmones, Punta Mala, the lines' forts, the moles, the anchorages, Europa), the coast of Africa (Spartel, Tangier and its bay, Malabata, the Alcázar, Cires, Parsley Island, Leona, Benzú, the Torre Blanca and its rock, Ceuta, the Acho); the tides (p. 8: the rising water runs west along both shores, the falling east; pp. 9 and 21: high water at Tarifa at noon, in the bay at one, 7 to 8 and 5 to 6 feet of Burgos); "las corrientes generales para el E." (p. 21); the sounding unit, brazas of Burgos (p. 19). Public domain. |
| Tofiño, *Derrotero de las costas de España en el Océano Atlántico*, Madrid 1789 | Internet Archive `bub_gb_04Yq4fsvB8gC`, the OCR text, pp. 121 to 130 | The castle and bar of Sancti Petri, the Pulpera and the Tinosa, the Juan Vela, Torre Bermeja, the tower of the Barrosa and the Cabeza del Puerco, the Laja de Plaste afuera (the OCR's "Haste"), the Marrajotes, the Laja of Cape Roche, Torre Blanca (pp. 121 to 126: the marks south of 36.4 N that package 39d left to this block; his distances on this stretch a fifth short of the modern chart's, his bearings kept); Conil and its Atalaya, Castilobos, Cape Roche, the Laja of Conil, the sand bank and the Aceytera off Cape Trafalgar with their bearings, the Laugh of the Cape, the flood off Trafalgar setting SE to NW. Public domain. |
| Tofiño, *Plano geométrico de la Bahía de Algeciras y Gibraltar* (surveyed 1786; *Atlas Marítimo de España*, 1789) | David Rumsey 13360.037, Internet Archive `dr_plano-geometrico-de-la-bahia-de-algeciras-y-gibraltar--levantado-por-el-13360037`; read 2026-10-10 at full resolution (10,379 by 17,270 pixels) through the Rumsey IIIF server, the crops cached outside the repository (CC BY-NC-SA 3.0), none committed | The legend (the letters A to Z and a to q of the bay's places; "Los Nos de la Sonda son Brazas de á dos Varas Castellanas"; the bottoms' letters); the soundings about the Green Island and the town of Algeciras, georeferenced by three control points (residuals 76 to 120 m): the bay's override, the water of 1786 where the modern port of Algeciras stands. |
| John Purdy, *The New Sailing Directory for the Mediterranean Sea*, London 1826 | Internet Archive `newsailingdirec01purdgoog`, the OCR text, pp. 1 to 9 and 349 to 353, and the page images of pp. 6 to 8 (the tide's hours) | The tides and current of the Strait (p. 8: high water at Trafalgar V 1/4, Tarifa XI 1/4, Gibraltar XII 1/4, rising 5 feet; near Tangier at 12; the current from the Atlantic in the middle setting generally east; pp. 349 to 351: the current in a degree regulated by the tide, from 3 to 6 miles, sometimes westward across the Strait at full and change west of Tarifa); the English marks and anchorages (Pearl's 9 or 10 feet, the back of the Rock in 20 fathoms, the New Mole in war, Tangier's 12-foot ledge, Benzú, Ceuta, Captain Knight's survey of Ceuta and Tetuan bays of 1799, the fleets watering at Tetuan); Tangier's trade with Gibraltar (Jackson's words). Later than the period, and the nearest English directions read; much of it Tofiño's in English. Public domain. |
| John Hamilton Moore, *The New Practical Navigator*, 1799 | Internet Archive `bim_eighteenth-century_the-practical-navigator_moore-john-hamilton_1799`, the OCR text | Gibraltar in the table by the moon's bearing's South group (12 o'clock), unverified against the page image. |
| William Lempriere, *A Tour from Gibraltar to Tangier, Sallee, Mogodore ... and Morocco*, 1800 | Internet Archive `bim_eighteenth-century_a-tour-from-gibraltar-to_lempriere-william-md_1800`, the OCR text, pp. 39, 318 and 326 | Sidi Mahomet's peace with all Europe; Muley Yazid's war with Spain of 1790: Morocco's relations in `data/nations.yaml`. |
| TICON (Piccioni et al. 2019), `TICON.txt` | the zip at doi.pangaea.de (PANGAEA 896587), fetched 2026-10-10, SHA-256 7055f8ed…6514 (the same file), CC BY 4.0 | Four gauges of the block by their coordinates (Ceuta, Tarifa, Algeciras, Gibraltar; none at Tangier): M2, S2 and N2, held out of the blend (`held_gauges`, after Biscay north's nine); the sum of the forty amplitudes at Algeciras for the patch's datum, judgement. |
| The Spanish and English encyclopaedias' pages | es. and en.wikipedia.org, the pages' wikitext, read 2026-10-10 one at a time (the API answered 429) | The lights' dates (Trafalgar 1860, Carnero 1874, the Almina 1 December 1855, Spartel 1861 to 1864, Europa 1 August 1841, Tarifa's first record a plan of 1826, the shrine of Our Lady of Europe out of use after 1704); positions of Cape Trafalgar, Carnero's light, Cape Spartel, Parsley Island, Monte Hacho; the Camarinal's name moved to the Cabo de Gracia; Morocco's peace with the United States (1786, the war of June 1802 to September 1803), Sulayman's withdrawal from European trade after 1798, the plain red flag before 1915. |

The positions were placed from the modern chart, the encyclopaedia's coordinates and
Tofiño's bearings, then checked against the block's tiles by the features file's rule (39
moved, each in `fix`, and 5 of the twelve marks of Sancti Petri added at the merge with
39d; the Cabezos, the Pearl, the Aceytera, the rock of Valdevaqueros, the Juan Vela, the
Laja de Plaste, the Marrajotes and the Laja of Cape Roche, which EMODnet's grid does not
resolve, kept where Tofiño's bearings put them; the Laja of Conil a five-metre shoal of
the grid exactly at his bearings).

## Madeira and the Western Islands (package 39e)

The fifth block of spec M6 §26, widened by decision 44 to the Azores: two regions alone
in the ocean, `madeira` (32 to 33.5 N, 17.5 to 16 W) and `azores` (36.5 to 40 N, 31.5 to
24.5 W). Their tiles are cut from the same two grids, fetched on 2026-10-10 into a fresh
cache: EMODnet's DTM 2024 (`elevation` and `elevation_max`, 31.5 to 33.85 N and 17.95 to
15.65 W, 20.0 MB each; 36.2 to 40.25 N and 31.6 to 24.15 W, 111.4 MB each; CC BY 4.0)
and GEBCO_2025's area extracts (2.6 MB and 11.5 MB, public domain), their checksums in
the manifest. Madeira 25 level-2 tiles and 5 level-3 tiles (Funchal, Porto Santo), the
Azores 153 and 7 (Angra, Ponta Delgada, Horta and the Fayal channel); about 3.4 and
40.5 MB with their coasts. **The corridor widened to 32 W**: a third GEBCO extract
(31.9 to 51.1 N, 32.1 to 0.9 W, ESRI ASCII in a zip of 193.3 MB, SHA-256 69c4dbf9…eb9c,
retrieved 2026-10-10) and 48 tiles built from it; held uncommitted for the owner's word,
since every existing corridor tile changes with it (docs/dev/TuningNotes.md, package 39e).

| Work | Where read | What was taken |
|---|---|---|
| *The Oriental Navigator*, second edition, Laurie and Whittle, 1801 | Internet Archive `orientalnavigat00huddgoog`, the OCR text, 'Directions for sailing from the British Channel towards Porto Santo, Madeira, the Canaries ...', pp. 22 to 25 (the first edition of 1794, `bim_eighteenth-century_the-oriental-navigator-_1794`, the ECCO microfilm's OCR) | Madeira's marks and Funchal Road: the Desertas and the Bugio, the small island like a low wall and the high pyramid rock taken for a ship, the passage eight miles broad and its south-westerly current in the breezes, the passage between the Desertas not to be attempted, the low point west of the town and the Brazen Head, the Loo and its fort, the Citadel, the berth in 18 to 30 fathoms on sand with two cables on the anchor, the ground east and west of it, the landing within the Loo, the surf, the land and sea breezes, the south-westers of January to March, the tide's rise of 7 1/2 feet; Porto Santo's road in 12 fathoms and its hummocks seen 15 or 20 leagues off. |
| The Hon. Thomas Howe, 'Madeira. The annexed sketch of the South Side of Madeira and the Desertas', 1787 | Internet Archive `bim_eighteenth-century_madeira-the-annexed-ske_howe-hon-thomas_1787`, the OCR text | The text the Oriental Navigator follows nearly word for word (the Desertas, the passage, the breezes of the valley of Funchal); the vessel of 200 tons through the Desertas' narrow passage in April 1762. |
| Vicente Tofiño de San Miguel, *Derrotero de las costas de España en el Océano Atlántico, y de las Islas Azores ó Terceras*, Madrid, 1789 | Internet Archive `derroterodelasco00tofi_0`, the OCR text, pp. 190 to 235 (public domain) | The 59 marks of `features/azores.yaml`: every island's points, towns, roads and anchorages with their depths in brazas and their grounds, the Formigas surveyed (all visible, a shoal to the S E with no less than eleven brazas), Monte Brasil and the castles of Angra, the Cabras, Praya, the Peak of Pico measured at 2935 varas and seen 32 leagues in clear weather, the Bank of Fayal with 22 Spanish feet and its marks, Fayal Road and its marks, high water at Fayal at half past twelve and the rise eight feet, the stream through the channel N E and S W at three miles; the port files' directions. His bearings are true (the Punta Delgada and the Galera prove it). His plans of Angra and of Fayal ("véase su plano") were not found. |
| J. W. Norie, *A New and Complete Epitome of Practical Navigation*, 1805 | Internet Archive `norie-1805-a-new-and-complete-epitome-of-practical-navigation`: the OCR text for the table of latitudes and longitudes (the longitudes lost to the columns), and the page images of Table XLI, pp. 248 to 250, through the archive's IIIF server, read 2026-10-10 | High water at full and change: Funchal 12h 4m, 7 feet; Angra Bay, Terceira, 11h 45m, 8 feet; Fayal Road 2h 20m (the first figure faint), 4 1/2 feet: the epitome's three places of the islands. No row for St Michael's. |
| William Herbert, *A New Directory for the East-Indies*, 1791 | Internet Archive `newdirectoryfore00herb`, the OCR text, p. 273 | Read, not cited: the passage from the Lizard to between Madeira and Porto Santo; the variation in Fayal Road in 1764. |
| TICON (Piccioni et al. 2019), `TICON.txt` | the zip at store.pangaea.de (PANGAEA 896587), fetched 2026-10-10, the same SHA-256 7055f8ed…6514, CC BY 4.0 | Five gauges of the islands by their coordinates: Funchal (1976 to 2013), Ponta Delgada (1978 to 2012; the file's shorter BODC series of the same place 36 degrees earlier in M2), Angra (1976 to 1983, its 1957 to 1962 series agreeing), Horta (1984 to 1986), Santa Cruz das Flores (2006 to 2013): M2, S2 and N2, held (`held_gauges`), no mean level read. |
| The Portuguese encyclopaedia's pages | pt.wikipedia.org, the pages themselves (the API refused for its rate), read 2026-10-10 | The lights' dates, every one after 1805: the Ponta de São Lourenço 30 September 1870 ("the oldest light of Madeira"), the Ilhéu de Cima built 1900, the Ponta do Pargo 5 June 1922; the Ponta do Arnel 26 November 1876 ("the first light of the Azores"), the Ferraria 1901, Gonçalo Velho 15 November 1927, the Ponta do Topo 1927, the Contendas 1 February 1934, the Ponta da Ilha 1946, the Ribeirinha 1 November 1919 to 1998, Santa Clara at Ponta Delgada 1945; positions where the page gives them (São Lourenço, the Ilhéu de Cima, the Ribeirinha). |

## The Channel's east block (package 79b, 2026-10-29)

The region `channel-east` (49 to 51.5 N, 1 W to 2.5 E, abutting `channel-mid` at 1 W): the
Wight's eastern end, Spithead and St Helens, Portsmouth, Poole, Selsey and the Owers, the
Sussex coast to Beachy Head, Rye bay and Dungeness, Dover, the South Foreland, the Downs,
the Goodwin and the North Foreland; the Seine's mouth and the Havre, Fecamp, Dieppe, the
Somme, Boulogne, Calais and the Flemish banks to Dunkirk. Its tiles are cut from the two
grids, fetched for the region on 2026-10-29 through the proxy: EMODnet's DTM 2024 by its
ERDDAP service (`elevation` and `elevation_max` over 48.55 to 51.75 N, 2.15 W to 2.75 E,
two classic netCDF subsets of 57.9 MB, CC BY 4.0) and GEBCO_2025's area extract (48.45 to
51.85 N, 2.25 W to 2.85 E, ESRI ASCII in a zip of 4.0 MB, public domain), their checksums
in the manifest. 57 level-2 tiles of the 63 that meet the bounds (the six of the column
from 1.23 W to 0.80 W are channel-mid's by the seam rule) and 73 level-3 tiles in eight
harbour patches (Spithead, Poole, the Downs, Dover, the Havre, Boulogne, Calais, Dunkirk;
Spithead's and Poole's in channel-mid's water west of 1 W, where channel-mid lists no
level-3 tile); 13.4 MB with the coast and the features. GEBCO's fill raised by the world's
mean level (1.48 to 6.83 m over the fetch box; Dover among the eleven gauges). No override:
no period sheet of the block was read with its datum, and every port file says `datum:
unverified`. The features (`features/channel-east.yaml`, 137 entries) and the tide's and the
ports' files read from (the five pilots' OCR texts committed under `docs/references/pilots/` from this package on, the brief's rule, where the blocks before kept them in the cache):

| Work | Where read | What was taken |
|---|---|---|
| Faden, *Le Petit Neptune François*, 1793 | the same OCR text as above (`pilots/faden-1793-le-petit-neptune-francois-ocr.txt`), pp. 2 to 22 | Dunkirk's road behind the Brack (4 feet on the bank, 9 or 10 fathoms east of the town, 6 to 8 west), the west and east channels, the Splinter, the buoys of 1771 and 1776, the tide rising 12 feet; Gravelines, Calais (Paradise dry at low water, dangerous with a northerly wind), the banks of Flanders and their tides; Blanc Nez and its rocks, Gris Nez, the road of Wissant, the Calbarde (the Ridge, 15 feet), St John's road before Ambleteuse; Boulogne's bank with its buoy and the mast and lanthorn; Etaples, the Somme, Treport, the Basse Hurel, Dieppe and its road under St Nicholas's church (7 or 9 fathoms), Cape Lailly's light first lit 1 November 1775 and La Galère; St Vallery en Caux, Fecamp's two roads, the Needles of Etretat, Cape Antifer; Cape la Heve's two lights of 1775; M. de Gaulle's directions for the roads of Havre (1776); the Havre, Honfleur, the Amfar, the Touque, the Dive, the Orne and the rocks of Calvados. In period exactly. |
| Moore, *The New Practical Navigator*, 1799 | the same OCR text as above, p. 142 (the table by the moon's bearing) and pp. 298 to 300 (the catechism) | The table's groups for St Helen's, Spithead, Portsmouth, Pool, Shoreham, Dungeness, the North Foreland, the Downs, Dover, Calais and Dunkirk (the moore table's rows, unverified against the page image); the Downs' anchoring marks and mooring, the Goodwin steep-to, the Ripraps, Dungeness and its roads, the shoals off Beachy Head and Pevensey, the Owers' floating light "shifted several times", the Princessa, the Dean and the Warner and the Nab's red buoy (no light at the Nab in 1799). |
| J. W. Norie, *A New and Complete Epitome of Practical Navigation*, 1805 | Internet Archive `norie-1805-a-new-and-complete-epitome-of-practical-navigation`: the OCR text for the 'Examination of a Young Sea Officer' (pp. 299 to 302), and the page images of Table XL (p. 217) and Table XLI (pp. 248 to 252) through the archive's IIIF server, read 2026-10-29 | The lights on the coasts of England and France in 1805 (the North Foreland, the North Sand Head's floating light in a triangle, the South Foreland's two, Dungeness, the Owers' floating light; Cape la Heve's two, Cape Lailly, Dieppe and St Valery); the Downs' anchoring mark (Upper Deal mill and Deal castle in one, 9 or 10 fathoms); mooring at Spithead (the best bower to the S E); the hours and rises of high water for 27 places of the block (the norie table's rows); Dover's rise of 14 feet. |
| Martin White, *Sailing Directions for the English Channel*, 1835 | the same OCR text as above, pp. 45 to 60 | Spithead's leading mark and the limits of its anchorage, St Helens' anchorage in 7 fathoms, the Nab light-vessel's marks (in place by 1834), the Owers (the Elbow 5 1/2 miles from the Bill, 4 to 24 feet) and their light-vessel's bearing, the Looe's streams by Mackenzie's survey (3 knots at springs, 2 at neaps), the Park, the Bognor rocks, Seaford road, Beachy Head's seven cliffs and Belle Tout's light, the Royal Sovereign shoals (9 feet), Fairlight's 600 feet, Dungeness and its two bays, the Roar and the Swallow, the Downs' anchorage, the Varne and the Ridge, the Vergoyers and the Banc de Basse, the tides of the Strait and of Deal; Cape la Heve's two fixed lights, Fecamp, Antifer, Point d'Ailly and La Galère, the Somme, Montalembert seen 12 leagues. |
| James F. Imray, *Sailing Directions for the English Channel*, part I, 1874 | the same OCR text as above, pp. 1 to 12, 23 to 24, 33 to 43, 54 to 55 | The North Foreland's light, the Goodwin and Trinity bay, the North Sand-head, Gull and South Sand-head lightvessels (the Trinity House notice of 1832 naming the three), the Gull Stream, the Brake, the Downs and the Small Downs, Deal bank, Ramsgate; Dover's tidal harbour (the Admiralty pier, later, not drawn); Newhaven's tide; Selsey's streams; the Horse and Dean, the Princessa, Bembridge ledge, the Nab rock (23 feet), the Long Rock, St Helen's road, Spithead's 10 to 12 fathoms, the dockyard's and Ryde's tides; Poole's bar, its double tide and Studland bay. Later than the period: the banks are the same banks. |
| The encyclopaedias' pages | en. and fr.wikipedia.org, read 2026-10-29 (by the session's web reader; the Trinity House pages answered 404) | The lights' years: the South Foreland's pair of 1635 (rebuilt 1793 and 1795), the North Foreland's of 1636 (oil 1792), Dungeness's Wyatt tower of 1792 (to 1904), Belle Tout 1828 and 1834, the Goodwin's first lightship 1795 (the Lightship page has 1793), the Owers' 1788, Cape la Heve's two of 1775, Ailly's of 1775, Dunkirk's fanal on the Risban of 1683 (carried away 1825), Calais's watch-tower light of 1818 and its lighthouse of 1848, Gris Nez's of 1837, Gravelines's of 1843, the Tour d'Odre fallen in 1644. |
| The Maritime Archaeology Trust, 'Lighthouses and Lightvessels' | maritimearchaeologytrust.org, read 2026-10-29 | The Nab lightvessel active from 24 September 1812 (the Public Ledger and Daily Advertiser of 29 September), the Owers from 1788, the North Goodwin from 1795. |
| TICON (Piccioni and others, 2019) | the zip at doi.pangaea.de, fetched again 2026-10-29 (SHA-256 7055f8ed…6514, the same file) | The block's gauges by their coordinates: Newhaven, Le Havre, Dieppe, Boulogne, Calais and Dunkirk (held, `data/tides/constituents.yaml`), Dover (the eleven's, its figures again); Sheerness, the Thames's, not taken. CC BY 4.0. |
| SHOM, Références Altimétriques Maritimes | the WFS layer `RAM_BDD_WLD_WGS84G_WFS:ram_3857` of `services.data.shom.fr/INSPIRE/wfs`, read 2026-10-29 | The NM (mean level above the zero) of Le Havre 4.96, Dieppe 5.08, Boulogne 5.00, Calais 4.03 and Dunkerque 3.24 m (the held gauges' levels), and the BMVE of each (for a later patch). Licence Ouverte 2.0. |
| Hurd's and Mackenzie's sheets of the English side; Bellin's and the *Neptune François*'s plans of the French ports | not fetched | Mackenzie's survey east of Plymouth was not found from this machine (package 39a); no sheet of the block was fetched with its datum, so no patch rests on one. |

## The unverified list, checked

Each item of the study's §7 was checked from the build network on 2026-09-30 and the
finding recorded in `data/charts/unverified-checks.yaml`, which the tool copies into the
manifest's `notes`. In short: Mackenzie's datum, the GEBCO_2025 file size and Le Créac'h's
date are verified; the Défense library and Gallica still refuse the build network (the
Commons copies stand, and Chapman's 1809 survey of Plymouth Sound is there to read); SHOM's
two licence statements are still in conflict and no image of theirs is used; the UKHO
bathymetry licence is still unread and unneeded; GSHHG's tolerances, the datum offsets at
the four ports, the brasse on the French sheets and the Seven Stones light-vessel's year
stay unverified and are marked so where they are used.

## The recipe for the rest

`python tools/build_charts.py` fetches the region's sources into `.cache/charts/` (or
`--cache DIR`), builds the region and writes the manifest; that is what the repository
carries. The world and the Atlantic are built on the owner's machine and never committed
(spec M5 §10): `--world` fetches GEBCO's global GeoTIFF zip (4.2 GB) and writes level 0
into `tiles/0/` (150 tiles, 26.5 MB, twelve minutes), `--atlantic` level 1 into `tiles/1/`;
git ignores both folders, the manifest lists their tiles only when the build made them,
and the runtime reads whichever are present. `--reuse-world` keeps a built world level as
the last manifest lists it after a change of the hand-made files; `--skip-fetch` refuses
the network. A new region is a recipe in `REGIONS`, a features
file and its overrides, and the same run (C §5.2: "adding a region later is adding tiles
and a features file, nothing else").
