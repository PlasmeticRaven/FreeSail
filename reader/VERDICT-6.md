**FAIL**, on one MUST, which is the rest of M5, and the mend I gave you for M5 did not cover it. It touches code: a few lines in one place, `freesail/core/replay.py`. Everything the builder says of 940e8848 held, and I pass both of the builder's additions.

Read: `git show 940e8848`, on the stage d603dfe1. The trunk's saves were made by cd14c129, the stage's second parent. Python 3.11.18, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "Loaded by its acts" is what happens to a save after an update when its checkpoint is not used.

**For the lead's decision.** This is not a regression: the trunk does the same with the same save. It is a MUST by the rule you gave, a model's record mixed with another's, and by the ground on which you took M5: games saved by the trunk are the ones players have now.

## MUST

### M7. A trunk game whose station had already changed hands, and is HELD at the save, loaded from its checkpoint. OBSERVED
`freesail/core/replay.py`, `read_checkpoint`, after `_rebind(world)`.

1. On the trunk: Mr Pearce's model has the watch, and is stood down. `person:` gives the watch to Mr Pascoe and makes Mr Pearce master, with a model of his own. The watch is seated again. The game is saved, with both at their stations.
2. It is loaded on the stage from its checkpoint, live models take over, and it is played on.

Mr Pascoe's model still **writes in Mr Pearce's journal**, and its `read_journal` shows what Mr Pearce's model writes as master. The mend acts when a station is *seated again*; this one is never stood down, so it goes on so for the rest of the seating. Loaded by its acts, the same save is right, because the end of that road sets each held station right. The checkpoint's road has no such step.

**Mend, tried.** In `read_checkpoint`, after the loop that clears `_sampling` and `_delivering`:

    from freesail.agents.journal import journal_of

    persons = list((getattr(world, "person_journals", None) or {}).values())
    for _hull, harness in harnesses_of(world):
        if not harness.agent.released and any(harness.journal is book for book in persons):
            harness.journal = journal_of(harness.world, harness.station.name)

With it, Mr Pascoe's model writes in its own journal and reads nothing of Mr Pearce's. What it wrote before the save stays in Mr Pearce's, as on the other road. Saves by 914d03eb and 9fcdec1e load as they did without it. Tests with it in: `test_replies_placed`, `test_checkpoint`, `test_older_checkpoints`, `test_boarding_checkpoint`, `test_station_saves` and `test_visitor_name`, slow ones included: 147 passed. It wants a truth: truth z's trunk game, saved with Mr Pascoe seated.

## SHOULD

None.

## MAY

- **The builder's second addition is held by no test.** Take out the line in `_say_handover` that drops the note when the officer leaves one of his own, and all of 7-997 z passes (plant p5). My scene in answer 3 would hold it.
- **A save made by 914d03eb or 9fcdec1e, with a handed-on station empty, loaded by its acts,** still has M6: the station goes back to its first man's journal. Such a save holds nothing to tell by. Those tips were never named, so I count it as no player's save.
- **After a load by the acts, a journal so given back has not been told whose it is** until it is next asked for. The code now asks the game's list, so nothing I ran went wrong. Two people of one name might be confused by it. INFERRED: the order by name always took the same one of the two, so I could not reach it.

## What you asked

**1. M5 on the real thing.** OBSERVED. Three games played and saved by the trunk's own code, each loaded here from its checkpoint and by its acts, then passed on or seated again:

| the watch at the save | writes in | note given |
|---|---|---|
| empty, never handed on; now Mr Pascoe's | Mr Pascoe's, both roads | Mr Pearce's |
| handed on, and empty; now seated again | Mr Pascoe's, both roads | Mr Pascoe's own last |
| handed on, and held | by the acts Mr Pascoe's; **by the checkpoint Mr Pearce's (M7)** | not asked |

The suite's truth fails when the mend is taken out (plant p1).

**2. M6: mended.** OBSERVED, my own scene, by the checkpoint, by transcripts and by the acts:

- The empty station keeps Mr Pascoe's journal. A released model's leaving, and its reason, is written there.
- Mr Pearce, seated again, writes in Mr Pearce's own journal and is given Mr Pascoe's note, not an old one.
- The oldest form, with `whose` stripped from the notes, still goes wrong in this scene. No build can write such a save, since the stripping stands for a build that never handed a journal on; I do not count it.

**3. The note, for the seating.** OBSERVED, in play, and in the same game loaded from its checkpoint and by its acts beforehand:

| when | the note |
|---|---|
| the brief at the seating | given |
| the samples after it, 900 ticks | in none |
| given the deck | given again, once |
| saved, loaded and taken over by a live model | given |
| after an officer's own handover note | gone; that officer's own is given instead |
| saved, loaded and taken over after that | that officer's own |
| stood down and seated again | that officer's own; the old one is gone |

**Both additions: pass.** An officer's own note is the later one and should stand. Giving the note again with the deck is right and not a doubling: it is when the note is wanted, an officer's own last note was always given then, and it comes once for each giving of the deck.

**4. The eight random games: equal to play.** OBSERVED. Each was played straight, then with a load after every step, three ways: 24 of 24, in every person's journal and every brief's note.

**5. Saves from before.** OBSERVED.

- By the trunk: right but for M7.
- By 914d03eb and by 9fcdec1e: held or empty, by the checkpoint and by the acts, the seating afterwards writes in the right journal and gets the right note when the same man goes on. The one exception is the second MAY.

**6. To another person's notes, and the two not done.** OBSERVED.

- I found nothing new let through by this commit.
- **The director's journal** stays the director's log in play and by all four roads: a director seated again writes in it and is given its own handover note. The officer's `read_journal` and `read_log` show none of it, and the director's `read_journal` shows none of the officer's.
- **A station handed on aboard a second ship:** the note in flight, the new officer's own journal, the station empty at the save, and the first officer back, all right by the checkpoint, by transcripts and by the acts.

**Plants**, against 7-997 z:

| taken out | caught |
|---|---|
| p1 the game's list asked, not the journal | yes: the trunk's journals |
| p2 the key given back by the acts | yes: the station empty at the save |
| p3 the note standing past the first brief | yes: z, both cases |
| p4 the note gone at the stand-down | yes: z, both cases |
| p5 the note gone at the officer's own note | **NOT CAUGHT** |
| p6 the note kept among the acts' fields | yes: z, "after" |

**133150a7:** I tripped over nothing of it.

**Tests on d603dfe1, slow ones included:** `test_replies_placed`, `test_agents`, `test_officer`, `test_people`, `test_replay`, `test_between_hulls`, `test_visitor_name`, `test_checkpoint_rulings`: 354 passed, 1 expected failure.

## Not checked
- The owner's own saved games: not given and not asked for.
- The whole suite, lint, types, Windows, the page, a real door or a real model.
- M7 for a visiting officer, or aboard a second ship.
- A game saved by a build older than the trunk.
