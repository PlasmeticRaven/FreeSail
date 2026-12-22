PASS WITH FINDINGS: my four shoulds and two mays are built and hold, mend (a) draws the four marks of Bas as it says, and I found no must; two shoulds remain, the first being that by Falmouth and Plymouth 225 more far cells are drawn as dry land at high water over ground that covers.

Read at 205d677b (`claude/pkg-135-sea`), its commits d2a45f83 and b220cbe9; Linux, Python 3.13, 4 cores.

## In plain words

- Our own ship can no longer be engaged, chased or boarded by her name. By her key on the page she still can.
- No key I put in the settings file reached the page or was written back, but for one odd case.
- In the channel of Bas all four marks are drawn where they should be, near and far, and the Roche Piguet goes under with the tide.
- About Falmouth and Plymouth the view still shows some low banks as land from beyond two kilometres when the tide is over them. They vanish as she comes close. This is older than this commit.

## MUST

None.

## SHOULD

**S-1. Banks that cover are drawn dry from afar, 225 cells of them.** OBSERVED. `freesail/api/viewer_coast.py`, `_read_block`. Older than mend (a), from step 7; the mend cures its like in the twelve cells only.
- **What:** the mend asks the finest ground only of cells whose centre is no land (`missed`). In 225 more the centre is land on the chart at 1.6 m, so they are not `missed`; the 3-second layer holds 6.1 or 6.2 m for them; and the highest tide there is 5.7 to 5.8 m. So they stand dry at every tide.
- **Seen:** at 50.0971 N 5.1529 W, at the highest tide: from 800 m, open water on every placing I tried; from 3,000 m, land 6.1 m high on every one.
- **Where:** 110 about Falmouth and up the Fal, 115 about Plymouth. **None by Bas:** the nearest is 93 miles from the English Castle. No other place in the region has one.
- **Why it matters:** it is the very thing the builder's (i) says the mend avoids, in the waters where seven shipped scenarios begin. It moves no game and strikes no keel: it is the picture alone.
- **Least mend:** ask the same of every cell the layer holds, and not of `missed` alone: where the finest ground within it lies under the highest tide of the place and the layer's height above it, leave the height out, as the near ring's reader does already. Not simply "finest lower than the layer": that is so of 131,429 cells, most of them true hills.

**S-2. `engage`, by our own ship's key, still aims at her.** OBSERVED. `freesail/orders/gunnery.py`, `_mark`; `freesail/world/lookout.py`, `ours_so_called`.
- With only our consort in sight, `engage sail-4426d036 on both sides` makes her the mark; `chase` and `lay her aboard` by her key go to her too. The door turns the key into "the brig", and by her kind she may be named.
- The builder says so in section 19. But a key is no kind: it is hers alone, it is how a page and a station name a sail, and the player is told only "a brig-sloop of war".
- **Least mend:** at the door, a key of a ship surely ours is refused for these three in the same words as her name.

## MAY

- **`chase`, `chase her` and `lay her aboard` with no name** take the nearest sail, our consort where she is the only one. `engage her` is refused: "There is no enemy in sight to engage". The other two could say the same. Not of this commit.
- **A key inside a longer value** is not seen as one, and a refusal that quotes the value shows it: `pace: 'x KEY'` gives "not 'x KEY'". Contrived. The refusals could name the field and not quote.
- **A file that is no YAML** may hold a key too, and its answers do not say that the copy may.

## Your eight questions

**1. S-1, by name: cured.** Through the page, and for the name and the id through the console too.

| | The stranger by | The stranger gone |
|---|---|---|
| `engage`, `chase`, `lay her aboard`: the Active | the stranger | refused: "The Active is our own consort." |
| "Active", "ACTIVE", "the Active on the larboard bow", "ahead", "bearing E by S" | not tried | refused, the same words |
| "the brig Active", "HMS Active", "our consort", "the tender" | not tried | refused; nothing aimed or steered |
| her id at the console | not tried | refused, the same words |
| her key | not tried | **goes to her (S-2)** |
| "the brig", "the sloop of war" | not tried | goes to her, as ruled |

- **Does it stop a right order?** A friend who has only hailed: all three go to her. Our prize retaken: she is ours no longer, and is not refused as ours; her name is then nobody's that the deck knows, so she is ordered by her kind. A consort taken by an enemy: no longer ours; there the stranger was in sight and the order went to the stranger.
- **A consort who has struck and is not yet taken** is still "our own consort", and refused.
- **A friend by the private signal:** by reading (`_ours`) not one of ours, so not refused. My scene did not make one: she was still known by her hail.
- **Shipped orders and pinned days:** my search of `data/` finds `chase the sail`, by kind, in three regatta files, and none by a ship's name. I did not search the pinned days.

**2. S-2, the key's shape: cured.** Twenty-one files of my own. As a section's or a field's name, in a list, in a block, and on a line that is no YAML: told by its place alone, in the reading, the refusal and the answer after. Nothing of it was written back, but inside a longer value (the second may). The credential store's own key is found in a name and in a value.

**3. S-3 and S-4: cured.** The sentence ends both answers for a key, and no other refusal of mine had it. `hoists` served at any distance now fails the test at 19.8 and at 30 cables.

**4. The mays: taken.** A model's `reach` is named and kept with its model. A note on her motion fails the window's test.

**5. The four old tests.**

| Test | Since | Why unseen | The mend | Protects the same? |
|---|---|---|---|---|
| the pilot in thick weather (`test_ports.py`) | the sun's must, 54430bbf | slow, and in no file the builder ran | its stand-in weather has words: thick, fog | yes, every assertion stands |
| the cask in the haze (`test_practice_lookout.py`) | the same | fast, but not run by the builder | words: thick, haze | yes |
| who reads a hull's shape (`test_hull_form.py`) | b7058bf8 | the same | the one table `DRAWN` let by, in that one module | yes: a shape key read elsewhere in that module still fails it |
| truth 7-840 (`test_one_arithmetic.py`) | step 7, 801bf072 | the same | in the code: a square root for numpy's `hypot`; the test untouched | yes: `hypot` put back fails it |

- The first two fail at df2ef7bf, with the error the builder gives; I ran them there. The other two's dates are the builder's. None was skipped for want of a browser: they need none.
- **The served coast is unchanged, to the byte:** 180 views of 180, over both regions, grids, tides, heights of eye and reaches of my own. The two ways differ at one point in six, by 7 millionths of a millionth of a metre at most.

**6. Mend (a).**
- **Her place: told no more closely.** INFERRED. The added cells come from the same layer on the same rows as the land beside them, laid on the same salted grid.
- **The twelve and the eight:** I found the same twenty cells for myself, twelve that cover and eight that stand above every tide. The eight are drawn on all of twelve placings, wet and dry. Over the twelve the far cell is still drawn at high water on some placings, but on as many before the mend as after, in the six I compared: that is their neighbours, some of them S-1's. **The mend itself draws none of them dry.**
- **The two tests** fail with the mend out (three cases of four; close to, the near ring never needed it). With the layer's height taken as it stands, the second fails.
- **The four marks,** sixteen placings of the grid each, the Castle on 088:

| Mark | Two miles | A mile | Three cables |
|---|---|---|---|
| the English Castle | 17.6 m | 18.5 to 25.6 | 18.5 to 25.6 |
| the Isle Verte | 9.9 to 10.0 | 9.9 to 10.4 | 9.9 to 10.4 |
| the Pierre Blanche | 9.9 | 9.9 | 9.9 |
| the Roche Piguet, tide at 0.87 and 4.5 m | 4.7 to 6.7 | 4.8 to 5.8 | 4.9 to 5.9 |
| the Roche Piguet, tide at 6.7 and 9.32 m | open water | open water | open water |

  Every figure is on all sixteen placings, and the first three marks are the same at the lowest tide as at the highest. With the Castle on 076 at two miles, the same.
- **For the owner's eye:** I looked at one of the four pictures, a mile off at 6.7 m of tide. The Castle stands clear, the Pierre Blanche is a low thin island, and the Isle Verte lies close before the shore and nearly of its colour.

**7. Pins: none moved** in these two commits, by reading every line taken out of the tests.

**8. Served words:** `tests/test_in_world.py` passes. No model's name and no machine's path in the lines added by the two commits and by the report's.

## Planted, one at a time

| Fault | |
|---|---|
| a ship surely ours no longer refused | caught, 5 |
| `hoists` at any distance | caught, 2 |
| a note on her motion | caught |
| the names of fields and sections not searched | caught, 7 |
| mend (a) out | caught, 3 |
| the layer's height taken as it stands | caught, 1 |
| numpy's `hypot` back | caught |
| a shape key read in `viewer_ships` outside its table | caught |

## What I ran

- With their slow tests: `test_settings`, `test_coast_in_sight`, `test_ships_in_sight`, `test_sail_keys_ours`, `test_window_and_never_a_hand`, `test_in_world`: 236 passed. The four old tests: passed.

## Not checked

- The guard's commit; the chart's merge, its data and its pins; the whole suite; the long days.
- The Mediterranean's 9,104 cells for S-1's like: I counted channel-west alone.
- Three of the four pictures, and the view itself by eye in a browser.
- The settings in a browser by my own hand; Python 3.11; Windows.
