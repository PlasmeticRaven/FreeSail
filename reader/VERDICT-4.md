**FAIL**, on one MUST, whose mend touches code. My must of last time (M3) is mended and stays mended through four saves and loads. But the mend of fault 231 turns that fault round for a **named** officer's station: when such a station changes hands and is seated again, the new officer's model now reads, and as before writes in, the former officer's journal.

Read: `git diff 2c508488 7538b19e`, on the stage 693285f8. Python 3.11.18, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "Loaded by its acts" is what happens to a save after an update.

**For the lead's decision.** The MUST has two halves. The writing half is old: the trunk does it too. The reading half is new with eedde016. If you want this package to go with only what it brought, one line takes the new half back (below, mend B). The old half would then need its own number.

**The builder's branch has moved.** `claude/pkg-138` now has 0778e5df after 7538b19e. It changes no file of the journals. I ran three scenes on it (OBSERVED): M3 is still mended, M4 is still there, and the save made in the other ship's turn still comes back right, but by replay, since that commit no longer writes a checkpoint in the middle of a second. All else here is of 693285f8.

## MUST

### M4. A named officer's station handed on and seated again: two people's records in one journal. OBSERVED
`freesail/agents/harness.py:4338` (`_reseat_now`), and `freesail/agents/tools.py`, `read_journal`.

In plain play, with no save, by ordinary orders and a door:

1. Mr Pearce is officer of the watch. A model sits there and writes notes. It is stood down.
2. `person: "Mr Pascoe" comes aboard as officer of the watch`. `person: "Mr Pearce" comes aboard as master`, and another model is seated as master.
3. `tell the officer of the watch to look to the lee braces`. The officer's station is seated again.

What follows:

- **Mr Pascoe's model writes in Mr Pearce's journal.** The two models' notes stand mixed in one book. The trunk does this too.
- **It reads what Mr Pearce's model is writing as master, as it is written.** New: on the trunk, and on the last tip, the tool showed none of it.
- **The captain's word to Mr Pascoe is never passed on.** It waits in Mr Pascoe's own journal, where nobody looks. The trunk does this too.

The brief that models read before a game says that a journal is "the journal of the person its station is bound to, carried with him to any other station he holds". Here it is not. The same brief also calls a journal "a record and not a secret", open to a later keeper. So Mr Pascoe's model reading the *old* officer's notes might be defended. The mixing, and the reading of the master's notes, cannot be.

Loads neither cause this nor cure it: all four roads give back what play had.

**Cause.** A harness takes its journal when it is first seated. Seated again, it keeps the old one, whoever has the station now.

**Mend A, tried: the whole of it.** In `_reseat_now`, just before the "Seated again" note:

    if self.journal.person is not None:
        # a named man's journal goes with him: the station may be another's by now
        self.journal = journal_of(world, self.station.name)

and in `core/replay.py`, before `world.__dict__.pop("_seated_over", None)` near line 737, for a load by the acts:

    if road == BY_ACTS:
        from freesail.agents.harness import harnesses_of
        from freesail.agents.journal import journal_of

        for _hull, h in harnesses_of(world):
            if h.journal.person is not None and not h.agent.released:
                h.journal = journal_of(h.world, h.station.name)

A nobody's journal is left alone, so truths q, x and y hold.

- With it, each officer's notes and tool are their own, and the kept word is passed.
- A new save comes back right by transcripts, by its acts and by checkpoint.
- Saves made before the mend also load right, with and without `whose`: every person's journal as it was saved, and the new officer's model writing in its own from then on.
- Tests with it in, slow ones included (`test_replies_placed`, `test_agents`, `test_officer`, `test_people`, `test_replay`, `test_between_hulls`, `test_visitor_name`): 325 passed, 1 expected failure.
- Do not set the journal at each `state` act in `acts.give` instead. I tried that, and it moved two notes of an older save.
- One thing to rule on: the brief at a seating opens with the last handover note **in the harness's journal**. When the person has changed, the new officer would no longer be given the former one's handover note. INFERRED.

**Mend B, tried: takes back only the new half.** In `read_journal`:

    nobodys = harness is not None and harness.journal.person is None
    book = harness.journal if nobodys else journal_seen(world, station)

The watcher of fault 231 is still right, and Mr Pascoe's model no longer reads Mr Pearce's notes. It cannot read its own either, as on the trunk, and it still writes in the wrong book.

## SHOULD

### S1. "Show the officer's journal" gives the whole journal to every model aboard. OBSERVED, on the trunk too
This answers your question whether any served text still reaches another's notes: **yes, this one.** `orders/stations.py:841` answers the human's order with the journal's entries as a line of the ship's log. The stations read that log.

I seated a captain, an officer, a master and a watcher, each writing a marked secret, and typed `show the officer's journal` and the same for the master and the watcher. Every one of the four was served the others' notes in its next sample, and `read_log` gives them again later. The other ship's two stations were not.

The human asking is allowed. But a model that asks is refused, with the words that a journal is read "not by another station while it is held", and this gives it the same thing unasked. It is not this package's; I think it deserves its own number. The least mend is probably to keep `query.journal` out of samples and `read_log`. I have not tried it.

## MAY

- Put the harness's first-journal line back as it was (`harness.py:777`) and truths r, w, x and y all pass. It guards only a station bound to nobody at the seating, which I reached by code and by no order. A one-line truth would hold it.

## What you asked

**1. 35df44d8, my last must: MENDED.** OBSERVED.

- **My own road** (load, save, load in three forms; whole and to a tick): the new officer's model has its own journal, and a note written after the load goes there.
- **One more turn than the test:** four saves and loads in a row, with the master's station handed on and seated between two of them. I ran it with every save in this build's form, every save by its acts, every save in the older form, and the three mixed. All sixteen loads equal play.
- **Handing on the officer's station and seating it again between saves** also loads equal to play in all sixteen, but play itself is then wrong: that is M4.
- **Plants:**

| planted | caught by |
|---|---|
| the early return taken out | w, both cases |
| the first must's guard taken out | x |
| `read_journal` by the station's name again | y |
| the first journal asked for at tick 0 again | **NOT CAUGHT** (see MAY) |

**What else passes through the early return.** In play, nothing: `_start_at` is set only on a harness made for a replay. In a replay, only the steps that look whether the station is due to be seated, and the seating is itself recorded (INFERRED, from every framed entry point). One effect, OBSERVED: some orders are refused in play because no model is seated yet, such as `stand down the officer of the watch`, but a replay by transcripts accepts them. That is the old fault I listed last time, and that load says it has parted. Saved again and loaded by its acts, such a game used to follow the parted one. Now the order is refused again and the log is the original play's. That is better, though the load again speaks of a parting. With `tell the captain ...` in the same case, one line saying that words were passed stays in the captain's own journal. No other person's journal is touched.

**A game loaded to a tick before the seating**, played on, saved and loaded: right. OBSERVED.

**2. eedde016, fault 231.** The case I gave is mended: the watcher reads its own notes and not Mr Pearce's. OBSERVED. A named officer's station is M4. Other ways to another's notes: I called every reading tool from six stations on two ships, with each station's secret marked. Only `read_log` showed any, by S1. A model that asks `show the officer's journal` itself is refused while the officer's station is held.

**The other three commits, against what I passed before:**

- **3fe9e455** touches it, for the better. A station on the other ship left the game and its door saved in her own turn. Every journal comes back right, by checkpoint and in all three forms. Before, that save's checkpoint was not used. OBSERVED.
- **1e23341c** does not touch it. INFERRED.
- **7538b19e** touches only the ruling on `OldNotes`, now under a heading that is exactly true of it. INFERRED.

**Still open from last time:**

- The silent exception for an older save that has lost its transcripts, with both officers succeeded since.
- A same-build replay has every model aboard from tick 0, so some games part, and say so.
- Plants 22, 26, 27, 32 and 33 of last time were uncaught, and did no harm that I found. I did not run them again.

**Tests on the stage, slow ones included:** `test_replies_placed.py`, 80 passed.

## Not checked
- The owner's own saved games: not given and not asked for.
- The whole suite, lint, types, Windows, the page, a real door or a real model.
- M4 for a visiting officer aboard another ship, and for a player's seat (`agents/seat.py`).
- Mend A with the handover note, and mend B under the tests.
- The three other commits beyond the lines above.
