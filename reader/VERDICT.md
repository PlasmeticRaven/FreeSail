**FAIL**: the fault this was sent back for is ended (no note went to another ship's journal in anything I ran), but two ways remain, both reached with ordinary orders, by which loading a game puts one person's notes into another person's journal aboard the same ship; both are older than this change, and each has a mend of a few lines that I tried.

Read: `git diff daf81e5d HEAD` at 906f334a. Python 3.11.18, four cores, in scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned.

**For the lead's decision.** Neither MUST is a regression: the trunk does both the same (OBSERVED). This tree is better than the trunk in every case I compared. They stand as MUSTs because the brief counts a note in the wrong journal as one, and because `note_books.py` says of a save of this build "A replay writes it there" and the report's 9.1 says "there and nowhere else", which the first shows is not so.

## MUST

### M1. A save of today's form: a nobody's journal is looked for by its station's name, and the station may by then be another man's. OBSERVED
`freesail/core/note_books.py:49-68` (`_by_key`, the `"of"` road).

Scene, using only a door's act, the director's `person:` order, a player's order and a reseat:
1. A model holds the watcher's station, which is bound to nobody, and writes notes.
2. It is stood down. `person: "Mr Pearce" comes aboard as watcher`. Mr Pearce is the officer of the watch and has a journal already.
3. `tell the watcher to look lively`, and the watcher is seated again. Its harness writes on in the first, nobody's journal.
4. The save is replayed by its acts, as every other build's save is, so after any update.

The watcher's four later entries go into **Mr Pearce's** journal (6 entries where play had 2). The load says "One station's notes differ ... The Amazon's officer of the watch: ... 4 entries differ, where the play wrote 2", and does not say they are the watcher's. The same game in the *older* form loads right: only the new form is wrong. By checkpoint, and by the transcripts, it is right.

Least mend, tried: before taking `hull.agent_journals[key[1]]`, look among the game's harnesses for a journal whose `(hull, station)` is the key and which is no person's:

    books = list((getattr(game, "person_journals", None) or {}).values())
    for _aboard, h in harnesses_of(game):
        j = getattr(h, "journal", None)
        if j is not None and (j.hull, j.station) == key and not any(j is b for b in books):
            return j

### M2. A save of this very build, replayed: a station seated after its person changed writes in the former person's journal. OBSERVED
`freesail/agents/harness.py:774`, by way of `restore` (5408) and `start` (1017).

Scene: Mr Pearce is officer of the watch. `person: "Mr Pascoe" comes aboard as officer of the watch`; then a model is seated there. Saved, and replayed with no checkpoint beside it, or **loaded to a tick** (which always replays). All of Mr Pascoe's notes are in **Mr Pearce's** journal, and Mr Pascoe has none. A game loaded to a tick goes on so, the model reading another man's journal as its own. The load says only that the officer of the watch's "2 entries differ, of 3 written in play".

Cause: a replay by transcripts builds every harness at tick 0, and each takes its journal then, by who holds the station at tick 0. By the acts, and by checkpoint, it is right.

Least mend, tried: in `Harness.start`, before `self._start_at = None`:

    if self._start_at is not None:  # restored: whose the station is now
        self.journal = journal_of(world, self.station.name)

**Both mends together:** every journal is entry for entry in M1's and M2's scenes, in every form, and to a tick. All 30 cases of 7-997 pass, with 7-900, 7-902, 7-905 f and g, and 7-909 (38 passed). I ran no other tests on the mended copy. Each wants a truth of its own. 7-997 k comes near M2, but loads its game as another build's only.

## SHOULD

- **S1. The exception left unmended (question 4) is wider than the report says, and then silent.** OBSERVED. `note_books.py`, `_may_be`. Details in answer 4. Mend the report's words, and let the load say it.
- **S2. An older save's parting can be dated later than its cause.** OBSERVED. `acts.py:403` (`refused[-1]`). With the boat's order carried out in play at tick 120 and a second refused in play too at 121, the older form says tick 121. Today's form says 120, rightly. The report says only that it "could still be dated at an order play refused too". Taking the first of the candidates errs early, which is the safe side for "was the play's until". Or say "at or before".
- **S3. Two rules of today's form are held by no test.** OBSERVED (plants 02 and 03): stop keeping `"whose"` altogether, or look for every nobody's journal on the first ship, and all 30 cases of 7-997 pass. The first is the heart of this hash. The report owns to the first and not to the second.

## MAY

- `replay.py:1921`, "could not be told from the save" is also said of a save of today's form whose note names a ship the replay has not (`_by_key` gives None). There the save does say whose it was. INFERRED.
- `replay.py:1738`: after three further partings the rest are dropped without a count. INFERRED.
- `test_replies_placed.py:618`: the comment "never more differing than were written" now stands over a sentence that says exactly that more differ.
- A station's `say` in a checkpoint from before goes into the hour's roll-up after loading. The report says so; the load does not. INFERRED.

## The questions

**1. Is a journal still chosen by a bare name across hulls? No; by station within one ship, yes (M1, M2).**
- `"whose"` goes by the person's key; `"of"` by ship and station (M1). Older notes go through `OldNotes`, every road of which names a ship or a settled journal, but for item 4's guess. `journal_of` asks one hull.
- Random games of my own: the frigate and two brigs, a captain and an officer held on each, a watcher; boats sent, accepted and refused; visitors; stations stood down, reseated and rebound on the frigate; notes in the same words and out of turn.
- 8 games loaded four ways (this build's replay, by the acts, older form, checkpoint), every journal compared under every name: 31 of 32 loads exact. The other, in the older form, left out one "Out of turn." that others had written in the same words, and said so.
- 8 games loaded with the boat's pull cut to a tenth of a mile, in today's form and the older: all parted. No note was in a journal of someone who had not written it, and one was left out and said.
- These games seat every station at the start, so they could not meet M2. I found M1 and M2 by scenes of their own.

**2. Truths g and j.** Each pins what it says, by entries and counts and no digest: g each ship's own journals entry for entry, and the count of notes in all; j the two men's entries, before and after a checkpoint. With the old faults planted: g fails in the first three cases run (I stopped there), and j fails. OBSERVED.

**3. Words.** Old: "...tick 35; 32 entries differ, of 2 written in play." New: "...tick 35; 32 entries differ, where the play wrote 2." It moved because "32 of 2" is no fraction; the sentence is as it was where no more differ than were written. Every served sentence added or altered:
- "..., where the play wrote N" (altered);
- "... and taken up by this one." (was "taken up from its checkpoint.");
- "This save is from before each station's reply was kept in its place, so it was replayed by its stations' acts." (cut short where it parted);
- "..., by its stations' acts" for "its stations as they played, each order and word at its moment" (where it parted);
- "Its replay parted from the game as it was played at T, tick N: ... From there the game is another from the same beginning.";
- "It parted further at T, tick N: ...";
- "The game is handed over at T, tick N, before that moment.";
- "... its order 'X', carried out in play, was refused in the replay: ...";
- "... it was never aboard the H in the replay, and what it did there as a visitor is not replayed";
- "... it was never aboard the H in the replay, where its order (or the S's order) 'X' was refused (...); what it did there as a visitor, from tick N, is not replayed";
- "... it was aboard the H (or was held by nobody) in the replay when it acted at its own station in play; what it did there is given all the same";
- "Whose journal N of the notes the stations wrote in play was/were in could not be told from the save: left out."

All are the loader's. In play one thing can read otherwise: after a load by checkpoint, "(by the officer of the watch's order)" where it said the captain's. That is right.

**4. The exception.** Built, and it happens. OBSERVED, older form only:

| Scene | The captain's note | Said? |
|---|---|---|
| as described | in the new officer's journal | yes, as the officer's notes differing by one entry |
| the new officer then succeeded too | in the new officer's journal | **nothing** |
| the same, and the new officer **had** written | in the new officer's journal | **nothing** |
| the new officer had written, and is not succeeded | left out | yes |
| the stand-down 20 s later, or none | left out | yes |
| the captain not succeeded | right | - |

- So "has written nothing" is not needed once the new officer is succeeded as well. And "nothing says so" is untrue of the scene as described, and true of the wider one.
- It still wants a note out of turn and another's act on the same ship in the same tick, and it is one note at a time.
- Could the load say it? Yes. Count each older note that is in none of the save's journals (`which is None`) and is placed by the closing act alone, and say: "N notes are in none of the save's journals; they were given to whoever acted next, and may be another's." Cost: a counter and a sentence, none in play. It would also be said of notes rightly placed (a lost ship's), which is why it says "may". Not built. INFERRED.

**5. The three shoulds.**
- *Dating:* right for a save of this build. An older save: S2.
- *`_held_station`, asked of the act's own ship:* right; plant 08 is caught by h.
- *The process-wide set gone:* right. "The director's station is bound" does now fall to the roll-up (OBSERVED: the one line of all my logs whose mark changed). Nobody at play reads the change: every door I found (console, server, samples, `read_log`) drops the director's lines first (`for_the_record`). INFERRED from its callers.

**6. The mend in `World.record`.** `str(actor).startswith("the ") and self.is_station(actor)`. I listed every `record` call in `freesail/` by its syntax tree. Those that reach the World's give text or nothing; the dictionaries in the list are the data of other `record`s with another order of arguments, as far as I followed them. A dictionary, a list, None or a person cannot begin with "the ", so none reaches the set. Only an object that cannot be a key and whose words begin "the " would break it, and there is none. Safe. OBSERVED for the test, INFERRED for the rest.

**7. The five not mended.**

| | As described? | How bad for a player with an old save |
|---|---|---|
| Two of one name shared a journal | Yes by replay: all notes in one man's (whoever writes first), the other none, and said. By checkpoint the one shared journal stays under both stations. OBSERVED (the shared name was given by hand) | Mild: the save itself has them as one |
| "Name#2" by the order made | As read. INFERRED | Rare: wants a namesake and a parting |
| Dated at an order play refused too | Yes, and it can be later than the cause. OBSERVED (S2; the second order put into the save by hand) | Mild: a wrong moment, the fact right |
| A prize's log lines change places | Yes: her officer's "stood down" comes after "Taken possession" in the replay, five lines later and not two places changed, and the load says her log parted. OBSERVED | Alarming words for the same game; no journal harmed |
| A harness lost with her ship | Yes: she leaves the sea, the harness still reads "stationed", writes nothing more, and no line is logged. OBSERVED | Not a load's fault; bad in play for whoever holds that seat |

**8. Play has not changed.** OBSERVED. Six shipped scenarios on both trees, seed 7, the officer, watcher and (where they could be seated) captain held, and a second ship's captain and officer where one was near: first-action (1.5 h), convoy, blockade, encounter, prize-home (2 h each), directed-passage (3 h). In all six the logs of every hull, line for line with their data, are the same; so are the journals and every turn the stand-ins were sent. The one difference is the director's line above.

**9. Saves both ways.** OBSERVED on first-action, with the Renard's stations held:
- the parent's save on this tree, by checkpoint and by replay: the play's log and journals, and it says another build wrote it;
- each saved again and loaded again, by both roads: the same game, and it names both builds;
- this tree's save here, saved and loaded again: the same;
- this tree's save **on the parent**, by checkpoint and replay: loads, and is the same game. It ignores the new keys (INFERRED) and so finds journals by the old rule, faults and all.

**10. Plants.** One at a time in a scratch copy, against 7-997. "Expected" = only the cases I expected to catch it were run, stopping after three failures.

| | Fault planted | Where | Caught by |
|---|---|---|---|
| 01 | the old fault: first journal of the station's name on any ship | note_books | g |
| 02 | `whose` not kept in play | acts | **none** of all 30 |
| 03 | a nobody's journal sought on the first ship | note_books | **none** of all 30 |
| 04 | a journal settled as another's may be written in | note_books | k, o |
| 05 | the act that closes a note sought on any ship | note_books | **none** of all 30 |
| 06 | a writer's names only those of the save's end | note_books | p |
| 07 | another seated over the first not noticed | note_books | o |
| 08 | "held" asked of any ship | acts | h (g passes) |
| 09 | an absent visitor's acts given | acts | e, both |
| 10 | whether play refused an order not kept | acts | e, kept |
| 11 | dated at the visitor's first act | acts | e, old |
| 12 | an order refused in play too kept as a cause of a parting | acts | none of b, e, h (others not run) |
| 13 | notes left out not said | replay | k |
| 14 | the builds played under forgotten | replay | a, another build |
| 15 | refused orders not carried to the checked copy | replay | none of b, e, h (others not run; the report says no truth holds it) |
| 16 | later partings not said | replay | e, both |
| 17 | one journal for two of a name (the old fault) | journal | j |

**11. Tests, with `--slow`.** `test_replies_placed.py`: 67 passed. The other twelve files: 314 passed, 1 expected failure. Known truths 7.384, 7.392, 7.458, 7.605, 7.606, 7.607 and 50: 74 passed. No failures.

## What I would most want tried on the owner's saves
1. v3.1-1: every journal beside the save's own, by ship and person; the count left out; the first parting said (the report reasons 7421 or near) and the Lynx's at 27680.
2. The same, saved again and loaded twice: the same journals, the same words.
3. A save where a station changed hands **before** a model was seated at it, loaded to a tick (M2).
4. A save where the watcher's or lookout's station was given to a named person who had a journal, then taken again (M1).
5. A save with a succession of captains or officers, for item 4's silent note.

## Not checked
The owner's saves. Either test tier whole, lint, Windows. The browser. Three ships in an unparted replay with a hull lost (I ran one ship lost, in play only). The mends beyond the tests named. "Name#2" changing places in a parted replay. A real outside door. Any of the builder's own reader's 270 games.
