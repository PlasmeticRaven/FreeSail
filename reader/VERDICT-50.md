# Verdict 50: the stations' last word at the owner's exit, 07fe70af, 31 December 2026

**ONE MUST**, at the harbour's ending of a game. By Ctrl-C the station's road is right in every case I played.

Played on the real game server in a process of its own, our own bridge program over its pipe with a scripted caller, and a real
Ctrl-C (`exit.py`); the harbour in one process with the bridge (`harbour.py`). No model and no client. The trunk beside it: 610bd3de.

## MUST: a saved game is not ended, and its officer is stood down all the same

The player saves, and ends the game at the harbour. Nothing is unsaved, so the station is asked, writes its note, is told "Your
station is stood down as it is, for the owner's exit from the game", and is stood down. That stand-down puts lines in the log; the harbour
then asks again what is unsaved, and REFUSES (409): "This game was last saved at Morning watch (05:02), 12 June 1805; what has passed
since, to Morning watch (05:02), 12 June 1805, is lost if it is ended." The game is still in play, its clock held, and the officer is
gone from it with his deck. A player who then thinks better of it has lost his station. On the trunk the same press ends the game.
Seen by `harbour.py saved`, on both.

Least mend, tried (`mend-tried.diff`): in `Harbour.end`, once `last_words` has been called the player's word is had (`lose_unsaved = True`).
The game then ends. `test_last_word.py` and the harbour's tests of the ending pass with it.

## SHOULD 1: the harbour does not say which save the last words are in

`end` promises the names of the saves the stand-downs wrote. It counts them from after the last words, so it says only "The game
is ended.", and `freesail-seed7-tick120`, which alone holds the note, is named nowhere on the page. Mend, tried in the same diff: count from before the
asking. It then says "... saved as freesail-seed7-tick120, among your saves."

## SHOULD 2: a paused station is not told, for a reason that is not so

`ask_last_word` passes over a paused station: "it waits for the owner, and holds no call". It does hold one (`pause.py`): its `stand_by` was held
six seconds, the door's whole wait in that scene, paused before the call or in the midst of it. It may write in its journal while paused, too. As it is: it is not told, not stood down, and
where it is the only station nothing is saved at the exit, so a note it wrote since the last save is lost. The owner's word was
"every station".

## What was asked

**1. The officer with the deck, standing by.** Told at once (0.0 s after the Ctrl-C), in this order, whole:

> The owner has initiated a game exit, if you think the journal needs updating for your current state or intentions, do so now, otherwise, the station will be stood down as-is.
>
> The clock is held, and a note by `journal` changes nothing else of your station. When you have written it, or have nothing to write, call stand_by again with the same words.

`journal`: "Noted in the journal; you are still standing by until eight bells." `stand_by`: "Your station is stood down as it is, for the owner's
exit from the game; nothing more is asked of you." The game ended 0.7 s after the Ctrl-C. The note is in its journal, in the save, and there when the
game is opened again by the checkpoint, by the replay and as another build's save (`roads.py`); `read_journal` gives it. THE SENTENCES: I found the owner's own text
of them nowhere in the repository, so I compare them with nothing; they reach the station as `remote.py` has them, whole.

**2. It answers nothing.** The game ends at 120.5 s: "closing without a last word from the officer of the watch". The save is whole and opens;
the journal has "Stood down by the MCP bridge: the owner ended the game." and nothing else new.

**3. It gives orders.** They are taken as at any time, for the deck is still his. "take in the topsail": "Belayed setting the topsail". "make the
signal to tack": taken, waiting for hands. A hail out of reach, "heave to" and a gun: refused in the usual words. The clock is held, so nothing more happens
before the end; the orders are in the save, said as his. OPENED AGAIN, the ship goes on with them and nobody is at his station. FOR THE LEAD: an
owner who has pressed Ctrl-C sees nothing on the console of an order given after it. I hold it no fault, but the words do not tell the station that an order
stands, nor the owner that one was given. A `say` after the words ends its part as `stand_by` does; what it said is in the journal.

**4. Opened again, the officer seated again.** The log, in his brief: "The officer of the watch takes the station again (...): the second
seating; it had stood down by the MCP bridge: the owner ended the game. What the captain's word allowed lapsed with it: shorten sail." His journal: "Seated again, the
second seating; I had stood down by the MCP bridge: the owner ended the game." HE HAS NOT THE DECK ("the station, off watch; the captain has the deck"), and his leave to
shorten sail is lapsed, though the readings still list it as told him. For package 152. Nothing records a choice: no final leaving, and the reason is always the
owner's. But "I had stood down" and "it had stood down" are a doer's words, put in the model's own journal; "was stood down" would be plain. EDGE, for 152.

**5. Many.** An officer, a director, a lookout and a watcher, four models: all told within half a second; the console says "still to come back:
the lookout"; four notes in one save. A station through the local runner's door (its client half, scripted): not told, as said. BUT it is not "stood down as before" either: at a
Ctrl-C nobody stands it down, and in the save made for the others it is "standing by until eight bells", with its program gone. On the trunk a Ctrl-C makes no
such save. EDGE. A paused station: SHOULD 2.

**Beside them:** a second Ctrl-C ends it at once, saved. `opt_out` after the words is taken as its own leaving, saved as "opted out", and nobody waits. The deck
given back with a note: in the save and in the next brief.

EDGES:
- A station whose turn is open is told only when it hands the floor back; `state` and an order four seconds after the Ctrl-C said nothing of it. One that thinks on for two minutes is never told.
- Another game begun at the harbour with one in play ends that one with no last word and no save, as on the trunk. The owner said "when the game is closed": the lead's to rule.

## What ran, and what did not

`test_last_word.py` and `test_kept_seat.py`, slow ones too: all passed. Ruff clean on the files changed. NOT CHECKED: Windows; a terminal closed by its window; a session the
harbour itself started (it would start a real client); the harbour's page; the API door; the whole suite.
