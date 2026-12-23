**FAIL**, on one MUST. It came in with the emptied seat (f4bb1255), and I missed it in my fifteenth reading. The seat is emptied, but the journal is not taken from the person who sat there. **The next model seated at that watch is given the gone model's notes as its own station's journal**, aboard another ship, and the next save keeps them there. A mend of two lines is tried. **My must of verdict 15 is met, at its edges too**, and S1 and S3 are met. Beside the must: one should, two mays.

Read: 23bb30a6 against 168c6028; run on the stage, 6edbb283, which is what would merge. Python 3.11, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "By its acts" is how a save is loaded after an update; "by transcripts" is how this build loads its own.

## MUST

### M1. The journal of an emptied seat is handed to the next model there. OBSERVED
`freesail/core/left_out.py`, `_not_to_be_held`. It takes the journal out of the ship's `agent_journals`, but the same journal also stands in the game's `person_journals`, under the name of the person at that watch.

A model holds the X's watch and writes three notes. The X and the Y are both gone by the time of an older save. The replay makes no X, so the Y has her number, and the seat aboard her is emptied as meant. Then I seated a new model at the Y's watch and ran on a minute:

| | what I saw |
|---|---|
| what the new model is told as it is seated | "The station's journal: 3 entries, the latest at Forenoon watch (10:03)" |
| what its journal holds | the X's three notes, then its own |
| the next save, the Y's part | the X's three notes and the new model's, in one journal |
| that save loaded by its checkpoint | the same |
| that save loaded by its acts | the new model's notes only: the journal it was shown is gone |

So one model's notes stand in another's journal, aboard a ship they were not written in, and nobody is told. It is the same on 168c6028. It takes an older save with both ships gone, a replay that no longer makes the first, and somebody seated at that watch afterwards.

**Mend, tried,** where the station is let go:

    for who in [k for k, j in (world.person_journals or {}).items() if j is h.journal]:
        del world.person_journals[who]  # nor is it handed to who takes that watch next

The new model then begins with an empty journal, and its own notes go through save, checkpoint and acts alike. The gone model's notes are safe in `left_out`.

## SHOULD

### S1. A model that had already left is still put aboard the wrong ship. OBSERVED
The same older save, but the X's model left the game for good before she went, and nobody took its place. A station already let go is skipped by `_not_to_be_held`. So its journal is aboard the Y, the next save keeps it as the Y's, its leaving is said to be "the officer of the watch of Y", and nothing is said to the player. The leaving itself is held to. It is older than this commit, and with her name in the save it comes right. By reading, the next model at that watch would be handed this journal too.

Mend, tried with M1's: do not skip a released station; only do not release it twice. The journal then goes to `left_out`, the leaving is said to be the X's, and the player is told. With both mends in, `test_ship_not_there`, slow ones in: 73 passed. I would take it in the same commit.

## MAY

**Y1. The namesake at an earlier tick.** See question 2.

**Y2. The report.** The sentence that begins "In a day of each of the nine shipped scenarios with traffic" now stands at the end of the "Not mended" item. It belongs to the one on two ships of one name.

## What you asked

**1. My must of verdict 15: MET.** OBSERVED. My own scene at 150, 200 and 260: the model is held and its journal is in the next save. At the edges, she going at tick 300:

| loaded to | log parted, the replay keeps her | log parted, the replay loses her too |
|---|---|---|
| 299 | held, journal kept | held, journal kept |
| 300 | let go, journal in `left_out` | she is gone, as in play |
| 301 and the end | let go, journal in `left_out` | she is gone, as in play |

That is right: at the end of tick 300 she was gone in play. With an unparted log nothing is wrongly emptied at any of them. The other side is unbroken: a ship missing from the replay is passed over and said by name, in all my earlier scenes.

**2. The namesake: rightly left, no must.** OBSERVED: two brigs named X, the first with the model and missing in the replay, loaded to 150.
- *What the player sees:* that the game parted, and "The save keeps a log of the X ... its replay never crewed her". Nothing of the officer. On a load to the end the seat is emptied, and that is said.
- *What the model sees:* it is on watch aboard "the X" with its own journal, but she is another brig, two miles from where its own was. Nothing tells it so.
- *Why it is not a must,* though a must of mine before was of this kind: for this to happen, both ships must be on the sea at one time, since the load is to a tick before the first was gone. By the builder's word the traffic never gives a name that is on the sea. So it takes two ships named alike by hand, in the scenario or by an order, and a replay that lacks the first. I did not test the traffic's rule myself.
- *If you want it said,* the least is one line to the player where the save gives one name to two numbers. It can wait for the third road.

**3. The journal kept in `left_out`.** OBSERVED.
- *What it holds:* the station's part as any save has it (its seat, its settings and its acts), and its journal, note for note as in play. The transcript in it was empty in my scene, since the load was by the acts. Saved and loaded three times by this build, it does not change.
- *Who can read it:* whoever opens the save file. No model can: no tool reads it (by reading), and with M1's mend nobody is given it. Without M1's mend, the next model at that watch is.
- *On 168c6028:* opens, nothing lost; `left_out` is kept as it was.
- *On the trunk's build (dbee7a76):* opens. That build does not know `left_out`, and drops it from its next save. It rebuilds the notes from the acts, so they are not lost, but it puts the model aboard the Y as it always did.
- *What a model was told:* I found nothing made untrue by the keeping. It is told that its journal is saved with the game and that it can read it back while seated; both stand. **M1 does make something untrue:** "The station's journal: 3 entries", said to a model of notes that were never written at that station.

**4. S3's words: MET.** OBSERVED. "The officer of the watch's station of the X is left empty: she was gone by the time of the save." I met it where the replay keeps her too long, where a namesake has her number, and for the Y after an earlier load had left out the X. It was true each time. The longer words come only where the save has no name.

**5. What the message does not say.** Nothing hidden. Four tests take the slow mark. S2 of my verdict 15 (a game played on after an emptied seat parts once at the next load) is not mended: the commit's message is silent on it, and the report says so plainly. I still hold it a should, and older than this commit.

## What ran

- Ten test files on the stage, slow ones in: **430 passed, 1 expected failure, none failed**. They are ship_not_there, clock_fault, stopped_saves, replies_placed, consent_promises, checkpoint_rulings, checkpoint, agents, boat_hull and between_hulls.
- My earlier scenes on the stage: all as before, but for the words and the journal this commit meant to change. The inputs came out line for line. My reference game saves the same file, byte for byte.
- With my mends, `test_ship_not_there` only.

## Not checked

- The whole suite, both tiers, Windows, and the builder's other files.
- The two-record launch and the burnt prize: the builder's trials, not repeated.
- A checkpoint of the new form opened on an older build.
- In my scenes the ship is made to go by hand, not sailed out of the game.
- Any real model, and any saved game of the owner's.
