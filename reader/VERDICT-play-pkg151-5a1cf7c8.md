# Package 151, group 1, the successor: 5a1cf7c84. The play's side

**NOT YET. One must, and a small one. It was in 5793781fd too, where I passed it and should not have.** Everything the diff itself set out to do, it does.

Read: 5a1cf7c84d8030ec5bf661ae5d6fe12845b6c989, against 5793781fd and the trunk's e3173acaf. Python 3.11.18, Linux. Our captain's orders were given at the prompt; the Lynx's captain's through her own deck. The letters were put aboard by the director's order. No model was run. Scripts: `reader/scripts/pkg151/` (`v.py`, `ord.py`, `mv.py`, `save.py`, `oldre.py`).

## The must: "the first letter" is counted over every ship's

Our frigate and the Lynx, two letters lying in each, the Lynx's made first. Our captain is on our own quarterdeck and nobody is visiting.

| Order | Trunk | 5793781fd and 5a1cf7c84 |
|---|---|---|
| `read the letter` | names four, the Lynx's first | names two, both ours: "the first, a sealed letter for Rochefort ..." |
| `read the first` | the first of those four | ours, right |
| **`read the first letter`** | the first of those four | **"the letter for Lisbon is on the table in the cabin": the LYNX's** |
| **`the second letter`** | the second of those four | **the Lynx's** |

`take`, `open` and `give the first letter` go the same way. With our letters made first, it falls instead on the Lynx's captain, in his own ship.

- **Why:** in `_pick` (`orders/free.py`) the ordinal with a noun counts `_in_reach(...) or found`, and that `found` is every ship's. The list a few lines below is narrowed by `of_this_ship`; the counting is not.
- **How bad:** nothing is taken, opened or given wrongly, since it happens only where none is within his reach. But the game numbers his letters and then answers for another ship's.

## What was asked

**The other reader's must is cured.** Two letters in each ship, nobody keeping one:

| `read the letter` | 5793781fd | 5a1cf7c84 |
|---|---|---|
| Our captain in his boat | "there is no letter that you know of" | his own two |
| Our captain visiting the Lynx | the Lynx's two, and not his own | his own two and the Lynx's two |
| The Lynx's captain in her boat | her two | her two |
| The Lynx's captain visiting us | her two | her two |

`take`, `open` and `give the letter` answer alike.

- **Where each captain keeps one,** `read`, `take` and `open the letter` are about his own, in all four places.
- **In the cabin of the ship he visits,** each may read and take what lies there, and it is then in HIS keeping, by his ship. What lies in his own ship he cannot reach.

**What a man keeps goes with him, by a player's own road.** The captain of the cutter, with sealed orders in his keeping, takes command of the Fly by `take command of her`. At 5793781fd nobody had them, and he could not read, open or give them. Now they are in his list, and he opens, reads and gives them.

**A captain taken out of the game** leaves his letter with no keeper's ship written on it.

**My scenes of group 1 again:** the same, line for line, as at 5793781fd (a ship ending and foundering, our boat's rescue, the boats sent for a post and a name, a seated stand-in, the saves).

**A save made on 5793781fd, opened here,** once with the captain in his boat, once with his boat on its way to the Lynx: the checkpoint goes on, and he now knows his letters. The replay comes to the same time and the same letters. It says that it parted. In the second of the two it says so on 5793781fd too, so that is my scene's doing.

## Should

- **Aboard a consort the four letters are listed without their ship** (so does the trunk, everywhere). "The first, a sealed letter for Rochefort, on the table in the cabin; ... the third, a sealed letter for Lisbon, on the table in the cabin": two cabins, in two ships, in one sentence. "In the Amazon" on those left at home would do.

## Edges and for later, one line each

- A letter named outright is found in any ship: `read the letter for Lisbon`, on our deck, tells us it is on the table in "the cabin", which is the Lynx's. The same on the trunk.
- A visitor is given the first words of an open letter in his host's hold, which he has never seen. The same on the trunk.
- `take the letter from the consul` is refused as naming two letters, where `read the letter from the consul` finds it. The same on the trunk.
- In a save from before a letter knew its keeper's ship, another ship's man of the same post who changes his ship takes our captain's letter with him. I made it by hand, with both captains' letters so; at 5793781fd they stayed.

## Tests

`tests/test_known_by_their_ship.py`, slow cases in: all green. Nine more files, of prizes, captives, letters and ships changed, the fast cases: 275 passed.

## Not played

- A prize master with a letter, and a man transferred with one: the same function moves them, by reading.
- The sixth asker (`_doubt_thing_moved`): its test passes; I did not play it.
- The four hashes above this one. No plants of my own this time.
