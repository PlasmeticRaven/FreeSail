PASS WITH FINDINGS: the five commits do what was ruled and I found no must; four shoulds remain, the first being that `engage` by a name still falls on our own consort once the stranger who gave that name is gone.

Read at df2ef7bf (`claude/pkg-135-sea`) against 92170387; Linux, Python 3.13, 4 cores.

## In plain words

- Another ship's flag now reaches the page when the lookout has read it, and not before.
- The jump of the sun at sunset or at a clearing tells nobody anything new. Leave it as it is.
- A newer build's settings survive a keep, and a refused file is never overwritten in silence.
- A key put in the wrong part of the settings file can still show on the page and in the server's window.
- "Engage the Active" picks the stranger while she is there. When she is gone, it picks our own Active and fires into her.

## MUST

None.

## SHOULD

**S-1. An order given of a stranger falls back on our own ship.** OBSERVED. `freesail/world/lookout.py`, `sails_named` and `sail_known_as` with `stranger=True`.
- A cutter says she is the Active; our consort is the Active; both in sight: `engage`, `chase`, `lay her aboard` and `take possession` all take the cutter. Right.
- The cutter gone, the same words: `engage the Active on both sides` makes our consort the mark. In 400 seconds ten rounds were fired into her, and the log says every port will hold us pirates. The same with our prize the Hope. The answer names only "a brig-sloop of war", so the player is not warned.
- 92170387 does the same, so the commit did not make it. But the new rule teaches the player that the name means the stranger, and in smoke or at dusk she is the one who goes.
- **Least mend:** for these orders, a name that only a ship surely ours answers to is refused in words: "The Active is our own consort." Whoever means it can still name her by her kind.

**S-2. A key can reach the page, the window and the file by two roads.** OBSERVED, with a made-up string. `freesail/settings.py`.
- **As the name of a field or a section** this build does not know (`_no_key` looks only at values): the file is read, and the key is written back at a keep. As a section's name it is also said whole in the "does not know" line. New with 2b475d90 for the writing back; before, the file was refused.
- **On a line that is no YAML** (`_read_file`, line 586): the parser's words quote the line, so about the first thirty characters of the key are in the refusal. The words are older than this commit; the second button's answer is one more place they are shown.
- **Least mend:** `_no_key` looks at names too and says where, not what; and an unreadable file is told by its line and column alone.

**S-3. The page does not say that the copy holds the key.** OBSERVED in the words, by reading in the page. `_refused_words` and `save_settings`. A file refused for a key is copied whole, and stays. Both answers say only that the file is copied beside itself. **Least mend:** where the refusal was for a key, one sentence more: "The copy holds that key too: take it out, or delete the copy."

**S-4. No test holds her hoists to the lookout's reading.** OBSERVED. `tests/test_ships_in_sight.py`, `test_her_colours_are_served_when_the_lookout_has_made_them_out_and_not_before`. I served `hoists` at every distance, and it passed: no signal is flying in it, so the list is always empty. The test it replaced had the same hole. **Least mend:** a hoist flying on the cutter.

## MAY

- **An unknown field inside a list** (a model's `reach`) is read without a word and lost at a keep: `_unknown` does not look into lists. As before the commit.
- **The window's test** still passes a note left outside `ship.extra` (I put one on her motion). Every other road I tried is held.

## Your nine questions

**1. S-1, her colours: cured.** My cutter again, by her own distance:

| Distance | `made_out`, nation | On the page |
|---|---|---|
| 3,534 m | 2, britain | her ensign |
| 3,729 m | 1, none | nothing |
| 3,867 m | 1, none | nothing |
| 5,414 and 9,113 m | 1 and 0, none | nothing |
| 4,224 m, the glass on her | 2, britain | her ensign |
| 1,508 m, half past eleven at night | 3, france | her ensign |

By night the page has what the lookout has. That he reads a flag at eight cables in the dark is his own older rule, and not the view's.

**2. The sun's change: a step that tells nothing new.** OBSERVED, the account 20 miles out on eight bearings.
- **At sunset,** in June, -0.8 becomes between -0.6 and -1.3, where the sun itself moves 0.13. In December, -0.7 becomes between -0.5 and -1.2. The bearing moves a degree at most.
- **At a clearing,** by up to half a degree of altitude (54.4 to 54.9) and one of bearing. So the builder's sixtieth of a degree a mile holds, within the rounding.
- **What can be worked back.** The page has the account, so it can work the account's sun for itself at any minute. One clear snapshot therefore already gives the part of the error that lies along the sun's bearing:

| From | Miles wrong, middle and worst |
|---|---|
| one clear snapshot and the account, no step at all | 1.5 and 3.2 |
| the two snapshots about the step | 1.8 and 6.1 |

  The step is the worse of the two. What tells her place is the clear day's sun, which you ruled.
- **Your first thought, to hold the difference, would be worse.** A held difference is served all through the dark. Kept whole, an hour of it averages out to 0.25 miles in the middle and 0.7 at worst; kept to a tenth, 2.2 and 5.6. And the step still comes at the clearing.
- **Smallest change that closes it: none is needed for the step.** The one thing that would close the clear day too is the account's sun at every hour, for the owner to weigh. The price: a sun drawn wrong by the account's error, a third of a degree at twenty miles.
- **One ship's sun given to another: no more.** It is kept with each hull, and the test fails when it is not. Two checkpoints from the trunk of my first reading load, and give each ship her own.

**3. S-4, her roll: cured.** Worked as she floats, the test fails. The test floods her with twenty tons and her served period stands. Her heel is served as it is, so a list shows, as it would to an eye.

**4. The settings: as told, but for S-2 and S-3.** Tried with thirteen files.
- An unknown section, a door and fields of a door, the game and the view: each named in the word, and each written back as found.
- A refused file was untouched without the second button in all seven cases: a key in a value (in a door, and in an unknown section), a pace, a list, no text, no YAML, and a section of the wrong kind.
- **The copy** is beside the old file, `settings-2026-12-22-145129.yaml`, the same bytes and the same permissions.
- **A key as a value** reached no words and no file but its own copy. I read the road and saw no log and no save that takes these words.

**5. The clew: right.** The rule reads the sail's own cut (`deck + cut[3][1]`, `client/projection.js`) and no name. No Python of the engine reads that file. Without the floor both polacres fail; with it 0.3 m too high both fail.

**6. The turned-round names: I would pass it, with S-1.**
- **While both are in sight, either harm is avoided:** guns, chase and boarding go to the stranger; the prize's own orders go to our prize.
- **The stranger struck:** `engage` is refused in words and does not pass to our ship. Good.
- **Our own prize boarded:** not while the stranger is by. Once she is gone the name is our prize's again: `take possession` is refused, "The Hope is a prize already", but `chase` and `lay her aboard` would run her down.
- **The private signals:** made to the stranger, as a challenge is meant to be. She sees no more of it than any ship that is challenged. INFERRED: no table was aboard in my scene.
- **`fire` and "a shot across her bows"** read no name. They go by the mark, so a name after them is passed over in silence.
- **Refusals:** 348 orders, by the given name, by key and by "the brig", from the deck and from the boat, to a liar with a captain and to one without. None told her true name, in words or data.

**7. The mended tests.**

| Test | Before | Now | Lost? |
|---|---|---|---|
| the sun by night | one value by night; the evening's twilight as it truly stands | one value by night | the twilight half, turned round by your ruling and held by the next |
| the hidden sun | one sun over a square of two degrees | the account's sun, with no edge at 50 N | no; the squares are gone |
| lines and flags | flags within 4,000 m | lines by distance; flags by `made_out` | no; the hoists were never held (S-4) |
| her roll | to the half second, near the true | the same, and as built with water in her | no |
| the window | log, save, place, streams | and the notes in every crewed ship | no |
| the sun drawn | the easing and the loop, by a live page's pace | the same, by the page's clock turned by hand and by one standing snapshot | no |

**The sun drawn, as one of its two readers: I pass it.** I read it whole. The old told easing by counting suns; the new holds each step's size, which is stronger. It fails on a sun eased past the served, one in three steps, one eased twice as fast and then still, and one whose bearing alone jumps. It passes here.

**My plants, 22 that tell something:**

| Planted | |
|---|---|
| flags at 4,000 m; the roll as she floats | caught |
| **hoists at any distance** | **passed (S-4)** |
| the true sun by twilight; the weather not heeded; one sun for every hull; the account's longitude dropped; the difference held; night from 18 degrees | caught |
| the guns' turn-about taken out | caught |
| a note in `ship.extra` | caught |
| **a note on her motion** | **passed (a may)** |
| the unknown not written back; a refused file written over; no copy made; a key let by in what is passed over | caught |
| the clew's floor gone; the floor too high | caught |
| the sun drawn, four as above | caught |

Six of these are the builder's own as I read its lists: the 4,000 m, the longitude, one sun for all, the roll as she floats, the sun in three steps, and no copy.

**8. No pin moved: so,** by reading every line taken out of the tests. No digest and no count of a day's lines has changed. The loop's old bound of three frames is gone, and the tuning notes have it old beside new.

**9. Served words:** `tests/test_in_world.py` passes. A search of every added line found no model's name and no machine's path.

## What I ran

- With their slow tests: `test_ships_in_sight`, `test_sun`, `test_settings`, `test_sail_keys_ours`, `test_window_and_never_a_hand`, `test_in_world`, `test_ship_gl_lateen`: 236 passed. The sun drawn: passed.

## Not checked

- The guard's six commits; I tripped over nothing there.
- The settings' second button in a browser by my own hand (its tests ran, and fail when the rule is broken).
- The xebec; the clew by eye; the other keys' files; the figure of 1,599 orders.
- The sun drawn on a loaded machine; the old test beside the new under my own plants.
- The whole suite; the moved long days; Python 3.11; Windows.
