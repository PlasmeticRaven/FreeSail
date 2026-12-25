# Carried fault 313: the order to anchor waited behind a cast of the lead

Found by package 134's builder with the prize of carried fault 221, and met again by the chart's reader at St Malo (VERDICT-12). The owner, 25 December 2026: "I think it's reasonable that the anchor order should take precedence. The trial can still run, but it seems like the better behavior, as it almost always is what you want to happen as soon as the order is given, from what I can say." Built on the trunk of that day by the same builder. The scripts are on `claude/pkg-134-kit`.

## In brief

- **The fault.** An order to anchor took its turn like any other work. A cast of the lead already ordered stood before it, and the cast itself waited for two hands behind the braces of eight yards. A merchant brig ran by her road for four minutes and a quarter so.
- **The mend** is in the evolutions' runner, the one place through which every order to anchor passes: the captains' own five, the books' order "the anchorage", and a player's.
- **At St Malo it saves one ship of the three.** The other two are lost for other reasons (section 2). Half (2) of the fault, the easy sail on the last leg, is not built.
- **What moves in the pinned days and the truths:** @@PINS

## 1. The rule

| The order | What it no longer waits for | What becomes of that work |
|---|---|---|
| "come to an anchor", "let go the anchor" (any anchor) | a cast in its way, in hand or waiting its turn: the hand lead, the deep-sea lead, the log, a lunar | Dropped for good. One line: "Belayed heaving the lead: the hands are wanted for the anchor." |
| "let go the anchor", with too few hands idle to begin | the bracing and the sail work the watch are at | Put off, the last ordered first and no more of it than the anchor wants. A line for each: "Belayed bracing the fore yard: hands to let go the anchor." It is taken up again where it stood, and finished. |
| "come to an anchor" | nothing new: it calls all hands, and always took the braces' and sails' hands | As before. What is left of it when she rounds to is dropped, with one line. |

- **Nothing is left half done.** A brace or a sail put off is finished afterwards. A lead that is not hove leaves nothing behind it.
- **An order that is refused puts off no cast.** The refusals come first, as they did.
- **Nothing is put off in vain.** If all the watch's work together would not free hands enough, none of it is held and the anchor waits, as before.
- **The log and the lunar are taken with the lead.** That is wider than the ruling's words, "the cast of the lead". They are the same kind of work and stood in the way in the same manner: a player who had ordered the log before the anchor waited for it. It is one condition to narrow, if the lead wants only the lead.

**The prize's own way is folded into this.** The mend of carried fault 221 had the master of a prize order the lead belayed before he anchored. That order is gone, since the rule now does it for every ship, and the test that held it (`test_fault_221_the_order_to_anchor_does_not_wait_for_the_lead`) is kept and passes. So this branch stands on the prize's.

**What an order to anchor still waits for.** These hold the ship as she is worked, or have parts of her in hand, and were not in the ruling:

- a manoeuvre begun: tacking, wearing, heaving to, getting under way;
- another anchor's work: weighing, veering, catting, mooring;
- boats, lines and nets handled, a signal made, the guns secured, yards and masts sent up or down, the rigging set up, damage under repair;
- any work that has called all hands.

**A thing found and not touched:** a cast keeps every other manoeuvre waiting in the same way. A ship told to tack with the lead ordered before it waits for the lead. That is kin to carried fault 147.

## 2. St Malo: the three ships

Seed 7, wind 12 knots and steady, 12 June 1805, from 48° 48' N, 2° 12' W, bound for St Malo by her own captain. "Old" is the stage 58e508f7 and "new" the same with this mend.

| Ship, hour, wind | Old | New |
|---|---|---|
| merchant brig, 14:00, N | The anchor waits 255 s for the cast. Let go at 14,115 s, and she lies 916 m from the road's mark. | **Let go at 13,860 s. She lies 283 m from the mark.** |
| 74, 14:00, N | Aground at 14,139 s. | The same, to the second. |
| merchant brig, 03:00, NW | Aground at 14,416 s, the anchor never let go. | All hands to the anchor at once at 13,861 s, and still aground, at 15,092 s. |

**The chart reader's eleven who went up on the flood,** the same script on both. Miles from the road's mark where she lies at the end, and the minutes she was aground:

| Ship, hour, wind | Old | New |
|---|---|---|
| merchant brig, 14:00, N | 0.48, aground 197 min | **0.14, never aground** |
| merchant brig, 03:00, NW | lost | lost |
| 74, 14:00, N | lost | lost |
| 74, 03:00, NW | 0.18 | 0.06 |
| 74, 15:00, NW | 0.18 | 0.06 |
| merchant brig, 15:00, NW | 0.18 | 0.06 |
| frigate, 03:00, NW | 0.12 | 0.08 |
| frigate, 15:00, NW | 0.13 | 0.09 |
| frigate, 14:00, N | 0.16 | 0.16 |
| topsail schooner, 14:00, N | 0.30 | 0.20 |
| brig of war, 03:00, NW | 0.09 | 0.05 |

So three of the eleven came to harm, and now two. **Eight of the nine who anchor lie nearer the mark they were bound for,** and the ninth lies where she did. None is worse.

**Why the other two do not anchor:**

- **The 74 had no cast in her way.** All hands were called the second the order was given. She ran some 330 m past the mark in rounding to. The anchoring's own rule then refused the berth: the lead gave ten fathoms, by the master's tide there would be four at low water, and she draws 21 feet. She stood back for ten minutes and gave it up: "Could not come to an anchor".
- **The brig's order came too late.** Her captain gave it when she was 160 to 250 m from the mark. Clewing up took 174 s and she over-ran by some 440 m, into the shoal water, where the same rule refused.
- **Both were then lost by a second fault.** A captain whose anchoring has failed at the last leg of his passage gives no further order. The 74 drove for some 24 minutes, and the brig for five, and struck. Nothing in the captain reads that the anchoring failed. This is carried fault 357, whose mend follows; if two of the eleven still run over after it, half (2) is brought back with figures.

## 3. What a player reads

Off Falmouth at 10:00, 10 knots of wind, a merchant brig whose watch is setting sail.

| The player's orders | Old | New |
|---|---|---|
| "heave the lead", then "come to an anchor" | anchor let go after 737 s | after 272 s |
| "heave the lead", then "let go the anchor" | not within 20 minutes: "Not hands enough on deck to let go the anchor; the watch is setting the main topsail." | begins at once |
| "brace sharp up", "heave the log", "come to an anchor" | the anchor waits for the log, and the log for eight braces | all hands at once, let go after 294 s |
| "brace sharp up", "let go the anchor" | the brig of war begins after 26 s, the cutter after 45 s | after 1 s |

## 4. The tests

`tests/test_anchor_first.py`, eleven cases, some half a minute together.

- **Truth 7-1110:** on a merchant brig with eight braces ordered, neither order to anchor waits for the lead, the deep-sea lead or the log.
- A cast in hand is let be, and its hands go to the anchor.
- An order that is refused puts off no cast.
- The braces put off for a let-go are taken up again and finished.
- No more work is put off than the anchor wants.
- The braces put off for coming to an anchor are dropped when she rounds to.

Each part of the mend was taken away in turn, and each time the tests that hold it failed.

## 5. The checks

- **Lint and format:** clean.
- **The push check:** @@CHECK
- **The whole run in the cloud:** @@WHOLE
- **Not run:** @@NOTRUN
