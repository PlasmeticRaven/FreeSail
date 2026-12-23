# Package 138, f4bb1255: the guard's reader

**FAIL, on one must: the one the other reader has reported.** I met it by myself before word of it came, and it is not repeated here at length. I have no second must. The clock's guard, the bars and the refusals hold.

Read and run on the stage of 168c6028 with the trunk (Python 3.11, Linux). OBSERVED is run by me; BY READING is not.

## MUST

**M5. A load to an earlier tick empties a right seat (OBSERVED; `left_out._not_to_be_held`).** The X, her watch held; she goes after tick 260; another build's save, whose first log parts early; loaded by the acts to tick 200, when she is on the sea and is herself. The seat is emptied.

What I can add to the other reader's account:

- The parting need not be of the game. I only made the first log's digests differ, as another build's wording would.
- It is so though the save has her in `ships_gone`, by her name and with a later tick. The player is told it is "a station of a ship the save has no name for", which is untrue there.
- Her station's journal is in no block and not in `left_out`. Its note is still in the stations' acts of the next save, so it is hidden and not destroyed.
- The game handed over is not the one its next save gives. All her acts are now passed over, and the next load says that the X's log parted.
- 7535afa2 kept this seat. It is new with this commit.
- With the log agreeing as far as it can be checked, the seat is kept. A true replay that agrees is not harmed, by either road.

**A mend I tried in a copy of my own:** in the walk, pass over a hull whose number and name are in `ships_gone` with `gone` later than `until`. The seat, the journal and the next load are then right for a save that has the record, and what I ran with it passed (20: the 10 cases of this commit that bear on it, 2 older ones and my 8 probes). Without "later than `until`" it is wrong: two tests of the commit fail, since at the end she is to be let go.
**It does not cure a save made before the record.** There nothing tells the X from another. If such a seat must be emptied, its journal should be put in the `left_out` block, where the next save has it.

## SHOULD

**S7. The record of a lost ship does not outlive this build's own replay (OBSERVED).** A save with `ships_gone`, replayed by the transcripts (this build's save with no checkpoint beside it), gives a game with none, and its next save has none. The same for the launch after a true hoisting in, and for a first trip when the second is under way.

- **It does no harm today.** The same load drops the acts of her stations (17 in one scene, 13 in another), so there is nothing left to put aboard another ship. I tried that save again by the acts, with the X taken out: nobody at a wrong watch. The leavings are kept.
- That the acts and the journal go is older: it is carried fault 249 (b), as I understand it.
- **Why it matters:** her stations' part is to be kept in this record for 249 (b). Unless a load carries the record over from the save, that part will be lost at the first such replay. By the acts the record is made again, rightly.

## MAY

- **The words for a ship that outlived the play (OBSERVED).** At the end of a load, where the X is there under her own name and the save has it in `ships_gone`, the seat is rightly emptied, but the words still say "a ship the save has no name for".
- **A seat rightly emptied for want of a name (OBSERVED).** What the model did is in the other ship's log in the game handed over, but not after the next load: that load passes over the acts and says once that the Y's log parted. From then on the loads agree. The report says it stays in her log.

## What was asked

**(a) The guard and the record: holds (OBSERVED).**

- The launch's going, broken in its own second: the record is taken back, once, with the leavings. The save after is the same, byte for byte but for the sail salt drawn anew for each game, as that of a game stopped at the second before.
- Loaded and run past it, she goes at the same tick and is written once. By the acts the save is again the same; by the transcripts it differs only in where a station's start is counted from.
- Broken a second time in the same second: taken back again. Broken three seconds after she went: the record is kept, with both leavings.
- Two trips, the second broken: the first trip's record and its two leavings stay, the second's are taken back. Past it there are two records and four leavings. All who left for good are barred throughout, in play and by both roads.

**(b) The seat left empty.**

- In a true replay: see M5.
- A final "no" at the consent question, a leaving for good and a leaving by its own word, all of the X, both ships gone and no name in the save: after the seat is let go, and through four more loads and a checkpoint, the first two are refused and the third is asked again. **Carried fault 281 is still met**, by the rule of seating that the doors use. I did not go through the door itself again; its own tests ran.
- The model that held the seat is under no bar, and the station can be taken anew and is right after a load.
- Nothing is said to a model (BY READING: `_release` with no leaving sends nothing, and by this road no model is attached). The consent conversation is not in the commit.

**(c) S6: met (OBSERVED).** The changed test loads four times and holds the "no" each time. It catches what the old one caught: with the kept answer let go, it fails.

**(d) Older and newer (OBSERVED, with fe45c604, each way, by checkpoint and by replay).** Nothing refused and nothing misread. The older build ignores the record, does not write it, and by the acts still puts the officer aboard the Y, as before. This build with the older's save leaves that seat empty and says so.

**(e) A game with no ship gone (OBSERVED).** The same play saved by both builds, a brig with a station aboard: only the build's stamp and the sail salt differ. A ship done with that nothing was done aboard of is not written.

## What I ran

- `test_ship_not_there`, `test_conftest_lists`, `test_clock_fault`, slow in: 153 passed.
- Probes of my own for each point above. Three were wrong at first and were mended and run again. One long probe, of three trips, was stopped unfinished; the two-trip one stands in its place.
- Four plants, each failing the test that should hold it: the record not taken back (1), the answer not kept (1), no seat let go (2), nothing written down (3).

In most scenes the ship is done with by hand, not lost by the game's own rules; the launch's hoisting in is the game's own.

**Not checked:** the other reader's parts (two ships of one name, the orders from the launch); a save of the owner's or any truly old one; Windows; a browser; the whole suite.

I changed nothing on the stage, started no agent program and opened no save of the owner's.
