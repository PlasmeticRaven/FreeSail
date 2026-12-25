FAIL

# The one joined tip de02c661: the officer's leave and the right man in the boat

Read and run on the stage d66f6533 (tree 5667084d), Python 3.11. The older saves are real ones, made on the trunk be8fab3c (and, for my earlier scenes, on e4f77855). Every model in it is a script; no agent program was started and no model's API was called. My scripts are in `joined-29/`.

**One must, where the two lines meet.** It is on 74764ff9 too, by the one case I ran there, and **I missed it in VERDICT-27**: I had not then sent our officer aboard another ship. The seam in `load_report` and `acts.py` is sound but for one case of the order. What I had found closed is still closed.

## MUST

**M1. Another ship's captain gives our officer leave for our ship, and takes our captain's away.** (Played.) The player has said "you may tack ship" to our officer, a scripted model, who then goes aboard the X in our boat. A scripted model is the X's captain.

| what the X's captain says to him | when he is home |
|---|---|
| he asks "whether I may set the royals"; "Yes, set the royals" | **he may set OUR royals**; our reading of him: "by the captain's word may set the royals" |
| "tell the officer ... to set the royals" | the same |
| he asks whether he may tack; "No, do not tack ship" | **our captain's leave to tack is gone**; the line that ended it is in the X's log |
| "tell the officer ... do not tack ship" | the same |

Saved while he was aboard the X and opened, both roads keep the same wrong leave.
Cause: `reports.keep_captains_word` takes any speaker at a station named "captain" for HIS captain. While he visits, the captain who speaks to him is the host's.
*Least mend, tried in a copy:* in `keep_captains_word`, a word from a captain's station to a visitor's station (`movement.is_a_visitors`) is no leave and ends none. Both answers then come right by play and by both roads. With it `test_knowledge`, `test_visitor_ashore` and `test_between_hulls`, fast tier: 214 passed (`trial_mend29.py`).

## SHOULDS

**S1. An older save made while our officer is visiting loses his leave by its checkpoint, and the reason given is not so.** By replay both orders stand. By checkpoint: "Leave the captain had given the officer of the watch, of the amazon, aboard the x has lapsed: tack ship; set the royals. The save is an older build's, and does not show whether he took it back since." Our own ship's log does show it. The hearing looks for him under his visitor's name, in the host's log. The same at 74764ff9.
*Least mend, not built:* hear a visitor by his own station's name in his own ship's log. If his captain may also have spoken to him aboard the host, that log must be heard too, in its turn, or a leave taken back there would stand.

**S2. An older save in which the player, visiting the X, gave HER officer leave: by checkpoint that leave stands, by replay it does not, and nothing is said.** The trunk's X officer was told "set the royals" and "you may heave to" by a visitor at the prompt, logged as the captain's. The ships session says that an older save says the same as play. By its checkpoint it does not. That game was played so on its own build, so I do not make it a must. The same at 74764ff9.

**S3. The prize master's old leave lapses in odd words.** Our officer, with leave, is given a prize. In an older save, by checkpoint: "Leave the captain had given the captain has lapsed: tack ship; set the royals." He is the captain now, and needs none.

## WHAT WAS ASKED

**1. The seam.**
*The order in `load_report`* (words heard, then the man put aboard). I set three of the trunk's saves so, with the man in the boat and in no boat, and did the two steps in both orders:

| who was left in no boat | words first, as built | man first |
|---|---|---|
| our officer, at his own station, with leave | both orders stand | the same |
| our captain | the same leave | the same |
| **our officer, who had been visiting, with leave** | **both lapse** | **both stand** |

So the order comes out wrong in one case, and S1's mend would cure it without a change of the order.
*`acts.py`.* `_with_its_person` and `_answer_heard` never act on one act: the first is an act of its own kind, the second runs on a journaled line. Each is given in its own turn (read). *By both roads:* of the eight scenes below saved on the trunk, five agree and three do not (S1, S2, and one refused "you may not", below). The same eight saved on the stage and opened: all agree.

**2. Scenes where the lines meet.** Every move is by the boat, in play.

| | on the stage |
|---|---|
| THE SHIPS SESSION'S: the captain aboard the X, "tell the officer to set the royals", "you may heave to" | our officer keeps what he had; the X's has none; "you may heave to" is refused: "You are a visitor aboard the X, and a visitor gives no order of her deck: ask Mr Bradley for it". By a save of the stage the same; by an older save, S2 |
| our captain away in a boat and home, then "do not tack ship" | the leave stood while he was away; only the tack is ended |
| the visiting captain says "no" aboard the X | ours is not touched, and the X's officer has none |
| ...then home, "you may tack ship" | heard, and added to what stood |
| our officer away and home | he has all he had |
| our watch manned while its officer has a prize, with leave given before he went | the new officer has none of it; what he is told himself is heard; both roads agree |
| our officer aboard the X, with her captain | M1 |

*One case for you to know:* the captain says "you may not tack ship" while his officer is away in the X. It is refused ("There is no officer of the watch at the station"), so the leave stands when he is home. By the checkpoint of an older save it is ended: that road hears the refused "no". It is the less, and unsaid.

**3. 413200d8 and 07404df3.**
- *413200d8:* closed. The real save of 37d with a fault forced in the hearing says "Nothing the captain had told or allowed the officer of the watch by name stands: ... It is to be asked for again.", and with the general authority given it adds "His general authority to work the ship stands." It does, and what he is told after is heard and kept.
- *07404df3:* 74764ff9's own word tests, run against the joined code: 45 passed (those chosen by name for the words of the leave, told, taken back and asked). I searched for no sentences, by your rule.
- My earlier scenes from VERDICTS 25 to 27, 17 of one ship, two of two ships and two answers: as they were.

**4. "Parted" by replay.** True of the log, and more alarming than the thing is. "From there the Amazon's log is another game's from the same beginning." In the save I took, two lines differ: the words "The officer of the watch may set the royals, by the captain's word." are added, and a "you may not" that was refused is now taken. The ships are in the same places to the last digit, at the save and half an hour on. From its checkpoint the game opens, says only that another build wrote it, takes an order and sails on. A *may*: say how many lines differ, or give the first of them.

**5. The three failures.** On this machine: `test_company_moved.py` for the xebec, 4 passed. Truth 7-905, in `test_replies_placed.py` with `--slow`: 19 passed. None of the three fails here.

**Mends undone (`plants29.py`),** against the tests of the leave and of the visitor in three files:

| undone | caught by |
|---|---|
| the man in no boat not put aboard at the load | `test_a_man_an_older_build_left_in_no_boat_is_aboard_his_ship_when_the_save_is_opened` |
| the general authority not spoken of after a fault in the hearing | `test_a_fault_in_the_hearing_opens_a_save_that_may_not_be_replayed[True]` |
| a visitor's word taken for the captain's | `test_a_visitor_has_not_her_captains_voice_by_her_book_nor_her_stations[aboard her]` (1 failed, 61 passed) |
| the captain's answer not heard in the replay of an older save | `test_an_answer_of_the_captains_is_heard_in_a_replay_of_an_older_save`, 3 cases (3 failed, 59 passed) |

The first two runs met my time limit after that one failure, so I ran a narrower choice again, stopping at the first failure, to name it. The script also holds a plant A, the two steps of the load in the other order; I did not run the tests against it.

**Tests run** on the stage: `test_knowledge`, `test_checkpoint`, `test_replay`, `test_captain`, `test_officer`, `test_between_hulls`, fast tier: 308 passed. `ruff check .` clean.

## NOT CHECKED

- The journals' side, the quay, the visitor's needs and signals, and the words of the leave: the other readers'.
- S1's mend, and M1's beyond the tests named.
- A captive's officer; a visiting officer whose own captain is aboard the host with him.
- The ships session's 47 files, and the rest of the suite; the browser.
