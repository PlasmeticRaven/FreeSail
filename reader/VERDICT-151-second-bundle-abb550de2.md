NOT YET: one must

Package 151's second bundle, `abb550de29c7fbad2e4184e59161684387e93a1d`, standing on f37c9b777. Player B, 1 January 2027. By my own play, compared with the trees before it where that is said (`reader/play/boats151/`, run with no real program or model).

## The must: a ship that founders while she is the hull FOLLOWED never goes (583)

583 is closed where the captain is already out of his ship, and the drivers with him, when she goes down. The commonest foundering is the other one, with him aboard. There she stays afloat in the game for good, even after he has left her.

- **Aboard her** (`back-to-her.py`). The Amazon founders at tick 1870: "The hands take to the boats; the ship is lost." He takes to the launch at 1980 and pulls off; nothing says she has gone. At 2280 `come aboard` is taken, and at 2461 the launch is hoisted in to the sunk ship. Her 264 souls stand by the muster and he goes below to his cabin.
- **Ashore** (`ashore-then.py`). She sinks in the road at 1870 as the launch takes him in, and he is landed at Brixham at 1936. The launch comes back from the quay and is hoisted in to her at 3580, 28 minutes after she sank. At 6420 `the ship` still reads as ever.
- **His second ship** (`second-aboard.py`, case juno). The same with the Juno sunk under him while he is aboard. Six hours on she is still his ship, with 265 men.

Cause, as I read it: `freesail/world/water.py`, about line 585, marks the vessel done only where the world has a `parent`. The hull followed has none, so she is never done, and `crews.release_done` does not see her when the drivers leave.

On f37c9b777 she stays in the same way after he has taken to the launch (`off-her.py`, played on both), so I find no new harm; the other two plays I ran on this tree alone. The report says the player aboard his own ship as she goes down is not built. I do not ask for who is saved. I ask that a foundered ship goes once he has left her, and that one he left for the shore takes no boat in.

## What holds

- **In her launch before she sinks** (`first-lost.py`, launch and noseat): he is told once that the Amazon has gone down and what the launch may do. `come alongside`, `pull for the ship` and `follow the ship` are refused in true words. He pulls for the Juno and boards her. In one run the game went on a day more.
- **Aboard the Juno as a visitor when his ship sinks** (`juno-aboard.py`): she goes, and the game goes on.
- **633** (`boat-alone.py`): the Juno sunk under him while he is in her launch, he is the player's person still.
- **Command taken of the Juno after the Amazon is lost** (`second-aboard.py`, take): taken, and six hours on all is well.
- **Nobody listed twice or lost from the books**, by my count of the named people, except a lost ship's own company, who go with her.
- **608.** `pull for the Juno` with a charted rock between (`rock-between.py`): at Santander the tree before ran the launch on the Isle of Mouro; here the men hold water 213 m short, said once. At Marseille the coxswain holds off Le Canoubier. The Maddalena test passes. At Dartmouth, Maddalena, Roscoff and St Malo the launch missed the rock on both trees.
- **Pulls for the quay** past charted rocks at Ajaccio, Le Palais, Palamos and Tangier (`rocks.py`): landed, the same on both trees. In the code the new rule is for marks other than the quay; a pull for the quay keeps its own stop at the shoaling.
- **Fault 15's road** (`lost-boat.py`): a swamped launch sent to the Juno is refused; the tree before sent her.
- **Saves.** Every save of these scenes that finished opening came to the same game, by checkpoint and, where run, by transcript and by acts. One mismatch in `first-lost.py juno` is my script's: it moved the drivers by hand.
- The game never stopped.

Tests: `test_first_hull_gone.py`, `test_boat_of_a_ship_that_is_gone.py` and `test_boat_to_the_quay.py`, those named `gone` or `608`: passed.

## When a model's station is told (not weighed)

Played with a scripted officer (`station-told.py`). She founders at 1870 and the station is stood down at the minute, 1920. The words "The Amazon has gone down. Your station was aboard her, and ends with her." are put among its notices in the same second, and it is released. It was not sampled again in the half hour after, so in my play **the words were never read to it**; they were still waiting in its notices. My officer was paused by the harness at the time. The test accepts words that wait in the notices. Where the ship is the one followed (the must), the station is neither told nor stood down.

## Edges (hold nothing)

- A visitor aboard the Juno whose own ship is lost is still told "To your own ship you may hail ... 'come aboard' sends hers for you".
- The stand-down's line says of a station in a ship gone down that it "may be taken again".
- `follow the Juno`, said while he is aboard the Juno, means the player's ship (as before), and so is now refused with "the Amazon is gone from the sea".
- With the long-boat swamped, `go to the boat` names the jolly boat as lost (as before).
- His own ship is told to him as "A frigate has gone down; her people are in the water" (628, known).

## Not played

The director's seat; prisoners, prizes, letters and station-keeping on a ship gone; an ordinary ship sunk with another sail near; the pull taken up again after the coxswain holds water; old saves opened on this tree; Algeciras and Milazzo (my scene put the Juno where she could not anchor) and Alderney (she would not lie to for the boat); the whole suite.
