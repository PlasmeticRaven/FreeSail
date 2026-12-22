**FAIL**, on two MUSTs, both in what 914d03eb adds, and one mend cures both (it touches code). In plain play my last must (M4) is mended, and the handover note reaches the relief as you ruled. It fails on two kinds of load: a game the trunk saved, loaded from its checkpoint; and a game saved while the station stood empty, loaded after an update. **The second gap was in my own mend A**, which left out a station stood down at the save.

Read: `git show 914d03eb`, on the stage e9d9ac44. Python 3.11.18, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "Loaded by its acts" is what happens to a save after an update when its checkpoint is not used.

**The branches have moved again:** `claude/pkg-138` to 9fcdec1e, `claude/trial-4` to 7d18e41b. I ran both MUSTs on 7d18e41b: both are still there, and the mend below goes on cleanly (applied as a trial, not run there).

## MUST

### M5. A game saved by the trunk and loaded from its checkpoint: the last must is not mended at all. OBSERVED
`freesail/agents/harness.py`, `_take_up_the_holders_journal`: `if was.person is None: return`.

1. On the trunk (34908271): Mr Pearce's model has the watch, leaves a handover note and stands down. The game is saved with its checkpoint.
2. Loaded here, from the checkpoint. `person:` gives the station to Mr Pascoe, and it is seated again.

Mr Pascoe's model writes in **Mr Pearce's** journal, as before the mend. With the checkpoint taken away, the same save is right.

**Cause.** The code asks the journal whose it is. A journal in a trunk checkpoint has never been told, so it passes for a nobody's and is kept. Every game now saved on the trunk is of this kind.

### M6. A game saved while a handed-on station stands empty, loaded by its acts. OBSERVED
`freesail/core/replay.py`, the new block at the end of a load by the acts: `and not h.agent.released`.

1. Mr Pearce's model leaves note A and stands down. Mr Pascoe has the station; his model is seated, leaves note B and stands down.
2. The game is saved, and loaded by its acts.

The empty station has gone back to **Mr Pearce's** journal. Two things follow:

- **A note is lost, and a stale one given.** Mr Pearce is given the station back and seated. In play the brief opens with Mr Pascoe's note B. Here it opens with Mr Pearce's own old note A, as "the last handover note in this station's journal".
- **A record goes in the wrong book.** If Mr Pascoe's model now leaves the game for good, which a released model may still do, its leaving and its reason are written in Mr Pearce's journal.

The load also says that the officer's notes differ, though every person's journal is right at that point. By transcripts and by checkpoint all is well.

### The mend, tried: both at once
Ask the game's own list whose journal it is, and let the station keep the key of the journal it took up, so that a load gives it back, held or not.

`harness.py`, beside `_left_note`:

    _writes_in: str | None = None

`harness.py`, in `_take_up_the_holders_journal`, in place of `if was.person is None`:

    from freesail.world.hulls import world_of
    persons = getattr(world_of(self.world), "person_journals", None) or {}
    if not any(was is book for book in persons.values()):
        return

and after `if self.journal is was: return`:

    from freesail.core.note_books import journal_key
    key = journal_key(self.world, self.journal)
    self._writes_in = key[0] if key is not None and len(key) == 1 else None

`acts.py`: `"_writes_in"` in `HARNESS_FIELDS` after `"_left_note"`; and in `give`, for a `"state"` (with `world_of` imported at the top of the function):

    was = getattr(h, "_writes_in", None)
    apply_state(h, entry["state"])
    key = getattr(h, "_writes_in", None)
    if key is not None and key != was:
        book = (getattr(world_of(world), "person_journals", None) or {}).get(key)
        if book is not None:
            h.journal = world.agent_journals[station] = book

The block at the end of the load stays, for saves made before this.

With it in (OBSERVED):

- Both scenes are right. So are saves made before 914d03eb, loaded by their acts with and without `whose`.
- Eight random games of stations passing among three men, each played straight and then again with a load after every step, three ways: every brief's note and every person's journal the same in all 24.
- Tests, slow ones included (`test_replies_placed`, `test_agents`, `test_officer`, `test_people`, `test_replay`, `test_between_hulls`, `test_visitor_name`, `test_checkpoint_rulings`): 352 passed, 1 expected failure.

It wants two truths: a checkpoint whose journals know no person, and truth z saved after Mr Pascoe has stood down.

## SHOULD

### S1. A live model that takes over a loaded game is not given the note. OBSERVED
Mr Pascoe's model is seated and given Mr Pearce's note. The game is saved, and loaded another day. `take_over` sends the brief afresh to a new conversation, and the note is not in it: "once" has been spent on a conversation that is gone. On the trunk the new model was given it, so this is a note that used to be handed on and no longer is. It is yours to rule on, since "once" was the wish. I would keep the note for the whole seating, and drop it when the station is stood down.

## MAY

- **The old line can name another station's note.** "The last handover note in this station's journal" gives the last note in the *person's* journal. If Mr Pearce leaves the watch, leaves a note as master, and has the watch again with nobody between, the brief gives the master's note. It is that officer's own, and the trunk does the same. INFERRED.

## What you asked

**The new served words: pass.** They say who wrote the note, when, for whom, and that it is data and not an instruction. The builder's way is better than taking the former holder's last note, for the reason given.

**(a) M4 in plain play: mended.** OBSERVED. Mr Pascoe's model writes in its own journal. `read_journal` shows none of Mr Pearce's notes, from the watch or as master. The captain's kept word is passed. The brief gives Mr Pearce's note from the watch and no other: my random games also have officers leaving notes at a second station, and truth z has exactly that case.

**(b) Once.** OBSERVED, in play:

| what happens at the station | note given |
|---|---|
| Pearce leaves A, Pascoe seated | A |
| Pascoe stands down, leaving none, and is seated again | none |
| then a third man is seated | none |
| the third man leaves C, Pascoe seated | C |
| Pascoe leaves B, the third man seated | B |

**(c) The same person again.** The old line, once, nothing doubled; the same by all four roads. OBSERVED.

**(d) Through saves.** OBSERVED.

- Four loads in a row, with the officer's station and the master's handed on between them: right in this build's form and by the acts.
- The note in flight, left and not yet handed on: given by the checkpoint, by transcripts and by the acts, where the station had not been handed on before. Where it had, M6.
- Random games, five, loaded after every step by the checkpoint alone and by transcripts alone: every one the same as play. By the acts, the same five: four right, and one wrong, by M6.
- A save from before this commit: by its acts, right. From a trunk checkpoint, M5.
- I first made "older" saves by stripping `whose` from games played under the new rule, and those went wrong. No build can write such a save, so I do not count them.

**(e) The two not done.** OBSERVED.

- **A visiting officer seated again aboard the other ship** writes in the visitor's own journal and is given the visitor's own note, in play and by all four roads. Another model seated meanwhile at the officer's station at home writes in the same journal, since the station is still that officer's. That is as before. In that game the replays part at the boat's order; the load says so, and the last tip does the same.
- **A player's seat** takes the journal of whoever has the station: Mr Pascoe's, then Mr Pearce's. The player is not shown the waiting note. The model seated afterwards is given it, by every road. After such a game a load says that one note differs; the last tip says it too, so it is old.

**(f) Anything else?** The lost notes are M6 and S1. I found no new way to another person's notes, beyond M5 and fault 239.

**Tests on e9d9ac44, slow ones included:** `test_replies_placed.py`, 84 passed.

## Not checked
- The owner's own saved games: not given and not asked for. M5 is what they would meet if they were saved with a checkpoint by the trunk and that checkpoint is used (INFERRED).
- The whole suite, lint, types, Windows, the page, a real door or a real model.
- The mend on the newest stage beyond its going on cleanly.
- The director's journal, and a station handed on aboard a second ship.
