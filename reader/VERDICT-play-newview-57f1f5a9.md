# The new view as the default: 57f1f5a9

**PASS.** No must.

**Which hash:** the boat (section 0) on 57f1f5a9. Sections 1 to 5 on f508a86d, two commits below it; what those two change in the page is the view where there is no ship to draw, and the rest is tests.

Played from `python -m freesail` and the harbour, in a headless Chromium at 1366 by 768, on a machine with four processors and no graphics card (WebGL2 drawn by the processor). Python 3.11.18. My own settings file and saves; no model seated, no door opened, no file of the game changed. Scripts and pictures: `scripts/newview/`.

## 0. The boat, standard case 1

`tender`, the new view on. The Amazon's launch to the Raven and home:

| | the name above | the picture | the view's buttons |
|---|---|---|---|
| on the Amazon's quarterdeck | Amazon | the Amazon | three, or `leave the deck` |
| `go to the boat`, and lying off | "the Amazon's launch: a boat under oars, with no rig to draw" | empty, no caption | none |
| `pull for the Raven`, `come alongside the Raven` | the same | empty | none |
| aboard her, a visitor | Raven | the Raven, or from her deck | back |
| `go to the boat`, `come alongside the Amazon` | the launch again | empty | none |
| hoisted in | Amazon | the Amazon again, or "from her forecastle", where I had come aboard | back |

- **Nothing of the ship is left under the boat's name,** and no button is there to do anything untrue. The same with the view from the deck on when I went down, and with the page loaded afresh in the boat.
- **The view I had chosen is kept:** down from the deck view, I am in the deck view aboard the Raven, and again at home.
- **The fault, seen on f508a86d:** in the launch the page kept the Amazon's picture, "Amazon · viewed from the starboard beam", and all three buttons, and `from the deck` did nothing.

## 1. The first start

`game`, "A first passage", `start the game`, then the game's page. She stands in the middle of the page in the round. **I can tell what to do with it:** the line under her says "Drag to turn the view round her and tilt it, the wheel to come nearer or go farther, a double-click for her lee side again." `from the deck` puts me on the quarterdeck, with its own line: "Drag to look round from the deck, the wheel to use the glass, a double-click to look ahead again." The button then reads `leave the deck`, and brings me back to her lee side. The caption is true each time: "from her deck, looking 40° from the bow to starboard · through the glass, 8 times".

## 2. The settings

| | the game's page |
|---|---|
| "the new view" unticked, `keep the settings` | plain; the view's three buttons gone |
| the harbour closed and opened again | still unticked, still plain |
| ticked and kept, closed and opened again | new |
| ticked, `?view=plain` in the address | plain for that page; the next without it is new |
| unticked, `?view=webgl` | new for that page |

## 3. An older save

`encounter` played to 900 seconds and saved on the trunk 6caa97d2c, then taken up in the harbour as "a saved game". It opens at 900 in the new view with its log, answers `a sail in sight`, and plays on.

## 4. Ships, coast, night

- `convoy`, from the deck: four sail stand up on the horizon to starboard. I did not lay their bearings against the log.
- `dispatches-falmouth`: the shores of the harbour all round, with their heights.
- `first-action`: the view stands off her lee side, to starboard, and the enemy abeam to starboard is out of the picture, behind the eye. The log tells of the enemy; the picture gives no hint to look round.
- "A night off a lee shore": sunset at 20:09, dark at 21:05, and she can still be made out.

## 5. Does it keep time

| At 1x | the new view | the plain one |
|---|---|---|
| "A first passage", 60 seconds by the watch | 59 seconds of the game | 59 |
| `convoy`, 60 seconds | 58; from the deck 59 | 59 |
| "A first passage", window 1920 by 1080, 30 seconds | 30; from the deck 29 | not tried |
| action, the Strait, dusk, 40 seconds each | 39 or 40, orbit and deck | not tried |
| three other programs taking all they can, 25 seconds | 24 | 25 |
| server and browser held to one processor, 20 seconds | 19 | 19 |

**A minute of the game takes a minute, in both.** The clock is read in whole seconds, so one short is no loss. I could not make the builder's 60 for 80 happen at 1x.

What a player on such a machine does meet:
- **A coarser picture:** 14 to 20 frames a second in orbit and 21 to 28 from the deck, against 60 in the plain view. It turns under the hand well enough to use.
- **At 60x it falls behind:** 660 seconds of the game in 15 seconds by the watch, where the plain view gives 780 and the button promises 900. One run of each. At 10x both keep up.

## Edges, one line each

- "She carries no glass" in the instruments, and the wheel on the deck gives a glass of eight times.
- The words for the choice are in the harbour's settings only: nothing on the game's page tells a player with a slow machine that there is a plain drawing.

## For later (the same on the trunk 6caa97d2c)

- In the launch the instruments say "you are on the quarterdeck; every reading is yours here", while `where am I` says "in the Amazon's launch".
- Lying alongside the Raven in the launch, `come aboard` is refused: "You are aboard already, on the quarterdeck." (Seen on 57f1f5a9; not tried on the trunk.) From lying off, `come alongside the Raven` puts me aboard; I did not try it from alongside.

## Not played

- A boat under sail; the quay by boat.
- A browser without WebGL2; a real graphics card; a window on a real screen; a phone.
- The picture given to a model (`--picture`), whose default this commit changes too.
- Guns firing, smoke, and a ship close alongside.
