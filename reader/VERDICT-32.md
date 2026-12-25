**NOT YET for 8a4ad114: ONE MUST.** A sleeping player is woken by a line that turns out to be no order, and a replay of the save does not know it: it hands over a player asleep in the cabin who in play was awake on deck. The base is right. A small mend is tried.

All else I was asked holds, by every road, at every seat I tried.

Read: package 148's tip 8a4ad114 over its base edf500e8; saves carried both ways with the trunk f35ec208. Python 3.11.18, scratch copies, each probe under a time limit. Stand-in seats only: no agent program and no real model was started. TRIED = I ran it and saw it. READ = I read it and reasoned. Scripts in `reader/scripts/`: `s51.py`, `w51.py`, `pl50.py`.

## MUST

**M1. The waking is not written where the replay expects it. TRIED** (`s51.py sleep3 key`, `sleep3 seat`). `freesail/api/sail_keys.py`, `heard`; called in `ui/server.py` and `ui/console.py`.
- `heard` wakes the player before the door reads the line, whatever its words. A replay wakes the player only when an *order* among the inputs reaches `World.submit`. Two kinds of line never do:
  - a line the door refuses by a key (`standing order "x": at sunset then chase sail-...`). It is written nowhere;
  - a line the player's own seat refuses (seated as the officer without the deck: `chase the Renard`). It is kept as a driver's line.
- The shipped encounter, at the page's own driver: the player asleep below, one such line, a minute more, saved, opened by replay.

| | play | the replay |
|---|---|---|
| refused by a key | awake, on the quarterdeck | **asleep, in the cabin** |
| refused at the seat | awake, on the quarterdeck | **asleep, in the gunroom** |
| either, three hours on | 3.9 hours awake | 2.9 hours awake |
| on the base edf500e8 (the seat's case) | asleep, in the gunroom | the same |

- The loader says nothing: the two logs are alike. By its checkpoint the save is right.

*Least mend, tried* (at the end): where `heard` really wakes the player it writes a driver's line of its own kind, and the replay wakes the player at that line. Both cases are then the same in play and replay. It costs one routine line in the log ("The player wakes, to give an order."), whatever ship is on the sea. Older saves have no such line and are as before. If no line is wanted, the other way is not to wake for these two at all, as on the base; I did not try that.

## SHOULD

**S1. No test holds the replay's reading of a station's marked order. TRIED** (a plant). `freesail/core/acts.py`, `give`: `with passing_over(d)`. Taken out, all 19 tests that bear on it pass. `test_a_stations_guess_kept_in_its_act_replays_to_the_game_played` opens this build's own save, which goes by the transcripts, where the door is asked again and the act is never read. The code is right: my own scene goes by the acts. *Least mend:* in that test, replay the save by the acts too (`replay.replay(data, ship_factory, road=replay.BY_ACTS)`).

## WHAT WAS ASKED

**(a) A save of this tip.** TRIED (`make`, `load`). In the encounter: the player's guesses at the page and at the typed prompt, by a name and by an id; three models aboard the Amazon, and one who is captain of the Renard and guesses at the Amazon. Four inputs and seven station's acts are marked.
- By the checkpoint, by the transcripts and by the acts: every log of the three ships and every journal is the same, each order still passed over and none carried out. Played on, saved again and opened again: the same, with the marks all there.
- *Opened by the trunk:* by its checkpoint it loads and goes on. By replay it parts at the first guess (the trunk carries out "chase the Renard"), and the loader says "Its replay parted ... between tick 434 and tick 600", which is so. No note is lost. The next save the trunk writes after that replay has no marks among its inputs, which is right for the game it then has.

**(b) An older save, the trunk's.** TRIED.
- The same game made on the trunk, its old hole in it (the Renard's captain gives chase to "the Amazon"): the same by its checkpoint and by replay, every log and journal.
- One where a standing order fired on a ship by a name not had (`make2`): by its checkpoint right; by replay it parts at that firing, and the loader says so, within the right span. That is the parting you have accepted. A sleeping player's guess that the trunk obeyed is in the same save; it is after the parting, so I did not see it alone.

**(c) The live game unharmed.** TRIED (`w51.py`). One sea, taken twice from the same second: once "Renard" (there, in sight, her name not had), once "Qwerty". Then the whole game in memory walked, some 162,000 values, and the two compared, at once and a minute on. Twenty-four forms of order each:

| seat | pairs | differing |
|---|---|---|
| the master: a model; the page; the typed prompt | 144 | 0 |
| the lookout: a model; the page | 96 | 0 |
| the captain, asleep, at the page | 48 | 0 |

Two things apart, neither of them a difference in play: the mark itself, and the scratch store of readings already looked up in that second, which is emptied each second and is in no checkpoint. I did not try the typed prompt at the lookout's seat.

**(d) The sleeper.** M1. An order for a made-up name, and a guess, from a sleeping player: the waking is right by the checkpoint, the transcripts and the acts, and the player's hours with it.

**(e) The tests changed.**
- `test_door_follows.py`: **still held.** The three tests are about the station going with its person, not about how he names the ship. He still goes aboard the frigate by his own order, and it is asserted that he is in her. *Planted:* the station does not go with him: all three fail. The ship he left still has him: two fail. The file as it is: 3 passed.
- `test_between_hulls.py`: the same change of words, for the same reason. The fake may now ask again if the frigate is not yet raised; what is asserted after he is aboard is unchanged. The new test beside it catches the player's ship being known to every deck again.
- `test_sail_keys.py` (an id sent back): it held that a guess is kept out of the log; that was ruled away. It holds now that the log has it as often as the made-up one, and nothing else that names her.
- `test_sail_keys_guards.py` (every door says who gives the order): still held. The seat is now a stand-in that answers for the game; were the wrong giver passed, the captain is below, no guess is seen, and its own assertion fails (READ).
- `test_sail_keys_pairs.py` (a drafted sheet) and the renamed tests of `test_sail_keys_orders.py`: the refusal at entry is ruled away; what it protected is asked at the firing by new tests. The keys' halves are as they were.
- *Planted besides:* the mark not written in an act, two fail; not written with an input, three; never read by the replay, one. For the act's reading alone, S1.

## What ran

- The plants above, against the tests named.
- With my mend of M1, two workers, the slow tests left out: `test_sail_keys_orders`, `test_sail_keys_guards`, `test_people`, `test_replay`: 210 passed, none failed. A wider run with the slow ones (those of the keys, the hulls and the door as well) was cut off by a restart of my machine, about two fifths through, with no failure till then; I did not run it again.

## NOT CHECKED

- The rest of the suite; Windows; the page in a browser; any real model or saved game of the owner's.
- The join with the ships session's pieces and with package 138. My mend adds a kind of driver's *line*, not a kind of input, so 138's refusal of unknown entries is not met (READ).
- A guess by a model aboard a sleeping hull; a player who sleeps at the master's or the lookout's seat; a prize; a boat.

## The mend of M1, as tried

```diff
diff --git a/freesail/api/sail_keys.py b/freesail/api/sail_keys.py
index acde7f35d..c7efcbabe 100644
--- a/freesail/api/sail_keys.py
+++ b/freesail/api/sail_keys.py
@@ -615,8 +615,14 @@ def heard(world: Any, actor: str) -> None:
     words, so it is the same whatever ship is on the sea; the game's own hearing after it
     finds him awake and does nothing more."""
     needs = getattr(world, "needs", None)
-    if needs is not None and hasattr(needs, "heard_order"):
-        needs.heard_order(actor)
+    if needs is not None and hasattr(needs, "heard_order") and needs.heard_order(actor):
+        # kept, for the replay to wake him here too: an order refused at the door by a key, or by
+        # his seat, is no order among the inputs, and no replay would hear it
+        from freesail.core.events import Severity
+
+        world.record_driver(
+            Severity.ROUTINE, "needs.woke", "The player wakes, to give an order.", {"by": actor}
+        )
 
 
 def by_a_key(text: str) -> bool:
diff --git a/freesail/core/replay.py b/freesail/core/replay.py
index 82e151f74..c006f7b9d 100644
--- a/freesail/core/replay.py
+++ b/freesail/core/replay.py
@@ -741,6 +741,8 @@ def _give(world: World, entry: dict[str, Any]) -> None:
         # the observer's view moved (package 82, item 1), the line written by it
         world.look_at(str(data.get("words") or ""))
         return
+    if line["kind"] == "needs.woke" and getattr(world, "needs", None) is not None:
+        world.needs.heard_order(str(data.get("by") or ""))  # as `api.sail_keys.heard`
     world.record_driver(line["severity"], line["kind"], line["text"], data)
     if line["kind"] == "seat.taken":
         # the player seated at a station by a driver (package 40; `agents.seat`): seated
diff --git a/freesail/world/needs.py b/freesail/world/needs.py
index 14348a99e..c91f6e83d 100644
--- a/freesail/world/needs.py
+++ b/freesail/world/needs.py
@@ -707,26 +707,28 @@ class NeedsKeeper:
                 agent.notices.append(text)
         return text
 
-    def heard_order(self, actor: str) -> None:
+    def heard_order(self, actor: str) -> bool:
         """An order given at the prompt or the player's seat: the player who gives it is
         awake (`World.submit`). Cheap when nobody sleeps by his needs."""
         station = str(actor or "").split(" (", 1)[0]
         if station != "captain" and not str(actor or "").endswith("(the player)"):
-            return
+            return False
         people = getattr(self.world, "people", None)
         if people is None or not getattr(people, "_built", False):
-            return
+            return False
         if not any(
             p.needs is not None and p.needs.by_hand and p.needs.asleep for p in people.people
         ):
-            return
+            return False
         try:
             p, holder = self.person_of(actor)
         except Exception:  # noqa: BLE001  (an order no person of the player's gives)
-            return
+            return False
         n = getattr(p, "needs", None)
         if n is not None and n.by_hand and n.asleep:
             self.wake(p, holder, "")
+            return True
+        return False
 
     def how(self, p: Any, holder: Any) -> str:
         """`how am I`: his needs in words and when he last ate, drank and slept."""
```
