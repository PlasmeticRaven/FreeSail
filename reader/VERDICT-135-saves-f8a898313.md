PASS (the saves' part alone)

The frigate's view trial, `f8a8983131b59cb37de12bdd6b9f10662f0fd3aa` on `claude/pkg-135-frigate`. Player B, 2 January 2027. By play (`reader/play/viewsave/`), beside its base 76071352c (the tenth merge) and 1499aedb1 (the twelfth). I did not look at the drawing. "The same game" here is: the same second, the same place and heading to nine places, and every ship's whole log the same, at the save and after eighteen minutes' more orders (go aloft, on deck, put about).

## 1. The trunk's saves opened here: the same game, every time
Nine games: the frigate sailing, with the captain aloft, with the mainmast gone, with its wreck cleared, with a jury mast begun, with the foremast gone; the merchant brig, the cutter and the 74, a frigate in company with each. Saved by the tenth merge and by the twelfth, opened by checkpoint, transcript and acts: **54 openings, no difference.** The checkpoint is read as a checkpoint. Each played on, saved here and opened again by three roads: 54 more, no difference. A tenth game, the jury mainmast standing (tenth merge): the same.
`go aloft` and the tops answer as where the game was saved, and the picture's data are the same by all three roads.

## 2. Saves made here opened by the trunk: as you expected, and the same game
- **The checkpoint is refused and the journal is taken:** "the checkpoint beside it could not be read (it holds a thing of a kind a checkpoint may not hold, 'ChannelSpec')", and then "It was written by another build, and is replayed from its orders under this one".
- **The journal gives the same game:** the same nine on both trunks, 54 openings, no difference; the jury mast, the same.
- **Any frigate in the game does it,** not the player's alone: the cutter's, the brig's and the 74's saves are refused so, for the Juno in company. A cutter alone on the sea opens by her checkpoint.
- So it costs the time of a replay, and a journal that can be replayed.
- **There and back:** the trunk's saves, opened and played on here, then opened by the trunk: the same as here.

## 3. Nothing given that is not hers
- The brig, the cutter and the 74 are given nothing. Only the 36-gun frigate has channels and walls, the one in company as the player's own.
- **Masts lost or jury-rigged:** the channels are written on the mast as her file has it, and the mast itself stays wrecked, sent down or jury, as saved. A game begun here and dismasted has the same.
- **A file that is now another ship's** (a 74's put in its place): she keeps what she had and is given nothing.

## 4. The ship file gone (`gone-file.py`)
A frigate by a file of the player's own, the file then taken away, and then spoilt: **the save loads by its checkpoint, plays on the same, and saves and opens again.** By transcript and by acts it is refused, "no such ship file", for a replay makes the ship afresh.

## An older save
Three games saved on 25 December by c70502359, before any ship had tops: here the frigates are given tops and channels, and `go aloft` is taken. By checkpoint and by both replays the trunk and this hash give the same lines throughout. (Replayed from their orders they part from the game as it was saved, on both alike.)

Tests: of `test_checkpoint`, `test_rigging` and `test_inside`, those named for saves, checkpoints, channels and walls: passed.

## The rest (holds nothing)
- A save made here with a frigate of the player's own file, opened by the trunk **after that file is gone**, does not open at all: the checkpoint is refused for the name and the journal for the file. It wants three things at once, and is what any new name in a checkpoint does.

Not played: a model's station in a save; a long game's replay time; Windows; the drawing.
