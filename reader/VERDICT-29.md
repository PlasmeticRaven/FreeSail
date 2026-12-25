**NOT YET: ONE MUST**, new with b9db51ac. When a prize master comes home while another model has our watch, that model is given his journal to read and not its own. And once it lets go, a word that the captain leaves for the watch goes into his book, and the next model never hears it. A mend is tried; it cures play, the save and the checkpoint, and not yet a load by the acts.

My two musts of VERDICT-27 are closed, and my S1.

Read: de02c661 against 24eda90b, played on your stage d66f6533. Python 3.11.18, four cores, scratch copies. Stand-in seats only: no command-line agent program and no real model was started. TRIED = I ran it and saw it. READ = I read it and reasoned. The scenes are in `reader/scripts/s29.py`, by the names given here.

*A word on my early word.* It said that TWO's notes are not in the save. In the scene as I then had it, my own call had done that, and I sent a correction at once. It does come about in play, by an ordinary order, as told below.

## MUST

**M1. The master home, and the books crossed. TRIED, in play** (scenes `homebook`, `keptword`). `freesail/agents/journal.py`, `journal_of`, `journal_seen`.
- Our officer, ONE, takes the prize. TWO is seated at our watch, with nobody bound to it, and has a book of its own: right. "Burn the prize": the master is home, his seat stood down. TWO still holds our watch, as you ruled.
- **`read_journal` gives TWO the 24 notes of ONE, and none of its own.** That is the old book, shown to the newcomer.
- TWO lets go. "Tell the officer: mind the glass" is answered "nobody holds the station; the word is kept". It is kept in ONE's book. FIVE is seated, **and is never told it.** On 24eda90b it was.
- From then on the save's journal of the watch is ONE's. What TWO and FIVE wrote is in no journal of the save. The checkpoint has it.
- Loaded by the acts, what TWO wrote after the master came home goes into ONE's book: TWO has 2 of its 7 notes.
- ONE takes the watch again after TWO: it writes on in TWO's book, and reads its own old one.
- The cause: a book is looked for by the man bound to the station. Home again, he is told as the holder of our watch. The seat goes on writing in the book it began.

*Mend, tried* (the text is at the end): while somebody has the station, the book is that of the seat. A seat that takes its station asks by the man, as now. A station taken again takes the bound man's book, where he has one. In play, in the save and by the checkpoint: TWO then reads its own; FIVE hears the captain's word; ONE has its own book again. One limit: the save's journal of the watch is TWO's only while TWO has the station. When it has let go the journal is again that of the man bound there, ONE's, and FIVE writes on in that one; TWO's 7 notes are then in the checkpoint and not in the save's journal of the watch.

**Not cured: the load by the acts.** There TWO still has 2 of its 7 notes, as on the stage, and ONE at the watch again has 2 of 29. My first form of the mend cured TWO's there as well, by letting `acts.give` ask the seat too. **Do not take that form: it broke the builder's own test** (`test_a_prizes_captain_and_our_watch_have_each_a_book_and_every_act_by_every_road`): a game loaded by the acts, saved, and loaded by the acts again gave ONE's note to TWO. The cause: on that road a seat is made at the game's beginning, under the man bound then (Mr Pearce), and goes on holding *his* book when Mr Ward is bound. So the seat cannot be asked there until a binding on that road changes the seat's book as it does in play. That is the other half of this must.

## SHOULD

**S1. A trunk's save opened by replay, and saved here, is another game again at its next replay. TRIED** (`hd36.py`). A game of the trunk: the officer has the deck, is told and allowed things, lets go, and another takes the station.
- By its checkpoint: right. Journals, transcripts and logs are the same, at the first load and at a second and third.
- By replay (the acts): the loader says that it parted, as the ships session says it would. Saved, and that save replayed by this build, it goes by the transcripts and parts *again*. The first other line is the seating: "What the captain's word allowed lapsed with it" is said the second time, and not the first. By its acts the second save is the same game.
- The seats and the journals are right all through; it is the log. On 24eda90b the second replay is the same game.

**S2. "None written in play", of notes that were. TRIED** (scene `waiting`). Another build's save, both seats held, loaded by the acts to a moment before the second was seated: "The Amazon's officer of the watch: ... 17 entries differ, none written in play". They are ONE's, and he wrote every one; the save has them under the prize's captain. `journal_notes` lets such a difference be only where the whole book is found under another name, and at the acts' road it is not. New since 24eda90b. If you hold every false sentence of the loader's a must, this is one.

## MAY

- **Y1.** Opened by replay, the trunk's save gains one note in the officer's journal: "Allowed by the captain: set (the studding sail", with a bracket never closed. The trunk did not take that sentence for leave, and this build does. TRIED.

## What you asked

**1. My two musts.** Closed. TRIED, by my scenes as they were.
- *A book each* (`onebook`, `notes`): nobody bound to our watch; another man bound; by the harbour's own door; the prize's captain let go and taken by a third. Each has its own in all four, and the same by checkpoint, transcripts and acts. (VERDICT-27's Y1, the master's earlier notes left at his old station, is cured with it.)
- *Saved again* (`twoseats`): saved, loaded by the transcripts, played on, saved, and taken by another build: opened by its acts, every act there.
- *Saves of 24eda90b* (the prize let go and held, another man bound), loaded here by the three roads: the same game.

**2. The waiting seat.** Closed. TRIED, loaded to 600 and to 820, the second seated at 840: by the transcripts nothing waits, the page lists only who is there, and the model given our watch keeps it 200 seconds on. I did not load to the very second of 840.
*Beside package 138,* READ: they do not fight. This guard takes the waiting seat out inside the loop over the playbacks; 138's `_none_to_come` runs after that loop, and would find nothing. Once both are in, this one is still wanted for its other half: "it was never seated", at the save's end. In `core/acts.py`, 138's `_held_station` must ask `seat_at`, as you have it.
*For whoever joins them,* TRIED: a plain `git merge` of 7d959b93 onto the builder's own tip de02c661 stops at conflicts in nine files of the game: agent, harness, journal, remote, acts, events, fault, replay and world. `core/left_out.py` is there. Onto the *stage* d66f6533, the same merge says instead that `core/left_out.py` was deleted on this side, and leaves out of `world.py` what 138 put there. So join it to the builder's tip, not to the trial tree. Two of the conflicts are in the very places of M1: `journal_of`, and the seat's taking its station again, where 138 has a mend of its own (`_take_up_the_holders_journal`). I did not try M1 with the two joined.

**3. The words heard again.** TRIED, on a trunk's save and on one of this stage. Opened by the checkpoint, and again, and a third time: journals, transcripts and log are the same each time, no notice is put twice, and nothing is written a second time. By replay, a save of this stage: the same. A trunk's: S1 and Y1. READ: `heard_at_load` hears only a station that has no leave of the new shape, so the second load finds nothing to do. The scene had no leave that lapses, so I did not see that notice given.

**4. The new journal, and the old one.** The old book is whole: 24 of 24 after he is home, under his own name. While he is away nothing of it is shown to the newcomer. After he is home, M1: it is shown, and the model that comes back writes in the wrong one.

## What ran

- `pytest --slow -n 2` on d66f6533: between_hulls, door_follows, consort_leaving_saved, checkpoint, replay: 102 passed.
- With the mend as printed below, `--slow -n 2`: checkpoint, door_follows, between_hulls, officer: 142 passed; and the scenes `homebook` and `keptword`.
- With the form just before it, consort_leaving_saved and replay passed too. That form failed two checkpoint cases (old playtest saves, whose world has no stations at all); the last form differs from it only in that look-up. I did not run those two files again on the last form.
- With my *first* form, a wider run (agents, captain, director, orders, parity and others) had 428 passed and the one failure told in M1 when I stopped it. It did not finish, and I did not run those files on the last form.

## Not checked

- The officer's side of the seam, and the order in `load_report`, which another reads.
- The player himself as prize master, or at our watch.
- A prize sent in, sold or retaken with both seated.
- 138 joined with this and played: I only tried the merges told above.
- The rest of the suite; Windows; the page in a browser; any real model or saved game of the owner's.

## The mend of M1, as tried

```diff
diff --git a/freesail/agents/harness.py b/freesail/agents/harness.py
index d17dd629..66ba5108 100644
--- a/freesail/agents/harness.py
+++ b/freesail/agents/harness.py
@@ -199,7 +199,13 @@ from freesail.agents.agent import (
     voyage_words,
 )
 from freesail.agents.fake import Transcript
-from freesail.agents.journal import HANDOVER_KIND, WORD_PASSED_KIND, Journal, journal_of
+from freesail.agents.journal import (
+    HANDOVER_KIND,
+    WORD_PASSED_KIND,
+    Journal,
+    _holder_name,
+    journal_of,
+)
 from freesail.agents.model import (
     DATA,
     MODEL,
@@ -780,7 +786,7 @@ class Harness:
         self.save_fn = save
         self.door_note = door_note
         self.agent = AgentState(station, session_kind=session_kind)
-        self.journal: Journal = journal_of(world, station.name)  # the person's (45c)
+        self.journal: Journal = journal_of(world, station.name, taking=True)  # the person's (45c)
         self.turns: list[Turn] = []
         self.transcript: list[dict[str, Any]] = []
         self.brief: Brief | None = None
@@ -888,7 +894,7 @@ class Harness:
         self.agent.station = station
         self._home = home
         hull.agents[station.name] = self
-        self.journal = journal_of(hull, station.name)
+        self.journal = journal_of(hull, station.name, taking=True)
         log = hull.log
         self._seen_log = self._sample_seen = len(log)
         self._latest = self._horizon = (len(log), {})
@@ -1031,7 +1037,7 @@ class Harness:
         if self._start_at is not None:
             # made at the start of a replay, and seated now: the book of whoever holds the station
             # now, as in play, and not of who held it then
-            self.journal = journal_of(world, self.station.name)
+            self.journal = journal_of(world, self.station.name, taking=True)
         self._start_at = None
         # its number among every station's replies and acts from outside the loop (package
         # 138): a door seats a station between two ticks, and a replay seats it there
@@ -4388,6 +4394,9 @@ class Harness:
         a = self.agent
         world = self.world
         left = a.released_reason
+        his = getattr(world, "person_journals", None) or {}
+        if _holder_name(world, self.station.name) in his:
+            self.journal = journal_of(world, self.station.name, taking=True)  # the book of the man it is now
         was = self.model_name
         relieved = was != identity
         a.relieved = was if relieved else ""
diff --git a/freesail/agents/journal.py b/freesail/agents/journal.py
index fdc1814d..409e6b86 100644
--- a/freesail/agents/journal.py
+++ b/freesail/agents/journal.py
@@ -92,7 +92,7 @@ def _holder_name(world: Any, station: str) -> str:
     return str(getattr(person, "name", "") or "")
 
 
-def journal_of(world: Any, station: str) -> Journal:
+def journal_of(world: Any, station: str, taking: bool = False) -> Journal:
     """The journal a station writes in and reads back (package 45c, the owner's word of
     2026-10-15 and his note 21 of gate m6a-2): the journal of the person who holds the
     station, so that a person moved to another station, or two stations of one kind held
@@ -103,6 +103,11 @@ def journal_of(world: Any, station: str) -> Journal:
     save and `show the officer's journal` read) and by person (`World.person_journals`),
     the two names one object, re-pointed when the station's holder changes."""
     journals = world.agent_journals
+    held = None if taking else _of_the_seat(world, station)
+    if held is not None:
+        if not any(held is b for b in (getattr(world, "person_journals", None) or {}).values()):
+            journals[station] = held  # a man's own is under his name, and not left to the next
+        return held
     who = _holder_name(world, station)
     if not who:
         journal = journals.get(station)
@@ -123,6 +128,16 @@ def journal_of(world: Any, station: str) -> Journal:
     return journal
 
 
+def _of_the_seat(world: Any, station: str) -> Journal | None:
+    """The book of whoever has the station now: it is the one they write in, though the man bound
+    to it changes under them (a prize master home, whose watch another has). None where nobody
+    has it, or a seat of a replay has not begun."""
+    h = (getattr(world, "agents", None) or {}).get(station)
+    if h is None or h.agent.released or not h.started:
+        return None
+    return getattr(h, "journal", None)
+
+
 def _of_one_gone(world: Any, journal: Journal) -> bool:
     """Whether a book is a man's who is of another ship's company now."""
     from freesail.world.hearing import own_hull
@@ -165,6 +180,9 @@ def person_journal(world: Any, person: Any) -> Journal:
 def journal_seen(world: Any, station: str) -> Journal | None:
     """The station's journal as `journal_of` finds it, or None when there is none yet; a
     read, which makes none."""
+    held = _of_the_seat(world, station)
+    if held is not None:
+        return held
     who = _holder_name(world, station)
     by_person = getattr(world, "person_journals", None) or {}
     if who and who in by_person:
diff --git a/freesail/agents/seat.py b/freesail/agents/seat.py
index b82060b7..3c5f7d33 100644
--- a/freesail/agents/seat.py
+++ b/freesail/agents/seat.py
@@ -184,7 +184,7 @@ class PlayerSeat:
         self.agent = AgentState(self.station, session_kind=SESSION_PLAY)
         self.agent.stationed_tick = world.clock.tick
         self.agent.last_heard_tick = world.clock.tick
-        self.journal: Journal = journal_of(world, name)  # the person's (package 45c)
+        self.journal: Journal = journal_of(world, name, taking=True)  # the person's (package 45c)
         self.model_name = "the player"
         self.door = str(door or "console")
         world.player_seat = self  # type: ignore[attr-defined]
@@ -222,7 +222,7 @@ class PlayerSeat:
         extra = getattr(getattr(hull, "ship", None), "extra", None)
         if isinstance(extra, dict):
             extra["player_seat"] = self
-        self.journal = journal_of(hull, station.name)
+        self.journal = journal_of(hull, station.name, taking=True)
         name = hull_name(hull)
         where = f"a visitor aboard the {name}" if home else f"home in the {name}"
         self.note(f"Aboard the {name}, {where}: {station.title}.", kind="agent.stationed")
diff --git a/freesail/core/acts.py b/freesail/core/acts.py
index dc5d100d..d91567a3 100644
--- a/freesail/core/acts.py
+++ b/freesail/core/acts.py
@@ -523,7 +523,7 @@ def give(world: Any, entry: dict[str, Any], build: Callable[[Any, dict[str, Any]
             )
         if journal is None:
             seat = None if station in agents else seat_at(world, station)
-            journal = journal_of(world, station) if seat is None else seat.journal
+            journal = journal_of(world, station, taking=True) if seat is None else seat.journal
         journal.append(world, d["text"], kind=d["kind"], by=d.get("by") or "")
         return
     if "state" in entry:
```
