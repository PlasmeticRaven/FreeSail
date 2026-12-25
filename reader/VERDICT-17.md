# Verdict 17: who is in the picture (5660f36b, on the stage 843457a5)

Read on **Python 3.11.18**, the game's own, with no graphics card: Chromium draws by software here. Compared with 64381aa2, by my own pictures: each drawn with a ship and without her, and the pixels counted. 5660f36b is mine; the commit above it (8e9a2144) is not read.

## The result

**FAIL still, on the same must, now much smaller.** The words no longer ask only where a ship lies, and in ten of the eleven hidden cases that failed before, and for the sail too far off, they are right. But they are still wrong in three ways, each shown below by a picture. All three are small. My three shoulds are built.

## MUST: the words and the picture still part, in three places

### 1. Plain in the picture, and denied

A frigate 830 m off, the 20-times glass turned two degrees to one side of her: **her stern, boom and spanker fill the left edge of the frame, 115 pixels wide and 457 high, 38,410 pixels.** The words: "The one other ship in sight is not in the picture. She lies 43 degrees from the bow to starboard." The picture is captioned as looking 45 degrees.

`whatIsSeen` looks for a mark only of those whose *middle* is within the camera's angle (`inFrame`, `client/painter.js`). A ship whose middle is just outside is never tried. The code already works out the box each ship takes of the frame (`boxOf`); that box, and not her middle, says who should be tried. I have not tried the change.

It needs no odd pose: any near ship at the edge, by the glass. With `focused_on` it does not come, since she is in the middle.

### 2. Said to be there, and she is not

The lugger, looking at a frigate nearly astern by `focused_on`, 20 times. The frame is her own taffrail and a strip of sky, as in verdict 15. **The words say she is in the picture.** She leaves 49 pixels of 8 levels or more, and they are hairlines: the seams between the planks of the drawn hull let a thread of her through. No eye would find a frigate there.

It is one of the 56 pictures of this kind I made. It passes by nine pixels over the bound.

### 3. The wrong thing is blamed

A cutter hidden behind a 74, by the naked eye: "1 lies that way and cannot be seen: **this ship's own side or gear is in the way**". It is the other ship that hides her. The third drawing takes away the player's ship and all the other ships together, so whatever hid her, the words blame the first. "Behind another ship" is a thing a captain would act on.

## Was the old must closed? Mostly. TRIED

Eight places round each of seven hulls, a frigate some 1,500 m off, looked at by `focused_on`:

| Hull | Nothing of her drawn, before | Said rightly now |
|---|---|---|
| xebec, merchant xebec | 3 each | all 6 |
| polacre of war | 2 | both |
| tartane | 2 | both |
| lugger | 1 | **no** (2 above) |
| frigate, cutter | none | none |

The other 45 are said to be in the picture, and are: from some 46,000 to 200,000 pixels each. The sail at 13 miles is now "not in the picture; she lies that way and cannot be made out in it, so far off", from the deck by eye and by glass and from the orbit. That is true.

## The edge of the mark. TRIED

40 pixels of 8 levels or more. A frigate, near the middle of the frame:

| Seen by | Miles off | Her pixels | Greatest difference | Said |
|---|---|---|---|---|
| the eye | 1.6 | 43 | 103 | in it |
| the eye | **1.9** | **35** | **89** | **"cannot be made out in it, so far off"** |
| the eye | 2.4 | 20 | 70 | the same |
| 8 times | 5.9 | 78 | 18 | in it |
| 8 times | 7.0 | 9 | 10 | not |
| 20 times | **7.0** | **133** | **14** | **in it** |
| 20 times | 8.1 | 24 | 9 | not |

**SHOULD 1: the count takes no heed of how strong the mark is.** At 1.9 miles by the naked eye she is a small dark speck five pixels wide and twelve high on a pale sky, and I found her at once in the whole picture. She is refused. At 7 miles by the strong glass she is a ghost, fourteen levels in 255, which I found only by enlarging it; and she is allowed. Adding up the differences, in place of counting the pixels over a line, would set the two right way round. Or, for the speck, a third kind of word: "a speck, too small to make out". "So far off" of a ship under two miles away reads oddly beside a lookout who names her rig at four.

The lookout's own sail hull down with only her upper sails showing falls under "not", rightly. A frigate looked at past the mainmast is in it, and plainly is. By night a frigate four to seven cables off is in it, and can be seen.

## SHOULD 2: twelve ships come near the ten seconds. MEASURED

The painter gives up at 10 s, and the picture is lost. Fourteen ships in sight in a cluster, twelve drawn, this machine otherwise idle:

| The picture | 64381aa2 | Now |
|---|---|---|
| from the deck, the first (with the browser's start) | 9.1 s | 12.8 s |
| from the deck, again | 3.7 s | **8.5 s** |
| from the orbit | 3.8 s | 6.6 s |
| from the deck, 8 times | 3.6 s | 4.1 s |

Ships that overlap in the frame are each drawn away one by one. A slower machine, or this one with something else to do, loses the picture altogether, and the game is held meanwhile. No test asks it: the test of twelve ships is of the other picture. Give the counting a bound of its own, and where it runs out say only how many lie that way.

With one ship, 1.4 to 2.5 s, for 1.1 to 1.7 before.

## The rest of what you asked

- **The three shoulds of verdict 15 are built.** "Of the 14 other ships in sight, the 12 nearest are drawn, and 8 are in the picture"; from the deck, "Others lie 27 degrees from the bow to starboard, ..."; and the page says "looking ahead, 59° down". SEEN.
- **The second drawing does not touch the first.** Three pictures, from the deck, from the orbit and by the glass, drawn by the old stage and by the new: not one pixel differs by 8 levels. The picture is copied out before the second drawing is made (READ).
- **MAY:** "Of the 2 other ships in sight, 2 are in the picture" would read better as "both".

## Tests, Python 3.11

`tests/test_picture_gl.py`, `test_ship_gl_frame.py`, `test_ship_gl_scene.py` and `test_ship_gl_ships.py`, slow tests in: 59 passed.

## Not checked

A graphics card; a seaway; the director; 8e9a2144; the other fourteen hulls by the eight places; whether a server's machine is slower than this one.
