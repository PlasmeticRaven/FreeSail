# Carried fault 287: a course shaped over the Black Rock, and the boards that strand her

Written on 23 December by package 134's builder, by the lead's word of 15:18 UTC, so that whoever is given part (b) begins from these cases. **Nothing here is built.** Part (a), the line, was tried and is not taken alone. Part (b), the boards, is not begun: it is to be drafted and shown to the owner first (`PassageFinding.md`, step 5).

## In brief

- In "The dispatches", with no orders given, the player's cutter beats out of Falmouth harbour. At 3 of the lead's 11 seeds she goes ashore.
- **(a)** A mark in the eastern channel takes her course clear of the Black Rock. **She then goes ashore at 5 of the 11.**
- **At all seven seeds that strand, with the mark or without, it is her boards and not her line.** At two of the five she is put about on to the rock from a clear course.
- **One thing is in every case,** if not the whole of any: her captain's order 'the offing' puts her about if the nearest land is under three miles. In the harbour it always is.

## The eleven seeds

Three hours each, no sea running. "Today" is the guards on carried fault 282's cure, which strand her where the trunk does.

| Seed | Today | With the mark |
|---|---|---|
| 1, 3, 7, 9 | safe | safe |
| 2 | ashore, 19 min 55 s, 50 09.6 N 5 01.6 W | the same, to the second |
| 4 | ashore, 24 min 2 s, 50 10.1 N 5 02.7 W | safe |
| 5 | safe | **on the Black Rock, 40 min 8 s** |
| 6 | safe | **on the Black Rock, 39 min 1 s** |
| 8 | ashore, 33 min 7 s, 50 10.0 N 5 02.8 W | safe |
| 11 | safe | **on the Black Rock, 46 min 1 s** |
| 42 | safe | **on the harbour's western shore, 28 min 20 s, 50 09.9 N 5 02.9 W** |

## What puts her about

The merchant's beating book has the line: `standing order "the offing": when the nearest land is under {offing_nm} miles then put her about`, and `offing_nm` is 3 (`data/captains/merchant.yaml`; the other books that carry the line have 3 too).

A `when` order fires once and then waits until its condition has been false. In a harbour a mile wide it never is false. **But a book written again begins again,** and the order fires in the next second. The book is written again:

- when she begins to beat (17 minutes in, at every seed whose log I read);
- **at every new leg** (`Captain._advance`, `_reload_leg_book`).

So a ship who is beating within three miles of any land is put about one second after each mark she reaches, whichever tack she is on and whatever lies on the other. An added mark is an added going about. That is how (a) does harm. *It is read in the code and seen at seeds 5 and 6; it was not looked for at other ports.*

The order reads the nearest land and no charted danger. The captain's own rule for a danger ahead (`_danger_ahead_by_chart`) reads the chart's dangers only when no land is in sight, and rests ten minutes after each going about.

## The four cases with the mark

Times are from the beginning. The wind is from the south-west and the ebb runs out.

**Seed 5, Mr Holt.**

| Time | What happens |
|---|---|
| 17:01 | Beating begins. 'The offing' puts her about; she comes round to WNW. |
| 23:49 | About again: starboard tack, SSE, full and by. She lies down the channel. |
| 35:00 | The mark is reached, within its 0.2 mile. Her next leg is shaped, for 50 05.6 N 4 59.8 W, which bears 159. She is close-hauled at 163, so this tack lies it. |
| 35:01 | **'The offing' puts her about,** the land half a mile to leeward. |
| 38:30 | Round on the larboard tack, NW by W, the rock some 400 metres off to the westward. |
| 39:00 | "Land ahead, fine on the larboard bow, five cables." The course is shaped again. Nothing is said of the rock. |
| 40:08 | On the rock, at two knots. |

**Seed 6, Mr Pearson.** The same. The leg is shaped at 37:00, 'the offing' puts her about at 37:01, the land a mile to leeward. She is round at 38:33, heading WNW, and on the rock at 39:01 at five knots.

**Seed 11, Mr Curtis.**

| Time | What happens |
|---|---|
| 17:01 | 'The offing' puts her about. |
| 19:00 | "Land close ahead, two cables." The course is shaped again, and the log says the line passes the Black Rock within two cables. |
| 20:00 | He puts her about himself, two cables off Trefusis Point. |
| 23:14 to 32:20 | Round at 23:14, 25:40, 27:49, 30:16 and 32:20: short boards by the harbour's western side. |
| 32:20 | Starboard tack, S by E. She is to the westward of the mark's line, and holds this board for nearly fourteen minutes. |
| 46:01 | On the rock, at six knots, short of the mark. Nothing more was said of the rock since 19:00. |

**Seed 42, Mr Sutton.** 'The offing' puts her about at 17:01, and she is round at 19:51, heading WNW. She holds that board across the harbour for eight and a half minutes and takes the ground on the western shore at 28:20, at four knots and a half. The lookout says "Falmouth bearing SW by W, steady and closing" at 26:00. No land is reported ahead on that board.

## The three of today

- **Seed 2, Mr Walsh.** He puts her about for the land himself at 15:00. It is called ahead at two minutes' distance at 17:00. The course is shaped twice in that second, 'the offing' puts her about at 17:01, and she is ashore on the mud at 19:55 at six knots and a half, before she is round.
- **Seed 4, Mr Taylor.** He puts her about for the land at 13:00, and 'the offing' does at 17:01. From 19:49 she heads WNW. Land is called close ahead at 21:00, three cables, and the course is only shaped again. He puts her about at 23:00, a cable from it, and she strikes at 24:02. **His rule had rested its ten minutes since 13:00, to the second.**
- **Seed 8.** He puts her about at 17:00 and 'the offing' again at 17:01. She is round four times by 31:13, then heads WNW. He puts her about at 32:00, a cable from the land, and she strikes at 33:07. The ten minutes' rest was over by then and does not account for this one: she had been on that board for only 47 seconds.

## Part (a) as it was tried

A trial on one machine, kept as a patch with these notes and not pushed.

- **The mark** is the chart session's, 50 08.5 N 5 01.5 W, laid first in Falmouth's way to sea and first in the way in, reached at 0.2 mile.
- **A ship already under way in a port's water,** whose first leg passes over a charted danger or within a cable of one, is given the port's own marks out, the fewest from which her way on is clear.
- **Of the 49 shipped scenarios it changes the player's first leg in three:** `directed-passage`, `dispatches-falmouth` and `merchant-intent`, each of which passes the Black Rock at 62 to 66 metres today. No other ship's first leg changes. Later legs into Falmouth would take the mark too. No pin was measured.
- **Two of the three show nothing.** In `directed-passage` and `merchant-intent` she lies in port through the three hours sailed, five seeds of the one and five of the other.
- **The beginning of `dispatches-falmouth`** is Carrick Road's own mark (50.1631 N, 5.0345 W). From it to the new mark bears 164, 1.34 miles, with 10.4 metres at the least. I did not find the 3.4 metres spoken of close to the start.
- **The chart's leading line** (`falmouth-eastern-channel`) has its mark at 50 09.0 N 5 01.56 W. The way there from Carrick Road goes over St Mawes Bank, so the track should not name it as its mark.

## Not looked at

- Whether carried fault 243, the Amazon who anchors by the Black Rock, comes of the same reading.
- `smack-falmouth`, which begins in the same place, was not sailed with the mark.
- Any wind but the scenario's, and any port but Falmouth.
