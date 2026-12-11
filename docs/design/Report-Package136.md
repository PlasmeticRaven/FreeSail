# Package 136: friend and foe, and the fight's small words

The owner's notes of play of 10 December 2026, notes 13, 14, 22 and 25 (`docs/playtests/2026-12-10-owner-notes-and-saves/`, `TRIAGE.md` beside it), built to the standard of the brief (`docs/dev/briefs/Brief-Package136.md`) and the lead's rulings of 10 and 11 December on the ground report and the discovery pass (the second agreed by the owner the same day, `docs/dev/CarriedForward-M7.md`). Truths 7-880 to 7-896, in `tests/test_friend_and_foe_136.py`. What moved in the old tests, old beside new, is in `docs/dev/TuningNotes.md` under "Package 136".

Every run here is on Python 3.11.18 (a virtual environment made from `/usr/bin/python3.11`; the container's default is 3.13). The branch is `claude/pkg-136`, made from the trunk at 88b5477.

## 0. The standard, and the rule built to it

**The principle** (the brief, put to the owner by the lead on 10 December): a rules-based captain never fires first on a ship that shows his own nation's colours. Doubt makes him wary; only a hostile act makes him fight.

**What a seaman of the time did** (each read in its page text, archive.org; paraphrased, not copied):

- William James, *The Naval History of Great Britain*, 1902 edition (Macmillan), vol. 6, pp. 142–144. The British brig-sloop *Primrose* and the British packet *Duke of Marlborough*, 12 March 1814, from the minutes of the court of inquiry. Neither made out the other's private signal. The *Primrose* fired a gun, hoisted her colours and chased; the packet fired first; the *Primrose* closed and hailed three times before she returned the fire, and a later hail found both British.
- James, vol. 5, pp. 275–276: the *Little Belt*, 1811. Her private signal unanswered, the captain hove to, double-shotted his guns, cleared for action and hailed; he did not fire on the silence.
- James, passim (vols. 3, 4, 6): strangers not under British colours who answered no private signal "were considered to be enemies" (the *Creole* and the *Astrea*, vol. 6). Silence settled who a stranger under other colours was, as the trunk's rule had it and the rule keeps.
- *Regulations and Instructions relating to His Majesty's Service at Sea*, 1808, section VI, art. VIII, p. 174: a strange sail at night in war, the ship got ready for action first.

**The rule as ruled and built, line by line** (the ground report's section 3; the lead's word of 10 December, "the rule of your section 3 stands, all ten lines", and its nine further words):

| Line | The rule | Where |
|---|---|---|
| 1 | Silence from a man of war under his own colours holds her **in doubt** (`recognised` with `enemy: None` and `doubt`), never an enemy by the signal alone. Under an enemy's colours, or none with a man of war's rig, as before. | `world/signalling.py` `_judge_challenges`, `recognise` |
| 2 | A wrong reply is an enemy, as before (the lead: "an act"). | the same |
| 3 | The challenge stays open after `none` or `wrong`: a right reply flying from her, whoever it was made to, or a right answer to his hail, clears her, so long as neither ship has fired on the other (the lead's item 4). After a shot the challenge closes. | `_watch_open`, `_reply_flying`, `_shot_between` |
| 3a | A hail answered rightly while the signal's clock runs clears her and closes the challenge; the later verdict never writes over it (the lead's item 3). The hailed captain reads the hailer's own words where he has a challenge open to her. | `_hailed_right`; `world/hail.py` `_read_hailer` |
| 4 | No challenge within a company: a ship under his orders, he under hers, both under one commander, or one squadron set; nor a prize of his own nation. | `_one_company`, `_challenge_strangers` |
| 5 | The reply goes up at once: `answer the private signal` is its own evolution, made by the signal hands (no hands of the watch bill), holding nothing of the ship, behind no work. The challenge itself still takes its turn. A privateer's bluff reply is unchanged (it is no captain's answer to the table). | `data/evolutions/answer_private_signal.yaml`, `evolutions/action_scripts.py` `AnswerPrivateScript`, `orders/signals.py` `_private` |
| 6 | A deck challenged that holds the table is told, urgent, when its reply is due and what a man of war makes of silence. The line wakes a sleeper. | `world/lookout.py` `_reply_due`; `world/knowledge.py` |
| 7 | In doubt of a man of war he beats to quarters and closes her to hail (the stimulus `stranger in doubt`, from passage and beating, in the King's ship's and the cruiser's doctrines; a chase given at once on entering `investigating a stranger`). The sail in doubt counts as a stranger for `a stranger in sight` and the chase. Cleared, the hands are piped down when their work lets them go. | `world/captains.py` `_in_doubt`, `_on_enter`; `data/captains/kings-ship.yaml`, `cruiser.yaml`; `_wary`, `_stand_easy` |
| 7a | A ship in doubt of a force his own overmatched rule would haul off from (a ship of the line, for a lone frigate) is neither closed nor run from; he hails her if she comes within hail (the lead's item 6). | `_doubt_overmatching` |
| 8 | Within hail he hails her, "What ship is that?". An answer in his side's words clears her; one naming an enemy's nation makes her an enemy by her own word; none within five minutes makes her one ("makes no answer to the hail either"). A ship the table answers answers at once. | `_hail_in_doubt`, `_hail_near`, `_hail_far` |
| 8b | A rules captain's ship answers the hail of doubt by her book at once only under her own colours. Under false colours she makes no answer (she cannot pass the hail, and will not give herself up to it), and is an enemy when its five minutes are out. Every other hail is answered as before (the lead's word of 11 December, agreed by the owner: what the ruse buys her is a closer range, or the chance to avoid the engagement). | `world/hail.py` `under_false_colours`, `deliver`; `_hail_far`, `_table_answers` |
| 8c | The hail of doubt sends for the hailed ship's captain wherever he is aboard, asleep or below, whoever keeps the officer's watch: `report.called` at the hail's tick, which wakes him (the lead's word of 11 December). Every other hail is package 139's. | `world/reports.py` `send_for_the_captain`; `world/hail.py` `deliver`, `hear_hail` |
| 8a | A ship whose answer is not the table's: the five minutes do not run out until her captain's station has had its turn (a reply to a sample opened at or after the hail). A station released or paused before its turn counts as having had it, and her book answers. The player at the console, with no seat, is on the game's clock. A door that never answers leaves her in doubt, and nobody fires: no cap is built (the lead's word on item 7). | `_held_turn_had`, `_table_answers`; `agents/harness.py` `_mark_captains_turn`, `_sync_captain` |
| 9 | Nothing else turns doubt to enmity; the far body judges by the same rule. | the same code, both bodies |

**The book's answer under false colours that the game had already** (the lead asked to be told before it was changed, if it was a thing the game has elsewhere). It has one: package 71's privateer under false colours lies at any hail by the merchant's table, under the flag she shows, with a name and a port of that nation (`data/captains/hail.yaml`, `answers.lie` and `lies`; `hail.answer_by_table`; `tests/test_signals.py`, "a privateer under false colours lies by the table and a King's ship names herself"). A King's ship under false colours has no lie in the table: she names herself, as the Hortense did. Neither is changed: `answer_by_table` is as it was, and every hail but the hail of doubt is answered by it as before. At the hail of doubt she is silent before the table is asked. The privateer's lie never met the hail of doubt by her doctrine: she bluffs the private signal with a wrong reply (`bluff_private_signal`), an enemy at once (line 2), and is never held in doubt. The one road where it could have met it, a privateer whose captain is a station that was silent to the signal and then released before the hail's turn, now gets silence by line 8b. So the lead's rule does not contradict the game's book, and nothing of package 71's was taken away.
| 10 | A struck ship: nobody fires on her, guns or small arms, and `engage` never takes her. | parts 2 and 3 |

**Where the mark of a station's turn is held, and how a replay comes by it** (the lead's word 1 on item 7). The harness writes it on the hull's rules-based captain, beside `seated`, as it already writes `seated` and `stand_in` (`Captain.station_turn_from`, the opening tick of the sample the captain's station last replied to; `Captain.station_paused`). It is written in `Harness._take_reply` for the captain's station, and in `_sync_captain` at a pause, a resume and a release. A reply is a recorded act of the station (the transcript, with its tick), and a replay delivers it again at the same tick, so the mark is written again at the same tick; a pause and a release are door acts, recorded and made again likewise. Nothing in the save's form is touched. The world reads the two attributes alone (`signalling._held_turn_had`, `_answers_by_table`); nothing under `freesail/world` or `freesail/combat` imports the agents' package for it (the one import there, in `captains.py`, is older). Truth 7-891 replays its save and gets the same verdicts at the same ticks, and the mark again.

**The two roads of a replay** (the lead's word of 11 December, on package 138, the replay, at gate that night). Truth 7-891 is to get the same verdicts by both roads: by the acts road (the stations' recorded acts delivered again at their ticks, which writes the mark again), and by a save with its replies placed (each reply holding the tick of the sample it answers, which 138 adds), once 138 is on the trunk. Package 138 had not joined the trunk when this hash was made (the trunk at 77ad9770), so **the acts road alone was measured**: the same verdicts at the same ticks, and `station_turn_from` 1,500 again. The second road is to be measured when 138 joins.

## 1. The four, reproduced on the trunk (the ground report)

Scenes of my own, rules captains only, no station held (the owner's saves are not given to builders). Each scene is now a truth's own world in `tests/test_friend_and_foe_136.py`.

- **Note 13: a consort judges her own commander an enemy.**
  - *Scene.* The player's razee, the frigate Robin and the brig-sloop Lynx, all British and in company, the two under her orders; a French corvette five miles off.
  - *What happened.* The razee's two replies were queued, one behind the other ("'Make the signal' will follow the same work"). At 420 the Lynx read the reply made to the Robin ("The razee makes a reply: a chequered flag ...") and, in the same tick, judged "The razee makes no answer to the private signal: a man of war under false colours, an enemy." Her own five minutes had run out 25 s before the reply made to her broke out.
  - *After.* She hauled off from her own commander for the two hours, and the right reply she read at 480 changed nothing.
- **Note 14: the musketry goes on after the strike.**
  - *Her own strike.* At 540 the marines stayed at `volley`, and at 780 "The marines fire by volley ... at a corvette".
  - *The enemy's strike.* The battery was held and the marines stayed at `volley`.
- **Note 22: `engage` by name.**
  - "engage a ship of the line on both sides" took the struck corvette.
  - "engage a sixty-four" in every spelling was refused "No sail in sight answers to 'a sixty four'; in sight: a corvette, a sixty-four."
  - "engage the sixty four on the larboard bow" was answered "Engage her to which side?".
  - "engage the corvette" took her though she had struck.
- **Note 25: the roll.**
  - "fire level" was refused ("'level' names no gun of hers").
  - "fire as they bear on any roll" kept the roll.
  - "fire on the uproll" and "fire on the downroll" were refused.

## 2. Declared: every difference in what a player or a model's seat is served

Each is a line of a log (the player's, a crewed hull's), a reading, an order's reply or a stand-by event. Where a station is seated, its samples carry its deck's lines as before.

**The private signal (part 1).**

1. **New line `signal.private_due`** (urgent), on a deck the private signal is made to, where she holds the table: "The private signal is made to us: our reply is due by 10:07; a man of war that makes none is held in doubt by her, and she will clear for action and close to hail us." It is said once per challenge, at the challenge's line. Its reach is `wakes`: a station asleep below is woken by it, as by a call.
2. **New stand-by events** `the private signal made to us` and `challenged` (the kind `signal.private_due`).
3. **`signal.private_judged` has new words**, and may now be followed by a later line on the same ship:
   - silence under our colours: "The frigate makes no answer to the private signal: a man of war under our colours, held in doubt until she answers it or our hail." (urgent; data `enemy: None`, `doubt: true`). This replaces "... a man of war under false colours, an enemy.";
   - "The frigate answers the private signal rightly, late: one of ours." (data `late: true`);
   - "The frigate has answered our hail rightly: one of ours." (data `late`, `by_hail`);
   - before the clock has run: "The frigate has answered our hail rightly: one of ours; the private signal is not waited for." (data `by_hail`);
   - "The frigate answers our hail as a French ship: an enemy." (data `hail: answered`);
   - "The frigate makes no answer to the hail either: an enemy." (data `hail: unanswered`).

   The stand-by `the private signal wrong` still wakes on a verdict of `none`, so it wakes on the doubt and on the hail's silence; `the private signal right` wakes on a late clearing.
4. **The reading `the private signal`**: a challenge's verdict may now read `right` after it read `none` or `wrong`.
5. **The hail of doubt**:
   - on the hailer's log, `hail.made` "Hailed a frigate by the trumpet: 'What ship is that?'." (data `doubt`);
   - on the hailed deck, `hail.heard` (urgent) with "; an answer is wanted ('say to her: ...'): a man of war that gives none is taken for an enemy". This line is new where the hailer is a far rules captain: before, his hail of the player's ship spoke only to her stations;
   - a far hailer's own story: "hailed X: 'What ship is that?'", "X answers: '...'";
   - **under false colours no answer is made to it** (line 8b): no `hail.answered` line where her book's answer was one, and her far story says "hailed by the ship: 'What ship is that?'; made no answer"; five minutes on, the hailer's "makes no answer to the hail either: an enemy." (Truth 7-435's frigate said "The French national ship Hortense" at the hail.)
   - **the captain is sent for at it** (line 8c): `report.called` on the hailed deck, at the hail's tick, where her captain is asleep or below. Where the rules keep the officer's watch it is "Mr Pearce sends for the captain: a frigate, within hail, hails us: ..." (before, the rules' officer sent the same words a tick after the hail, for any urgent line); where a station holds the officer's watch it is the deck's, "The captain is sent for: ...", where before nobody sent and a captain asleep below slept through the hail. A station so sent for resumes "Sent for: ...".
6. **A hail answered by her book** for a station released or paused before its turn: "Answered the hail by her book: '...'." on her deck; the hailer's `hail.answered` as for any hail.
7. **A `say to her: ...` from a deck held in doubt, or with a challenge open to her**, is read by the hailed ship's captain for her nation (before, only a hailed ship's answer was read, by the hailer).
8. **A reply to the private signal no longer waits for a hand.** Its evolution asks for none of the watch bill (the signal hands make it), so it is never queued behind other work: "Bend on the signal: the private signal's reply, by the signal hands at once (...)", the order's reply and the evolution's line. "'Make the signal' will follow ..." is never said of the reply now. The reply breaks out about 68 s after the order, whatever the watch is at (truth 7-886: 68 s during a wear; with a hand asked for, it waited for the wear to be done and broke out 384 s after the order, past the challenger's five minutes).
9. **The captains' lines**:
   - "beating to quarters (a man of war under our colours in doubt)";
   - "giving chase (to close and hail a man of war in doubt)";
   - "pipe down (she is one of ours)";
   - the state `investigating a stranger` entered from passage or beating for a ship in doubt.

   Gone: the state lines "evading ... hauling off from a razee, ... British colours" and "engaging" of a consort.
10. **No challenge within a company**: ships of one company (and a prize of their nation) no longer make the private signal to one another, so their lines (the challenge, the reply, the verdict) are gone from every deck that read them.
11. **The reading `a stranger in sight`**: a sail under our colours that her captain holds in doubt counts as a stranger, so the book's chase closes her.

**The strike (part 2).**

12. **`action.struck`**: "The colours are struck (...): the guns and the small arms fall silent and she lies to for her captor." where the marines or the small arms were firing or ready to; the same in the strike order's own reply ("the guns and the small arms fall silent"). Elsewhere the words are as before.
13. **No `action.musketry` line** from or at a struck ship. The marines' and the small arms' state reads `hold` after either strike.

**`engage` by name (part 3).**

14. **A refusal for words naming no sail** is now the lookout's own (the glass's and the hail's): "Nothing in sight answers to 'a brig'; the strangers: a corvette on the starboard bow, bearing W by S, distant four cables: ...; a sixty-four on the larboard quarter, ...". It replaces "No sail in sight answers to 'a brig'; in sight: a corvette, a sixty-four."
15. **A struck ship named alone** is refused: "A corvette has struck her colours: she is no mark for the guns."
16. **Which sail is taken**:
    - "a ship of the line" and "a sixty-four" (any spelling) take the sail the deck has made out so. Before the glass, a sixty-four the deck knows only as "a ship of the line" is not "a sixty-four", and the refusal lists her as "a ship of the line on the larboard bow";
    - a quarter's side word ("on the larboard bow") is her place, and no longer brings "Engage her to which side?";
    - a sail named by her quarter, her bearing or her distance (package 95's clauses) is the one that answers to them.

**The roll (part 4).**

17. **New replies**: "Fire on any roll: the gun captains wait for no roll, each fires as his gun bears." and "The gun captains fire on any roll already, each as his gun bears.". With "fire as they bear on any roll", the firing's reply follows. The refusal of "fire on the roll" now names 'fire on any roll'.
18. **New words read**: `fire on any roll`, `fire on either roll`, `fire level`, `fire at the level`, `fire as they bear on any roll`, `fire as she bears on any roll`. `fire on the uproll` and `fire on the downroll` (and `upward`, `downward`) are read as the up and the down roll instead of being refused.

## 3. The truths, and the changed copies

[TO FILL]

## 4. What moved, and why

[TO FILL]

## 5. The shipped scenarios, two hours each, the trunk beside the build

[TO FILL]

## 6. The trials and the slow tier's recorded days

[TO FILL]

## 7. The tiers on the hash

[TO FILL]

## 8. What was measured on which tree

[TO FILL]

## 9. Found and not mended

1. **Fault 78**, a merchant given a cruiser's errand, is accepted without remark as a King's ship (seen on the trunk: a `merchant brig` given "cruise off the Lizard" loads as `kings-ship`). It is carried already (the lead).
2. **`hail.model_holds_her` reads a station released from a ship's captain as holding her still**, because the station's holder stays in the World's agents. So the table never answers an ordinary hail of a ship whose captain's station was released. The private signal's road reads the harness's own marks (`seated`, `station_paused`) instead and is not touched by it. The hail's general road is not mended here.
3. **A privateer's bluff reply still waits its turn as any signal.** Line 5 is the captain's reply from the table; a guess at another's reply is no such thing, so it is left as it was.
4. **"Stands off out of her gunshot" (the lead's item 6) is built as "neither closes nor runs".** In doubt of a force his rule would haul off from, he keeps to his own business and hails her if she comes within hail. He does not haul his wind to keep out of her gunshot. That is a few lines more than the rest of item 6, so it was left at the lead's word ("If that is more than a few lines over what you have, build line 7 as written and say so").
5. **The commodore's book** is not given the road from passage to close a ship in doubt. He leads a convoy or a squadron, and only his station's book investigates. He still hails a ship in doubt that comes within hail.
6. **A wear given by a chase at quarters can fail.** The frigate of truth 7-884 is worn by her chase order with her guns' hands taken from her braces, and after a quarter of an hour the line is "Could not wear: she would not come round". This is the handling at quarters, not the private signal's.
7. **The hail of doubt and a sleeper: put to the lead, and now built (line 8c).** What the discovery pass said here ("wakes a station standing by, but not one asleep below") was half right. Measured afterwards on e217e7eb, a captain's station asleep below in the player's frigate was woken where the rules keep the officer's watch: the rules' officer sent for him a tick after the hail (1,501 for 1,500), as he does for any urgent line of the deck. Where a station held the officer's watch the rules' officer is silent (the duty is the holder's), and the captain slept through the hail. The lead ruled that the hail of doubt sends for him wherever he is; every other hail is package 139's.
8. **The far chase may never bring a doubtful ship within hail.** The far body's chase of a stranger closes to four cables by the true distance (`brains.HAIL_REACH_M`), and the hail of doubt is made when the lookout's estimate reads four cables or less. Measured with two far ships, a French frigate under British colours keeping company with the player's ship at 3.6 knots and the Amethyst chasing at up to 4.5 knots: the distance stayed between 823 and 1,023 m for twenty minutes, and she was not hailed. She stays in doubt and nobody fires, which the rule allows. The far chase is older than this package and is not changed (truth 7-895's far road places her within hail). The far captain's ordinary speaking within hail (`_spoken_if_within_hail`, the standard exchange) is not barred for a ship in doubt: no scene reaches a difference, because a far ship with a captain of her own under false colours is a privateer, who bluffs the signal and is an enemy at once, and a far ship with none answers nothing at the exchange.
9. **A ship under false colours that keeps out of hail stays in doubt** (the reader of the moved pins, on truth 7-435's old setup). With the Hortense bound for Brest, as the truth had her before, she is held in doubt at 1,080 and never hailed; the frigate is back on her station by 11,880, and the Hortense is still in doubt at 22,680 (the reader's measure, on e217e7eb). On the trunk she was an enemy at 1,080 by the silence. This is the owner's word of 11 December as written: what the ruse buys her is "a closer range or perhaps the ability to avoid the engagement". It is said here so that the lead can see it. The truth now keeps her within three cables, which the lead accepted.
