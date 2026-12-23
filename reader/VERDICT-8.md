PASS WITH FINDINGS: 7b9e1395, more ships drawn in the new view. No must, three shoulds, four mays.

Read at 7b9e1395 beside its parent e09eddae; Linux, Python 3.13, 4 cores. "In sight" below means ships really in the lookout's sight, some or all of them awake at full detail. No model was seated. OBSERVED unless I say INFERRED.

## The findings

1. **SHOULD: give the model's picture a bound of its own.** The picture does not follow the player's setting. It follows the scenario's cap, plus two. With a cap of 12 and twelve ships in sight it takes 1.85 s here, past the owner's 1.5 s, where the parent took 0.90. The player cannot bring it down: `freesail/ui/painter.py` (189 and 200) passes no number. The simplest cure is to keep the picture at four, as it was; more than four is the owner's to choose, on the times below.
2. **SHOULD: a test that the page draws more than four.** I put the page's own four back in `client/scene.js`, and all 7 tests of `test_ship_gl_ships.py` passed. That four is what the owner took out.
3. **SHOULD: a test that the setting reaches what is served.** With the driver told to pass over the setting altogether, everything I ran still passed. See part 5.
4. **MAY:** say in the harbour's words that the number is for the player's view, and not for a picture given to a model.
5. **MAY:** the empty box says "all at full detail". It is a count and no choice of ships: the nearest that many are drawn, awake or asleep. "As many as at full detail" would be true.
6. **MAY:** at night with twelve ships near, the shader's 16 lamps and 48 glows may run out, and the farther ships' lights go undrawn. INFERRED from `client/shipgl.js`; it was 16 with four ships too.
7. **MAY:** measure the picture with ships in sight in the budget's test. It has none today.

## 1. The view does not move the game: PASS

I ran the same seed with the page served every third tick, and with nothing served. I compared every ship's place at every tick, whether she was awake, our own heading and heel, and the digest of each log.

| Ships in sight | Awake | The setting | Against nothing served |
|---|---|---|---|
| 4 | 3 | empty, 9 | the same |
| 6 | 4 | empty, 0, 3 | the same |
| 12 | 12 | empty, 3 | the same |

- 75 ticks each. With the ships asleep, 100 to 120 ticks, and every one of empty, 0, 3 and more than there are: the same.
- `most_at_full_detail` only reads. Its sum, the cap and two more, is what `switch` allows, and none under a cap of nought. `stationed: always` lifts the distance and not the cap, so the sum holds there too (by reading).

## 2. What is served, and to whom: PASS, but for finding 1

- Fourteen ships from 0.6 to 11.8 miles: all served, nearest first, each key her own.
- No field beyond the exact tables the tests hold (`SERVED`, `DRAWN`), in any of the fourteen or their drawings. No id in what is served. No name, since the lookout had made out none.
- A ship out of the lookout's sight is not served: the list is still cut from the lookout's own, and each ship goes through the same code as the first four did.
- **The model's picture:** that it does not follow the player's setting is right, I think. What a model sees should not hang on a knob for the speed of the player's screen. That it has no bound of its own is not.

## 3. The setting: PASS

- A file from before the setting reads as it stood. The gate's build (a945f8c2) also reads a new file with the setting in it, and passes it over, so going back is safe.
- Refused in words: a number under nought, a part number, words, true, a list, infinity.
- **Under four:** the words say "Empty: as many as the game may sail man by man at once, and never fewer than four". The floor is said of the empty box only, and the code does that: 0, 2 and 3 are taken as said.
- In the browser the harbour keeps a 7, gives it to the driver at once, and shows it again.

## 4. The cost, on a software renderer

**These are the figures of SwiftShader on four cores, and not of the owner's card.** They compare old with new; they do not tell the owner's times.

The model's picture, the median of the first three, in the page:

| In sight, and the cap | Old, 4 drawn | New |
|---|---|---|
| none | | 0.66 s |
| 6, cap 4 | 0.88 s | 1.17 s, 6 drawn |
| 9, cap 7 | | 1.38 s, 9 drawn |
| 12, cap 12 | 0.90 s | **1.85 s**, 12 drawn |

- **Does the budget's test pass with six in sight? Yes,** at the usual cap and at 4. With twelve in sight it passes at the usual cap, where five are drawn. At a cap of 12 it **fails**: 1.85, 2.03 and 1.93 s.
- **The painter's browser may be a software renderer on the owner's machine too.** It is started headless with nothing said of the graphics (`painter.py`, 393 to 405), so I cannot tell whether it uses the card there. If it does not, these times are nearer the owner's than they look.
- A quiet machine of the cloud may be slower than this one, so six is not far inside.

The live page:

| In sight, and the cap | | A frame | A frame after a new snapshot |
|---|---|---|---|
| 6, cap 4 | old, 4 drawn | 67 ms | not measured rightly |
| 6, cap 4 | new, 6 drawn | 72 ms | not measured rightly |
| 12, cap 12 | old, 4 drawn | 65 ms | 116 ms |
| 12, cap 12 | new, 12 drawn | 91 ms | 231 ms |

- **Carried fault 256 with twelve: no worse here.** At sixty times both stayed within about a game minute of the game over 18 s, and neither grew.
- With the page's own processor slowed five times, the old was up to 59 ticks behind and the new up to 79. 18 s is too short to say whether that grows.
- But each new snapshot costs the page twice what it did, so a slow machine will reach fault 256's edge sooner with twelve. INFERRED. The setting is the player's way out of it.
- What the game pays agrees with the ships session's figures: 7 to 9 ms and 243 to 329 KB a snapshot, against 5 ms and 190 KB. (Two of the old tree's readings came out at 43 and 53 ms. I did not look into why.)

## 5. The tests

- **What the two fours protected:** the page's cost, and the picture's. On the page the setting now does it, by the player's choice. For the picture nothing does (finding 1).
- **Nothing is weakened.** The old test of "the nearest four" now asks for the number by the cap, the floor, the setting, the order, and the drawing under the same limit.

| Planted | Result |
|---|---|
| the floor of four gone | caught |
| the snapshot passes over the number it is given | caught |
| the drawing's door back at four | caught |
| the two hulls over the cap left out | caught |
| **the page's own four put back** | **passed** |
| **the driver passes over the setting** | **passed** |
| **the drawing's route passes over the setting** | **passed**: a ship past the world's own number would be served and never drawn |
| **no redraw as the setting is kept** | **passed** |

- The first four against `test_ships_in_sight` and `test_settings`; the fifth against `test_ship_gl_ships`; the last three against that, `test_server`, and the harbour's tests of the view's parts and of a new game.
- One browser test would close all four: six ships in sight, the setting at 6 and then 2, and the page asked how many it drew.
- **Run clean:** `test_ships_in_sight` and `test_settings` (93), `test_ship_gl_ships` (7), the harbour's test of the view's parts in the browser (1). All passed.

## Not checked

The whole suite, Windows, a real graphics card, the stage's merge (3d704e64), the scenario the owner played, and a real model's seat.

---

# The commit on top, b9b7f6f1: PASS WITH FINDINGS. No must, one should, no may.

Read at b9b7f6f1, one commit on 7b9e1395. The must and the two shoulds held over from above are met. OBSERVED unless I say otherwise.

**SHOULD: one of the new words is not true of the picture most games give.** The harbour now says "A picture given to a model has the nearest four, whatever is set here." That is so of the new picture (`--picture webgl`). The default is the plain one, and it draws no other ship at all: I had it painted with six ships in sight, and she stands alone in it. "A picture given to a model never has more than the nearest four" is true of both. Only the words need changing.

## 1. My four faults that passed: all four are caught now

| Planted | Result |
|---|---|
| the page's own four put back | caught |
| the driver passes over the setting | caught |
| the drawing's route passes over the setting | caught |
| no redraw as the setting is kept | caught |
| the picture's snapshot without its bound | caught |
| the picture's bound at six | caught |

The first four by the new browser test, the last two by the new picture's test. The new browser test waits up to a minute for each count, so it fails after a minute and not at once; that is fair.

## 2. The picture's time: back under the budget

Twelve ships in sight, all awake, a cap of 12. A software renderer's figures, not the owner's card's:

| | Drawn | The first three, median | All six |
|---|---|---|---|
| the parent, e09eddae | 4 | 0.95 s | 0.91 to 1.03 |
| 7b9e1395 | 12 | **2.07 s** | 1.96 to 2.20 |
| b9b7f6f1 | 4 | 0.92 s | 0.89 to 0.96 |

The budget's own test, with those twelve ships put into it, passes; at 7b9e1395 it failed.

## 3. The page the owner looks at still draws them all

Six in sight at a cap of 4: six drawn. Twelve at a cap of 12: twelve drawn. A frame took 77 and 93 to 97 ms, about as before.

## 4. The other changed words

The empty box, "as many as at full detail": true, as a count. There are never fewer than four, as the longer words beside it say.

## 5. The bound is on what the painter is handed

- With twelve in sight and the player's number at twelve, the page is served twelve. The painter is handed four ships and four drawings, for the ship's view and the chart's.
- **The fifth ship on is still in what the painter is handed, in one other way:** the lookout's own report of the strangers, which goes with every snapshot: her key, her bearing, the distance as he judges it, and what he has made out. That is older than both commits, and the chart draws from it. It is not her true place nor her drawing, and a model at a station has the same report from its own readings. A model gets the painted picture and not this data. I count it no fault.

## What I ran, and did not

- **Run clean:** `test_picture_gl` (14), and the harbour's two browser tests of the view's setting (2). All passed.
- **Not checked:** the whole suite, Windows, a real card, the stage's merge (7966d8b5), and a real model's seat.
