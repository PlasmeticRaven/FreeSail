**470deecb: PASS.** No must, no should, no may. My should of the last reading is mended by both roads.

**1aac5c5b: PASS WITH FINDINGS.** No must, three shoulds, two mays. Both of its musts hold: no load that replays a save lost a leaving, and what was passed over stays through save after save. The shoulds are: one new sentence that is not always true, one new log line that tells our stations too much, and a leaving still lost *in play*, which is older than either commit.

Read: `git show 470deecb` and `git show 1aac5c5b`, on the stage cf56fb48, which holds both. Python 3.11.18, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "By its acts" is how a save is loaded after an update.

---

# 470deecb: a station moved in the second that breaks

**Is every such game now loaded as played by both roads, the leaving kept? Yes.** OBSERVED, in my own scenes that found it:

| in the second that breaks | before any leaving | after the model leaves |
|---|---|---|
| our visiting officer comes home; the same, her ship lost too; our officer goes across | as the second before | as played, by both roads; the leaving kept, the station released |
| the launch hoisted in with the officer in her; the same with the player in her | as the second before | the same |
| the launch lost, with either in her | as the second before | the same |
| a station let go by the game, its model then leaving for good | | the bar kept, by both roads |

**The one game with visitors that parted: it still does,** by transcripts only. OBSERVED. The save of the second *before* the fault parts at the same place, in the same words, so the fault and its mend have no part in it; by its acts it loads as played. It is the older matter of a replay by transcripts with visitors, which the loader says. My other nine random games are right in everything, as last time.

The two things the builder kept beside my mend, the order aboard and the journal, are right (INFERRED). The player's own seat is not put back; I agree it has no leaving to lose (INFERRED).

---

# 1aac5c5b: a save whose replay has not a ship it needs

## SHOULD

### S1. "It may be taken up aboard the Amazon" is not true of another ship's station. OBSERVED
`freesail/core/replay.py`, `_not_there_words`.

- The missing ship is a merchant brig, the X, with her own mate's model at her watch. The loader says: "The officer of the watch's station aboard her is left empty; **it may be taken up aboard the Amazon**." It may not. The Amazon has a station of that name, but it is another station. The clause is true only of the Amazon's own boat.
- With the player in the launch when the save was made, the same sentence ends "it may be taken up aboard **the the Amazon's launch**", though the Amazon's own watch is held. The words are taken from the ship the player follows, and not from the boat's own.

**Mend, tried:** say the clause only of a boat of the game's first ship, and read that ship:

    mother = getattr(world, "first_hull", None)
    if mother is None or not ship.startswith(f"{mother.id}:"):
        return said
    ours, held = getattr(mother, "stations", None), getattr(mother, "agents", None) or {}

and `_ship_name(world, "", mother)` for the name. All six of my games then say only that the station is left empty, and the builder's test of the launch still has its clause.

### S2. The new line about the consent question tells our stations of another ship's. OBSERVED
`freesail/agents/harness.py`, `_KeptLeaving.door_act`.

A model left the X's watch by its own word; the replay has no X; the model asks for a station and is asked again. The line goes into **our** ship's log: "The consent question was put again to MODEL-Z, an instance of which had left the officer of the watch of the X's station by its own word: the answer is recorded as a yes." Our officer's `read_log` shows it. So a station of ours learns that a ship called the X had a model at her watch, who it was, and that it had left. With the X there, the line goes to her own log, and our officer sees nothing. In this game nobody aboard has ever seen her.

**Least mend, not tried:** name no ship and no station in the line where the station was not our ship's ("had left a station of this game by its own word"), and keep the station's name in what the save holds.

### S3. In play, a ship let go still takes her leavings with her. OBSERVED; older, the same at c7318ac8
`freesail/world/crews.py`, `release_done`.

A model leaves the X for good. A minute later the X is done with, in a second that is whole. **From then on that model may be seated again**, for `seating` finds nothing. The new code brings the bar back when the game is saved and *replayed*, which it did not before. By the game's checkpoint, which is the usual load, it stays lost. I do not call it a must of this commit, since it is lost before any load and was before. But it is the rule you have set, and the place to keep it now exists. It goes well with fault 249 (b).

**Mend, tried,** in two places:

- In `release_done`, before the hull is dropped, put each leaving of her stations (`leavings_on`) into the game's `leavings_kept`.
- In `fault._record_struck`, take out of `leavings_kept` any that a station has again, or a ship put back has them twice.

With it the bar holds in play, by the checkpoint and by both replays.

*Tests with S1's and S3's mends in,* slow ones included (`test_ship_not_there`, `test_clock_fault`, `test_stopped_saves`, `test_consent_promises`, `test_between_hulls`, `test_visitor_name`): 123 passed.

## MAY

- **A visitor's leaving is named clumsily.** Our officer went down into the launch and left for good there; the launch is missing. The refusal then says: "ONE left this game for good at ..., at the officer of the watch, of the amazon, aboard the the amazon's launch of the Amazon's launch's station". The station's name has the ship in it already, so `_leavings_not_there` should not add her again. ("The the" is in the older name.) OBSERVED.
- **In that same game, loaded by its acts, the officer's station at home reads as held** by the model that left it for good, and the loader does not say so. The bar is kept, so that model is not seated again; another may take the station over (INFERRED). OBSERVED, as to the station.

## What you asked

**The two musts.** OBSERVED.

- *A leaving is never lost by a load:* final and not final; aboard a boat and aboard a brig; by a visitor in the boat; by both roads. The refusal, or the asking first, is right each time. Two ships lost in two loads one after the other: both leavings kept.
- *What was passed over stays:* see the next.

**Where the builder says to press.**

- *The rule of seating reading the kept leavings:* right, but for the words above. The later of a kept leaving and a station's own is the one that decides (INFERRED).
- *A launch manned again after the load:* I lost the launch, manned her again with a new officer, played on, and then saved and loaded **five times in a row**, by this build's form and by another's in turn. I did it for a first load by each road. In all ten loads every log, journal and station is as played, the first launch's acts are still in the record, and the measure did not move.
- *Two builds one after the other, which it had not tried:* that is the same run, and a second in which the second build loses the launch too, after the first lost the X. Three orders of the two roads, and a load to a tick between. Every one loads again to the same logs, says nothing twice, and keeps both ships' parts. My "another build" is a save with another build's stamp, and not another build's code.

**A save with nothing lost is byte for byte what it was.** OBSERVED. I played one game at c7318ac8 and here, with a brig, a visitor and a model that had left: saved from play, saved after a load by each road. The files are the same, but for the stamps of the build, the engine and the system and the door's own salt, which I took out of both.

**The consent conversation's words are untouched:** its file is unchanged. A model asked again is told of its own leaving, at the station it left.

**The served words, by name:**

| the words | |
|---|---|
| "At ..., tick ..., the Amazon's launch was not there in the replay, and what was done aboard her from then is left out" | pass: true, in the game's voice |
| ", 4 orders among it" | pass |
| "The officer of the watch's station aboard her is left empty" and the form for several | pass |
| "it may be taken up aboard the Amazon" | **S1**; true of the launch alone |
| "Its replay parted from the game ... : the Amazon's launch was not there in the replay" | pass |
| "The consent question was put again to ..., an instance of which had left the ...'s station" | true; **S2** as to who hears it |

**Does any station learn a thing it must not?** By the loader's words, none: they go to the player alone. By the log line, S2.

**Tests on cf56fb48, slow ones included:** `test_ship_not_there`, `test_clock_fault`, `test_stopped_saves`, `test_replies_placed`, `test_consent_promises`, `test_checkpoint_rulings`, `test_checkpoint`, `test_agents`: 354 passed, 1 expected failure.

## Not checked
- The owner's own saves, the xebec's among them: not given and not asked for.
- The guard's side of 470deecb: its own reader's.
- The whole suite, lint, types, Windows, the page, a real door or a real model.
- The words for several stations: read in the code, not seen said.
- A very long save, for the time the new asking takes at each act.
