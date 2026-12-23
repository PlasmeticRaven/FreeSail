**FAIL**, on one MUST: when the launch is manned a second time and that second trip is missing in the replay, a load by the acts drops the model's replies and journal of that trip from the next save, and does not say so. The commit before (ccf102e9) kept them, so this is new. The mend is a few lines, tried. **My must of verdict 12 is met.** Beside the must: three shoulds, no may. **The mend planned for the guard's reader's must lets a wrong ship through as worded; a tried one that does not is below.** The player gone down into a missing launch is **rightly carried**, not a must against this commit.

Read: d24a1b6f2 on `claude/pkg-138`, compared with ccf102e9. Python 3.11, four cores, scratch copies; the tests' own stand-ins for models, no real one. OBSERVED = I ran it and saw it. INFERRED = I read it and reasoned. "By its acts" is how a save is loaded after an update; "by transcripts" is how this build loads its own.

## MUST

### M1. The launch's second trip is lost without a word. OBSERVED
`freesail/core/left_out.py:149-153`, `passed_over`, reached from `freesail/core/acts.py:671`.

The launch is manned with a model as her officer, hoisted in, and later manned again with a model in her. In the replay the first trip happens and the second does not. I then loaded the save by its acts:

| | ccf102e9 | d24a1b6f2 |
|---|---|---|
| the loader says she was not there, and her station is left empty | yes | **no** |
| she is kept under `left_out` in the next save | yes | **no** |
| the second trip's replies and journal are in the next save | yes | **no; only the bare acts are** |

By transcripts both commits are right. With nothing missing, both trips load whole.

The cause: once the replay has had the launch and let her go, every later act aboard her is passed over silently. That is right for the last words of a station still held when she went. It is wrong for a new crew in her.

**Mend, tried.** A seating aboard a ship means a new manning, so it takes her off the list of ships let go. In `acts.give`, before `passed_over` is asked:

    if "seated" in entry:
        seated_anew(world_of(world), str(entry.get("ship") or ""))

    def seated_anew(world, ship):          # in left_out.py
        let_go = world.__dict__.get(LET_GO)
        if let_go:
            let_go.discard(ship)

With it she is said, her station is said, and her record is kept, by both roads. `test_ship_not_there` with the slow ones: 36 passed (all three mends of this verdict in). It wants a test of its own: two trips, the second missing, by the acts.

## My must of verdict 12: MET. OBSERVED

I ran my own scene again. The player follows the X, gives an order, and saves; the replay has no X. Both roads load, and the player follows the Amazon. The order is not carried out aboard her. The loader says so, with "1 order among it" and "You were following her, and are following the Amazon now". Saved again, the entries are kept and it loads the same.

## SHOULD

### S1. The player's own ship can be taken for a missing one. OBSERVED, on a save I altered
`left_out.py:74-79`, `_is_her`. The name is asked of our own ship too. I changed her name in the save's "following" line from "Amazon" to "HMS Amazon". Every later order to her was then left out, and the player was told "the HMS Amazon was not there in the replay".

I found no way for this to happen within one build: a ship's name does not change in play. It would take a ship's name changed in the data between two builds, and I saw none in the short history I have. So it is a should. **On the day such a name is changed it would be a must**, because the whole game after that line would be lost. Another ship renamed between builds would be left out in the same way (INFERRED).

Least mend, tried: in `_is_her`, first

    if hull is getattr(world, "first_hull", None):
        return True

### S2. Loading to an earlier moment, the player is told of what had not happened yet. OBSERVED
`freesail/core/replay.py:1941-1956`, `_not_there_words`. The player follows the X at tick 121, the Amazon at 181 and the X again at 241, with one order to the X each time.

| load to tick | said now | true |
|---|---|---|
| 100 | 1 order; "You were following her" | no order; never followed her |
| 150 | 2 orders; following her | 1 order; following her |
| 200 | 2 orders; following her | 1 order; following the Amazon |
| the end | 2 orders; following her | the same |

Only the words are wrong; the game handed over is right. Least mend, tried: hand `until` to `_not_there_words`, and give `inputs_aboard` only the inputs up to it. All four rows are then true.

### S3. For the player in a missing launch the sentence is not true. OBSERVED
The player is in the launch, and the launch is missing. "Take in the jib" is carried out aboard the frigate; "steer north-west" and "give way" are refused there. The loader says "what was done aboard her from then is left out". That holds for the model's part and not for the player's orders. Until the carried fault is mended, add for a boat of our own: "orders you gave from her may have been given to the Amazon".

## Is the player in the missing launch a must against this commit? No: rightly carried

It is older than this commit, which neither made it nor made it worse. The save loads, the loader says the game parted, and no player's or model's record is lost. The save has no line saying the player went with the launch, so an old save cannot be mended for certain. New saves could write that line. Carry it with S3's sentence.

## MAY

None. The silence that M1 abuses is right in the case it was made for, a station still held when its ship goes, and the builder has a test of that. OBSERVED: there ccf102e9 falsely said "a ship of the save was not there", and this commit does not.

## The lead's three questions

1. **A false alarm on a save of this build with nothing missing?** None found. OBSERVED: my reference game gives the same save file, byte for byte, as before. With both trips of the launch in the replay, nothing is left out or said. Nor is anything in the game where nobody leaves, or where our own ship is followed by her right name.
2. **Orders left out that were not hers, or miscounted?** Not on a whole load: two to the X were counted as two, and our own "set the spanker" between them was carried out. On a load to an earlier tick the count is wrong (S2). With our own ship under another name, her orders are left out (S1).
3. **Is the sentence true in every case?** No: S2, S3, and the silence of M1. In my other scenes it was true: the X or the launch missing; the player aboard, in the launch, or following a third ship; one or two stations.

**My three mays of verdict 12.** An answer given after the launch is in is kept, and the model is not asked again (OBSERVED). "The watcher's" is mended (OBSERVED). A ship whose number is another's in the replay: I read it and ran the builder's test, but made no scene of my own.

**The guard's must, for the journals only.** The note written after the ship is gone stands in the right person's journal in play and by checkpoint, and the model is not seated again (OBSERVED). By the other two roads my scene cannot judge the journals, because it lets the ship go by a patch the replay does not share. This commit and ccf102e9 lost the same entries there, so I saw nothing worse.

## The mend planned for the guard's reader's must

**"Her name is not asked past that place" does let a wrong ship through.** OBSERVED, on that mend built in a scratch copy.

Three brigs are made: X, Y and Z. The first load has no X, so Y has X's number. The game is played on with a model aboard Y, and saved. At the next replay Y is missing too, so Z has that number. By both roads **Y's model and journal are then put aboard Z, and nothing is said of it**. For the journals that mixes two ships' records, and I would call it a must on the mending commit. The other case comes right: with Y there, her station and notes are hers.

**A mend that passes both, tried.** Past that place, ask the name still, but ask this game's own name of that number. It stands in the save's `hulls` and `hull_logs`; X's name stands in `left_out`. In `passed_over`, where `_is_her` is asked:

    if ship in left:                       # past what was left out
        own = names_of({"hulls": data["hulls"], "hull_logs": data["hull_logs"]}).get(ship)
        # hers if there is no such name, or it is the hull's; else she is not there

(The names are gathered once, in `begin`.) With Y there all is right by both roads. With Y missing, nothing is put aboard Z, and both X and Y are kept under `left_out`. One thing remains: the loader's sentence then says "the X was not there" where it means the Y. The sentence should take the same name.

## Carried fault 249 (b): the third road, her stations' record kept as the ship goes

**It is the right road for saves made from then on, and I would build it before the acts' road with things carried over.** It gives up nothing that the other would have kept, for a save loaded by the build that made it. It keeps more: the turns, the open book and an unanswered question come back of themselves, and so does the check that a model's own words still lead to its deeds. I tried it on a case not in the builder's list, the launch manned twice, with the first trip's record put into the save by hand. The logs, journals and turns came back as in play (82 and 6 turns), and the count of acts was whole, 58 of 58; without that record it was 48 (OBSERVED). The entries were not all identical: the first that differed was a seating, and I did not trace why. **There are two things it does not reach.** First, saves already made: they lack the record and stay parted, though the acts' road brings such a save back as played, less turns and books. Second, any save taken up after an update: it goes by the acts in any case, and there the turns still come back as none (OBSERVED: 0 for 82) and the book shut. So the third road does not replace the carrying over of turns, book and unanswered question on the acts' road; that is still owed, separately. **What to show before it is built**, beside the four things you have asked for: (1) *Two records under one number.* The launch manned twice gives two. In my trial the loader falsely said the game had parted, because it held the first trip's notes against the second trip's launch. The kept record must be marked as a ship that is gone, and the loader's comparison must not read it as the launch now on the sea. (2) Our own officer gone down into her and left for good there, and then another seated at the same station at home: two records for one station, neither taking the other's place. (3) A journal that belongs to a person, handed on after she is gone: in one place only, not in the kept record and with the person too. (4) A load to a tick before she went, during, and after. (5) Saved and loaded three times over, with the kept record in each save. **What in the journals could still part with her record kept** (INFERRED, but for the first): the false parting above; a note written after she is gone, which is in no record taken as she goes, so the record must stay open to a station still held; and a visitor's notes, filed under his plain station in one place and under both ships' names in another. **What the owner gives up**, in plain words: a larger save, by the words of every model that served in a boat or ship now gone, and nothing in the checks. That is no catch given up, so it needs no choice from the owner unless the size proves great. Whether games already saved should come back by the acts, with that check lost for them, or stay parted and say so, does give up a catch, and is the owner's choice.

## What ran

- Ten test files on d24a1b6f2, slow ones included: **393 passed, 1 expected failure, none failed**. They are ship_not_there, clock_fault, stopped_saves, replies_placed, consent_promises, checkpoint_rulings, checkpoint, agents, boat_hull and between_hulls.
- `test_ship_not_there` with my three mends in: 36 passed. The other nine files were not run with them.
- My own scenes: a followed ship missing; loads to a tick; two trips; our own ship renamed; the player in the launch; a ship gone with a model aboard; two losses one after the other; a loss saved and loaded five times; three brigs with two lost in turn; the third road with the launch manned twice. The scenes of a moved visitor and of a bar kept after a stop came out as on 1aac5c5b.

## Not checked

- The whole suite, the stage `claude/trial-4`, and the builder's other twenty test files.
- The builder's own trials of the third road, which are pushed nowhere: I judge them by their description. My one trial put the record in by hand.
- An observer's `driver.look_at` line by a scene of my own (the builder's test of it passed); a binding or a seat given while following a missing ship (read, not run).
- The seating rule itself, which is the guard's reader's.
- Any real model, and any saved game of the owner's.
