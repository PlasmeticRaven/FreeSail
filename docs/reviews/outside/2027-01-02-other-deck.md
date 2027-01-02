Trunk read `587809b65c6e8f8b50c6406b116d9ecdba9ce449`<br>
Windows 11 Home, build 26300, CPython 3.11.16<br>
2027-01-02 10:34:07 UTC · the outside reviewer · reply to Note 8

# Report 12 · What reaches the other deck

**First for the owner.** A seated visiting captain on the quarterdeck was given the first six words of two letters on the cabin table. Asking for Oriole by name gave him its location alone. On his own ship, before any visit, asking simply to read the letter disclosed the addressee and location when there was exactly one match across the ships. Both results reached the station through its actual tool reply. The initial state and readings I checked were clean.

My first three changes would be to keep inaccessible prose out of a choice of letters, refuse an unsupported errand before sending the boat away, and restore an unanswered call when loading by recorded acts. The boats and their people held up much better than these three results suggest. The best control is the officer who brought back a spoken answer. Both the visit and the limits of hearing worked.

[Station knowledge](#a--station-knowledge) · [Visits and saves](#b--visits-and-saves) · [Signals](#the-signal-at-the-save) · [Ordinary journeys](#c--ordinary-journeys) · [Prize](#eight-days-to-settlement) · [Windows and tow](#windows-and-tow) · [Runnable checks](deck_checks.py)

## How to repeat

Run from a clean checkout of the trunk hash above with its test dependencies. Copy [deck_checks.py](deck_checks.py) outside that checkout, or point the variable at this review's copy. It imports the game and its test helpers from the current directory. In PowerShell, with the review file one directory above the game, use

~~~powershell
$check = "../deck_checks.py"
$env:PYTHONUTF8 = "1"
$env:OPENBLAS_NUM_THREADS = "1"
python -B -u $check privacy
~~~

Replace `python` with the environment's interpreter if needed. The commands below use this convention. Output excerpts omit intervening lines and wrap long text. The probes print observations. A process returning zero means the probe finished, even when it shows a fault. No owner's save, real station, external service or private journal is needed. Temporary directories hold the test records. The elapsed times are observations on one machine.

The two ships are the frigate *Amazon* and the brig *Nancy*, using the orders from `tests/test_hails.py`. Tests of ships in company use the shipped `tender` instead, *Amazon* and the cutter *Raven*. The server bridge test runs in process with a scripted client. The other stations use the server desk directly with scripted replies. I distinguish a station receiving information from what a live player of that station might infer.

Fresh check at `c7e24c3fb48b431c8d3e8176ca1c423423d89847` · I repeated `privacy`, `signal`, `shore`, `exchange` and `prize` there. All five printed the same results as on the named baseline. All file and line references below use the baseline. I did not repeat the eight-day run on the later revision.

## A · Station knowledge

### Must · Two ways to learn what is on another deck

**Measured.** Cases 2, 4, 15 and 16. Same seed and initial positions. Bowen writes on his own ship, puts each unsealed letter on his cabin table and goes on deck. The station on the brig was never given the names to use in its first request. Neither evidence of a guess nor a successful read is necessary.

| Moment | Bowen aboard *Amazon* | Bradley at his station |
|---|---|---|
| One letter | Oriole on the cabin table | On *Nancy*, a bare request names Oriole and locates it in the frigate’s cabin. No body text. |
| Two letters | Oriole and Lark on that table | A bare request from *Nancy* names neither. A specific request confirms the correct name and location. |
| Two letters after crossing | Both still on the table | On *Amazon*’s quarterdeck as a visitor, the bare request gives names, author, time, location and both openings. The specific request gives location alone. |
| Legitimate handover | Bowen offers a third letter on deck | Bradley can take it, read it and return home with it. |

~~~text
python -B -u $check privacy
first [('state', []), ('readings', [])]
1 read the letter name True body False
1 the people name False body False
2 read the letter name False body False
where quarterdeck
2 read the letter name True body True
2 read the letter to Oriole name True body False
2 read the letter to Finch name False body False
~~~

The two markers searched were Oriole and Marigold. Both letters in the two-letter run deliberately have the same seven-word text. The desk result from `inward` includes this twice, once per item, even though the requested read is refused.

> beginning "Marigold at midnight beyond the two..."

The reverse direction in `outward` also returns the keeper’s identity to the other captain before contact. The independent player-facing control used the same scene with the brig writing and the player asking from the frigate. Its result included “the letter to Finch is in Mr Bradley's keeping”. The probes establish disclosures in replies. I have no evidence of the station receiving a remote letter's whole body through its first brief.

**Read and inferred.** In `freesail/orders/free.py:547–587`, a single match escapes before the ship restriction on several matches. The failed reach check in `free.py:388–414` and `freesail/world/things.py:620–636` then explains where the item is. For several, the fallback in `things.py:338–353` admits both host and home hulls. At `free.py:708–737`, the preview checks the seal, with no further test of the asker's reach. This is narrower than the old five-captain ambiguity of 269.

**Suggested check.** Before choosing one or several, restrict the list to what this person can be told exists. Use that list for ordinals and failure wording as well. Separately require a current right to read before quoting words. Keep the captain's ability to refer to his own papers left at home and to take an offered paper on another deck. Preserve a legitimate reader's ability to tell similar letters apart. The owner should decide how much a visitor may know of the existence of a host's unoffered papers. The previews can be fixed independently. Test a single remote item, two remote items, two out of reach while visiting, two in reach, sealed papers and a genuine offer. I did not exercise all of those controls in this review.

## B · Visits and saves

**Measured, worked for custody and return.** Cases 2, 4, 15, 16, 18. With the player visiting, he went down into his launch, pulled alongside, exchanged greetings with the seated host, offered a letter, took leave after acceptance and came home in his own launch. In the other direction the seated visitor came by his boat, received the letter on our deck and went home. In both the recipient was held by a station. The offer put the paper down before him, leaving him a genuine choice. See `freesail/orders/free.py:299–324`, `freesail/world/things.py:318–337` and `freesail/world/movement.py:1917–1966,2148–2192`.

~~~text
python -B -u $check outward
offer 720 By Captain Bowen, on the quarterdeck: gave the letter to Finch to Mr Bradley; the letter to Finch lies before Mr Bradley, for his own hand to take ('take letter to Finch').
back 920 Where am i: aboard the Amazon, on the deck. [('master', 'ship-1')]

python -B -u $check inward
0 control before (660, 'the ship', 'quarterdeck', 'quarterdeck', '', '') True
home (1130, 'ship-1', 'quarterdeck', '', 'master', 'ship-1') Where am i: aboard the Nancy, on the quarterdeck.
~~~

Each row has one save made after offer and before acceptance. The live control continues without reopening. The second cut in each direction is seventeen seconds off the minute. Times are the ticks at which the script first observes acceptance and homecoming. It checks for an open turn in five-second steps. The last pair in the excerpts identifies the keeper by post and home hull.

| Visitor and save tick | Live, take / home | Checkpoint | Transcript | Recorded acts |
|---|---:|---:|---:|---:|
| Player 720 | 720 / 920 | 720 / 920 | 720 / 920 | 745 / 960 |
| Player 737 | 737 / 947 | 737 / 947 | 737 / 947 | 747 / 962 |
| Station 660 | 660 / 1130 | 660 / 1130 | 660 / 1130 | 995 / 1555 |
| Station 677 | 677 / 1147 | 677 / 1147 | 677 / 1147 | 997 / 1557 |

Bradley ended up holding the paper in all sixteen continuations. The late actions in the right column led to the next test. These checks do not claim equality of every log line or resolution of faults 669 and 672.

### The signal at the save

**Must · Measured difference in opportunity to act.** In `tender`, the cutter’s captain stood by for a signal. The flagship sent her to Plymouth. The cutter saw it at 420, read it at 480 and had an open turn. Save at 482. Reattach the same station and wait for the door to give it the floor. The captain's orders are identical. The first difference is already present at reattachment.

~~~text
python -B -u $check signal
before 480 [(420, 'signal.seen'), (480, 'signal.read')] True
control [(420, 'signal.seen'), (480, 'signal.read')] ready True floor model read event True True
control 482 The answering pendant hoisted.
acts [(420, 'signal.seen'), (480, 'signal.read')] ready False floor game read event False True
acts 2102 The answering pendant hoisted.
~~~

The last two booleans check for the structured event name and the word Plymouth in the returned turns. The place name still appears. The log still contains the signal. In the live, checkpoint and transcript branches the flagship sees the answer at 600. In the acts branch it does so at 2220, **27 minutes of ship time later**. All four eventually get a plan ending at Plymouth. I did not run those four to arrival.

**Important control.** Give the same order at once instead of waiting for the floor.

~~~text
python -B -u $check signal-now
immediate None Your turn opened at your own order: what you sent was run in it.
acts 932 [(420, 'signal.seen'), (480, 'signal.read'), (482, 'signal.made')] [600] [('anchor', 'plymouth')]
~~~

Thus the measured delay applies to a client waiting to be called. The engine can still accept an unsolicited order. This is independent of real-time polling. I did not measure a live model's choice.

**Read.** `freesail/core/replay.py:589–607,1172–1194` selects or explicitly accepts acts and hands the station back. `freesail/agents/harness.py:1523–1556` resends an existing open sample on takeover but clears it on taking up after acts and moves the seen cursor to the end. `freesail/agents/remote.py:2619–2642` admits the early order. The documented conversation restart in `core/replay.py:2193–2197` does not tell an operator about the pending call.

**Recommendation.** If a station was awaiting its own reply when saved, give it one fresh observation on reattachment with the outstanding event and current circumstances. Keep a genuine unexpired stand-by asleep. Do not redeliver a completed order, restore a withdrawn station or assume that all old saves record enough to tell. Where the distinction cannot be recovered, say what was lost. Pin the first opportunity to answer, the number of answers and the receiving ship's acknowledgement. The final destination alone would pass every branch here.

### A flag and a voice

**Should · Measured boundary, owner decision.** In the two-ship scene, four ordinary attempts to show a white flag failed. A director’s spoken line through the carpenter announced it on the frigate. The brig saw the ordinary colours and did receive a genuine hail. Those outcomes are appropriate for speech alone. The gap is the absence of an effective order among the ones tried.

~~~text
python -B -u $check flag
start shown
hoist a white flag order.rejected
show a flag of truce order.rejected
hoist the flag of truce order.rejected
make the signal: flag of truce order.rejected
after speech shown words in station False
hail events [(255, 'hail.heard')]
hail in station True
~~~

`data/signals/basic/colours.yaml:71–79,96` and `freesail/world/flags.py:354–355,497–498` already represent the display. **Do not simply turn a ship into a cartel.** `freesail/world/signals.py:578–584` changes the nation returned under truce. I would separate an observable request to speak from accepting a truce. Let the other captain decide. I read the glass report and state, not pixels, and did not exhaust the vocabulary.

## C · Ordinary journeys

### Must · A boat sent to collect a man gets prices instead

**Measured.** Case 8. A seated officer went ashore and waited on the quay until the boat was home. Both his station and the captain could locate him. The captain’s second order was accepted explicitly by name. It cost 4,500 ticks between the order and the next check of his whereabouts. The boat itself returned at 7786.

~~~text
python -B -u $check shore
3290 send for Mr Pearce order.rejected Order not carried out ('send for Mr Pearce'): Mr Pearce is ashore; he cannot be sent for.
3290 send the boat ashore for Mr Pearce order.accepted Order: send the boat ashore for Mr Pearce.
errand prices
7790 where is Mr Pearce query.reading Where is Mr Pearce: Mr Pearce, ashore at Torbay, on the quay.
7790 come aboard By the officer of the watch: coming aboard.
10800 where am i Where am i: aboard the Amazon, on the deck.
~~~

**Read.** `freesail/orders/port.py:275–312,663–691` distinguishes another ship’s fetch from an ashore errand. `freesail/world/dealings.py:2927–2978,3058ff` starts with prices and recognises passengers going **with** the boat. The requested person following **for** did not become a pickup. The prompt answers as though the request were understood.

Reject an unrecognised purpose before dispatch. Keep the bare boat and explicit price request working. Where the officer can order his own return, say so. A supported pickup should resolve a particular person and landing, return that person with the same station, and report if the person is absent or declines. Test the name and location at both ends, not just a boat at the booms.

### What I would retain

| Cases | Repeat with `python -B -u $check` plus the word below | Output or last observation |
|---|---|---|
| 1 | `launch` | `1495 where am i query.reading Where am i: aboard the Amazon, on the deck.` Pulled clear, steered, set and took in the lug, unstepped and returned. Separate seated boat controls in the tests below. |
| 2, 4, 6 | `exchange` | `at once True True` and finally `boats False False`. Pearce went out while Powell came across. The captain spoke as a visitor. At 6660 Pearce was on deck at home and Powell reported himself aboard Raven. Both boats were back. |
| 3, 16 | `message` | `earshot [('visitor', True), ('host', True)] home log False` followed by `home log True`. Pearce carried a question, received “At noon” on Raven, returned and reported it on Amazon. |
| 5 | `prize` | The captor’s prize list gives Ward, eight crew and 16 prisoners. The prize’s own deck places Ward on the quarterdeck and counts 16. The captor’s local prisoner count is zero. These readings can agree. |
| 10, 15, 18 | `flag`, `signal`, `inward`, `outward` | The hail crosses. The signal is read and can be answered. The visitor and paper survive. The acts delay above is the outstanding difference. |

The message is a particularly useful positive control. I supplied the station’s words and checked who actually got them. I did not establish autonomous delivery by an unseated officer. In the exchange the other captain sent himself by his own order. This does not prove that an order from the flagship can compel him to visit. See `freesail/world/movement.py:1739–1776,1917–1966` and the baseline in `tests/test_standard_cases_people.py:39–163`.

### Eight days to settlement

**Measured.** Cases 5 and 12. Shipped `prize-home`, seed 7, no added orders in the long run, unaltered court date, 691,200 ticks. Elapsed 7,269 seconds on this machine alongside other review work. No need to run this for the quick checks.

~~~text
python -B -u $check settle
hour 1 tick 3600 elapsed 32 purse 0.0 prize None
hour 168 tick 604800 elapsed 6371 purse 0.0 prize None
hour 192 tick 691200 elapsed 7269 purse 2143.0 prize condemned
~~~

*Deux Frères* parted at 22560, landed 16 prisoners and announced a court at 25680. At 630480 the prize logged `prize.sentenced` and the captor logged `prize.money`. That is exactly seven days after arrival. The final reading gave £2,143 paid by the eighths, with £804 for the captain. This is an actual timed settlement, independent of the shorter court tests which can move a job forward.

**Must · Count after landing. Should · Notice on the captor's deck.** A second, independent start was run to 28800. From parting through that tick the search for the ship's name, “prize”, “court” or “brought in” on the captor's log found only the parting. The prize knew where she was. The captor's reading still said she was for Falmouth with sixteen prisoners, more than fifty minutes after they had been landed in the full run. I found no matching arrival report on the captor’s deck in that interval. I did not check every channel or prove that no later notice was possible.

~~~text
python -B -u $check arrival
court due 630480
captor 22560 squadron.parted Deux Frères parts company, to make her own way into Falmouth.
prize 25680 prize.court_sits The Deux Frères is brought in at Falmouth: the Vice-Admiralty court at Falmouth will sit on her in 7 days.
28800 the prizes query.reading The prizes: the Deux Frères, taken, under Mr Ward with a prize crew of eight and 16 prisoners, for Falmouth, parted, bearing S, 0.6 miles.
28800 the prize account query.reading The prize account: no prize money.
~~~

The full run's matching entry on the prize at 25680 was `prize.prisoners_landed`, “The prisoners, 16, are landed at Falmouth”. At `freesail/world/captive.py:836–859` landing empties the actual captive roster. `freesail/api/prize_readings.py:39–74` draws today's crew from a current muster but the prisoners from a stored figure. `freesail/world/prizes.py:1709–1716` records the court sitting on the prize. If the reading is a last report, date it and distinguish it from the number now aboard. If current, reflect the landing. Let the owner decide how the news travels to the captor. I would avoid instant knowledge across an ocean.

**Should · Two names for one court.** The prize’s arrival notice was “the Vice-Admiralty court at Falmouth will sit on her in 7 days.” The payment named “the High Court of Admiralty, the prize lying at Falmouth”. At `freesail/world/prizes.py:1695–1716` the forecast passes a constant false to the court name. At `freesail/world/prize_court.py:360–365,419–436,553–589` sentence and payment use the captor’s nation and port. Use the same court selection for both, including a salvage control. I checked consistency inside the game, not historical jurisdiction.

**Should · Command and language still need a ruling.** Separate short run, same scenario.

~~~text
python -B -u $check prize
master crew prisoners [('master', 'Mr Ward'), ('crew', 8), ('prisoners', 16)]
300 where is Mr Ward query.reading Where is Mr Ward: Mr Ward, on the quarterdeck.
~~~

From *Amazon*, `transfer Mr Pearce from the Amazon to the Deux Frères` was refused with “The Deux Frères is not yours to man”. `send the prize to Falmouth` was refused and the first suggestion was `sink the prize`. No suggested command was executed. `freesail/world/transfer.py:337–342,655–663` checks for a player ship, a former command or a ship given to the player. Prize possession alone did not satisfy it here. See also `freesail/orders/prize.py:1–12` and `freesail/world/prizes.py:535ff,720`. I would explain the existing destination and who has authority. The owner can decide whether the captor may change the prize crew directly. The controlled permanent transfer between commands in the tests below passed. I would leave the prize-specific part of 5 open.

## Windows and tow

**Case 19 · Measured, eight openings.** From the newer root, with a separate checkout at `dc7fd3ac4295ce84da52e58c7c6eeec37ea31f5b` in the indicated directory, run

~~~text
python -B -u $check builds ../FS12old
~~~

| Writer → reader | Checkpoint beside plain / seated game | JSON alone, plain / seated |
|---|---|---|
| Older → newer | checkpoint / checkpoint | transcript / acts |
| Newer → older | transcript / acts | transcript / acts |

All reached tick 186, noted a different build and took the next location query. In the reverse direction the older reader reported `the checkpoint beside it could not be read (it holds a thing of a kind a checkpoint may not hold, 'TopSpec')`. It fell back cleanly. Leave the allowlist intact. With the station, after ten additional ticks the relevant output was

~~~text
ready on attach True Where am i: aboard the Nancy, on the quarterdeck. 196
ready on attach False Where am i: aboard the Nancy, on the quarterdeck. 421
~~~

The first line is the accepted checkpoint. The second is the acts fallback waiting for the next turn. See `freesail/core/replay.py:3528ff` and the handback above. These two short synthetic games do not establish general backward compatibility.

**Tow · Measured.** `python -B -u $check tide` starts a frigate on the same Falmouth bank at 08:00, 20:00 and 14:00 using `tests/test_ground.py:500–518`. On both ebbs, launch and barge orders were refused with advice to wait for the flood or lay out a kedge. Neither had a tow after reopening. On the making tide the launch took the hawser. Adding the barge was explicitly refused while the launch was towing. `freesail/orders/boat.py:356–379` supports one active tow in this order, so I could not measure several boats pulling simultaneously. See `freesail/world/boats.py:555ff` and `freesail/world/ground.py:545ff,670ff`.

~~~text
checkpoint (303, True, True, [(1, 'ship.aground')])
(5703, False, True, [(1, 'ship.aground'), (5580, 'ship.afloat')])
matches True True
~~~

Both live and reopened runs floated at 5580 and matched in status and position at 5703. The ebb checks cover refusal and one minute beyond reopening. I did not wait through those two ebbs or compare the strength of different boats.

**Case 20 · Measured, partial.** `python -B -u $check page` uses the project’s isolated loopback harbour and a headless browser, with `FREESAIL_CHROMIUM` set to an installed browser executable. It begins at the first panel, types into the page and waits for the tick display. The first five frigate blocks come from `docs/primer/07-a-first-passage.md:13–182`. Help named the library. I deliberately mistyped help, recovered, sailed through the tack and wear orders, saved, and tried the console ending on the page. The page refused `replay voyage.json` and `quit`. Those are console instructions, so I would mark the change of interface in the primer. The three rejections below are the deliberate typo and those two commands.

~~~text
begin: A first passage
save voyage.json saved
outcomes ['order.rejected', 'ship.tacked', 'order.rejected', 'order.rejected']
tick 4380 errors 0
~~~

Starting again displayed the unsaved warning and left tick 4380 intact. See `freesail/ui/server.py:264,686ff`, `freesail/ui/harbour.py:1855–1857`. I did not claim a novice could discover every step or begin every other case unaided on this page.

## Test controls and limits

The following are separate targeted controls, run sequentially within each invocation, alongside other work. The slow tier was included for the named files and tests. No whole suite was run.

~~~text
python -B -m pytest -q -o addopts="" -p no:cacheprovider --slow tests/test_standard_cases_people.py tests/test_known_by_their_ship.py tests/test_boat_command.py tests/test_boat_names.py::test_two_boats_out_at_once_set_down_each_her_own_man tests/test_prize_court.py tests/test_ground.py::test_soft_ground_on_the_ebb_holds_her_till_the_flood_floats_her --tb=short
55 passed in 316.54s (0:05:16)

python -B -m pytest -q -o addopts="" -p no:cacheprovider --slow tests/test_company_moved.py::test_a_moved_officer_keeps_his_post_where_she_has_none_and_reads_by_his_rating_else tests/test_company_moved.py::test_a_save_with_a_transfer_replays_to_the_same_logs tests/test_visitor_ashore.py tests/test_consort_at_anchor.py tests/test_begin_over_a_game.py::test_help_at_the_pages_order_line_names_the_library tests/test_prize_scenarios.py --tb=short
67 passed in 1631.05s (0:27:11)
~~~

I would keep those controls. Add checks for the actual returned choices, the errand selected, and the first turn after a load. Each is cheap to observe well before the end of a voyage. I left 7, 9 and 13 for the navigation work as requested. I did not replay all twenty, re-fight 11, separately qualify 14 or 17, or test line of sight through land. This is an independent review, with no proposed change to physics, consent or the game tree.
