# Package 154, step 2, `6141f4be1`: the land between two ships

Player B, 1 January 2027. By play, under Python 3.11, with 2acc26a0a beside it where that tells something. Stand-ins only; nothing of the game changed. The scenes are in `reader/play/land/`.

**PASS by play. No must. Three shoulds.** In every scene a ship behind the land was not seen, and nothing was drawn that was not seen.

## What was played

| Scene | What happened | The tree before |
|---|---|---|
| At anchor in Carrick Road, a brig passing outside (`carrick.py`) | Coming from the eastward she is shut in by the land for an hour and a half, then hailed, "Sail ho! A sail abeam to larboard, bearing SSE, distant two leagues." The other way: "The sail on the larboard quarter is shut in behind the land." | seen all the while, through the land |
| A French brig chased round the Lizard and up past Black Head (`round.py`) | 12:02 "The brig on the larboard bow is shut in behind the land."; 12:23 "The sail on the larboard bow shows her topsails over the land."; 12:33 "The sail opens clear of the land on the starboard bow." | no word of the land; in sight to the end |
| Her topsails over a low neck near the Dodman (`neck.py`) | hailed at three miles over the neck, whole a minute after, "opens clear of the land" ten minutes on | not run |
| Her light by night, west of the Lizard (`light.py`) | a stern lantern seen at 2.3 miles is gone at the minute the point comes between | seen on through the land to three miles, in an earlier scene of mine with the brig on another course |
| Keeping station on the Medusa as she rounds the Lizard (`round.py`) | "Keeping station on the strange ship: she is shut in behind the land."; station taken up again nineteen minutes after, when her topsails show | not run |
| A consort in company, sailed by her plan (`consort.py`) | shut in for fifteen minutes, says so, opens, and comes up into her station | not run |
| The captain in his launch to a brig behind Pendennis, and back (`boat.py`) | the launch raises the brig as she clears the point, while the ship still has her shut in; the launch loses the frigate's hull, then her topsails; on the way back "The frigate opens clear of the land right ahead.", and she is hoisted in | not read beside |
| A King's frigate under her own captain, chasing (`captain.py`) | he holds his chase through 26 minutes behind Black Head, still steering after her, and has her again as "The merchant brig opens clear of the land right ahead." | no word of losing her |
| The half hour (`half-hour.py`): a brig goes behind the land and is turned back | after 14 and after 24 minutes: "The brig opens clear of the land on the starboard quarter." After 34 and 44 minutes: "Sail ho! A brig on the starboard quarter", a stranger again | |
| A save made while she is shut in (`drawn.py`) | opened by all three roads, it runs on to the same log and the same place | |

**The pictures.** Over 130 minutes of a chase, what the page is served of ships was the lookout's sails at every minute: none when she was shut in, one when she was not. On the page, with her shut in, the chart has no mark of her. I turned the view from the deck near her place then, but did not point the glass exactly at her. In the open the glass shows the whole ship.

**With her topsails over the land, the glass from the deck shows nothing of her** (`shots/topsails-from-the-deck.png`), while the log says her topsails show. Both are right: from the masthead, at 36 metres, the land hides her to 15 metres, and from the deck to 29, which is over her masthead at 24. A captain who takes the glass to look for what was just called may think one of them wrong.

## Should

1. **The deck cannot ask after a ship that is shut in.** While the lookout still keeps her, `the strangers` says "no sail in sight", `the bearing of the brig` says "not in sight", and `give chase to the brig` says "No sail in sight to chase." Only `keep station` tells him "she is shut in behind the land". A captain in chase asks these first. He may also ask before the word is given: in one scene her topsails were called at 10:05, she was shut in at 10:06, and the line came at 10:15, by the ten minutes' rule. One clause in those answers would do it: "the brig is shut in behind the land, last seen bearing NNE".
2. **She opens as "the sail" when she went in as "the brig".** Chapter 15 says the lookout keeps what he had made out of her, and gives "The brig opens clear of the land on the larboard bow." In the chase she was a brig under French colours, was shut in as "The brig", and at a greater distance came out as "The sail ... shows her topsails" and "The sail opens clear". `the strangers` has her as the brig all along, so it is the line's word alone.
3. **Two orders still tell where a hidden ship is.** With a brig behind Pendennis, never seen, `hail the Nancy` answers "She is beyond hail, 13.7 cables off", and `send the boat to the Nancy` gives her distance too. `pull for the Nancy` takes the launch straight for her. The tree before does the same: for a ship fifty miles off and never seen it says "492.5 cables off". It is not this step's doing, but the one rule does not reach there. By the report, the coxswain's knowing where she lies is your ruling; the hail is not named in it.

## Edges
- The boat's own errand (`send the boat to the Nancy with Mr Pearce`) goes by the clock: "alongside her in some 17 minutes", with Pendennis between, and she is found.
- "Opens clear of the land" came at 12:33, and at 12:34 she was behind the low land again. Nothing was said of that, by the ten minutes' rule.
- By night her light goes behind the land with no word said. No word was said before either when a light was lost.
- The coxswain pulls in a straight line, and "Land close ahead" is all he says of the point between. He had to be sent round by a position first.

## Seen by the way, the same on both trees
- **A King's captain in chase runs on the Stags.** His lookout calls them at seven cables and again at three, "She will be on them in three minutes", he stands on for the chase, and is "in distress" at 10:31. I have not looked whether it has a number.
- After two hours without the order, `give chase` reckons her drift from the last one: "drawing forward 135 degrees since the last: she has crossed".

## Not done
- The refusal of `give chase` while a judging captain's chase is shut in; a commodore's enemy behind a head; the captor and the struck ship; the tide at a neck; Cartagena.
- A far ship keeps her station and steers by the truth, as your ruling leaves it.
- The cost in time, and the four pinned days, which the chart's reader has.
- Tests: `test_sight.py` and `test_tow.py` passed here, 57. `test_sail_by_name`, `test_sail_keys` and `test_unseat_replays_by_acts` I began and stopped for time: no failure in the fifth or so that ran.
