**NOT YET for the kept seat, 738f1b27: TWO MUSTS, both small, both mended in a trial.** The line the owner is told to type can go to a game that has been put away, and says it worked. And a word can stand in a consent record, a file, though by then it opens nothing.

The rest is right: the word in no other file, every save and load, every replay, and the half hour of real time.

Read: 3edc683d and 738f1b27 over the join 7b0066f5; saves carried both ways with it, and from the trunk 7743816c. Python 3.11.18, scratch copies, each probe under a time limit. My clients are bridges of the tests' own kind, in one process; no real client and no model. TRIED = I ran it and saw it. READ = I read it and reasoned. Scripts in `reader/scripts/`: `k60.py`, `k61.py`; the scene's name is given each time.

## MUST

**M1. The owner's line goes to a game that has been put away. TRIED** (`samewindow`). `freesail/agents/remote.py`, `Desk.owner_lets_go`.
- A station is kept. The owner opens a save in the same window (`replay <file>` at the console's prompt). The game now in hand holds the station for the same model.
- The owner types the line given in the notice, `stand down the officer of the watch of the Amazon`. The window says "... is let go, at your word."
- **In the game in hand the station is still held.** It was let go in the game put away. Typed again, it is an ordinary order, and works.
- The cause: the line is looked for among all the desk's seats, and it is not asked whether the seat is of this game. `time_is_up` does ask.
- In the browser, a new game begun in place of the old: with another model seated at that station, right, for the new seat has taken the old one's place. With nobody seated there I did not try it.

*Mend, tried:* pass over a seat whose `parent` is another game. The line then goes on as the order it is, and lets the station go in the game in hand.

**M2. A word in a file, by the letter of your bin. TRIED** (`consentword`). `freesail/agents/mcp_server.py`, `_call_seated`.
- A model leaves by `opt_out`. A new program for it is asked the consent question again. The model calls `take_up` with the word of the brief it still has.
- At a station the bridge answers that call itself. In the consent conversation it sends it to the game as any call, and it stands in the consent record: `{"arguments": {"word": "cotton pocket 621"}, "tool": "take_up"}`.
- **That word opens nothing:** its seating is over, and the next brief has a new one. I found no road by which a word still good comes there.

*Mend, tried:* the bridge answers `take_up` itself in every phase; away from a station, "No word is asked of you here. Nothing was done." The record then has no trace of it. It is a line said to a model in the consent conversation, in place of "There is no tool named 'take_up' in this conversation", so it is yours to rule on.

## SHOULD, on these commits' own lines

**S1. The clock does not know its seating. TRIED** (`twins`). `remote.py`, `time_is_up`. The page says that "the clock now acts only on the seating it was begun for". It holds because the first seat is gone from memory by then, and the clock with it. Where anything still holds that seat (I held it by hand), the first half hour's end puts out the second model, itself kept, long before its time. I met no such holder in play. *Mend, tried:* give the clock the number of its seating, and let it do nothing to another.

**S2. A garbled name. TRIED.** "The officer of the watch's station **of the watch of the Amazon** is let go, at your word." The ship's name is cut from the line at the first "of the". *Mend, tried:* take the station's own words off the front.

## WHAT WAS ASKED

**(a) The word in no file.** TRIED (`files`). A life with every turn in it: seated; cut; taken up with the word; cut; a wrong word, and the brief again; the half hour out; seated anew; cut; let go by the owner. Four words, the wrong one among them. I searched 25 files, the checkpoints opened first, for they are compressed and a search of their bytes as they lie finds nothing in them. Also the page, its state, its snapshot, its log and its list of stations, the owner's window, the turns, the transcript, the journal and the log. **No word in any**, nor the name of the field it is kept in. Apart from it: M2. (The builder's test searches the files as they lie; it would not see a word in a checkpoint. A line to open them would make it hold what it says.)

**(b) A save and a load.** TRIED (`make`, `load`). Saved at six moments, each opened by its checkpoint, as a player opens it without one, by the transcripts and by the acts: 24 loads.

| saved | the station after the load, by all four |
|---|---|
| before the cut | held, the deck with it |
| kept, a captain's question open | held, the deck with it |
| taken up, standing by | held, the deck and the stand-by with it |
| the brief sent again | held, the deck with it |
| the half hour out | let go |
| let go by the owner | let go |

In every one the log is the same, the seats are the same, no half hour is running, and the model's new program is given the brief whole at its first call. **None seats anybody without it.** The same in one window, where the old seat and its word are still in the program's memory: the brief comes whole, and the old word does nothing (`samewindow_back`).

**(c) The replay.** TRIED.
- The same six, by both roads: the same log. So also games sailed by the driver's own running clock at 600, and held (`pace`).
- The ship's own silence while kept, for two and a half hours: nudged at 3600, paused at 7200, then taken up with the word, or let go by the clock, or by the owner. The same log and seats by both roads, during and after (`silent`).
- One replay of mine by the transcripts did part. I had paused the station by my own hand, not by any road of the game. It parts the same with no cut and no keeping (`byhand`), so it says nothing of the kept seat.
- *Saves of the join's build 7b0066f5, and of the trunk, opened here:* six and six, by checkpoint and replay: the same log and seats.
- *Saves made here, opened on 7b0066f5:* twelve, the same log and seats, a kept station held. It says only that another build wrote them.

**(d) The clock and the pause.** TRIED, with the thirty minutes set to nine seconds, and the driver's own thread running.

| | let go after | game time meanwhile |
|---|---|---|
| clock at 600, its turn open | 8.9 s | 2,086 s |
| the game held | 9.0 s | 0 |
| clock at 600, paused, the unanswered pause set to 2 s | 9.1 s | 2,640 s |
| clock at 600, a captain's question open | 9.0 s | 2,640 s |

The time is real time in each. An open turn holds the clock at 1 before the cut, and not after. A question open at the cut is given with the asking and is the open turn once the word is given (the builder's test, READ). If nobody comes back, the station is let go and the log has the question with no answer and no word that there was none.

**(e) One seating's half hour and the next holder.** TRIED (`clocks`). Kept; let go by the captain's order, by the owner's line, or by the model's own word; another model seated, with the brief whole. The first half hour runs out: the second is untouched, whether its client is there or it is itself being kept. S1 is what that rests on.

## What ran

- With the four mends below: `tests/test_kept_seat.py` and `tests/test_mcp_server.py`, slow ones too, two workers: 164 passed, none failed. None of them tells M1, M2, S1 or S2, so each wants a test.

## NOT CHECKED

- The real program over its pipes, but by the builder's tests in that run. The true thirty minutes. A computer that sleeps in the middle of them.
- A kept station on another ship through a save. A director's seat, or one the harbour started.
- What the door's reader has. The later merge. Windows. The rest of the suite.

## The mends, as tried

```diff
diff --git a/freesail/agents/mcp_server.py b/freesail/agents/mcp_server.py
index 72e1cfd15..6c8b73085 100644
--- a/freesail/agents/mcp_server.py
+++ b/freesail/agents/mcp_server.py
@@ -274,6 +274,7 @@ AS_IT_WAS_WORDS = (
     "You are at your station, as you left it, and the brief you hold is not sent again."
 )
 NOTHING_ASKED_WORDS = "You are at your station, and no word is asked of you. Nothing was done."
+NO_WORD_HERE_WORDS = "No word is asked of you here. Nothing was done."
 
 # The lengths a tool's words are kept within at this bridge (package 148, the first real
 # seat's own finding: the `stand_by` tool's words reached the model cut off partway
@@ -1905,9 +1906,11 @@ class Bridge:
                 text, brought = self._ask_owner(str(args.get("question") or ""), raw), True
             elif self.phase == STATION and name in ("say", "stand_by") and not token:
                 text, brought = self._hand_back(name, args, raw, call_id, progress)
-            elif self.phase == STATION and name == TAKE_UP and not token:
-                # (never sent to the game as a call: what is in it is in no transcript)
-                text, brought = NOTHING_ASKED_WORDS, False
+            elif name == TAKE_UP and not token:
+                # (never sent to the game as a call: what is in it is in no transcript, and in
+                # no record of a consent conversation)
+                at_station = self.phase == STATION
+                text, brought = NOTHING_ASKED_WORDS if at_station else NO_WORD_HERE_WORDS, False
             else:
                 text, brought = self._one(Reply(calls=(ToolCall(name, args),), raw=raw)), True
         except GameError as e:
diff --git a/freesail/agents/remote.py b/freesail/agents/remote.py
index 0cd369fb4..a5ef6e2ba 100644
--- a/freesail/agents/remote.py
+++ b/freesail/agents/remote.py
@@ -1178,7 +1178,7 @@ class Desk:
             kept.keep(h, True)
             # by weak references: a game that is over is not held in memory by its clock
             desk, held = weakref.ref(self), weakref.ref(seat)
-            clock = threading.Timer(kept.KEPT_S, _time_is_up, (desk, held, seat.kept_until))
+            clock = threading.Timer(kept.KEPT_S, _time_is_up, (desk, held, seat.kept_until, h.agent.seatings))
             clock.daemon = True
             clock.start()
             if h.save_fn is not None:
@@ -1230,6 +1230,7 @@ class Desk:
                     s
                     for s in self.seats.values()
                     if s.kept_until is not None
+                    and (s.parent is None or s.parent is self.world())  # of this game
                     and s.harness is not None
                     and kept.is_kept(s.harness)
                     and plain(self._line_to_let_go(s)) == said
@@ -1240,7 +1241,7 @@ class Desk:
                 return None
             self._unkeep(seat)
             seat.asking = None
-            ship = self._line_to_let_go(seat).partition(" of the ")[2]
+            ship = self._line_to_let_go(seat).removeprefix(f"stand down the {seat.station} of the ")
             self._let_go(seat, "the owner let it go, its door having closed", "the owner")
             words = f"The {seat.station}'s station of the {ship} is let go, at your word."
             self.say(f"FreeSail: {words}")
@@ -1248,13 +1249,16 @@ class Desk:
             self.changed()
             return words
 
-    def time_is_up(self, seat: Seat, until: float) -> None:
+    def time_is_up(self, seat: Seat, until: float, seating: int | None = None) -> None:
         """Nobody came back: the station is let go, as a door's closing let it go before."""
         with self.lock:
             if seat.kept_until != until or seat.harness is None:
                 return
             # (left meanwhile, or taken again since by a road that is not this desk's: the time
             # is the kept seating's, and puts nobody else out)
+            if seating is not None and seat.harness.agent.seatings != seating:
+                seat.kept_until = None  # another's by now, who may be kept in his turn
+                return
             still = kept.is_kept(seat.harness)
             self._unkeep(seat)
             if not still:
@@ -2273,11 +2277,11 @@ def _a_way_out(reply: Reply) -> bool:
     )
 
 
-def _time_is_up(desk: Any, seat: Any, until: float) -> None:
+def _time_is_up(desk: Any, seat: Any, until: float, seating: int) -> None:
     """A kept station's clock has run out (`Desk._keep`), where the game is still there."""
     d, s = desk(), seat()
     if d is not None and s is not None:
-        d.time_is_up(s, until)
+        d.time_is_up(s, until, seating)
 
 
 def _reconnected(seat: Seat | None, model_name: str) -> bool:
```
