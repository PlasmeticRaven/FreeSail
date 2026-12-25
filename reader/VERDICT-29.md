# Verdict 29: the view's join of the seven (6e810da1)

Read on Python 3.11.18, Linux, 4 cores, Chromium drawing by software: no graphics card, no Windows. Compared with the trunk at 10afb4b7.

**Of the seven I had read none before.** All seven are read here for the first time. 907a22c6 with e2854094 under it I passed as verdict 28; it is on the trunk and I did not read it again.

## The result

**PASS for 6e810da1.** No must. One should, of one line. One new test is known to fail by the moment, and is not to go onto the trunk as it stands (below); the lead has ruled on it already.

## (a) The join (READ, git's own joining of every merge laid beside what was committed)

- **The merges hold what the pieces hold.** I had git join each of the twelve merges afresh. Nine come out as committed, to the letter. In the other three the only differences are the conflicts named: `projection.js` (both constants kept), `conftest.py` (both names kept) and `shipgl.js` twice.
- **`world`** is the boat's, whole. **`place`** is the pilots', whole. **`onEye`** is 284's, whole, its comment alone reworded for the deck. Nothing in them is no piece's.
- **What is the join's own** is one test (her boat from an eye aboard) and one folded comment. Both are named in the report.

## (b) The seven (TRIED)

I broke each piece in a copy of the join and ran its own tests:

| Piece | My breakage | Told of |
|---|---|---|
| 256, the present | the line not asked after a slow drawing; every snapshot drawn; her track let go with a snapshot | yes; yes; yes |
| 260, the sea aboard another | no sea lent; the waves begun afresh at a change of ship | yes; yes |
| 254, the lugs | swung about the upright as before | yes |
| 246, the xebec | the yard's foot not lifted; the seams left open; the band laid at the wale's depth | yes; yes; yes |
| 86, the bows | the bowsprit back on the stem head; the head closed level | yes; yes |
| 253, her boat | at the ship's heave; drawn by the file and not by her place | yes; yes |
| 284, past the eye | the depth held at the eye; the hotfix's term | yes; yes |

**By my own trials besides:**

- *260:* one game sailed twice, the view going from ship to ship and back, asked for its snapshots and never asked. Logs, places and saves are the same (but for `sail_salt`, which differs between any two games). Aboard the brig she is served a roll and a heave of her own, where the trunk serves nothing.
- *254, 246, 86:* the lugger, the xebec and the polacre by the old page and the new. The lugs hang to leeward of their masts, the xebec has her beak and boomkin, and the polacre's four head stays come down to her bowsprit.

## (c) 284, d4720be3 over 7a04c070 (TRIED)

I made an exact drawing of my own, the depth worked out at every pixel, and held both to it: six ships, eight ways round, on deck and in the orbit with the wheel right in, 42 million pixels of each.

- **On deck** the two differ from each other in 18 pixels.
- **In the orbit** d4720be3 alone is wrong in 4,731 and the hotfix alone in 564. Nearly all of the 4,731 are two views of the xebec. **So in my sample it is the worse of the two,** where the builder's, much wider, has it far the better. The gain is where a spar stands against the eye, and none of my views had one so.
- **What is said of its fault is true.** On the xebec her yard is half covered along its length by its sail's edge, and nothing else is amiss. Beside the exact drawing I could see it; alone, with the eye a metre or two from a yard, I should take it for a thinner yard. No player would call it a fault.

## (d) The ship files (TRIED)

- `tools/gen_ships.py` run on the join writes **every ship file as committed, to the byte**, the two xebecs' among them.
- **Nothing under `freesail/physics/` is changed.**
- `schema.py` has two new optional lines of points, `head_top_m` and `head_spar_m`, empty where a file gives none, and no other file does. Nothing of the game reads either: the client draws them, and `viewer_ships.py` names them to be served. The guard on who may read a hull's shape now takes its list from the schema, so it covers them and any key to come.
- One old key changes its meaning for the xebecs alone: `head_m`, which held her beak's upper edge, is its underside now, as the schema always had it. Its only readers are the client's.

## (e) The picture's time (TRIED)

On a quiet machine, by the pace test's own scene, median of three:

| | the whole, as the test has it | of it the page's own drawing and telling |
|---|---|---|
| the join | 3.2 s | 2.9 s |
| the trunk | 2.9 and 2.6 s | 2.5 and 2.3 s |

So I see the same rise, some 15 to 20%, and not the same nearness: here it is well inside the 5. **The rise is the page's. The nearness is the machine's:** the very same page takes 3.2 s on mine and 4.2 to 4.7 on the ships session's, without a card on either. The limit holds both together, and nine tenths of what it holds is drawing by software.

## (f) The tests

- **On the whole join:** the files of the seven and those they touch, slow ones in, two workers: 325 and 1,883 passed, none failed, one skipped (the pace test, which I ran alone). `tests/test_ship_gl_plates.py` ran whole here, none skipped.
- **Changed tests of others** (READ): `test_ship_gl.py`'s two pages that hear nothing or hear late now hold back the worker's messages where they held back the socket's; that is where the page takes them now, and the page still opens or fails by the same words. `test_hull_form.py` and `test_profiles.py` ask all they asked, of ten keys for eight. `test_ships_in_sight.py` has the two keys served. `browser_probe.py` hears the same frames at the worker.
- **`test_view_geometry.py`** gives up what the owner's rulings changed: the frame no longer holds a place for a boat sent away (B-7), and the polacres and xebecs leave the table of bows drawn otherwise than filed, for tests of the line their files give. I found no other claim dropped.

## SHOULD: while her boat tows in a seaway, her spars' shadows are laid by the boat's float (TRIED)

`shadowPass` in `client/shipgl.js` gives the sun's map the boat's float (`uAfloat`) for everything it draws. Her spars are laid in that map as quads marked upright, "so that the map's program takes them as they are" (`rodQuads`); and since 253, upright means afloat. So every mast's and yard's shadow is lifted and tilted by the water's slope at the boat, and slides against the spar that casts it as each wave passes. Her sails and her hull are right.

It is slight: with a frigate under bare poles before a sea of two and a half metres, up to 1,800 pixels of a picture move, some pixels each way. No test looks for it. With no boat in tow, or a flat sea, nothing is wrong.

**Least mend,** before the quads are drawn: `gl.uniform4f(gl.getUniformLocation(sp, "uAfloat"), 0, 0, 0, 0);`. Tried in a copy: the shadows come back to their spars.

## The test that fails by the moment (TRIED)

`tests/test_page_present.py::test_a_page_slow_to_draw_keeps_to_the_present[plain]`. **The ships session's account is right: the page is right, and the test is not.** It passed in my run of the file. I then moved its hold through one drawing's length, in eight steps:

| the held moment's drawing begun, ms after the hold | 33 | 219 | 398 | 576 | 794 | 1,044 | 1,140 | 1,331 |
|---|---|---|---|---|---|---|---|---|
| the test | fails | fails | fails | fails | passes | passes | passes | passes |

At all eight the page draws the held moment once, by the first drawing begun after the hold, within one drawing (1,500 ms), and has nothing more to draw. The test looks only at drawings begun later than half a drawing (750 ms) after the hold. Where the drawing in hand ends before that, it finds none. So it fails about one time in two, on any machine. I read the mended test when its hash is named.

## What I did not check

Windows and a card; the pace of the page by hand; the plain view beyond its tests; the whole suite; a game with a real model; the bows of the polacre close to, but by the tests; the sea when the first ship is lost, but by the builder's test.
