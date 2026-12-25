# Verdict 15b: the views from her deck at 64381aa2 (stage 4ae8034a), a delta on verdict 15

Verdict 15 was sent before the change of stage reached me. It was read and measured on f53a35fc, which has 89744bb3. This is the three commits above that, on `claude/trial-7`. `client/painter.js`, `client/projection.js`, `client/app.js` and `freesail/ui/painter.py` are the same in both stages, so what verdict 15 says of them stands.

## The result

**FAIL still, on the must of verdict 15 and nothing else.** The three commits pass. I asked the xebec again on the new stage: of eight ships round her, three are said to be in the picture with nothing of them in it, as before.

## The near-plane cut holds. TRIED, in a browser, by picture

I drew the view from the deck of all 21 rigged ships, on both stages, looking ahead, to each side and astern, and down by 25, 50 and 80 degrees: 252 pictures on each stage, by the painter's own page in Chromium.

- **Old stage: the deck was missing underfoot.** 52 of the 252 differ by more than one part in a hundred. On both xebecs, looking down over the side at 50 degrees, **the sea was drawn where the deck is**, over half the picture. On the 64, the razee, the 74 and the three-decker the gun deck below was seen through the quarterdeck.
- **New stage: whole deck in each of those.** I looked through the pictures ahead at 50 and 80 degrees down, and at the other three ways at 50, for all 21 ships. No hole, no sea inside a rail, and no face drawn over what stands before it. The 25-degree pictures, and 80 degrees to the sides and astern, I compared by number and did not all look at.
- **The new test finds the old fault:** put into the old stage, whose drawing code is the old, it fails, naming the bilander and the brig among others; on the new it passes.

**A correction to verdict 15.** I wrote there that I looked down and saw whole deck on the old stage, and so had not seen the fault. I had looked ahead only, from the frigate, where it does not show. The fault was there, and on that stage it would have been a second must.

**The boats** cannot be asked: "She is not drawn: a boat under oars, with no rig to draw". Verdict 15 lists them as not drawn by me; they are not drawn by the game.

**What the near plane still leaves out, by design:** nothing within 0.3 m of the eye is drawn, and within 2 m through the glass (`DECK_NEAR_M`). READ. I saw nothing wrong come of it.

## The names

aa46f79d and 64381aa2: a view from the deck is called "what is seen from her deck, ..." in its book and at a door that shows no pictures, where it was "the ship seen from from her deck". READ, not played at a door.

## Tests, on 4ae8034a

- `tests/test_ship_gl_ships.py`: 8 of 9 passed at first. The ninth, the time of a picture with twelve ships, took 6.7 s against its bound of 5 while four other browsers of mine were drawing. Run alone it passed.
- `tests/test_picture_gl.py`, `tests/test_ship_gl_frame.py` and `tests/test_ship_gl_scene.py`: 44 passed.

## Not checked

A graphics card, on which a depth may round otherwise than here; the poop's view by picture (the test looks from it); a hull heeled or in a seaway looking down; and what verdict 15 lists.
