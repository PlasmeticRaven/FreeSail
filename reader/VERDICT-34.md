**PASS for the kept seat by 109f645f.** My two musts of VERDICT-33 are closed, and its two shoulds. No save, checkpoint or replay parts or fails to open. One small should, on the clock; it holds nothing.

Read: the delta 738f1b27..109f645f, with saves carried both ways with 7b0066f5, 738f1b27 and the trunk 7743816c. Python 3.11.18, scratch copies, each probe under a time limit. My clients are bridges of the tests' own kind in one process; no real client and no model. TRIED = I ran it and saw it. READ = I read it and reasoned. Scripts in `reader/scripts/`: `k60.py`, `k61.py`, by the scene's name.

## SHOULD

**S1. The seating's number does not tell two holders apart on one road. TRIED** (`samenumber`). `freesail/agents/remote.py`, `time_is_up`. A stranger of the same model is put the consent question at a station that is held; the holder's door closes, and its half hour begins; the stranger says yes. The station passes to the stranger with **no new seating**, so the number is the same. The stranger's door then closes too, and is kept. If anything still holds the first seat, its half hour lets the second go before its time (at 6 seconds, of my 60). In play the first seat was gone from memory and nothing happened, as before; I held it by hand. *Mend, tried* (at the end): let the clock do nothing where the seat is no longer among the desk's. It covers the older case as well. `test_kept_seat.py` with it: 96 passed.

## FOR LATER

- A door that is alive, or a consent conversation that is open, when the owner opens another game in the same window goes on in the game put away: a yes seats the model there, and an order is run there. The same on the trunk (TRIED on both, `changed`).

## WHAT WAS ASKED

**(1) M1, the owner's line. Closed.** TRIED (`samewindow`): the line is the order it is, the station of the game in hand is let go, and that of the game put away is not touched. The word given to the loaded game opens nothing, and the brief comes whole (`samewindow_back`). *Every walk of the desk's seats:* I read all of them. Those that keep, let go, list or take up a station now ask for the game in hand, or look by a station's own holder in it. What is still blind is a call by its seating's key (`Desk._seat`): the line above, the trunk's.

**(2) M2, the word at the consent question. Closed, and your condition held.** TRIED (`consentword`): "There is no tool named 'take_up' in this conversation; the tools here are opt_out and answer." The word is in no file, the checkpoints opened, and nothing of the call is in the record. While the owner's reply is awaited it is answered as any call is (the builder's test, READ; it passes here). No new word is written for that conversation.

**(3) The clock. Closed** by my own scene (`twins`), and right in play in the three ways of letting go (`clocks`). S1 is the one road left.

**(4) The test that the word is in no file. It holds.** TRIED: I planted the word on the station itself, so that it went into the compressed checkpoint and nowhere else. Both tests that search the files failed.

**(5) Saves.** TRIED.

| made on | opened on | loads | log and seats |
|---|---|---|---|
| 109f645f | itself, by four roads | 24 | the same |
| 738f1b27, 7b0066f5, the trunk | 109f645f | 12, 6, 6 | the same |
| 109f645f | 7b0066f5, the trunk | 12, 12 | the same |

- *`--ask-again`:* its memory is in no file. In the same game the second flagged program is asked for the word, and not for its consent. In a game loaded, by checkpoint or by replay, a flagged program is put the question, and one without the flag is given the brief (`flag`). An older save has nothing of it, and opens.
- *A kept station whose model has a NO on record since:* **nobody is seated past it, by any of four roads**, though the right word is given: "No station is offered", no brief, no order run, the log not touched. With the record gone, the consent question is put. With a yes, the brief comes whole (`nocase`).
- In the loaded game the station still stands as held by that model after the refusal, and nobody sits at it, till the owner stands it down. So it is with any loaded station.
- *Replay:* the same by both roads, through nudge, pause, taking up, the half hour's end and the owner's line (`silent`).

**(6) `harness.seating` widened: no save parts by it. CONFIRMED.** READ: a replay seats a station again by the act itself (`door_act` "reseat"), which does not ask the rule; the rule is asked only by a door, the harbour and the terminal. TRIED, by the save most likely to part (`make6`): on the trunk and on 7b0066f5 a model opts out at the watcher's, is stood down at the officer's after it, and is seated there again with nothing asked, which the new rule would refuse. Opened here by checkpoint and by replay: the same log and seats, the model still held at the station. When its next program comes, it is put the consent question. That is the new rule, and right.

## What ran

- On 109f645f, slow ones too, two workers: `test_kept_seat`, `test_mcp_server`, `test_outside_door`: 288 passed, none failed.

## NOT CHECKED

- The true thirty minutes, a computer that sleeps meanwhile, and Windows: not to be had here.
- What the door's reader has: the consent's road at a kept and a held station, 416, the order beside a way out.
- The opt-out token and the word given together in one field. A kept station on another ship through a save. The rest of the suite.

## The mend of S1, as tried

```diff
diff --git a/freesail/agents/remote.py b/freesail/agents/remote.py
index 5e765735f..4c8aaaaca 100644
--- a/freesail/agents/remote.py
+++ b/freesail/agents/remote.py
@@ -1299,7 +1299,8 @@ class Desk:
                 return
             # (left meanwhile, or taken again since by a road that is not this desk's: the time
             # is the kept seating's, and puts nobody else out)
-            if not self._is_kept(seat):
+            ours = any(s is seat for s in self.seats.values())  # (its station not another seat's now)
+            if not ours or not self._is_kept(seat):
                 seat.kept_until = None  # (and a later seating's own mark stands)
                 return
             self._unkeep(seat)
```
