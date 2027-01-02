# Report: the join of the three, the captain's last course, the captain coming in, and the sailing of a cast

*The chart session, 2 January 2027, by the lead's order. One line above the trunk at 62f65e247 (the twentieth merge; first named above aa2c68df7, the sixteenth) that holds, each merged by its hash and whole:*

| Hash | Whose | Carried faults | Its own report |
|---|---|---|---|
| 723e4c131, with the officer's reader's four shoulds above it (d7e9ca98) | the chart session | 571, 650 | `Report-CarriedFault571.md` |
| e917538f5 | package 134 | 500, 567, 569, 599, 602, 614, 629 | `Report-CarriedFaults500-567-599-602.md` and the four it names |
| 5effe8227 | the ships session | 613, 617, 618 | `docs/dev/TuningNotes.md`, three sections |

**Its successor, the same day:** 8d12749ec was named first. This is that, with the officer's reader's one must mended ("A gybe is the helm's too", below) and the trunk taken in at its twentieth merge (package 154's sight across land, the frigate's rigging, the tow, a boat's landing at the quay). The readers' delta is that one condition in `_water_for_her`, its test, and the pinned days that both the trunk and the join had moved ("Laid again above the twentieth merge", below).

Nothing of carried fault 663 or of standard case 7's bundle is in it. It was made above 44a10808d and has taken the trunk in three times since, with no change of its own but where the sweeps meet it (below). The physics and the trim are as those lines have them. **Why together:** the ships session sailed the long passage's last day 24 times on each tree from places a few metres apart. Lost: 6 on the older trunk, 20 with the sailing fixes alone, none with package 134's alone, none with the two. A ship that sails
better stands on to the rock sooner, where the captain does not see to it.

## The one place of the code where they meet

`_judge_course` in `freesail/orders/navigation.py`: a course is shaped that she must be worn for, and there is no room to wear. 650 and 599 each had an answer. In order:

1. **She can be put about by the head, has three knots, and the course has no less water than she has by the wind: she is** (599). A tack that waits already has the course, and is not belayed for it. The question of the water is the join's own (below).
2. **By the wind on her own tack she would be on the shoal: she is given the nearest course with water for her instead,** and is told how far off the shoal is and how much water she has (650). Nothing is held behind it.
3. **Else, if a tack is a way round for her, the course is held** till she has the way to stay, and she is kept by the wind meanwhile (599).
4. **Else it is refused her,** and she is kept by the wind to claw off: a ship who has missed stays for it or is like to, and one that would be put about on to a shoal (571's `refused`).

Package 134's builder proposed the same from reading, but that a ship like to miss stays should claw off before 2 is asked. She wants 650's course the most of any, and had it in 723e4c131 as the officer's reader passed it.

**Not put about by the head on to the land she had no room to wear over (599's own weakness, found here by truth 7-499).** Off Port Mahon at six in the morning the frigate's book shapes W for the channel between the islands. The line crosses the Isle Ayre, a mile under her lee, so there is no room to wear. On the trunk, with 571 and 650, and with the sailing fixes she is kept by the wind, drops the island, and is given the course an hour later. With 599 she was put about for it by the head, and took the ground on the island: at 5,799 s on package 134's line by itself, at 5,351 s on the join. Now the course is asked for its water before she is put about, by the same chart, tide and reach as 650's. With less than she has by the wind, she claws off as before, and is told: "by the head for it she would be on the shoal in a mile". `test_no_room_to_wear.py` sails it both ways. On the 108 games below it changes none.

**The course with water is looked at anew (650's own weakness, found here).** With 613 a ship pays off and gathers way sooner. In Carrick Road, 14 June, ten in the morning, the wind NE, a frigate given SSE "with 2 miles of water" ran on for three minutes while her hands were at the anchor, and the ebb set her across the Black Rock. Two things are changed in `_water_for_her`:

- a course is looked at **along the way she makes good with the tide her master allows,** at three knots and at six;
- one that the helm alone takes her to is looked at **from where she is,** and only one she must be worn for from where a wear will have left her. (As first named, 8d12749ec, this was so of a course on the tack she is on and not of one she gybes for: below.)

**The owner's road out, counted:** the frigate in Carrick Road and in Plymouth Sound, 14 June at ten, twelve knots, six winds from NW round to ENE, `get under way` and the starboard tack by name, and three, four and five and a half minutes after aweigh `shape a course` for Ushant or for Plymouth; fifty minutes more. 108 games.

| | the trunk, 44a10808d | 571 and 650 alone | the three, 650 as it was | the three, as named |
|---|---|---|---|---|
| ashore | 82 | 30 | 44 | **38** |
| Carrick Road, of 72 | 64 | 30 | 44 | 38 |
| the Sound, of 36 | 18 | 0 | 0 | 0 |

Game by game, 52 that the trunk puts ashore are brought out, 30 go ashore on both, 18 on neither, and **eight that the trunk brings out are lost.** They are four scenes, each met by both first orders: in Carrick Road, the wind NNW, Ushant shaped for at three, four and five and a half minutes, on the Black Rock 16 to 18 minutes after; and the wind N, Plymouth at five and a half minutes, on the mud after 20.

**What is left of it is carried fault 675, and is taken first above this join,** by the lead's ruling: she has mostly paid off so soon that the helm lays the course shaped, and she is steered for it as ordered. The eight are all of that shape. She is not steered so in silence: the answer to the order says "the line crosses the Black Rock and the Manacles", or "passes the Black Rock within a cable", and the lookout hails the rock at eight cables, at five and at two, the first fourteen minutes before she strikes. These games give no order after the course, so they count a captain who hears none of it. That the master warns of such a line and does not turn her from it was the design of milestone 5 (`docs/dev/M5-WorkPackages.md`, the captain's chart in his hands), and 675 has to settle with it.

**The officer's reader's shores,** a ship by the wind near a lee shore and one course shaped, by lot: 33 games of 240 come to this judgement. Ashore within the hour: 13 on 571 and 650 alone, 14 on the join, 12 of them the same.

**A gybe is the helm's too (the officer's reader's must on 8d12749ec, 2 January).** A merchant brig off the Gull rock, the wind NW at thirty knots, her topsails ordered and none set yet, asks for Falmouth. By the wind she would be on the shoal in half a mile, and she was given S by W "with 2 miles of water for her", gybed for it by the helm, and was on the rock in 241 seconds; the trunk kept her by the wind and she struck at 2,731. With no square sail set she does not wear, and goes from where she is, but the water was looked for from four cables away. Now it is looked for from where she is. She is given SE, and is afloat an hour on. The reader's 27 games there (nine rigs and sails, three times of asking): of the 13 given a course so, 13 ashore in 241 to 421 seconds as named, **one now** (a tartane already close in, at 301 s; 361 as named). `test_no_room_to_wear.py` sails the brig and a cutter.

*The search for the like:* `_water_for_her` is the only place in the game that looks for water from anywhere but where she is; what follows a course shaped (carried fault 675) asks by it, and is mended with it. The one other way round in it that is not a wear is a tack, put about by the head from nearly where she is, and looked at from the wear's place too. Looked at from her own place and from two cables on, the lesser taken, it changed none of the 129 games tried (the Gull rock's, 33 fore-and-afters', 69 of the tide), and it is left.

*What else the mend moves:* nothing found. The reader's own lots, 33 games of fore-and-afters, 69 at all hours of the tide and 31 of three hours with a rules' captain, are the same game for game with it and without, 45 ashore of the 133, but one, a merchant brig's, who goes another way and is afloat on both.

## Where the sweeps meet it

Three files: `evolutions/scripts.py`, `orders/navigation.py`, `orders/verbs.py`. In `GetUnderWayScript` the three places are as the sweeps' own report asks (its old line, c33ae0fff): the course she fills on is the closest she is steered, nothing is said of the water on her tack, and she is not brought to by her helm, where her sweeps steer her. Four settled here, and no test of either line shows them:

- a course given while she is going about or wearing waits for her to come round (571), and is not held for her sweeps;
- one refused her for want of room is none of hers (571), and is not kept for her sweeps;
- a later course, by every door, lets go the one kept for her sweeps as it does the one held for way;
- the course a captain asks of a chase without ordering it (567) is the one she would be steered, at her sweeps in a calm too.

## Tests turned, old beside new

| Test | What it protects | Old | New |
|---|---|---|---|
| `test_queued_wear.py`, the scene of `_weighed` and its fifteen or so tests | the last course given is the one she is left steering | the wind at N, `get under way`, the first order four minutes after aweigh | the wind at NNE, the starboard tack by its name, three minutes and a half: with 613 and 617 the helm lays the course by then, and no wear waits |
| the same, the course refused | it belays nothing | the frigate as she is | a ship like to miss stays, the only one still refused; the assertion unchanged |
| the same, NEW | a course held for want of room is the last given: the wear before it is belayed, and she is put about for it | | |
| the same, a course shaped as she weighs | she can stand out on what she is given | winds N, NNE, NE | NNE, NE, ENE, two of them games lost to the ebb before the mend; for Plymouth in a wind at N the helm lays it, and she is not worn |
| the same, out of Plymouth Sound | she is not put ashore by a course shaped | four minutes after aweigh, both given the course itself | the brig, who has three knots, is put about for it by the head |
| `test_no_room_to_wear.py`, the schooner in Carrick Road | she is not carried on to the shore | one tack, and out by the mark | sailed twice: with water for her by the wind, as it was; and by the chart's own water, where she is given SSE, runs out at three knots and a half, **is never put about,** and is out by the mark |

| `test_known_truths.py`, 7-341, the frigate among the Molène islands | she is never worn on to the land | ten in the evening | one in the morning, at slack water, every assertion as it was; and at ten, when six knots of flood set her on to the rocks, she is given a course with more water by the helm and is not worn then either. Sailed both ways at that hour she is aground in 14 and in 15 minutes |
| `test_replies_placed.py`, a fight saved in the middle | the same people hurt by every road | saved at 1500 | at 1430: she strikes at 1440 at the seed where the fight is had |
| the same, 7-905f | a sleeper falls asleep in the replay where he did in play | seven hours of sleep in the first action, to 1680 | six, to 1560: the first broadside is at 960 |
| `test_taken_captains_seat.py`, the taken model's door, and `test_seat_on_another_ship_replays.py`, an order sent after a whole minute | she is told through it that she is taken; the order is not given before the look | the scenario's own seed, 7, where no broadside is fired now | the seed of its sister scenes, 11 |
| `test_sail_by_name.py`, the dusk fight `fe` | the enemy is had by every way of naming her | seed 7, where the two are now in sight by turns and never together | seed 2, both in sight from the 47th minute |

## Pinned days that moved, laid once

Each was sailed on this line above the trunk 587809b65, and the whole of them again above aa2c68df7, by the seed and the hours of its test. "Old" is that trunk's own pin. The tests' comments have the whole of each.

| Day | Old | New | Why the new is truer |
|---|---|---|---|
| the tideway, 7-923, the captain by the rules | aground at 2 h 07 m, and there to the limit | never aground; at anchor within Falmouth's mouth at 6 h 16 m | 650: her first course was refused her, and she was kept by the wind towards the land. 569: he fixes his place in time. Joined, she is off the harbour two hours sooner than with 569 alone, where she was lost on the Black Rock, and goes by it with 518 metres to spare |
| the long passage, 7-923 | not finished, aground | not finished, **never aground**: at anchor two leagues below Lisbon, waiting for a flood by daylight | 500, 569 and the sailing fixes together: the week ended under São Julião. The same at the three salts of `tools/last_place.py`: at anchor in the same road, 7.1 to 7.9 miles to go, never aground |
| the gale off Ushant, 7-923: the share of the day on her station | 0.866 | 0.953 | 567: told of Ushant a mile ahead, he takes its bearing at once |
| the station gale, a captain's trial | 1,752 lines; on passage at 28,560 | 1,455; at 30,780 | the same; she is aback 28 times for 70. 567's day line for line, with one line of 571's in it |
| the lee shore, a captain's trial | 1,594 lines | 1,596 | 571: boxed off, she is given the course shaped while she waited, and is told so |
| the merchant in thick weather, and 7-923's landfall in haze, which is the same day | 430 lines, in port at 12,900 | 522, at 13,680 | 569, 602, 614: brought to for the deep-sea lead, he waits for that cast and not for any |
| the errand, 7-923, a scripted captain: the first day within the ground | 0.77 | 0.82 | 599: the one course he orders is given her. His drill then leaves her to stand on, as it did |
| the equal fight, 7-923: hits | 27 | 26 | 571: the chase he orders while she is being put about is given her as she comes round. It was lost, and she stood away from the enemy |
| the naval cruise | 2,194 lines | 2,237 | 613 and 618: she gathers way sooner and is not taken aback. 571: a tack she had waited for, no longer wanted, is not begun; with 618 alone she was put about for it and missed stays |
| the merchant passage | 3,143 lines | 3,144 | 571: gybed by the helm, she is told that her head sheets are to windward |
| the schooner on an intent alone | 2,104 lines; the tin not sold in the 36 hours | 2,173; sold at 129,420 | 500 and 569 |
| the first action, the truths of the privateer's strike | 101 minutes after the first shot | 65, at the same seed and in the same bands | 571: the course of her chase, given the King's cutter while she was in stays, was lost, and is hers as she comes round |
| the squadron's truth of the far and the near | seed 7 | seed 3, its bound the same | 569: the cutter that does not always drop back to her station, told and not mended (seeds 4 and 5 passed it on the trunk) |
| Bona with all hands called, 7-519 | seed 7, lets go in ten fathoms and a half | **asked at seed 3:** ten fathoms, 1,307 s after the call, the bounds of seven fathoms and 1,366 s as they were | 571: at seed 7 she is spared a wear for a course given up, and the wear back, comes in twelve minutes sooner and on the shoaler side |


**Bona at seed 7 was called "that seed's track and no trend" here, and that was wrong.** The chart's reader sailed her at more seeds: she took the ground on this join at 8, 10 and 11, and at none of those on the trunk. Two faults of her own book, and its mend, are in "Bona's book" below.

### Where package 154 meets it

**A chase shut in behind the land, and a rock ahead.** Package 154 keeps a chase that the land hides: her captain stands on and looks for her to open, and an order to give chase meanwhile is refused. 567 (package 134) has him steer clear of a rock cried close ahead and then take his business up again. Together they lost the chase: off the Lizard, `test_close_ahead.py`'s frigate steered off the Stags with the brig hidden, gave chase at once, was refused, and never gave it again till her book's next turn, half an hour on, though the brig had opened meanwhile. Two lines in `Captain._bound_to` and `_stands_off`: a chase behind the land is where she would be by 154's own reckoning, and he goes on standing off till she opens or is lost. Now he gives chase in the minute that she opens. Neither tree puts the frigate ashore. The scene itself has moved: seeing the brig's topsails over the land, he chases her eighteen minutes sooner and along the shore, and steers off at the cry "close ahead", three cables from the Stags, where the first cry, at seven, found his course going clear of them. The test says so.

**A truth that counted the day's sails (7-621).** It holds that every sail hailed while the captain is below is sent down to the captain, and asked at least eight minutes of hails of the day itself. With the land hiding sails, and Mr Bowen's passage at other minutes, the day out of Falmouth brings four where the trunk's brings ten, and GitHub's check of 20ecb4580 was red by it. Five single sails are now put in her sight by hand, as the two alike were already, so that what it asks of every hail is asked of as many as before, whatever the day brings.

### Laid again above the twentieth merge

Package 154 and this join each moved these days, the one in the lookout's lines of sails behind the land, the other in how she sails. Each was sailed whole on the two together:

| Day | The trunk | The join as first named | The two |
|---|---|---|---|
| the merchant passage: lines; digest | 3,146; `2657ed1c316e7c06` | 3,144; `ba419436dbd60e67` | 3,147; `2bf763f0d7385661` |
| the same under the scripted captain, truth 78: digest | `c1b2f9ec4f967a4f` | `a6408223f31c1a4e` | `c590c31c861dfa68` |
| the schooner on an intent alone | 2,107; `fb03b7c19be06a8b` | 2,173; `f1ca00b232ceaffc` | 2,175; `363ab89ac555f600` |
| the naval cruise | 2,193; `aede08d46609ed01` | 2,237; `22957759f8085c6b` | 2,240; `7fa105db5463315b` |
| the brig spoken; out of sight | 108,093 s; 112,020 | 107,784; 118,320 | 107,815; 118,260 |
| the cruise's end | 48.6114 N 5.6797 W | 48.7027 N 5.6386 W | 48.7022 N 5.6390 W |

Laid line by line beside the join's: **in the merchant's and the schooner's days nothing differs but the lookout's lines** of cutters that pass behind the land ("is shut in behind the land" for "is out of sight", or their topsails seen over it), and one report of such a cutter to the captain. In the cruise it is the same to 104,400 s. There a sail first called four leagues off is called three, the lookout's judgement of distance being drawn anew after one sighting fewer, and the chase is led by a degree the other way: the brig is spoken half a minute later. Package 154 by itself moved the trunk's cruise so, at the same place.

## Bona's book (the chart's reader's must on the join, 2 January)

The demonstration passage from Port Mahon to Bona is sailed by a book of orders, `data/scenarios/bona.orders`, and no captain. Nothing of the steering code is changed for this, and nothing of the join. The book had faults of its own, all the trunk's, and the join's ship comes to the land at another hour and by another track:

- **A gap off Cape de Garde.** An hourly order shaped the course for a first mark till she was ten miles from a second; a ten-minute order took her on for the second once she was within twelve miles of it. The marks lie fifteen apart. Past the first she was told nothing for up to an hour, stood on south-eastward, and was then sent back to it. The trunk's ship was sent back too: at seed 8 she was turned at 180,000 s and by luck came within the twelve miles forty minutes later; the join's came no nearer than twelve and four tenths, and stood to and fro for eleven hours, into the night. *Now* the two orders meet at one distance, eighteen miles from the second mark, and the next two (on round the cape, and for the road) at the parallel of 37 degrees, so that wherever she is one of them has her.
- **The same between the second mark and the road.** The ten-minute course for the second mark ended five miles short of it, ten from the first, and the course for the road began when she was within eight cables of it by account, or within three miles of the road. A ship who passed it wider was told nothing more. That lost **the trunk's own ship at seed 4**: from 184,800 s she had no course given her, stood on to the southward past the cape, and struck in the bight of the gulf nearly eight miles from the road.
- **An anchoring that waited for the account.** It was ordered under seventeen fathoms and within four cables of the anchorage by account. With the account a quarter of a mile behind her she ran past casts of thirteen, eleven and nine fathoms with no order given, and let go in four, or struck. That is where the five fathoms of seeds 6 and 7 came from. *Now* the first cast under seventeen fathoms within a mile orders it, and the lead is going every two minutes from two miles off.

What she lets go in, and when, seed by seed:

| Seed | The trunk, 62f65e247 | The join by the old book (the chart's reader, on 8d12749ec) | The join by the book as mended |
|---|---|---|---|
| 1 | 11½ fathoms, 204,959 s | | **11**, 190,437 s |
| 2 | 10, 198,655 | | **14½**, 188,263 |
| 3 | 10½, 208,989 | | **12½**, 188,124 |
| 4 | **aground**, 197,633 | | **15½**, 193,403 |
| 5 | 7½ fathoms, 219,269 s | 7½ | **14**, 191,165 s |
| 6 | 10½, 195,462 | 5½ | **11½**, 189,602 |
| 7 | 13, 212,725 | 5 | **12½**, 186,922 |
| 8 | 7, 197,013 | aground | **14**, 188,148 |
| 9 | 8½, 227,282 | 8½ | **16½**, 184,134 |
| 10 | 9½, 195,775 | aground | **13½**, 189,948 |
| 11 | 5½, 199,819 | aground | **10½**, 185,188 |
| 12 | 7½, 194,633 | | **14½**, 187,545 |
| 13 | 10, 218,859 | | **11½**, 199,030 |
| 14 | 8, 199,943 | | **12**, 193,559 |
| 15 | 5½, 213,689 | | **12**, 187,550 |
| 16 | 8½, 199,187 | | **9½**, 187,746 |

**By the mended book she is at anchor at all sixteen, in nine and a half to sixteen and a half fathoms;** by the old one the trunk's ship is lost at one of them and lets go in less than seven at two more. She comes in from an hour to twelve hours sooner, between eight in the morning and noon or a little after. The last column is the join's own passage to 42 hours, before her new orders have anything to say, and from there by the book as mended. Seeds 8 and 10 were sailed whole from the start by it as well: the same place every ten minutes to 45 hours as by the old book, and then 14½ fathoms at 188,142 s and 13 at 189,922, half a fathom and half a minute from the figures above, for an order read again at 42 hours has its clock from then. Her truth sails seeds 3 and 8 from the start too.

**Her truth, 7-519,** is asked at seeds 3 and 8, all hands called as she comes in, and its bound on where she lies goes from six cables of the chart's mark to nine: the mark is in seven fathoms, and the fourteen where Berard has her anchor are four to ten cables from it on the side she comes in by. Beside it `test_truth_7_519_bona_goes_on_from_the_first_mark_off_the_cape_to_the_road` sets her down fifteen miles off at three in the morning, from the west, the north-west and the north: she is at her anchor in the forenoon, never worn and never tacked.

**The other books, looked at for the like.** Where a course by the clock for one mark is followed by another for the next, in order: how far apart the two marks are, within what distance of the second the first order stops, and within what distance the second begins. A gap needs the last figure to be less than the first by more than the circle in which she is taken as come to the first mark.

| Book | Its pairs | Found |
|---|---|---|
| `tarragona` | 129 miles: 130, 140; 3.5: none, 5 | none |
| `mahon` | 103: 101, 106; 126: 124, 128; 56: 54, 58; 84: 82, 86; 7.7: 7, 7 | none |
| `spithead` | 24.7: none, 25; 24.6: 25, 26; 42.6: 43, 45; 10.9: 11, 12 | none |
| `the-faro` | thirteen pairs, each begun within half a mile to a mile and a half beyond the marks' distance | none |
| `agincourt-sound` | 42: none, 44; 112: none, 114; home, 34.2: 34, 36 | none; homeward from the Revellata to Cape Rosso, 21 miles, the course is given once and by no clock |
| `channel-east` | 7.1: 9, 9; 15.1: none, 18 | none |
| `merchant-passage` | 20.2: 20, 20 | none: she is taken as come to the first at seven miles |
| `strait` | 9.9: none, 11; 6.8: 7.5, 7.5; 7.3: 6.5, 6; 1.9: 2.2, 2.2 | half a mile, between 6.5 and 6 off the head of Algeciras bay, where neither speaks; the mark between them, off Carnero, gives her its course once. Left |
| `azores` | by the glass, each leg from the meridian where the last ends | none |
| `falmouth-to-corunna`, `gate-5b-passage`, `naval-cruise` | one mark by the clock, or the second from where the first ends | none |
| `biscay-north`, `biscay-south`, `canaries`, `madeira`, `morocco`, `portugal`, the schooner's and the thick passage's, the gate's day | no course by the clock: each is given once, as she comes to a mark | no gap of this kind |

## The taken captain's seat (package 152's tests, moved at stage 35)

The trunk's twenty-first to twenty-seventh merges brought `tests/test_taken_captains_seat.py`, written on the trunk's fight. They fight the scenario's first action as `strike_scene` does, and on this join that is at `FOUGHT_AT_SEED`, 11, for at the scenario's own seed, 7, the Renard has no broadside to strike to: here she strikes at 1440 and is taken at 1680, where the trunk's strikes at 1500 and is taken at 1920. Fourteen of them were red, and nothing else of 19,882 in the lead's whole run: ten by a stub that took no seed, and the four cases of `..._to_start_again` by a fight that did not end in time. No word of the game's code is moved for them, and nothing of what each holds to is given up:

| Test | Old | New | What it holds to, as before |
|---|---|---|---|
| the stubs of the three helpers below | `granted()` | `granted(seed)`, handed on to the first action | the seat is given before the first tick of the same fight |
| `test_the_taken_model_is_told_through_its_door`, and the two on a seat dropped before and after she is taken | the fight at seed 7, taken at 1920 | at 11, taken at 1680 | the model is told; the director does not start the seat again |
| `_under_the_directors_seat` (the director's seat at the Renard's captain) | sailed to 1915 | to 1675 | five seconds before she is taken |
| `_our_officer_goes` (our officer, her prize master) | sailed to 1935, he has been asked 32 times | to 1695, 31 times | fifteen seconds after he goes; four minutes sooner is one asking fewer |
| `test_fault_667_our_officers_seat_goes_with_him_into_the_prize` | a budget of 33 samples; not more than 34; stands by to 2000 | 32; 33; 1760 | the budget ends one asking after he goes, and the seat with it; 80 seconds after she is taken, past the look |
| `test_a_far_captains_seat_spent_by_the_sample_of_the_looks_own_second` | her fifteenth sample falls at 1080; sailed to 1083 | at 1260; to 1263 | the sample that spends the budget falls in the very second of the minute's look (1260 is twenty-one minutes) |

**That each still bites** was tried with three old faults planted, one at a time, in copies: the seat not followed into the prize (eight of 667's are red, three of the five of our officer in the prize among them); the taken ship's seat not known for taken (both of the prize master's and all four of `..._to_start_again`); a seat whose door has not come given to whoever is at the station (both of its own). The sample of the look's own second has two mends of the trunk behind it, either of which holds it alone, there as here: with both out it is red on the trunk at 1080 and here at 1260, with the same line missing. Of the moved ones three were not made red by any of these: the model told through its door, the closed door that ends the seat, and the game replayed as it was before 667; what they ask is unchanged but for the hour of the fight.

**What ran of it:** the file whole with the slow tier, 34 passed, on the tip's code but for the trunk's last two merges (the page, and five lines of `world/stands.py`); on the tip's, the other files that fight that action (`test_clock_fault.py`, `test_replies_placed.py`, `test_seat_on_another_ship_replays.py`) and the two beside them (`test_seat_orders_while_he_is_away.py`, `test_weigh_signals_checkpoint.py`), slow ones in, 197 passed; `test_harbour.py`, slow in, 88 passed.

## What ran, and what did not

**On the successor:** the fifteen guards, lint and format; `test_no_room_to_wear.py`, `test_queued_wear.py`, `test_sight.py` and `test_close_ahead.py`, 160 passed (the chase's scene after its mend); the merchant passage, the schooner's day and the cruise whole, laid line by line beside the join's, and truth 78; the officer's reader's games with the must mended and without (above), on the join before this merge. GitHub's whole run 359 went on it with carried fault 675 above (20ecb4580): on Linux 19,634 passed in the slow tier's six shards, the captain's trials and the trials of 144 among them, and 3 failed: truth 7-621 (above, mended since) and the page's two WebGL cases (below); on Windows' fast tier 17,204 passed and 7-621 failed. Four of its 17 pace tests, which judge nothing there, were under their 500 ticks a second (402 to 434): by turns on one machine the trunk, the join before stage 31 and this give the same pace within a twentieth. The road out's 108 games were sailed again on the same: 38 ashore, and 22 where the captain steers the course that 675's answer names, each the same game for game as on 8d12749ec and 980be822f. **Not run:** Windows' slow tier, the long days, the ships session's 24 starts and package 134's 102, which were sailed on 8d12749ec (none of the 24 lost or aground; 6 of the 102 aground, as on package 134's line alone).

On 8d12749ec, above aa2c68df7:

| Tests | Where | Result |
|---|---|---|
| GitHub's whole run 357, the slow tier, six Linux shards | 77456f6cb, this tree but for these pages | 19,283 passed, 8 skipped, 10 expected failures, **2 failed** (below) |
| the same, the fast tier on Windows, three shards | the same | 16,868 passed, 1 expected failure, none failed |
| the same, the pace tests by themselves | the same | 17 passed |
| my course tests, package 134's and the sweeps' own files, the fights and their saves, the two that ask for a ship by name or a friend from a foe (12 files, slow ones too) | here, a frozen copy | 543 passed |
| the moved truths: the cruise, the merchant passage, the intent, the first action, Bona, Tarragona, 7-341, 7-621 | the same | 17 passed |
| `test_captain_trials.py` and `test_trials_144.py` whole | the same | 106 passed |
| the fifteen guards, lint and format | here | passed |

On the join before the sweeps were beneath it: the road out of Falmouth and Plymouth, 108 games on each of four trees; the long passage at salts 1 and 2; Bona at five seeds on the trunk and five on the join; the pilot given a frigate off Bertheaume at 29 moments of one flood (carried fault 683), 28 at the berth and one aground on the trunk, 29 at the berth on the join.

**The two that failed are one page's, and they fail on GitHub's Linux machines without this join.** `test_page_present.py::test_a_page_slow_to_draw_keeps_to_the_present`, its two WebGL cases: a picture was of a moment 380 ms old where 350 is the bound, and 1,413 where 600 is. Every whole run on Linux that carried the file and kept its records failed it, runs 349, 352, 353, 355 and 357, the first of them on carried fault 571 alone. The trunk has not been asked: its scheduled whole runs are on Windows, where the two pass, and its checks' machines have no browser and skip the file. Here they pass on the trunk and on this tree alike, twice each, and with five busy processes beside them three times on the trunk and twice on this tree. The join changes no file of `client/` nor of `freesail/api/`, and the game's pace is the trunk's (757 and 482 ticks a second in the merchant passage and the cruise, 705 and 494 on the trunk).

**Not run here:** the slow tier on Windows, which has not seen the long passage's row nor the tideway's; the 27 long days; the ships session's 24 starts off Lisbon and package 134's 102 on this tree. The last three are others' to sail.
