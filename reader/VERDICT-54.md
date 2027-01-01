# Verdict 54: one commit, 56b01a40 over f620ffc8, 1 January 2027

**PASS.** It is my mend of verdict 53 as I tried it, under another name (`unsaved(stations_saved=True)`), at the same one place: the harbour's first look at the ending.

**The seventeen acts again** (`reader/last-word-53/after.py`):
- **End, the first look:** as on f620ffc8, but for one: he says a word and his program closes, so nobody is there to be asked: now the player is asked first. The word was in a save in any case.
- **End, the second look** (`local.py`, an officer through the local runner's door, who says a word): asked first, as on the trunk. On f620ffc8 it went, and the word was in no file.
- **Another game begun:** he says a word, with or without standing by: asked first, as on the trunk. An order, the deck, a note of handing over, a pause and the rest: asked, as before. A `journal` note alone still goes unasked and into no save; the trunk the same.

**Beside them, as before:** the next game is not ended for the last one's asking; four stations at the ending, four notes in the one named save.

**Plants, four.** Each new case catches its own: lenient wherever it is asked (another game begun over his word); a deck handed over counted as no play. Strict at the first look too: caught by the older test. Lenient at the SECOND look: NOT CAUGHT.
EDGE: the local runner's case at the ending has no test.

**Ran:** `test_last_word.py` and `test_harbour.py`, slow ones too: all passed (some skipped by their own marks). Ruff clean. **Not checked:** what verdict 53 lists.
