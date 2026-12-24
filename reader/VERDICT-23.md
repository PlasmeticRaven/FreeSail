**PASS WITH FINDINGS.** No must against f8be637e9. One should, four mays, all of them older than the commit. Played whole through the harbour's own door, the seat is alive every time its man is home, and every save I made of it loads the same by both roads.

**One dead seat is left, one step further on: SHOULD S1.** A station let go in one ship, whose man is then sent on to a *third*, is still a dead seat if it is taken again there. It was so before. It is wrong in play, so if you hold that the commit is to end fault 318 whole, count it a must. A mend of nine lines is tried.

Read: f8be637e9 against its parent 3fbe49be. Python 3.11, four cores, scratch copies. **No command-line agent program was started, and no real model.** The door is the served game's own address for a seat (`POST /api/agents/<station>`), through the test client, with the consent question, a yes and the drill walked each time a model was new. TRIED = I ran it and saw it. READ = I read it and reasoned.

My scene: the frigate Amazon (ours) and a brig, the X.

## MUST

None.

## SHOULD

**S1. Let go in one ship, sent on to a third, taken again there: a seat with nobody at it. TRIED**, on the commit and on its parent alike. `freesail/world/movement.py`, `put_aboard`.
- The X's captain stands down aboard the Amazon. By the owner's hand he is put aboard the Y. The let-go station stays behind in the Amazon, and the page goes on listing it there.
- A model takes the X's captain's station at the door. It is told it is seated, in the Amazon. `where am i`: "no people are kept". `come aboard`: "Nobody is named at the ... station". These are the owner's words of fault 318.
- When he is brought home to the X the seat comes alive, and all is right from there.

*Mend, tried:* in `put_aboard`, where he goes to a ship not his own, carry his let-go station on too. It is what the commit does for home, with `visiting_station` for the new host, and the old voice unbound. The seat taken again is then a good visitor's in the Y, `come aboard` is obeyed, he is home and whole, and both roads load the same. I ran my own scene with it, not the tests.

## MAY

**Y1. His own station held by another: the old voice stays, and can be seated dead.** TRIED, but I could only make the case by the program's own hand: the order "comes aboard the X as captain" for another man was refused.
- Nothing is moved, as the builder says. The other keeps the X's captain's station, and it is good. The let-go voice stays in the Amazon's list, though its man is home.
- A model that asks for that voice by its name at the door is given it, and it is a dead seat. While it is held, the X's captain's station is refused to everybody (409, "held already"), even after the other has left.

**Y2. The player's own seat, let go abroad. TRIED.** Taken again at home he has a new seat, a good one, and his order is carried out. But the X keeps his old voice in her list of stations, bound, and his old seat let go. Nothing I saw goes wrong by it.

**Y3. By the owner's hand, a man of our own ship cannot be fetched home. TRIED.** "person: Mr Pearce comes aboard the Amazon", he being in the X, is refused: "Mr Pearce is aboard already (on the quarterdeck)". He is not aboard her. The X's boat brings him. For a man of the X the same order works.

**Y4. The table between the shore and the ship. READ.** `put_aboard` is not the road of a man who comes off from the shore (`world/orders.py:2600` sets his ship itself, and so does the port's boat). His let-go station then stays listed in the old host until it is taken again. The second half of the mend puts it right at that moment.

## What you asked

**1. The whole story by the door: right. TRIED.** Each time: seated, sent across, let go, home, and another model seated.

| who | let go by | home by |
|---|---|---|
| the X's captain | his own stand-down | a boat; the owner's hand |
| the X's captain | his client gone (the door's release) | a boat; the owner's hand |
| our officer of the watch; our second officer | his own stand-down; his client gone | the X's boat |

In each the new model is at its man's own station, in his own ship, and not a visitor. `where am i` gives his ship and place. The first order is taken as his: the officers', given the deck, takes in the jib; the captain's "heave to" is answered by the state of his own ship ("She is hove to already"). The log of his ship reads as hers. The desk has one release at the door, so "by the desk" and "by his client" are the same call.

**2. Taken again while he is abroad, then home: right. TRIED**, by a boat and by hand. Abroad the seat is a good visitor's: "aboard the Amazon ... a visitor, of the X". At home it is the X's captain. One man, one station, at each step. The exception is S1.

**3. Held by another meanwhile:** Y1.

**4. What the page and the lists show. TRIED** at every step above.
- Let go abroad: once, in the host, where its man is.
- Home: once, in his own ship, still let go. The host's list no longer has the voice.
- Taken again: once, in his own ship.
- Never twice, and never missing. It is listed in a ship its man is not in only in S1, Y1 and Y4, and in an older save until the station is taken again.

**5. The player's own seat:** Y2.

**6. Saves. TRIED** at each step: let go abroad, home, and taken again. By transcripts, by the acts and by the checkpoint, every ship's log, every seat and every list of stations is the same.

*An older save, mended at the seating:* I played it on the parent to the owner's state, and took it up here by its checkpoint. The seat is right. Saved again and loaded by its checkpoint, all is the same. **Without its checkpoint** it replays with the seats right and the X's log the same, but the Amazon's log parts in one line: "the ... station is unbound: Mr Bradley is in the X again" stands at 10:33, when he came home, and not at 10:35, when the seat was taken. The loader says that it parted, and where. That is fair: the game was played in part under another build.

**7. What the builder has not said.**
- After he is home, the *first* model's late word still finds its station. It stood down abroad, and then sent `opt_out` for good: it is barred, and held to by both roads. But its leaving is now said to be from "the captain of X's station", and no longer from the visitor's. TRIED.
- The let-go station is given his own ship's journal and log to read from the hour he is home, and not from the seating. READ.

## What ran

- `pytest --slow -n 3`: between_hulls, agent_api, boat_hull, captive: **95 passed, none failed**.
- The new tests on the parent: four of the six cases fail, as they should. The two that pass are those where he is still abroad, or in the boat; they hold what was right before.
- My own scenes, as told.

## Not checked

- The harbour's page itself in a browser: I read the list that feeds it.
- Your stage, fault 303's commits and package 138 together with this.
- A man killed, taken prisoner, or whose ship is lost, while his station is let go abroad.
- A seating by a director's order for such a station.
- An older build reading a save made here.
- The rest of the suite, both tiers, Windows.
- Any real model, and any saved game of the owner's.
