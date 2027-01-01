NOT YET: one must, new and grave

Package 151's second bundle, successor `c3f756b24a45e7f12d0b3f84cc09590ce58b12a8`, on the delta abb550de2..c3f756b24. Player B, 1 January 2027. By my own play (`reader/play/boats151/`), beside abb550de2 and the join 7d2607699. Stand-ins only.

## The must: a look at another ship destroys the player's captain (`looked-away.py`)
His ship founders with him **aboard** her. Before he takes to a boat, the player gives one order of the view: `follow Raven`.

| | abb550de2 | Here |
|---|---|---|
| two minutes on, Captain Bowen in the registry | yes | **no** |
| the player's person | Captain Bowen | **nobody**, for good |
| `follow Amazon`, to go back | "Following the Amazon", and `go to the boat` gives him the launch | refused: "No ship named 'Amazon' is on the sea" |
| what the player is told | | nothing |

- **His second ship, the Juno:** the same. She leaves the world and he leaves the registry with her; he is still named as the player's person, aboard a ship that is not there.
- **Saved after it,** the game comes back the same by all three roads: without him.

**Cause, as I read it.** `_sank_while_followed_and_is_left` (`freesail/world/crews.py`) asks whether she is the hull followed. It does not ask whether **he** has left her, which is what its own words say. She is given up, and `discharge` takes him with her people. She should not be given up while the player's person is in her.

With him **ashore** and the view moved off her it goes rightly: she is gone, he is on the quay, and the Raven's boat fetches him.

## My must of abb550de2 is closed (`left-her.py`, `back-to-her.py`)
On his first ship and on a second he commands: he takes to the launch after she founders, and at the next minute he is told "The Juno has gone down. This is the Juno's launch, a boat of no ship now ... Captain Bowen has her." `come aboard`, `come alongside`, `recall the boat` and `go to the cabin` are refused in true words. He boards another ship as a visitor, is who he was, and the game goes on eight hours. From the Amazon's loss he takes command of the Juno: "the Amazon is lost".
Saves in the launch and aboard the other ship, both cases, all three roads: the same.

## An older build's save with her gone (`old-sunk.py`)
Made on the join and on abb550de2, he in her launch and he aboard the Juno. Opened here by each road, she is given up, his going back is refused, and the launch's line is told. Played on, saved again and opened again: the same place and the same logs in all 36 openings.

## A model's station (`station-told.py`)
The unread sentence is gone from the notices. The station is stood down at the minute after she sinks, "stood down by the world: the Amazon has gone down".

## Nothing of the join plays otherwise
The tow and the named errands on the merchant brig, the errands on the frigate, two boats at once, and the older trunk's prize saves: line for line as on 7d2607699.
Tests `test_first_hull_gone`, `test_boat_of_a_ship_that_is_gone`, `test_whose_books`: passed, fast tier.

## For the lead to weigh: not this delta's, and I missed it on abb550de2 (`old-ship-again.py`)
**His second ship lost, he comes back aboard his first and can never command her.** The Juno sinks under him and he boards the Amazon, which he left to Mr Pearce. `set the topsails`: "You are a visitor aboard the Amazon, and a visitor gives no order of her deck". `take command of her`: "You command the Amazon already." Both cannot be true. A new command for her given by the owner's order changes nothing. It is the same on abb550de2, and worse on 7d2607699, where the player's person was Mr Pearce. He is alive and may go to another ship, so I do not hold the hash for it; but one of the two lines is untrue on a standard case.

## The rest (holds nothing)
- A visitor whose ship is lost is still told "'come aboard' sends hers for you"; the order itself answers truly, "your own ship has no hull on this sea to go back to".
- `pull for the Juno`, she being gone: "No sail or shore answers to 'juno'", true but it does not say she is lost.

Not played: scene (2), by the lead's ruling (the launch is still hoisted in to her with him ashore and the view on her); the director's bell; a boat cast adrift alongside a friend; a ship bilged on the ground and left; an older copy refusing the new input; the slow tier. `test_boat_files` I began and it had not ended in my time.
