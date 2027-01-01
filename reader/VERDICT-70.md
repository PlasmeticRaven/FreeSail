# VERDICT-70: e345b199, the ships' guns, piece A

`claude/ships-guns`, read whole against the trunk it stands on (93a9cc9c). 1 January 2027, Python 3.11.18, Linux, Chromium drawing by software. "Tried" means drawn by the painter or at the live page.

**PASS on e345b199c06f95bc7099057deb419f18af0d3474.** No must.

## 1. The owner's rule: what a stranger tells
- **The picture (TRIED):** a French frigate under British colours, beam on, at 120, 300, 800, 1,450 and 1,600 m, by the eye and the glass. Her open ports are dark behind the muzzles and no carriage is seen through them. What red there is stands on her forecastle over the rail, a few points of it. So red carriages do not betray her at any distance where her flag would not be doubted already.
- **The data:** `carriages` is served to 1,500 m and not at 1,600. Nothing else of what is served of her differs from the trunk. Through a glass of eight a carriage's cheek at 1,500 m is as large as at 190 to the eye, so the distance is fair **while there is something to see**.
- **A should:** it is served with her ports shut too, when nobody outside could see a carriage in a port. One who reads the page's data then learns whether a stranger under false colours had her guns of a navy, from a mile off and with nothing open. Serve it where a port is open or a gun stands on an open deck.
- No word of it in any reading, order or log: I found no reader of it but the drawing.

## 2. True to the game (TRIED)
- **The frigate through a fight at the page:** secured, cast loose, run out, fired, run in, loading. All forty guns drawn in the state served at every look, and her lids open with them. A gun fired comes in 2.1 m.
- **The 74** secured and run out, the three-decker, the xebec and the schooner with her pivot: each gun on its deck.
- **Nothing through her side:** by its own test over every armed ship and every state, and I saw none.

## 3. The look
I like it, from the deck above all: the long guns, the carronades on their slides, the pivot and the swivels are the things themselves. By night they are dark, the red a little strong for the hour.
- The 74's quarterdeck gun that fires over the rail stands on a carriage as tall as a man's chest. Its height is the file's, and the flat plate hid it.
- A launch lying by a ship under bare poles is within her hull (8 m from her middle), as on the trunk; the view from it then shows her guns from inside, which look worse for being solid.

## 4. The cost (milliseconds a frame, by software, the trunk beside it)
| | Trunk | Here |
|---|---|---|
| Alone, from off her | 34 | 40 |
| Alone, from her deck | 52 | 64 |
| Five frigates drawn near, from off her | 60 | 66 |
| The same, from her deck | 79 | 88 |

A fleet is as usable as it was. Alone it costs a sixth to a fifth more by software; a graphics card was not measured.

## 5. What it might have broken
The ship's drawing, the boat's view and the smoke: none that I saw, and no error at the page.

## The tests changed, by name
**Each passed:** `test_ship_gl_depth` (judges what is laid, its bound as it was), `test_ships_in_sight` (one field more, and the exact list still exact), `test_bill_marines_and_flag`, `test_hull_brig`, `test_hull_frigate` and `test_hull_cutter` (the word set aside with the other things only drawn, and in the cutter's said set by set), `test_parity`.

**Run here:** the guns, the carriages, the ships in sight, the parity, the bill, the depths, the rounds and the boat, slow ones in: 176 passed.

**Not checked:** older saves (the door's reader's); a graphics card; a gun thrown down, but by its own picture; the roll in a sea; the whole suite.

Probes: `reader/probes/p71/`.
