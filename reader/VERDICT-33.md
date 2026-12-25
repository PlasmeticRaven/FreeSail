PASS

# The prize by e377c46f (`claude/pkg-134-anchor`), one commit above 96c23cc1

Read and run at that hash, Python 3.11, beside 96c23cc1. Every model in it is a script; no agent program was started, no model's API called, no consent file touched. My scripts are in `prize-33/`.

**MUST: none. SHOULD: none.** Both my shoulds of VERDICT-31 are mended, and the rows of the table that bear on a station do what they say.

## (a) MY S1, the cast let be: closed

(Played.) A scripted officer with the deck orders a cast and stands by for it; the captain orders the anchor 20 seconds after. In every row the officer has a turn in the second after the order, if at all.

| the cast | he waits until | the anchor | what he is told |
|---|---|---|---|
| the lead | "a sounding" | come to an anchor | "a cast let be: Belayed heaving the lead: the hands are wanted for the anchor." |
| the deep-sea lead | "the depth is under 5 fathoms" | let go the anchor | the same, of the deep-sea lead |
| the lead | "a sounding, or eight bells" | come to an anchor | the same, with "(one of: a sounding, or eight bells)" |
| the lead | "eight bells" | let go the anchor | nothing: his wait goes on, as it should |

The line itself, now notable, is in what he is shown, and is true each time. *Saves:* saved while he waited, and opened by checkpoint and by replay, he is waiting still; the anchor ordered then ends his wait in the same second with the same line. Saved after he was woken: the same state and the same log, by both roads. *A save of 96c23cc1* made while he waited: the same, by both roads. One made there after the cast was dropped: he waits on to eight bells, for there is no later line to end it.
*At the player's station* there is no stand-by to end, that I could find (read): the player has the line, now notable. The lunar I left to the builder's test.

## (b) MY S2, "close off": closed

(Played, the Amazon off Falmouth, the prize bound for Plymouth.)

| the Amazon | a model holds the prize, or the player's hand is on her | the player, when the prize is let go |
|---|---|---|
| passes, 1.8 miles outside the road, and stands on out to sea | "Amazon is close off Falmouth, and we are bound for Plymouth.", once; never "gone in" | "Deux Frères parts company, Amazon being close off Falmouth: she makes for Plymouth alone." |
| stands in | the same at 2.0 miles, once; then at 0.4 "Amazon is gone in to Falmouth", once | the same words, since she is let go at the two miles |

- Each is true of where the Amazon then was. A model is woken by each, as an urgent event. After it a model reads "What we do now is our captain's to order."; the player's hand reads that her captain stands aside and she keeps no station.
- The rule that lets her go is unchanged: she parted at the same places as the words say.
- To see the player's words I had to keep the land's own reason out of it. At every port I tried in VERDICT-31 the land speaks first, so in play the player will seldom meet them.
- *Saves,* by both roads and beside the game never saved: told the same, and the prize in the same place, for the model passing and standing in, for the player's hand passing, and for the prize let go.

## (c) THE TABLE'S ROWS THAT BEAR ON A STATION

(Run.) A trader let go off Falmouth with two marks laid. She is put under whoever has her, set down off Mounts Bay with the Lizard between, and put to sleep by the range.

| she is | the marks he steers by | her far plan |
|---|---|---|
| a real seat with a scripted model at the captain's station | none, though his state reads "on passage" | round the Lizard; no leg over the land. On 96c23cc1: "crosses the land on the leg to Falmouth outer road" |
| that model's door silent for an hour, so the stand-in has her | both | off Mounts Bay the chart refuses them, and her way is laid round. Put to sleep near Falmouth: given them, and she comes in |
| the player's hand on her | none | round the Lizard |
| her command given up (by the captain's own function, not by a boat) | none | round the Lizard |

When the model stands down while she sleeps, her plan stays as laid, clear of the land.

## FOR LATER

- A trader who came in to Falmouth asleep, and is woken in port, is "on passage" again within eleven minutes, for the two old marks she had passed. The same on 96c23cc1; I did not try it on the trunk, nor sail her on.

## WHAT RAN

- `test_prize_home`, `test_anchor_first`, `test_squadrons`, with their slow tests, 2 workers: 137 passed.
- `ruff check .` and `ruff format --check .`: clean.

## NOT CHECKED

- (c) otherwise and (d): the local reader's. The table's other rows; the builder's tests hold them.
- The lunar in play; a cast let be while the call is on its way: by the builder's tests, not mine.
- A captor who comes to an anchor, or who comes out and in again.
- Of an older save, whether a holder told "gone in" at two miles is later told of the true going in: he would not be, until his captor has stood well off (read).
- The rest of the suite; the truths at large; the shipped days.
