- **`disengage`, 73bb77413dcb2d8ae2b8359d802dd7fda7d20531: PASS.** No must.
- **`pipe down` (679), ec7376a534bf09ee33b1d2164a2ca7711f81c8cb: NOT YET.** One must: sent to quarters again, her guns are silent and nobody is told.

Python 3.11.18. Beside 0fc844abb, the trunk they stand on. `test_disengage`, `test_fight`, `test_far_last_list` and `test_stand_by_words_and_action_flow` pass on both. Scripts: `reader/scripts/leaving/`.
The fight: the frigate at quarters, a French corvette three cables off on her beam and firing. I held the corvette abeam by hand, for the two drifted apart; the gunnery is the game's. The models are stand-ins.

# `disengage`: PASS

**What stops, and what is said.** Two minutes into the fight, 32 rounds fired: "Disengage from the corvette: the guns and the small arms hold their fire, and have no mark now." In seven minutes after it not a round from us. The marines and the small-arms men, tried by themselves at pistol shot, stop too.
**The enemy does not stop:** 47 rounds from her in the same seven minutes.
**What is kept:** the hands at quarters, the guns loaded and run out. `engage` and another side open at once. `fire as they bear` is answered "No mark is engaged: say 'engage her to starboard' to lay the guns", and `fire` is refused: no side is engaged.
**Its forms:** the ten new phrases each do it, and so do `disengage from the corvette`, `disengage from the Gloire` and `disengage the enemy`. Another ship named is refused, and nothing is broken off: "She is engaged with the corvette: say 'disengage' to leave off with her."
**With nothing engaged:** "Nothing is engaged."; with the marines firing, "Nothing is engaged; the small arms hold their fire."
**Boarding and boarded:** given with our boarders on her deck, the fight goes on, and she is carried. Given as hers come over our side, they are driven back. It does not call off boarders, and does not say so.

**Who gives it**

| | |
|---|---|
| a captain's station | it is done |
| an officer's station with the deck, told to engage or told nothing | refused: "may not disengage without the captain: it is the captain's to give" |
| the same, told `disengage` by the captain | it is done |
| the same, then `engage` of the officer's own | refused |
| the player, over a captain by the rules who is engaging | the captain stands aside and the book "engaging" is struck; ten minutes, and nothing fired |

**A standing order that engages again:** `every 2 minutes then engage the corvette to larboard` opened fire on her 100 seconds after. `every 2 minutes then fire as they bear` did not: there is no mark. After `cease firing` an `engage` by another hand is held, and after `disengage` it is not. The log names the standing order each time. It is as the builder says it, and I hold it right: the book is the captain's too.

**Nothing retroactive**
- All 4,614 phrases that the trunk knows are read as they were; ten are new.
- Its save, with a `disengage` in it, by its own checkpoint and replay: the same log.
- The same save opened by the trunk's code: by the checkpoint whole, to the same log. By the journal alone it says that it parted from the game as it was played, and where.
- A trunk save opened on it: by both roads, to the same log.

# `pipe down`: NOT YET

**The must. Sent to quarters again with the mark kept, she does not fire, and is not told.** Two minutes into the fight, `pipe down`; two minutes later `beat to quarters`; then ten minutes.

| | our rounds | hers | the end |
|---|---|---|---|
| the trunk | 42 | 28 | the corvette strikes in the fourth minute |
| ec7376a53 | **0** | 65 | the corvette fights on |

Both answer alike, "Beat to quarters! Quarters: 20 gun crews manned ...", and no line in the ten minutes says that the guns are held. `the guns` has it, if asked: "holding fire".
**What a captain would expect:** who beats to quarters under fire, with the enemy the mark, expects the guns to fire or to be told that they will not. The game has the words, by the lead's own ruling of 14 November on package 115: a battery held by order is told at the beat, "The guns are held at your order: 'fire as they bear' to open." I saw it said, after `cease firing` and then `pipe down`. Held by `pipe down` it is not, for `held_by_order` is not set.
**To close it, either will do:** say it at the beat ("The guns hold their fire since the hands were piped down: 'fire as they bear' to open"), or let the beat open the fire that `pipe down` held. The first is nearer to the ruling.

**The rest of it holds.**
- After `pipe down` nothing fires: no gun, no marine, no small arm. A word and a single gun left waiting are dropped; before, 19 rounds went off after it.
- The mark is kept. `fire as they bear` opens on her, and so does `engage`. A hold by order from before still binds.
- With nothing engaged, at quarters and not, three answers: the same to the letter as without this commit.
- An officer's station is refused it without the captain, and does it with "you may pipe down".
- A save between the pipe down and the beat: checkpoint and replay to the same log. A trunk save with a `pipe down` in a fight opens by its checkpoint as played; by its journal alone the loader says where it parted.
- With boarders on either deck the boarding goes on to its end, as with `disengage`.

# A line each

- `break off action`, `stop engaging` and `engage none` are not taken.
- `disengage the boarders` answers "She is engaged with the corvette: say 'disengage' to leave off with her", which would not do what was meant.
- `secure the guns` in the same fight: 27 rounds more go off while they are being secured, and the marines are left "at will". Neither commit touches it; perhaps 680 does.
