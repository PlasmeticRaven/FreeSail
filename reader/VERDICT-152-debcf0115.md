# debcf0115: what an officer held, kept (388, the officer's half)

*Player-reader B, 31 December 2026, 23:41 to 23:54 UTC. Linux, Python 3.11.18. Beside it the trunk at 7404a1c86. Everything behind the tests' own stand-ins; no program and no model of any maker was started.*

## Verdict: ONE MUST, in B. A passes, and the consent's conduct is right on every road tried

## The MUST: in a game opened again, the captain cannot take back what the officer held, and the officer has it all again when seated

The game closed with the officer holding the deck, the general authority and two leaves; opened; nobody at the station yet. This is the ordinary moment after opening a game, standard cases 17 and 18.

**The deck the captain took.** The captain gives the deck to the second officer, and then says `I have the deck`. It is carried out:

> The captain has the deck. The second officer stays at the station, off watch.

The first officer's model is then seated:

> ... the second seating; the game was closed. It has again what it held: the deck; the general authority; tack ship; wear ship.

The captain's own spoken word, obeyed a minute before, is undone by the seating.

**With nobody at all in between,** every way the captain has of saying it is refused, in words that do not hold a minute later:

| The captain | The game | Then, the officer seated |
|---|---|---|
| `I have the deck` | There is no officer of the watch at the station now; the game was closed. | has the deck |
| `you may not tack ship` | The officer of the watch **was not allowed to tack ship**. | may tack ship |
| `you may not work the ship` | The officer of the watch **has not the captain's general authority** to work the ship. | has it |
| `stand down the officer of the watch` | The officer of the watch's station is released already; the game was closed. | has all of it |

Nothing tells the captain that anything is held over, and I found no word that ends it. Six hours of game time later it was the same.

**Why a must:** it is on the ordinary road of the thing changed, the refusals are untrue of what is about to happen, and it is worse than the trunk there, where the officer comes back without the deck and the captain's word stands. **What limits it:** the seating's line says plainly what the officer has, and the captain can take it back then, which I tried and which works.

**The cause, by reading:** `_has_again` asks whether another station has the deck at that moment, and nothing of what the captain has said since; `held_over` is ended only by a seating. The captain's words would have to reach what is held over: the deck taken, a leave or the authority taken back, the station stood down. A refusal could then say what is held and for whom.

## 1. Saved, closed, opened, seated again

| The save | Seated | Trunk | debcf0115 |
|---|---|---|---|
| Closed, then saved | the same model | nothing | the deck, the authority, both leaves |
| Closed, then saved | another model | nothing | nothing |
| Saved while seated | the same model | all of it | all of it |
| Saved while seated | another model | refused, the station being held | refused, the station being held |

The same by the checkpoint and by the replay. The log's two new lines, whole:

> The game was closed with the officer of the watch at the station.

> The officer of the watch takes the station again (made-up-model-for-the-second-door, through the MCP bridge): the second seating; the game was closed. It has again what it held: the deck; the general authority; tack ship; wear ship.

And for another model: "... relieving made-up-model-for-the-second-door: the second seating; the game was closed. The deck went back to the captain then, and what the captain's word allowed lapsed with it: the general authority; tack ship; wear ship."

The journal: "The game was closed." and "Seated again, the second seating; the game was closed." The brief of the model that has it again says "You have the deck, since Morning watch, 8 bells (04:00)", the hour it was first given.

## 2. The line dropped, the game running

- **Back within thirty minutes,** the session ended by itself or killed with its bridge: all of it as it was, the same seating, no line of a leaving. The owner is told once that the station is kept, till what o'clock, and the word that lets it go. Another model is refused, and told how it is let go. On the trunk all is lost.
- **Past thirty:** nothing comes back, and the lines say so ("its line was lost, and nobody came back to it within thirty minutes. The deck went back to the captain when the line was lost ..."). The time was run out by the desk's own function and not by waiting.

## 3. What must not come back

- **While the station is KEPT,** the captain's word is heard and holds: the deck taken, one leave taken back, the authority taken back, the station stood down. Each was so when the model came back. Only B has the must above.
- **A model that left:** `opt_out`, then the game closed and opened: nothing held over, and it is put the consent question afresh. `opt_out` for good: refused, with its reason. Come back with all of it, then `opt_out`: asked afresh, nothing held. A session that ends after its model opted out keeps no station.
- **A no on record since the closing; left for good at another station since:** refused.
- **Its record gone:** the consent brief comes first, in a game opened again and at a kept station, which is let go.

## 4. Saves between the two

- **The trunk's saves on the hash:** a game closed, and one closed and gone on with after a second seating, each by checkpoint and replay: the same log digest as played, nothing given that was not held.
- **The hash's saves on the trunk:** the same four open to the same digests. A closed one is seated again there without the deck, as the trunk does, with the line "it had the game was closed".

## 5. The changed tests, and the plants

**Old beside new.** The kept seat's old test held the very exclusion this mends; a director's seat is still held to it, by both rules. Two others read the new words, and one of them is now the whole reason and not a part of it. In `test_outside_door.py` the line is found by its kind and must begin with the new words, and that no program is named is still asked.

Ten breakages, one at a time, against the new file's thirty tests:

| Breakage | Caught |
|---|---|
| Whose it was not asked | yes, 3 |
| The player's sitting there does not end it | yes, 3 |
| Another officer's deck not looked at | yes, 1 |
| **A director's seat kept** | not by the new file; `test_kept_seat.py` has it |
| The consent not looked at when a kept station is taken up | yes, 1 |
| Held over at every letting go | yes, 1 |
| Not ended by another's seating | yes, 3 |
| The closing not said to be one | yes, 2 |
| Another model given the kept station | yes, 1 |
| Every ending taken for one by itself | yes, 1 |

No test asks what the captain says between the opening and the seating.

**What ran:** `test_session_kept.py` (30) and `test_kept_seat.py` whole, none failed; one case of `test_outside_door.py`'s choosing by name, with its neighbours. That file was not run whole.

## Edges

- By reading: a model asked for its consent afresh in an opened game, and saying yes, would have again what it held; I followed it only to the drill.
- The hour in the brief is of the first giving, though the deck was nobody's while the game was closed.

## Not done

Windows; the harbour's page; a real thirty minutes; a station aboard another ship; the captain's own station; the fast tier whole.

# Added, 1 January 2027: the game closed by both roads

*Played 31 December 2026, 23:57 to 23:59 UTC, at the lead's asking, the hash beside the trunk at 7404a1c86. The harbour's own doors, with the tests' stand-in for the session's program. The verdict on the successor is held for its own hash. `reader/play/probe-388-two-closings.py`.*

The officer has the deck, the general authority and two leaves. Each save below was opened by the checkpoint and by the replay, and the same model seated; the two agreed every time.

| Closed by | The session | The log | In the save | Seated again |
|---|---|---|---|---|
| The harbour's End | live | "The owner stopped the officer of the watch's session; the station is open. The game is saved." | nothing kept | **nothing** |
| The harbour's End | ended by itself, station kept | **no line** | **End writes no save**; the newest is the one made when the session ended, with the officer still at the station | all of it, from that older save |
| The harbour's closing | live | "The game was closed with the officer of the watch at the station." | held over | all of it |
| The harbour's closing | ended by itself, station kept | the same | held over | all of it |
| A real server on this machine, Ctrl-C | live, and kept | the same | held over | all of it |

- **The trunk,** session live: End and the closing do the same as each other, "stood down by the MCP bridge: its session ended", and nothing comes back. So End at debcf0115 is no worse than the trunk; it is the claim that fails there.
- **End with a kept station:** sixty ticks were played on after the session ended. End's answer was only "The game is ended.", and those sixty ticks are in no save. End does say first that they will be lost. The harbour's closing saved them.
- **A player's own save, made with the officer seated:** opens with all of it on every road, on hash and trunk.

**The must is there on the real roads too.** In the save the harbour's closing or Ctrl-C wrote, before anyone is seated, `I have the deck` and `you may not tack ship` are refused and the officer is then seated with both. In the player's own save of the same moment the same two orders are carried out, and the officer is seated without them. Once End keeps what was held, End's saves should be expected to do as the closing's do. The cause is in `harness.py`, which the mend named does not change.
