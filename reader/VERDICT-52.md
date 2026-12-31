# Verdict 52: the last word's successor, 5680cbda, 31 December 2026

**ONE MUST**, new with this hash. The must of verdict 50 is mended, and so are its first should and the journal's words.
Played as before: the real server, our own bridge program with a scripted caller, real signals; the harbour in one process. No model, no client. The trunk beside it: 610bd3de.

## MUST: the harbour can end the player's NEXT game, and its play is lost unsaid

The player saves, and ends the game at the harbour ONCE. A station is slow or silent, so the harbour waits, up to two minutes; the page says "Ending the
game..." and shuts its End button alone. He begins another game on the same page. It begins, for the one before was saved, and he plays. When the wait is out, the first
press goes on, finds a game in play, and ENDS IT, having set `lose_unsaved`: "The game is ended.", with 300 s of the new game never saved and nothing asked. Seen by
`another.py one`, the wait cut from two minutes to fifteen seconds for the trial; and by `another.py`, where End is pressed a second time first. On the trunk the new game goes on.
That the page lets him begin is by reading `client/harbour.js`; I opened no page. (At 07fe70af a saved game's ending would have been refused here; "end it all the same" would have done this, by reading.)

Least mend, tried (`mend-tried.diff`): `Harbour.end` keeps the count of games (`self.games`) from before the asking, and under the lock, where it has moved, refuses: "That game is ended already; the
game now in play is another." The new game then goes on in both scenes, the ordinary endings are as they were, and `test_last_word.py` and `test_harbour.py` pass.

## What was asked

1. **My must again.** Saved, then ended: 200, the officer told, his note written, stood down once, "... saved as freesail-seed7-tick120, among your saves." Not saved since play: 409, nobody told,
   the officer seated and nothing asked of him; then "end it all the same": ended, the save named.
2. **Four stations.** At the harbour (an officer, a lookout, a master, a watcher): all told, four notes in the one save, and it is the one named. By Ctrl-C (a director for the master): the same, all told within half a second.
3. **The lines, seated again.** Log: "The officer of the watch was stood down by the owner: the game was ended." and "... the second seating; it was stood down by the owner: the game was ended. What the captain's word allowed lapsed
   with it: shorten sail." Journal: "Stood down by the owner: the game was ended.", then "Seated again, the second seating; I was stood down by the owner: the game was ended." Plain, and no doing of the model's.
   A trunk save with an older leaving ("I had stood down by the MCP bridge: the client disconnected."): log and journal the same by the checkpoint and by the replay.
4. **Orders in the last turn:** as in verdict 50, and as you ruled. Taken, held with the clock, carried out when the game is opened again.
5. **The slow save** (`slow.py`, a save made to take six seconds): one Ctrl-C, or two, or two and a SIGTERM: "saving the game; a moment.", and the save is there, whole, with the note where one was written.
   With a silent station and a second Ctrl-C: the same.

**Plants, six:** five caught (asks again; the save counted from after; the slow save not waited for; the clock not held; "I had").

## SHOULD: no test holds that a further signal does not break the save off

With `_unbroken` taken from the exit, all eleven tests pass. The real server does hold (5, above). Least mend: a third signal in the slow save's test, or an assertion that SIGINT is ignored while it waits.

## EDGES

- By reading: at a second Ctrl-C the exit waits sixty seconds for all the stations' saves together, and each station stood down saves the whole game again. Six stations and a save of twelve seconds come to more. What is lost is small: every note is in the first save, and a
  file is put in place whole.
- While the harbour waits, what it is waiting for is said on the terminal alone; the page says only "Ending the game...".

## What ran, and what did not

`test_last_word.py`, `test_kept_seat.py`, slow ones too, on the hash; `test_harbour.py` with my mend in: all passed (some skipped there by their own marks). Ruff clean. NOT CHECKED: Windows, the page itself, a session the harbour starts, a truly long cruise's save, the whole suite.
