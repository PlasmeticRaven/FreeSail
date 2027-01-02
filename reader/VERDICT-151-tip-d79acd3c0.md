NOT YET: one must. She is given up while he is in her boat on the way ashore, and he is never landed

Package 151's one tip, `d79acd3c052124646d239e466cb2cf3d534d1b3a`. Player B, 2 January 2027. By my own play (`reader/play/boats151/`), beside the trunk 8c5e1d439. Stand-ins only.

## The must: in her boat, going ashore, and the player looks at another ship (`rowed-ashore.py`)
The rule is that a ship is not given up while the player's person is in a boat of hers. It does not hold for the boat that `go ashore` sends.

1. At 600 he says `go ashore`. The launch takes him in and pulls for the shore.
2. The player gives `follow Raven`.
3. His ship founders at 1870. At the next minute she is given up, with him in her boat.

**He is in that boat for ever.** Three hours on he is "in the boat", "pulling for the shore", and no order serves him: `come aboard` ("the boat brings you aboard"), `go ashore` ("You are in the boat already"), `go to the tavern`, `hire a waterman`, `take command of her` with a new command given him, and `follow Amazon` are all refused. Nobody is told anything.

- **His second ship, the same:** the Juno sinks, is out of the world in a minute, and he is in her boat for good.
- **Not looking away, it is right:** he lands at 1936, the launch goes back and finds no Amazon, and she goes.
- **The trunk strands him too**, first ship and second, so this is not new harm. I hold it on the ground of the last two: the rule is untrue there and the captain is lost to the player.

**Cause, as I read it:** in the boat on an errand he is in no hull (`hull` empty, `where` "boat"), so `crews._he_is_in_her` says he has left her. The look at her boat being away, in `crews._left`, is asked only when she is the hull followed. The second ship's road, `_sank_while_followed_and_is_left` and the vessel done in `release_done`, does not ask it at all.

## What holds
- **My must of 85cfece85 is closed** (`looking-before.py`, `looked-away.py`). The player already looking at the Raven when his first or second ship founders with him aboard: he is kept, `follow` takes the player back, he takes to her launch, and she goes.
- **He in her launch:** told within the minute, "The Amazon has gone down. This is the Amazon's launch, a boat of no ship now". Each page is the boat's own. `come aboard` and `come alongside`: "The Amazon has gone down: there is no ship to come alongside of."
- **He ashore:** she goes once her launch has come back and found none. Then `the ship` says "The Amazon has gone down." and `come aboard` is refused in the ships session's words.
- **He aboard the Juno, a friend or a prize:** told at once, and she is gone within the minute. `come aboard`: "The Amazon, your own ship, has gone down: there is no ship to go back to."
- **A second command taken and lost too**, he aboard, in her launch or aboard his first ship: let go, he goes on, and can be given the first again.
- **A consort under his orders** (the Raven): the game goes on. I saw nothing said of the loss in her log.
- **Saves** after each of these, by all three roads: the same, save for the two things below.
- **Tests**, slow ones in: five files on the first ship gone, the ship followed and gone, the command after a loss, the model's captain sunk and the bell in a boat: 43 passed.

## To 690: what of her own goes on while she is foundered and kept
With him ashore and her launch away it lasted from 4 to 29 minutes. Her bells are struck; her cable is slack at the turn and "she swings to the ebb. Riding by the best bower"; "Idlers up."; the hour's weather and the gusts are written. `the ship` says "264 souls by the muster", `the people` has her lieutenants on the quarterdeck, and `the stations` has them at their posts. With him still aboard there is no end to it: `set the topsails` is done, and Mr Pearce then sends for the captain, "her sails aback as she lies at anchor".

## Shoulds, a line each
1. **His SECOND ship, he ashore from her:** never let go. Three hours on, "265 souls by the muster", her bells struck and "The starboard watch relieved the deck". The report says this is left as it was, and the trunk does the same; it is my second scene again with the other ship, and yours to weigh.
2. **A save in the minute between her foundering and her going**, opened by its checkpoint: she goes at the load, up to 45 seconds sooner than in the game saved. This build's save is taken for an older build's. Nothing is lost, and the game played on and saved again is the same by all three roads (`window.py`). With an officer seated in her, the officer's release comes as early.
3. He ashore already and the player looking at another ship: she goes with her launch still away, and the launch never comes back.
4. From the quay, once she is gone: "too far off for anybody aboard the  to hear you", her name left out, and "'come aboard' brings a boat for you".

## Not this package's: a fault of the trunk, for a number (`follow-first-save.py`)
**Nothing sunk.** He commands the Juno, and the player gives `follow Amazon`, his first ship. Saved and opened by transcript or by acts, the game follows the Juno; by checkpoint it is right. The same on the trunk. The line keeps her as "the ship", and `World.follow` reads that as the player's ship, now the Juno.

## Not played
He in her boat on the way BACK from the shore as she founders; his ship bilged aground (7faec1095) by orders, for which I ran its tests only; a model's seat beyond one stand-in officer; a consort under the second ship's orders, which the game refused in my words; the older builds' saves again. In two of my scenes the seams were worked in a ship he was not in, which a replay cannot give again; those saves are my play's fault and I have not counted them (`visit-save.py` is the clean one, and the same by all three roads). Not run: the pinned days, the whole suite.
