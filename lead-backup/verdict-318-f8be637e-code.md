# Carried fault 318, commit f8be637e9: the code and the saves

**Verdict: NOT YET. One must (narrow, in a save), two shoulds, six mays.** The owner's fault itself is
mended: the San Josef's captain, seated again at the harbour's desk, is alive. The must is on one road
home, from the shore, which does not go through `put_aboard`.

Read and run at 14458a22 (Linux, Python 3.11), beside the stage just before the mend (5a09e5a6).

## MUST

**M1. Home from the shore, his station is moved at the seating, and the game loaded by its acts does not
make that move.** `freesail/agents/harness.py` `_reseat_now` (the call of `station_home_again`);
`freesail/world/orders.py` about 2600 (`person:` from the shore sets `person.hull` itself);
`freesail/world/dealings.py` 3681-3684 (`_aboard_again`, his own ship's boat, sets `person.aboard` itself).

Run, every step a recorded order: two frigates at anchor in Carrick Road; the Lynx's officer of the watch
seated through the desk; sent aboard the player's ship in the Lynx's boat; `go ashore`; stood down on the
quay; `person: Mr Newton comes aboard the Lynx`; seated again through the desk. In play all is well: "aboard
the Lynx, on the quarterdeck". The same save then:

| road | both logs | whose seat |
|---|---|---|
| checkpoint | the same | held, in the Lynx |
| transcripts | the same | held, in the Lynx |
| **acts** | **both differ** | **let go, in the player's ship; the Lynx has none** |

The player's ship's log lacks "station is unbound: Mr Newton is in the Lynx again", and the Lynx's lacks
"Mr Newton, you have the deck". So it is not the log's words alone: an order of play is not given again.

- *Why:* by the acts' road a station is driven, and `_reseat_now` is not run (read).
- *When a player meets it:* `replay.road_of` takes the acts' road for a save of any other build, so it is met
  after an update, where the checkpoint cannot be used.
- *Before the mend* the seat was dead on this road, but all the roads of a load agreed (run on 5a09e5a6).
- *A mend, for the builder to judge:* let both shore roads go by `put_aboard`, or call the same homecoming.
  That covers the known roads. The move at the seating should also be made by the acts' road, or it waits for
  the next road home that somebody writes.
- *The two roads:* the director's was run from end to end. The boat's (`_aboard_again`) is by reading.

## SHOULD

**S1. Carried on to a third ship, the let-go man has the same dead seat.** `movement.put_aboard`: the new
branch asks only for his home. Run (moved by hand with `put_aboard`): let go in the frigate, then carried to
a third ship; seated there, his station is still the visitor's in the frigate, "no people are kept". It comes
right when he comes home. Older than this commit, but the same fault.

**S2. No test holds the move made at the reseating by either road of a load.** The sixth case truly compares
both logs and the seat by both roads, but its man comes home through `put_aboard`. The case for an older save
does not load anything afterwards. That is how M1 passed.

## MAY

1. **An older game replayed now has one log line in another place.** The unbinding line stands where he comes
   home (10:18 in my probe) and no more at the seating (10:19). A save of the build before, loaded by replay,
   parts from its play there; the seats are the same, and by the checkpoint all is the same (run). The commit
   does not say so.
2. **"Held by another" leaves a harmless leftover.** `movement.station_home_again`, the last test. Run, made by
   hand: nobody has a dead seat and nobody has two stations; the desk gives the station's own seat, which is
   alive. The visitor's station stays in the host's list for good. Through the desk I could not reach that state.
3. **That test is held by nothing:** with it taken out all six new cases pass (run).
4. **A player's own seat** (tried, officer of the watch): let go abroad, home, seated anew: alive at home. The
   visitor's voice stays bound among the host's stations.
5. **A dead seat still held in a save is not healed by loading.** Let go and seated again, it is (run). Worth
   telling the owner in one line: stand the captain down, then seat again.
6. **Older, seen in passing:** a visiting captain's `go ashore` is refused with "You have the deck as the
   captain, of the lynx, aboard the amazon; hand it over before you go ashore", though a visitor has no deck
   to hand over (`movement.py` 853-862; run). He was seated as captain in his own ship.

## What was pressed, and what came

- **Let go abroad** by its own word (stood down), and by the client gone; **home** by the host's boat and by
  the director's `person:`: seated through the desk he is alive each time, and both roads of a load agree. On
  the build before, dead. Let go by the token: abroad only; his homecoming in his own ship's boat was refused
  in my scene, so that pair was not tried.
- **Seated while he is still ashore:** a visitor's station, alive, "ashore at Falmouth, on the quay". Right.
- **Another man bound to the captain's station at home meanwhile:** he comes home and is alive.
- **Saves:** a game of this build after such a seating (home by `put_aboard`): checkpoint and both roads the
  same. A save of the build before with the station left abroad: seated right.
- **An older build reading this build's save** (run, 5a09e5a6): by the checkpoint it is whole and the seat alive.
  By replay the old build plays its own fault again, as it must.
- **The owner's save** (read only, through the game's loader): it has no checkpoint beside it. Its replay here
  parts from the play very early, the save being another build's and from another system, and it does not come
  to the dead state. So I replayed it to tick 4,200, set by hand the state its own rows show (her captain let go
  aboard the Bellerophon, then home with the mend off), and seated a stand-in **through the harbour's desk
  (`Desk.station`); no real agent program**. Without the mend: "no people are kept". With it: at captain, in the
  San Josef, on the quarterdeck, the deck taken, the Bellerophon's voice unbound, a turn opened, no fault. The
  desk refuses the ship's name there, she being the player's own; asked without a ship it works.

## Tests

- `tests/test_between_hulls.py` with the slow ones: 19 passed.
- `test_door_follows`, `test_visitor_name`, `test_consort_leaving_saved`, `test_visitor_ashore`,
  `test_boat_names`: 54 passed (15 min).
- **Plants, on the six new cases:** the whole mend out: 4 fail, by the fault's own reason (the station is not in
  his ship); the other 2 hold what was so before (abroad; in the boat). Not at `put_aboard`: 3 fail. Not at the
  reseating: 1. The voice not unbound: 2. Whether he is home not asked: 2. Held by another not asked: 0 (may 3).
  Output: `verdict-318-f8be637e-code-plants.txt`, beside this file.

Runs begun again: the owner's-save probe (cut by its own time limit), and the worktrees (no disk room). The
first run of `test_between_hulls` was made in the stage itself while there was no room; no tracked file changed.
The plants were running at about 22:23, when memory ran short: every case is counted and no worker was lost, so
I let them stand.

## Not checked

The whole suite; Windows; a browser; the harbour's page and its door over the network; the owner's game from a
checkpoint; the token's road home; the waterman, the gangway and "picked up" (by reading they go through
`put_aboard`, but a waterman's boat for a man of that ship goes by `_aboard_again`); a host lost at sea.

---

# The second commit, efd4f2fb6: READ AS A DELTA

**Verdict: NOT YET. The must stands as it was, and is wider than I first said: on the same two roads a station
that is still HELD is dead at once, in play. The third ship (S1) is closed. One new should.**

Run on the stage's head 128511a5 (`b`), and on 14458a22 with this commit laid on it (`mix`). My shore scene
needs the second: on 128511a5 a visitor's `go ashore` is accepted but he never lands within the hour and a half
I gave it (fault 303's commits are not there).

## 1. The must

**As it was.** The same recorded orders on `mix`: play, checkpoint and transcripts well; by the acts both logs
differ, his seat is let go in the player's ship, and "Mr Newton, you have the deck" is not given.

- The six lines in `orders.py` (2677-2683) are asked only where he is **aboard** another ship. From the shore
  `person:` runs the lines it ran before.
- The reseating's move is made only in `Harness._reseat_now` (`harness.py` 4335), which the acts' road does not
  run.

**Wider, and I missed it the first time (older than both commits; run on `mix`).** The same scene with the
officer's model **still seated**: he comes home from the shore by the director's `person:`, or in his own
ship's boat, and his seat stays in the ship he visited: "no people are kept: the ship is not in a world". No
stand-down, no save and no other build are needed. In play the boat's road is his own `come aboard` where the
ship he visited has sailed (by reading; I called `fetch_person` on his own ship).

### What has to be built

**a. The director's `person:` from the shore.** `orders._comes_aboard_hull`, the branch "from the shore". Take
out the four lines that set `person.hull`, `where`, `port` and `ashore_at`, and call in their place
`put_aboard(world, person, target, "quarterdeck", by="the director", said=False)`. Keep `whence` and the
`target.record(...)` that follow, so the words "came aboard from Falmouth" stay.
**The same in `_move_person`** (2685-2688: `person.aboard = True`, `where = "quarterdeck"`), which is the
player's own ship's man from the shore: `put_aboard(world, person, <his home hull>, "quarterdeck",
by="the director", said=False)`. That one I read and did not try.

**b. His own ship's boat.** `dealings._aboard_again` (on the 303 line, 3681-3684): take out the branch for a
man of her own, so that everyone goes by the `put_aboard` below it. Its callers (2591 the waterman, 2841, 3109,
3269) are all covered by that. On 128511a5, without 303, the same is `p.aboard = True` at `dealings.py` 3034 and
3245, and the waterman's and the fetching's landing.

**Tried, in my own process only:** with a and b in, the officer let go is home at once, and transcripts, **acts**
and checkpoint all give the play's logs and seats. The officer still held is alive at home by both roads.
(`_move_person` was not in that trial.)

**c. The seating's move as an act,** so that no later road can open this again. In `_reseat_now`, with the ship
and the station's name as they were before the move:

    with acts.aside(was):
        moved = station_with_its_person(self)
    if moved:
        acts.record(was, name, "with_its_person", True)

and in `acts.APPLIERS`, `"with_its_person"`: the harness `world.agents.get(station)`, given to
`station_with_its_person`. **Tried alone, without a and b:** the let-go scene is the same by both roads. It does
nothing for a held seat, so a and b are the mend and c the guard. An older build that reads such an act passes
over it (by reading: `acts.give` falls through).

**Tests that would hold it:** the shore scene let go, by both roads; the same held, asking `where am i` at home.

## 2. S2, the reseating's move by a road of a load

**Still held by no test.** In the new test by both roads the man is moved each time by `person: ... comes
aboard` from one ship to another, which goes by `put_aboard`. With the move at the reseating taken out, 1 of the
10 cases for a let-go station fails: the older save's, as before, and it loads nothing afterwards (run).

## 3. S1, the third ship

**Closed as I would close it.** Run by recorded orders and the desk's door, the captain of the X, let go in the
Amazon:

- fetched to the Third, his station is listed there and nowhere else, and seated there it is alive; home again,
  it is his own;
- the old voice is unbound once in the Amazon ("Mr Bradley is in the Third") and once in the Third, each in
  that ship's own log; no visitor's voice is left bound in any ship;
- all three logs and lists are the same by both roads.

## 4. What the delta changes for the worse

**S3 (should). A station let go AT HOME now leaves his ship with him, so it cannot be manned there.**
`movement.put_aboard`, the new `else`: it no longer asks whether the station was a visitor's. `home_harness`
then gives the desk the one that is away. Run on both commits:

- *An officer stood down in the Amazon goes as prize master into the X.* First commit: a model seated at
  the Amazon's "officer of the watch" sits in the Amazon; "Mr Pearce, you have the deck" is taken and he sets
  the royals (`where am i` was dead: "no people are kept"). Now: the model is put in the X, as a passenger, and
  the Amazon answers "There is no officer of the watch at the station; a model's door seats one first". The door
  just has. The passenger's man is meanwhile the X's captain.
- *Another man bound to the watch at home meanwhile:* the desk still puts the model with the first man, abroad.

It is the rule a held station has had, so it may be what is wanted for a man on a visit. It is not for a man who
has left the post to another, or has a command. A narrow mend: let a station let go at home go with him only
where he is still the holder of it there (`stations.holder(name) is person`). In the prize case nobody was the
holder at home. The builder's own test of the captain gone visiting would still pass, I think (not tried).

**MAY.** Where a master is made hers before he goes aboard her (`prizes._put_master`), his let-go station is
listed as "officer of the watch, of the x, aboard the x": a visitor in his own ship. Words only.

**Nothing of the first commit is lost otherwise:** `tests/test_between_hulls.py` with the slow ones on 128511a5:
24 passed.

## Not checked on this delta

The neighbouring files (not run again); an older build's save on this commit; the owner's save again; a captive
whose station was let go before he was taken (by reading it goes with him to the captor as a visitor's); the
waterman; the player's own seat from the shore (by reading it goes by the same `put_aboard`, so a and b mend it
too); Windows and the whole suite.
