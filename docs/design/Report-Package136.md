# Package 136: friend and foe, and the fight's small words

The owner's notes of play of 10 December 2026, notes 13, 14, 22 and 25 (`docs/playtests/2026-12-10-owner-notes-and-saves/`, `TRIAGE.md` beside it), built to the standard of the brief (`docs/dev/briefs/Brief-Package136.md`) and the lead's rulings of 10 and 11 December on the ground report and the discovery pass (the second agreed by the owner the same day, `docs/dev/CarriedForward-M7.md`), and to the lead's word of 11 December, 14:28, which sent the hash first reported (d7f9b32b) back for one pass: a friend still fired on the player's own ship and took her (pass 2, below). Truths 7-880 to 7-899, in `tests/test_friend_and_foe_136.py`. What moved in the old tests, old beside new, is in `docs/dev/TuningNotes.md` under "Package 136".

Every run here is on Python 3.11.18 (a virtual environment made from `/usr/bin/python3.11`; the container's default is 3.13). The branch is `claude/pkg-136`, made from the trunk at 88b5477 and merged with it at cdf1ca89, at 77ad9770 (which moved documents only), at da390cea (which brought package 135's first step, the ship drawn through WebGL2: `client/`, four test files and two lists in `tests/conftest.py`, and documents; nothing under `freesail/` or `data/`) and at 10e79626 (which moved documents only); and for pass 2, once, at 37e1d473 (package 90's anchor words, package 135's step 1b, package 147's first step, Cartagena's heights, and documents; nothing it brought touches a file of this package's code).

**Pass 2, in short** (the lead's word of 11 December, 14:28; each line is in section 0, each difference served in section 2):
- **Rule 1.** A ship under her own colours, or showing none, answers the hail of doubt by her officer of the watch, at once and truly, whoever commands her: a rules captain, a station seated at his place, or the player. "Mr Pearce answers the hail: 'His Majesty's ship Amazon. And what ship is that?'." Her captain is still sent for and may say more. Under false colours nothing changes: she makes no answer unless her captain gives one. The owner's fault (the Amethyst and the player's British frigate, the player silent: an enemy at the five minutes, fired on and taken) is gone: at seeds 7, 11 and 23, awake, asleep with either watch, and with a station standing by, she is cleared at the hail and nobody fires in two hours (truth 7-897).
- **What the hailed deck is told** (item 3). Under false colours the hail says by when the answer is wanted. The lookout says what can be seen and heard of any sail making ready: her drum, her guns run out, her standing towards us. No line says what she means by it.
- **A reply made to another ship** counts only when it is right (item 4). **The reply-due line** is said only for a challenge of her own service, and wakes a seated captain once (item 5). **No colours** with a man of war's rig and no answer is doubt, hailed and answered by her officer (item 6). **False colours kept out of hail** stay in doubt at two hours, at quarters, and nobody fires (item 7, truth 7-899). **The far chase** restated by measure (item 8, section 9). **Small words** (item 9).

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
| 1 | Silence from a man of war under his own colours, **or showing none**, holds her **in doubt** (`recognised` with `enemy: None` and `doubt`), never an enemy by the signal alone. Under an enemy's colours an enemy, and under a neutral's a stranger to be spoken, as before. (No colours: the lead's item 6 of 11 December, 14:28; before it, no colours and a man of war's rig was an enemy.) | `world/signalling.py` `_judge_challenges`, `recognise` |
| 2 | A wrong reply is an enemy, as before (the lead: "an act"). | the same |
| 3 | The challenge stays open after `none` or `wrong`: a right reply flying from her, whoever it was made to, or a right answer to his hail, clears her, so long as neither ship has fired on the other (the lead's item 4). After a shot the challenge closes. A reply made to us, or to nobody, is read right or wrong; one made to another ship is read only when it is right by our table, never as wrong (the lead's item 4 of 11 December, 14:28: her answer to another's challenge is no answer to ours). | `_watch_open`, `_reply_flying`, `_shot_between` |
| 3a | A hail answered rightly while the signal's clock runs clears her and closes the challenge; the later verdict never writes over it (the lead's item 3). The hailed captain reads the hailer's own words where he has a challenge open to her. | `_hailed_right`; `world/hail.py` `_read_hailer` |
| 4 | No challenge within a company: a ship under his orders, he under hers, both under one commander, or one squadron set; nor a prize of his own nation. | `_one_company`, `_challenge_strangers` |
| 5 | The reply goes up at once: `answer the private signal` is its own evolution, made by the signal hands (no hands of the watch bill), holding nothing of the ship, behind no work. The challenge itself still takes its turn. A privateer's bluff reply is unchanged (it is no captain's answer to the table). | `data/evolutions/answer_private_signal.yaml`, `evolutions/action_scripts.py` `AnswerPrivateScript`, `orders/signals.py` `_private` |
| 6 | A deck challenged in her own service's form, that holds the table, is told, urgent, when its reply is due and what a man of war makes of silence. A challenge in another service's form has no line: her table has no reply to it, and its maker's rule is not hers (the lead's item 5 of 11 December, 14:28). The line wakes a sleeper, once: where a station is seated at the captain's place the officer sends no messenger after it. | `world/lookout.py` `_reply_due`; `world/knowledge.py`; `world/reports.py` `_WAKES_HIS_STATION` |
| 7 | In doubt of a man of war he beats to quarters and closes her to hail (the stimulus `stranger in doubt`, from passage and beating, in the King's ship's and the cruiser's doctrines; a chase given at once on entering `investigating a stranger`). The sail in doubt counts as a stranger for `a stranger in sight` and the chase. Cleared, the hands are piped down when their work lets them go. | `world/captains.py` `_in_doubt`, `_on_enter`; `data/captains/kings-ship.yaml`, `cruiser.yaml`; `_wary`, `_stand_easy` |
| 7a | A ship in doubt of a force his own overmatched rule would haul off from (a ship of the line, for a lone frigate) is neither closed nor run from; he hails her if she comes within hail (the lead's item 6). | `_doubt_overmatching` |
| 8 | Within hail he hails her, "What ship is that?". An answer in his side's words clears her; one naming an enemy's nation makes her an enemy by her own word; none within five minutes makes her one ("makes no answer to the hail either"). A ship the table answers answers at once. | `_hail_in_doubt`, `_hail_near`, `_hail_far` |
| 8b | **Rule 1** (the lead's word of 11 December, 14:28): a ship under her own colours, or showing none, answers the hail of doubt by her officer of the watch, at once and truly, whoever commands her: a rules captain, a station seated at his place, or the player. It is logged as his ("Mr Pearce answers the hail: 'His Majesty's ship Amazon. And what ship is that?'."); the words are her book's for her true name; her captain is still sent for (8c) and may say more. Under false colours she makes no answer (she cannot pass the hail, and will not give herself up to it) unless her captain gives one: the deck is told that an answer is wanted, by when, and what silence ends in, and she is an enemy when its five minutes are out. Every other hail is answered as before (the lead's word of 11 December, agreed by the owner: what the ruse buys her is a closer range, or the chance to avoid the engagement). | `world/hail.py` `officer_answers`, `under_false_colours`, `answer_wanted`, `deliver`, `hear_hail`; `_hail_far`, `_table_answers` |
| 8c | The hail of doubt sends for the hailed ship's captain wherever he is aboard, asleep or below, whoever keeps the officer's watch: `report.called` at the hail's tick, which wakes him (the lead's word of 11 December). Every other hail is package 139's. | `world/reports.py` `send_for_the_captain`; `world/hail.py` `deliver`, `hear_hail` |
| 8a | A ship under colours not her own whose answer is not the table's (under her own her officer has answered, 8b): the five minutes do not run out until her captain's station has had its turn (a reply to a sample opened at or after the hail). A station released or paused before its turn counts as having had it, and her book answers. The player at the console, with no seat, is on the game's clock. A door that never answers leaves her in doubt, and nobody fires: no cap is built (the lead's word on item 7). | `_held_turn_had`, `_table_answers`; `agents/harness.py` `_mark_captains_turn`, `_sync_captain` |
| 8d | What the deck sees and hears of a sail making ready to fight, whoever she is (the lead's item 3 of 11 December, 14:28: the deck must not learn it from the first broadside): her drum beating to quarters, heard within a mile; her guns run out on the side she shows us, seen at a look by day within two miles, and between the looks in the second it is done; her standing towards us, or bearing down from to windward, within two miles, her head within two points of us and closing. Said once as it comes; nothing of what she means by it. | `world/lookout.py` `_making_ready`, `between_looks`, `_readiness_state`; `world/reports.py` `REPORTABLE`; `agents/agent.py` `LOOKOUT_KINDS` |
| 9 | Nothing else turns doubt to enmity; the far body judges by the same rule. | the same code, both bodies |
| 10 | A struck ship: nobody fires on her, guns or small arms, and `engage` never takes her. | parts 2 and 3 |

**The book's answer under false colours that the game had already** (the lead asked to be told before it was changed, if it was a thing the game has elsewhere). It has one: package 71's privateer under false colours lies at any hail by the merchant's table, under the flag she shows, with a name and a port of that nation (`data/captains/hail.yaml`, `answers.lie` and `lies`; `hail.answer_by_table`; `tests/test_signals.py`, "a privateer under false colours lies by the table and a King's ship names herself"). A King's ship under false colours has no lie in the table: she names herself, as the Hortense did. Neither is changed: `answer_by_table` is as it was, and every hail but the hail of doubt is answered by it as before. At the hail of doubt she is silent before the table is asked. The privateer's lie never met the hail of doubt by her doctrine: she bluffs the private signal with a wrong reply (`bluff_private_signal`), an enemy at once (line 2), and is never held in doubt. The one road where it could have met it, a privateer whose captain is a station that was silent to the signal and then released before the hail's turn, now gets silence by line 8b. So the lead's rule does not contradict the game's book, and nothing of package 71's was taken away.

**Where the mark of a station's turn is held, and how a replay comes by it** (the lead's word 1 on item 7). The harness writes it on the hull's rules-based captain, beside `seated`, as it already writes `seated` and `stand_in` (`Captain.station_turn_from`, the opening tick of the sample the captain's station last replied to; `Captain.station_paused`). It is written in `Harness._take_reply` for the captain's station, and in `_sync_captain` at a pause, a resume and a release. A reply is a recorded act of the station (the transcript, with its tick), and a replay delivers it again at the same tick, so the mark is written again at the same tick; a pause and a release are door acts, recorded and made again likewise. Nothing in the save's form is touched. The world reads the two attributes alone (`signalling._held_turn_had`, `_answers_by_table`); nothing under `freesail/world` or `freesail/combat` imports the agents' package for it (the one import there, in `captains.py`, is older). Truth 7-891 replays its save and gets the same verdicts at the same ticks, and the mark again.

**The two roads of a replay** (the lead's word of 11 December, on package 138, the replay, at gate that night). Truth 7-891 is to get the same verdicts by both roads: by the acts road (the stations' recorded acts delivered again at their ticks, which writes the mark again), and by a save with its replies placed (each reply holding the tick of the sample it answers, which 138 adds), once 138 is on the trunk. Package 138 had not joined the trunk when this hash was made (the trunk at 10e79626), so **the acts road alone was measured**: the same verdicts at the same ticks, and `station_turn_from` 1,500 again. The second road is to be measured when 138 joins.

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

Each is a line of a log (the player's, a crewed hull's), a reading, an order's reply or a stand-by event. Where a station is seated, its samples carry its deck's lines as before. Items 1 to 18 are the hash first reported's, as they now stand; items 19 to 27 are pass 2's, and where one changes an earlier item it says so there.

**The private signal (part 1).**

1. **New line `signal.private_due`** (urgent), on a deck the private signal is made to, where she holds the table: "The private signal is made to us: our reply is due by 10:07; a man of war that makes none is held in doubt by her, and she will clear for action and close to hail us." It is said once per challenge, at the challenge's line, and only for a challenge in her own service's form (item 24). Its reach is `wakes`: a station asleep below is woken by it, as by a call (and, where a station is seated at the captain's place, not called again after it: item 25).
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
   - on the hailed deck, `hail.heard` (urgent). This line is new where the hailer is a far rules captain: before, his hail of the player's ship spoke only to her stations. Under false colours it adds "; an answer is wanted by 10:30 ('say to her: ...'): a man of war that gives none is taken for an enemy" (item 21); under her own colours, or none, nothing is added, and her officer answers it (item 19);
   - a far hailer's own story: "hailed X: 'What ship is that?'", "X answers: '...'";
   - **under false colours no answer is made to it** (line 8b): no `hail.answered` line where her book's answer was one, and her far story says "hailed by the ship: 'What ship is that?'; made no answer"; five minutes on, the hailer's "makes no answer to the hail either: an enemy." (Truth 7-435's frigate said "The French national ship Hortense" at the hail.)
   - **the captain is sent for at it** (line 8c): `report.called` on the hailed deck, at the hail's tick, where her captain is asleep or below. Where the rules keep the officer's watch it is "Mr Pearce sends for the captain: a frigate, within hail, hails us: ..." (before, the rules' officer sent the same words a tick after the hail, for any urgent line); where a station holds the officer's watch it is the deck's, "The captain is sent for: ...", where before nobody sent and a captain asleep below slept through the hail. A station so sent for resumes "Sent for: ...".
6. **A hail answered by her book** for a station released or paused before its turn: "Answered the hail by her book: '...'." on her deck; the hailer's `hail.answered` as for any hail. Since pass 2 this comes only under colours not her own, after her captain has hoisted his own (truth 7-896): under her own colours her officer has answered at the hail (item 19).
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

**The lead's word of 11 December, 14:28 (pass 2).** Each of the following is new since the hash first reported (d7f9b32b), and is served to the player and to every seat that reads the deck's log.

19. **Rule 1: the hail of doubt answered from her deck.** A ship under her own colours, or showing none, hailed in doubt ("What ship is that?") is answered at once by her officer of the watch, whoever commands her: her rules captain, a station seated at his place, or the player. The line is a new form of `hail.answered` on her deck, "Mr Pearce answers the hail: 'His Majesty's ship Amazon. And what ship is that?'." (the man bound to the officer's station, whoever keeps his watch, a rule or a seat; "The officer of the watch answers the hail: ..." where the world keeps no people), data `by`. The words are her book's for her true name. Before, a rules captain's ship answered by her book ("Answered a frigate's hail: '...'."), and a ship held by the player or a station answered nothing until the player or the station did, and was an enemy five minutes on if they did not. Her captain is still sent for (line 8c, `report.called`), and a station holding him is still woken and may say more. Where the hailer is a far rules captain, his story gains "Amazon answers: '...'" and he takes her nation from the answer at once.
20. **The hail heard under her own colours no longer says an answer is wanted.** `hail.heard` on her deck is "A frigate, within hail, hails us: 'What ship is that?'." with nothing after it.
21. **Under false colours the hail says by when.** "A frigate, within hail, hails us: 'What ship is that?'; an answer is wanted by 10:30 ('say to her: ...'): a man of war that gives none is taken for an enemy." (the time is the hailer's five minutes from the hail). Before, it said "an answer is wanted ('say to her: ...')" with no time. Nothing else changes under false colours: no answer is made for her.
22. **No colours.** A man of war showing no colours that makes no answer to the private signal is held in doubt, as one under our colours: "The frigate makes no answer to the private signal: a man of war showing no colours, held in doubt until she answers it or our hail." (urgent; data `enemy: None`, `doubt: true`). Before, she was "makes no answer to the private signal: an enemy." The hailer beats to quarters, closes and hails her, and her officer answers (item 19).
23. **A reply made to another ship.** A reply to the private signal made to another ship is read only when it is right by the reader's table: "answers the private signal rightly" as before. A wrong one, or one in another service's form, made to another ship is no answer to us, and the verdict is the silence's. Before, a reply made to anybody was read, right or wrong, so a Danish merchant brig answering another ship's challenge in her own service's form was judged "answers the private signal wrong: a stranger under false colours, an enemy."; now, at the five minutes, "The merchant brig makes no answer to the private signal: a stranger, to be spoken." (truth 7-884 b; on the hash first reported the enemy came at 540, a minute after the reply flew). The lookout's line of the reply she flies ("The merchant brig makes a reply: a red pendant at the fore topmast head.") is said as before. A reply made to us, or to nobody, is read as before, right or wrong.
24. **The reply-due line only for a challenge of her own service.** `signal.private_due` is said only where the challenge flying is her own table's challenge for the light. A challenge in another service's form (a French ship's challenge of a British frigate) has no line: her table has no reply to it, and what its maker makes of silence is not her service's rule.
25. **The reply due wakes a seated captain once.** Where a station is seated at the captain's place, the officer sends no messenger after the reply-due line (the line itself reaches the station, which wakes on it). Before, a station standing by was woken at the line and sent for a tick after it ("Mr Pearce sends for the captain: ..."). Where the rules command her, the officer sends for the rules captain as before.
26. **A sail making ready to fight, as the deck sees and hears it** (the lead's item 3). New lines from the lookout, of any sail in sight, on the deck's log and the lookout station's samples (`LOOKOUT_KINDS`), and reported by the rules' officer to a captain below (`REPORTABLE`, as the lookout's other lines):
    - `lookout.drum` (notable): "The frigate abeam to larboard beats to quarters: her drum is heard." when a crewed sail within a mile goes to quarters;
    - `lookout.guns_out` (urgent): "The frigate on the starboard quarter runs out her guns." when the guns on the side she shows us are run out, seen within the look's reach by day (`glass_tier`), at the second it is done; or "... has her guns run out." when she is first made out so. A far ship's guns count as run out while she is engaging;
    - `lookout.towards` (notable): "The frigate abeam to larboard bears down on us." from to windward, or "... stands towards us." from to leeward, when a sail under way within two miles has her head within two points of us and the distance closing; said again only after she has kept off us for ten minutes together.

    The guns line is urgent, so a captain below or asleep is sent for at it, as for any urgent line of the deck ("Mr Pearce sends for the captain: the frigate on the starboard quarter runs out her guns."; a station holding the captain resumes on it). The drum and the standing towards are reported to a captain below and awake by the officer's messenger ("Mr Pearce sent down to the captain, ...: the frigate abeam to larboard bears down on us."), and by night are calls. None says what she means by it. Seen in the silent player's scene under false colours (truth 7-898, seed 7): "The frigate abeam to larboard bears down on us." at 600, the hail with its time at 1,500, "The frigate on the starboard quarter runs out her guns." at 2,326 and her first shot at 2,337.
27. **Small words.** "Answered a frigate's hail: '...'." for "Answered A frigate's hail: '...'." (the hailer's words in lower case within the sentence).

## 3. The truths, and the changed copies

All in `tests/test_friend_and_foe_136.py`, each reading the ship's state or the log by itself; 7-435 is reworded in `tests/test_flags.py` (section 4).

| Truth | What it holds |
|---|---|
| 7-880 | Her own strike holds the marines and the small arms; no musket is fired from her after. |
| 7-881 | The enemy's strike holds the marines laid on her; no musket is fired at her after. |
| 7-882 | "engage a ship of the line", "the ship of the line", "a sixty-four", "a sixty four", "the sixty-four", "sixty-four" (each "on both sides"; six spellings) take the sixty-four the deck has made out by the glass, never the struck corvette. |
| 7-882 b | A quarter's side word is her place, not the guns' side; with no side said after engaging the corvette to starboard, the guns keep their side (the owner's case). |
| 7-882 c | A struck ship is never the mark by name; named alone she is refused in words. |
| 7-883 | `fire on any roll`, `fire level`, `fire at the level`, `fire on either roll` each clear the roll. |
| 7-883 b | `fire on the uproll` and `fire on the downroll` are read; `fire as they bear on any roll` clears the roll and sets the firing. |
| 7-884 | A consort answering late is held in doubt and cleared by her reply (scene 1); the pipe-down after the clearing when the hands' work lets them go. |
| 7-884 b | A reply made to another ship counts only when it is right: a Danish merchant brig flying a reply made to `ship-77` is "a stranger, to be spoken" at the five minutes, never an enemy by it (pass 2, item 4). |
| 7-885 | Ships of one company never challenge one another (scene 2): the razee, the Robin, the Lynx and a French corvette. |
| 7-886 | The reply goes up at once whatever the hands are at (scene 3): 68 s after the order, in a wear. |
| 7-887 | The player's log says the reply is due and by when (scene 4); the hail of doubt is heard, and under her own colours her officer answers it at the hail's tick, one `hail.answered` (rule 1). |
| 7-887 b | A challenge not of her own service's form (a French frigate under British colours, challenged in the British form) puts no reply-due line on her log (item 5). |
| 7-887 c | The reply-due line wakes her captain's station once: one `agent.resumed` for it, and no `report.called` after it (item 5). |
| 7-888 | A silent man of war under his own colours (a revenue cutter with no table) is closed, hailed, and cleared by her answer (scene 5). |
| 7-888 b | The player's frigate showing no colours, silent to the challenge: held in doubt ("showing no colours"), hailed, answered by Mr Pearce, cleared, piped down, no shot (item 6). |
| 7-889 | A hail answered rightly before the signal's clock runs out clears her and closes the challenge. |
| 7-890 | A lone frigate in doubt of a seventy-four neither closes nor runs: two hours, no investigating, no evading, no shot. |
| 7-891 | Under colours not her own (a French frigate under British colours), a station hailed has its turn before her silence is judged (a late door): answered, she is one of ours; said nothing of it, an enemy at the reply's next minute; never answering, in doubt and no shot between them for the 6,000 s after the hail (scene 5's "no shot from him unless she gives him cause"). Its save replayed gives the same verdicts at the same ticks. (Pass 2: the scene was her own British frigate's; under her own colours her officer now answers at once, 7-892.) |
| 7-892 | Under her own colours, a station seated at her captain's place: her officer answers the hail at its tick, before the station's turn; one of ours a minute on; the station's release afterwards changes nothing; piped down; no shot in the hour (rule 1; pass 1's truth was her book's answer at the release). |
| 7-893 | An enemy by her silence is cleared by a right reply seen later, unless a shot was fired by either first: the player's British frigate under French colours, an enemy by the private signal's silence, then her own colours and her reply (pass 2: the scene was the hail's silence under her own colours, which her officer now answers). |
| 7-894 | The hail of doubt sends for the captain asleep below: in the rules' officer's words, or the deck's where a station keeps the officer's watch (line 8c). |
| 7-895 | Under false colours she makes no answer to the hail of doubt and is an enemy five minutes on, far to far and from a full hull; under her own colours she answers by her book and is one of ours (line 8b). |
| 7-896 | A French frigate under British colours, her station released before its turn: her captain hoists his own colours before his book answers the hail, as what she is, an enemy. |
| 7-897 | **The owner's fault, mended.** The Amethyst and the player's British frigate under her own colours, the player silent, two hours, at seeds 7, 11 and 23; the player awake, asleep with the rules' officer's watch, asleep with a station's watch, and the captain's station (the fake) standing by: in every case her officer answers the hail at its tick ("Mr ... answers the hail: 'His Majesty's ship Amazon. ...'", whichever officer has the watch), she is cleared a minute on, the Amethyst pipes down, her captain is sent for where he is below, no shot is fired between them, and she is neither struck nor taken (rule 1; twelve cases). |
| 7-898 | The silent player under false colours (French under British colours): no reply-due line; one urgent hail saying by when the answer is wanted and what silence ends in; no answer made for her; an enemy at the five minutes; and before the first shot at her, the deck has been told the Amethyst stands towards her (or bears down) and runs out her guns (items 1 and 3). |
| 7-899 | A French frigate under British colours who never comes within hail (bound for Brest): in doubt at two hours, the frigate at quarters, no hail, no shot (item 7). |

**The six scenes of the standard**: 1, a late right reply: 7-884, 7-884 b (and 7-893); 2, ships of one company: 7-885; 3, a captain at other work: 7-886; 4, the player's log: 7-887, 7-887 b, 7-887 c, 7-898; 5, the silent man of war: 7-888, 7-888 b, 7-890 (two hours, no shot), 7-891 (no shot while she gives him no cause), 7-892, 7-893, 7-895, 7-897 (two hours, no shot, at three seeds), 7-899 (two hours, no shot); 6, the struck ship: 7-880, 7-881, 7-882 c.

**The changed copies.** Each is a worktree of 7aac600f with one mend taken out, and the truths it is for run on it (`-k`, two workers); the table says which failed and which passed on the copy. Copy V also runs `tests/test_flags.py` and `tests/test_known_truths.py` for truth 7-435.

| Copy | Mend taken out | Truths run (`-k`) | Failed on the copy | Passed on the copy |
|---|---|---|---|---|
| A | her own strike holds no small arms | `test_truth_7_880` | 7-880 | none |
| B | the enemy's strike holds no small arms | `test_truth_7_881` | 7-881 | none |
| C | engage's _mark as the trunk's | `test_truth_7_882` | 7-882 [engage a ship of the line on both sides]; 7-882 [engage a sixty four on both sides]; 7-882 [engage a sixty-four on both sides]; 7-882 [engage sixty-four on both sides]; 7-882 [engage the ship of the line on both sides]; 7-882 [engage the sixty-four on both sides]; 7-882 b; 7-882 c | none |
| D | the quarter's side word read as the guns' | `test_truth_7_882_b` | 7-882 b | none |
| E | a struck ship not filtered from those named | `test_truth_7_882_c` | 7-882 c | none |
| F | 'fire on any roll' clears nothing | `test_truth_7_883_the_roll` | 7-883 [fire at the level]; 7-883 [fire level]; 7-883 [fire on any roll]; 7-883 [fire on either roll] | none |
| G | 'uproll'/'downroll' read as separate words only | `test_truth_7_883_b` | 7-883 b | none |
| H | 'fire as they bear on any roll' sets no firing | `test_truth_7_883_b` | 7-883 b | none |
| I | line 1: silence under his own colours an enemy (the trunk's verdict) | `884 or 887 or 888 or 890 or 891 or 893` | 7-884; 7-887; 7-888; 7-890; 7-891 [answers the hail]; 7-891 [never]; 7-891 [says nothing of the hail]; 7-893 [False]; 7-893 [True] | none |
| J | line 3: a judged challenge never looked at again | `884 or 888 or 891 or 893` | 7-884; 7-888; 7-891 [answers the hail]; 7-891 [never]; 7-891 [says nothing of the hail]; 7-893 [False]; 7-893 [True] | none |
| K | line 4: only a ship under his own orders is no stranger (the trunk's test) | `885` | 7-885 | none |
| L | line 5: the reply waits its turn as any signal | `886` | 7-886 | none |
| M | line 6: no line of the reply due | `887` | 7-887 | none |
| T7 | line 7: no beat to quarters, no stimulus to close her | `884 or 888` | 7-884; 7-888 | none |
| N | item 6: a doubt of a force he could not fight closed like any other | `890` | 7-890 | none |
| O | line 8: no hail of doubt | `887 or 888 or 891 or 895` | 7-887; 7-888; 7-891 [answers the hail]; 7-891 [never]; 7-891 [says nothing of the hail]; 7-895 [far to far]; 7-895 [under false colours]; 7-895 [under her own colours] | none |
| P | item 3: a hail answered before the clock not read | `889` | 7-889 | none |
| Q | item 4: a shot does not close the challenge | `893` | 7-893 [True] | 7-893 [False] |
| R | item 7: a station's turn not waited for | `891` | 7-891 [answers the hail]; 7-891 [never]; 7-891 [says nothing of the hail] | none |
| S | item 7: released before its turn, her book does not answer | `892 or 896` | 7-892; 7-896 | none |
| U | the hail of doubt sends for nobody | `894` | 7-894 [a station at the officer's]; 7-894 [the rules' officer] | none |
| V | under false colours her book answers the hail of doubt | `895 or 896 or succession_unanswered or 7_435` | test_flags succession; 7-435; 7-895 [far to far]; 7-895 [under false colours] | 7-895 [under her own colours]; 7-896 |
| W | her book silent at the hail of doubt whatever her colours | `895 or 896 or 892 or 888` | 7-888; 7-892; 7-895 [under her own colours]; 7-896 | 7-895 [far to far]; 7-895 [under false colours] |

**Every one of the 34 cases of the truths fails on at least one copy.** Where a case passes on a copy, the mend taken out there is not the one it holds:
- 7-893 [False] (no shot) passes on copy Q, which takes out only the closing at a shot.
- 7-895's own-colours case and 7-896 pass on copy V, which takes out only the silence under false colours. 7-896 passes there because her captain hoists his own colours before his book answers.
- 7-895's false-colours cases pass on copy W, which silences her whatever her colours.

Each fails where its own mend is out: 7-893 [False] on I and J, 7-895's own-colours case on O and W, 7-896 on S and W, and the false-colours cases on V and O.

Copies I to S, T7, U, V and W were first run on this hash. Copy N's first form took out only half of item 6's guard (`False and A or B` leaves B, the rank clause that catches a seventy-four), and 7-890 passed on it. With the whole guard out, 7-890 fails: the frigate investigates the seventy-four at 480, hails her, judges her an enemy at 2,280 and evades her. The table shows the copy mended. 7-895's own-colours case and 7-896 failed on no copy at first, so copy W was added, and copies O and S were given them to run.

## 4. What moved, and why

Every pin that moved is in `docs/dev/TuningNotes.md` under "Package 136", old beside new, with its reason and its reader. In short:

- **Truth 7-435** (`tests/test_flags.py`'s succession test, which it runs): the Hortense under false British colours, silent to the British, Spanish and Portuguese challenges, was an enemy by the silence. Now she is held in doubt (1,080), he beats to quarters, hails her within hail (1,140), she makes no answer to the hail under colours not her own, and five minutes on (1,440) "The frigate makes no answer to the hail either: an enemy." She keeps company within three cables so that she can be hailed (accepted by the lead). The challenges, their forms and their timings are as they were. The discovery pass's road, where she answered the hail "The French national ship Hortense", is gone, as the lead ruled.
- **The station-stranger trial**: 819 lines for 818, digest 345cfa38bf66bd00 for 44c4e7636c10355d. The Palinure's wrong reply goes up at once (9,911 for 10,232, when it waited behind her wear and her own private signal), so the frigate judges her "answers the private signal wrong: an enemy" at 9,960 for "makes no answer: an enemy" at 10,140. Nine lines differ in their words, and sixteen in their data alone (the reply's evolution named; fifteen figures of the helm, the trim and the lookout downstream, differing from the third significant figure to the ninth). The states, the books and the hail ticks are the same.
- **The new evolution's counts**: `test_hands.py` (the evolutions asking for no hand of the bill: the routine's two and the reply), `test_held_work.py` (its row; 27 ship works by file for 26), `test_agents.py` (116 evolutions for 115), `test_diana.py` (116, 88 and 28 for 115, 87 and 28), and `freesail/core/checkpoint_names.py` (335 names for 334, written by its tool).

**Read by others than the builder.** Reader A read every moved pin of the discovery pass's answers (e217e7eb against cdf1ca89). It passed rows 2 to 7, and corrected three accounts, which are mended:
- the station-stranger digest moved for thirteen more events than the nine lines;
- the frigate's own reply going up at once was no change;
- "a wear's quarter hour" was overstated (the wear took 448 s, and with a hand asked the reply was up 384 s after its order).

It also found that truth 7-435's old setup, the Hortense bound for Brest, leaves her in doubt for good (section 9, item 9). Reader C read truth 7-435's road as the lead's word of 11 December made it, and the corrected accounts, on 7aac600f against cdf1ca89. It traced the road on both trees (hoists at 253, 553 and 853 on both; at 1,080 an enemy on the trunk and doubt with quarters on the build; the hail at 1,140; no answer; an enemy at 1,440; no gun order before). It found nothing loosened: the forms, the spacing and `enemy: True` are all still pinned, the last as an exact record. With `under_false_colours` made false, both tests fail. It measured the evolution's figures again (the wear 448 s; with no hand asked the reply was up 68 s after the order, and with one asked 384 s after it). It did not pass the station-stranger account and the trial's comment as they first stood: sixteen lines differ in their data, not thirteen, and their figures differ from the third significant figure, not the seventh. Both are corrected to its measures (checked here against its logs), and on reading them again it passed them.

**Read and not moved.** Eighteen tests met the fault in passing (the ground report's count). Reader B read them on e217e7eb, traced every verdict, and ran the trunk with the fault switched off. Its verdict: none stood on the fault, and each still tests what it was written for. None was rewritten (the lead's item 8).

## 5. The shipped scenarios, two hours each, the trunk beside the build

Every scenario under `data/scenarios/` (54, the trials among them) loaded and left to itself two hours, no order given, on the trunk (cdf1ca89; its code is the trunk's at 77ad9770, which moved documents only) and on the hash's build (7aac600f). Every shot is taken from the one record of who has fired on whom (`relations.fired`), with the colours each ship showed; every line of every hull's log and every far ship's story is kept, and the end: the player's ship's place, heading, speed and colours at two hours, and each ship's state, struck or not, and prize. 36 have no other ship at the start and were not run.

**No ship fires on a ship showing her own nation's colours, on either tree.** The only shots are the first action's, 353 on both trees, every one between the player's frigate and the French privateer Renard, line for line the same.

**The ends: no shipped scenario's end changes.** In all 18, who fought (the first action's two ships only), who struck or was taken (the Renard struck to the player's frigate, on both trees), each ship's state at two hours, and where the player's ship lay at two hours (place to a ten-thousandth of a degree, heading, speed and colours) are the same on both trees.

**Lines: 16 are the same line for line; two differ, and each line's reason is below.**

- **`squadron`**: 1,391 lines on the trunk, 1,360 on the build. The player's frigate is challenged by the Medusa at 480. The line `signal.private_due` is new on her deck at 480 ("our reply is due by 10:12"), and on the Medusa's at 780 and the Nimble's at 840 when the player's frigate challenges them (line 6). The player's frigate's reply, ordered at 480, goes up by the signal hands at once (bent on at 481, up at 554), where on the trunk it waited behind her wear (begun at 353) and then behind her own two challenges (720 and 776), and was up at 907 (line 5). So the Medusa judges "The ship answers the private signal rightly: one of ours." at 600, where on the trunk she judged "The ship makes no answer to the private signal: a merchantman, who has none; a stranger to be spoken." at 780; she then has one more rule-of-the-road line (`captain.road`, 1 for 2). Every reply is the signal hands' and none of the watch bill's, so the cutter Sparrow's own sail work falls at other ticks: `evolution.started` 61 for 53, `evolution.waiting` 56 for 48, `evolution.short_handed` 17 for 14, `sail.trimmed` 37 for 33, `ship.leeway` 23 for 19, `yard.braced` 16 for 13, `helm.steady` 16 for 14, `order.accepted` 79 for 77; the Nimble one `evolution.waiting` fewer (70 for 69). Every ship's states and the end are the same.
- **`the-channel-observed`**: 37 lines for 38: the Medusa's far story at 5,160, "The merchant brig has answered our hail rightly: one of ours". Her challenge of the brig, judged `none` for a merchantman to be spoken, stays open (line 3), and her far captain's exchange of hails with the brig is read and closes it.

The same two differed, line for line as here, on the discovery pass's build (0fe56d2 beside 88b5477): the rulings of 11 December move nothing in a shipped scenario's first two hours. No scenario hails a ship in doubt in them.

## 6. The trials and the slow tier's recorded days

The five captains' trials, each run its twenty hours on the trunk (cdf1ca89) and on 7aac600f side by side, every line compared:

| Trial | Trunk | Build | |
|---|---|---|---|
| the station stranger | 818 lines, 44c4e7636c10355d | 819 lines, 345cfa38bf66bd00 | moved, as pinned (section 4) |
| the trade stranger | 1,347, b671f1c835ad9076 | the same | identical, line for line |
| the station gale | 1,749, e33d489c0666e887 | the same | identical |
| the station lee shore | 1,591, f1aeef300c25038e | the same | identical |
| the trade in thick weather | 429, 254ad5d9aa78d1ce | the same | identical |

In the station stranger the lines that differ by their words are the nine of section 4, at 9,960 to 10,260: the Palinure's verdict ("answers the private signal wrong: a stranger under false colours, an enemy." at 9,960 for "makes no answer to the private signal: an enemy." at 10,140), her reply read at 9,960 for 10,260, the frigate's own reply ordered "by the signal hands at once", and the line of the reply due at 10,200.

**The slow tier's recorded days** (the convoy's truths 7-152 and 7-153, the first action, every recorded passage and pinned day): every one passes on the hash as pinned (section 7). None moved but the station stranger above, so none was re-pinned but it.

## 7. The tiers on the hash

Both tiers whole, on 94112f46 (the hash reported less this section's figures, section 8's last two rows and the trunk's documents of a2bb060d and 10e79626), in four shards (`FREESAIL_SHARD=i/4`), each a tracked task of its own run alone, `python3 -m pytest -n 4 -q -p no:cacheprovider --slow -m "not pace"`, Python 3.11.18. The fast tier is the slow tier's subset, so it passed whole within it. The counts are taken from each shard's progress marks.

| Shard | Passed | Expected to fail | Failed | Skipped | Time |
|---|---|---|---|---|---|
| 0 of 4 | 2,485 | 5 | 0 | 0 | 3,898 s |
| 1 of 4 | 3,545 | 1 | 0 | 0 | 4,186 s |
| 2 of 4 | 2,756 | 2 | 0 | 0 | 4,299 s |
| 3 of 4 | 2,607 | 2 | 0 | 0 | 4,314 s |
| **whole** | **11,393** | **10** | **0** | **0** | **16,697 s (4 h 38 min)** |

Nothing failed, so no test was run again; none of the known unsteady tests failed. The ten expected to fail are the trunk's own marks: this package adds none. Within the whole run are the tests that read the files whose comments changed after 7aac600f (`tests/test_captain_trials.py`, `tests/test_held_work.py`, `tests/test_hands.py`, `tests/test_in_world.py`, `tests/test_agents.py`, `tests/test_diana.py`), every truth of this package, and package 135's four test files (run alone first on the same hash: 32 passed). Lint on the hash reported: `ruff check` all checks passed; `ruff format --check` 447 files already formatted.

## 8. What was measured on which tree

| Tree | What it is | What was measured on it |
|---|---|---|
| 88b5477 | the trunk the branch was made from | the ground report's reproductions (section 1); the trunk's both tiers whole before the build (10,966 passed, 8 skipped, none failed) |
| 0fe56d2 | the discovery pass's build (all of part 1, before the catalogues were answered and before the trunk was merged) | the discovery pass, both tiers whole in four shards: 10,984 passed, 7 skipped, 11 failed, every failure answered at e217e7eb; the first two hours of every scenario beside 88b5477 (the same two differed as in section 5) |
| e217e7eb | the discovery pass's answers, on the trunk merged at cdf1ca89 | reader A (the moved pins) and reader B (the tests met in passing), each against cdf1ca89; the hail of doubt and a sleeper, before line 8c (section 9, item 7). A final run of both tiers was begun on it and stopped when the lead's rulings of 11 December came; it counts for nothing here |
| cdf1ca89 | the trunk merged then; its code is the trunk's at 77ad9770 (which moved documents only) | the trunk's side of sections 5 and 6 |
| 7aac600f | the build with the lead's rulings of 11 December, on the trunk at 77ad9770 | every scenario two hours and their ends (section 5); the five trials (section 6); every changed copy (section 3); reader C (7-435's road, and the corrected accounts); truth 7-891's replay by the acts road; two of the slow tier's four shards (shard 0: 2,486 passed, 6 xfailed, none failed, 5,009 s; shard 1: 3,480 passed, 1 xfailed, none failed, 3,721 s), the other two stopped unrun when the trunk took package 135's code, which the tiers must pass whole beside this build |
| **94112f46** | **7aac600f merged with the trunk at da390cea** | **both tiers whole (section 7); lint**. It differs from 7aac600f by the trunk's package 135, step 1 (`client/`, `tests/test_ship_gl.py`, `tests/test_ship_gl_depth.py`, `tests/test_view_payload.py`, `tests/test_instrument_panel.py`, and the day and slow lists in `tests/conftest.py`), by documents, and by comments only in three files, on the readers' words: `tests/test_captain_trials.py` (the station stranger's account), `tests/test_held_work.py` (the count's words) and `data/evolutions/answer_private_signal.yaml` (its header and crew words; its data loaded the same as on 7aac600f). No file under `freesail/`, no data value and no test's body of this package changed after 7aac600f, so what sections 3, 5 and 6 measured there stands on it |
| the hash reported | the commit that carries this report as it stands | 94112f46 with section 7's figures and these two rows written, and the trunk merged at 10e79626 (documents only: `docs/dev/CarriedForward-M7.md`, `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/briefs/Brief-Package147.md`). No code, data or test differs from 94112f46 |

Package 138 (the replay) had not joined the trunk, so truth 7-891's replay was measured by the acts road alone (section 0).

## 9. Found and not mended

1. **Fault 78**, a merchant given a cruiser's errand, is accepted without remark as a King's ship (seen on the trunk: a `merchant brig` given "cruise off the Lizard" loads as `kings-ship`). It is carried already (the lead).
2. **`hail.model_holds_her` reads a station released from a ship's captain as holding her still**, because the station's holder stays in the World's agents. So the table never answers an ordinary hail of a ship whose captain's station was released. The private signal's road reads the harness's own marks (`seated`, `station_paused`) instead and is not touched by it. The hail's general road is not mended here.
3. **A privateer's bluff reply still waits its turn as any signal.** Line 5 is the captain's reply from the table; a guess at another's reply is no such thing, so it is left as it was.
4. **"Stands off out of her gunshot" (the lead's item 6) is built as "neither closes nor runs".** In doubt of a force his rule would haul off from, he keeps to his own business and hails her if she comes within hail. He does not haul his wind to keep out of her gunshot. That is a few lines more than the rest of item 6, so it was left at the lead's word ("If that is more than a few lines over what you have, build line 7 as written and say so").
5. **The commodore's book** is not given the road from passage to close a ship in doubt. He leads a convoy or a squadron, and only his station's book investigates. He still hails a ship in doubt that comes within hail.
6. **A wear given by a chase at quarters can fail.** The frigate of truth 7-884 is worn by her chase order with her guns' hands taken from her braces, and after a quarter of an hour the line is "Could not wear: she would not come round". This is the handling at quarters, not the private signal's.
7. **The hail of doubt and a sleeper: put to the lead, and now built (line 8c).** What the discovery pass said here ("wakes a station standing by, but not one asleep below") was half right. Measured afterwards on e217e7eb, a captain's station asleep below in the player's frigate was woken where the rules keep the officer's watch: the rules' officer sent for him a tick after the hail (1,501 for 1,500), as he does for any urgent line of the deck. Where a station held the officer's watch the rules' officer is silent (the duty is the holder's), and the captain slept through the hail. The lead ruled that the hail of doubt sends for him wherever he is; every other hail is package 139's.
8. **A doubtful ship under false colours that keeps her distance is seldom brought within hail** (restated by measure, the lead's item 8 of 11 December, 14:28; carried by the lead as fault 101). What the hash first reported said here was wrong in its scene: it called both ships far, and the Amethyst is crewed (full detail) from 60 s, so the chase is a crewed captain's, not the far body's. Measured on pass 2's code (the chase is untouched by it): the player's frigate held at 4 knots east, wind north 10 knots; the Amethyst at 49 33.0 N 5 30.0 W keeping her station; the French frigate Hortense at 49 33.1 N 5 30.1 W in company with the player's ship under British colours, far throughout; two hours at each of ten seeds (1 to 10):
   - in nine she is held in doubt at 420 and never hailed; the true distance after the doubt never comes under 892 to 966 m (the hail of doubt is made when the lookout's estimate reads four cables, 741 m, or less); she is in doubt at two hours, and nobody fires;
   - in one (seed 3) she is hailed at 480, on the lookout's estimate, at a true distance of about 931 m; she makes no answer under false colours and is an enemy at 780 ("makes no answer to the hail either"); no shot is fired between them in the two hours (measured again on the trunk merged at 37e1d473).

   The lead's reader measured its own scene at ten seeds: in nine the far chase never closed to hail (the nearest 744 to 2,516 m), and in the tenth the doubt lasted 89 minutes. Either way the rule holds (nobody fires on a ship in doubt), and a ship that keeps out of hail keeps her ruse, as the owner's word allows. Why the approach stalls short of four cables is not traced here (the chase is older than this package); the lead carries it. Truth 7-899 holds the ship that never comes within hail: in doubt at two hours, the frigate at quarters, no hail, no shot. The far captain's ordinary speaking within hail (`_spoken_if_within_hail`, the standard exchange) is not barred for a ship in doubt: no scene reaches a difference, because a far ship with a captain of her own under false colours is a privateer, who bluffs the signal and is an enemy at once, and a far ship with none answers nothing at the exchange.
9. **A ship under false colours that keeps out of hail stays in doubt** (the reader of the moved pins, on truth 7-435's old setup). With the Hortense bound for Brest, as the truth had her before, she is held in doubt at 1,080 and never hailed; the frigate is back on her station by 11,880, and the Hortense is still in doubt at 22,680 (the reader's measure, on e217e7eb). On the trunk she was an enemy at 1,080 by the silence. This is the owner's word of 11 December as written: what the ruse buys her is "a closer range or perhaps the ability to avoid the engagement". It is said here so that the lead can see it. The truth now keeps her within three cables, which the lead accepted. Rule 1 does not change this (she is under false colours); truth 7-899 now holds it: in doubt at two hours, at quarters, no hail, no shot.
10. **Two lines logged twice, the trunk's and not this package's** (the lead's item 9 named them; each was measured on the trunk at cdf1ca89 with the same doubling, so neither is mended here):
    - "Her true colours hoisted" and "False colours hoisted" are each logged twice: `orders/signals.py` `_hoist_own` and `_hoist_false` each `world.record` the line and return it as the order's result, which is recorded again;
    - two `hail.answered` lines for one hail answered by a `say to her`: `hail.deliver` records "A frigate answers the hail: ..." on the hailer's deck, and the order's own reply ("Hailed ...; a frigate answers: ...") is recorded as a second `hail.answered`.

    The hail of doubt answered under rule 1 makes one `hail.answered` on the hailed deck (truth 7-887 counts it). "Answered A frigate's hail" was the trunk's too; it is mended here as the lead asked (section 2, item 27).
11. **A double wake for other lines that wake, not measured.** The reply-due line woke a seated captain's station by its reach (`knowledge`, `wakes`), and the rules' officer then sent for him a tick after the same line, so a station that had turned in below in between was woken twice (measured: at 120 and 121). That line alone is mended here (`reports._WAKES_HIS_STATION`), as the lead asked. Other kinds reach a sleeper by themselves too (all hands called, quarters, aground, on her beam ends, a spar carried away, the guns and the action, among others in `knowledge.REACH`); whether the officer also sends after any of them, and so wakes a station twice, was not measured, and nothing of theirs is changed.
