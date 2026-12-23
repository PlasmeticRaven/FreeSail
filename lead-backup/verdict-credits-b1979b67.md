**FAIL**, on one point: `test_client_has_no_network_dependencies` can still be passed by a script or style in the credits that the browser runs, which the old test caught. The mend is a few lines, and I tried it. The sources, the credits' words and the data are sound, with findings.

Read: b1979b67, in the stage `wtCred3`. My copy's staged difference had the same checksum. OBSERVED: I ran it or read the page. INFERRED: reasoned.

## In plain words

- My three loads of last time are mended, and so are all ten odd ways of writing an address. The test is much stronger.
- It still leans on Python's reading of a page where a browser reads otherwise. This time the gap is in comments, not in tags. It is contrived: nobody writes it by accident, and the game's page has none of it.
- I call it a must only because the measure was "at least as well as before", and the old test caught it. If you judge a contrived gap can wait for the browser's own rule after the gate, that is yours to say. Nothing in the game loads from the web.
- What the credits say of each source is true on the pages I read, claims no leave, and promises no replacement but the Spanish one you know of.

## MUST

**M1. A comment or CDATA that hides a script or a style in the credits.** `tests/test_server.py`, `_Page`. OBSERVED: the test said nothing, Chromium asked for the address (caught here, so none left the machine), and the old rule caught each.

| Planted in the credits | Test | Old rule | Browser |
|---|---|---|---|
| `<p><!--><script>-->` line break `fetch("https://...")</script></p>` | **NOT TOLD** | caught | asked |
| The same with `<!--->` | **NOT TOLD** | caught | asked |
| `<p><!--><style>--> {}p{background:url(https://...)}</style></p>` | **NOT TOLD** | caught | asked |
| `<p><![CDATA[><script>/*]]>*/fetch("https://...")</script></p>` | **NOT TOLD** | caught | asked |
| `<p><![CDATA[><style>]]>{}p{background:url(https://...)}</style></p>` | **NOT TOLD** | caught | asked |

Why: to a browser `<!-->` is a whole comment, and CDATA ends at the first `>`. Python reads on to `-->` or `]]>`, never sees the script open, and takes its text for words.

Least mend, tried: in `_Page`, no words stand (`sound = False`) after a comment that begins with `>` or `->` or that holds `<` or `--!`, after any `<![...`, or after any `<!...` but the doctype. All five are then told, the page as it stands still passes, and so do both tests. Random markup with such pieces in it: of 1,500 pages the test let stand, 3 fetched before the mend and none after. The builder's random pages found none; I think they had no such pieces (INFERRED).

## SHOULD

**S1. Other loads it does not see, outside the credits or anywhere.** OBSERVED. The old test missed these too. The last column says what the browser did when each stood in the credits.

| Planted | In the credits | Elsewhere on the harbour | On the game's page | Browser |
|---|---|---|---|---|
| `style="background:image-set('/\\host/a' 1x)"` | NOT | NOT | NOT | asked |
| `style="background:u\72l('\68ttps://...')"` | NOT | NOT | NOT | asked |
| `<style>@\69mport "\68ttps://..."` | told | NOT | NOT | asked |
| `<meta http-equiv="refresh" http-equiv="x" content="0;url=/\host/a">` | told | NOT | NOT | asked |
| SVG `<set to="/\host/a">`, `<animate values=...>` | told | told | NOT | asked |
| `attributionsrc="/\host/a"`; a stylesheet as `data:image/png,@import...`; `mask`, `fill`, `filter`, `marker-end` with `url(/\host/a)` | told | mixed | NOT | nothing |

"Told" in the credits is often only because any such tag there makes the page's true citations be told. Least mend: name escapes in a style, and attributes other than the listed ones, beside the script limit in the test's words. Refusing every backslash is not a way out as it stands: `style.css` has two and `index.html` one.

**S2. The list's test cannot see a source added to a feature that shares its name with a stream.** `tests/test_credits.py`, `test_the_list_has_every_place...`: entries are kept by `id` alone, and the streams are read last, so they write over the features. Fifteen names are shared, among them `start-point`, `the-manacles`, `beachy-head`, `portland-race`, `alderney-race`, `carrick-road` and `chenal-du-four`. I put Trinity House into the feature `start-point`: NOT CAUGHT. Into `godrevy-island`: caught. OBSERVED. Least mend: join the words of the two entries, or key by file and name.

**S3. Jersey's terms can be read, and they are kinder than the note says.** `present-day-pages.md` and the list say "not read". The site answered me: https://www.gov.je/Pages/Terms.aspx allows its material to be reproduced free "for research, private study or for internal circulation within an organisation", and says that where it is republished or copied to others "the source of the material must be identified and the copyright status acknowledged". It stays on the list, as unclear. Least mend: put those words in the note and the list. The tab's "don't grant reuse, or couldn't be read" can stand. OBSERVED.

**S4. The condition is narrower than the owner's.** The tab, the notice, the clause and the notes say the use is to be resolved "if it [the game] ever is" sold. The owner said "If it ever goes commercial", and that this would probably be by selling content expansions and not the base game. In that very case the game would still be "free and not sold", and the sentence would not bind. Least mend: "to be resolved if it ever goes commercial."

## MAY

- **"Only single facts were taken"** is fair, though some Trinity House entries follow the page closely and hold more than a date or a height: `needles-cliff-light` ("often obscured by sea mists", where the page has "mists and fogs"), `casquets-lights`, `wolf-rock`. "Single facts" covers them; "such as the year a light was lit, its height or its position" undersells them. OBSERVED against the pages.
- **The Musée's words are out of the shipped files, not out of the repository:** `docs/dev/TuningNotes.md`, line 6752, still quotes "first fished using roe (salted cod eggs) with different types of nets".
- **Le Figaro's terms:** the note says they "forbid any extraction". The clause speaks of extraction that is "qualitativement ou quantitativement substantielle". Add "substantial".
- **eOceanic's row** should name the UK Hydrographic Office behind the three levels, as the builder offers.
- **EPSG** asks that IOGP's ownership be acknowledged. It is, in the note that ships, but not on the tab.
- **True credits still refused:** any with `u`, `abbr`, `hr`, `h5`, an image, `details` or `article` in the credits; an address as the words of a link; and an own path with a query (`/api/x?y=1`). None stands today. The failure then names the page's old citations and not the new tag, which would puzzle the next builder.
- **Not caught by any test I ran:** "Allow it" written for Trinity House in the list; "seven" streams made nine; "Leave has been given for these" added to the tab; "They will be replaced" added to the notice (the test looks for "to be replaced"); a source from the list added to a gauge or a fishing file (the list's own words say only features and streams are held).

## 1. The no-network test: NOT PASSED, for M1

I made 57 plants, each in the credits. Beyond the tables above:
- **Told, and the browser asked:** `embed`, `object`, `base` (then an own path), `meta refresh`, `video poster`, `input type=image`, an `iframe` with `srcdoc`, SVG `image`, `feImage` and `script`, `link` as stylesheet, preload and prefetch, a table's `background`, `url()` and `@import` in styles, odd casing, an unquoted `src`, two `src`, an `onerror` with a full address, a script in a `select`, an image in MathML, malformed tags, `</script x>`, `<?`.
- **Told, and the browser asked for nothing in the moment I gave it:** SVG `use`, `track`, `form`, `formaction`, `ping`, `preconnect`, `template`, `plaintext`, an `iframe` with `javascript:`.

**A true credit still stands** as plain words in a paragraph, any list, a definition list, a table with its head and caption, `code`, `cite`, `em`, and after a line break or a link to the game's own page. So the test can be passed without deleting citations. **A live link to a source's site is refused,** by design ("as words and never as a link", your nudge 350). I found no source that asks for one.

## 2. The sources

I read the pages behind the notes today. Figaro Nautisme refused me too (403).
- **Match the note's quotations:** Trinity House, the Lighthouse Directory, eOceanic, visitMyHarbour, bateaux.com, Ifremer, Wikimedia, the Armorique park, EPSG, and the Trust's "All Rights Reserved". Le Figaro's and Jersey's: see above.
- **On the tab or in the clause, and in the notice:** each source that does not grant the use is named. No leave or licence is claimed.
- **The list has fourteen rows,** as the builder counts. What rests on each agrees with the files: 21, 9 and 3 features, seven streams of eOceanic's, one of visitMyHarbour's, two of bateaux.com's, the Fromveur's two parts, three gauges.
- **A feature citing a listed source, but missing from the list: told,** but for S2. A listed feature struck out, or a whole row: told.
- **Speaking for the owner:** only S4. "Hobby project" stands in the list's note alone, as the owner's words.
- **Other sentences that promise more than the ruling:** none on the tab or in the notice. `puertos-del-estado.md`, line 21, and the list's Puertos row repeat the one you know. Softer: "not yet in that manifest" (tab, notice) and "Not every source is in the manifest yet" (`shown-and-carried.md`, line 43; `heights/LICENCE.md`, line 36) hint at an entry to come, and nothing more.

## 3. The clause's corrected words: true, as far as the entries tell

OBSERVED in the 1,963 features: 451 say they were moved. Of those, 28 went more than 800 m, and 15 more than 400 m to a shoal or head, so "mostly by one stated rule" holds. Three say "not checked against": two in `ligurian-sea.yaml`, of a sounding, and `pont-des-chats`, which says "a modern chart", not this one. "A few" is two, or three.

**Would the test fail if it stopped being so?** Mostly yes. Told: no entry unchecked; 25 unchecked; the moves made mostly long; none kept in place. Not told: an entry that says "unchecked" in other words. I did not prove that every entry which missed says so; that needs each checked against the tiles.

## 4. The Musée de la Pêche

Both quoted passages are gone from `data/fishing/biscay-north.yaml` and `channel-west.yaml`. What stays is fact in the project's own words: roe, nets, undecked boats, half of France's catch. The yields are marked judgement. See the MAY on `TuningNotes.md`. I did not read the museum's page.

## 5. The two tools

`build_charts.py`: the clause's words alone; the manifest carries the same. `bundle.py`: the comment on present-day pages, and the new paragraph. That paragraph is the tab's word for word, but for "don't" and "do not" and the like. It names no less than the tab. OBSERVED.

## Tests run

In my copy, `--slow`, `-p no:cacheprovider -o addopts=""`: `test_server` 63 passed, `test_credits` 25, `test_page_credits` 7, `test_downloads` 21. None failed.

## Not checked

- Your 1,037, the builder's long run, the whole suite, Windows and the cloud.
- The museum's page; EPSG's revision date; Figaro Nautisme's own terms.
- Browsers other than the Chromium here; Python other than 3.11.18.
- The demonstrations' part of the stage.

## Left and removed

Beside this file: `evade4.py`, `ev4b.py`, `fuzz4.py`, `plants5.py` and their `.txt` outputs, `tests6.txt`, `pages4/`. In `evade4.txt` a bare "told" may be the page's own citations; `ev4b.txt` separates them. In `plants5.txt`, the plant "no head judges heights by the land" proves nothing, since it reached only two files. Removed: my worktree `revCL/c4`. The stage is as I found it.
