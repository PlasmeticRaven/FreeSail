# The new view as the default: f508a86d

**PASS.** No must.

Played on f508a86d from `python -m freesail` and the harbour, in a headless Chromium at 1366 by 768, on a machine with four processors and no graphics card (WebGL2 drawn by the processor). Python 3.11.18. My own settings file and saves; no model seated, no door opened, no file of the game changed. Scripts and pictures: `scripts/newview/`.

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

## Not played

- A browser without WebGL2; a real graphics card; a window on a real screen; a phone.
- The picture given to a model (`--picture`), whose default this commit changes too.
- Guns firing, smoke, and a ship close alongside.
