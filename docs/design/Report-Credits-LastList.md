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

## 2026-12-22, the follow-up (nudge 324): the clause for the lead to see, and one source I have stopped on

**Two answers are wanted before the hash is whole:** the clause just below, and Météo-France's figures after it. Nothing of either is built. The other three things asked, and fault 200's credit, are being built meanwhile on a new branch from the trunk at e4076dc9, `claude/pkg-135-credits-follow`. That branch is pushed once, when it is whole.

### The clause

**It stands now:** "The period features and patches are transcribed from the charts and pilots named in data/charts/features and data/charts/overrides, out of copyright by their age; their scans are not distributed here."

**I propose:** "The features and harbour patches are set down by hand, most of them from the period charts and pilots named in data/charts/features and data/charts/overrides, which are out of copyright by their age; their scans are not distributed here. Some, most of them lights, rest wholly or partly on present-day pages: Wikipedia's, Trinity House's, the Lighthouse Directory's and the Maritime Archaeology Trust's."

**Why it is true of them all.** I read the source of each of the 1,963 features:

| | Features |
|---|---|
| Name a period chart, pilot or survey | 1,906 |
| Name none | 57 |
| Name one or more of the four present-day pages | 147, of which 90 are lights |

| Page | Features that name it | Of those, with no period work |
|---|---|---|
| Wikipedia ("the encyclopaedia" in the files) | 121 | 44 |
| Trinity House | 17 | 6 |
| The Lighthouse Directory | 9 | 6 |
| The Maritime Archaeology Trust | 3 | 0 |

- **Fault 199 is wider than it was written.** It has some 27 features with no period work, and I count 57: the 56 in the table and Padstow, which rests on the modern chart alone. It also doesn't name Trinity House or the Lighthouse Directory. The chart session will want both.
- **"Period" comes off the front** because the features include lights as late as 1946, kept so that 1805 doesn't show them.
- **The terms of the four pages have not been read or kept,** and the clause doesn't say they have. If the lead would sooner say so on the tab, as it does for Puertos del Estado, one more sentence does it: "Their terms have not yet been gone through."

`docs/references/licences/period-works.md` quotes the old sentence and says the same of every feature, so it changes with the clause.

### Fault 200: the credit is one paragraph, so it goes in this hash

The source is four data sets on PANGAEA (906063 to 906066), whose pages I read on 2026-12-22. Each is under CC BY 4.0 and says "Always quote citation above when using data!". The credit will have PANGAEA's citation, the licence with its link, and what was changed: the indices averaged by month, over 1750 to 1854 for west and east winds and 1795 to 1815 for south and north. It goes on the tab, in the download's notice, and in the licences' table.

### Stopped, by rule 7: Météo-France's figures for Ushant

**The same table holds 24 figures copied from a Météo-France sheet, and the sheet forbids it.** They are the days in each month with a gust of 31 and of 54 knots at Ushant (`ushant_gust31_days` and `ushant_gust54_days` in `data/weather/climatology.yaml`). They are credited nowhere a player sees.

**Its terms contradict each other:**

- **The sheet's own foot,** on both of its pages: "La vente, redistribution ou rediffusion des informations reçues en l'état ou sous forme de produits dérivés est strictement interdite sans l'accord de METEO-FRANCE". That bars sale, or passing the figures on in any form, without its leave.
- **Météo-France's own record on the state's open data site** (data.gouv.fr, "Fiches climatologiques") gives the same sheets under the Licence Ouverte 2.0, which allows reuse if the source and its date are named. The copy published there still has the old foot.

The figures decide nothing in play. They are a yardstick for `tools/climatology_check.py`, truth 53 and one line of `tests/test_weather.py`.

**The choice, which rule 7 makes the owner's to hear:**

1. **Credit them under the Licence Ouverte (what I would do).** The publisher itself put the sheets out under that licence. It is one sentence beside the wind's credit, and says "statistics of 1991 to 2020, the edition of 6 June 2025". I read that edition today, and all 24 figures match it.
2. **Take them out,** and measure the gales against something else. That gives up part of truth 53 unless a replacement is found, so it is not for this hash.

Until I hear, the hash leaves them as they are and uncredited, and the licences' note says so.

### Found on the way, and not mended here

**Four of the Channel's wind shares are wrong, by a slip in the averaging.** PANGAEA marks a month without data as -99.9, and the study averaged that mark in as if it were a figure (June 1809 in three of the sets, July 1809 in the fourth). I worked all 48 again from the published files, and the other 44 are right.

| Share of days | Held | Should be |
|---|---|---|
| June, west | 33 | 34 |
| June, east | 15 | 16 |
| June, south | 16 | 22 |
| July, north | 15 | 21 |

They are in the same yardstick, so nothing in play moves. Truth 53 holds the west and east shares within five points; it should still pass, but I have not run it with the new figures. The study's own table (`docs/design/WeatherSystems.md`, section 1.1) has the same slip. It is the lead's to place.

## 2026-12-22, the follow-up: `782c1999` is the one hash; its checks are running

**The hash is `782c199955d5465b695806a7e6796ba07794dcb0`, on `claude/pkg-135-credits-follow`.** The trunk at ac12b47f is merged last. It isn't named yet: the fast tier on Linux and Windows (run 50991232656) and the downloads (run 50991119030) are queued on it. Their outcome goes under a new heading below. From here on the report is on this branch.

### What was asked, and what is there now

| Asked | Done |
|---|---|
| 1. "Built from open sources" | Gone. The block opens "The chart's data are not for navigation." The same words are out of the tool's and the test's own descriptions. |
| 2. The line over the sources | "The game's charts are built from these sources:", the reader's words. |
| 3. TICON's licence words | Held by its test, with the change it declares. The change Shom's credit declares was held by nothing either, and now is. |
| 4. The clause | In as passed, with "Their terms have not yet been gone through." `period-works.md` changes with it. |
| Fault 200 | The wind indices are credited on the tab under "The weather's source", in the download's notice and in the licences' table, with PANGAEA's citation, the licence and the change. |
| Fault 202, Météo-France | The figures are as they were. `shown-and-carried.md` says they are uncredited, and quotes both of the terms that contradict each other. |
| Fault 201, the four wind shares | Left alone. |

**Because of the clause, five more places needed a few words.** The tab, the notice, `shown-and-carried.md` and `data/charts/heights/LICENCE.md` each said in some form that every source in the manifest has its licence named there. Each now says that the present-day pages have none. The manifest's name for the period works said "the features and overrides are transcribed from"; it now says "most of the features and overrides are taken from", and `Charts.md` line 28 with it, since a test holds the two together.

### Two corrections to what I wrote above

- **Trinity House's pages stand behind 21 features, not 17,** and the four pages together behind 150, not 147. I had missed four that name Trinity House without a page's title. The clause is still true, and the 57 with no period work and the 90 lights are unchanged. Fault 199 should have the new figures.
- **Météo-France's wind figures are of 1995 to 2020,** not 1991 to 2020: the sheet says so of its winds. If the owner has them credited, the credit should say that.

### The tests

**One assertion is changed, and none is mended.** `tests/test_page_credits.py` expected the old line over the sources and now expects the new one, at the same strength. Everything else is added:

- **The licences' words** of TICON and Shom, in the test of each source's own credit.
- **Any data file outside the chart's folder** that names a licence asking for a credit must have it on the tab. This is the general cause of fault 200: nothing looked beyond the chart's manifest. It works file by file, so a second such source in a file already listed would not be seen.
- **The clause** must name each of the four pages that a feature or a patch cites, and none they no longer cite. A fifth body's page would have to be added by hand.

I planted 14 faults and each was caught.

**My own independent reader** read the change before it was pushed, without this report: no must, four shoulds and five nits. All are mended but these:

- **The clause doesn't mention the modern chart,** though the features' places are the modern chart's, and one feature (Padstow) rests on it alone. The clause is the lead's passed words, so I left it. `period-works.md` now says it. It could join fault 199.
- **The two limits** named in the list above.

It read d7348089. The mends to its findings came after, and it has not read those.

**Run here, both tiers, with Chromium: 285 passed, none skipped or failed.** The files: `test_credits`, `test_page_credits`, `test_downloads`, `test_heights`, `test_chart`, `test_tide`, `test_harbour` and `test_page_keys`. That was on 0d0385f1; the trunk's merge after it changed one document, and `test_credits` passed again on the hash. Lint and format are clean.

### For the chart session: the lines touched

| File | Lines, as they now stand | What to keep |
|---|---|---|
| `tools/build_charts.py` | 1, 209, 255, 259 to 264, 323 | This branch's |
| `data/charts/manifest.yaml` | 17043, 17047 to 17051, and the attribution block from 17059 | The name and the clause from this branch; the block is written again by the tool |
| `docs/references/Charts.md` | 28, its first cell | This branch's name, with whatever the chart session adds |
| `docs/references/licences/period-works.md` | 4 to 5, and from 21 to the end | Both: this branch's clause first, then the tides' sentence |

A trial merge with `claude/charts` at its present head conflicts in these four files. In the first two, some of the conflicts are the older ones from c5a5875c. `Charts.md` line 8 is still the chart session's to mend.

## 2026-12-22, the follow-up: Météo-France is in, on `8a90d69d`; one question for the lead before it is named

**New since 782c1999:** Météo-France's figures are credited, with the contradiction said; the test of data files outside the chart's folder looks source by source; two counts are corrected. **The sentence about "the modern chart" is not in,** because it isn't true of every features file's head. The words that would be true are below.

The branch is at `8a90d69dfb3e3dedbfee138635961e07a0db2424`, with the trunk at 2965f7e7 merged last. Its push started the Linux check (run 50996957253) and the downloads (run 50996957131). I have not dispatched Windows: the hash changes if the lead passes new words, and I'll dispatch once on the one to be named.

### For the lead: the sentence on the modern chart

**The sentence as passed doesn't hold for these files:**

| File | What its head says |
|---|---|
| `biscay-north.yaml`, `portugal.yaml` | First placed "from the encyclopaedia's coordinates or the modern chart as each entry says" |
| `strait.yaml` | From "the modern chart, the encyclopaedia's coordinates or Tofiño's bearings and distances" |
| `biscay-south.yaml` | "the positions are the modern chart's", whether or not the period work gives one |
| `catalan-coast.yaml`, `sardinian-sea.yaml`, `sicily.yaml`, `tunis-coast.yaml` | They call it "the modern map" |
| `salvages.yaml` | "first placed FROM MEMORY", with no chart named for the positions |
| `tyrrhenian.yaml` | It doesn't say where the positions were first placed from, only that they were checked |

Many heads also take their heights from the modern chart, which the sentence leaves out.

**Words that are true of all twenty-four:**

> Many of the features' positions and heights were first set from present-day knowledge of the coast, which the files call the modern chart or map; other positions are from Wikipedia's coordinates or from the period works' own bearings, distances and tables. The positions were checked against this chart's own coast and soundings; no modern chart is distributed here.

**I'd put them at the clause's end,** after "Their terms have not yet been gone through." Before it, "Their terms" would no longer point to the four pages.

**The question: shall these words go in, at the end?** If so, I add them to the tool, the manifest and `period-works.md`, with a test, then push and dispatch both systems. If the lead would rather name the hash without them, I dispatch on `8a90d69d` as it stands.

### The modern chart alone: two features

They are Padstow (`channel-west.yaml`) and the light on the plateau du Four (`le-four-light`, `biscay-north.yaml`). Both are for carried fault 199.

**This corrects my count once more.** I had Le Four under Wikipedia, but its entry says that page was never reached. So Wikipedia stands behind 120 features, not 121, and the four pages together behind 149, not 150. Trinity House's 21 and the 57 with no period work are unchanged. I looked for other entries that name a page they didn't read, and found none.

### Météo-France

- **The figures** are unchanged.
- **The credit** is on the tab, under "The weather's sources", and in the download's notice. It names Météo-France, the Ouessant-Stiff sheet, station 29155005, the winds of 1995 to 2020 and the Licence Ouverte 2.0.
- **Both dates are named, as they differ.** 6 June 2025 is the date of the edition the figures are from. 6 December 2026 is the last update of the record on data.gouv.fr, read again today.
- **The contradiction** is said in both places: the sheet's foot forbids passing the figures on in any form without Météo-France's leave, and Météo-France's record gives the same sheets under the open licence.
- **Both texts** are in `docs/references/licences/meteo-france-fiches.md`, each with its page and the day read. The note goes with the download.
- **`shown-and-carried.md`** has a table row in place of "Not credited yet". Its sentence on what the credits tab names is still true.

**Rule 7:** the open licence asks for the source and the date of its last update, and the use meets that. The sheet's foot asks for leave. None is recorded, and the use doesn't meet it. The figures stay by the owner's word.

### Tests

- **The one changed assertion** is in `test_a_harbour_whose_world_has_no_chart_says_so_and_asks_for_none` (`tests/test_page_credits.py`). It expected "The scenario maker draws its coasts from these sources:" and now expects "The game's charts are built from these sources:".
- **New tests** hold the credit, its licence, its two dates and the contradiction, on the tab and in the notice, and both texts in the note.
- **The file-by-file limit is mended.** Each licence that asks for a credit, wherever a data file names one, must have a known source named close before it.
- **One limit is left:** a source named in a data file with no licence beside it is still not seen. Météo-France was such a case until this change wrote its licence there, so this test would not have found fault 202 by itself.
- **Twelve more plants,** each caught: 26 in all for the follow-up.
- **Run here on 41c27e73, both tiers, with Chromium: 322 passed, none skipped or failed.** The eight files of before, and `test_weather`. Since then only `period-works.md` and the trunk's documents have changed; `test_credits` passed again on 8a90d69d.

### For the reader: what my own reader hasn't read

My reader read d7348089. These came after it:

1. The name of the period works' entry, in `tools/build_charts.py`, the manifest and `Charts.md`.
2. The words that the present-day pages have no licence noted: on the tab, in the notice, in `shown-and-carried.md` and in `data/charts/heights/LICENCE.md`.
3. The counts in `period-works.md`.
4. In `tests/test_credits.py`: comments and tags on the page don't count as shown; "open sources" may not come back; the harbour patches are read as well as the features.
5. In `tests/test_page_credits.py`: the weather's credits are looked for in the browser.
6. Everything about Météo-France, and the search source by source.

**The four files that conflict with the chart session's branch** are unchanged: `data/charts/manifest.yaml`, `tools/build_charts.py`, `docs/references/Charts.md` and `docs/references/licences/period-works.md`. The lines listed above still stand.

## 2026-12-22, the follow-up: `64c39b6d` is the hash for the lead's reader; its checks are running

**The hash is `64c39b6d2151ae9fc581779d427575358302a743`, on `claude/pkg-135-credits-follow`.** The trunk at 6df107c3 is merged last; what the trunk has had since is documents only. My own independent reader read d7348089, an earlier hash, and has not read this one.

### For the lead's reader

**1. Rule 7's table: `docs/references/licences/shown-and-carried.md`.** Two rows are new:

| Row | What the terms ask | Does the use meet it? |
|---|---|---|
| Monthly wind directional indices, Mellado-Cano and others, 2019 (CC BY 4.0, `cc-by-4.0.txt`) | The citation, the licence and the change | Yes, on the tab and in the notice |
| Météo-France's climate sheet for Ouessant-Stiff (`meteo-france-fiches.md`) | The open licence: the source and the date of its last update. The sheet's foot: Météo-France's leave | The licence, yes. The foot, no: no leave is recorded, and the figures stay by the owner's word |

**2. The one changed assertion** is in `test_a_harbour_whose_world_has_no_chart_says_so_and_asks_for_none` (`tests/test_page_credits.py`). It expected "The scenario maker draws its coasts from these sources:" and now expects "The game's charts are built from these sources:". Every other change to the tests adds to them.

**3. The mends after d7348089:**
- The name of the period works' entry, in `tools/build_charts.py`, the manifest and `Charts.md`.
- The words that the present-day pages have no licence noted: on the tab, in the notice, in `shown-and-carried.md` and in `data/charts/heights/LICENCE.md`.
- The counts in `period-works.md`: 149 features on the four pages, 120 of them on Wikipedia's, and two on the modern chart alone.
- `tests/test_credits.py`: what is in a comment on the page doesn't count as shown, "open sources" may not come back, the harbour patches are read as well as the features, and each licence in a data file is looked for source by source.
- `tests/test_page_credits.py`: the weather's credits are looked for in the browser.
- Everything about Météo-France, and the new sentence below.

**4. Météo-France's two texts,** both kept in `docs/references/licences/meteo-france-fiches.md` and read on 2026-12-22:
- The sheet's foot: https://donneespubliques.meteofrance.fr/FichesClim/FICHECLIM_29155005.pdf
- The record's licence: https://www.data.gouv.fr/datasets/fiches-climatologiques

**5. The new sentence and the twenty-four heads.** The passed words are at the clause's end, word for word, in `tools/build_charts.py`, `data/charts/manifest.yaml` and `period-works.md`. `test_the_tab_says_where_the_features_positions_are_from_as_every_files_head_does` reads every head in `data/charts/features/`:
- All twenty-four say their positions were checked against the chart.
- Twenty-three say where the positions were first placed from, and each names something the sentence names. `salvages.yaml` says only "FROM MEMORY".
- `tyrrhenian.yaml` alone doesn't say. The test names it as the one exception, so another such head would fail.

The test doesn't check that many heights are the modern chart's. I read that in the heads and the entries.

### The limit left in the test, for the list after the gate

A source named in a data file with no licence beside it is still not seen. Météo-France stood like that until this change, so the test would not have found fault 202 by itself. I have not built anything for it.

### The checks

| Check | Where it stands |
|---|---|
| Fast tier, Linux and Windows, on 64c39b6d | Run 50998959085, queued |
| Downloads | Run 50996957131, queued, **on 8a90d69d and not on this hash** |
| Nine test files here on 64c39b6d, both tiers, with Chromium | 323 passed, none skipped or failed |
| Planted faults | Six more, each caught: 32 in all for the follow-up |

**Why the downloads are on the hash before.** That workflow starts only on a push that changes the downloads' own files, and the last push changed none. Starting it by hand would publish a pre-release, so I haven't. The list of files a download ships is the same at both hashes, and of those files only `data/charts/manifest.yaml` and `docs/references/licences/period-works.md` differ, in their words. `test_downloads` passed here on 64c39b6d, both tiers. If the lead wants the run on this very hash, it needs a word on how.

### For the chart session: the lines as they now stand

| File | Lines |
|---|---|
| `tools/build_charts.py` | 1, 209, 255, 259 to 269, 328 |
| `data/charts/manifest.yaml` | 17043, 17047 to 17055, and the attribution block from 17063 |
| `docs/references/Charts.md` | 28 |
| `docs/references/licences/period-works.md` | 4 to 5, and from 21 to the end |

These replace the lines listed earlier. The same four files conflict, and the wording to keep is as said there. The new test holds on the heads of `claude/charts` at its present head as well, and it allows a tides sentence after these words.

## 2026-12-22, after nudge 350: `6ae34cd8` is the hash, with the client's no-network test mended; its checks are running

**The hash is `6ae34cd8463122f52146fe11df682642f700de14`, on `claude/pkg-135-credits-follow`,** on top of 64c39b6d, with the trunk at dad1b8ce merged last. Its check on both systems is run 51019765059 (checks 2325), dispatched with Windows, and it is still running as I write. **I don't name the hash for merging until that is green;** its outcome goes under a new heading below. The trunk has moved by three commits since, all documents.

**What went wrong was mine.** I chose the tests to run by the files I had changed, and `tests/test_server.py` is one of two test files that read the client's folder whole without naming the file. The other is `tests/test_map_view.py`, which reads only its scripts. Both are in this hash's run.

**Nothing the game shows or loads has changed since 64c39b6d.** The citations stand as their sources give them, as plain words. What changed is two test files and two notes on licences.

**This hash also has what was left of the credits' reading (nudge 339),** as the ships session offered. It split cleanly, and the demonstrations' follow-up is now the demonstrations' alone, so it needn't wait for this one.

### One question for the lead: shall the clause gain these words?

They aren't in. The clause's last sentence now reads "The positions were checked against this chart's own coast and soundings; no modern chart is distributed here." I'd put in its place:

> The positions were checked against this chart's own coast and soundings, but for a few whose entries say they were not; a place that missed its land or its water was moved, nearly always by one stated rule, as its entry says. Some heights are judged from this chart's own land. No modern chart is distributed here.

What bears it out, by the features files:
- **Moved:** 451 of the 1,963 entries say so. The rule is at the head of `channel-west.yaml`, and the others follow it. The Gulf of Lion's and the Ligurian Sea's heads say a few were moved farther by the builder's own reading, so "nearly always".
- **Heights from the chart's own land:** the heads of `biscay-north`, `biscay-south`, `strait` and `portugal` say it.
- **Not checked:** three entries. They are `pont-des-chats` (`channel-west`), and `sharks-mouth-bay` and `agincourt-sound` (`ligurian-sea`); of the last two it is the sounding that was not checked.

If you pass them, they can go in with the demonstrations' follow-up. This hash needn't wait for them.

### The mended test, old beside new

`tests/test_server.py::test_client_has_no_network_dependencies`:

| | Old | New |
|---|---|---|
| **Files read** | Those at the top of `client/` | Those in its subfolders too |
| **Scripts, styles, the shelves' list** | No `http://` or `https://` anywhere, but for the drawings' namespace | The same, and no `ws://`, `wss://`, `ftp://` or `//host.name` either, in small letters or capitals |
| **A page's attributes, links, scripts, styles and comments** | The same rule | The same, wider rule |
| **A page's plain words** | The same rule | Allowed in the paragraphs of the credits tab, and nowhere else |
| **"cdn"** | Forbidden | Forbidden |

**How it works:** it counts every address in a page, then takes away those it finds as plain words in the credits. Whatever is left over fails. An address it can't place therefore fails too, and one that a credit gives and a script also uses is caught.

**It doesn't look for each kind of loading by name.** Every kind on your list needs its address in an attribute, a style or a script, and there the address itself is forbidden. So a kind that nobody has listed is covered as well.

**The faults it catches.** `test_each_way_of_loading_from_the_web_is_seen_and_a_credit_s_plain_words_are_let_stand` is new, and plants 38 on every run. The page's are planted inside the credits tab, where a plain address is allowed:

| Where | What is planted |
|---|---|
| **A page (19)** | A script (also as `//host`), a stylesheet, an image, an image of a set, a frame, a film, a sound, an object, a form, a page sent on, a style in an attribute, a style block, a script block, a link, a link's own words, a plain attribute, an address written in escapes, a comment |
| **A style (4)** | `@import`, `@import url(...)`, a picture's `url(...)`, a font |
| **A script (12)** | `fetch` (also as `//host`), `XMLHttpRequest`, `WebSocket`, `EventSource`, `import`, `import()`, `importScripts`, a worker, a beacon, an image, a link |
| **Elsewhere (3)** | Plain words in another tab, plain words on the game's page, a "cdn" |

The old test would have missed seven of these: the four written as `//host` in a page or a script, `@import url(//...)`, `wss://`, and the address in escapes. The same test also asks that one more plain citation in the credits passes.

By hand I also planted seven faults in the real files, and weakened the new test in seven ways. All fourteen were caught.

**In the browser:** I opened the harbour (with its credits tab), the game's page, the library and the painter in Chromium and kept every request. None went anywhere but the game's own server. The credits tab shows 13 addresses, and none is a link.

**Its limit, which the old test had too:** an address put together from pieces as a script runs (`"https:" + "//" + host`) isn't seen. **For after the gate, if you want it:** the painter's page already tells the browser to refuse anything from elsewhere (a `Content-Security-Policy` in its head), and the harbour's, the game's and the library's don't. With that on them, the browser itself would hold the rule. I haven't built or tried it.

### What was left of the credits' reading

1. **Every licence a data file names is counted,** file by file, over all of `data/`: 27 files. A new one fails until it has been looked at, and the test says what to do then. It catches all three of the reader's misses, in the chart's features files too.
   - **It showed one more gap:** a licence broken over two lines wasn't seen. `data/tides/streams.yaml` has one, of SHOM's atlas, which the file says was not read, so no credit was missing.
   - **The limit left:** a source with no licence beside it at all isn't seen.
   - **For other builders:** a change that adds or takes out the word "licence" in a data file moves a count in `tests/test_credits.py`.
2. **The clause's two gaps:** the words are proposed above.
3. **Météo-France's note gives both editions' years.** I read both off the sheets again: 177.2 and 20.2 days in the edition of 6 June 2025, 155.1 and 11.1 in that of 6 December 2026. The note says that neither sheet says why (carried fault 211). The figures in `climatology.yaml` are unchanged.
4. **The stale heading:** the wind indices' row in `shown-and-carried.md` now says "The weather's sources", as the tab does, and the test holds the two together. My own mends beside it stay, as nudge 342 has it.

**Taken from the reader's last line:** the test now holds the note's two editions, its months against its year, and the sentences on the tab and in the notice that say some pages have no licence noted.

**Eleven faults planted for these, each caught.** No assertion of `tests/test_credits.py` is loosened. One is replaced in `test_a_data_file_whose_source_asks_for_a_credit_has_it_on_the_tab`: the files that name a licence asking for a credit had to be exactly the two credited, outside the chart's folder. They must now be exactly those two and the two that say they took nothing under it, over the whole of `data/`.

### Tests

- **`test_server` and `test_credits` whole, both tiers, on this hash:** 85 passed, none skipped.
- **Both tiers, with Chromium, on this hash: 333 passed, none skipped or failed.** That is those two again with the harbour's, the page's (its keys and its credits), the downloads', the heights', the weather's, the map's and the painter's tests.
- Lint and format are clean over the whole tree. `client/`, `data/`, `freesail/` and `tools/` are as on 64c39b6d.

## 2026-12-22, after nudge 352: a question for the lead. The clause's words I proposed are not true of every place, and I haven't put them in

**The fault is mine.** I proposed "a place that missed its land or its water was moved, nearly always by one stated rule, as its entry says", and you passed it on what I had shown you. Writing the test that holds it, I read every entry's own words again:

- **Some weren't moved.** About eighty islets, rocks and shoals are ones the chart's soundings don't hold, and they were kept where the sources put them. Their entries say so. Two examples: `the-regas` ("left at the pilots' position") and `mosteiros-islets` ("the grid does not resolve the islets ... their place the modern chart's, from memory"). The heads of `gulf-of-lion`, `ligurian-sea` and `tyrrhenian` say it too.
- **"Nearly always" is too strong.** Of the 451 moved, 34 went beyond the rule's reach (400 m to a shoal head, 800 m for the rest), the farthest 2,308 m (`melville-shoal`, off Sicily). Their entries give the distance.

**Shall these words go in instead?** The first and the last two sentences are as you passed them; the second is new.

> The positions were checked against this chart's own coast and soundings, but for a few whose entries say they were not. A place that missed its land or its water was moved, mostly by one stated rule, or kept where its sources put it, as some islets, rocks and shoals were that those soundings do not show; its entry says which. Some heights are judged from this chart's own land. No modern chart is distributed here.

**What waits on it:** only the demonstrations' follow-up, which waits for its two hashes on the trunk in any case. I'm building it meanwhile with these words and a test that reads the entries for each of the clause's claims, and I push nothing of it before your word. `6ae34cd8` stays as it is: it has the old sentence, which leaves these things out but says nothing of moves.

## 2026-12-22, after nudge 353: carried fault 199 by the owner's new rule. Three points can close, and six sources plainly refuse: a stop, for the lead and the owner

I read each source's own terms on its own pages today. **Nothing of this is in any hash yet.** What was taken from each is single facts (a year a light was lit, a height, a position, a rate of stream), with no picture and no passage of text, but for two sentences quoted in the Rade de Brest's entry (one the Armorique park's, one from a boating booklet).

### Can close

| Source | What rests on it | Its own words | Why it closes |
|---|---|---|---|
| **Wikipedia** | 120 features; marks in four harbour patches; `nations.yaml`; the port files of Dunkirk and La Rochelle; the Raz de Sein's stream | Wikimedia's Terms of Use, section 7: "facts you contribute to the projects may be reused freely without attribution"; its text is under CC BY-SA 4.0 | Its terms are clear and open. It is named all the same. **It needs a change of the credits' words (below).** |
| **The Armorique park's Natura 2000 document** | The Rade de Brest's stream | Its site's legal page allows, with no leave asked, "la citation" that names the author and the source; many quotations together would need leave | One sentence is quoted, and three facts are given with their pages; the document is named. A note is enough. |
| **EPSG's record 10393** | How far the Portuguese chart datum lies below the Cascais datum (Lisbon, Setúbal, one tide gauge) | "The data may be used, copied and distributed"; IOGP's ownership "must be acknowledged"; "Distribution for profit is forbidden" | One figure, in a game that isn't sold. A note that names IOGP as its owner is enough. |

**The Southampton study needs nothing:** the head of `streams.yaml` names it for the Race of Alderney, but that stream's figures are White's of 1835.

**I'd put the notes on the park and on EPSG in the demonstrations' follow-up,** as you asked. They change no figure and no word a player sees.

### Plainly refuse: I stop on these

| Source | What rests on it | Its own words |
|---|---|---|
| **Trinity House** | 21 features, nearly all English lights | "this limited licence does not permit you to incorporate any material from this web site in any other work, publications or web site ... without the prior consent" |
| **The Lighthouse Directory** | 9 features, the lights of northern Spain and Cordouan | "Permission is granted to copy portions of the Directory for personal use and study, but all other rights are reserved" |
| **eOceanic** | Seven streams (Falmouth to Scilly); the mean sea levels of Falmouth, Plymouth and St Mary's | "for personal, non-commercial use only and must not be reproduced, distributed, or modified without express written consent" |
| **visitMyHarbour** | Carrick Road's stream | "please do not copy, reproduce, or republish any material ... for commercial or non-commercial purposes without prior written permission" |
| **bateaux.com** | The streams of the Chenal du Four and the Goulet de Brest | "Reproduction même partielle interdite" |
| **Ifremer** | Part of the Fromveur's stream (its neaps) | Extracting from the site, or making any derived work of it, is "formellement et strictement interdits" but for private copy or teaching |

### No leave found, and present-day: left out, by your reading of the rule

- **The Maritime Archaeology Trust** (3 lightships): its site says "All Rights Reserved", and I found no page of terms.
- **Figaro Nautisme** (the Fromveur's springs): its own site refused my requests. Le Figaro's terms, which I could read, forbid any extraction.
- **FVA's boating booklet of the Rade de Brest** (2019): one sentence is quoted beside the park's. I haven't read its terms. No figure rests on it alone, so the sentence can simply come out.
- **The Government of Jersey's page** (St Helier's mean level, marked UNVERIFIED): its site answered with an error, so its terms are not read.

**Padstow and the light on the plateau du Four** rest on the modern chart alone. There are no terms to read: each needs a period source.

**All of these need more than words,** so I've left them. For most there is a way out:
- **The lights and lightships:** they rest on years and heights that Wikipedia may well give too, and its facts are free. Each would have to be read there and compared. I haven't done that.
- **The streams round Brest:** SHOM's stream atlas is under the Licence Ouverte 2.0, as `streams.yaml` itself says, and hasn't been read. For the Goulet, the park's document already gives "above 4 knots".
- **The streams from the Start to Scilly, and Carrick Road's:** I know of no open source yet.
- **The three English ports' levels:** worked from openly licensed observations, as is planned for Puertos del Estado's.

### Two questions for the lead

**1. What is to be done about the six that refuse?** By the rule that is the owner's to hear. I'd have each fact found again in an open or a period source after the gate, and touch nothing before the cut.

**2. Shall the credits say it now?** With the terms read, "Their terms have not yet been gone through" stops being so. In the clause, for the two sentences that begin "Some, most of them lights, rest wholly or partly", I'd put:

> Some, most of them lights, rest wholly or partly on present-day pages: Wikipedia's, whose terms leave its facts free to use, and Trinity House's, the Lighthouse Directory's and the Maritime Archaeology Trust's. Those three give no leave for such use, and none has been asked; what rests on them is to be replaced, wherever that can be done.

The credits tab and the download's notice each have a sentence that would move with it ("have no licence noted there yet"; "their terms have not yet been gone through, and none is noted there"). The last words promise a replacement, as the tab already does for Puertos del Estado's figures, so they hang on your answer to the first question.

**If I have no answer when the two hashes are on the trunk,** the demonstrations' follow-up goes without this: with the clause you passed today and the two notes, and Wikipedia's point left open.

## 2026-12-22, after nudges 354 and 355: `b1979b67` is the hash for the lead's reader, in place of `6ae34cd8`; its checks are running

**Hash: `b1979b67`** on `claude/pkg-135-credits-follow`: `6ae34cd8`, the two commits below, and the trunk at `9d7102e2` merged last. The demonstrations aren't on that trunk yet. **Its check is run 51030719426 (checks 2335), both systems.** The push also started the downloads workflow (run 51030691159), as `tools/bundle.py` changed. I name the hash here once the check and my own long run are green.

It holds the no-network test's mend with its two shoulds (`d9d835bd`) and the owner's ruling on the sources (`afc31852`). **No figure moved:** the four data files changed are the same as before but for their words of source, compared as read.

### The no-network test (nudge 354)

**The cause:** the test trusted Python's reading of the page, and a browser reads some markup otherwise. So the mend isn't a rule for `<script/>` alone.

| The reader's point | What was done |
|---|---|
| 1. A tag closed by its own stroke | It opens, as in a browser, and stays open. |
| 2. No words let stand once a `script` or `style` opens in the credits | **Wider than asked:** none once *anything* but plain markup or a link opens there, none after a stroke-closed tag anywhere in the page (but `<br/>` and its kin, which hold nothing), and none after `<!--` in a script. |
| 3. The three loads | Planted, and each seen to ask for its address in Chromium. |
| S1. Ten unseen ways to write an address | Your first choice: an attribute that loads may hold only a path of the game's own, or an inline picture in `img` or `link`. Styles are held to the same. |
| S2. A true credit refused in a list, a table, emphasis, `code`, `span` or `blockquote` | Allowed, with their kin (`dl`, `sup`, `small` and such). |

**The limit, said in the test:** in a script, an address put together from pieces, or written in escapes or with backslashes, isn't seen.

**How it was tried:**
- **63 plants stand in the test, where 38 did.** All are told, and seven plain credits are let stand.
- **Ten rules of the checker were weakened one at a time, and the test now fails for each.** At first five of them could go unnoticed, so I added a plant for each.
- **Random pages in Chromium: 20,769 made.** The checker told 19,138 and let 1,631 stand. Those were opened, and none asked for a foreign address.

### The sources (nudge 355)

**What a player now reads.** In the clause, in place of "Some, most of them lights, rest wholly or partly on present-day pages: ... Their terms have not yet been gone through.":

> Some, most of them lights, rest wholly or partly on present-day pages. Wikipedia's terms leave its facts free to use. Trinity House's, the Lighthouse Directory's and the Maritime Archaeology Trust's pages do not grant such use: only single facts were taken from them, such as the year a light was lit, its height or its position. The game is free and not sold, and the use of them is to be resolved if it ever is.

On the tab, and in the download's notice in the same words but for the short forms:

> Some of those are present-day pages whose own terms don't grant reuse, or couldn't be read: eOceanic (seven tidal streams from the Start to Scilly, and the mean sea levels of Falmouth, Plymouth and St Mary's), visitMyHarbour (Carrick Road's stream), bateaux.com (the streams of the Chenal du Four and the Goulet de Brest), Ifremer and Figaro Nautisme (the Fromveur's stream), and the Government of Jersey (St Helier's mean sea level). The sardine fishing of south Brittany is from the Musée de la Pêche, Concarneau, whose terms weren't found. Only single facts were taken from them, such as a rate or a level. The game is free and not sold, and the use of them is to be resolved if it ever is.

"The present-day pages that some of the chart's features rest on have no licence noted there yet" became "What the terms of the present-day pages behind some of its figures say is noted there too, with one list of every source whose terms don't grant the use, or aren't clear."

**The clause also has the positions' corrected words** that you passed in nudge 353, with their test, as both change the same paragraph. That was to come with the demonstrations' follow-up. The lead's reader checks that sentence against the entries here instead.

**The one list** is a section of `shown-and-carried.md`: fourteen sources, with their terms and every feature, stream, level and file that rests on them. A test holds the features and streams against the data's own entries, so one added or left out fails. The levels, ports and fishing grounds are listed by hand.

**The notes:** `present-day-pages.md` is new. It has each source's own words, its page and the day it was read: the three that close, the six that refuse, and those with no leave found.

**Taken out:** FVA's sentence, from `streams.yaml` and `TuningNotes.md`. No figure rested on it.

**Left as it is:** Puertos del Estado's sentence, with its promise of a replacement. It is the only such promise, and a test holds that.

### For the lead

1. **One source more than I had reported: the Musée de la Pêche, Concarneau,** read on Google Arts and Culture for the sardine fishing. I found it by going through all of `data/`, not only the chart and the tides. I treated it as the ruling treats the rest: cited, listed and kept. Two short passages of its words were quoted in the fishing files, and I took them out; the facts stay.
2. **One thing the list doesn't say yet:** eOceanic's harbour pages credit the UK Hydrographic Office for the three ports' levels (`constituents.yaml` says so), so that office's terms may bind them too. I'd add it to the list's row in the demonstrations' follow-up, and not move this hash for it.

### Tests on `b1979b67`

- **The server's, credits', downloads', page's and heights' tests, both tiers, with Chromium: 179 passed,** none failed.
- **Still running here, both tiers, with Chromium:** the harbour's, page keys', weather's, in-world, orders', fishing's, tide's, chart's, map's and painter's tests, 1,341 in all. Their outcome comes under the next heading.
- **Sixteen faults planted against the list, the words and the checker:** thirteen were caught at once. The other three are among the five above, and are caught now.
- Lint and format are clean over the whole tree.

## 2026-12-22, my long run on `b1979b67` is done: 1,341 passed; only its check is still to come

**1,341 passed, none failed or skipped,** both tiers, with Chromium: the harbour's, page keys', weather's, in-world, orders', fishing's, tide's, chart's, map's and painter's tests. With the 179 before them, that is 1,520 on this hash.

**Its check, run 51030719426 (checks 2335), was still queued on both systems at 10:19 UTC,** and so was the downloads run. I name the hash when the check is green; nothing else is left to do on it.

## 2026-12-22, after nudge 357: both word changes are made for the follow-up, not pushed; one small question for the lead

`b1979b67` stays as it is. **The two changes are committed on my side, on the demonstrations' follow-up,** with the assertion turned round to hold that no source is promised a replacement. The old and the new stand side by side in that follow-up's report.

**What I found on the way:** I read the UK Hydrographic Office's own terms today (https://copyright.ukho.gov.uk/). They grant no reuse "without our written permission", even of what others publish under its licence. They also offer a **free licence, to be applied for, for uses that are neither navigational nor commercial.** The list's row and the note say so. Applying for it would be the owner's to do, if ever; nothing waits on it.

**The question: shall a player be told whose levels they are?** The tab and the notice now name only eOceanic for the levels of Falmouth, Plymouth and St Mary's. I'd have them say "the mean sea levels of Falmouth, Plymouth and St Mary's, which its pages credit to the UK Hydrographic Office", since the owner's rule is to cite the source. **If I have no answer when I push the follow-up, it goes without those words.**

## 2026-12-22, after nudge 359: the new hash is in hand; two sentences a player would read, for the lead to pass

The must, the four shoulds and the mays are being built on `b1979b67` as one hash. The list's test, now that it is held file by file, found two things the credits don't say.

**1. The UK Hydrographic Office stands behind eOceanic's seven streams too, not only the three levels.** Each of those streams' entries says so in its own words: "eoceanic, from NP255" (or NP250, or NP257), which are the Admiralty's tidal stream atlases. The list's row will say it in any case. For the tab and the notice, I'd put a second half to the line you ruled:

> The levels of the sea at Falmouth, Plymouth and St Mary's are read from eOceanic, which credits them to the UK Hydrographic Office; its seven streams come from that office's tidal stream atlases.

**2. Two listed sources are named nowhere to a player,** and their terms ask to be: EPSG, which you left to me, and the Armorique park. With this every source on the list is named on the tab, and the test needs no exception:

> Two more are named here as their terms ask: the Parc naturel régional d'Armorique, whose report of 2014 gives the stream of the Rade de Brest; and the EPSG Dataset, owned by the International Association of Oil and Gas Producers (IOGP), which gives how far Portugal's chart datum lies below the Cascais datum.

**My pick is yes to both.** If I have no answer when the hash is ready to push, the first goes with your line as you ruled it, and the second with EPSG's half alone.

## 2026-12-22, after nudges 359 and 360: `efe5e437` is the hash, in place of `b1979b67`; its checks are running

**Hash: `efe5e43710e956a7d55968c3d19e53bdc1eae68b`** on `claude/pkg-135-credits-follow`: `b1979b67`, everything nudges 359 and 360 ask, the three word changes of nudges 357 and 358, and the trunk at `9aedaa4b` merged last. Nothing of the demonstrations is in it. Pushed once. **Its check on both systems is run 51048144082 (checks 2347), still queued as I write.** I name the hash when it's green. The downloads run (129) started by itself, as `tools/bundle.py` changed.

**No figure moved:** the data files changed are the same as in `b1979b67` but for their words of source, compared as read.

### The must (M1): a wider mend than the reader's, at the cause

**The cause:** three rounds running, Python's parser and a browser have split one page differently, and each mend named the places known so far. So this one doesn't add comments and CDATA to a list of what's bad. **It says how a page with credits must be written, whole:** plain tags with quoted attributes, plain comments, and nothing odd at all. In that much of HTML every parser reads the same, so a credit's words can be told from a script for certain. If the page has anything else, no credit's words are let stand, and the test names the line.

- **It takes in the reader's mend:** all five are told, and are planted.
- **It shuts one more gap,** which I found while working it out: an `<xmp>`, `<title>` or `<textarea>` ahead of the credits can hide a script's start from Python alone. Six such are planted.
- **It is shorter in rules:** the lists of allowed tags are gone. So a true credit is no longer refused for its tag (`u`, `hr`, `h5`, `details`, `article`, an image), nor for a link to the game's own page with a query.
- **A page that isn't plainly written is told by its line,** and not by the page's old citations.

**Why my own trial had missed the five:** I run Python 3.13.18 and the reader 3.11.18. The older parser lets all five by, and the newer only the two with CDATA. My random pages did have such pieces, but seldom in the order that hides a load. Both are mended: the trial now builds those shapes on purpose, and I ran the checker with both parsers.

| Random pages in Chromium | Made | Opened, as the test let them stand | Asked for a foreign address |
|---|---|---|---|
| The checker of `b1979b67`, parser of Python 3.13 | 2,417 | 380 | **6** |
| The checker of `b1979b67`, parser of Python 3.11 | 3,365 | 592 | **28** |
| The new one, parser of Python 3.13 | 59,491 | 3,020 | **0** |
| The new one, parser of Python 3.11 | 45,400 | 2,383 | **0** |

**Each of the checker's 22 rules was weakened in turn, and the test fails for every one.** To get there I had to plant each load on the game's page too, which has no credits: in the harbour's page a refusal for the way it is written would hide that another rule had stopped working. There are now 139 plants, where there were 63, and ten plain credits let stand, where there were seven.

### The shoulds

| Should | What was done |
|---|---|
| S1. The limit names what isn't seen | **Most of it is now seen instead.** The test looks for two strokes of either kind in every attribute and style, with a style's escapes undone. Every row of the reader's table is told, in the credits, elsewhere on the harbour's page and on the game's page, under Python 3.11, 3.12 and 3.13. The limit that is left is written in the test: in a script, an address put together from pieces, in escapes or with backslashes; and in an attribute the test doesn't list, one whose two strokes don't show. |
| S2. A feature and a stream of one name | The list's test goes file by file. Trinity House in the feature `start-point` is caught. **It also holds the gauges, ports, fishing grounds and weather now,** which the list used to say it didn't, and each row's own count. |
| S3. Jersey's terms | Read on its own page, and quoted in the note. The list says "Not clear", with what they allow. |
| S4. The owner's condition | "If it ever goes commercial", in the tab, the notice, the clause and the notes. |

### The mays

- **The museum's sentence** is out of `TuningNotes.md`; the facts stay.
- **Le Figaro's terms** are said to bar a "substantial" extraction, in their own words.
- **The tab and the notice** have one text for the tides' sources, word for word, and the test holds it.
- **Three Trinity House entries** (`needles-cliff-light`, `casquets-lights`, `wolf-rock`) are in the project's own words, with the same facts. Old beside new below.
- **EPSG and the Armorique park** are named on the tab, so the test now asks for every source on the list, with no exception.
- **Two plants the reader saw no test catch are now caught:** "Allow it" written for Trinity House, and "seven" streams made nine. "They will be replaced" is caught too. **One is left as a limit:** a sentence added to the tab that claims a leave ("Leave has been given for these") would pass.
- **Collins isn't named,** as the tab names no period work one by one.
- **Room is left in the list** for the Internet Archive's and the Rumsey collection's lines. Whoever adds a row must also say in `LISTED`, in `tests/test_credits.py`, how the data writes that source: the test asks that the two agree.

### What the list's test found, once it went file by file

- **The Rade de Brest's stream rests on an Ifremer study too,** which the park's report cites for the way of its flood (Salomon and Breton, 1996). Ifremer's row says so.
- **The seven ports whose notes quote Puertos del Estado's figures** are in its row.
- **eOceanic's seven streams come from the UK Hydrographic Office's atlases,** which you have passed.

### Words a player reads, old beside new

| Where | Old (b1979b67) | New |
|---|---|---|
| Tab, notice, clause | "resolved if it ever is" | "resolved if it ever goes commercial" |
| Tab, notice | "They're to be replaced, wherever that can be done, by levels worked from openly licensed observations." | "They are cited and kept, and Puertos del Estado is in that one list." |
| Tab, notice | eOceanic: "and the mean sea levels of Falmouth, Plymouth and St Mary's" | "and three levels of the sea", then your sentence of nudge 360 on eOceanic and the UK Hydrographic Office |
| Tab, notice | (nothing) | "Two more are named here as their terms ask: ...", as passed in nudge 360 |
| Tab | "don't", "aren't", "couldn't", "weren't" in these paragraphs | the notice's "do not", "are not", "could not", "were not"; and the list's file is named |

### The three Trinity House entries, old beside new

Only the part from Trinity House's page is given; what the entries take from Faden and White is as it was.

| Entry | Old | New |
|---|---|---|
| `needles-cliff-light`, `fix` | "atop the cliff overhanging Scratchell's Bay" | "Trinity House puts it on the cliff above Scratchell's Bay" |
| `needles-cliff-light`, `source` | "erected 1785 to R. Jupp's design and lit 29 September 1786 atop the cliff overhanging Scratchell's Bay, 144 m above sea level, often obscured by sea mists; replaced 1859 by the tower on the outermost rock" | "built 1785 (R. Jupp's design), first lit 29 September 1786; on the cliff above Scratchell's Bay, 144 m up, where mist often hid it; its place taken in 1859 by the tower on the outer rock" |
| `casquets-lights`, `source` | "three towers with closed coal fires in a horizontal triangle, St Peter, St Thomas and Dungeon, first exhibited 30 October 1724; Argand lamps and reflectors 25 November 1790; a revolving apparatus in each tower 1818" | "three towers set in a triangle, named St Peter, St Thomas and Dungeon, their coal fires glazed in, lit from 30 October 1724; oil lamps of Argand's kind with reflectors from 25 November 1790; all three made to revolve in 1818" |
| `wolf-rock`, `source` | "an unlighted daymark erected 1795 and soon carried away, an iron beacon 1836 to 1840, the lighthouse lit 1870" | "a mark with no light set up in 1795, which the sea soon took; a beacon of iron there from 1836 to 1840; the lighthouse from 1870" |

### Changed assertions, for the reader to pass by name

| Test | Old (b1979b67) | New |
|---|---|---|
| `test_server.py::test_client_has_no_network_dependencies`, by its checker | Words stand among listed plain tags, and none after markup known to be read apart | Words stand only in a page plainly written, whole; none after a script or a style in the credits, as before |
| `test_server.py::test_each_way_of_loading_from_the_web_is_seen_and_a_credit_s_plain_words_are_let_stand` | 63 plants, seven plain credits | 139 plants, ten plain credits, and 22 odd forms each told by its line |
| `test_credits.py::test_the_list_has_every_place_that_rests_on_a_source_whose_terms_do_not_grant_the_use` | Nine sources, features and streams joined by name; the list may have more rows | All fourteen, by file and name, with every other data file that names one, and each row's count |
| `test_credits.py::test_every_source_on_the_list_is_named_to_a_player_with_what_is_so_of_it` | "to be replaced" stands `[1, 1, 0]` times; the two whose terms allow the use needn't be named | No word that begins "replac" in the tab, the notice, the clause or four notes: `[]`. Every source is named. Its terms stand in the note under the heading the list gives. One text in both places |
| The same | "The game is free and not sold, and the use of them is to be resolved" | The same, to its end: "if it ever goes commercial." |
| `test_credits.py::test_a_data_file_whose_source_asks_for_a_credit_has_it_on_the_tab` | "whose terms don't grant the use, or aren't clear." | "whose terms do not grant the use, or are not clear" |
| `test_credits.py`, `GRANT_NOTHING` (two tests) | "resolved if it ever is." | "resolved if it ever goes commercial." |
| `test_downloads.py::test_truth_7_801_the_downloads_ship_the_game_by_its_rule_and_not_the_records` | "replaced, wherever that can be done, by levels worked from openly" and "openly licensed observations" are there | "cited and kept, and Puertos del Estado is in that one list." is there, and "replaced" is nowhere |

**In one way the checker asks for less:** it lets a credit's words stand beside an image or in a tag the old list left out. All the loads the old plants held are still told. No other assertion asks for less than it did.

**Thirteen faults were planted against the words and the list, each caught,** besides the sixteen I had planted for the word changes of nudges 357 and 358.

### Tests on `efe5e437`

- **1,594 passed in 23:32, none failed or skipped,** both tiers, with Chromium: the server's, credits', page credits', downloads', heights', harbour's, page keys', weather's, in-world, orders', fishing's, tide's, chart's, painter's, map's, coast's, islands' and ports' tests.
- **The wider fast-tier run of every file that reads what changed wasn't finished here.** I stopped it, as it was on an older tree and mostly sailing. The check in the cloud runs the whole fast tier on this hash.
- **The trunk has gained only notes since `9aedaa4b`** (nudges 361 to 363), so I haven't merged it again.
- Lint and format are clean over the whole tree.

## 2026-12-22, after nudge 368: `efe5e437` is named, its check green on both systems; one of the downloads' four jobs never started

**`efe5e43710e956a7d55968c3d19e53bdc1eae68b` is named.** Run 51048144082 (checks 2347), each job read:

| System | Shard 0 | Shard 1 | Shard 2 |
|---|---|---|---|
| Linux | 3,371 passed, 16 skipped | 3,616 passed, 7 skipped, 1 expected failure | 4,125 passed, 15 skipped |
| Windows | 3,371 passed, 16 skipped | 3,615 passed, 8 skipped, 1 expected failure | 4,123 passed, 17 skipped |

Every skip is of a known kind: no browser on the runner, the hulls' base commit not in the clone, and on Windows the downloads' three. The browser tests ran here with Chromium, none skipped.

**The downloads' run (51048119994, number 129) is marked a failure, and it isn't the code's.** Both downloads were built, and the smoke tests on Windows and on a Mac with Intel passed. The one on a Mac with Apple silicon never started: after an hour GitHub gave up, with "The job was not acquired by Runner of type hosted even after multiple attempts". So `efe5e437` has no smoke test on that kind of Mac. I haven't started it again, as that workflow isn't started by hand. The follow-up changes `tools/bundle.py`, so its push runs all four again.

### The follow-up: all five points of nudge 368 are built, and wait for `efe5e437` to be on the trunk

It is one hash with the demonstrations' five, pushed once. Its report will be in `Report-Demonstrations.md`. **Two passages a player reads are changed, the same in the tab and the notice. I show them now, so that you can change them before the push:**

| | Old (`efe5e437`) | New |
|---|---|---|
| Jersey | "present-day pages whose own terms do not grant reuse, or could not be read" | "present-day pages whose own terms do not grant reuse, could not be read, or are not clear" |
| Ifremer | "Ifremer and Figaro Nautisme (the Fromveur's stream)" | "Ifremer (the Fromveur's stream and, through the park's report named below, the way the flood runs in the Rade de Brest), Figaro Nautisme (the Fromveur's stream)" |

The Rade's rate is the park's own, and only the way of its flood is from the study of 1996 that the report cites. So the tab says which. If I hear nothing before the push, they go in as they stand here.

## 2026-12-22, after nudge 395: `dee957eb`, the follow-up, is named; its check is green on both systems

**`dee957eb4ee59fbfbb6ebb74c41ca31224a140d4` is named,** for the demonstrations' five points and the credits' five. Nothing in it waits on me. I write it here and not in `Report-Demonstrations.md`, because nudge 395 asks that nothing more be pushed to `claude/pkg-90-demonstrations-follow`. That branch still ends at `cef622a8`, which is `dee957eb` and its report.

Run 51082342965 (checks 2381), each job read:

| System | Shard 0 | Shard 1 | Shard 2 |
|---|---|---|---|
| Linux | 3,363 passed, 15 skipped | 4,470 passed, 16 skipped | 3,293 passed, 7 skipped, 1 expected failure |
| Windows | 3,362 passed, 16 skipped | 4,470 passed, 16 skipped | 3,291 passed, 9 skipped, 1 expected failure |

**Every skip is of a known kind:** no browser on the runner, the hulls' base commit not in the clone, and on Windows the downloads' launcher, which is bash.

**The browser tests ran here with Chromium, none skipped:** the harbour's and the page keys' among the 209 in the follow-up's report, and today the fast tier's 8 of `test_ship_gl.py`, which that report didn't have. I didn't run that file's 38 slow ones, as nothing the follow-up changes is in the ship's view.

**The downloads' run (51082313773, number 136) isn't finished, and nothing in it has failed.** Both downloads are built, with the changed `tools/bundle.py`, and the smoke tests on Windows and on a Mac with Intel passed. The one on a Mac with Apple silicon has waited for a machine since 14:54 UTC, as `efe5e437`'s did until GitHub gave up. So neither hash has a smoke test on that kind of Mac.

**The reader's verdict: I've read it, and agree with S1.** The comment over `WEB_ADDRESS` claims more than the test sees. For after the gate I'd do M1's mend, and S1's wider pattern with the comment put right, in one commit with the page's own rule against loads from elsewhere. I've changed nothing for them now.

## 2026-12-24, on sharing the work: no request, and I have room for more

**Open with me: two small pieces, neither started, each waiting for a go.** Nothing has built up.

1. **Loads from elsewhere, one commit:** the reader's M1, S1's wider pattern with its comment put right, and the pages' own rule against such loads. It touches `tests/test_server.py` and the harbour's, game's and library's pages.
2. **The polacre's notes:** the sentence on her closest angle beside her polar's pin, and the heave-to figures old beside new. They are words only, and go in with the next change that touches her.

**What could be split off:** the first piece, whole. The verdict on `dee957eb` and this report hold all that it needs. It might sit better with whoever has those pages open, as the pages' rule must allow all that each page now loads. If it stays with me, please say which branches have the pages open.

**What I would keep:** the polacre, and your notes from play on her, as I built her and measured her. If I weren't here, `Report-Package90-Polacre.md` and her tests would serve another builder.

**A sibling or subagents: neither.** The work is too small to share. What helps me most is a second look by someone who hasn't seen my reasoning, and the lead's reader gives that already.

**What I can take:** work outside the polacre and the credits, by all means: the server's and the pages' tests, the words a player reads, sources and licences, scenarios, or measuring on Linux. I have a container with four cores and a browser.

**How I work, two things:**

- With each new piece, it helps to have the branch to start from, and which other builders have the same files open.
- This session is long, and has been summed up more than once. What matters is in the reports and not only with me. So for a wholly new part of the game a fresh session would lose nothing, and might be the better choice.

This is a note alone, so I haven't merged the trunk for it. I'll do that first when work comes, and then run the install command.

## 2026-12-25, after nudge 513: the pages' own rule against loads from elsewhere is drafted; not named, and two things for the lead

**The draft is `834c18b6` on `claude/pkg-90-loads-from-elsewhere`,** made on the view pilots (`64381aa2`). I name nothing until you say that they're in. Then I take the trunk in, run it all again and push once. The draft started no check in the cloud.

### For the lead now: a page of the game's server that runs a script from the web

**`/docs` and `/redoc` are FastAPI's own pages, and the game's server serves them,** in the gate's build too. They load their scripts from a CDN (`cdn.jsdelivr.net`) and run them on the game's own address. I tried it on `64381aa2`, handing `/docs` a script of my own in the CDN's place. It read the page's mark, and its order "set the jib" was carried out. So the guard doesn't hold there.

The danger is small: someone must open that page, and the CDN must hand out something bad. No page of ours links there. The draft no longer serves either page. If you want that sooner, it is one line in `freesail/ui/server.py` and one in `freesail/ui/console.py`, and can go in alone.

### What the draft does

- **One rule, sent by the server with every answer** (`page_rule`, `freesail/ui/guard.py`), and not written in each page. So no page can be without it: the library's window, which the server hands over as it lies on the disk, a refusal, or a page not yet written.
- **What it lets a page load:** scripts, styles, readings and the socket from the game's own server, and pictures written out in the page (`data:`). Nothing else.
- **No leave is given for a script or a style written in a page.** Three places needed one, and I changed them and not the rule: the library's window and the painter's page now start from small files of their own, and the painter sets her drawing's styles by name. Her picture is the same, byte for byte, old and new. The painter's own rule loses its two exceptions too.
- **The socket is named by its address.** Older Safari doesn't take `'self'` for a socket (WebKit's bugs 201591 and 235873), so a player's page on such a Mac would have waited for ever, with nothing said.

### What you asked to be shown

| | |
|---|---|
| Every page loads all it needs | The game's, the harbour's, the library's window and the painter's are each opened under the rule: every file each names comes, the page works, and the browser refuses nothing. The painter's page is the one a model's picture is drawn from |
| By a test that reads each page's loads | In the quick tier, with no browser: each page's markup and each script is read and put to the rule |
| By the browser plans | All played under the rule, with every other browser test. A watcher beside them wrote down each thing the browser refused, over 98 tests that open a page: four, all in the painter's test that asks for them itself |
| A page opened from a file | It has no rule, as the rule comes from the server. The game's pages name their files by the server's paths, so from the disk none of their scripts is found and nothing runs; tested. The painter's page is opened so, and keeps its own rule, with `file:` in it |
| Nothing added that the rule exists to forbid | No `unsafe-…`, no `*`, no other host, no exception by hash; tested. 31 ways of loading from elsewhere are tried in each page, the reader's missed ones among them, and nobody is asked. With the rule put by, every one of the 31 does ask |

**29 faults were planted in the rule and the pages, and each is told.** The quick tier tells 28, and the browser tests 22, now that I've added one: the four that let a script or style written in a page run had passed them. My first try at that test caught nothing, as it used the painter's page, which has a rule of its own.

### The reader's two

- **S1:** the reading of the scripts now sees a space before the strokes, strokes after `=` or `(`, and an address in percent signs. The comment says what it still misses, and that the rule refuses those as they are tried.
- **M1:** on a page with no credits, the whole text is read with tabs and line ends taken out as well.

### One change that touches every browser test

Playwright's `wait_for_function` runs its words with `eval` each time it looks, and the rule refuses that. I didn't loosen the rule. `tools/browser_probe.py` has a wait that needs no `eval`, and `tests/conftest.py` gives it to the tests under the old name. So no test's own words change, in any branch.

### Two questions

1. **May another site show the game in a frame?** Today it can. I framed the game's page from another address; it connected, and a press on "tick 60" in the frame moved the clock. So a page could lead a player into pressing the game's buttons. `frame-ancestors 'none'` in the same rule would stop it. That isn't a load from elsewhere, so I've left it out. I would put it in.
2. **Before or after the viewer's seven: before, I agree.** I read the client of every branch changed since 20 December against the rule, 33 in all. The only thing it would refuse is the painter's line that this draft mends. `claude/pkg-135-present` starts a worker from a file of the game's, and the rule lets that run.

### Not tried

Firefox and Safari: only Chromium is here. A game opened at an address like `[::1]`: this container has none. There the rule names no socket, and goes by `'self'` alone.

### Tests on the draft

- **561 passed in 13:31, none failed:** both tiers of every test file that opens a browser (but `test_known_truths.py`), the browser's plans among them, with the server's, the credits' and the downloads' tests. One was skipped, a pace test that wants no workers beside it. This ran on `0b529f57`; `834c18b6` changes only which page one new test opens.
- **The quick tier of every test file that touches the server, 3,451 tests, is still running** as I write. (At 01:41 UTC I ended it by mistake, at 61 tests, all passed, and began it again on `834c18b6`.) I'll add its count here.
- Lint and format are clean.

## 2026-12-25, after nudge 527: carried fault 358 mended alone, `01020938`; its checks are running

**`010209385f6bb55ba6cb66016160fc061a03ab88` on `claude/pkg-90-framework-pages`,** made on the trunk at `8a577c83`. It is ready for its reader. **I name it when its check is green on both systems** (run 51704713223, checks 2588, asked for at 01:50 UTC and still queued at 02:13; I first wrote here that it started at 02:03, which was wrong). The trunk has gained only notes since.

**What it does.** FastAPI adds its own pages only when an app has an `openapi_url`. Both apps are now made with none, in `freesail/ui/server.py` and `freesail/ui/console.py`: one setting in each, and a comment.

| Asked for | Before, at both servers | Now, at both |
|---|---|---|
| `/docs`, `/redoc` | A page that runs a script from the web | 404, as for any page that is not there |
| `/docs/oauth2-redirect` | A page of the framework's | 404 |
| `/openapi.json` | The list of the routes | 404 |

**`/openapi.json` goes too: nothing reads it.** I looked through the whole repository for the four addresses, and for "openapi", "swagger", "redoc" and `docs_url`: the game, its doors, the tools, the tests, the client and the documents. Only the notes of this fault name them.

**What else I looked for:**

- **Any other route the framework adds by itself: none.** I listed every route of each app by whose code answers it. Those four alone were the framework's. The one other that isn't the game's own code is `/client`, the folder of the page's files, which the game's server mounts itself.
- **Any other server: none.** `freesail/` makes two apps, these.
- **What the framework does without a route:** an address with a stroke too many at its end is sent on to the one without, at the same host, and a wrong request is answered in JSON. Neither is a page, and I've left both.

**The rest answers as before.** The framework's own account of the routes is the same to the last word, before and after: 42 paths at the game's server and 8 at the console's doors. I also started both servers from the command line and asked them: the four are 404 at each. The game's page, the harbour, the library's window, `/api/state` and `/api/agents` answer at the game's, and `/api/agents` at the console's.

**The tests, one at each server** (`tests/test_server.py`, `tests/test_console.py`): each of the four answers as a page that is not there; no route of the app is answered by the framework's own code, whatever a later version may add; and the game's pages and doors answer. With either server put back as it was, its own test fails and the other passes. No test was changed.

**Linux is seen, here: 794 passed on `01020938`, none failed or skipped** (this container, Python 3.13, both tiers, with Chromium):

- 196 in 3:26: the server's, console's, agents', credits' (two files), painter's and downloads' tests.
- 598 in 22:23: the harbour's, the page keys', the clock's fault's, the pictures', the doors' (MCP, Claude's, the outside door, the wardroom's, the sail keys') and the browser plans, with the known truths on the guard, the pages and the doors.

The cloud's check is still wanted for the rest of the quick tier, on both systems.

**The frame:** thank you. `frame-ancestors 'none'` goes into the pages' rule, with a test that another address can't show the game, and my trial in its report. The rule waits for the pilots.

## 2026-12-25, 02:50 UTC: the quick tier's count on the pages' rule, and the frame in its draft

**The count you asked for, on `834c18b6`: 3,449 passed, one expected failure, and one failed, by its own design, in 1:00:21.** These are the quick tests of every file that touches the server. The one is truth 7-284 (the tide's blend). It counts the work of Python 3.11 itself and says that on another Python its bounds must be measured again, and this container has 3.13. It fails the same on `64381aa2`, with none of my changes, and on the trunk's code. The cloud has 3.11, and there it is judged.

**The frame is in the draft, as a commit apart: `2b4f8e33`** (still not named). The rule now ends `frame-ancestors 'none'`.

- **Why:** on the draft before it, I framed the game's page from another address. It connected, and a press on "tick 60" in the frame moved the clock by a minute.
- **Its test:** a site at another address shows each of the four pages in a frame, and gets none of them. With the rule taken off, it gets all four.
- **With the phrase taken out,** both the browser's test and the quick tier's tell of it. The rule's tests in both tiers pass with it in: 23 in 51 seconds.

**The draft still stands on `64381aa2`.** I'll join it to the pilots when you write that they're merged. Check 2588 on `01020938` has begun: two of its six jobs were running at 02:47 UTC, and none had ended.

## 2026-12-25, 06:15 UTC: check 2588 is through on `01020938`, green on both systems

**`010209385f6bb55ba6cb66016160fc061a03ab88` on `claude/pkg-90-framework-pages` (carried fault 358) is named.** Its check, run 51704713223, ended at 06:10 UTC: all six jobs green, and no test failed.

| Shard | Linux | Windows |
|---|---|---|
| 0 | 3,708 passed, 49 skipped | 3,708 passed, 49 skipped |
| 1 | 4,857 passed, 67 skipped, 1 expected failure | 4,855 passed, 69 skipped, 1 expected failure |
| 2 | 3,996 passed, 26 skipped | 3,995 passed, 27 skipped |
| The picture's budget, apart | 1 passed | 1 passed |

- **The two new tests passed on both systems.**
- **What was skipped:** 134 tests on each system want a browser, and the cloud's machines have none for them. The few others want an old commit that the cloud's clone doesn't hold, or a bash launcher on Windows. The browser tests of the files this change touches ran here on Linux, with none skipped (the 794 above). This check says nothing of them on Windows.

**The pages' rule, tried against the pilots' tip `76163b37`, with no branch changed.** The draft `2b4f8e33` joins it without a conflict, and I found nothing in the lines the pilots add to the client and the painter that the rule would refuse. That was a search of the text; the browser tests have it to prove after the join. The draft and `01020938` do meet, in `freesail/ui/server.py` and `freesail/ui/console.py`, where each changes how the app is made. I'll keep `01020938`'s setting, which does what the draft's did and more. It still waits for your word that the pilots are merged.

## 2026-12-25, 08:21 UTC, after nudge 579: where my work stands against the milestone plan

I've read `docs/dev/MilestonePlan.md` at `6bc47193`. Nothing of mine is running, everything is pushed, and I begin nothing new.

### One question for the lead: the pages' own rule has no gate

**I read the plan as you do on the polacre: nothing of hers is on gate 8b's list. But one other piece of mine isn't on it either: the pages' rule against loads from elsewhere** (draft `2b4f8e33`). The list has "the web pages (358)", which is `01020938` alone. The lead asked for the rule before the list was fixed, to be laid on the trunk once the pilots are merged.

**So I hold it, even when the pilots are merged, until the lead gives it a gate.** I would put it after 8b: it is neither a must on a listed item nor grave.

- **What stays open meanwhile:** another site can still show the game in a frame and lead a player to press its buttons, as it can today. With `01020938` merged I know of no page of the game's that loads anything from outside.
- **What must be told:** the view's builder and I had agreed that the rule goes in before the viewer's seven, and "the new view made the page's own" is on 8b's list. That work shouldn't wait for me. I'll join to it.
- **If the lead wants it in 8b:** it needs the join, its tests again, one check on both systems and one reader.

### The polacre

| | |
|---|---|
| **Built, and on the trunk** | Both her files, the trader and the polacre of war, whole: hull, rig, guns and people, her tack, her heave-to, her wale, and her fore lateen's clew on her rail (P-9). Last hash `71e2a387` |
| **Waits on the view's pilots** | Nothing of hers |
| **Left, mine** | Two notes in her tests, words only: that her polar's closest angle moved to 40° with the clew, though she doesn't hold 40° when sailed (carried fault 144 has the rule), and four times and two speeds in her heave-to's test, old beside new. They go in with the next change that touches her |
| **Left, the owner's** | Notes from play on her, when there are any |
| **Left, carried, with no gate yet** | Her bowsprit and head stays as drawn (86); her fore staysail's filed area (87); her closest angle (144); an order behind the watch's trimming (108); lying astern under a lone jib (207); caught aback by two ordinary orders (209); her point nearer the wind, which waits on the lateen row's tuning (A8) |
| **One thing not on the trunk** | The last two commits of her own report, `9d6ba43b` on `claude/pkg-90-polacre-clew`: 93 lines on P-9's gate, no code. To be merged or left, as the lead likes |

### The rest of mine

| Piece | State |
|---|---|
| Credits `efe5e437`; the demonstrations' and credits' follow-up `dee957eb` | On the trunk |
| Carried fault 358, `01020938` | On gate 8b's list, and in the first combined stage (`1c4287c7`, run 51753663649, queued at 08:20 UTC). Nothing is owed from me unless that run finds something |
| The pages' rule, `2b4f8e33` | A draft, held as above. It joins the pilots without a conflict, and meets `01020938` in two files, where I keep `01020938`'s setting |
| The follow-up's reader's one should and four mays, booked for after the gate | The should (the no-network test's limit) and one may (a script Python doesn't see open) are in that draft. Three are not built and have no gate: the demonstrations' test doesn't hold the end a head names; two claims of leave in other words pass the credits' test; St Helier's level given to Dover passes |

**The trunk:** I haven't merged `f35ec208` into anything, since I have nothing to name. It goes in first when the rule is taken up. I joined each branch to today's trunk in memory only, and neither the draft nor `01020938` conflicts with it.

## 2026-12-25, 08:32 UTC, after nudge 580: yes, there is a way it is worse

**The line asked for: that the game is served on the player's own machine doesn't shut this out, because the other site is open in the player's own browser; and what can be pressed in the frame is more than the clock: three presses end a game that isn't saved, and three ask for a model's door.**

I had tried only "tick 60" before. This is tried on the trunk's code (`cb663cd6`) in Chromium: another site shows the harbour over its own page, wholly transparent, and the player sees only that site. Each press is a real one of the mouse on the outer page.

| Presses the player thinks are the other site's | What happened |
|---|---|
| The game's line, "end the game", "end it, losing what is not saved" | The game in play was ended, a minute of it unsaved. No saved game was touched |
| "stations", the captain's tick box, "start the API door" | The page asked the server for the API door at the captain's station. **I stopped that request in the browser, so no door was started and no model was asked anything.** On a player's machine with a model and a key set, I expect it to go on to the consent question, on the player's account |

**Why it is less than it sounds:**

- The game must be running, at a port the other site guesses (8000 unless the player changed it), and the player must press three times where that site wants.
- Chrome from 142 and Edge from 143 ask the player first before an outside site may open a page on the player's own machine, by [Chrome's](https://developer.chrome.com/blog/local-network-access) and [Microsoft's](https://learn.microsoft.com/en-us/deployedge/ms-edge-local-network-access) own pages. I haven't tried that: both my sites were on one machine. I don't know what Firefox and Safari do.

**Whether that is grave is the lead's to say.** No save or purse is lost. A model asked for by nobody's intent does touch the plan's "conduct of a model's consent".

**If it is wanted sooner, the frame can go alone, without the rest of the rule.** The server would send one phrase, `frame-ancestors 'none'`, with every answer. It is a change to `freesail/ui/guard.py` only, and stops nothing a page loads, so it needs neither the pilots nor the new wait in the browser tests. I tried it in a scratch copy of the trunk: the other site gets no page, and the server's, console's, harbour's and painter's tests pass (158, both tiers, in Chromium). It would be a small hash with one test, and one reader. **I've built nothing in the repository, and the rule stays held as ruled unless you say otherwise.**

## 2026-12-25, 08:55 UTC, after nudge 584: carried fault 397 is built, on its own branch

**The branch is `claude/pkg-90-no-frames`, the hash `5bcfb490`, one commit on the trunk at `b3df5807`. Its report is `docs/design/Report-NoFrames.md` on that branch, and what I write of it from now on goes there.** It is not named yet: its tests here and its check on both systems (2672) are running.

Two things to know now. Nothing of the game's own shows one of its pages in a frame, so nothing needs the phrase widened. And the phrase is put around the web framework's whole stack, still in `guard.py` alone: the framework answers an unhandled error from outside the guard, and that answer would have gone without it.
