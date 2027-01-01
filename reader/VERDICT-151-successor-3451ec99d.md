# Package 151's successor, `3451ec99d`, on the delta from `4e66a5657`

Player B, 1 January 2027. By play, under Python 3.11, beside the trunk's 1eed84bda. Stand-ins only; nothing of the game changed.

**NOT YET: one must that loses a boat, and one claim untrue. My must A, as I filed it, is closed; the same harm comes back by another road, in a new game.**

## Must A: closed, on my own trunk saves (`reached.py`)
- **The long-boat astern at the save:** `hoist in the boat` and `hoist in the long-boat` each get her in, and she can be veered again. `cut the boat adrift` and `cut the long-boat adrift` each lose her, and nothing tows after. `the boat` says "the long-boat towing astern on her painter".
- **Cut adrift before the save:** it is the long-boat that is lost, and nothing tows, then or fifty minutes later.

## Must 1: after one errand by the jolly boat, the long-boat astern is lost to orders (`two-boats.py`)
The merchant brig, a new game: `veer the boat astern` (the long-boat), then `send the boat to the Juno with the mate` (the jolly boat), and she is home again. The long-boat still tows. Now:

| Order | Here | The trunk |
|---|---|---|
| `cut the long-boat adrift` | refused: "The long-boat stays griped on the booms" | she is cut adrift |
| `cut the boat adrift` | the jolly boat, on the booms, is cut adrift; the long-boat tows on | the long-boat is cut adrift |
| then `hoist in the boat` | refused: "The long-boat is lost" | nothing tows |
| `aboard: the boat swamped` | the jolly boat is lost; the long-boat tows on, and cannot be got in | the long-boat is lost, and nothing tows |

So the boat she means to keep is lost, and the one she means to be rid of drags astern with no order I tried that reaches her. `hoist in the boat` does get her in, if it is given before the others. By reading: the record keeps the jolly boat's id after she is home (`BoatState(..., boat_id=self.boat.boat_id)`), and the tow names none. After `go to the boat` and home again the record names no boat, and all is right.

## Must 2, by the letter: the tow is not her largest boat's (`tow-which.py`)
The list gives the tow to her largest boat. In a calm, `tow her with the boat` in the merchant brig: "The jolly boat hoisted out and manned for the tow ... with 4 oars". The trunk does the same, so nothing is worse; the claim is what is untrue. `tow her with the long-boat` is refused, on both.

## Which boat each order takes
| Order | Boat |
|---|---|
| the kedge; `veer the boat astern`; two hands lent | the long-boat |
| `send the boat ashore`; the mate to the Juno; `go to the boat` | the jolly boat |
| `send the long-boat ashore`; `go to the long-boat` | the long-boat |
| `send the pinnace ashore` | refused: "She carries no pinnace; the boat is not sent." |
| `tow her with the boat` | the jolly boat: must 2 |

The others are as a seaman would have them.

## What worked and still works
My loans and recalls again: 528 at every step. `test_the_boat_is_one` and `test_whose_books`: 31 passed. Four more files begun and stopped for time, no failure in what ran.

## The one record: right for now, one should
With the jolly boat away the kedge and the long-boat are refused, "away already", for the twenty minutes she is gone. The trunk has one record too, so it holds nothing. **Should:** with the jolly boat LOST the long-boat is said to be lost as well, and the brig cannot lay out her kedge.

## Edge
`send the jolly boat ashore` and `send the long-boat to the Juno with the mate` are "not an order this ship understands": by name only `send the long-boat ashore` goes.

*Not done: the polacre; musts B and C, which are player A's.*
