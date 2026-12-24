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
