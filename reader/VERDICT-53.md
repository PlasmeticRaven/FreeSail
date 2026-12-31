# Verdict 53: the last word's third form, f620ffc8, read 31 December 2026 to 1 January 2027

**PASS**, one should to weigh and one small. The three commits above 5680cbda. The trunk beside it: 610bd3de. The harbour in one process, our bridge with a scripted caller; no model, no client.

## 1. My must of verdict 52: mended

End pressed once, the station silent, another game begun and played 300 s. With the wait as built, two minutes: the new game goes on, tick 300, still in play. The first press is answered at 120.2 s: **"That game is
ended already; the game now in play is another."** (409). The old game is saved as `freesail-seed7-tick60`. With End pressed twice and the wait cut to fifteen seconds: the same. EDGE: that answer does not name the save, which nothing else on the page
tells of either; and to a player who pressed once, no other press had ended that game: his beginning the next one did.

## 2. `NOT_PLAYED`, as the officer meets it

The clock held, the game saved, he does one thing, and the player ends the game, or begins another (`after.py`, seventeen acts, both roads, on both trees):

| After the save, in the same second | End the game | Begin another game |
|---|---|---|
| stands by again; reads the state | goes | goes |
| **says a word (and stands by, or keeps the floor)** | goes; his word IS IN THE SAVE his standing down leaves | **goes; his word is in NO save** (on the trunk: asked first) |
| says a word, and his program closes | goes; in the save its closing left | the same |
| a journal note alone | goes; in the save | goes; in no save (the trunk the same) |
| an order; a refused order; a standing order; a question to the captain | asked first | asked first |
| hands the deck over; a handover note | asked first | asked first |
| is paused; is resumed by the owner; is told something by him | asked first | asked first |
| paused before the save, writes a note | goes; in no save (fault 552, the trunk the same) | the same |

`go below` was refused to the officer as I gave it, and the refusal is play: asked first. I found no other words for his turning in, so that act is not tried.

So the ships session is right of the ending: what he said is in no line of the log, and is in the save.

## SHOULD 1, for the lead to weigh: the same rule lets another game be begun, or a local runner's officer be ended, and his word is lost unasked

`Driver.unsaved` is asked by `start` too, where no station is asked and nobody's standing down saves anything. The officer says "Zanzibar ..." and stands by, the player begins another game: it begins, and the word is in no file. The same at End with an officer
through the local runner's door (`local.py`), whom `last_words` does not ask: "The game is ended.", and in no save. On the trunk both are refused first, "what has passed since". WORSE THAN THE TRUNK there; I hold it no must, for what is lost is a
remark in one held second, and a note by `journal` alone has always been lost so. Least mend, tried (`mend-tried.diff`): `unsaved(asking=True)` is lenient only where `Harbour.end` first asks whether to have the last words; `start`, and the second look in `end`, stay strict. Then both are
asked first, the ending with an officer through the bridge goes as now, and `test_last_word.py` passes.

## SHOULD 2: no test holds the other kinds as play

With `agent.paused`, `agent.told`, `agent.handover` and `agent.deck` put in `NOT_PLAYED`, all nineteen tests pass: a deck handed over after the save would go unasked. Least mend: one more case, "hands the deck over", in `test_what_is_ordered_or_played_after_the_save_is_play_not_saved`.

## 3. Four stations at the harbour's ending

An officer, a lookout, a master, a watcher: all told, four notes in the one save, and it is the one named.

## 4. Plants, eight

Seven caught: the next game ended; a turn's own lines counted as play; an order not counted; the clock's moving not counted; a dead terminal's error let through; further signals not ignored (my plant of verdict 52); no bound on the wait. The eighth is should 2.

## What ran, and what did not

`test_last_word.py` and `test_harbour.py`, slow ones too: all passed (some skipped by their own marks). Ruff clean. NOT CHECKED: the page itself, whose new words I read only; Windows; a real terminal closed; real signals again (that code is as in verdict 52 but for the terminal's errors); the held calls' hash, c3d6aa75; the whole suite.
