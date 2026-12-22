# The credits' last list

*The builder's report. Branch `claude/pkg-135-credits-last`, cut from the trunk at 7d4caf66. The list: carried fault 179 and nudge 314.*

## 2026-12-22: `ffd090cd` is ready for its reader, all but one step, which is held on a file

**The hash is `ffd090cd40a381106cfb5917b2042878fc7c6f16`:** one commit (a861a612), and the trunk at cdffbd7b merged last. Its push check is running as this is written; its outcome goes under a new heading below, and the hash is not named until it is green.

**Held: the tab still names no source when no game is in play.** That step needs `freesail/ui/harbour.py`, which the list doesn't give me. The question is at the end of this section.

### What is done

| On the list | Done |
|---|---|
| **1. The tide figures** | The notice and the tab no longer say "not yet decided". Both now say: "Its published terms restrict the reuse of its content and data, and no leave has been asked for these figures. They're to be replaced, wherever that can be done, by levels worked from openly licensed observations." (The notice has "They are".) The test requires this in both and refuses "not yet decided"; "no leave has been asked" stays and "open-data terms" is still refused. |
| **2. The two notes** | `shown-and-carried.md` and `data/charts/heights/LICENCE.md` now claim a licence only for the sources the manifest names. Both say that not every source is there yet, and name Puertos del Estado's figures. |
| **3. "Not yet built"** | Gone from both notes, the manifest's head and `tools/build_charts.py`, which writes that head. It was in a third licence note too, `copernicus-dem-glo-30.md`, now mended. `tests/test_heights.py` pins the true words, with the old ones beside them. |
| **3. Shom's date** | Given, from Shom's own catalogue record (below). |
| **3. Sources that could be dropped** | `tests/test_credits.py` is new: four fast tests, 1.3 seconds together, with no browser, so every push runs them. They read the manifest and ask for every source in use, in the block and in the words a chart gives the tab, with its licence among the files that ship. |
| **4. The game's own** | The tab adds: "That licence is for the game itself: the chart's data, and the libraries a download carries, are the work of others and keep their own terms." |

**The two that could be dropped were TICON and Shom's RAM.** With both taken out of the attribution on the trunk, all 17 of the tests about sources and licences passed. The new tests catch it by name. I also put each old fault back in turn ("not yet decided", "not yet built", the claim that every source is in the manifest, the game's own without its new sentence), and each was caught.

The manifest was written by the build tool's own writer, and only its head, Shom's entry and the attribution changed. `build_hash` is untouched, as no chart was built.

### Where each source's terms are kept (rule 7)

All are in `docs/references/licences/`.

| Source the tab names | Its terms | What they ask, and whether the use meets it |
|---|---|---|
| GEBCO 2025 | `gebco-terms-of-use.md` | Credit, and not for navigation. Met. |
| EMODnet DTM 2024 | `cc-by-4.0.txt` | Credit, the licence and its link, the change said. Met. |
| Copernicus DEM GLO-30 | `copernicus-dem-glo-30.md` | The notice and the liability sentence. Met. |
| TICON | `cc-by-4.0.txt` | As EMODnet. Met. |
| Shom's RAM | `licence-ouverte-2.0.md` | The source and the date of its last update. Met now; the date was missing. |
| The period charts and pilots | `period-works.md` | Nothing; out of copyright by age. |
| Puertos del Estado (REDMAR) | `puertos-del-estado.md`, **new**: a dated note of what binds, with short quotations | **Not met.** Its legal notice asks prior written authorisation for reuse, and its data questions bar passing data to third parties. No leave has been asked. |

I read Shom's and Puertos del Estado's pages for this list on 2026-12-22. The others' terms are as they were kept before; I did not read their pages again.

**Shom's date is 6 June 2024.** It is the revision date of the record `MAREE_COURANTS_RAM` in Shom's catalogue (services.data.shom.fr), and data.gouv.fr gives the same. Shom calls the product the 2025 edition, and its description, dated July 2025, says that edition brought minor changes and a DOI. So the credit gives the edition and the date, and says the date is the record's. That record also asks for a form of citation with the DOI, which the credit lacked and now has word for word. The source's old link answered 404; it is now the DOI.

### Where this meets the chart session (`claude/charts` at bf9639c0)

We are in the same files. A trial merge conflicts in two, `data/charts/manifest.yaml` and `tools/build_charts.py`, in these places:

- **Shom's attribution and link:** keep this branch's, which is the form Shom asks for. Keep the chart session's `held` line, which doesn't conflict.
- **The manifest's head:** keep this branch's "shown in the credits tab", with the chart session's "the marks' ground".
- **The attribution block:** written again by the tool once those two are settled.

`docs/references/Charts.md`, line 8, still says "not yet built". No item names it and the chart session is in that file, so I left it: the words should be "and shown in the credits tab of the game's harbour".

The chart session's branch doesn't enter Puertos del Estado in the manifest, so the hand-written paragraph stays needed for it.

### Tests

- **Both tiers, on a861a612, with Chromium here: 294 passed, none skipped or failed.** The files: `test_credits`, `test_page_credits`, `test_downloads`, `test_heights`, `test_chart`, `test_harbour`, `test_page_keys` and `test_ship_gl`. The trunk's merge after it brought only documents; `test_credits` passed again on ffd090cd.
- Lint and format are clean over the whole tree.

**One test fails now and then, and the cause is in the test.** In an earlier run, `tests/test_harbour.py::test_in_the_browser_the_stations_are_one_table_and_a_planned_door_is_offered` failed once: the Raven's row still said "the game's own". The test sends two posts, waits for the first one's row, then reads the second's at once. If the page reads the state between the two posts, the second row is a reading behind. With a pause put between the posts, the trunk's own copy failed once in two runs. It is of a family with carried faults 171 and 189. I left it, as the file isn't in the list; the mend is to wait for the Raven's row as well.

### The question: may I have `freesail/ui/harbour.py`, for the sources with no game in play?

**What it needs.** The page has no words to show without a chart in play, and no answer it already reads carries them. The harbour's catalogue already reads the manifest for its list of regions, so it would send the attribution as one more field. `client/harbour.js` would then say "No game is in play. The scenario maker draws its coasts from these sources:" and name them. A game with no chart would do the same, which changes the words of nudge 241's A1 ("names no chart's sources").

**It is built and tried, and is not on this branch.** I had written it into a local commit before I noticed the file wasn't mine to edit. I took it out before anything was pushed. With it in, the tab's tests passed, and the only failure in that run was the stations test above.

**If yes,** it is a second hash of about 60 lines in five files. **If no, or not before the cut,** `ffd090cd` stands without it, and the tab goes on asking the player to begin a game to see the sources.

## 2026-12-22, later: `c5a5875c` is the one hash, with the no-game step in it; its checks are running

**The hash is `c5a5875c6d71ae22d668df429a4cebba2623207f`, and it replaces `ffd090cd`.** The trunk at a99d0b48 is merged last. It isn't named yet: the fast tier on Linux and Windows (run 50965648232) and the downloads (run 50965595959) are queued on it. Their outcome goes under a new heading below.

What follows is what has changed since the section above. Where the two differ, this one holds.

### The step that was held is in

- **With no game in play** the tab says "No game is in play. The scenario maker draws its coasts from these sources:" and names them.
- **With a game that has no chart** it says "This game has no chart, so it shows no chart's data." and then the same. This changes nudge 241's A1, which had it name no sources.
- The words come from the harbour's catalogue, which already read the manifest for its list of regions. Nothing more is fetched. If the tab is opened before the catalogue is in, it waits for it.
- `tests/test_credits.py` holds this case too, and the file still takes about 3 seconds.
- Package 148's change to `freesail/ui/harbour.py` was already under this branch, and the two don't meet.

### The other sources' pages, read again, and one credit that was wrong

I read each source's own page on 2026-12-22 and compared the text we keep with it, sentence by sentence.

| Source | Its own page, read 2026-12-22 | What it showed |
|---|---|---|
| GEBCO 2025 | gebco.net: the terms of use, and the 2025 grid's page | Every term we keep stands there still. Our credit has the form it asks. |
| EMODnet DTM 2024 | the record at emodnet.ec.europa.eu, and its copy at sextant.ifremer.fr | Creative Commons Attribution 4.0, and "DO NOT USE FOR NAVIGATION". Our credit has the author, year, title and DOI of its "Citation proposal". |
| CC BY 4.0 (EMODnet and TICON) | creativecommons.org, the legal code | The text we keep is the same. |
| Copernicus DEM GLO-30 | dataspace.copernicus.eu: the licence document (dated 21/02/2025) and the collection's page | The notice for changed data and the liability sentence are in our credit word for word. |
| TICON | doi.pangaea.de, the data set's page | CC BY 4.0. **Our credit was wrong; mended below.** |
| Shom's RAM | Shom's product page, its catalogue record, and its description of July 2025 | As in the section above. |
| Licence Ouverte 2.0 (Shom) | Etalab's own repository on GitHub, and the French state's page on the licence, now at ia.numerique.gouv.fr | The text we keep is the same as the repository's. Etalab's old address didn't answer from this machine, nor did the PDF the new page links. |
| Puertos del Estado | puertos.es: the legal notice and the oceanography questions | As in the section above: not met, no leave asked. |
| The period charts and pilots | none to read | `period-works.md` rests on the works' age. |

**TICON's credit gave the wrong title and year.** PANGAEA's page says "Always quote citation above when using data!". Ours named the data set by the title and year of the paper that came later (2019), where the data set's own are 2018 and a slightly different title. The credit now has PANGAEA's citation word for word, which names the paper too. It was the same fault as Shom's: a credit not in the form its source sets. So the fast test now holds all four sources that set their own words (GEBCO, Copernicus, TICON and Shom) to those words.

### Item 2, one more place

The description of truth 7-801, in `tests/test_downloads.py`, made the same claim as the two notes: that the licences folder has the text for every source of the chart and the tides. It now says what is so. The test also requires the new Puertos del Estado note to be in the downloads.

### The stations test is mended

It read the Raven's row after waiting only for the master's. It did this twice: when the two seats are asked, and again when they are released. It now waits for both rows each time. **Nothing it protects is given up:** every assertion stands as it was, and the Raven's row is held to the same words.

| With a pause put between the two | The old test | The mended test |
|---|---|---|
| when they are asked | failed 3 of 3 | passed 3 of 3 |
| when they are released | failed 3 of 3 | passed 3 of 3 |

No other browser test posts twice in this way.

### For the chart session

The list in the section above stands, with two additions:

- **TICON's credit** in `tools/build_charts.py` and the manifest: keep this branch's. The chart session hasn't changed that entry, so it should merge by itself; the attribution block is written again by the tool in any case.
- **`docs/references/Charts.md`, line 8** is the chart session's to mend.

### Tests, on c5a5875c

- **Both tiers, with Chromium here: 297 passed, none skipped or failed.** The same eight files as before. Lint and format are clean over the whole tree.
- **The downloads' workflow** runs only when a push changes certain files, and `tests/test_downloads.py` is one of them. I did not start it by hand, because started that way it publishes a pre-release.

## 2026-12-22, last: `c5a5875c` is named; every check on it is green

**The hash is `c5a5875c6d71ae22d668df429a4cebba2623207f`, on `claude/pkg-135-credits-last`.** Nothing but this report has changed on the branch since.

**The fast tier, both systems (run 50965648232), every job read:**

| Job | Passed | Skipped | Failed |
|---|---|---|---|
| Linux, shard 0 (with lint and format, clean) | 3,351 | 17 | 0 |
| Linux, shard 1 | 4,404 | 13 | 0 |
| Linux, shard 2 | 3,338 | 8 | 0 |
| Windows, shard 0 | 3,350 | 18 | 0 |
| Windows, shard 1 | 4,402 | 15 | 0 |
| Windows, shard 2 | 3,338 | 8 | 0 |

Shard 0 has one expected failure on each system, in no file of this list. The skips are of three kinds:

- **No browser in the cloud:** 30 on each system, in `test_harbour`, `test_page_keys` and `test_ship_gl`. All three files ran here with Chromium on this same hash, both tiers, and nothing was skipped.
- **An old commit the cloud's checkout lacks:** 8 on each system, in the hull tests, which this list doesn't touch.
- **"The trial's launcher is bash":** 3 on Windows alone, in `test_downloads`. They passed on Linux.

**The downloads (run 50965595959), every job read:**

| Job | Outcome |
|---|---|
| Build | Both zips built twice, the same bytes each time |
| Smoke test, Windows | 26 of 26, and 8 of 8 without isolation |
| Smoke test, a Mac with Intel | 29 of 29, and 9 of 9 |
| Smoke test, a Mac with Apple silicon | 29 of 29, and 9 of 9 |
| Publish the pre-release | Skipped, as it should be: a push publishes nothing |

**The trunk** is 11 commits past the one merged here (now at 050074fe). They are documents only, and a trial merge has no conflict, so I didn't push again.

**Two things for the lead:**

- **The readers.** This hash holds a mended test, the stations one. Gate rule 2 gives a mended test two readers, and the word to me was one. That is the lead's to settle.
- **The saves' rules stamp moves with this merge,** because `freesail/ui/harbour.py` and `data/charts/manifest.yaml` are among the files it is taken from. In the manifest only the sources' credits, Shom's link and a comment change, and no figure does.
