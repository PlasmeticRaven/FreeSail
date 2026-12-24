**PASS WITH FINDINGS.** No must against bb4a20b83. One should and three mays, all older than this commit. The mend is right, its test fails without it for the reason of the fault, and the game that stopped at seed 9 now runs on.

**One true sibling: SHOULD S1.** A trader who has carried a cargo *from* the Goletta stops the game in the same way when she lands it. I made it happen. No shipped scenario leads there that I found.

Read: bb4a20b83 against its parent 7bc87923. Python 3.11, four cores, scratch copies; no real model. TRIED = I ran it and saw it. READ = I read it and reasoned.

## MUST

None.

## SHOULD

**S1. The same stop in the return cargo of a far trader. TRIED.** `freesail/world/business.py:135` and `:138`, `transact`. The game makes her new intent from the two ports' names, reads it strictly, and nothing catches the refusal.
- One port in the game's tables has a name that no intent can read: **"the Goletta, the road of Tunis"**. The chart answers that it "knows no place named" that.
- A trader given "trade 30 tons of wheat from la-goletta to ..." reads well, since the port's id is known. When she lands the cargo, the trade's own rule sends her home first, by the port's *name*. That raises `ValueError` at 57 of the other 126 ports.
- In play, at Agadir: the game stopped at tick 43,319, with the fault set.
- *How likely:* the origin must be written by its id, in a scenario or an order. No shipped scenario names that port. I also looked whether Tunis is ever the best return cargo by price alone: at no port, at twelve dates over three years. So nobody meets it today without asking for it.
- *Least mend, NOT tried:* make the port's name readable, which cures it for every maker of intents at once; or, in `transact`, let a refused intent end the voyage as "no route" does.

## MAY

**Y1. A prize retaken may lie where she is for ever. TRIED.** `prizes.py:1017-1022`, `retake`. A ship with no captain of her own has only a goal, and some goals are no intent: "carrying the mail to Plymouth", "patrolling off the Wolf within 4 miles". When she is taken and then retaken, those words are a free intent, and she lies to, where before she was taken she sailed by her goal. "Bound for the Start" is read, and she sails on. By reading it was so before this commit wherever the captor had a port open. Thirteen such goals stand in the shipped scenarios. Laying the goal's own plan again would mend it.

**Y2. A prize keeps "in company" with a captor who is gone. TRIED.** See question 4.

**Y3. A retaken prize sailed over Cornwall. TRIED.** The same ship, retaken by her own people off the north coast, shaped for the Start with the warning "her plan crosses the land on the leg to the Start", and went on: 50° 20' N 5° 27' W, then 50° 19' N 4° 56' W, and out at 4° 17' W. She is a far body and the warning is the game's own. I did not look for its cause, and I take it to be older than this commit.

## What you asked

**1. "Words a form reads are read as they were, so nothing else moves": TRUE. READ**, and one half tried. With `free=True`, `read_intent` first reads the words strictly, by the same function, and only on its refusal makes a free intent. So no words that were read before are read otherwise; only a refusal has changed. Empty words are still refused. The test's second case holds it for "carry the prize to Brest", and passes on the parent too.

*Who reaches the changed branch* (a vessel with no brain, and not the player's):

| caller | the words |
|---|---|
| `possess`, `prizes.py:706`: a far captor, the player's order, a world order | "carry the prize to <port>" or "keep company with the <captor>" |
| `retake`, `prizes.py:1021` | the intent she had, or her goal. She has a brain by then, made at her taking, so it is the other branch |
| `_settle`, `command.py:667`: the old ship left to an officer | the player's words, already read strictly at `command.py:258` |

One thing does move, by reading: in `retake`, a ship with an intent no form reads and *no* brain would now lie to, where the refusal was caught and she fell back. I know of no way to such a ship.

"Carry the prize to the Goletta, the road of Tunis" would also be free words now, where it stopped the game before. The prize would then keep company and not go in.

**2. The test: right. TRIED.** On the parent, the first case fails with the fault's own words: `'keep company with the Hasard' is no intent a captain knows`, raised from `possess` through `_give_intent`. The second case **passes** without the mend. It is there to hold that a form is still read as one, so it is not a test of the fault.

**3. The siblings.** I went through every place that makes a captain or sets an intent.

| place | guarded? |
|---|---|
| `business.py:135`, `:138`, a trader's return cargo | **no: S1** (TRIED) |
| `brains.py:851` and `fishing.py:1067`, "run home to <port>" | no guard, but the words are always read: every port but the Goletta, and every feature of the chart by its id (TRIED). A fisherman of the Goletta would stop it |
| `regimes.py:575`, a ship commissioned | read strictly when she is commissioned, and guarded at both later sailings (READ) |
| `ships.py:1888`, a ship made from a scenario, an order or the business | the business catches it (`business.py:1226`); an order refuses it in words; a scenario is refused at its start (READ) |
| `captive.py:427`, `:438`, the captor bound in with prisoners | guarded (READ) |
| `squadrons.py:1005` to `:1080`, a set's goal, and a straggler lost | guarded (READ) |
| `orders.py:791`, `:1231`, `:1721`, a director's or player's order | refused in words, or free (READ) |
| `captains.py:2839`, the captain of a ship when she is crewed | guarded (READ). A prize with free words, crewed, has the free intent and no error (TRIED) |

For the third column I tried some 1.27 million sentences the game can compose, over the 24 sets of ports in the shipped scenarios: every pair of ports with every good, and every passage home. Every refusal but my own test words had the Goletta in it.

**4. What such a prize does. TRIED**, over nine hours and then more, with the frigate Hasard as her captor.
- **With her captor she keeps company:** 3.5 to 4.6 miles from him in the first three hours, turning as he turns. That is sane. The free intent itself does nothing; it is her place in his company that sails her.
- **When he goes off to fight she is left behind:** 11 miles at five hours, 16 at six. She does not turn after him, but holds one course, north-north-west at 3.8 knots.
- **When he is gone from the sea she holds that same course, still "in company".** In my scene she went on for some ten hours toward the land west of the Lizard and beyond it. She was then retaken by her prisoners rising.
- She never makes for a port of her own, having none open.
- A prize who *had* a captain does exactly the same, before this commit and after. So the mend gives her the conduct the game already had, and I call it no fault of this commit. It would be saner for her to lie to, or to stand for her captor's coast, once he is gone (Y2).
- A game with such a prize replays to the same log, and its checkpoint runs on the same.

**5. The save kept at the stop: the builder's account is TRUE. TRIED**, by the seed and the tick given.
- On the parent, `dispatches-falmouth` at seed 9 stopped at tick 54,840 with the fault's words. The guard held the game at 54,839, and the save was kept.
- That save, loaded on bb4a20b83, is said to be another build's and replayed from its orders. It comes to 54,839 and runs on for an hour with no fault. The Prosperous is French, "in company", with the Hasard's words.
- The same scenario sailed from its start on bb4a20b83 passes that tick with no stop.
- I drove the game by its own code, not through the served page.

**The player's own order: also TRUE. TRIED.** "Take possession of her", of a ship with no captain, and no port open to him: on the parent the same error comes out of the order; on bb4a20b83 she is taken, and keeps company with the Amazon.

## What ran

- `pytest --slow -n 4`: prizes, captive, brains, squadrons, business, far_action: **93 passed, none failed**.
- The new test alone, on the commit (2 pass) and on its parent (1 fails, 1 passes).
- My own scenes, as told.

## Not checked

- The known truths, the shipped days, both tiers, Windows: the builder's runs, still going by your word.
- The served page at the stop, and what it shows the player.
- S1's mend, and S1 on the trunk itself (I ran it on bb4a20b83, which does not touch that file).
- Y1 on the parent by a run.
- Any real model, and any saved game of the owner's.
