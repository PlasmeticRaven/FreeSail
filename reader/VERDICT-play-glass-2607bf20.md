# The sail in the lookout's own words: 2607bf20

**NOT YET.** One must. The quarter and the point, which are the cure the owner asked for, are good.

Played on 2607bf20 beside the trunk's be78f8265, the same sails and the same orders to both. Python 3.11.18. Most was given as orders to a frigate lying to off the Lizard, with sails put about her. Scripts and what the game said: `scripts/glass/` (gt the trunk, gx the hash).

## The must: "a sail" and "a ship" pass over the ship close by

`_said_exactly` takes "a sail" for one NOT YET MADE OUT, and "a ship" for one the lookout has called "a ship". So the plain words for the ship a player sees best go to a speck beyond her.

A French frigate, colours flying, close on the starboard side; a second sail three leagues off on the same bearing:

| | the trunk | the hash |
|---|---|---|
| `engage the sail to leeward to starboard` (the frigate at four cables) | "the mark a frigate" | **"the mark a sail": the guns are laid on the speck** |
| `lay her aboard: the sail on the starboard bow` (at five cables) | chases the frigate | chases the speck |
| `give chase to the sail on the starboard bow` | the frigate | the speck |
| `keep station two cables astern of ...` | the frigate | the speck, "two leagues and a half astern of her station", making all sail |
| `make out`, `take a bearing of`, `the bearing of`, `the glass on` | the frigate | the speck |
| `send the boat to ...`, `hail ...` | the frigate | refused, three leagues off |

And "a ship", with a second ship two miles off on that bow: `hail the ship on the starboard bow: what ship is that?` is answered by the frigate at four cables on the trunk. On the hash: "She is beyond hail, 26.1 cables off". `give chase to the ship on the starboard bow` goes to the farther too, for the near one has been made out as "a frigate" and is a "ship" no more.

- **Why a must:** it is worse than the trunk on an ordinary road, tried on both. "The sail to leeward" is what a person says of any ship he sees, and the trunk took it so.
- **Is the player told?** Yes, in the answer: "Gave chase to a sail". He is not asked, and the helm or the guns have the order by then.
- **Least mend:** leave out the two clauses on "sail" and "ship" and keep the quarter and the point. I tried that in a tree of my own: every row above is the trunk's again, every right choice below stays, and `test_sail_by_name.py` passes whole.

## What is right

| Two in sight | the words | the trunk | the hash |
|---|---|---|---|
| a brig right ahead, a ship on the starboard bow, a little farther | "a sail on the starboard bow" | the brig | the ship |
| | "a sail right ahead", "a brig right ahead" | the brig | the brig |
| two brigs a point apart, one and a mile and a half off | "the brig on the starboard bow, bearing NNE", the farther's | the nearer | the farther |
| | "... bearing N by E", the nearer's | the nearer | the nearer |

Where nothing in sight is said exactly, the slack stands as before. Nothing not yet made out is told by any answer I had.

## A save with an order standing on a sail

Made on the trunk, two brigs a point and a little apart; `give chase`, `keep station` and the farther brig's own words, for which the trunk took the nearer.
- **By the checkpoint:** the order goes on with the same sail.
- **By the replay:** the other sail is chased, and it is SAID: "Its replay parted from the game as it was played between ... tick 120, and ... tick 213. From there the Amazon's log is another game's from the same beginning." The load does not say that a sail is the cause; the log's line names the one taken.

## The changed test cases

Each still protects what it did: a key's order never goes to the other of a pair, and is refused where the words cannot tell them apart. They had to be laid on one point because a point between them now does tell them. The three test files whole, slow cases and all: green.

My plants, tried on `test_sail_by_name.py` and the changed tests:

| Taken out | |
|---|---|
| all of it; the quarter | caught |
| "or as before, where none is said exactly" | caught by 3 |
| **the point** | **not caught** |
| **the quarter's side** | **not caught** |
| **"a sail"; "a ship"** | **not caught** |

So the point, the half of the cure that made the old cases change, is held by nothing there. A case of two brigs a point apart, the farther by her own bearing, would hold it.

## Should, and the same on the trunk

- **The distance is not among the exact words.** Two brigs on one point, a mile and two miles off: "the brig on the starboard bow, bearing N by E, distant two miles" is the lookout's whole line for the farther, and the order goes to the nearer without a word. The commit's title, "a sail said in the lookout's own words is not lost to a nearer one", is not true of these two. Of those left, the one whose distance he would say so could be taken first, as the point is.

## Edges, one line each

- `give chase to a brig on the starboard bow`, our consort nearest and a stranger beyond: our consort is chased, as on the trunk (538, which is package 153's).

## Not played

- A sail known by her light alone: at night the farther of my two was not seen at all.
- The keys on the page; fog; a boat's own lookout; `show the private signal`, for my ship had no table.
- Sails that move between the lookout's word and the order.
