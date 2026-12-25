**NOT YET: ONE MUST, and its mend is smaller than the change.** An officer without the deck, below in the gunroom, can ask after any sail or spar by its name and is told how it stands on deck at that moment. On the trunk he was told nothing. Use the list of questions that the player's seat has already, in place of a second one, and it is shut.

No order gets through as a question. Nothing is done by asking.

Read: carried fault 353, 1c6ebf49 against be8fab3c, played on your stage 3ab4a09e. Python 3.11.18, scratch copies, stand-in seats only: no agent program and no real model was started. TRIED = I ran it and saw it. READ = I read it and reasoned. Scripts are in `reader/scripts/`, by the names given here.

## MUST

**M1. The sails are told to an officer who cannot see them. TRIED** (`p37c.py`, `p37b.py`). `freesail/agents/tools.py`, `question`; `freesail/orders/prompt.py`, `_part`.
- The officer has no deck and goes to the gunroom. "The fore topsail" is answered "The fore topsail: sheeted." The captain has it taken in. The officer, still below, asks again: "in the gear".
- The same for "the topsails", "the courses", "the sails" (all of them in one answer), a yard, and the strain on a mast. The same in the hold, and marked as asleep.
- "The wind" from the same place is rightly "to be had on deck, aloft or ashore; you are in the gunroom". The game's own `readings` tool gives no sail there.
- The player at the same seat, without the deck, is refused these words, below and on deck.
- The cause: the second half of `question` lets through whatever `prompt.answer_unparsed` can answer. That answers a sail or a part by name in `_part`, which never asks where the asker stands. The hole in `_part` is older than this change; the change opens it to an officer without the deck.

*Least mend, tried* (the text is at the end): leave `question` out, and ask `reading_order` in its place. It is in `tools.py` already, and is what the player's seat asks (`agents/seat.py`, `submit`). The leak is shut, the builder's seven tests pass, a model and the player then have one list, and S1 is cured with it.

The older hole is worth a line of its own in your list: `_part` should ask `_elsewhere`, as the other answers do. I did not try who else can reach it today.

## SHOULD

**S1. Four questions are still refused to a model, and answered to the player at the same seat. TRIED** (`p37b.py deck`). "The booms", "the sail room", "the boatswain's store", "the ground tackle", and their other forms ("the anchors", "the cables", "spare cordage", "show the booms"). The report says that every question is answered with the deck or without. M1's mend cures them.

## MAY

- **Y1.** These are answered as questions by the game, and refused to *both* the model and the player without the deck: "muster", "the standing orders", "the catch", "the fishing grounds", "show the officer's journal". Older than this change.
- **Y2.** "Set", "hold", "hand pumps", "run since noon" and "course made good" are taken for questions by the new function, and for (bad) orders by the ship. The ship refuses each, and nothing is done. Gone with the mend.
- **Y3.** No test tells whether the function's line "a reading the ship has not got" is there: turned round, all seven pass. No reading of the game is of that kind today. Gone with the mend.
- **Y4.** A captain's station that is *paused* was refused a question, and is now answered it, with no deck by it; the report says that the captain's station is left alone. TRIED (`p37g.py`; I set the pause by hand). Harmless, I think; the same with the mend (READ).

## What you asked

**1. What counts as a question.** The function asks the grammar for the order's verb and says yes when it is one of the 286 readings; failing that, it asks whether the prompt could answer the words.
- TRIED (`q37.py`): 111,744 texts. Every phrase of the vocabulary; each order verb with twelve nouns; each reading with an order before or after it; and every string of the tests and backquoted phrase of the papers. 3,803 were taken for a question by the new function or by the player's; 3,500 of them by the new one, and not free already. Each of those was then really given, in a copy of the game. **3,390 were answered as a reading, 110 were refused by the ship, and none did anything or gave the deck.**
- Look-alikes (`p37f.py`): "sound the well", "heave the lead", "cast the lead", "take a fix", "the glass on her", "man the pumps", "beat to quarters", "show our colours" and "the wind, heave to" are refused. "What is in sight", "the well", "take the depth", "take the anchor" and "quarters" are readings, and do nothing. "What is in sight" gives the last look and does not take one (READ).
- That sweep was on one ship at sea, hove to. I did not repeat it in a port, a boat or a prize.

**2. Nothing unearned.** M1. For the rest, TRIED: 293 questions, asked by a model and by the player at the same seat, on the quarterdeck, in the gunroom and in the hold: the same answers but for the sails, and for who is named as holding the station and where that officer is. In a boat (I set the officer's place by hand): the same but for the sails. Asleep: a player who asks wakes, as before; a model does not, and is told where a thing is to be had; of what is on deck it learns the sail and the spar, and nothing else (`p37g.py`). A visitor has no deck to be given, so this condition is not reached (READ).

**3. Nothing done.** TRIED: each question writes one routine line in the log (`query.reading`, by the officer), as it does with the deck and for the player. In 49 of the questions in each place I compared the whole save before and after: only the log had changed. The officer has not the deck after it.

**4. The roads.** TRIED (`p37d.py`, `p37e.py`).
- Asked and answered, saved on the stage: the same game by the checkpoint, the transcripts and the acts, and again when saved and replayed once more.
- A trunk's save in which they were refused: by its checkpoint and by its acts, the same game, each refusal in its place; the loader says only that another build wrote it.
- That game, saved again here and then *replayed* by the transcripts, parts: the questions refused in play are answered this time. The loader says so ("Its replay parted from the game as it was played between ... tick 1, and ... tick 109"), and that is true. It is the same as S1 of my VERDICT-29, and not this change's own fault. By its checkpoint it is right.

**5. The seven tests.** TRIED, each in a copy: the condition taken out, all seven fail. The function's first half out, three fail; its second half, one ("reckoning"); the function always saying yes, six. None asks after a sail from below, or for the booms: one test of each is wanted with the mend.

## What ran

- The builder's seven: 7 passed on the stage, and with my mend.
- With my mend, `--slow -n 2`, the builder's nine files: 512 passed, and the one expected to fail as before.

## Not checked

- A prize, a boat with a hull of her own, a port; a pause by the owner's own word.
- The rest of the suite; Windows; the page in a browser; any real model or saved game of the owner's.

## The mend of M1 and S1, as tried

```diff
diff --git a/freesail/agents/tools.py b/freesail/agents/tools.py
index 2e5c0fde..16c96ab5 100644
--- a/freesail/agents/tools.py
+++ b/freesail/agents/tools.py
@@ -1142,26 +1142,6 @@ def off_watch_order(world: World, station: str, text: str) -> bool:
     )
 
 
-def question(world: World, text: str) -> bool:
-    """Whether the words put as an order ask for a reading and order nothing (`where am i`, `my
-    keeping`, `the wind`; carried fault 353): answered to a station with the deck or without it,
-    as to the player at the same seat, and to a station that has no deck to be given."""
-    from freesail.orders import grammar as imperative
-    from freesail.orders import prompt
-
-    vocab = load_vocabulary()
-    try:
-        return imperative.parse(world.ship, text, vocab).verb in vocab.readings
-    except Exception:  # noqa: BLE001  (words the parser finds no order in, or a point ship)
-        pass
-    try:
-        return prompt.answer_unparsed(world.ship, text, vocab) is not None
-    except OrderError:
-        return True  # a reading the ship has not got: the ship says so
-    except Exception:  # noqa: BLE001  (a point ship, with no parts to ask of)
-        return False
-
-
 def told_order(world: World, station: str, text: str) -> bool:
     """Whether an order is one the captain told the station to carry out (decision 63;
     package 65, step 3): his word for that thing, given with the deck or without, and the
@@ -2165,7 +2145,7 @@ def call(world: World, station: str, name: str, args: dict[str, Any] | None = No
         and harness is not None
         and harness.station.domain is not None
         and not harness.agent.has_deck
-        and not (name == "submit_order" and question(world, str(args.get("text", ""))))
+        and not (name == "submit_order" and reading_order(world, str(args.get("text", ""))))
     ):
         # a station with a domain but not the deck (package 37): the captain gives it
         sentence = (
```
