# EIGHT THINGS A CAPTAIN'S STATION MET IN PLAY: five on the trunk, two in part, one not

Tried at 13945c94 (code as be8fab3c). The hull is `data/ships/cutter.yaml`, the Sherbourne, except where another is named. Every seated model was the project's own stand-in, called in process. Nothing in the tree was changed. Scripts and logs are beside this file.

| # | the thing | verdict | mend |
|---|---|---|---|
| 1 | a finished manoeuvre holds the hands | IN PART (tried) | small |
| 2 | reefing a mainsail not set | ON THE TRUNK (tried); the refusal is plain | a line of words |
| 3 | `say to Mr <name>` refused | ON THE TRUNK (tried) | small to middling |
| 4 | an officer's own movement refused | NOT ON THE TRUNK (tried) | none |
| 5 | a passage book acts at anchor | IN PART (tried): it arms, the leg is refused | small |
| 6 | the stand-in captain spends the purse | ON THE TRUNK (tried) | small in code; wants a ruling |
| 7 | `until` clauses that cannot end | ON THE TRUNK (tried) | small |
| 8 | a clock time for `until` | ON THE TRUNK (tried): a bell is taken, a clock time is not | small |

## Findings

**MUST**
- M1 (item 6). With the captain's station paused, silent or left, the rules' captain bought cargo within one second and spent £378 of £400. Nobody was asked.

**SHOULD**
- S1 (item 7). `a sail spoken` is accepted and can never fire: its kind `hail.exchange` is raised nowhere (`freesail/api/signal_readings.py:250`).
- S2 (item 7). A station without the deck may wait for ever. The end at eight bells is given only with the deck (`Harness.stand_by`, `freesail/agents/harness.py:4504`).
- S3 (item 1). A wear that has come round but lies in irons keeps all hands for its full 900 s, and starves the very order that would cure it.
- S4 (item 3). A named person who holds no station cannot be spoken to by name. The refusal says to ask "the watcher", and does not say that the person cannot be addressed.
- S5 (item 6). The pause line says "the deck is his book's" and leaves out that the rules' captain stands in. The silence and lent-deck lines do say it.

**MAY**
- Y1 (item 8). `2 bells` is read as an hour from now, while `two bells` is the bell itself.
- Y2 (item 5). `shape a course` at anchor is refused under another order's name: "'keep her full and by' must wait till she weighs".
- Y3 (item 5). A book line `set plain sail` sets sail at anchor, and she lies there aback.
- Y4 (item 1). No line says that `belay wearing ship` frees the hands.
- Y5 (item 7). `a landfall` with land in sight, and `the boat's report` with no boat out, are accepted with no word that they cannot come as she is.

## 1. A finished manoeuvre holds the hands: IN PART

**Tried.** 23 wears and tacks, 30 to 55 knots, steady and gusty: 19 in the cutter, 2 in the smack, 1 each in the lugger and the frigate. Every one ended of itself. Most took 2 to 12 minutes. The hands were piped down and the waiting sail work then began.

**The bad case.** The cutter under a three-reefed mainsail alone, ordered wind 40 knots. She was round within 5 minutes, then lay in irons with sternway, the wear still in hand.

    +300  set the jib   -> Not hands enough on deck to set the jib; the hands are wearing ship.
    +305  set the jib   -> 'Set the jib' will follow the same work, which waits for hands.
    +901  Could not wear: she came round and lies 56° off the wind in irons, with a knot and a
          half of sternway. 'Set the jibs' pays her head off and fills her.

The order it names at 901 s is the one it had been starving. Under bare poles in 50 knots it also ran the full 901 s. In a second run `belay wearing ship` freed the hands: the jib was begun one second later, and she then gathered way.

**Is the captain told who holds the hands?** Yes, once for each piece of work, in a notable line. `the work in hand` also lists it.

**Not reproduced:** a wear still in hand after its "Wore ship" line, or an order starved with no line at all. In play she may have looked round while the wear had not ended; that is an inference.

**Cause (read).** `WearScript.tick` ends only when she is steady on the new course with the yards done; otherwise `_at_her_limit` ends it at `wear_timeout_s: 900` (`freesail/evolutions/scripts.py:3664`, `:4001`; `data/evolutions/wear.yaml`).

**Mend: small.** End the wear early once she is round and in irons or making sternway, with the line it already has. Or let head-sail work through while she comes to.

## 2. `reef the mainsail` with it not set: ON THE TRUNK, and plain

    Order not carried out ('reef the mainsail'): The main sail: The mainsail is furled; it must be set to be reefed.

It says what is wanting and does not name an order. `set the mainsail, two reefs` is taken: she sets it whole, then reefs. Cause: the first precondition of `data/evolutions/reef_gaff.yaml:9`. Mend: name that order in the refusal.

## 3. Addressing a person by name: ON THE TRUNK

Tried from the captain's seat, no director seated. The cutter musters four named people.

| said to | result |
|---|---|
| the officer; the officer of the watch; Mr Pearce (the mate, who holds that station) | taken; kept in the station's journal when nobody holds it |
| the lookout | taken; the masthead answers |
| Mr Pascoe, the boatswain | refused, though plain `say` names him among those who heard |
| Richd. Oliver, the boy, by either name or trade | refused |
| the boatswain, the helmsman, a name not aboard | refused, in the same words |

    'say' is said to an agent's station, and names one: ask the watcher how the sails are drawing;
    stand down the watcher; show the watcher's journal.

`tell` and `ask` to the boatswain or the boy answer "is not an order this ship understands".

**Cause (read).** Only a station, or the person holding one, is recognised (`stations._station_in`); the rest falls to `freesail/orders/grammar.py:283`. With a director seated, `stations._to_the_director` does take an unheld person. **Mend:** small for a truthful refusal; middling to let the word be said and heard by that person.

## 4. A person's own movement without the deck: NOT ON THE TRUNK

Tried: the player's seat as officer without the deck (cutter; cutter with a stand-in model captain; frigate with the same), and a stand-in model as officer without the deck (cutter). `go to the gunroom`, `go to the galley`, `come on deck`, `go aloft`, `eat` and `how am I` were all carried out. `set the jib` was refused, as it should be. One gate serves both (`tools.off_watch_order`, `freesail/agents/tools.py:1128`).

What remains is the matter of 353: a model officer giving `the places` or `where is the captain` through `submit_order` is refused for want of the deck; the player's seat is answered.

## 5. A passage book loaded at anchor: IN PART

Tried in Carrick Road, the best bower down (`merchant-cutter.yaml`), the leg typed as a standing order and also drafted and posted as a book. The rule arms and fires at its time, and the order is refused:

    Standing order 'the leg': order not carried out ('shape a course for 49 50 N 5 02 W'): She is at
    anchor; 'keep her full and by' must wait till she weighs.

The anchor stayed down and no sail was set. What does act: a line `set plain sail` sets sail at anchor, and `get under way and steer south` weighs and sails her, as it says. If the book in play held either, that would account for it; I have not seen that book. The rule stays armed, so the leg may act once she weighs (read, not tried). Mend: small; hold a sail-making rule while the anchor is down, and name the order given in the refusal.

## 6. The stand-in captain spends the purse: ON THE TRUNK

Tried in `dispatches-falmouth.yaml`: the same passage, the intent `trade copper ore from Falmouth to Plymouth`, a £400 purse, room for 42 tons. I anchored her, then took the captain's station away in three ways.

    05:26  The captain is paused (the door was cut); the deck is his book's. ...
    05:26  By the captain, in port: buying 42 tons of copper ore.
    05:26  Bought 42 tons of copper ore at Falmouth at £9 a ton, £378 paid; the boat goes for it. The purse: £22.

Paused, silent and left all gave the same purchase. With the captain seated and holding the deck, under way, he bought nothing in 6 hours. For "silent" I called the harness's own step directly and did not wait out its patience.

**Where (read).** `harness._sync_captain` sets the stand-in whenever the seated captain has not the deck; `Captain.commands` then lets him judge; `Captain._in_port` (`freesail/world/captains.py`) calls `_buy` (:4743) or `_sell` (:4762). With no tons in the intent he buys what the room holds or 95 per cent of the purse, whichever is less.

**When.** Only where the scenario gives a trade intent, in the origin or destination port, with the prices known; otherwise he first sends the boat for them. He also sails her when the tide serves (`_sail`; read).

**Told or asked?** Told afterwards, by the log: the order is notable, the bargain with its price is routine. Never asked.

**Mend.** Small: no buying, selling or sailing from port while `stand_in` is true. Whether a captain who has left for good should be treated the same is the owner's to rule, since then the rules' captain is the captain.

## 7. The `until` of a stand-by: ON THE TRUNK

| clause | taken? | can it fire? |
|---|---|---|
| a light seen | yes | yes: fired at 23:06 off the Lizard |
| a landfall | yes | yes: fired at the same hour; with land already in sight, not in 3.5 h |
| the boat's report | yes | only when her boat reaches a quay with one of her people ashore there (`reports._boats_report`, read); 9 h at sea, never |
| a sail spoken | yes | **never** |
| a mermaid; the captain sneezes; the fog lifting; the boat returns; the mail arrives; something happens; anything | refused, with the list | |

With the deck, an event's wait ends at eight bells and says so: "Eight bells, and a light seen has not come". Without it, an officer waiting on `a sail spoken` still waited after 9 hours. Urgent lines do still wake that officer.

**The recognised events** are 216, in `R.EVENTS`: `freesail/api/readings.py:3258` on, and the action, damage, practice, prize, signal and squadron readings files. The refusal prints them all; the full list is in `p7.log`. Beside them: an interval; `a notable event` and `an urgent event`; a reading's condition; the ship's own tripwires.

**Mend: small.** Give the wait without the deck an end; raise `hail.exchange` or drop the clause; give the landfall and the boat's report a `needs`, as the turn of the tide has.

## 8. A clock time for `until`: ON THE TRUNK

**Taken:** `four bells`, `until four bells`, `noon`, `sunset`, `an hour`, `a watch`, `ten minutes`, `two hours`.
**Refused:** `at four bells`, `wake me at four bells`, `four bells in the forenoon watch`, `eleven o'clock`, `11:00`, `half past ten`.
With the deck, a bell past the next eight bells is refused with the bells to come and their hours. Intervals over a glass are also refused with the deck (read).

**What breaks a wait for four bells.** I put lines of the real kinds into the log by hand.

| line | captain, with the deck | officer, without |
|---|---|---|
| any urgent line | wakes | wakes |
| a danger sighted; a hail from the masthead | wakes | does not |
| the captain called | wakes | not settled: my line was addressed to the captain, yet woke the officer |
| a sail sighted; a ship's hail | does not | does not |
| a wind shift; a squall; a report; all hands | does not | does not |

So a captain who names only a bell sleeps through a strange sail, a ship's hail and a shift of wind unless they are urgent. Joining works: `a sail blown out or four bells` is read as both. Mend: small; strip `wake me at` and `at`, and read a clock time as a tick.

## Not checked

- The MCP door itself, the owner's play copy, its book and its log; no real model.
- What a captain is shown of the purchase when he comes back.
- A stand-in selling, or sailing her from port, in a run.
- Whether each of the 216 events can fire. I checked by search that each kind is named outside the readings files; only `hail.exchange` is not. Tests on a line's data were not checked one by one.
- What wakes a captain asleep below: the run was stopped unfinished.
- Short-handed crews, sickness aboard, or a sea running with the wear.
- No test tier was run.
