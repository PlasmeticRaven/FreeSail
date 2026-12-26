# Carried fault 313: the order to anchor waited behind a cast of the lead

Found by package 134's builder with the prize of carried fault 221, and met again by the chart's reader at St Malo (VERDICT-12). The owner, 25 December 2026: "I think it's reasonable that the anchor order should take precedence. The trial can still run, but it seems like the better behavior, as it almost always is what you want to happen as soon as the order is given, from what I can say." Built on the trunk of that day by the same builder. The scripts are on `claude/pkg-134-kit`.

## In brief

- **The fault.** An order to anchor took its turn like any other work. A cast of the lead already ordered stood before it, and the cast itself waited for two hands behind the braces of eight yards. A merchant brig ran by her road for four minutes and a quarter so.
- **The mend** is in the evolutions' runner, the one place through which every order to anchor passes: the captains' own five, the books' order "the anchorage", and a player's.
- **At St Malo it saves one ship of the three.** The other two are lost for other reasons (section 2). Half (2) of the fault, the easy sail on the last leg, is not built.
- **What moves in the shipped days:** one of the eleven sailed, `dispatches-falmouth` (section 5). The prize under this mend moves two more, `prize-home` and `captive`, in the prize's own log and in nothing else.
- **Added 26 December, section 8:** two passages part from the trunk later than the 24 hours sailed for section 5, and four known truths went red by it. The merchant passage's pins are measured again. The frigate's passage from the Downs to Spithead put her aground, and her book is mended.

## 1. The rule

| The order | What it no longer waits for | What becomes of that work |
|---|---|---|
| "come to an anchor", "let go the anchor" (any anchor) | a cast in its way, in hand or waiting its turn: the hand lead, the deep-sea lead, the log, a lunar | Dropped for good. One line: "Belayed heaving the lead: the hands are wanted for the anchor." |
| "let go the anchor", with too few hands idle to begin | the bracing and the sail work the watch are at | Put off, the last ordered first and no more of it than the anchor wants. A line for each: "Belayed bracing the fore yard: hands to let go the anchor." It is taken up again where it stood, and finished. |
| "come to an anchor" | nothing new: it calls all hands, and always took the braces' and sails' hands | As before. What is left of it when she rounds to is dropped, with one line. |

- **Nothing is left half done.** A brace or a sail put off is finished afterwards. A lead that is not hove leaves nothing behind it.
- **An order that is refused puts off no cast.** The refusals come first, as they did.
- **Nothing is put off in vain.** If all the watch's work together would not free hands enough, none of it is held and the anchor waits, as before.
- **The log and the lunar are taken with the lead.** That is wider than the ruling's words, "the cast of the lead". They are the same kind of work and stood in the way in the same manner: a player who had ordered the log before the anchor waited for it. It is one list of four to shorten (`CASTS`), if the lead wants only the lead.
- **No other work is ever dropped for an anchor.** The four are named one by one. The first form took any work of their kind, and the push check of the old tip went red on it (section 6): a test puts another work in their place, and it was dropped. Today there are only the four, so nothing in the game changed with the mend.

**The prize's own way is folded into this.** The mend of carried fault 221 had the master of a prize order the lead belayed before he anchored. That order is gone, since the rule now does it for every ship, and the test that held it (`test_fault_221_the_order_to_anchor_does_not_wait_for_the_lead`) is kept and passes. So this branch stands on the prize's.

**What an order to anchor still waits for.** These hold the ship as she is worked, or have parts of her in hand, and were not in the ruling:

- a manoeuvre begun: tacking, wearing, heaving to, getting under way;
- another anchor's work: weighing, veering, catting, mooring;
- boats, lines and nets handled, a signal made, the guns secured, yards and masts sent up or down, the rigging set up, damage under repair;
- any work that has called all hands.

**A cast keeps every other manoeuvre waiting in the same way,** but for heaving to, which goes before the lead since carried fault 413 (`Report-CarriedFault374.md`, section 3b). A ship told to tack with the lead ordered before it waits for the lead. That is kin to carried fault 147.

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

`tests/test_anchor_first.py`, twelve cases, some half a minute together.

- **Truth 7-1110:** on a merchant brig with eight braces ordered, neither order to anchor waits for the lead, the deep-sea lead or the log.
- The four casts named are every work there is of their kind; one that is added is waited for till it is named.
- A cast in hand is let be, and its hands go to the anchor.
- An order that is refused puts off no cast.
- The braces put off for a let-go are taken up again and finished.
- No more work is put off than the anchor wants.
- The braces put off for coming to an anchor are dropped when she rounds to.

Each part of the mend was taken away in turn, and each time the tests that hold it failed.

## 5. The shipped days, old beside new

The mend can move a day only where a ship at full detail with a crew is ordered to anchor. No pinned figure was measured again for it: the tests that hold them pass as they stood.

| Day | What differs |
|---|---|
| `dispatches-falmouth` | **The Sherbourne's hands go to the anchor 283 seconds sooner** at Plymouth, at 13 hours 2 minutes and not 13 hours 7. She lies 690 m from where she lay before, and farther from the anchorage (some 1,100 m from its mark, for 500). Neither is a good place, and neither is this mend's doing: she is bound out, and the order is the books' sentence (carried fault 359). Three ships working off the port see her there and come and go differently: the Friendship, the Union and the Fortitude. The Fortitude and the Speedwell take the ground in the last two hours as they did before, the Fortitude 25 seconds sooner |
| `captive`, `prize-home`, `channel-east`, `gate-5b-passage`, `gate-5b-passage-schooner`, `leak`, `strait`, `merchant-ship`, `merchant-schooner-plymouth` | nothing: no place, no grounding, no word of an anchor |
| `the-channel-observed` | nothing: the log is the same at each of the 24 hours. No ship at full detail is ordered to anchor in it |

**In whose log.** The table is of the player's log, every hull's place, the anchorings and the groundings. A prize's own log is another matter, and there two days move, by the prize's mend and not by this: `prize-home` and `captive`, whose prize takes bearings in company that she did not take (Report-CarriedFault221.md, section 5). The local reader found the same of `prize-home`, line for line, and no ship's place or state apart.

Each was sailed for 24 hours. The other 38 were not sailed for this, and here is why they were passed over: of the 49, thirteen have a ship at full detail that comes to rest near a port in the hours sailed for carried fault 330. Ten of the thirteen are above. In the other three (`biscay-south`, `lugger-roscoff`, `smack-falmouth`) the logs kept from other work, 23 and 24 hours long, have no order to anchor given to such a ship.

**That was not enough** (26 December). Twenty-four hours do not reach the end of a passage of two days, and what is sailed there by a truth's own book was not looked at. Section 8 has what it missed.

## 6. The checks (on 96c23cc1; those of section 7 are in Report-CarriedFault221.md, section 22)

One gate served this mend, the prize under it (carried faults 221 and 372) and "gone in" above it, on the three together.

- **Lint and format:** clean.
- **The tests:** `tests/test_prize_home.py`, `test_anchor_first.py`, `test_squadrons.py` and `test_company_moved.py` whole with their slow tests, none failed. Then thirty-six more files, those that test the code the three touch, with their slow tests; and by name the tests that read the whole tree. What came of those is told to the lead with the naming.
- **The push check:** the old tip, efa2c0d2, had one Linux shard of three red, by the test told of in section 1. It is mended here. The check of the tip that is named had not ended when this was written; how it ended is told to the lead.
- **The whole run in the cloud:** the lead's, on the stage that holds this.
- **Not run:** the known truths but those that touch a captain, an anchor or a prize; the gate days; Windows. The known truths are what went red: section 8.

## 7. Whoever stood by for the cast is told that it was let be (the officer's reader's should on 96c23cc1, 25 December)

**The scene that the reader played.** An officer with the deck orders "heave the lead" and stands by until "a sounding". The captain orders the anchor. The cast is let be and the anchor goes down. The officer had no turn in the eighty minutes that the reader sailed on: the sounding that would have ended the wait never came, and nothing else does before the next eight bells. Before 313 the sounding came, and woke the officer before the anchor was let go. The owner has ruled on such a choice: a false-alarm wake is better than an event slept through.

**Now the wait ends as the cast is let be, with that line for its reason:** "a cast let be: Belayed heaving the lead: the hands are wanted for the anchor." The same holds where the cast is let be while the officer's stand-by is still on its way to the game. The line itself is now notable, as the line for any other work belayed is. It was routine.

**Which waits the anchor takes the event from:**

| The cast let be | What can be stood by for that only it brings | Now |
|---|---|---|
| The hand lead, the deep-sea lead | the event "a sounding"; a reading's condition on `the depth` or `the ground` | the wait ends |
| A lunar | the event "a lunar"; a condition on `the longitude by lunar` or `the chronometer's error by lunar` | the wait ends |
| The log | nothing. No event says that the log was hove, and `the speed` is hers at any minute, hove or not | goes on, and will be ended by the speed |

- A stand-by for one of several things ends too, and names them all: "(one of: a sounding, or eight bells)".
- "depth under 5 fathoms" is judged by the lead or by the chart, whichever says so first. The chart could still have ended it. It ends at the cast all the same, by the owner's rule.
- A wait for anything else goes on: a bell, a sail, the anchor itself.
- **A standing order is no wait.** "At a sounding then ..." stays in the book, and is worked at the next cast that is hove.
- The braces and the sail work that are put off for a let-go are taken up again, so no wait on them is lost. What is dropped when she rounds to has its own notable line, as before.

**Not changed, for it is the trunk's:** a cast belayed by order ("belay heaving the lead") leaves whoever stood by for it waiting in the same way.

**The tests** (`tests/test_anchor_first.py`, nineteen cases more): both leads, the event and the reading, one wait of several, under each order to anchor; the lunar; a cast let be while the call was on its way; four waits that go on; the line of an order apart from the anchor's; and that every cast is accounted for. OLD, by the reader's own script at 96c23cc1: the officer has no turn at all.

**What it can move.** The digest of a log has the severity in it, so a log with a cast let be for an anchor in it has a new one. Of the shipped days sailed for section 5 that is the Sherbourne's in `dispatches-falmouth`, and the prize's own in a day where she lets a cast be. No pinned figure holds such a line: the line is 313's own, and none of the pins that 313 moves (section 8) is moved by the line.

## 8. Two passages that part from the trunk later than section 5 looked (the lead's must, 26 December)

**The lead's whole run 334, on the third stage, went red by four known truths,** all four by this mend. Section 5 passed both days over by runs too short to reach the places where they part: the frigate's after 21 hours and three quarters, the merchant's after 32 and three quarters. Section 6 said "not run" of the known truths, and they were what caught it.

**It is 313 and nothing else.** With 313 alone taken out of bac12d8e, both passages come back to the trunk's log, digest for digest. So the prize, "gone in", 315, 341 and 282 move neither.

| Truth | What changed in the game | What is done |
|---|---|---|
| The merchant passage's constants, truth 77, truth 78 | At anchor in the Bay of Brest, the book orders the anchor again each time she swings over its mark. With a cast in hand the trunk took the order, waited a minute and a half, and then said that she is at anchor already. Now that is said at once, and a refusal just said is not said again. Fourteen lines fewer of 3,157; every other line, every anchoring and her end the same | The right consequence. Two digests and one count measured again, old beside new in `docs/dev/TuningNotes.md` ("The casts let be for the anchor"), to be passed by another than their builder |
| 7-279, the frigate from the Downs to Spithead | She anchors at St Helens 30 seconds sooner, and her account next morning is half a mile from where she lies, where the trunk's was a quarter. She goes by to the north-east of the mark between the Dean and the Warner at 0.70 of a mile, where her book turns her only within half a mile, and stands on into the shore below Gosport | Not a pin, and not 313's rule: the book is mended |

**Why the book.** `data/scenarios/spithead.orders` shaped the course for that mark once, as she got under way, from whatever her account was then. The five legs before the Nab have theirs shaped again each hour. The trunk's own frigate is lost by the same line at another seed. Package 89 mended this book once before for the like, and gave Port Mahon's a course shaped again every ten minutes ("as a master closing a mark corrects for the set"). The mend is one standing order in those words, "the course for the Warner". The truth's words and limits stand.

**Eight seeds,** each sailed to the pilot leaving her at Spithead or to the ground. In each place: how she ended and the tick, and how near she went by the mark in truth, in miles.

| Seed | The trunk, the old book | bac12d8e, the old book | The mended book |
|---|---|---|---|
| 1 | up, 94980; 0.33 | up, 94980; 0.33 | up, 95040; 0.01 |
| 2 | up, 94740; 0.17 | up, 94680; 0.03 | up, 94680; 0.04 |
| 3 | up, 92820; 0.38 | up, 92640; 0.38 | up, 92640; 0.38 |
| 4 | up, 96600; 0.06 | up, 96600; 0.06 | up, 95820; 0.05 |
| 5 | **aground 98226**; 0.51 | **aground 98226**; 0.51 | up, 96120; 0.04 |
| 6 | up, 94500; 0.29 | up, 94500; 0.29 | up, 94620; 0.04 |
| 7 (the truth and the shipped day) | up, 94920; 0.06 | **aground 93103**; 0.70 | up, 94260; 0.17 |
| 8 | up, 94260; 0.04 | up, 94260; 0.04 | up, 94200; 0.06 |

The mended book brings her up at all eight. With the old one she is lost at one of eight on the trunk, and at two with 313, seed 5 the same in both. What 313 does here is to move her account of the morning, by half a mile at seed 7, and the old book had no room for that.

**A figure told wrong before:** I gave the lead 0.57 of a mile for seed 7 at 00:50. That is the nearest she came in a trial that is not in this, with the turn at 0.8 of a mile. The old book's figure is 0.70, and on the other hand of the mark: north-east.

**On which side of the mark she passed, and what the order did** (each seed sailed again on bac12d8e with her place taken every minute; bearings are from the mark to her, in truth):

| Seed | The old book | The mended book | "The course for the Warner" carried out before the turn | After it |
|---|---|---|---|---|
| 1 | turned for Spithead at 176° | turned at 125° | 6 times | not once |
| 2 | turned at 122° | turned at 120° | 5 | not once |
| 3 | turned at 258° | turned at 258°, the same tick | not once: she weighed six cables from the mark and was turned within three minutes | not once |
| 4 | turned at 120° | turned at 131° | 7 | not once |
| 5 | **passed south-west of it at 0.51 (216°), untouched:** aground | turned at 121° | 7 | not once |
| 6 | turned at 81° | turned at 119° | 4 | not once |
| 7 | **passed north-east of it at 0.70 (35°), untouched:** aground | turned at 101° | 4 | not once |
| 8 | turned at 123° | turned at 134° | 3 | not once |

So with the mended book she passed the mark untouched on neither side at any seed, and it was never shaped back for. The trunk's frigate at seed 7 was turned at 132°, with the old book.

**The order holds only short of the mark,** as the book asks of every course in it. It asks that Spithead be over three miles off, and the mark is 2.73 miles from Spithead. Measured round the mark at every five degrees and out to five miles, by the three distances that the order asks: on the bearings from 225° by west and north to 25° it holds nowhere that has water. On the way from St Helens, south and east of the mark, it holds from the half mile outwards. The one side beyond the mark where it can hold is the north-east: from 0.53 of a mile off at 60°, from 0.82 at 45° in 2.6 fathoms, and from 1.43 at 30° in 2.1. There it brings her back towards the mark, away from the Horse. A bound of 2.8 miles would have it hold nearer in on that side. No seed came there with it. The half mile of the turn is not widened: by the chart session's measure the straight course for Spithead from 0.57 of a mile south-west of the mark crosses No Man's Land in 2.0 to 2.6 fathoms.

**One line more in the log.** In the minute in which the pilot boards, the book's checker says that this order and "the pilot aboard" (fill away) give contrary orders on the helm, and the later stands. It is said once in the passage, at seven seeds of the eight, and nothing comes of it.

**What else sails that book,** by a search of the tests, the tools and the scenarios:

| What | What it does with it | Moved |
|---|---|---|
| Truth 7-279 | Sails it whole | It passes again |
| The shipped day `spithead` | Sails it, seed 7 | It parts from the trunk with this mend. At seed 7 she comes up to Spithead, as on the trunk |
| `tests/test_scenarios.py`, "Spithead is a passage on the whole chart" | Begins the day and reads that no order of the book is refused. Nothing sailed | No: passes, with the whole of its file |
| `tests/test_log_lines.py`, "every book names places the chart has" | Gives each order of every book once | No: passes, with the whole of its file |
| Truths that read every scenario file (7-158, the patrols' squares, the headers' words) | Begin the day or read its words. Nothing sailed | No: they read nothing of the book, and are run with the whole of the known truths |

No gate day sails it, and no other scenario names it.

**The merchant passage's three pins,** to be passed by the ships session:

| Pin | Old | New |
|---|---|---|
| The passage: lines | 3157 | 3143 |
| The passage and truth 77: digest | `df9e0d2e3f011897` | `71b4e45674df76f9` |
| Truth 78: lines, twelve more than the passage's | 3169 | 3155 |
| Truth 78: digest | `9ab5c2beb3aca2a3` | `992d9707ce333a87` |

What the passer has to find: 3,141 lines the same; the anchorings at 57, 100336 and 116006; and her end at 48.327275 N, 4.494187 W, heading 5.832736, way -0.088575. Two lines are new, the refusals said at once at 117900 and 126000, and sixteen are gone.

**The checks on the mended tip** (the whole of the known truths with `--slow`, the 49 shipped days for 36 hours beside the trunk, the tests that read the whole tree) are told to the lead with its naming.
