**FAIL** for the third hash, cc50727d, on one MUST. **Its mend touches code** (`freesail/core/acts.py` and `freesail/agents/harness.py`), so the whole run on the tip is stopped by it. The first of my two musts is mended. The second is mended for the first load, but comes back when that game is saved again and loaded after an update.

Read: the two commits from 9aee58f5 to cc50727d, on the stage 1f2c5db7. The MUST and its mend were run again on the named tip, 08bc26f1. Python 3.11.18, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. The first reading is in `reader/VERDICT.md`.

"The new form" is a save of today's code loaded by another build, as after an update. "The older form" is a save from before notes said whose they are.

**For the lead's decision.** The MUST is not a regression: on the trunk the same game goes wrong at the first load already (OBSERVED). In every case I compared, this hash is as good as the trunk or better. It is a MUST because a note goes into the wrong person's journal, and because one officer's model is then shown another's private word.

## MUST

### M3. Load, save, update, load: the new officer reads and writes in the former officer's journal. OBSERVED, on cc50727d and on the tip
`freesail/core/acts.py:478-495` (`frame`) and `freesail/agents/harness.py:774`.

1. Mr Pearce is officer of the watch. The captain says `tell the officer of the watch to PRIVATELY watch the purser`, which is kept in Mr Pearce's journal.
2. `person: "Mr Pascoe" comes aboard as officer of the watch`. A model is seated there and writes notes.
3. The game is saved, and loaded by the same build with no checkpoint, or **to a tick**. All is right: this is what was mended.
4. It is saved again, and that save is loaded in the new form with no checkpoint used.

Mr Pascoe's model now holds **Mr Pearce's** journal. Its `read_journal` tool shows it the private word, and a note it writes after the load goes into Mr Pearce's journal. In the older form of the second save, all Mr Pascoe's earlier notes are in Mr Pearce's journal as well. The load says only that the officer of the watch's "3 entries differ, of 3 written"; it does not say that the journal is another man's. Loaded again by the same build, it is right.

**Cause.** A replay by transcripts makes every harness at tick 0. The first thing each does is recorded as its seating, so the second save says Mr Pascoe's model was seated at tick 0, when the station was Mr Pearce's. In play it was seated later. Truth r does not save again, so it cannot see this.

**Least mend, tried: both parts together.** In `acts.frame`, in `acting`, after the `driven` check:

    if self._start_at is not None and fn.__name__ != "start":
        # restored for a replay and not yet seated: its first act is its seating (`start`)
        return fn(self, *args, **kwargs)

and at `harness.py:774`:

    self.journal: Journal = (
        journal_of(world, station.name) if start_at is None else Journal(station.name)
    )

The first part cures the scene. The second cures S1. **Do not take the second alone:** it swapped the journals of two people of one name after a second save.

With both in, M3's scene is right on the tip in all three forms, whole and to a tick. So are two people of one name, and S1. Tests with both in: on cc50727d, `test_replies_placed.py`, `test_replay.py` and the four files on boats, visitors and boarding (`test_between_hulls`, `test_aboard_another`, `test_visitor_name`, `test_boarding_checkpoint`): 120 passed, 1 failed. The failure was my scratch copy's (its `data` was a link to another tree); in a full copy of the tip with the mend that test passes. On the tip, truths e and q to v with `test_checkpoint_rulings.py`: 32 passed. It wants a truth of its own: truth r's game, saved again after the load, then loaded in both forms.

## SHOULD

- **S1. A station bound to nobody when the model is seated, and a named man's at tick 0.** OBSERVED; the same on 9aee58f5 and the trunk. Replayed by the same build, the notes go into the first man's journal and the load says **nothing**. I reached it only by changing the binding in code. I found no order that does it: going ashore unbinds the station and the door then refuses it (INFERRED). M3's mend cures it.
- **S2. The first must's own guard is held by no test.** OBSERVED (plant 20). Take out `any(journal is book for book in persons)` at `note_books.py:77` and all of 7-997 passes. My two-ship scene then fails: the watcher's four entries go into Mr Pascoe's journal. That scene would make the truth (answer 1).
- **S3. An older save whose transcript has been lost can still misplace the odd note, silently.** OBSERVED, by emptying the transcripts by hand. It needs both men to have been succeeded since. The note then goes to the new officer. With whole transcripts it is right, and I found no ordinary way to lose one. The report should say so.
- **S4. To carry, older than this package.** OBSERVED on the trunk too. A same-build replay has every model aboard from tick 0, not from its seating. So:
  - `tell the captain ...` before the captain's model is seated is refused in play and accepted in the replay.
  - An officer sent away by boat before the model is seated at that station carries the unseated model along.

  Both make the log part, and the load says so. No other person's journal gains a note.

## MAY

- `note_books.py:15`: "the the ship".
- `note_books.py:75`: `if getattr(h, "journal", None)` skips an **empty** journal, since an empty one counts as false. `is not None` is meant. INFERRED; I found no order that reaches it, since a stand-down always writes a line.
- `tools/checkpoint_names.py`, OldNotes: right ruling, inexact heading (below).

## One for the lead, not of this package: a private journal shown in play
OBSERVED on cc50727d and the trunk alike, with no save or load. The watcher's station is nobody's, and its model writes notes. It is stood down, and `person:` gives the station to Mr Pearce, whose own model writes secrets as officer of the watch. The watcher is seated again. Its `read_journal` now shows it **Mr Pearce's private notes**, and not its own, which it is still writing in the first journal.

`journal_seen` (`agents/journal.py:174`, called at `agents/tools.py:1399`) looks by the station's name, where the harness writes in `self.journal`. You called this the kind that matters most, so I think it deserves its own number.

## The questions

**1. My two musts.**

- **M1: MENDED.** OBSERVED. My first scene, and a new one: two ships, each with a nobody's watcher, each station handed on twice, then seated again. Loaded by transcripts, in the new form and the older form, whole and to a tick, and by checkpoint: every journal is entry for entry. So are two people of one name, loaded, saved again and loaded; and an officer changed twice aboard the other ship before the model was seated.
- **M2: NOT wholly.** The first load is right, whole and to a tick. The second is M3.

**2. "Its words stand in that station's transcript": is it a safe test?** Yes, as far as I could push it, but for S3. OBSERVED unless marked.

| case | what happened |
|---|---|
| The three rows I gave you, whole transcripts | all right, nothing lost |
| The same words from two stations, out of turn, some calls refused: 28 random one-ship games, older form, transcripts whole, cut short, one gone, all gone (112 loads) | no note in a wrong person's journal, none twice, every log the same |
| The same 28 games in the new form | nothing lost |
| No transcripts, the case as you described it | the note is left out, and said |
| The captain's words moved by hand into the officer's transcript | the note is left out, and said |
| No transcripts, both men succeeded | goes to the new officer, silently (S3) |

- **Shown to someone who should not read it?** I wrote a note marked PRIVATE in the captain's journal and asked the officer's `read_journal` after each load: transcripts whole, gone and altered; whole and to a tick. The officer never saw it. By this test nothing leaks; by M3 something does.
- In the 112 loads some notes were left out: in 1 game with whole transcripts, 4 cut short, 5 with one gone, 3 with all gone. I did not check there that each was counted aloud.
- Two stations' identical words at the identical tick could be exchanged and nobody could tell. It discloses nothing. INFERRED.

**3. The three notes still left out: confirmed.** OBSERVED. A visiting officer writes at a ship while another model holds that officer's station at home, in the same words. In seven games of my own, 5, 1, 0, 4, 6, 3 and 8 notes were left out. Each load said the right number, and nobody's journal gained anything.

**4. Plants.** Each was put into its own copy of cc50727d. Truths q to v were run first, then the rest of 7-997 if they passed. **02, 03 and 05 are now caught.**

| planted | caught by |
|---|---|
| 02 `whose` not kept in play | u |
| 03 a nobody's journal looked for on the first ship | u |
| 05 the act that closes a note sought on any ship | v |
| 20 a person's journal may be taken as a nobody's | **NOT CAUGHT**; my scene shows the harm (S2) |
| 21 the journal a harness still writes in not looked at | q |
| 22 no nobody's journal left: the named man's taken | **NOT CAUGHT**; no harm in my scene |
| 23 the journal not asked for again at seating | r, u |
| 24 no transcript read | s, all three |
| 25 a door's notes in a transcript not read | s, all three |
| 26 a reply's journal calls not read | **NOT CAUGHT**; no harm in my scene |
| 27 a transcript's words matched at any tick | **NOT CAUGHT**; no harm in my scene |
| 28 the odd note not taken out | t |
| 29 taken out and not counted | t |
| 30 a parting dated at the last refused order | e, third case |
| 31 a visitor's name not matched with the one at home | m, two cases |
| 32 the placed notes not carried to the checked copy | **NOT CAUGHT**; no harm in my scene |
| 33 words told aboard another ship taken for this one's | **NOT CAUGHT**; my visitor games: a few more or other notes left out, all said, none misplaced |

Of the uncaught, 20 matters. The others may be lines that nothing yet needs. I ran one scene against each of 22, 26, 27 and 32, and seven games against 33, which does not prove them idle.

**5. Saves both ways: the same game.** OBSERVED. `first-action` and `convoy`: a trunk save on the stage, a stage save on the stage, and a stage save on the trunk's parent b416bed6. Each was loaded by checkpoint and by replay, then saved again and loaded. Every log and every journal equals play, in all 30 loads. Neither game changes an officer before the seating, so neither meets M3.

**6. `tests/conftest.py`.** The twelve lines only add q, r, s, t and u to the slow list, with their reasons. v is in the fast tier. Nothing was removed, and no test left a tier.

**Your later question: the ruling on `OldNotes` (17bb43bd).** The ruling is right: it should be left off. OBSERVED: a load by the acts makes one, none is alive when the load ends, and none is pickled. It is a variable of the replay and is never on the World. What it settles is put on the World under `_note_books` and `_notes_placed`, which hold journals. Those two are kept out of a checkpoint and taken off when the load ends. So the heading it stands under, "taken off the World before the pickling", is true of those two and not of OldNotes itself. The commit's own words, "kept on no World", are exact.

**Tests on cc50727d, slow ones included:** `test_replies_placed.py`, 76 passed. `test_replay`, `test_between_hulls`, `test_aboard_another`, `test_visitor_name`, `test_boarding_checkpoint`, `test_extra_stores`, `test_rollup`, `test_people`, `test_conftest_lists`, `test_officer` and `test_agents`: 293 passed, 1 expected failure.

## Not checked
- The owner's own saved games: not on this machine and not asked for.
- The whole suite, lint, types, Windows, the page, and a real door or a real model.
- The tip beyond M3, its mend, the tests named above and the OldNotes line. I did not read the other faults' commits.
- M3 with two ships, or with more than two loads in a row.
- Whether the mend changes a game saved by this build and loaded by the trunk.
