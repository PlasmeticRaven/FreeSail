# Verdict 15: the views from her deck and by the orbit (b6c63574, read on the stage f53a35fc)

I took what is seen. Linux, 4 cores, Chromium drawing by software. No agent program was started; nothing was changed but this file.

The branch has moved past what you named, to 64381aa2 (the deck underfoot, and a name). I read those three commits' changes and tried one of them; this verdict is of the stage.

## The result

**FAIL, on one must.** The geometry is right: every ship, the land and the horizon stand where the world has them, at each glass, and the page's controls all do what is said and all lead back. But **the words tell a model that a ship is in the picture when the picture has nothing of her**, and "focused on" can hand it a full frame of its own ship's planking. No other must; three shoulds, six mays.

## MUST

### 1. "The one other ship ... is in the picture", and she is not

`inFrame` (`client/painter.js`) asks only whether the middle of a ship lies inside the camera's angle. Nothing asks whether she can be seen. `_about` (`freesail/ui/painter.py`) then says it to the model as a fact, and the caption says "looking at a frigate".

I drew each picture twice, with the ship and without her, and counted the pixels that differ.

**Hidden by her own side.** A frigate about 1,500 m off, asked by `from_deck` and `focused_on`, the glass chosen by the game (20 times), a light heel, at eight places round each hull:

| The hull she is looked at from | Places of eight with nothing of her in the picture | What fills it |
|---|---|---|
| xebec, merchant xebec | 3 each: abaft the beam and astern | the bulwark of the raised stern |
| polacre of war | 2: abaft the beam, both near astern | the bulwark of her stern |
| tartane | 2: right ahead and right astern | the mast's foot and the stern |
| lugger | 1: nearly astern (under 50 pixels of her) | the taffrail |
| frigate, razee, 74, three-decker, cutter, smack, topsail schooner, corvette | none | |

The words were "is in the picture" for every one. **The game's own frigate does it too when she heels:** at 7 degrees, a frigate 159 degrees on the larboard side, 20 times: plank from edge to edge under a strip of sky.

**Beyond what the eye on deck has.** The lookout aloft has a sail at 13 miles (23.9 km). From the deck through the 20-times glass the picture has not one pixel of her; from the orbit, one, by a shade. Both say she is in it. At 9.7 miles she is some 50 pixels, fainter than one part in forty; a model would find nothing.

A model has no other way to know. It is told what to journal, and it would journal a ship it did not see, or doubt its eyes. The count is right when nothing hides her: in seven pictures among four or five ships it agreed with the pixels each time.

*What a mend might ask, none tried:* whether she left a mark in the picture (she can be drawn alone and compared, as I did, at the cost of a second drawing), and words for the other case: "her own side hides it", "too far to be made out from the deck". The eye already goes up on the poop for a ship abaft the beam, but only where the hull has a roundhouse: on the xebec, the polacre of war, the tartane, the lugger and the frigate `deckStand` gives the same place with `poop` as without (MEASURED).

## SHOULD

1. **The picture says how many ships are drawn, and not how many are in sight.** With eight in sight the words were "Of the 5 other ships drawn about her": five is the world's cap (`CREWED_CAP` 3 and 2 held over). A model reads it as all there are. Say "of the 8 in sight, the 5 nearest are drawn". TRIED.
2. **The caption does not say the eye looks up or down.** Turned 80 degrees up, or 59 down with nothing but deck in view, the page still says "looking ahead". SEEN.
3. **From the deck the words do not say where the others lie.** The orbit says where to stand for more; the deck says only how many it has. A station that cannot turn its head would be served by "one more lies 135 degrees on the larboard side", which it may already know by bearing. READ and SEEN.

## MAY

1. "The one other ship drawn about her, is in the picture" has a comma too many.
2. "`\` returns to leeward" stands over the panel while the deck is up, where it looks ahead again.
3. With the browser's drawing lost while on deck, today's view is drawn, rightly; but `[` and `]` then turn the hidden deck and not the view shown (`client/app.js`, the keys ask `glView.on` and not whether it is lost). It all comes back when the drawing does.
4. Both xebecs and the polacre of war: looking abeam from the middle of the deck, the bulwark covers the sea for most of the frame. Their hulls are drawn so; it is the same cause as part of the must.
5. On the smack the eye stands right over the boom, which fills the foreground ahead and astern; on the cutter and the schooners it hangs just overhead. It is inside nothing.
6. The 20-times glass has a field of 2.4 degrees by 4.2 as a picture. That is a true 20 times, but wider than a real glass of that power would likely show (JUDGEMENT; I have no source). The page's round tube is nearer the thing.

## Your seven points

**1. Is it where it truly is? Yes. MEASURED.** I worked the place of each ship in the picture from the world's positions by a pinhole camera of my own and compared:

| Ship at | Glass | Middle, across: worked / drawn | Her waterline: worked / drawn |
|---|---|---|---|
| 1,432 m, 43 degrees | eye, 8, 20 | 531 / 531; 472 / 472; 512 / 511 | 378 / 378; 400 / 400; 438 / 439 |
| 1,542 m, on the other side | the same | 552 / 548; 635 / 603; 628 / 549 | 378 / 377; 399 / 398; 434 / 434 |
| 3,932 m | the same | 531 / 531; 469 / 468; 503 / 503 | 376 / 376; 384 / 384; 398 / 398 |

In the second row she lies nearly broadside, so the middle of what is drawn (her bowsprit and boom among it) is not the middle of her hull; all of it lies within her length.
- *The glass magnifies truly:* her height in pixels is what 8 and 20 times should give, within a twelfth (her mast's height was my round figure).
- *The horizon* stands where the eye's height puts it, level when she heels, and hides the hull of a far ship by the amount it should.
- *The land:* at 30 places along the coast by Cartagena, the skyline worked from the chart's own ground had the same hills and gaps at the same bearings. The drawn hills stand somewhat higher than my working in places, half a degree at the most: the view reads the finer heights and I read the coarser. I leave that as it is; it is the old coast, not this commit's.
- *The eye:* I looked ahead, abeam and astern from all 21 ships. It stands on a deck, clear of every mast, between 2.3 m above the water (the cutter) and 9.6 m (the three-decker). The boats I did not draw.

**2. What is served: nothing the station could not have, that I found.** A sail five miles off through the glass shows her two masts where the words say "a sail"; the lookout's own order "make her out" says "a brig" at that distance too. Past that, at seven miles, the glass still shows her masts faintly where the lookout says it "makes out nothing more"; I would not hold it for that. No flag is drawn before her colours are made out. By night a frigate four cables off is a dim shape; one a mile off is not in sight and not drawn. The names in the words are the lookout's.

**3. The words of how many:** the must, and the first and third shoulds. "From 110 degrees it would have 2" was true when I stood there.

**4. The page's controls: as the builder says. TRIED:** the button in and out, from the orbit and from the fixed view, each back as it was; dragged to straight up and the 20-times glass taken up there, and back by `\`, by a double-click and by the button; a point by `]`; `&deck=1`; the browser's drawing lost and restored on deck. No error on the page. Today's view opens as before, with no deck button, and turns by its keys. Looking down 59 degrees I saw whole deck on the stage and at 64381aa2 alike, so I did not see the fault that commit mends.

**5. `tests/test_ship_gl_scene.py` on the stage:** 6 passed, with no person's settings. So the builder's reading holds here. `tests/test_picture_gl.py` and `tests/test_ship_gl_frame.py`: 38 passed.

**6. The cost here, by software alone. MEASURED.** A picture: 1.1 to 1.7 s, up to 3.1 s for the first and 2.8 s in one blowing hard; 33 to 234 KB. A frame of the page: the orbit 104 ms, the deck 112 ms, the 20-times glass 26 ms. The deck costs a frame no more than the orbit does. I did not count tokens.

**7. What was not said.** From the deck none of her own faces is left out for facing away (`uInside`), and each spar is as thick as it is: both only while on deck. A picture too large to serve is drawn smaller and not refused, in the orbit's pictures only. I found nothing changed in today's view.

## Not checked

A graphics card; a picture for a model in a seaway (my worlds had none; the page's game had); a boat's deck; the director; marks looked at through the glass, but for one seen in the builder's test; the token count; the whole suite.
