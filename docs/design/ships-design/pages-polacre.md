# Pages: the polacre by rule, no plan of her type found (Chapman 1781, Steel 1805, Forfait 1788; Steel 1794's plates; the Spanish artillery treatises), December 2026

Package 90's step 1 for the polacre (`Plan-Package90.md` §8.0 step 1, §8.2, §13.1 item 4;
`Design-Ship-Polacre.md` §3.1, §4, §6.1, §17.2 items 5 and 7). It serves `data/ships/polacre.yaml` and
`data/ships/polacre-of-war.yaml` when her builder writes them. **No plan of her type (S or S†) was
found**, and the one collection most likely to hold one, the Biblioteca Virtual de Defensa, served only
a maintenance page on 2026-12-05 (§1.1). So her shape is given **by rule (R)** on *Angel de la Guarda*'s
row, her beak, sheer and stern by JUDGEMENT set to hold the owner's reading of Monleón's print, and her
masts and spars by Forfait's tables read on the page images. Facts only: every image stays outside the
repository (`D:/Projects/FreeSail/reference-cache/polacre/`, §10); books are cited by page and quoted
for a few words at most. Nothing in the repository was changed. The figures her design carries are set
old beside new in `design-changes.md` (this folder).

The marks:

- **read**: seen on the page image (a crop at full resolution); "read (OCR)" is a text layer only.
- **catalogue**: from a library's, museum's or archive's record or search result.
- **computed**: arithmetic on read figures by `scripts/compute.py` (§10); the rule is named.
- **measured**: off an image; only the rough rake of Steel's plate (§6.2), for the eye.
- **memory, unverified**: not checked during this step.
- **JUDGEMENT**: this note's reasoning, a figure a file would carry, with its reason.

**Units.** Chapman's tables are in Swedish feet (0.2969 m; his cubic foot of sea water weighs 63 Swedish
pounds, p. 78's note), and his rules are not homogeneous (the breadth goes as the length to the
four-fifths), so they are applied in Swedish feet only. Forfait's in pieds du roi (0.3248 m), 12 pouces
of 12 lignes; a rake "16 lignes par pied" is a slope of 16/144. Spanish weights in quintales of 100
libras, the libra 0.4608 kg (VR-Sp §7); an English cwt 50.80 kg. Her particulars, from Winfield et al.
2023, pp. 1083-1086 (VR-Sp §12): eslora 25.08 m (84.47 Swedish ft, 77.22 pieds), manga 7.52 m (25.33 ft,
23.15 pieds), puntal 3.34 m.

**The frame (checked before writing).** Her design names her datum for spars as the upper deck (Pol-D
§2.2, D18 (a)) and her profile in the file's frame (`Build-Ships.md` §5.1): **x in metres forward of the
middle of her load waterline, z in metres above it, square to it; half-breadths (hb) in metres.** Her
load waterline is the design's 24.9 m (JUDGEMENT, kept: §3.1). The rules give her load line inclined to
the keel (Chapman's drag, §3.2), so z is taken above the load line itself and the keel's lower edge
falls aft. The rules' "middle" is the middle of the length from head to head (Chapman) or of the length
(Forfait); taken here as the middle of her waterline within ±0.1 m (JUDGEMENT: on a deck about 0.4 m
above the water the eslora's overhangs are a few centimetres each). No plan exists to show an inclined
line or an after draught, so the two faults found on the *Diana*'s and the tartane's sheets cannot
arise; the rules' draughts are both at the main frame (§3.2), not aft.

## 0. In brief

- **Task 1, a plan: none found.** Searched, by URL (§1.1): the Biblioteca Virtual de Defensa (down for
  maintenance, the scripted fetch and the built-in browser alike); Europeana's API (17 hits on
  *polacra*, *polacre*, *pollacra*: no plan); the Sjöhistoriska museet's Chapman plates, all 62 plates'
  records listed (no polacre); Royal Museums Greenwich (six polacre objects, all pictures); PARES
  ("plano polacra": no data); Wikimedia Commons; the Internet Archive. Gallica refused the session
  outright and the Biblioteca Digital Hispánica put up a human-verification challenge, which was not
  attempted. Found on the way, none a plan: a Rijksmuseum model of a Dutch "polakker" (NG-MC-674), a
  BNE sheet of 18th-century vessel types copied from a 1781 drawing (two polacras among them), Steel
  1794's plates of a Mediterranean bark and a polacre (§6).
- **Task 2, her shape by rule (R).** Chapman 1781, Table No. 1 (pp. 202-203), "Heckbotts ou Pinques" (the
  middle kind, JUDGEMENT on the kind, the three kinds given), and the pinks' Table No. 3 (pp. 206-207),
  on her length: breadth 7.23 m (hers 7.52), **draught 3.44 m at the main frame** (3.09 to the rabbet
  and a 0.35 m keel), **drag 0.33 m**, the greatest section **1.93 m forward of the middle**, block 0.52,
  waterplane 0.80, midship 0.77, KB 1.11 m under the water, BM 2.00 m on her own beam. Steel 1805
  (pp. 235-236): the top-timber line at midships **2.05 m above the water**, the load line **3.41 m** above
  the keel's underside, the lower height of breadth a few inches above the water. Taken: **draught 3.42
  m** at the middle (was 3.3, JUDGEMENT), displacement about 321 t (design 329 t, within 3%).
- **Her deck, by her own puntal**: about **0.42 m above the water at side amidships** (0.27 to 0.54 by the
  calibration's readings and the draughts), against the design's 1.4 m, which came from the brig's method
  and not from her row (§3.4). **For the owner** (the report's first question 2).
- **Task 3, masts and spars by rule.** Forfait's Table IV third column (p. 136) is **her own rig** as
  Forfait tabulates it: a xebec hull "having only the fore in lateen sail", with a square main of three
  sails and a lateen mizen under a square mizen topsail (p. 130 derives the polacre from it, p. 131 keeps
  her lateen forward in the Mediterranean). Its places and rakes (**fore 0.407 L before the middle, raked
  7.1° forward; main 0.044 L abaft; mizen 0.367 L abaft, raked 6.3° aft**), its **fore lateen yard 0.915 L
  = 22.95 m** and **mizen lateen yard 0.466 L = 11.69 m**; the **main pole by the Levant's rule, 4⅕
  breadths = 31.58 m** heel to truck (read on p. 133; the OCR lost the fraction), checked by Forfait's own
  eye rule (p. 132) on his ships' Table 1 (p. 106) at 31.27 m; the main's yards by that table, **12.09 /
  9.03 / 5.77 m**; the mizen a pole of 17.69 m whose truck stands 15.5 m above the water against the
  fore's head at 15.3 m (the owner's "about the same height" holds). The xebec column's own main (26.07 m,
  yards 13.59 / 10.21 / 8.08 m) is recorded beside it: **for the owner** (question 1). The page images
  close sums the research note found open: Forfait's aviso had a 32½-ft topmast and a 24-ft topgallant
  mast (OCR 31½ and 14), so 114½ less 17 is 97½ (§5.1).
- **Task 4, the jibs' stays against the fore lateen's yard: no source shows it.** Read: Fincham p. 287
  (the Sicilian *balanza*: a headsail from the bowsprit's end to the head of a lateen foremast), Steel's
  bark plate (lines from her outrigger's end to the fore masthead, the yard's lower arm beside them),
  Willaumez's POLACRE (a lateen set as a headsail), Forfait p. 130 (jibs come with the square fore in the
  Ocean). How a stay and the yard's lower arm clear each other is drawn or said by none. **For the owner**
  (question 3), with a pick.
- **Task 5, the brass guns' weights: found, two treatises agreeing within 4%.** Ibáñez and Barela 1770,
  written for the Armada's own artillery corps, p. 132 (the bronze pieces of the ordinance of 19 November
  1742): 24, 66 quintales; 16, 44; 12, 35; 8, 26; 4, 15. Salas 1833, p. 98, the mean of the Seville
  castings to 1827: 6,435, 4,350, 3,600, 2,600 and 1,410 libras, with short 12s, 8s and 4s of 2,100, 1,382
  and 680. Ciscar 1830 p. 46: the bronze 24 weighs 1,435 libras more than the Armada's iron 24. **No 18
  and no 6 in the bronze series**: the *San Josef*'s "18s" and any 6s are JUDGEMENT (§7).
- **Found for the xebec on the way** (§5.3): Table IV's first column read on the page image confirms her
  design's 2.533, 2.300 and 1.333 B, 1.017 and 0.915 L, 0.407 L, and gives her mizen lateen yard (0.466
  L, 55 pieds, "illegible" in her note) and her rakes (6.3° aft, 6.3° aft, **7.1° forward**: her design's
  7° JUDGEMENT stands as read).

## 1. The sources

### 1.1 Where a plan was sought (task 1)

| Collection | URL (2026-12-05) | Result |
|---|---|---|
| Biblioteca Virtual de Defensa (the Archivo Histórico de la Armada's plans, PB-021 and PB-039 among them) | `https://bibliotecavirtual.defensa.gob.es/BVMDefensa/es/consulta/registro.do?id=1037832`, `.../es/inicio/inicio.do`, `.../es/catalogo_imagenes/grupo.do?path=350671`, `.../i18n/oai/oai.do?verb=Identify` | every address answered 302 to `https://bibliotecavirtual.defensa.gob.es/?...`, a page titled "Index" whose only content is a maintenance image ("Imagen Mantenimiento de la Pagina"), to a scripted fetch and to the built-in browser alike. **The search through the drawings was not done.** A web search shows the library's image groups indexed by others (`grupo.do?path=75197` to `75237`), not opened |
| Europeana (aggregates Hispana, the BNE, CER.es museums, the Rijksmuseum, RMG) | `https://api.europeana.eu/record/v2/search.json?query=polacra` (4), `polacre` (9), `pollacra` (4); `"Corbeta de Guerra la Diana"` (0: the BVD's plans are not harvested there) | no plan. Pictures: Museu de Mallorca bills of lading and an 1881 ex-voto; Museo Marítimo del Cantábrico's 1985 print of an 1855 *polacra redonda*; the Rijksmuseum's model NG-MC-674 (below); RMG's Adriatic sketch; the BNE sheet (below) |
| Sjöhistoriska museet, Chapman's *Architectura Navalis Mercatoria* (1768) | the IIIF manifests `https://ems.dimu.org/api/iiif/0110247{89680 to 89930}/manifest.json`, 251 requests at 0.3 s (`scripts/scan_dimu.sh`) | the descriptions of Pl. I to LXII listed (Pl. XXIX not found; a second "Plansch XXIV" record, 011024789850, is likely it): **no polacre on any plate**; Pl. L No. 7 a "Spanish bark", a boat-sized craft by its neighbours (catalogue); Pl. LXII's 24 rigs have none (read there, Pol §0) |
| Royal Museums Greenwich | `https://www.rmg.co.uk/collections/search/polacre` | six objects, all pictures: PAH4615 (a rough sketch, "Polacre under power, Venice"), PAI4888 ("Polacre a la voille", a print), PAI2265 ("Polacre Vaisseau Provencal"), PAI7560 (a Venetian polacre among others); no ship plan (catalogue) |
| PARES (Spain's state archives, Simancas' maps and plans among them) | `https://pares.cultura.gob.es/ParesBusquedas20/catalogo/find?nm=&texto=polacra&signaturaCompleta=S` (1,422 records, papers that name polacras; the Simancas filter returned an application error); `...texto=plano%20polacra...` | "No data found" for *plano polacra* |
| Gallica (BnF) | `https://gallica.bnf.fr/SRU?operation=searchRetrieve&version=1.2&query=...polacre...` and the same through the built-in browser | refused: a Cloudflare block page (HTTP 403). Not reached: Pâris's *Souvenirs de marine*, the *Atlas du génie maritime*, another copy of Forfait 1788 |
| Biblioteca Digital Hispánica (BNE) | `https://bdh.bne.es/bnesearch/Search.do?text=polacra...` | a "human verification" challenge page; **not attempted** (bot checks are not to be passed). The BNE sheet below was seen only as Europeana's 400-px thumbnail |
| Wikimedia Commons | API search `polacre` (251 hits, 8 images), `polacra` (70, mostly the cape of that name), `Category:Polacchi (ships)` | no plan: Steel 1794's two plate crops (§6), Jouve 1679 (pls. 27-28, out of the period), Becquet's lithograph of 1856 (Antwerp MAS, CC0), Roux's two (Pol §9) |
| Internet Archive | `https://archive.org/advancedsearch.php?q=polacre+OR+polacra+OR+polacca` (315 hits: music and noise); a search for Pâris's *Souvenirs de marine* (0) | no plan |
| Museo Naval, Madrid (its albums: the Marqués de la Victoria's) | through the BVD (down); a web search (`"plano" "polacra"` with the museum's name) | not reached |
| Museu Marítim de Barcelona | not searched in its own catalogue; its library's 1788 *Reglamento general de las Guarniciones y Tripulaciones* is on the Archive (`bibliotecammb248`), fetched as text, not used | not reached |

**Found on the way, none a plan, each for the eye only:**
- **Rijksmuseum NG-MC-674, "Model of a Polacre"** (Public Domain Mark; `http://hdl.handle.net/10934/RM0001.collect.244489`;
  catalogue): a painted, rigged frame model of a three-master of the Dutch state (the arms on her
  stern), three decks partly removable, a round tuck stern, a wheel abaft the mizen, "three-masted
  polacre rig" with a lateen yard on the mizen and a mizen topmast with an old round cap. A northern
  warship's hull, not her type's; its scale and date not given. Not measured.
- **BNE, "[Algunas embarcaciones del siglo XVIII]"** (bdh0000185519, CC BY-NC-SA; Europeana's thumbnail
  only): a pen sheet copied from a drawing signed in 1781 by a general of the navy (the name partly
  illegible in the record); among a pink, a French xebec, a Catalan místico, a galiot and a packet, **two
  polacras, one "of 18 guns"**, both drawn square-rigged at the thumbnail's size (read, at 400 px).

### 1.2 What was fetched and read

| Work | Item, rights shown | Leaves fetched (`page/nNNN.jpg`) | Read on the image |
|---|---|---|---|
| Chapman, *Traité de la construction des vaisseaux*, Paris 1781 (the tree's OCR: `docs/references/chapman/`) | IA `bub_gb_KdnWSHfxqmUC`, Public Domain Mark | n260 to n267 (pp. 202 to 209) | Table No. 1, the rules (pp. 202-203); Table No. 3, the pinks computed (pp. 206-207) |
| Forfait, *Traité élémentaire de la mâture des vaisseaux*, Paris 1788 (the tree's OCR) | IA `bub_gb_AQUHAAAAQAAJ`, Public Domain Mark | n122, n150 to n152, n159, n174 to n178, n180 to n182 | Table 9 (p. 77), Table 1 of ch. 4 (p. 106), Table 5 (p. 114), pp. 129-133, Table IV (p. 136) |
| Steel, *The Elements and Practice of Rigging and Seamanship*, vol. I, 1794 (the tree's OCR) | IA `bim_eighteenth-century_the-elements-and-practic_steel-david_1794_1` | n366 to n380 | the plates of foreign vessels: Norwegian cat and bark; polacre and pink; howker, bomb ketch, xebec and dogger (published 3 and 27 March 1794) |
| Ibáñez and Barela, *Tratado de la Artillería ... del Real Cuerpo de la Armada Naval*, 1770 | IA `A003024` (Universidad de Sevilla), Public Domain Mark | n136, n148, n149 (pp. 119, 131, 132) | the bronze guns' ordinance, their table and their weights |
| Ciscar, *Cartilla de artillería de marina para el uso de los guardias marinas*, 1830 | IA `bub_gb_IJDxs8ZX0RYC`, Public Domain Mark | n60 to n63 (pp. 43 to 46) | Labayru's rule of weights; the iron guns of 1728 and 1783-84; the bronze 24 against the iron |
| Salas, *Prontuario de artillería para el servicio de campaña*, 1833 | IA `A316032` (Universidad de Sevilla), Public Domain Mark | n114 (p. 98), n121 (fetched, not used) | the table of the bronze guns: dimensions, weights, costs, crews |
| Steel 1805 (the tree's OCR, `docs/references/steel/`) | as `pages-steel-1805-bodies.md` | none | pp. 234-236, read (OCR), the text clean |

The owner's private passages were not opened: what this step needed
of them is in VR-Sp §12.

## 2. The rules as read

### 2.1 Chapman 1781, Table No. 1, "Règles de proportions pour les Bâtimens marchands" (pp. 202-203; read)

Four kinds (frigates; heckboats or pinks, "a middle between the first and the third", p. 78; cats or
barks; flat vessels). For each, in Swedish feet, of the length x between the perpendiculars of the stem
and the post: the displacement outside the frames D = x³/k (k 56, 54, 52, 63); the greatest breadth outside
the frames z = x^(4/5)/c (c 1.383, 1.429, 1.476, 1.6); the depth h from the load waterline to the rabbet's
upper edge at the main frame (frigates x/8.1; pinks x^(1−1/60)/7.547; barks x^(1−1/30)/7.032); the keel's
height under the rabbet k (x^(2/5)/4.64, x^(3/7)/5.66, x^(1/2)/8.4); the difference of draught d (x^(3/4)/23.3,
x^(2/3)/17.5, x^(2/3)/18.8); the main frame's area and the waterplane's (formulas on the same page). Page
203 gives the centre of buoyancy, the metacentre and the stability. **Checked**: the text's worked
example (a bark of 200 lasts, pp. 79-80: x 115.14, z 30.29, h 13.98) is reproduced by these formulas to
the last figure (computed).

The computed Table No. 3 for pinks (pp. 206-207) adds, size by size, the draughts aft and forward, the
place of the main frame and of the centre of gravity forward of the middle, KB, BM and GM.

**Chapman's text** gives the main frame's place (pp. 81-82, OCR l. 10096-10123: four to eight times the
centre of gravity's distance forward of the middle, the full merchantmen the more) and nothing for the
heights of breadth: those are drawn on his plates, not ruled in the text read (OCR searched for *lisse
du fort* and *plus grande largeur*; ch. IX's worked draught is one ship's, not a rule).

### 2.2 Steel 1805, Book II ch. III §1 (pp. 235-236; read (OCR))

For merchant ships: the moulded breadth "about three-twelfths" of the length; the top-timber line at its
lowest place "five twenty-thirds of the length"; the load-water line "about five-eighths" of that height,
set up from the keel's underside; the lower height of breadth and the wale's lower edge at midships at
about the load line, "a few inches higher" by Steel's advice, lifted forward to about the hawse holes and
aft a little above the wing transom; the sheer "more straight" in small ships built for speed.

### 2.3 Forfait 1788 (read on the page images)

- **The Levant's rule, p. 133**: the main pole mast of a three-master **4 times and ⅕** the breadth, of a
  brigantine **4 times and ⅓** (the fractions read at 4×; the old-style 5 and 3 both descend, told apart
  by Forfait's own checks: the flûte *la Tamponne* 25 pieds broad (Table 5, p. 114) gives 105 at 4⅕, and
  the aviso masted as a brigantine, 24 broad (Table 9, p. 77), 104 at 4⅓, the two figures p. 133 prints).
- **The eye rule, p. 132**: a pole mast's eyes where the three-piece system would put them. The aviso's
  example on the page: lower mast 58, topmast 32½, topgallant mast 24 pieds, "114" (114½), less the
  heads 7, 4 and the topgallant's pole 6, 97 pieds to the topgallant shrouds' eye; the pole 103; the lower
  eye 51; the topmast's 79½ from 90½. **The sums close**: the research note's open sums (Pol §2.5) were
  the OCR's 31½ and 14.
- **Diameters, p. 133**: the main pole 1/60 to 1/62 of its length at the deck, a square pole fore 1/68; the
  yards' lengths by the system's own proportions, their diameters a twentieth less (lower) and a fifteenth
  less (upper); "never" the mizen as a pole in the Mediterranean's square-sailed vessels.
- **Table 1 of ch. 4, "Bâtimens à trois mâts" (p. 106)**: masts by the breadth, yards by the length, for a
  ship of 192 pieds (B/L 0.266) and one of **91 pieds (B/L 0.250)**. The 91-foot column, used here: main
  2.302 B (head 1/9), fore 2.082 B, mizen 1.575 B (head 1/9), bowsprit 1.366 B, main topmast printed
  **0.416** B (head 1/9), fore topmast 1.360 B, topgallant masts 0.854 B (pole ¼), mizen topmast 0.953 B
  (pole ¼); main yard 0.482 L, fore 0.446 L, **mizen yard (*vergue d'artimon*) 0.446 L**, main topsail 0.360
  L, main topgallant 0.230 L, **mizen topsail (*perroquet d'artimon*) 0.240 L**. **Probable misprint**: the
  main topmast's 0.416, read here as 1.416 (the fore topmast's 1.360 times the 192-ft column's main-to-fore
  ratio, 1.520/1.449, gives 1.427).
- **Table IV, "Chébecs anciens et modernes" (p. 136)**: the *Caméléon* of 20 guns (118 by 30 pieds) in
  three rigs. **Column 3, "the same, having only the fore in lateen sail"**: mât de mestre 2.400 B (72 pieds,
  head 8), trinquette 2.300 B (69, 23 pouces thick, head 6), mizen 1.700 B (51, head 5½), main topmast 1.333
  B (40, head 8), mizen topmast (*perroquet de fougue*) 1.333 B (40, head printed 15), éperon 0.187 L (22);
  the trinquette's lateen yard 0.915 L (108 pieds, 10½ pouces), the main yard 0.542 L (64), main topsail
  0.407 L (48), main topgallant 0.322 L (38), mizen topsail 0.322 L (38), **mizen lateen yard 0.466 L (55)**;
  the main **0.044 L abaft the middle** (5 pieds 3 pouces), the trinquette **0.407 L before** (48 pieds), the
  mizen **0.367 L abaft** (42 pieds 6 pouces); the rakes in lignes a pied, the mizen **16 aft**, the
  trinquette **18 forward**, the main's **illegible on this copy** (a 1 and a broken glyph, between 1 and
  19); sail area 10,252 square pieds. Columns 1 and 2 give the main 16 lignes aft.

### 2.4 Steel 1794, the descriptions and plates of foreign vessels (p. 236 and the plates; read)

The text gives no figure for a polacre or a polacre-settee. The plates draw a **polacre** (square on three
pole masts, a bowsprit and jibs) and a **bark**, which the text (p. 236) gives as a Mediterranean
three-master with no bowsprit, her foremast raking "much forward" under a lateen, her main a pole with
three square sails as the polacre's, her small mizen with a mizen and a topsail: **the bark is her rig
without the headsails**. No polacre-settee is drawn.

## 3. Her hull by rule (task 2)

### 3.1 The figures (Chapman's three kinds on x = 84.47 Swedish ft; computed)

| | Frigates | **Pinks** (taken) | Barks | Hers |
|---|---|---|---|---|
| z, greatest breadth outside the frames | 7.47 m | **7.23 m** | 7.00 m | **7.52 m** (Winfield's manga; whether over the plank is not said) |
| h, water to the rabbet at the main frame | 3.10 m | **3.09 m** | 3.08 m | |
| k, the keel under the rabbet | 0.38 m | **0.35 m** | 0.33 m | |
| draught at the main frame, h + k | 3.47 m | **3.44 m** | 3.40 m | |
| d, the drag (aft less forward) | 0.36 m | **0.33 m** | 0.30 m | |
| D, displacement outside the frames, Chapman's own breadth | 289 t | **299 t** | 311 t | |
| Cb (D over x z h), Cw, Cm | 0.49, 0.78, 0.74 | **0.52, 0.80, 0.77** | 0.56, 0.83, 0.79 | |
| D on her own beam at the kind's Cb, to the rabbet | 291 t | **312 t** (321 t with about 3% for keel, post and stem: JUDGEMENT) | 334 t | design 329 t |

- **The kind, JUDGEMENT**: the pinks, Chapman's middle kind "between" the gun-carrying frigate-built
  merchantman and the pure carrier, as the polacre serves as an unarmed trader and on one hull as the
  polacre of war (Pol-D decision 1); Steel's and Falconer's polacre is a vessel of burthen. Her beam is
  nearer Chapman's frigates' (−0.7%) than his pinks' (−3.9%): her hull is broad for her length, as a
  Mediterranean trader's (JUDGEMENT on the reason). The draught barely moves with the kind (3.40 to 3.47 m).
- **The pinks' Table No. 3 interpolated at her length** (rows 23 and 24, 85.6 and 81.7 ft; computed):
  draughts aft 3.62 m and forward 3.30 m to the keel's lower edge, the main frame 3.08 m to the rabbet;
  **the main frame 1.93 m forward of the middle** (6.49 ft), the centre of gravity 0.35 m forward; KB 1.11 m
  under the water; BM 1.85 m at Chapman's breadth, **2.00 m on hers** (as the beam squared); GM, loaded, 1.06
  m at his.
- **Steel 1805 on her length** (computed): the top-timber line at midships 5.45 m above the keel's underside;
  the load line at five-eighths of it, **3.41 m**; so the top-timber line stands **2.05 m above the water**
  amidships. Steel's merchant breadth, 6.27 m, is far under hers: recorded, not used.

### 3.2 The load line and the draught (R)

- **Draught 3.42 m** at the middle of her waterline to the keel's lower edge: the mean of Chapman's pinks
  (3.44 m at the main frame) and Steel's merchantman (3.41 m), which agree within 1%. ±0.05 m between the
  rules; the rules' own band (Chapman's three kinds) 3.40 to 3.47 m.
- **The load line inclined to the keel by Chapman's drag, 0.33 m deeper aft** over her length (0.76°):
  the keel's lower edge at **z = −3.42 + 0.0133 x**, so −3.59 m at the post (x −12.45) and −3.25 m at the
  waterline's fore end. Plainly: the drag is Chapman's rule for a pink of her length, not drawn; a file
  that wants an even keel takes 3.42 m level.
- **Not an after draught**: Chapman's h is at the main frame and his drag is given apart; Steel's load line
  is set at the top-timber's lowest place, amidships. The tartane's fault (Chapman's after draught taken as
  level) does not arise.
- **Her waterline, 24.9 m (JUDGEMENT, unchanged)**: her eslora is on her lowest deck, which stands only
  about 0.4 m above the water amidships (§3.4), so the overhangs at the waterline are a few centimetres
  each: the design's 24.9 m stands, ±0.3 m.

### 3.3 Displacement and form (R, with one JUDGEMENT)

- **About 321 t** (312 t to the rabbet at Chapman's pinks' block 0.52 on her own length, beam and h, and
  about 3% for the keel and its timbers, JUDGEMENT), against the design's 329 t: −2.5%, inside the 15% that
  §5.0 principle 8 allows. **Unchanged** in the design; the coefficients (Cb 0.52, Cw 0.80, Cm 0.77) are the
  builder's targets for her drawn hull, marked `rule`.
- **The greatest breadth 1.93 m forward of the middle** (Chapman's pinks, Table No. 3): her `breadth_line_m`'s
  widest station, marked `rule`.
- **KM about 4.33 m above the keel's underside** (computed: the draught 3.44, less KB 1.11, plus BM 2.00), M
  0.89 m above the water: the builder's check on her drawn hull, never a filed figure.

### 3.4 Her deck, from her own puntal (computed; JUDGEMENT on the calibration)

Her puntal is 3.34 m "from beneath the lowest continuous deck to the hold's bottom" (VR-Sp §7). From the
keel's lower edge to the deck at side, add the keel, the floor and ceiling, the deck's plank, less its
round-up at the side. **Calibrated on the one Spanish plan measured with its row**: the *Diana* (PB-021,
puntal 16 pies, 4.46 m) has her keel's lower edge 3.63 m under her line at the middle and her deck at side
(the upper red line, ruled) 1.33 m above it (`pages-diana.md` §4.2, §5.2): **puntal + 0.50 m** to the deck
at side (+0.35 m if her deck is the third red line, the reading not taken). On her:

| Draught | Deck at side above the water, amidships |
|---|---|
| 3.30 m (the design's) | 0.54 m |
| **3.42 m (§3.2)** | **0.42 m** (0.27 m on the *Diana*'s other reading) |

- **About 0.42 m, band 0.27 to 0.54 m** (JUDGEMENT on the calibration: the *Diana* is a corvette, her keel
  and floors heavier than a trader's would make the polacre's deck a little higher, not lower). The
  tartane's plate draws hers at 0.54 m (`pages-tartane.md` §5.2): a laden Mediterranean trader's low waist
  under a high bulwark (§4.1).
- **The design's "about 1.4" (the brig's method)** would put her keel's lower edge 4.82 m under her deck
  at side, 0.98 m more than her puntal and the *Diana*'s offset allow at a 3.42-m draught. **The cause**: a
  figure carried from another hull's method rather than taken from her row. Looked for elsewhere: the
  xebec's design holds "about 1.2 m, measured at step 1" (Xeb-D §2.1, judged until her plan is read), the
  same cause pending; the tartane's (0.54 m) and the *Concepción*'s and the *Diana*'s are measured.
- **What follows for her armed fits** (estimate, JUDGEMENT on the sill): a sill 0.40 m above the deck (the
  brigs' 1 ft 4 in, `pages-zaz4491.md` §0) stands about 0.82 m above the water; with about 3.7 m of
  half-breadth there and the lee port's 0.3048 m (`Build-Ships.md` §5.4's method), **her waist ports would
  shut near 8° of heel** (the brig 17.1°, the schooners 10.2°). Measured when her ports are set; her raised
  quarterdeck's ports would stand higher.

## 4. For the profile: the points in metres (hers)

### 4.1 By rule and by JUDGEMENT

| Line | Points (x, z) or as stated | Mark | Reason |
|---|---|---|---|
| The keel's lower edge | (−11.95, −3.58), (0, −3.42), (+9.5, −3.29) | `rule` | §3.2; the forefoot's start at +9.5 JUDGEMENT |
| The main breadth (lower height of breadth) | **(+1.93, +0.10), hb 3.76**; lifted to about +1.2 at x +11 (the hawse holes, under the deck forward) and +1.7 at x −12 (a little above the wing transom) | `rule` amidships, `judged` at the ends | Steel p. 236 ("a few inches" taken as 4 in); Chapman's main frame |
| The deck at side | (−4.0, 0.50), (0, 0.42), (+6, 0.70), (+12.4, 1.80); **raised quarterdeck** from x −4.0 aft, 0.75 m above the main deck: (−4.0, 1.25), (−12.6, 1.60) | `judged` (0.42 computed, §3.4) | the owner's "a clear step in the rail for the raised quarterdeck area"; the step's height a man steps up (JUDGEMENT); its break 2.9 m abaft the main mast so the main's fife rail stands in the waist |
| **The rail** (the bulwark's top) | (−12.93, 3.45) taffrail, (−8, 3.15), (−4.05, 2.95) top of the step, (−3.95, 2.20) foot of the step, (−1.0, 2.05) lowest, (0, 2.05), (+4, 2.20), (+8, 2.70), (+11, 3.30), (+12.75, 3.85) stem head | 2.05 `rule` (Steel); the rest `judged` | **the owner's "reasonably aggressive sheer"**: forward 1.80 m of rise over 12.75 m, between the *Diana*'s measured rise (0.97 m over 17.3 m) and the tartane's (1.95 m over 10.4 m), about 2½ times the corvette's slope and three-quarters of the small lateen craft's; aft 0.15 m to the step, 0.75 m of step, 0.50 m to the taffrail |
| **The beak** (`head_m`) | from the stem at the water (+12.45, 0.0), (+13.4, 1.0), (+14.9, 1.9), **its point (+16.95, 2.50)** | `judged` | Falconer PROW (a pointed cutwater with a grating, "of a polacre"); **4.2 m beyond the stem head**, Forfait's merchant tartane's éperon ratio, 0.167 of her length (Table II, ruled for the tartane at 10½ pieds of 62¾), shorter than the xebec's 0.187 L (Table IV); its point at about the forward deck's height |
| The stem's fore face | (+9.5, −3.29) forefoot, (+12.0, −1.5), (+12.45, 0.0), (+12.75, 3.85) | `judged` | a near-upright stem behind the beak (JUDGEMENT) |
| **The stern** | **square**: the post's after face raked 8° from the square of the keel, (−11.95, −3.58) to (−12.45, 0.0); `knuckle_z_m` +1.60; the transom to the taffrail (−12.93, 3.45); `transom_hb_m` [2.00, 1.80] | `judged` | the owner's "lateen sheeted to a short boom atop the transom": a transom, so square; the post's rake the tartane's measured 8.4° (rounded); the transom's half-breadths 0.27 and 0.24 B, a merchantman's square stern fuller than the *Diana*'s 0.22 B (JUDGEMENT); the knuckle at the quarterdeck's level |
| Half-breadths at the water by station | none sourced: the default rule (`Build-Ships.md` §5.3) with `form.fullness` set so that her drawn hull meets **Cw 0.80, Cm 0.77, Cb 0.52** | `rule` (the targets), `judged` (the lines) | Chapman's pinks, §3.1 |

The x of each point stands ±0.1 m on the frame's middle (the frame's check), every `judged` z ±0.2 m; the
points are a builder's starting line, to be faired by `freesail/ship/form.py` and the owner's eye.

### 4.2 Heights above the deck (for the design's §4)

The masts' heels on the keelson at about 2.0 m under the water at the middle (JUDGEMENT: the merchant
brig's step, 2.1 m under a 3.5-m line, Fincham p. 88, scaled), so about 2.4 m under her deck at side;
each heel follows the keel's drag. Heights in §5.2.

## 5. Masts and spars by rule (task 3)

### 5.1 Her masts (R unless marked)

| Mast | Place (x) | Rake | Length | Heights above her water | Source |
|---|---|---|---|---|---|
| **Fore**, a lateen mast, one stick | **+10.21 m** (0.407 L before the middle) | **7.1° forward** (18 lignes a pied) | **17.30 m** heel to head (2.300 B), the head 1.50 m (6/30 B); 0.48 m thick at the deck (23 pouces on 69 pieds) | head about 15.3 m (heel −1.86) | Table IV col. 3, p. 136. Steel's bark: "much forward" by the text (p. 236), about 10° on the plate (measured roughly, ±3°, a view not to scale; for the eye). The design's −8° (JUDGEMENT) becomes −7.1° |
| **Main**, a pole | **−1.10 m** (0.044 L abaft) | **4° aft, JUDGEMENT**: column 3's figure is illegible (0.4° to 7.5°), columns 1 and 2 give 6.3° for a lateen main; 4° the merchant brig's (Fincham p. 88), inside the band, holding the owner's "aft-raked mainmast" | **31.58 m** heel to truck (the Levant's 4⅕ B, p. 133); checked 31.27 m by the eye rule on Table 1's 91-ft ship (−1.0%); eyes from the heel: the lower shrouds **15.39 m**, the topmast's **24.85 m**, the topgallant's **29.67 m**; 0.51 to 0.53 m at the deck (1/60 to 1/62) | truck about 29.5 m (heel −2.01); about 29.0 m above her deck | pp. 132-133, Table 1 p. 106. **Beside it, column 3's own main as a pole: 26.07 m**, its eyes 16.04 and 24.06 m, truck about 24.0 m above the water (the owner's question 1). Lescallier p. 372's "less tall" gives no figure |
| **Mizen**, a pole | **−9.20 m** (0.367 L abaft) | **6.3° aft** (16 lignes a pied) | **17.69 m** heel to truck: Table 1's mizen 1.575 B (11.84 m, head 1/9) and its topmast 0.953 B (7.17 m, pole ¼) as one stick by the eye rule; eyes 10.53 and 15.90 m | truck about 15.5 m (heel −2.12) | Table 1 p. 106 (length), Table IV col. 3 (place, rake). **The owner's reading holds**: her mizen's truck 15.5 m against her fore's head 15.3 m. Column 3's own mizen (21.43 m as a pole) would stand 3.7 m above her fore |
| **Bowsprit**, one piece | from the stem head | JUDGEMENT | **10.27 m** whole (Table 1's 1.366 B); no jib-boom (Lescallier p. 370); its outboard JUDGEMENT, about 6 m beyond the stem head (over the 4.2-m beak), for the owner's "reasonably short" and three headsails' tacks | | Table 1 p. 106 |

Plainly: the main's pole and her mizen are taken from Forfait's ships' table, her fore, places and rakes
from his xebec table's polacre-rigged column. Forfait p. 133 sets a pole mast's yards by "the
proportions due to each system", so the main's yards go with the system its height comes from (§5.2).

### 5.2 Her yards (R)

| Yard | Length | Source | The design's |
|---|---|---|---|
| **Fore lateen yard** | **22.95 m** (0.915 L), of two pieces (Lescallier p. 378), slung at a third (p. 379): 7.65 m before the slings | Table IV cols. 1 and 3, p. 136 | about 0.75 of the waterline, 19 m (JUDGEMENT) |
| **Mizen lateen yard** | **11.69 m** (0.466 L); Table 1's *vergue d'artimon* 11.19 m (0.446 L) beside it | Table IV col. 3; Table 1 | about half the fore's, 9.5 m (JUDGEMENT): the ratio holds, 0.51 |
| **Main course yard** | **12.09 m** (0.482 L) | Table 1 (the 91-ft ship), with the Levant main | the generator's merchant rules |
| Main topsail yard | **9.03 m** (0.360 L) | Table 1 | the same |
| Main topgallant yard | **5.77 m** (0.230 L) | Table 1 | the same |
| **Mizen topsail yard** | **6.02 m** (0.240 L, *perroquet d'artimon*) | Table 1 | "about the main topgallant yard's": holds (5.77 m) |
| Beside them, column 3's (with its 26.07-m main) | main 13.59, topsail 10.21, topgallant 8.08, mizen topsail 8.08 m | Table IV col. 3 | |

Diameters by Forfait p. 133: the lower yards a twentieth, the upper a fifteenth under their system's.

- **A check for her builder** (computed, JUDGEMENT on the angle): slung near her fore's head (about 14.5
  m above the water) and peaked at 70°, the fore lateen's lower arm puts its car about 7 m above the water
  over the beak (x about +15). The car is held down by the ourses to the weather bow (Lescallier p. 379);
  Forfait p. 121 has the yard hoisted to the masthead (read there, `pages-tartane.md` §1.3). On her broad hull Forfait's masts (by the breadth)
  stand tall against his yards (by the length): fore head to yard 0.75, the *Caméléon*'s 0.64.
- **The lateens' change at the lead's ruled rate** (8.7 s a metre, one hand for 2.5 m, at least four;
  computed): **fore 200 s and 9 hands** (was 165 s and 8 at 19 m), **mizen 102 s and 5** (was 83 s and 4).

### 5.3 Found for the xebec (Table IV column 1, read on the page image)

Her design's ratios stand as read: main 2.533 B (76 pieds, 26 pouces, head 7), trinquette 2.300 B (69,
23, head 6), mizen 1.333 B (40, 11, head 4), éperon 0.187 L (22); the main lateen 1.017 L (120 pieds, 11½
pouces), the trinquette's 0.915 L (108), **the mizen lateen 0.466 L (55 pieds, 6 pouces)**, where her note
had "illegible"; the main at the middle, the fore and mizen 0.407 L (48 pieds) before and abaft; **rakes
16 lignes a pied aft (main), 16 aft (mizen), 18 forward (trinquette): 6.3°, 6.3° and 7.1°**; sail area 7,408
square pieds. For the xebec's step 1, to cite as read.

## 6. The jibs' stays against the fore lateen's yard (task 4; Plan §13.1 item 4)

### 6.1 What the sources give

| Source | What it shows | Access |
|---|---|---|
| Fincham 1843, p. 287, BALANZA | the Sicilian *balanza*, fore and mizen rigged as xebecs, with **a triangular sail from the end of the bowsprit to the head of the fore-mast**: a headsail's stay to the head of a lateen foremast | read (OCR); later than the period |
| Fincham p. 292, SCAMPAVIA | a polacre main, lateen fore and mizen, "a short outrigger, and a triangular sail" | read (OCR) |
| Steel 1794, the bark's plate (facing p. 236) | no bowsprit; an outrigger forward; lines from its end up to the fore masthead, the lateen yard's lower arm reaching past the outrigger's end beside and above them | read on the plate at its size; the lines are not named |
| Willaumez 1831, POLACRE (Pol §3.2) | in the Levant a lateen set at the fore part in place of a staysail, its tack at a short bowsprit's end | read there |
| Forfait 1788, pp. 130-131 | the jibs, the bowsprit and its boom come with the square foremast for the Ocean; the Mediterranean polacre keeps her lateen forward; whether her jibs stay with it, not said | read |
| Lescallier 1791, p. 376 | lateen masts carry no stays | read (OCR) (Pol §3.1) |
| Steel's polacre plate; Lescallier Pl. XIX (not viewed) | square foremasts with ordinary stays: not her case | read; not viewed |

**Plainly: no rigging text or plate read shows how a polacre's headsails' stays clear the fore lateen and
its yard.** The only arrangement any source draws for a headsail with a lateen fore runs it from the
bowsprit's (or outrigger's) end to the fore masthead (Fincham p. 287, Steel's bark). The owner's reading
of Monleón's print shows three headsails with the lateen fore (VR-Sp §12): a check for the eye.

### 6.2 The two ways open (JUDGEMENT; for the owner, question 3)

- **(a) Stays from the fore masthead, above the lateen's slings, to the bowsprit** (my pick): the yard's
  lower arm lies to leeward of them on either tack, beside and under them; the change (*muder*) passes the
  car **abaft** the mast (the lead's ruling of 2026-11-18), so the yard never crosses them. The headsails
  set on the stays, the sail of the lateen to leeward of the jibs' sheets.
- **(b) The headsails set flying**: no standing stays, each hoisted on its own luff rope to the fore
  masthead and tacked at the bowsprit, as Willaumez's Levant headsail is.

For a player the two sail alike: only the drawing differs (the stays drawn or not), and under (a) a stay
can be a part that carries away.

## 7. The brass guns' weights (task 5)

### 7.1 What the treatises give (read on the page images)

| Calibre (libras) | Ibáñez and Barela 1770, p. 132 (the ordinance of 19 November 1742, "a corta diferencia") | Salas 1833, p. 98: round figures "in all the authors" / the mean of the Seville castings to 1827 | kg (Salas' mean) | English cwt | Length (1770, p. 131) |
|---|---|---|---|---|---|
| 24 | 66 quintales (6,600 libras) | 6,400 / **6,435** | 2,965 | 58.4 | 10 pies |
| 16 | 44 | 4,200 / **4,350** | 2,004 | 39.5 | 9 |
| 12 | 35 | 3,600 / **3,600** | 1,659 | 32.7 | 9 |
| 8 | 26 | 2,600 / **2,600** | 1,198 | 23.6 | 8 |
| 4 | 15 | 1,410 / **1,410** | 650 | 12.8 | 7 |
| 12 short | — | 2,100 | 968 | 19.0 | |
| 8 short | — | 1,382 | 637 | 12.5 | |
| 4 short | — | 680 | 313 | 6.2 | |

- **The series is the land service's**: the 1770 treatise, written for the Armada's corps, gives the bronze
  pieces as the ordinances of 1718 and 1742 fixed them "for the service ashore", in five calibres, 24, 16,
  12, 8 and 4 (p. 119), and the Armada's own guns in iron (p. 133, the ordinance of 1728; read (OCR)). Ciscar 1830
  (p. 46) compares the Armada's iron 24 (5,000 libras, by the tables of 1783-84) with "the bronze of the
  same calibre in use ashore", 6,435 libras by Salas, and gives the bronze's weight and ring as the
  reasons the navy preferred iron. So a navy vessel's bronze guns, *Angel de la Guarda*'s and the *San
  Josef*'s, are taken as this series (JUDGEMENT on the reading; no Spanish naval bronze table was found).
- **The two agree within 4%** but at the 4 (−6%) and the 16 (−1%) (computed). Taken: **Salas' means**,
  castings that cover the game's years.

### 7.2 Her fits (JUDGEMENT where marked)

| Fit | Guns | Weight each |
|---|---|---|
| *Angel de la Guarda*'s own (1818; Pol-D §6.1) | 2 × 12 and 8 × 8, bronze | **3,600 and 2,600 libras** (1,659 and 1,198 kg; 32.7 and 23.6 cwt), the long pattern (JUDGEMENT: the series' standard; the short 12 and 8, 2,100 and 1,382 libras, recorded) |
| *San Josef*'s (1800; James's English words) | 2 long 24s, 2 long brass 18s, 4 × 12, 6 × 4, all brass | 24: **6,435**; 12: **3,600**; 4: **1,410 libras**; the **18: JUDGEMENT, about 4,860 libras** (2,240 kg, 44.1 cwt), at the 16's and 24's mean of 270 libras a pound of shot (a straight line between them gives 4,871) |
| A 6 if any fit wants one | | **JUDGEMENT, about 2,030 libras** (937 kg, 18.4 cwt), at the 4's and 8's mean of 339 libras a pound of shot |

Plainly: **no bronze 18 or 6 is in the Spanish series read.** James's "18-pounders" may be Spanish 16s
named in English (a 16-libra ball is 16.25 English pounds); or Spanish 18s outside the series, as the
owner's decision 9 has a gun filed as her navy named it. Package 81's checklist files each gun at the
nearest weight in Adye's tables with a weight more than a tenth off listed; the figures above are the
ones to list.

## 8. Against the design

Set out old beside new in `design-changes.md`. In short: her draught 3.3 → 3.42 m (R) with 0.33 m of drag;
her deck 1.4 → about 0.42 m (computed, the owner's question 2); her displacement 329 t checked (321 t, −2.5%,
unchanged); her fore's rake −8° → −7.1° (R); her masts' places and lengths and her yards from Forfait (R),
the fore lateen yard 19 → 22.95 m and the mizen's 9.5 → 11.69 m, their change 165 → 200 s and 83 → 102 s at
the lead's rate; the main pole 31.58 m (or 26.07 m, question 1); the brass guns' weights read (§7); the
jibs' stays answered "no source" with two ways (question 3); and the research note's Forfait sums and
fractions closed (§2.3).

## 9. What the sources cannot give

- **Her lines**: no plan of a polacre was found; the BVD's drawings not searched (down). A plan there would
  be S† or S at once (Pol-D §3.1). **Worth trying again** when the library is back: its search for
  *polacra*, *polacra-goleta*, *bergantín polacra*, and the Marqués de la Victoria's album.
- **Her heights of breadth by Chapman**: none in his text; Steel's are used.
- **Her main's rake**: Forfait's column 3 figure is illegible on this copy (another copy, Gallica's, was
  refused).
- **Her beak, sheer, stern, deck line and quarterdeck**: JUDGEMENT (§4.1); the owner's reading of the print
  is their only check.
- **A naval bronze 18 or 6**: not in any treatise read.
- **The jibs' stays**: no source (§6).
- **A trading polacre's crew, tons, or her own ports**: not sought in this step.

## 10. Method and files

Everything is in the session's scratch, `scratchpad/p90/polacre/step1/`; the images are in
`D:/Projects/FreeSail/reference-cache/polacre/` (`chapman-1781/`, `forfait-1788/`, `steel-1794-plates/`,
`commons-steel-1794/`, `ibanez-barela-1770/`, `ciscar-1830/`, `salas-1833/`, `bne-bdh0000185519/`), each
with its size and the first 16 hex digits of its sha256 in `step1/manifest.txt`. Text layers and search
results in `step1/dl_*/`, one folder per source. Scripts in `step1/scripts/`, run with `py -I`, paths as
arguments, none run from a download folder:

- `compute.py`: every computed figure of this note (Chapman's rules and Table No. 3, Steel's heights, the
  deck by the puntal, Forfait's masts, yards, places, rakes and the change times, the guns' weights);
- `crop.py` (crops for reading, into `step1/crops/`), `djvu_pages.py` and `djvu_find.py` (an Archive item's
  leaves by their words), `eu_list.py` and `eu_full.py` (Europeana's results), `dimu_desc.py` and
  `scan_dimu.sh` (the Chapman plates' records), `html_text.py` (a page's text).

Fetched with a generic user agent at a polite pace; no form was submitted but the archives' own search
boxes; the challenge pages (BNE) were left as found.
