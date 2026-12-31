# VERDICT-45: 8d83fdec (`claude/ships-calm-roll`), the drawn roll in a calm

**PASS on 8d83fdec167d1e1a1e9269c4e3c804d4bad9e986. No must.** Read 31 December 2026, on Python 3.11.18 and headless Chromium. One thing for the owner before it merges: **the drawn roll is now less than the engine's in every short sea, not only in a calm**, and more so than the builder's 6.37 against 6.67 says.

## 1. Where the picture parts from the engine
The engine keeps one figure for her roll, the height of her heavier swings, and no moment of a swing. The trunk's page makes the swings and scales them to that figure. This one then takes from each wave what her beam spans, so the shorter the wave the less she rolls. Measured by the engine's own `Motion` and the served sea, in degrees, by the engine's own measure (TRIED, both trees, twenty minutes each).

The 36-gun frigate:

| Sea | | Engine | Trunk draws | Now drawn |
|---|---|---|---|---|
| the owner's calm | beam on | 0.65 | 0.65 | 0.21 |
| | head on | 0.36 | 0.36 | 0.11 |
| wind sea 1.0 m ("moderate") | beam on | 2.74 | 2.73 | **1.51** |
| | head on | 0.82 | 0.82 | 0.54 |
| wind sea 1.5 m, swell 1.2 m | beam on | 5.13 | 5.16 | **3.84** |
| | head on | 2.89 | 2.89 | 2.36 |
| wind sea 2.5 m, swell 1.0 m | beam on | 10.53 | 10.68 | 9.44 |
| gale, 5 m | beam on | 22.97 | 24.11 | 22.31 |
| | head on | 6.89 | 6.91 | 6.76 |

- **Why the builder's figure is smaller.** 6.37 against 6.67 is the new test's sea, a 1.0 m wind sea of 5.0 s and a swell of 1.2 m and 8.0 s. The engine gives those heights 4.0 s and 6.6 s (`world/sea.py:89`), and shorter waves lose more. The figure is true of its own sea and not of the engine's moderate seas.
- **Other ships, beam on, wind sea 1.0 m:** brig 4.07, now 2.87; cutter 18.3, now 12.3; smack 22.7, now 15.9; seventy-four 1.79, now 0.80.

## 2. Can the words now disagree with the picture?
**The words for her motion: yes, by one step, in narrow bands.** They are the engine's ("rolling easily" from 3 degrees, "rolling" from 6, "rolling heavily" from 12). Beam on, the picture shows one step less: the frigate at a wind sea of about 1.2 m and again at 1.8 m; the brig at 0.8 to 1.0, 1.4 and 2.0 m; the cutter at 0.6 and 0.8 m. Never two steps in what I tried on these three. Sea, heave and heel are drawn as before.

**The firing: no.** The gun's moment is the engine's: the round is fired, counted and logged at its served second, and its scatter reads the engine's roll. The page only draws it later, at her next roll of the name ordered, as on the trunk. Nothing goes back from the page, so no round can be fired, held or hit otherwise. The drawn wait is much as it was: frigate beam on in 1.5 m and swell, 3.5 s at the mean against 2.9 (longest 11.3 against 6.8); in a gale the same. A round that finds no such roll is drawn at its own second, as before: 2 in 80 against none there.

## 3. Outside `client/` (READ)
Nothing moved but `client/shipgl.js` and `tests/test_seaway.py`. The physics are untouched.

## 4. The browser's tests (TRIED)
The seaway, the picture, the painter, the page's keys, credits and hidden-page tests, the id-leak doors and every `test_ship_gl*.py`, 21 files whole, slow in, two workers: **439 passed, 1 skipped** (a pace test that will not run beside workers; run alone after, it passed).

## 5. Plants (TRIED), against the four cases of `test_seaway.py` on her roll

| Fault | Red |
|---|---|
| a named roll judged by the engine's figure again (the first commit's fault) | both tests of the named roll |
| the beam not read (the trunk's roll) | the calm |
| the beam share more than trebled | the moderate sea; the page's round |
| the share taken before the scale, so scaled back | the calm |
| the wave's direction taken in (the form the owner saw) | the calm |
| a named roll found two periods late | both tests of the named roll |
| the roll drawn at half | the moderate sea; the named roll |
| a named roll of any size taken | none: see the edges |

## 6. No sea, and at anchor (TRIED, the page itself, `tender.yaml` with her anchor down)
- No sea at all: nothing drawn moving, roll and heave 0, "easy"; the same on both trees.
- At anchor in the scenario's own sea, near head on: engine 0.89, trunk 0.88, now 0.36.
- At anchor in a 1 m swell laid on her: beam on, greatest in a minute 2.75 against the trunk's 2.93; ahead 1.34. A 1 m swell is long beside her, so she rolls to it nearly as before. No page errors.

## EDGES (hold nothing)
- The comments still say her heavier swings are the engine's served roll (`client/shipgl.js:3480`, `client/scene.js:90`): no longer so in a short sea.
- Her beam is taken as 0.27 of her length: right for the frigate (11.3 for 11.7 m), short for the cutter (4.1 for 5.8) and smack (3.3 for 4.3), which are steadied less than their own beams would.
- No test holds the least size of a named roll (`ROLL_NAMED_SHARE`): taken to nothing, all pass.
- The pictures given to models are drawn by the same code and change with it.

**Not checked:** `tests/test_harbour.py` and the other files whose browser tests are not of the view; the whole suite; any browser but Chromium; a fight played through at the page.

Probes: `reader/probes/p46/`.
