# Verdict 13: bf972314 and 05ed9ea4 (`claude/pkg-138` at db055a89)

An independent reading, by play with stand-in seats and by both roads of a load. No real agent program was started, and nothing on the builder's branch was changed. "Road" below is `transcript` (this build's own save) or `acts` (another build's).

## The result

- **bf972314: FAIL, on one must.** Where the model held its station at the moment loaded, the ruling holds, and it holds well. **Loaded to a moment before the model was seated, the model takes its station by itself a few seconds later.** The loader has just said "it is not seated again in this game". It happens on the ordinary road, a save of this build's own, on the player's ship; and on a consort's too, where the model had been seated there twice.
- **05ed9ea4: PASS, with one should.** Its last clause was true before bf972314 and is not true after it.

## MUST

### 1. The model that left for good is seated again, unasked, when its seating lies after the moment loaded

**What I did.** On the frigate a model was seated at tick 30 and left for good at tick 120. I saved, and loaded with `start_world(--load mine.json --until 20)`, the command line's own way in. Then I let the clock run.

**What I read:**

| Tick | What the game said or did |
|---|---|
| 20, the loader | "the model that left left this game for good at Morning watch (04:02), which is after the moment loaded. That is held to: it is not seated again in this game." |
| 20, the stations' table (`Desk.stations`) | "The officer of the watch (the model that left, through the local runner): stationed" |
| 20, another model asks at the door | 409: "...is held by the model that left (the game was loaded with the station held)... Stand it down first" |
| 20, the model itself asks | 409: "...left this game for good at Morning watch (04:02)... the station stays open to another model" |
| 30, the log | "The officer of the watch takes the station (the model that left, through the local runner)" |

So the loader's line is false, the two refusals contradict each other, and the station is shut to everyone but the owner's stand-down.

**It also plays.** With the same model at the captain's station, its recorded order was given again in the loaded game: tick 30 "The captain's station has the deck", tick 60 "By the captain: setting the main topsail." It stayed until its recorded leaving came round at tick 120.

**Four shapes of it.** All are by the `transcript` road, with the clock run on 120 seconds:

| The play | Loaded to | What happened |
|---|---|---|
| Seated once, left for good | before the seating | takes the station at its old tick |
| Stood down at 40, seated again at 80, left for good at 150 | 60 | station empty at 60, the model back at it by 90 |
| Another model at the station first; this one relieved it at 80 | 20 | the other is there at 20; the barred one has the station by 90 |
| Stood down from one station, seated at a second at 80, left for good from that | 20 or 60 | its first station is emptied as it should be; it takes the second at 80 |

**A consort's.** With one seating, the X's station and the launch's did not do it in what I ran. With two (the X's officer seated at 61, stood down at 101, seated again at 141, left for good at 211; loaded to 120) the barred model had her watch by 150.

**By the `acts` road** it never happened.

**The next save keeps it.** A save made 20 seconds after such a load, loaded again by either road, has the model barred and at the station.

**Tick 0.** `--until 0` shows the same waiting station. There the next save's replay also parts from its play ("Its replay parted ... between tick 0 and tick 1"). The parting is the trunk's: 65256535 has it too.

**Why.**
- `held_to` passes over a station that is not yet started (`freesail/core/left_out.py`, `if h.agent.released or not h.started or h.model_name != identity`).
- A restored station not yet seated waits with its tick in `_start_at`, and `Harness._tick_step` seats it when the clock comes to it (`freesail/agents/harness.py:1484`). That is a playback's own seating and never asks `seating`.
- The second and third shapes come by the recorded `reseat` in the transcript, which does not ask either.

**Why the tests pass.** `tests/test_leaving_for_good_holds.py` does load to `seated - 5`, but `_on_watch` counts only stations that have started, and nothing runs the clock on from there. With `not h.started` taken out by hand, one test of 37 fails, on the player's ship by `transcript`.

**Whose fault it is.** The self-seating is older than bf972314; 65256535 does the same in all four shapes. But the ruling is that the leaving holds at every moment of the save, and the new line promises it. A test for the mend should run the clock past the old seating, and past the old re-seating. Taking out `not h.started` alone would not reach the second and third shapes. I tried no cure.

## SHOULD

### 1. Another model's recorded future also plays on after an earlier load (the trunk's, not this commit's)

The loader says "what the save holds after it is left out, and the game goes on from it". By the `transcript` road that is not so for the stations of the player's ship. With no leaving for good anywhere, a model held at 20 stood down by itself at its old tick and was seated again at its old tick; one not yet seated took its station. By the `acts` road none of this happens, so the two roads give two different games. It is the root of the must, and mending it there would mend both. It wants its own entry if it has none; I did not search every record for one.

### 2. The sentence of 05ed9ea4 is no longer true in its last clause

It says a loaded save "may have it at the station again, and seat it unasked even where it left for good". I made the second leaving fail with the builder's own test helper, saved, and loaded to the save's end:

| Build | Road | At the station | Barred |
|---|---|---|---|
| 65256535 | transcript | yes | no |
| 65256535 | acts | no | yes |
| db055a89 | transcript | yes | **yes** |
| db055a89 | acts | no | yes |

The first clause is true. The second was true on the older build and is not now: the door refuses the model. What is left is a barred model shown at a station that others are told is held, and the loader says nothing of it. With `--until` at the save's own last tick the station is emptied and the line is said, because only then is `held_to` called (`freesail/core/replay.py`, `if until_tick is not None`). Either the clause goes, or `held_to` is called on every load by replay; I have not tried the second.

**How likely:** very unlikely. It needs a leaving in the second that breaks, and then a second failure as the leaving is made again. I reached it only by making the act raise.

## MAY

1. **The time has no day.** `units.time_stamp` gives "Morning watch (04:02)" alone. For a save of several days, "at Morning watch (04:02), which is after the moment loaded" can be read at ten in the forenoon as a time already past. The day would settle it. Read, not played over a day.
2. **"Enough.." in the refusal.** A reason with its own full stop is given a second. It is the trunk's (`seating`, the station's branch, which does not use `full_stop` as the consent branch does), but this work shows that sentence to more people.
3. **The consort is named two ways**: "of the X's station" where the leaving is kept on the game, "of X's station" where it is on the station.

## The lead's eight points

**1. The ruling, by play.** Moments tried: 5 seconds before the seating, 40 seconds after it, the second before the leaving, the leaving, and the end; both roads; ours, the X's, the launch's.
- *Barred:* at every one, by the rule of seating. The must is that a playback does not ask the rule.
- *A checkpoint:* `--until` never reads one, even with one beside the save (tried). A load to the end from a checkpoint is untouched by this commit; that I read and did not play.
- *The owner's hand:* **the owner cannot seat that model by asking either.** `reseat` and the door both refuse it by name, and the harbour's launch, the terminal's door and the agents' door all ask the same rule (read). This is the older rule for any leaving for good in play ("not seated again in this game, at any station") and not new here. But your note says the ruling bars the unasked seating and not the owner's hand, and the game does not make that distinction. That is a question for the owner, or a correction to the note.
- *Another model:* seats at the emptied station at once, by `reseat`; the door opens its consent question.
- *What is said:* true and plain where the station was held at the moment loaded. The table then reads "released: left the game: Enough, for good". For the harbour I read the table it is given and the refusals, and opened no page.

**2. A time not yet come.** Yes, in one case: where the model held no station at the moment loaded, the refusal to the model's own door says it left at 10:02 in a game standing at 10:00. It is true of the save and odd in the world. Only whoever asks for that model reads it, and I found no other station told of it. You have ruled that it stays, and I would not call it a fault.

**3. Leavings not for good.** A stand-down and a client gone: not barred, still at the station at the earlier moment, no line, both roads. The builder's own tests cover the token and a plain `opt_out`.

**4. The consent question.** One who left for good there is barred at the earlier moment, as you ruled, with one line and no station called empty. One who never left is untouched. With the consent branch taken out by hand, two tests fail.

**5. Saves of saves.** From each of the five moments I played on 45 seconds, then saved and loaded three times over by both roads: every ship's log the same each time, the same refusal, the same stations, and exactly one record of the leaving, never two and never none. The consent leaver the same over four saves, earlier loads among them. After a load to an earlier moment the later save calls that moment the time of leaving, so the true time is lost from the second save on. That follows from the design.

**6. The limit.** See the second should.

**7. The older tests.** No, none that I could find.
- I ran the 40 tests of those six files that load or replay to a tick, at db055a89 and at 65256535: 40 passed on each.
- Only `test_ship_not_there` has models that leave for good. I made `held_to` raise wherever it had a leaving to hold to, and ran that whole file: all 82 passed, so it never had one there.
- The other five have no leaving for good in a game they load (by a search of the files).
- The two new files pass clean: 55 tests.

**8. What the builder has not said.**
- The must.
- "A load to a save's end: nothing" is not quite so. In a save whose leaving lies past its last tick (the limit above) a load to the end now bars the model where it did not before. That is for the better.

## Planted faults

One at a time in `held_to`, against the 37 tests of `test_leaving_for_good_holds.py`:

| Fault | Caught by |
|---|---|
| every station taken as played on past | 21 fail |
| none taken so | 2 fail |
| the later record kept beside the new one | 6 fail |
| no consent branch | 2 fail |
| the stamp not carried at the consent question | 2 fail |
| the unstarted station emptied too | 1 fails |

## Not tried

A visitor aboard another ship; the director's seat; a save of several days; a page in a browser; an older build loading the new save (the builder's account, not mine); the whole suite.
