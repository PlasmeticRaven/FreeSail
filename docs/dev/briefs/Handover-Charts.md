# The chart session: a hand-over (25 December 2026; for the lead to check)

For a fresh session that takes the chart over. The standing brief is `docs/dev/ChartSession.md`; the how-to `docs/dev/ChartBlocks.md`; the method for coast and heights
`docs/design/Method-Coastline-Heights.md`; what gates a merge `docs/gates/README.md`. This page says what those do not.

## 1. The owner's words on the chart, in force

Each word for word, with its day. Where two speak of one thing the later wins.

- **On soundings** (17 December): "I tend towards a fix for the too-deep soundings, but I would be wary of where it might cause the roads to be too shallow. I suppose, as long as it is correct to the period charts and consistent, then it shouldn't be a problem, as a road should only hold the draught that it really could."
- **On small vessels to come** (19 December): "for now, we build to the consistent chart and reason with the reported berthing practices."
- **On drowned ground** (17 December): "fixes may be made wherever judged necessary by you and the chart session."
- **On heights** (12 December): "I do prefer good detail along the coast generally, and especially near ports"; a judged figure "isn't necessarily part of the historical basis, and a modern, sourced figure can stand for it, as long as it reasonably would not have changed much, like the height of a fort."
- **On sources** (22 December): "We will strive for open-source or out of copyright sources for future ones, otherwise, we cite the source and keep it." Every such source is on one list, `docs/references/licences/shown-and-carried.md`. None comes to the owner as a question.
- **On rocks** (24 December, 21:29): "the rock should only represent it's own size if known, and tending towards a more conservative size if unsure." 23:18: not known, they are "sized by their implication for the pilotage or navigation in question ... (a shoal or bar is wider than a rock, in my mind, by assumption for safety)". 23:36: "legitimate and non-abridged dangers ... I'd prefer to avoid numerous abstractions to assist it"; "Many a ship has been lost in real life from poor navigation, and we needn't build a world where no ship is lost. We just do not want a ship to be lost to an unfair and excessive situation, rather, where they might be in real life." The whole of each stands in `docs/dev/CarriedForward-M7.md`, fault 330.
- **On modern breakwaters** (24 December): "we should certainly have them fixed, and we should look for the period sheets or a textual source for them ... to make the harbors accessible as the period sources would indicate."
- **On mends** (14 November): "build for generality rather than fixing the symptom."
- **On new work** (23 December): no new package until each is put to the owner; the Strait's heights are queued next, and wait for the lead's hour.
- **On what readings find** (25 December, through the lead): "every reading finds something, and everything found is taken up." Hence the milestone plan: a fault met beside the work that is the same on the trunk is a line to the lead, and is not built.
- **On checks** (25 December): "Whole run stands in": a green whole run of the lead's stage stands for a named hash's own check that is queued or cancelled. Never for one that ended red.
- **Seen and approved:** the heights at Falmouth, Bas, Dover, Cartagena and Oran, "very solid"; "Mount Agustin, for example". Lose nothing there.

## 2. Rules learnt, that nothing enforces

- Nothing goes in the repository that names a model or its maker (the commit's trailer apart); no "his" or "her" of the owner, the lead or a reader.
- A pin moves only by its mover, old beside new, passed by a reader who did not make it. A truth holds states, counts and bands, never a digest.
- No tree is sailed, tested or read while its tiles are being built; never two builds at once.
- A failing test's plant is tried in a copy, never in the repository.
- Test files run in FILE ORDER: a few share a world, and a sorted list of tests fails where the file passes.
- The lead names what is staged, merged and put to the owner. The builder of the engine's part (package 134) may be written to directly on work the two share, and the lead is told after what was settled.
- Branches of the chart's own: `claude/charts`, `claude/charts-harbours`, `claude/charts-st-malo`, `claude/charts-kit`; no other is pushed, and none by force.
- `docs/agents/consent/` and `docs/agents/ConsentBrief.md` are not touched; `docs/reviews/` is not read.

## 3. Traps met, each once dearly

1. **A pilot's low water is not the chart's.** Sheets and books count from low water of springs (or their own word for it); the tiles count from the lowest the tide can be, 0.2 to 2.8 m below. Always ask from what water a figure is given.
2. **The modern grid has modern works in it:** moles, docks, filled ground. A harbour that a ship cannot enter is usually that.
3. **Dangers were once moved to float on the grid's water,** so a rock may stand hundreds of metres from its place by its own source (fault 340). Look at its `fix`.
4. **A way in is not proved by the audit.** St Malo's track passed it and no ship could be made for her: name the outer road, make a ship, and sail one with a captain, at three states of the tide.
5. **Places taken every ten minutes do not say how near a ship passed a rock.** Watch each ten seconds.
6. **A save loaded without the game's own ship factory gives a bare ship.**
7. **The tide's slope inside a river is an area of its own** (`data/tides/streams.yaml`): the open sea's stream runs through hills if nobody says otherwise.
8. **A push cancels the branch's running check.** Documents alone start none.
9. **The Rumsey map server and OldMapsOnline ask a browser to prove itself: not worked round.** The Internet Archive holds most of the same sheets.
10. **Windows parts from Linux in a handful of long pinned days.** Their figures are read from a run there, never guessed.
11. **The shipped days pass ports and are not bound into them.** Sixteen new outer roads left fourteen days the same to the line, and changed what a captain does at every one of the sixteen (carried fault 374): a reader found it by sailing captains bound in. When a
    road, a name or a figure of a port moves, sail a captain bound for it, by day and by night, with the tide for and against.
12. **"Moved to the grid's water of half the pilot's depth"** in a mark's `fix` means the nearest wet cell, not the pilot's place: sixty anchorages stand in less water than their figure (`Report-Package147-ShoalRoads.md`).
13. **Leave nothing out in silence:** say with each hash which slow files were not run. A whole class of them begins at Falmouth.
14. **A features file changed without a build wants three things written, not one:** the region's index and the manifest's counts (`kit/f359/index.py ROOT write`), then the fingerprint (`kit/f359/hashof.py`). Without the index a mark answers to its name and is not found by place; days "the same to the line" were sailed so, and a local reader found it.
15. **A mark's `bottom:` is what the lead brings up for three miles about it,** if no other mark that states one is nearer, and the reckoning compares it with the chart's by the words: "sand" is not "loose sand". A mark states a ground only by its source's words, never by the port's file. `kit/f359/grounds.py ROOT OLD NEW` lists every
    ground that a step added, moved or changed, and what the lead would then say; `tests/test_reckoning.py` belongs in the list of any step that touches one. St Mary's "sand" was found by the cloud, after the hash was named.

## 4. How an old sheet becomes a harbour

Find its terms first, and write them down. Fit it by six or more points that have not moved (towers, forts, points), least squares, and keep what is left over at each: Tofiño's Cartagena fits to 17 to 56 m, Collins's Dartmouth to 60 to 173, and only the first
is good enough to give places as well as depths. Read the shore and every sounding by eye in the picture's own pixels, twice. Where the sheet is that good, use the `sounded` override (the harbour whole: shore, soundings, and the frame's low water). Where it is not, the land model gives the places
and the sheet the depths and their order. Then: depths old beside new along the way in and at each berth; every hull's swing at the lowest tide; ships sailed in and out; the coast and the view from the sea old beside new; what the sea is peopled with; an old save loaded.
The scripts for each are on `claude/charts-kit`, with a page.

## 5. The state of the work

**The order of the work changed on 26 December 2026, 09:54 UTC, by the owner's word through the lead: the standard cases come first.** Read `docs/dev/StandardCases.md` and rule 10 of `docs/gates/README.md` on the trunk before anything below. Cases 7 to 9 are the chart's ground: into port and ashore; a person ashore found again; a passage from port to port. What the readers find broken in those goes ahead of the rocks' reach and of everything listed here, and until the lead sends it nothing new is begun. The depth sweep is in the fifth stage, its own check (2759) green.

**Where that stands, 26 December, 12:55 UTC: BEGIN WITH `kit/std/README.md`.** Case 7 (the pilot taking her out) broke and is the chart session's: its cause is known, a mend is half made and NOT SOUND (`kit/patches/case7-pilot-out-NOT-SOUND.diff`), and it was held back from the play copy of that evening; the next step is Portsmouth. Case 9 (the cutter under her captain in Carrick Road) broke too: the cause is known, nothing is built, and the lead has given this session its two steps. Case 8 is package 151's.

*As it stood on 26 December 2026, 07:00 UTC; the trunk's code is 0335b5bf, the third combined stage with 352 in it, merged at 04:36, and only documents since. The fourth stage was cut at 05:56, before the depth sweep was named; the sweep is for the fifth. The next join is over whichever of them is merged last, and not before the lead says. `docs/dev/MilestonePlan.md` comes first: what is not under the open gate, or beside the gates in the order below, is a line to the lead and not work.*

**In gate 8b, all three done and merged:**

| step | hash | where | state |
|---|---|---|---|
| St Malo (184, 134) | ffb07a4a | merged, trunk f35ec208 | done |
| Dartmouth and Berry Head (266), St Malo's one place (363) | bb2d3129 | merged, trunk 687a3199 | done |
| the outer roads (369), thirteen marks | 52b30ddd | merged, trunk 7e5ae56e | done |

Ceuta's, Gibraltar's and Tarifa's marks go back with carried fault 374's guard, in the engine's builder's hash: agreed with it, by 2981e981's bytes, over 52b30ddd, with the index and the fingerprint written again. None of the three may state a ground, and 7-1121 then counts sixteen judged marks for thirteen.

**Beside the gates, in this order. Both of the first two wait for the engine's rule of the rocks' reach (330; bb1a8c82 when last seen, not yet named), and for nothing else:**

*Tried 25 December 13:20:* 26809f6c, 52b30ddd, bb1a8c82 and Mylor Point's stack join with one conflict, the fingerprint in `data/charts/manifest.yaml`, which is worked out again at every join.

1. **The pass over the dangers** (330, 130): sizes and heads. `kit/patches/pass-over-reach-and-mylor.patch`, two commits, over a join of Mylor Point's step, bb2d3129 and bb1a8c82. Sailed and tested whole on that join: 26 shipped days, five pinned, 2,821 tests. To do when the reach is named: put it over Mylor Point's stack
   and the named reach; move the pins of the merchant (two tests), the fake captain, the intent and the thick passage, old beside new; fill `@@PINS@@` in `docs/design/Report-Package147-Dangers.md`; say what Djidjelli, Le Havre and Santander each want; take Falmouth, Oporto, Plymouth and Port Mahon out of `tests/test_rock_reach.py`'s lists (done in
   the patch).
2. **Mylor Point** (288, 290) and Falmouth's course out (158). `kit/patches/mylor-over-8429d1c6.patch`, five commits; the older tip on `claude/charts` lacks its last pins and is not to be staged. It cannot go in before the reach: a test's shoal lies 78 m from the Black Rock's true place, inside the old rule's cable. All 229 slow tests that begin at Falmouth are in;
   the pins of the long passage and of the merchant in thick weather are in the patch. Owed: Windows' figures for the long passage and for the schooner on an intent, which the lead runs and sends; the report's last figures.
3. **Dartmouth's rocks** (366): the Checkstone, the Castle ledge and the Old Castle rock by Imray's marks, the Range's own mark, the way in drawn west of the ledge, Collins's three fathoms. Everything read so far: `kit/f359/366-notes.md`.
4. **The marks too near the shore** (352): **named, e4c975a3b on `claude/charts-harbours`,** its check green, both readers passed; merged to the trunk with the third combined stage (0335b5bf, 26 December). Thirteen marks moved; its report is `docs/design/Report-Package147-NearRoads.md` there. Aix was moved and put back (carried fault 418, with its sources in the report). Arrecife, Djidjelli and Ustica are left for their ground to be drawn, with 339 and 377. The tools are in `kit/f352/`: `find.py` and `circle.py` hold a place to the engine's own rule for a hull's whole circle, which is the measure to use, and not a ring of 100 or 150 metres; `swing.py` lets a ship go there in eight winds.
5. **The depth sweep** (the chart's share of 359): **named, a5a8b6eee on `claude/charts-harbours`,** its reader passed (VERDICT-23, on the tree of the fourth commit), its whole fast tier green on the merge with the trunk's code at 0335b5bf; it rides its stage's whole run (the fifth, the fourth being cut before it was named) for Windows and the slow tests. Three batches over e4c975a3b, each one commit, data and tests, and a fourth with what its readers found. `kit/patches/sweep-1.patch` to `sweep-4.patch`, in order, by `git am`; the report they build is `docs/design/Report-Package147-DepthSweepBuilt.md`. 26 marks moved and truth 7-1126; Morlaix, La Rochelle, Leghorn, Girgenti and San Fiorenzo moved and put back, for they lost a captain or more than the old marks did (418), the last two found by the reader. The reading of all 35 roads against their pilots is `docs/design/Report-Package147-DepthSweep.md` on `claude/charts-kit`; Bona, Cagliari, Augusta and Santa Cruz de Tenerife wait for their ground (415). *To build them again on another base or with another mark put back:* `kit/sweep3/rebuild.py ROOT 1|2|3 PORTS PUT BACK`, then the index, the fingerprint and the report. *The lessons:* set the Admiralty's survey of 1913 beside the old pilot for the depth: where the two agree against the grid, the ground is wrong and not the mark. And send captains to every mark that moves, old beside new (`kit/sweep3/cap.py`, `more.py`; all of them in `captains.txt`): a mark in better water may still cost a ship. Send the second twelve where the first six are level too, if any ship of them is lost: at Girgenti and San Fiorenzo a level six hid what the twelve showed. *To be asked again:* Leghorn at 43.5629 N 10.2610 E beside its old mark, 43.5650 N 10.2720 E, by the same eighteen captains, once the joining of a way in (436) and the anchoring (418) are mended: 18 of its 19 losses are two miles out or more, by the Malora, and do not judge the mark.

**Then, each by the lead's word:** the hollow islets (377, `kit/f359/hollow-notes.md`; with them Messina's Braccio, which is three islets in the chart and one tongue of land in truth, 436: a plan of about 1728 is leaf n70 of the book of ports named in section 6) with the harbours under modern works (339: Genoa, Civita Vecchia, Palermo, Palma, Barcelona, Oran); Cartagena (99), whose harbour is written and tested on an old base, `kit/patches/cartagena-without-tiles.diff` over 2d32b1c8, its truths to be numbered afresh and its tiles built; the
Road's mark at Falmouth (305) and the figure for a mark reached (344), **held: no `reached_nm` in any port's file until the lead says so**; the Strait's heights, a plan only.

**What the pace was, for the next measure to stand beside** (carried fault 450). The trunk's code 0335b5bf on this session's machine (four cores at 2.10 GHz, Linux, Python 3.11), each scene by itself with nothing else running, 26 December 2026, 08:18 to 08:36 UTC, the mean of ten rounds in ticks a second, by the truths' own measure: truth 51, 514; the day under systems, 506; the region loaded, 451; the convoy of six (7-159), 458. The least and the greatest round were 435 and 560. The same by count, in millions of instructions a tick over 300 ticks (`kit/pace/`): 16.11, 16.25, 16.77, 16.60. Before the third stage (e4c975a3) by count: 15.40, 15.54, 16.06, 16.55. Compare by the count and not by the clock: this machine's own speed drifts by more than a tenth.

**Before naming anything:** the trunk merged; `kit/f359/index.py ROOT check`; `kit/f359/hashof.py ROOT WORK`; lint and format; the guards that read the whole tree (`kit/guards.txt`, forty seconds); the step's own tests, plants and days; and the naming says what it touches, what is its own, and what was not run. A push that is not a naming carries
`[skip ci]`; the commit that is named never carries it, though the report above it may. Ask the lead for the next free truth's number (7-1126 is used).

**A queue of tests is started so that Ctrl-C is heard** (`kit/bg.py`): a shell's `&` leaves it ignored in all it starts, and `test_harbour.py`'s stopped door then fails every time (carried fault 429). **Known red and not ours:** the captains' gale trial under the reach, by one stored field.

## 6. Pictures and sheets, by where they are kept

None is in the repository. By item at the Internet Archive unless said:

- Tofiño's Cartagena, and the others of his atlas: see the patch's file and `shown-and-carried.md`.
- Michelot and Bremond, *Recueil de plusieurs plans des ports et rades de la Mer Méditerranée* (about 1727 to 1730), item A298163, University of Seville, public domain: page images n54 Genoa, n64 Civita Vecchia, n72 Palermo, n16 Palma, n22 Barcelona, n70 Messina, n60 Leghorn, n8 Cartagena.
- Oran: Roux's plate 48 (`dr_pl-48-oran-9742050`) and Bellin 1764 (`dr_plan-doran-et-ses-environs-6903291`), David Rumsey's images, whose terms are non-commercial: an open bay without moles, 12 to 15 brasses at Mers-el-Kebir.
- Barcelona, 1818: `dr_ensenada-de-barcelona-14322029`.
- Collins 1693: `bim_early-english-books-1641-1700_great-britains-coasting_collins-grenville_1693`; chart 15 Dartmouth (leaf 61 and 62), 18 Falmouth (leaf 68), Plymouth's.
