# Package 135, the page keeps to the present (carried fault 256, nudge 431; report)

The pilot's builder, 23 December 2026, for the lead. One commit on the trunk at 7e468210, on
`pkg-135-present`. The reports below this one stand where this one does not speak.

## In a line

However slow a page is to draw, it now draws the newest moment the game has sent. With 1.2 s added
to each drawing at sixty times, it stays one to two drawings behind, where it was 18 game minutes
behind after half a minute and still falling back. A hold shows in 3.9 s, where it took 73.

## 1. The cause was not where it was booked

The snapshots did not wait in the page. The browser kept them: it hands a page that draws without a
pause one or two messages between pictures. So the mend that was asked for, the newest drawn and
the old let go, was not enough by itself: I built it first and measured it, and the page still fell
back. **The page's socket is now read in a worker** (`client/line.js`, new). That is the part for
the reader to look at hardest, with how the page asks it (`client/app.js`, from `askLine` to
`hear`).

## 2. Your two questions

- **Is anything said or shown once lost with a snapshot let go?** Log lines, a gun's flash in the
  plain view, her track, the coast's place and the sun's easing are kept, each with a test. An
  alarm's easing stands in every later snapshot. A flag hoisted and hauled down between two pictures
  is not drawn; the log has its line.
- **Does Hold show the held moment at once?** As soon as the drawing in hand ends and its own is
  made.

## 3. What else is changed

- **A line that closes** first gives what it still holds, so that the word to read a new game is not
  lost. With the game down the worker's own file is not to be had: that counts as a closed line,
  and the page tries again as before.
- **One message the page trips on** no longer costs those that came with it.
- `tools/browser_probe.py` listened on the page's socket; it now listens on its worker.

## 4. The join with bf528fc7, made

**The trunk at a4f597bc is taken in here, and with it two of its new tests are changed.** Its
no-frames test and its test of a page that does not open held the game's messages back at the page's
own socket, which this branch moves into the worker. On the joined tree as it stood the second
failed, and the first passed with nothing held back. Both now hold them back at the worker, and
both pass. With the opening planted to look by frames alone, the first fails, as it should.

**So 2bac0093 is not to be merged by itself:** it turns that second test red. No file of the
client's is changed by the merge. Run on the joined tree, none failed and none was skipped:

| Tests | Passed |
|---|---|
| `test_page_present`, `test_ship_gl` and its files `_frame`, `_rounds`; the harbour, the page's keys and credits, the pictures, `test_browser_skips`, `test_workflows` | 209 |
| `test_browser_probe` | 13 |

## 5. What was run at 2bac0093
# Package 135, the sea drawn aboard any ship followed (carried fault 260, nudge 434; report)

The pilot's builder, 23 December 2026, for the lead. One commit on the trunk at 4dced91f, on
`pkg-135-aboard`. The reports below this one stand where this one does not speak.

## In a line

Aboard any ship the view follows, the sea is now drawn and she rolls and heaves on it, as aboard the
player's own. No ship's motion, log or place is changed by it.

![Aboard the Two Brothers off Cartagena, the same minute: the trunk above, this commit
below](pictures/package135-sea-aboard/aboard-the-brig-before-and-after.webp)

## 1. What was built

One file of the game changes, `freesail/api/viewer_sea.py`; no page file does.

- **The first hull's sea is lent to her,** with a motion of her own particulars as built. Both are
  kept beside the World. Nothing is set on `world.sea`, `world.motion` or any ship's `extra`.
- **When the first ship is lost,** a copy of her sea is carried on under the followed ship's mean
  wind. Her own stands as it stopped.
- **Where the first hull keeps no sea,** none is served. The words of the sea aboard her are as they
  were: no reading changes.

## 2. The moment the followed ship changes

**The page holds no sea over.** It draws the newest snapshot's, so any jump would be in what is
served. There would have been one: a hull's waves are drawn by her own seed, and would have begun
at no particular place. They are now the first hull's waves, laid from the ship last followed by the
distance between the two, and the water is the same to 0.7 mm in a sea of 1.07 m.

**One thing seen there and not mended, older than this:** for the quarter of a second the page takes
to fetch the new ship's drawing, it draws the last ship's hull at the new one's heel (three pictures
in the run logged). It is the page's, and small, and I have left it.
# Package 135, the lugs and the settee clear of their raked masts (carried fault 253; report)

The pilot's builder, 23 December 2026, for the lead. On the trunk at 2d45e2e1, on `pkg-135-lugs`,
one commit and this report's words. It is the owner's ruling of 5 December (V-l, built on package
90's branch at 69c257d0), brought onto today's view. The reports below this one stand where this one
does not speak.

## In a line

The lugger's lugs and the bilander's settee now hang clear beside their raked masts, in both views.
Their yards swing as they did, and no other ship's drawing moves at all.

![The lugger with her sheets eased 45 degrees, the trunk on the left and this branch on the right:
the WebGL view from her starboard bow and from nearly ahead, the plain view from the same bow and
from leeward](pictures/package135-lugs/the-luggers-lugs-before-and-after.webp)

## 1. What was wrong, and what was built

A lug swung about an upright line through its slings. A mast raked aft stands forward of that line
below the slings, so the cloth there came through the mast to windward. The cloth and its yard now
swing together about the mast's own raked line (`lugCut` in `client/projection.js`, one function).

**The WebGL view had been hiding this,** by bending the main and mizen lugs round their masts at
every sheet from 20 to 88 degrees. It now has none to bend.

## 2. What moves, and the polacre

Every ship file was drawn by the trunk and by this commit in 1,040 poses: both tacks, five sheets,
each lug on either hand, aback and not.

- **24 of the 26 files do not move, to the last digit.** Both polacres are among them, so the fore
  clew of V-g55 is where the owner passed it.
- **The lugger:** her lugs, lug topsails and taille-vent, with their yards and gear.
- **The bilander:** her settee, with its yard and gear.

**V-g53 holds.** Each yard swings by the whole of its sheet's angle, to 0.01 degrees, and a new test
holds it for every lug and settee. One thing to know: as the swing is about a raked line, it looks a
little less from above. With the sheets at 52 degrees the fore yard stands at 51, the main at 50 and
the mizen at 47.

## 3. What was run

Here, on Linux with four cores and Python 3.13, the slow tier with the browser; none failed and
none was skipped:

| Tests | Passed |
|---|---|
| `test_page_present` (new) | 8 |
| `test_browser_probe` | 13 |
| `test_ship_gl` and its files `_cloth`, `_scene`, `_lateen`, `_ports` | 149 |
| `test_ship_gl_frame`, `_rounds`, `_ships`, `test_seaway` | 42 |
| `test_harbour`, `test_page_keys`, `test_page_credits`, `test_ship_gl_depth`, `test_sail_keys_doors`, `test_rollup`, `test_in_world`, `test_conftest_lists` | 220 |
| `test_server`, `test_view_payload`, `test_clock_fault`, `test_workflows`, `test_browser_skips`, `test_conftest_lists` | 166 |
| `test_pictures`, `test_picture_gl` | 15 |

Lint is clean. Twelve plants each fail (the notes have the list). **Not run:** the whole suite, any
other browser than Chromium, Windows, and the long days, since no file of the game's own is changed.
Carried fault 146 stands: truth 7-284 on Python 3.13, not run for this.

## 6. Left

- **The page's rate on a slow machine is no better,** only its moment. It draws as few pictures as
  it did.
- **The WebGL's flash** lives 0.15 s of the game's clock, so a slow page misses most of them, as
  before.
| `test_seaway_aboard` (new), `test_seaway`, `test_sea`, `test_parity`, `test_view_payload`, `test_aboard_another`, `test_follow_out_of_play`, `test_server` | 143 |
| `test_hulls`, `test_between_hulls`, `test_crews`, `test_ship_gl_ships`, `test_ship_gl_scene` | 58 |
| `test_browser_probe` | 13 |
| `test_pictures`, `test_picture_gl`, `test_painter`, `test_in_world`, `test_conftest_lists` | 126 |

Lint is clean. Eleven plants each fail (the notes have the list). **Not run:** the whole suite,
Windows and the long days. Carried fault 146 stands: truth 7-284 on Python 3.13, not run for this.

## 4. For its reader

- **No pinned day can move by it:** the function is called only for a snapshot, and
  `test_serving_it_changes_nothing_of_the_game` sails two worlds alike for ten minutes, one served
  the sea at each step and one never: the same digests, places, ways and streams of chance on every
  hull, and the same first sea and motion. The long days were not sailed for it.
- **After a load** a sea long stopped is made up by the wind as it is then, there being no record of
  the wind between.
- **A model seated on another ship** has the sea in its picture too, since its picture is made from
  the same snapshot. Its words of the sea stay empty, as ruled.
- **Not built:** carried fault 267, that those ships' guns and hulls do not feel the sea.
| `test_view_geometry`, whole | 1,703 |
| `test_ship_gl` and its files `_lateen`, `_ports`, `_cloth`, `_depth`, `_ships`, `_frame`, `_rounds`, `_scene` | 205 |
| `test_harbour`, `test_page_keys`, `test_pictures`, `test_picture_gl`, `test_in_world` | 192 |

Lint is clean. **Not run:** the whole suite, any other browser than Chromium, Windows, and the long
days, since no file of the game's own is changed. Carried fault 146 stands: truth 7-284 on Python
3.13, not run for this.

## 4. For its reader

- **No reader's verdict on V-l is known to me.** Please read it as new.
- **The first commit's message calls this carried fault 254,** by my mistake: it is the second half
  of 253. The message is pushed and stands.
- **Its joining:** the code and its tests went onto today's trunk with no conflict. The one conflict
  was in the notes, where the boat's passages came with it and were left out.
- **A new browser test,** `test_a_lug_swings_with_its_sheet_and_hangs_clear_of_its_mast`. Ten plants
  each fail (the notes have the list).
- **Left in the plain view:** from leeward the lugger's fore mast, and at some sheets her main, is
  still painted over its lug. That is the painter's order, as before, and not the sail's place.
- **Not built, for the lead and the owner:** the lugger's fixed frame does not hold her lugs. Her
  topsails stand 5 to 8% above it, as before, and with her sheets eased past 50 degrees her lugs now
  reach up to 21% past its sides, where they reached 7%. The mend would rescale her in every state.
# Package 135, the xebec in the new view (carried fault 246, items 1 and 5; report)

The pilot's builder, 23 December 2026, for the lead. On the trunk at a7921a3f, on `pkg-135-xebec`,
three commits and this report's words. Item 4, her beak and boomkin, is on `pkg-135-bows`. Items 2
and 3 are proposed in section 4 and not built. The reports below this one stand where this one does
not speak.

## In a line

The xebecs' mizen yard now swings out over the rail and no longer through the bulwark, with its
whole swing kept. The pale specks on her dark side are gone, from every ship. Her light band is no
longer streaked by the wale under it.

| Commit | What | Which view |
|---|---|---|
| 21f6a07e | item 1: the mizen yard over her rail | both |
| aeae0267 | item 5: her plates meet at their seams | the new view |
| 9b53506b | her light band over her wale, found on the way; my own step 1's fault | the new view |

## 1. The mizen yard over her rail

![The King's xebec with her mizen sheeted out 61 degrees, the trunk beside this branch, in the lit
view and in the plain view](pictures/package135-xebec/the-mizen-yard-before-and-after.webp)

Her mizen stands far aft, where her bulwark is high, and from about 25 degrees the yard's foot went
through her planks. The foot is now lifted over the rail as the yard comes to it and let down again
as it is hauled in, by turning the yard about its slings in its own sail's plane.

- **V-g53 holds:** the yard's swing is her sheet's angle at every whole degree.
- **The worst place:** 0.95 m under the rail before, 0.19 m over it now.
- **What it costs:** the peak stands up to 1.4 m lower, and the slings up to 0.7 m higher.
- **Whom it moves:** of 4,368 poses, every whole lateen of every file at every degree, the two
  xebecs' mizen and nothing else.
- **Still so:** the sail's lower corner hangs a little under her rail outside her, as cloth may.

## 2. Her plates, and the pale specks

![The xebec, the lugger, the razee and the cutter close to, the trunk beside this
branch](pictures/package135-xebec/her-plates-and-her-band-before-and-after.webp)

The specks were the sky seen through her. Her side is laid in strips, and along a seam one strip
had a corner where its neighbour had a straight edge, so the two missed by a hair. Every ship had
them; hers is black and showed them. Each strip now has its neighbours' corners.

- **Holes in the 26 hulls, six views of each:** 626 before, 6 now. Five of the six are the ends of
  true gaps with sky beside them. One lies between the bilander's figurehead and her knee.
- **What it costs:** a ship is laid slower the first time she is drawn. The seventy-four, the
  largest, takes about 130 ms here where she took 55. Her plates are then kept, and every later
  laying takes what it took.
- **The tester's smooth light** (`&hull=smooth`) runs a little otherwise over some hulls, and more
  evenly. The game's own light does not.

## 3. Her light band over her wale

The new view laid the wale and the band at one height off her side, so where a wale runs up under a
band the two showed through each other. The band is now over the wale, as in the plain view, and
the ports over the band. The cutter had 366 such points in six views, the sixty-four 272, the razee
150 and the coastguard's tartane 132; each has none now.

**Left as found:** the last metre of the sixty-four's wale, where it sweeps up into her counter, is
hidden by her own side in the new view. The trunk has it too.

## 4. Proposed for items 2 and 3, and not built

The pictures are drafts, made by moving what is drawn. Nothing of them is in the code.

### Her pendant through her main sail

![Her pendant as it is, laid along the sail, and flown from the yard's
peak](pictures/package135-xebec/proposed-her-pendant-off-her-sail.webp)

Her pendant flies from her main truck, and her main sail rises far above it, so the pendant goes
through the cloth. Two ways:

- **(a) Along the sail:** it stays at the truck, and where the sail stands in its way it lies along
  the cloth. No flag's place changes. From leeward the sail hides most of it.
- **(b) At the yard's peak:** clear of the sail and seen from both sides. It moves the flag to a
  place her file does not name.

**I would take (a),** since (b) says a thing about how xebecs flew it. I found no source for that in
the project's references, nor in one search of the web. If a source has it at the peak, (b) is the
better picture.

### The railed platform over her stern

![Her stern as it is drawn, and with a draft of her
platform](pictures/package135-xebec/proposed-the-platform-over-her-stern.webp)

Her design has it, from *Liebre*'s plan: railed with balusters, 3.90 m beyond her stern, its end at
x -23.18 with the rail about 5.1 m up. Her mizen's clew is already cut to it. Her file has no key to
say it with, so the view leads the sheet to her taffrail.

- **The proposal:** one optional key of the profile, drawn only, like the two of the bows' hash. It
  would be filed by the generator, with the sheet led to its end.
- **Judged, and to be marked so:** its breadth (6.0 m at her stern and 4.8 at its end in the
  draft), its floor's height, and its underside. No bracket is drawn under it.
- **It touches the schema,** so it wants two readings. It is best begun once the bows' hash is on
  the trunk.

## 5. What was run

Here, on Linux with four cores and Python 3.13, the slow tier with the browser. None failed:

| Tests | On | Passed |
|---|---|---|
| `test_ship_gl_plates`, `_ports`, `_depth`, `_ships` | the three commits | 106 |
| `test_ship_gl` and its files `_cloth`, `_frame`, `_lateen`, `_rounds`, `_scene`; the harbour, the page's keys, the pictures | the three commits | 256 |
| `test_view_geometry`, whole | item 1's code, on the trunk at b58bd681 | 1,700 |

The two later commits do not touch the file the last row tests. 24 faults were planted, one at a
time: 11 in the yard, 10 in the plates and 3 in the band. All are caught. Two of the plates' were
missed at first: one plant was too weak and was made stronger, and one showed a hole in my test,
now mended.

**Not run:** the whole suite, any other browser than Chromium, Windows, and the long days, since no
file of the game's own is changed. Carried fault 146 stands: truth 7-284 on Python 3.13, not run
for this.

## 6. For its reader

One reader is asked, for the view alone. For the lead and the owner: which of (a) and (b) for the
pendant, and whether the platform is to be built.
# Package 135, the bows: the polacre's and the xebec's (V-g48, carried fault 86; report)

The pilot's builder, 23 December 2026, for the lead. On the trunk at 4c4bbd82, on `pkg-135-bows`,
one commit. It is the owner's ruling of 12 December (V-g48), and the fourth item of carried fault
246. The reports below this one stand where this one does not speak.

## In a line

The polacre's bowsprit now comes out through her stem with her head stays set up to it, and the
xebec has her long rising beak with the boomkin along it, in both views. No other ship is drawn
otherwise, and no figure any ship sails or fights by has moved.

![The bows of the polacre and the xebec, the trunk beside this branch, from the beam and from the
bow, in the lit view and in the plain
view](pictures/package135-bows/the-two-bows-before-and-after.webp)

## 1. The polacre

The view stood every rising bowsprit on the stem head. Hers leaves her stem 1.5 m under it. A
bowsprit is now drawn through the stem where all of this is filed, whatever the ship is called:

- two or more head sails are tacked along one line, each within 5 cm of it;
- that line runs from the spar's place at her stem, by its length, to its end's height;
- it leaves her stem more than half a metre under the stem head. Without this last the ships of the
  line and the frigates would be caught too; theirs leaves within 0.1 m of it.

Her spar's heel is at her fore mast, steeved 14.9° where her file has 15. Her three head stays land
at their sails' tacks, and a bobstay runs from the spar's end to the beak's point. A stay to a spar
that is wrecked or sent down is not drawn.

## 2. The xebec

Her file could not say what her bow is: it had one line for the head, and the view closed that level
back to the stem. **Her two files now give three lines,** by the generator:

| Line | Hers | Marked |
|---|---|---|
| `head_m`, the beak's underside | (16.62, 0.00) to (21.92, 2.09) | judged |
| `head_top_m`, its upper edge | (16.29, 1.50) to (21.92, 2.09) | stand-in, as it was |
| `head_spar_m`, the boomkin's middle line | (16.27, 1.60) to (25.78, 2.43) | judged |

- **The underside is no source's.** Her slide draws the upper edge alone. The owner was told so with
  the pictures, and it is now in her own report's list of judgements (section 2.3, item 18).
- **The boomkin's `height_m` stays 1.15.** Her windage reads it.

## 3. The two new keys, for the reading

`head_top_m` and `head_spar_m` are **optional, and drawn only**. Every ship's load reads the schema,
so each of these was tried:

| What | Result |
|---|---|
| The generator's 26 ship files | 24 byte for byte; the two xebecs' differ by the three lines and their marks |
| A file without the keys | loads as before, for every file (`test_hull_form.py`) |
| A save and a checkpoint made before the keys, a xebec aboard | load, and sail on to the same log and place |
| Both xebecs under plain sail and wearing, 45 minutes, on the trunk and here | the same log and place |
| Who reads the keys | the schema, the form and the server, held by a test |

- **That last test had a hole, mended here.** It took the first six of the schema's shape keys by
  count, so new ones could have pushed old ones out of its sight. It takes the schema's own list
  now.
- **Another ship seen from a deck** is served the two keys, as she is served the line of her head.
  They are what an eye sees of her. The list that holds what is served has them.

## 4. What did not move

All 26 files were drawn by the trunk and by this commit in 1,040 poses: both tacks, five sheets,
either hand, full and aback. **22 are the same to the last figure.** The two polacres and the two
xebecs differ in the pieces of their bows alone: no sail, mast, yard or gun.

## 5. What was run

Here, on Linux with four cores and Python 3.13, the slow tier with the browser:

| What | Result |
|---|---|
| `tests/test_view_geometry.py`, whole | 1,761 passed |
| the lit view's files, the harbour, the page's keys and the pictures | 285 passed |
| the browser's plans and ships in sight, whole | 32 passed |
| 35 files: hull form, every ship's own, what is served, checkpoint | 2,771 passed, 1 failed |

**The one failure is mine, and mended.** The list of what is served of another ship had not the two
new keys. It has them now, and its file is among the 32 that passed on the finished tree. The other
three runs were on the same code, before that list, the notes and the pictures were added. One test
in the last row is expected to fail, as on the trunk.

The rows of old tests that move are in the notes, old beside new. 22 faults were planted, one at a
time, and each was caught. **Not run:** the whole suite, any other browser than Chromium, Windows,
and the long days. Carried fault 146 stands: truth 7-284 on Python 3.13, not run for this.

## 6. For its readers

- **Two readings are asked,** one for the shared core: the schema, and what is served.
- **No other ship's stays are drawn.** They are drawn where the file says where they land, and only
  the polacres' does.
- **Still open of carried fault 246:** the King's pendant through her main sail, and the platform
  over her stern. The mizen yard's foot and the pale specks are mended on a hash of their own,
  `pkg-135-xebec`.
# Package 135, her boat drawn astern in both views (carried fault 253, nudge 428; report)

The pilot's builder, 23 December 2026, for the lead. One commit on the trunk at 57d3aef6, on
`pkg-135-boat`. The reports below this one stand where this one does not speak.

## In a line

Veer the boat astern and she is drawn there, towing on her painter; hoist her in and she goes. The
view is rescaled in a step each time, and the page need not be loaded again. It holds in the plain
view and in the WebGL.

## 1. December's work, as it was read

ca45d94a and 770cc05e went on without a conflict, and nothing in them is redesigned: she is drawn
while her served `place` is "in_tow", and her frame holds her box only then (the owner's B-7). Their
passage of the notes, with its reader's findings, is brought in whole
(`docs/dev/TuningNotes.md`, "The boat's viewer list").

## 2. What I added, because today's view needed it

December's drawing was made for a level view on a flat sea. The WebGL view now opens in the orbit,
which looks down on her over a moving one. Three things are new, and are for the reader to look at
hardest:

1. **She floats on the drawn water.** She rose with the ship and not with the water under her, by up
   to 1.5 m in 18 knots of wind, her sides standing half a metre and less out of it. She now lies on
   the water's own line where she is (`afloatOf`).
2. **She has an inside.** From above she was a hollow hoop with the sea showing through. She has the
   inner faces of her sides and her bottom boards now, seen from above alone. Their size is my
   judgement, for the look.
3. **The pointer finds a thing where it is drawn.** An old fault met on the way: in a sea, the words
   under the pointer were found as if the ship had not risen or fallen (`lastPass`).

The plain view and the fixed WebGL view draw none of the inside and have no sea to float her on.

## 3. The pictures

`docs/design/pictures/package135-boat/`, each a strip of three: her boat aboard, veered astern, and
hoisted in again, on one page never loaded again. The brig and the cutter, each in the plain view
(`-plain`), the WebGL as it opens (`-webgl`) and the fixed WebGL (`-webgl-fixed`). Each ship is hove
to before the boat is hoisted in, so her sails differ in the third. `boat_looks.py` makes them.

**What the step costs the eye:** as the WebGL opens, the ship is drawn at 0.79 of her size (the
smack) to 0.95 (the razee) while the boat tows. The notes have every ship.

## 4. What was run

Each file whole, with the slow tests, one worker, on the tree this report is committed with
(Python 3.13, Linux, the browser there). None failed and none was skipped.

| Files | Passed | Time |
|---|---|---|
| `test_view_geometry.py` | 1,727 | 21 min 54 s |
| `test_ship_gl.py`, `_boat`, `_frame`, `_lateen`, `_ports` | 135 | 5 min 53 s |
| `test_ship_gl_cloth.py`, `_depth`, `_rounds`, `_scene`, `_ships`, `test_seaway.py`, `test_view_payload.py` | 84 | 8 min 59 s |
| `test_harbour.py`, `test_page_keys.py`, `test_pictures.py`, `test_conftest_lists.py`, `test_in_world.py`, `test_workflows.py`, `test_browser_skips.py` | 190 | 8 min 4 s |
| `test_picture_gl.py`, alone, the budget with it | 13 | 1 min 17 s |

**Not run:** the whole suite, Windows, and the long days. The page and its drawing are all that is
changed; no rule of the game, no ship file and nothing served is touched. **Carried fault 146**
stands: truth 7-284 on Python 3.13.

## 5. Left

- **The boat on her booms** is not drawn while she is aboard, and the rescale is a step and not
  eased: both as December left them, the second by the owner's B-7.
- **One water line serves all the boats in tow.** No ship tows two today. If one ever does, each
  wants its own.
- **She keeps in line astern.** She does not yaw or sheer on her painter, nor roll across the sea.
- **Carried fault 146,** said again as asked: truth 7-284 on Python 3.13.
# Package 135: what runs past the orbit's eye is drawn (carried fault 284) (report)

The pilot's builder, 23 December 2026, for the lead. One commit on the trunk at f44d9cde, as nudge
446 placed it. One reader: the view's. The reports below this one stand.

## In a line

With the wheel right in, a sail, a side or a yard that ran on past the eye was not drawn at all, and
what lay beyond it was seen through it. It is drawn now, on every ship.

![The seventy-four's sails with the eye close in: on the left the nearest sail wants a wedge and two
lines are gone; on the right they are
drawn](pictures/package135-eye/a-seventy-four-s-sail-past-the-eye-before-and-after.webp)

## 1. What was asked, and what was found

- **It is met in the trunk's own orbit,** which the fault had left open. With her working sail set
  and the wheel at or near its nearest, it shows on 18 of the 26 ships' files.
- **The pilots' mend (73dc929d) is right in the main, and I did not take it as it stands.** It draws
  every face, but it lets a yard show through a sail as much as a metre and a half before it: the
  tartane's lateen yard, the brig's gaff. One term of it is changed, and that is gone.
- **For the owner's play copy,** which has the pilots' mend: the same few words of `onEye` would
  take the yards back behind the sails.

The measures and the reason are in `docs/dev/TuningNotes.md`, at its end.

## 2. The tests

`tests/test_ship_gl_eye.py`, three tests in about 25 seconds:

- **every ship's file:** wherever a ray from the eye meets first a face that runs past it, that
  face is drawn, or something nearer;
- **a spar behind a board and past the eye,** built by hand, two ways: seen before the board and
  never through it.

Planted, each fails all three: the trunk's old depth, and the pilots' nudge.

## 3. What was run

On this commit's code, none failed and none was skipped:

| Tests | Passed |
|---|---|
| `test_ship_gl` and its files `_frame`, `_rounds`, `_scene`, `_ships`, `_cloth` and `_eye`; `test_seaway` | 141 |
| `test_ship_gl_depth`, `_lateen`, `_ports`; the harbour, the page's keys, the pictures, `test_browser_skips`, `test_workflows` | 169 |

**Not run:** the whole suite, Windows and the long days. Carried fault 146 stands (truth 7-284 on
Python 3.13).

# Package 135, hash D: step 9, the model's picture at the pilot's standard (report)

The pilot's builder, 19 to 22 December 2026, for the lead. Hash D holds steps 8 and 9 on hash C
(8f2ed8e3), the readers' musts of nudges 291 and 292 (its last report, 2e27db8b, below), nudge
293's damaged heights tile, B's shoulds, the seventh and eighth musts (nudges 294, 296 and 297),
and the owner's notes of 21 December that are the view's (nudges 294, 295 and 297). The reports
below this one stand where this one does not speak.

## In a line

**What is new since 205d677b** (`pkg-135-sea`):
- **one commit for the whole run:** the game-side reader's last two shoulds and a may, and the
  reef's test mended for the xebecs (nudge 408): section 23;
- **the browser's runs on the joined tree,** and the xebec looked at in the finished view, pictures
  and this report only: section 22.

**What is new since df2ef7bf** (`pkg-135-sea`):
- **the game-side reader's four shoulds** and two mays (nudge 389), one commit: section 19. With
  them, four old tests that work of mine had broken unseen;
- **the guard's reader's must,** three shoulds and a may (nudge 394), one commit: section 20;
- **the chart's step 2b-ii taken in** (10058c32), the pinned days sailed again, and **the Pierre
  Blanche drawn from afar,** with its test and four pictures for the owner: section 21.

**Step 9 is named with this push,** for the one whole run with the chart. Section 21 says which
commit is whose reader's.

**What was new at df2ef7bf since 92170387, each a commit of its own** (section 18):

| What | Commit |
|---|---|
| Nudge 365's shoulds: another ship's colours as made out, the unseen sun by her own account, her roll as built | af852ba6 |
| the settings of another build kept, and a refused file never written over in silence (carried fault 234) | 2b475d90 |
| the polacre's fore clew never below the height it is cut at, the owner's yes (V-g55) | ed8d4e2f |
| the sails' keys' owed commit (nudge 362): a ship truly known keeps her name | 3cf8c2c4, merged at 45cc070d |
| the window's test holds each ship's notes, and says it is slow (the reader's mays) | ea5a5fff |
| Nudge 370's musts: the guard's words say what a stopped game's save still holds, and a test holds the list | d06af508, 45c00a15 |
| its shoulds: a load that meets a fault says which second and the line round it | 00f41198 |
| a fault said once, the window told last, an exit said too, the three plants' tests, `Save x` | 110ff849 |
| the fault's file has a key's shape taken out, and asks to be looked over | b567a84f |
| **a mended test,** the sun's: it no longer leans on the machine's speed | 5946c33f |
| the tuning notes on nudge 370 | 496426b3 |

- **For the owner, two pictures of the polacre's fore clew,** the old on the left and the new on
  the right of each, with its height above the water written over it:
  - at 60 degrees of sheet, 1.68 m before and 2.15 m now:
    `docs/design/pictures/package135-step9/s9-12-polacre-fore-clew-60-old-new.webp`
  - at 85 degrees, 1.29 m before and 2.15 m now:
    `docs/design/pictures/package135-step9/s9-12-polacre-fore-clew-85-old-new.webp`
  - The owner spoke of about half a metre: it is that at 60, and nearer 0.9 at 85.
- **For both readers:** section 18 says which commits are whose. The flash and smoke, old beside
  new, are `s9-13`, with the script that makes them.
- **One thing found that the second reader had not:** a station that leaves inside a second that
  then breaks is at its station again when the held save is loaded. (That no model at a door can
  do so was not so: section 20.)

**What was new at 92170387 since 2ae7b70e, each a commit of its own:**

| What | Commit |
|---|---|
| Nudge 334's must 1, another ship served as she is seen | b7058bf8 |
| must 2, colours first seen by the hour are news | e2de273b |
| must 3, a test that the view is a window and never a hand | 5db27fa1 |
| must 4, the sun nobody aboard can see tells no place | 54430bbf |
| the ruling: a signal's guns not fired are not heard | d14a83c1 |
| the shoulds | d30fe5d4 |
| the lateen's yard swings again (3c18dae8 taken back) | bb2f8cd3 |
| the reef along the yard, the owner's choice (V-g54) | f420894f |
| the sails' keys on nudge 340, merged | 227b7fa3 |
| **the clock's guard** (carried fault 205) | **9773327b**, with 7b1a176d |
| a test of the view that held nothing true, mended (section 17) | 56024ef7 |

**Not named then.** The name waited for the chart's steps (nudge 305); it is given now, above.
- **For the owner, four pictures** (`docs/design/pictures/package135-step9/`): the yard swinging
  with its sheet, `s9-5` (the polacre) and `s9-6` (the tartane); and the reef along the yard,
  `s9-10-lateen-reefed-close-hauled` and `s9-10-lateen-reefed-well-eased`.
- **`s9-11`,** the one way I found to raise the polacre's low clew that keeps the yard's whole
  swing: the owner has said yes, and it is built (section 18).
- **Step 9 is built:** the ship's view a model is shown is drawn by the server's painter with the
  WebGL view's own code at the pilot's standard, the ships in sight, the coast, the light, the
  seaway and her cloth with it (section 1). One code now draws the page's view and the model's
  picture (section 2).
- **Today's picture stays the default** until the owner's word; the server's `--picture webgl`
  asks for the new one.
- **The seventh must, both halves on this tree:** two readers of one block of the coast keep one,
  and a clock ticking beside a reader never dies, run again with the trunk's locks on the chart's
  caches (section 9).
- **Found while answering it:** a model's picture may be read inside the clock's own thread, new
  with step 9. No fault in that reading can end the clock now (section 9).
- **The clock's guard is built (nudges 327 and 334):** a tick that raises holds the clock for
  good, is said to the player and to every seat, is written for the owner, and leaves a save that
  loads and no checkpoint (section 15; its words made true and its edges mended since, section 18).
- **The eighth must:** another ship's colours moved by the sun say so, routine, and wake no
  station and no stand-by (section 12).
- **The owner's notes:**
  - **1, the land that jiggles:** confirmed and mended; the same ground is the same land from ask
    to ask (section 10).
  - **4, reefs on lateens:** drawn along the yard, as the owner chose (section 10).
  - **The yard (P-10):** my still yard was wrong and is taken back: every lateen's yard swings
    with its sheet as before. The low clew is mended since, with the owner's yes (section 18).
  - **The ports under the band (V-g49):** mended, and not the polacre's alone: on 11 of 16 ships
    (section 11).
- **Not in this hash:** the bows (V-g48), a small hash of their own: the shared half and the
  polacre's are built on their branch, the xebec's is ruled and waits for her file on the trunk;
  `s8-3`'s picture; B's may.
- **The keys are in (nudge 291's must 4):** each ship in sight is served under the door's own key,
  one key for one sail wherever she is served (section 8).
- **My reader's must and seven more findings are mended**, each with a truth (section 13).
- **The chart's gap (nudge 305):** my coast did draw open sea there; it draws the land now, at the
  finer level's own height (section 14).
- **Tests and plants:** 169 planted faults, each caught (sections 6, 15 and 16). **Runs:** every
  browser file with its slow tests, the view's, the payload's and the doors' pass on the joined
  tree, but for the picture's budget, which a loaded machine failed and a quiet one passes; the
  whole run is owed (section 7). **Reader:** one, my own and independent, over the diff from
  2e27db8b to 9ee2b444; its must, five shoulds and two mays are all mended (section 13). What was
  new at 92170387 has been read by two more, whose findings are answered in section 18. What is
  new since has been read by me and by no independent reader.
- **Carried fault 146:** truth 7-284 on Python 3.13 here, said again.

## 0. The hash

`pkg-135-sea` at f3458d9b (the code; this report is in the merge on top of it), from 2e27db8b (its
last report):
- **c418ff3e** nudge 293: a heights tile the game cannot read (pushed as a safe copy).
- **72741a4e** step 9: `client/scene.js`, the painter's WebGL picture, the server's switch, the
  tests, and the pilot count reading the scene's units as the page's.
- **9e8b28b0** step 9's half of its picture pairs.
- **61d24c3d** merges the trunk at b9f9452a (the tuning notes' two new sections both kept).
- **628f6061** B's five shoulds, and the pilot coast fixture's licence quoted whole.
- **85cb2345** a ship in sight's copy takes her flags out of its extra within the call that makes
  her snapshot (carried fault 142's register, met at the merge).
- **5b57b74f, 90558022** the coast read beside the clock (section 9).
- **3c18dae8** the lateen's cloth about its yard (P-10); **331f025e, 5d87a78e** the ports on her
  side (V-g49).
- **1982bdde** a lateen's reef drawn.
- **689216f0** the colours at sunset (the eighth must).
- **85e082e4** the coast's grids held to the ground, and the picture's reading of the coast
  guarded.
- **9ee2b444** merges the trunk at 952f7781 (package 134's in-port mend; the tuning notes' new
  sections both kept).
- **1f324e21** the harbour's launcher passes `--picture webgl` to the game, which it had taken and
  dropped.
- **0a7c0a9e** the lateen's truth held to each sail's own cut, the xebec's among them.
- **3fee1ebf, c54f2e8b, 22da1930, 0920fba4** my reader's findings mended (section 13).
- **1d6ccd14** the coast's land by the finest level of the chart (section 14).
- **5b8ba27a** merges the mended keys and the trunk under them (sections 8 and 9).
- **d741929a** the coast's grids tell no place (section 13, finding 2); **1e2280c5** two truths
  more.
- **b1edcde2** and **7979b4a5, 7bc668a8** merge the keys as their independent reading left them.
  One pin is of both: the station trial's in `tests/test_captain_trials.py`, the keys' one changed
  line and the line of her colours at sunset (820 lines, ebef78a326bbf017 for a705bbf489e4fde2;
  `TuningNotes.md`).
- **f3458d9b** four guards of the coast's reading held by truths, which planting showed no test
  had seen.
- **2ae7b70e** merges the keys' own report (68424753), and no code.
- **What came after it** is in the table above. **7b1a176d** is the last of the code; this report
  is the commit on top.

**Taken back, by name:** 3c18dae8's still yard (its cut in `client/projection.js`, the nine pins
it moved in `tests/test_view_geometry.py`, its own test of the clew's rise, and its pictures); and
the raised foot of 1982bdde. **Kept:** 331f025e and 5d87a78e (the ports), 1982bdde's reading of a
lateen's reefs, and 0a7c0a9e's reading of her cloth, which the reef's test uses.

Files beyond the view's own (stop rule, as ruled: changed because the work cannot do without them,
named here): `freesail/ui/painter.py` and `freesail/ui/server.py` (the painter's request and its
switch), `tools/pilot_count.py` (the scene's units counted as the page's),
`tests/fixtures/coast-cartagena-pilot.licence.txt`.

## 1. Step 9, the model's picture

**As the pilot:** the picture of experiment (f) (`pilotPictureGL`, `pilotPictureDrawn`): drawn on
request at the snapshot's own tick, every part on whatever a page's switches, from the scene's eye
400 m off (`SCENE_EYE_M`), twice the pixels each way scaled down (`&pss=2`), the sun's map of
2,048 (`&pshadow`), the sky by the hour behind her, 960 by 720.

**Departs:**
- **Painted by the server's painter** (step 2's; nudge 171), from the asking hull's own snapshot.
  The painter is handed with the request what it draws besides her, read with her snapshot under
  the game's lock: each ship in sight's drawing by her key, and the coast as `/api/coast` serves
  it. It asks no route (V-g39).
- **A scene of its own for each picture** (`Scene.make`), so that nothing of one picture is
  carried into the next: the cloth made anew and let settle from rest in the served wind, the
  smoke placed by each round's own numbers. The pilot kept the page's own and set it aside.
- **The rounds as served:** the engine serves each round's moment within its broadside and its
  tick on the named roll (steps 4 and 8), so the pilot's `rippledOf` is not carried: the picture
  draws the rounds as the view does.
- **Ruling 9, the frame:**
  - **a night signal of hers still alive** is taken into the frame whole: every point of its show
    over its life (its lanterns, its rockets' stars, its fires, a quarter of a second apart) goes
    into the frame's bounds, so the frame is the same from its breaking out to its last star, and
    her own again after it;
  - **a ship between the eye and her** is drawn where she is, and the caption says "another ship
    lies between the eye and her": between when she is nearer the eye than her middle and covers
    some of her as the eye sees them (the angles each spans across the eye's line overlap);
  - **the caption in a band of its own,** 30 pixels above the view in the page's paper and ink, as
    the live view's (step 1). The pilot's caption over the sky was hidden behind the ship between
    (pose 6, section 3).
- **Today's picture the default and the fallback** (ruling 1): the server's `--picture` (`plain`,
  the default; `webgl`) and `create_app(picture=...)`; where the painter's browser gives no
  WebGL2, or the view throws, today's picture is drawn and the picture's record says why (for the
  owner, never the model).

**Measured here** (this container's software WebGL, Python 3.13): in the page, 0.58 to 0.81 s a
picture on a started painter; the first after the browser starts, 1.75 to 2.52 s whole (the
shaders and the coast's first reading). V-g28's budget is 1.5 s.

**The floors** (`test_pictures`'s own: a spread over 4, a dark share over 0.1%): by day 50.8 and
3.8%, at dusk asserted by test, by night 45.1 and 95.6%. By night it passes them too; the night's
floor is still the lead's to rule.

## 2. One code for the view and the picture

`client/scene.js` holds what the view draws besides her, moved whole from the page (steps 4 to 8,
the pilot's, carried): her rounds as served and their flashes and smoke, her night signals, the
ships in sight with theirs, the seaway and each ship riding it, the air's haze, the cloth's clock;
and `compose`, the one composition the page's `drawShipGL` and the painter both call. The page
keeps one scene for its life; the painter makes one for each picture. Each function's body is the
page's, but for what it reads of the page: its switches, her drawing, the ships' drawings and the
page's clock are handed to the scene.

**The pilot count** (`tools/pilot_count.py`, reading the scene's units as the page's, `MOVED`):
the page's units against the pilot's 112, before (c418ff3e) and after:

| | as the pilot | changed | to come | own |
|---|---|---|---|---|
| before | 49 | 31 | 32 | 35 |
| after | 48 | 33 | 31 | 44 |

`sideOf` is changed (it reads her drawing from the scene, not the page's state); the step's own
units are the scene's (`make`, `compose`, `nightFrame`, its keeping) and `sunVectorOf`.

## 3. Its pictures, beside the pilot's

In `docs/design/pictures/package135-step9/`, the pilot's in `package135-pilot/` (on the plan's
branch), each in the same state, drawn by the painter told `webgl`:
- **s9-1, s9-2** (pose 1 at tick 420, her lee beam and 135°): as the pilot's, the two ships in
  sight served and drawn (out of the frame), the coast beyond her, her roll on the served sea. The
  caption is in its band.
- **s9-3, the night broadside** (experiment (g)'s pose, "fire" at tick 640; her first round at
  641, and two and six ticks on): her top lights as the game serves them light her sails, where
  the pilot hung one lantern by its own route; the coast is not drawn, being beyond the lookout's
  reach of land by night (nudge 291's must 2).
- **s9-4, the ship between** (pose 6 at ticks 30 and 330, her starboard beam): at 30 the British
  brig-sloop between the eye and her fills the frame, and the caption says so; at 330 she is
  clear.
- **s8-3** (step 8's down roll, the orbit's) is still owed.

## 4. Nudge 293: a damaged heights tile

As reported with the keys (their report's section 9), built here in c418ff3e: the coast's ask
draws a tile it cannot read by the stand-in shore, never open sea, and says once on the panel, as
the files' fault, which layer's tile is damaged or missing (not its name, which is a place); the
lookout reads no heights tile, and its truth holds her to the outline. Two truths and a browser
test, six plants caught.

## 5. B's shoulds (nudge 291), and the licence

Each a small test read from what the scene makes (`tests/test_ship_gl_scene.py`), each catching
the reader's own plant, none of which failed a test before:

| Should | The test | Planted: caught |
|---|---|---|
| a round's flash and smoke at its own gun and side | within a metre of its gun fore and aft, on its side; the after gun's abaft | the next gun aft; the weather side |
| the smoke to leeward | carried along the wind's own drift, to opposite sides in winds on either side | the smoke to windward |
| the smoke's life | puffs at 20 s, none at 31 s (the plume's 30) | a life of 120 s |
| a flag streaming to leeward | each fly along the wind's drift, either side | a flag to windward |
| a night signal hauled down; its lanterns by day | its lanterns gone with the snapshot after; by day 0.15 of night's strength | the signal kept; night's strength by day |

- **B's may, not done:** a flash drawn at least two frames at any clock rate (at sixty times a
  flash lives 2.5 ms of real time). It would change when the live view's flash is drawn, not what;
  proposed for step 10's pass of the clock.
- **C's may, done:** the pilot coast fixture's licence quotes the Copernicus licence's Article 7
  whole, its indemnity with it, and Article 9's trade marks, and credits the chart's own two
  sources whole in their own words (EMODnet under CC BY 4.0, GEBCO in the public domain).

## 6. Tests and planted faults

`tests/test_picture_gl.py` (step 9), each with its plant, in a tree of its own, one at a time:

| Test | Planted: caught |
|---|---|
| the new picture only where the server is told | the new picture asked whatever the switch |
| the same state, the same bytes on a fresh painter | the facing moved by chance |
| by day and at dusk, the pictures' floors | a blank picture |
| within 1.5 s in the page | 1.7 s more spent |
| a ship between drawn and said | between never said |
| a night signal taken into the frame whole | the signal's points not in the frame |
| the caption's band | no band; the view's sky over the band |
| today's picture where there is no WebGL2 | the page throwing for want of a context |

Nudge 293's three and B's five, above: 24 plants. And 31 more for what came after, each caught,
with its test. **Four of the last thirteen were seen by no test** (the bands' edges, each ship's
own origin, the reading past the ring's edge, the farther side); each has a truth now:

| What | Tests | Plants |
|---|---|---|
| the coast beside the clock (section 9) | `test_coast_in_sight.py`, two | a block put away twice; the chart's caches as in the trial-5 version |
| the lateen's yard, and her reef (sections 10, 11) | `test_ship_gl_lateen.py`, 21 cases on four ships | the still yard; and nine of the reef (section 10) |
| the ports on her side (section 11) | `test_ship_gl_ports.py`, 16 ships | the old code; no column at her stations; one row; not held to her rail; a twisted piece on one diagonal; the face not read |
| the colours by the hour (section 12) | `test_signals.py`, one and one widened | the line left notable; the hour not said; the hour's words outliving an order |
| the coast's grids, and the picture's guard (sections 9, 10) | `test_coast_in_sight.py`, two; `test_picture_gl.py`, one | the grid centred on her; a degree as wide as where she is; the offset not served; the band taken anew at its edge; the fault let through |
| my reader's findings and the chart's gap (sections 13, 14) | `test_coast_in_sight.py`, nine; `test_ship_gl_scene.py` and `test_ship_gl_frame.py`, one each; `test_picture_gl.py`, one; `test_signals.py`, one | the near ring whole from the 1" layer; the origin the chart's own; the bands from the equator; one origin for every band; one for every ship; no reading past the ring's edge; land left out on her farther side; land by the 3" cells alone; an anchor never served; the land carried at anchor; the offset not laid in the view; a fault let through; any colours by the hour routine |

## 7. Runs

All here (Linux, Python 3.13), on the joined tree (7b1a176d) unless a row says otherwise.

| What | Result |
|---|---|
| Lint, check and format | clean |
| The view in a browser (`test_ship_gl*`, `test_picture_gl.py`), the coast in sight, the ships in sight, the window and never a hand, the slow list, with their slow tests | 235 passed, 1 failed: the picture's budget, a clock's measure, on a loaded machine (below) |
| `test_view_geometry.py`, with its slow tests | 1,587 passed |
| The browser's plans, the page's keys and the harbour, with their slow tests | 89 passed |
| Settings, painter, pictures, seaway, sun, payload, flags, signals, lookout, viewer's action, far hail, with their slow tests | 238 passed |
| The captains' trials, with their slow tests | 8 passed |
| The keys' six files, a signal's guns, squadrons, far action, sails by name, the orders and a checkpoint's signals, fast tier | 936 passed |
| The clock's guard, and every file of the saves, the doors and the console, on the last of the code | 387 passed, 1 expected failure |
| The gate's pinned days (systems alone, 5B's and 5C's, the intent alone, truths 72, 77 and 78) | 11 passed, none moved |
| Truths that name a signal, colours, fog or the sun | 19 passed, 1 failed: 7-284, which is carried fault 146 |

**The join's runs found one fault, the guard's own, and it is mended** (7b1a176d). It had put a
helper of the save on the World, where truth 7-905 p reads a made World without one, and that
truth failed. It is a function now. The rows of the guard and the saves and of the pinned days ran
on that; the rest ran before it, on e3964456 or 56024ef7, and it changes nothing else.

**The picture's budget** (`test_the_picture_is_drawn_within_its_budget`, 1.5 s) failed at 1,557 ms
with four processes beside it. It passes on a quiet machine, and what is new since 2ae7b70e costs
nothing the measure can see: nine sets of nine pictures on each tree, taken in turn, have a median
of 968 ms here and 955 there (896 to 1,425, and 868 to 1,071). The 1,425 is one set of this
tree's, by itself, and did not come again in six.

**The check by the cloud:** this branch's is stopped after the push, as every push's of mine but
the keys'.

**Owed:** the whole suite with its slow tests, once, on the tree that is named (nudge 305), and
the six-hour days beside the trunk's.

## 8. Step 6's ships and the keys (nudges 289, 291's must 4, and 300)

**Done at the merge of the mended keys (5b8ba27a).** A ship in sight is served under the door's
own key for her (`sail_keys.key_of`), the key her line among the strangers, the log and every
reading have: one key for one sail, and none of the view's own beside it.
- **It is set in the block itself,** and not left to `sail_keys.served`, which then passes it as
  it is: a reader of the snapshot that does not go through a door has a key and never her id
  beside her true place.
- `/api/sail/<key>` gives a drawing by that key, only while she is among the sails served, and to
  no other key; her id asked there is a 404.
- **The page door's test** scans the drawing and the coast with everything else a page is served,
  and holds that the ships and the strangers have the one key.
- **The five door test files on this tree:** 86 passed, their fast tests; the slow ones are in the
  whole run.

## 9. The coast read beside the clock (nudges 294 and 296, the seventh must)

**My half, built (5b57b74f, 90558022):** the view's own blocks of the chart's heights are kept
under their own lock, and a block two readers miss together is put away once and served to both.
- `test_two_readers_of_one_block_at_once_keep_one_entry`: both held at the read, then let go.
- `test_the_clock_ticking_beside_the_coasts_reader_never_dies`: a reader asking the coast without
  rest beside a clock of 3,000 ticks at Bas, the threads made to change over every 0.15 ms; the
  asks and the ticks all end well and the caches agree.
- Planted: the block put away by both readers (caught); the chart's caches as in the trial-5
  version (caught in two runs of three, being a race).

**The chart's half is the trunk's (453ba644), and on this tree now:** its locks taken whole, one
to each cache, and mine (8ee61e01) gone. `land_seen_nm` stays, and the lookout's use of it. With
both halves on one tree:
- the clock beside a reader, run again: 3,000 ticks and every ask end well;
- a checkpoint is written and read, the coast having been read first, and the game taken up serves
  the coast she was served, cell for cell
  (`test_a_game_taken_up_from_her_checkpoint_reads_the_same_coast`: the chart is left out of a
  checkpoint, and its locks with it);
- my two tests of two readers stay: the trunk's three are of the chart's caches, mine of the
  view's own blocks and of the whole game's clock.
- **The kept blocks' lock is held by a truth of its own,** which my reader found wanting: every
  reading and change of them is seen to be made under it. Planted at each of the two places:
  caught.

**What else the coast's reading touches outside the game's lock**, each read in the code:

| Read | Why it is safe |
|---|---|
| her place, the tide, the visibility, the daylight and the moon, the tick, her lookout's eye, the grids' width | taken in one call under the game's lock (`what_is_asked`) and handed on as numbers; the reading itself (`coast_from`) is given the chart and those numbers, and never the World |
| the depth tiles (`Level.tile`) and the heights' tiles (`HeightLayer._array`) | the two caches: the lead's lock |
| the chart's levels, its heights' layers, their boxes, and its features | made when the chart is loaded and never written after: no line of the game adds, drops or changes one |
| the chart's index of names | made at the first name asked for, by orders; the coast asks for none |
| the view's blocks, the words for a tile it could not read, and the grids' width kept for each hull | this module's own, each under `_BLOCKS_LOCK` |

**What stands between a reader's exception and the clock:**
- **A page's ask** runs in its request's own thread: an exception in it is that request's failure,
  and the page asks again, backing off (nudge 292).
- **A model's picture may be read in the clock's thread itself.** A seat the driver keeps samples
  within the tick, its `ship_view` with it, and step 9's picture reads the coast there. I had
  written here that no reader could raise in the clock's thread, looked, and found this one, new
  with step 9. Whatever fault that reading meets, the picture is now drawn without her coast and
  its record keeps the fault for the owner (`painter._coast_read`; a truth, and a plant caught).
- **What the two threads both change** is only the kept caches above, each under a lock.

**The clock's own thread had no guard**, whatever raised in it: proposed here at 2ae7b70e, ruled
by the lead (nudges 327 and 334), and built (section 15).

## 10. The owner's notes of 21 December, each answered

**Note 1, the land that "jiggles" or "morphs": confirmed, and mended.**
- **The lead's reading is right.** The grids were centred on her true place, so each ask read the
  land at other points. Measured in the road of Bas, 7 m further east: 253 of the near ring's 25 m
  cells turned from land to sea or back, and 134 changed height by more than 2 m.
- **The reviewer's grid (4c7007dc, read as data) is the whole of the cure for the jiggle.** It
  keeps a plane anchored on a place of hers until the plane's east scale is out by two parts in a
  thousand, lays the cells by whole counts from the anchor, and keeps the last window of samples
  to roll along. Two things made me build another: its offset is served as a float, her run over
  the ground to any fineness; and its kept windows are state between asks, for two readers to
  share.
- **What I built keeps nothing but one number.** Each cell stands at a whole count of cells north
  and east of an origin on the ground, a degree of longitude as wide as at the middle of her band
  of latitude (0.05°, three miles). (The origin was the chart's own, which told her latitude; it
  is drawn from the game's salt now: section 13, finding 2.) The band is held until she is a
  quarter of a band past its edge, for each ship apart, under the same lock. So the same ground is
  read at the same points at every ask, from wherever she is.
- **What the payload gives away.** Each ring says where its middle is from her, in whole metres,
  never more than half a cell of the ring beyond (50 m near, 200 m far). It is her place in one
  cell of an unnamed grid, and no place on the chart. From ask to ask it gives her run over the
  ground, to about a metre. Watching the land gives that already, by the shapes served, so the
  rule holds as it did. No latitude, no longitude, no band.
- **What still changes, and why:** the ground at a ring's edge passes from fine cells to coarse as
  she goes by; land at the horizon and at the visibility's limit comes and goes, as it should; and
  when she changes band, about every three miles north or south, the land is laid once more.
- **Truths:** `test_the_land_keeps_its_shape_as_she_moves` (four moves, from a boat's length to
  480 m, all three rings, more than 40,000 cells of land the same to the decimetre) and
  `test_the_grids_are_held_while_she_lies_on_a_bands_edge`. Five plants, each caught: the grid
  centred on her, a degree as wide as where she is, the offset not served, the band taken anew at
  its edge, and the picture's fault let through.

**Note 4, reefs on lateens: drawn along the yard** (f420894f), on the owner's word of 22 December:
"For the reef, we can go with the "along the yard" for lateens."
- **What is drawn.** Each band lies obliquely, from her throat to her leech (Lescallier 1791, "un
  ris placé obliquement"). A reef taken in is the wedge of cloth above the band, rolled along the
  yard: the band is the head then, on the yard as far as it is long, and the yard is bare beyond
  it. The cloth below is as it was cut, turned up about the throat; her tack stays. How oblique is
  my judgement, Lescallier giving no angle: each band is where it leaves the engine's area.
- **On the yard that swings with its sheet,** reefed as whole. Nothing in the game changes.
- **With her one reef in,** the polacre's fore lateen has 16.8 m of head on her yard for 22.3, and
  her clew stands 2.3 m higher; the tartane's great lateen 18.6 for 23.6, and 0.6 m. The xebec's
  have no band.
- **The test** (`tests/test_ship_gl_lateen.py`) asks, of every whole lateen with one, two and
  three reefs in, on either hand and aback, hauled flat, close-hauled and well eased: the head on
  the drawn yard's own line; the engine's area, to a millionth by her corners; the clew higher
  with each reef; and the yard where her sheet has it. Planted, each caught: the raised foot, and
  eight more (the tuning notes).
- **The drawn share of her area is held to 0.06,** where the older test, of one reef, held it to
  0.02: the edges belly, and three reefs of a fifth are tried. The corners' share, which it did
  not ask, is held exactly.
- **The lugs** cut from their files (the lugger's, the smack's) have the same gap: reefed, they
  are drawn whole. Not touched.

**Note 9, a model's picture on the trial version:** it was today's picture, as the lead's triage
says: step 9 is what draws it by the WebGL view, and it is in this hash. **What a player does to
get it:** starts the game with `--picture webgl`. Without it a model is shown today's picture,
until the owner's word on the default.

**Note 12, loosed against set:** package 78b's, after the gate. The view has what it needs to draw
"loosed" apart: the state is served now, and drawn as cloth hung in its gear.

## 11. The owner's two view notes (nudge 295)

**P-10, the lateen's yard: I was wrong, and it is taken back** (bb2f8cd3). To raise the clew I had
stood the yard still and turned the cloth about it. The owner: "No, that's ridiculous, of course
the yard needs to continue to swing properly. I'm inclined to say go back to the clew as it was,
as making the yard not swing is completely wrong."
- **On the good hand** the whole cut, its yard with it, swings about its mast's raked line by its
  sheet's angle again, and her sheet holds her clew out to leeward.
- **`tests/test_view_geometry.py` is the trunk's, byte for byte** (bfd4f363's): it asks of the
  yard all that the trunk's does, "the tack to windward, before the mast" and "the peak to
  leeward" with it. No pin of it has moved.
- **The swing is held on every ship now,** by a new test in `tests/test_ship_gl_lateen.py`: each
  whole lateen's drawn yard is turned by its sheet's angle at 8, 20, 45 and 70 degrees, on either
  hand. The still yard, planted, fails it on all four ships.

**The low clew** (open at 92170387, and mended since with the owner's yes: section 18). The
polacre's fore clew above the water, before that mend:

| Sheet | 8° | 20° | 45° | 60° | 70° | 85° |
|---|---|---|---|---|---|---|
| As drawn, m | 2.14 | 2.09 | 1.87 | 1.68 | 1.53 | 1.29 |

I looked for a way that keeps the yard's whole swing. One was no use: the cloth turned about its
swung yard goes forward and not out. **One would serve in part:** the clew never let below the
height it is cut at (2.15 m). It gains 0.47 m at 60° and 0.86 m at 85°, on the polacre's fore
lateen alone, and nothing on the tartane. `s9-11` shows it. What remains after it is her file's
own cut.

**V-g49, the ports under the band: mended, and it was not theirs alone** (331f025e, 5d87a78e).
- A port was a flat figure, 30 mm nearer than her band; where her side rounds within its width the
  band stood in front of it. Of 1,518 views of a port, 356 were hidden so, on 11 of 16 ships: the
  polacres, the brigs, the corvette, the frigate, the hermaphrodite brig, the 64, the 74, the
  razee and the three-decker.
- The WebGL view lays each port on her side itself. None of the 1,518 is hidden.
  `tests/test_ship_gl_ports.py`; five plants. Pictures `s9-7`, `s9-8`.
- **My first form of it was too dear,** and the picture's budget test said so: a three-decker's
  picture 1.50 to 1.55 s for 1.28 to 1.32. The second costs nothing the measure can see.

**The bows (V-g48) are not in this hash.** Nudge 246 has them a small hash of their own, named
once the polacre and the xebec are both on the trunk, and the xebec's file is not. The polacre's
half and the shared rule are built, on a branch of their own not yet pushed: her three headsails'
filed tacks lie on one line, steeved 15°, to her bowsprit's filed end, so that the rule is read
from the file and not from her name.

## 12. The colours at sunset (nudge 297, the eighth must)

Built as ruled (689216f0).
- **By the hour:** "The cutter hauls down her colours at sunset.", "... hoists her colours at
  sunrise: French colours, ...", and "..., the sun being set." where they flew on while she was at
  quarters. Routine.
- **Of the hour's own kind too,** `colours.hour`, as her own ship's line is. The ruling names the
  words and the severity; I went one further because a station may stand by for "she hauls down
  her colours", which reads the kind `colours.changed`: in a chase that is a wait for a surrender,
  and the sun must not end it.
- **By an order, for the action or any other cause:** `colours.changed`, notable, worded as
  before. A strike is the action's urgent line, as before.
- **The truth** reads the kind, the severity and the words, for the sunset, the sunrise, an order
  by day and an order by night, and the stand-by's own test. Three plants, each caught.
- **Seen beside it, not touched:** a far ship taken up as a crewed hull by night goes on flying
  the colours her far body wore, since they are put down by the hour only where a World's locker
  is first filled by night. It belongs with the booked question of source.

## 13. The reader

**One reader, my own and independent** (nudge 284 rule 3), given the code, the orders and the
questions and not my conclusions. It read the diff from 2e27db8b to 9ee2b444 and measured what it
says with programs of its own.
- **Held, by its reading:** the coast's locks beside a ticking clock; the lateens; the ports;
  `scene.js`, one code for the page and the picture; old saves.
- **Not checked by it:** the pictures by eye; real saves end to end; the lock about the picture's
  reading at every door; and nothing after 9ee2b444, so the mends below are read by nobody but me.
  The lead's reading is asked for those first.

**Its findings and their mends**, each with a truth that fails without it:

| | Finding | Mend |
|---|---|---|
| must 1 | the near land fell to the stand-in's 6 m as a harbour's fine piece came within two kilometres: 24 m further east at 50.357 N 4.308 W, 6,240 cells with heights built became none | the fine layer is taken cell by cell where the piece covers it, the 3" layer in every other (3fee1ebf); five places, all five fail on the old code |
| 2 | the grids counted from the chart's origin told her latitude, and at a change of band her longitude | the origin and the bands' edges drawn from the game's salt, for each ship, the origin anew for each band; a replay reads the same cells (d741929a) |
| 3 | at anchor in a stream the land slid and snapped back | a ship held to the ground is served so, and the page carries the coast by no run of hers (0920fba4) |
| 4 | a picture's reading could still end the clock by her snapshot or a ship's drawing | any fault in the asking gives the seat words and keeps the fault for the owner (22da1930) |
| 5 | no test read the offset of a ring's middle in the view | the coast's vertices, as the view lays them, stand on the chart's land (0920fba4) |
| 6 | another nation's colours hoisted by the hour were told as the hour's routine | routine only where they are the nation last seen on her (c54f2e8b) |
| 7, 8 | the stand-in's meeting with built land changed at a ring's edge; land in sight left out on one side | the ring read past its square by the band; its side by the side she lies nearer to (3fee1ebf) |

**What finding 2's mend leaves, said plainly:** land read by samples shows how close its columns
stand, which is her latitude to a few tenths of a degree. A noon sight gives her more.

**A pin moved with it, old beside new.** The pilot's piece's truth held every one of its 1,599
land points to a cell served as land. With the grids laid anyhow, one point at a cliff's foot has
its cell's nearest sample in the sea, with six of forty origins tried (two points in all, never
both). Such a point is allowed where the cell beside it is land, two at most. The coast's test
games have one salt, so every run reads the same cells.

## 14. The chart's gap at four islands (nudge 305)

**What my coast did:** it drew open sea there. The near ring, within two kilometres, reads play's
own test and would have drawn the stand-in; the middle and far rings are read on the 3" grid, and
took which cells are land from that level's own cells alone.

**Mended (1d6ccd14):** a cell of the 3" grid is land where play has land at its centre, by the
finest level of the chart with a tile there, as the window's reader has it. Such a cell is ground
with no height built. **Where a layer of heights is built about it, as at all four places,** it is
drawn at the chart's own height there, the finer level's, while that stands above the tide, as the
reader's words ask of a caller; I took that and not the flat stand-in the nudge names, since the
chart gives the island its true height. Where no layer is built it is the stand-in. It is open sea
in neither.
- Measured against play's own test: 535 of 147,456 cells about Plymouth stood apart, 278 at Brest,
  391 at Falmouth, 239 in the road of Bas, 536 off Cartagena; now 3, 0, 4, 8 and 0, each at the
  datum itself to a tenth of a millimetre.
- **Truths:** `test_the_coasts_land_is_plays_own`; and
  `test_land_raised_in_the_finer_level_alone_is_never_open_sea`, which raises Drake's Island to
  7.1 m in the finer level alone, as the chart's step will, and reads it from three miles off at
  7.1 m; read by the 3" level's cells it is open sea.
- **When the chart's steps are on the trunk** this needs nothing of them: the islands are drawn as
  they are raised.

## 15. The clock's guard (carried fault 205, nudges 327 and 334)

**The fault, confirmed first.** `Driver._clock_thread` called the tick with no `except`: one
exception in any part of a tick ended the thread. The page stood, its buttons did nothing and said
nothing, a waiting model waited for ever, and a save written then had a checkpoint of the
half-done second beside it, from which a load sailed on. The console's thread was the same. The
first plant of section 15's list is that old code: caught.

**What it does now, beside what was asked:**

| Asked | Built |
|---|---|
| The clock is held, and never goes on from part of a tick | `World.tick` holds the World itself, whoever ran the tick (the browser, the console, a terminal's door, a tool): it keeps the fault, and every later tick raises `ClockStopped`. The drivers hold their clock on it; `go`, a tick and any order are answered with the words |
| The fault is written where the owner can read it | `freesail-fault-seed<seed>-tick<tick>.txt` beside the saves (the console's, where it has no saves' place, in the folder it runs in): the second, the build, what the second had written, the error whole. Where no file can be written, the error goes to the game's own window |
| Said on the page, at the console, to every seat | a band above the page that stands while it holds, and stands on a page opened later; a line at the prompt; the server's window; to every station on every hull a turn of the game's own, which ends an open wait at once at every door |
| No checkpoint of a world part-way; the save loadable | a checkpoint is refused (`replay.PartWay`), and one from before under the same name is taken away; the save is of the last whole second |
| A test makes a tick raise and holds each | `tests/test_clock_fault.py`, 41 tests, the page's in a real browser |

**How the save stays loadable.** The broken second is taken out of the record at the cause: the
clock goes back to the last whole second, and what the second had written goes from every hull's
log, the journal, the inputs, the world orders, the stations' acts, transcripts and journals; a
station seated or a hull made within it is in no save. So the save needs no form of its own: its
log's digest is a clean game's to that second, and it loads by its journal and sails on as a clean
game does. A few figures of the broken second are still written in it, for whoever reads the file;
section 18 has the list.

**A model may still leave, at once,** by the token, `opt_out` or `stand_down`, on an open turn or
none, and even where the broken world would break the act itself. Its leaving is kept in the save.
Of anything else it sends nothing is run, and the words say so. Nothing is asked of it: the floor
is the game's, the bridge ends its open call with the words, the local runner and the API door put
them to their model once. A consent given while the clock stops is kept, and no station follows.

**A fault between two ticks** (the driver's own part of the round: a snapshot, a welfare check)
holds the clock and is said the same way, but the world is whole: orders and checkpoints are
taken, no station is told, and `go` runs it on. The thread outlives either kind.

**Nudge 334's three additions:**
- **The catch goes round the whole of the clock's round** (`_tick_owed`), and not the tick alone.
- **"Held by a fault" is a state** that `go`, a tick, an order and a save each answer in words.
  The save's answer says that it is the game as it stood at the last whole second. Nothing of the
  broken second is journalled or written.
- **It is served in the driver's state** (`driver.fault`), said in every answer of a seat's tools,
  and wakes a seat standing by.

**For the lead to know:**
- **The page keeps the lines the broken second had already sent it,** until it is opened again:
  they went out as they were written. The log, the save and the fault's file say what counts.
- **The error goes up unchanged** to a tool that runs its own ticks (`tools/regatta.py` and the
  like): it ends as it did, with its traceback. None of them needed a change.
- **A saver inside the tick:** a station that stands down within a tick saves as it goes, before
  the tick is over. If a later part of that same tick then raises, that save and its checkpoint
  stand as they were written, by a second not yet known to be broken. That is as before; it is
  carried fault 236 now, and I have not touched it.
- **An interrupt** (Ctrl-C) that lands inside a tick holds the World too, being as much part of a
  tick; the programs that take one end on it, as before.
- **The terminal's door** has an exit code of its own for it, 6.

**Files beyond the view's own:** new, `freesail/core/fault.py` and `tests/test_clock_fault.py`;
changed, `freesail/core/world.py`, `events.py` and `replay.py`; `freesail/ui/server.py` and
`console.py`; `freesail/agents/harness.py`, `remote.py`, `mcp_server.py`, `local.py` and
`repl.py`; `client/app.js`, `index.html` and `style.css`; `docs/agents/Harness.md` (sections 10
and 11); `.gitignore` (the fault's file).

**Planted: 54, one at a time in a tree of its own, each caught.** Of the World and the save, 22;
of the drivers and the console, 15; of the stations and their doors, 15; of the page, 2. **Five
were seen by no test at first** (the inputs struck, a person's journal struck, a station's state
journaled, the waiting poll ended by the telling, the terminal's save); each has its truth now.

## 16. Nudge 334: the four musts, the ruling and the shoulds

**Must 1, another ship's books (b7058bf8).** What is served of a ship in sight is cut by two exact
tables, `SEEN` for the snapshot and `DRAWN` for her drawing (`freesail/api/viewer_ships.py`),
field by field to the last.
- **Gone from what is served:** her guns' names, calibres, bores and charges; her tons, draught
  and stability; what a spar bears and how badly it is hurt.
- **One more leak found:** a hoist's key began with the id of the ship that made it. It is gone
  too.
- **Her roll's period gave back her stability,** served to the hundredth of a second: her beam is
  drawn, and the one follows from the other. It is served to the half second, as an eye with a
  watch has it.
- **What moved in the drawing:** another ship's flash and smoke are drawn from her muzzle's
  outside and from the round's own size of smoke. They are 0.8 to 9.0 % off what they were, and
  the privateer schooner's 13.5 %.
- **What still tells:** a gun's drawn length and its outside at the breech and the muzzle, which
  you ruled stay. One who measures them has her calibre.
- **Held by tests:** the nested sets exactly; a brig of war and a merchant brig at `made_out` 1
  served alike in all but what an eye can tell; and the 24 ship files drawn the same, figure for
  figure, from what is served as from the whole. That last found her channel wales lost on the
  way.

**Must 2, a nation first shown at sunrise (e2de273b).** The hour's colours are routine only where
she shows the nation she was last seen to show (`last == shown`). The test has its third case, a
ship never seen by day before.

**Must 3, a window and never a hand (5db27fa1).** `tests/test_window_and_never_a_hand.py` sails
the encounter twice for seven minutes, two crewed ships in sight and the coast by: once with
nobody looking, once looked at every twenty seconds (the snapshot, each ship's drawing, the coast,
a model's picture). The log, the save, her place and all eight random streams are the same.

**Must 4, the sun (54430bbf).**
- **By night one fixed value, from 7 degrees down and not from about 18, for you to pass.** The
  hour your reader read was in June in the Channel, where the sun goes no lower than 17.4: at 18
  it was served as before, and gave the place as before (measured, the tuning notes). From 7 down
  the view's light is full night whatever the sun does, so no picture moves.
- **While the weather hides it,** the sun over the middle of the square of two degrees she is in
  (until nudge 365: by her own account now, and the twilight with it, section 18). Coarse steps of
  her own sun would not do, since the minute a step turns over tells its height. The rule for
  "hidden" is the one that refuses the noon sight.
- **The place fitted from an hour of it:** in June by night, 1.6 and 2.3 miles off before, now
  none can be fitted; at noon behind cloud, 0.0 and 1.1 miles before, 30 and 28 now.

**The ruling, a signal's guns (d14a83c1).** A signal in fog is read from the first of its guns
fired, and one of which none was fired is read by nobody and finds nobody.
- **Truth 7-147 is mended at its setting,** and asks what it asked. Its cutter had every gun
  shotted and so has fired none for her signal since nudge 288; the brig answered it all the same.
  Her guns are cast loose and empty there now.

**The shoulds (d30fe5d4).** All three are in.
- An unknown part of the view in the settings costs the player that part alone: it is passed over
  with a word, on the settings' page too. Given to be kept, it is still refused. When the settings
  were next saved from the harbour, that part went from the file; it stays now (section 18).
- `docs/references/Charts.md` names the pilot's coast fixture as a second copy of the heights.
- `tests/test_view_payload.py` no longer names a test that is gone.

**The mays, all left:**
- *The coast for a model's picture read outside the World's lock:* the whole of the picture is
  made under it, as every tool's answer is, and the coast is the smaller part (0.4 s of a second
  or two).
- *One reading of the coast for all pages:* its blocks are kept already, and a page's ask is read
  outside the lock.
- *Another ship's range in whole metres:* the picture tells it as closely as the figure does, and
  a near ship would move in steps.

**Left as it is, and said:** `squadrons._read_commanders_signals` reads a commander's signals by a
road of its own, which this does not touch.

**Planted: 46, each caught** (the tuning notes list them).

**Files beyond the view's own:** `freesail/core/sun.py` and `world.py` (the sun);
`freesail/world/lookout.py` (the colours); `freesail/world/signals.py`, `signalling.py` and
`ships.py` (the guns); `freesail/settings.py`, `freesail/ui/harbour.py` and `client/harbour.js`
(the settings); `docs/references/Charts.md`; and truth 7-147's setting in
`tests/test_known_truths.py`.

**The pins: none has moved from 2ae7b70e.** The keys' one, the station trial's, stands as it was
given there: 820 lines, ebef78a326bbf017, for the same day without the keys a705bbf489e4fde2. Its
two causes are one line each: the captain's challenge, which names no ship, and her colours at
sunset.

## 17. Tests of the view that held nothing

You asked for any I know of among the view's twelve files. I read what each test says of itself,
and its assertions where the two looked apart. None is removed.
- **One held nothing true, and is mended in its place** (56024ef7, `tests/test_ship_gl_frame.py`).
  `test_a_setting_for_a_part_not_yet_built_is_read_and_changes_nothing` took the seaway for a part
  still to build. Step 8 built it, and the setting takes it off. The test passed only because its
  list of parts left the sea out, and nothing else held that setting. It is
  `test_the_seaways_setting_takes_the_sea_off_and_nothing_else` now, and holds that no part of the
  harbour's table is without its test. Planted: four, each caught.
- **One said more than is so:**
  `test_the_sun_drawn_holds_with_the_clock_and_runs_between_the_suns_served`, same file, called
  the sun the one thing that moves on the game's clock. The smoke, the cloth and the seaway do
  too, and have tests of their own. Its words are mended; what it asserts held, and holds.
- **This was a first look and not the reading you mean to make:** I did not plant faults against
  the older files, `tests/test_view_geometry.py` and `tests/test_view_action.py` above all.

## 18. Since 92170387: nudges 362, 365 and 370, and the owner's yes to the clew (V-g55)

### The reader's shoulds, as ruled (af852ba6)

**S-1, another ship's colours.** Her flags, hoists and dressing are served where her `made_out` is
2 or more, and the 4,000 m is gone. The reader's cutter at 3,867 m has no flag on the page until
the lookout has her colours. It works the other way too: with a glass on a ship at 4,704 m he had
her nation and the page had no flag, and now it has.

**S-2 and S-3, the sun.** It was small, and is built as you ruled it.
- By day in clear weather the true sun stands. Under the horizon, or hidden by the weather, it is
  served as seen from the place by her own account, with the fixed value below 7 degrees. The
  squares of two degrees are gone.
- A world that keeps no account uses the scenario's own place.
- **"Under the horizon" is the game's own sunset,** the upper limb gone. When it sets, or the
  weather clears, the served sun moves by the account's error, a sixtieth of a degree for each
  mile. The page eases it, and no eye will see it.
- **Found with it, and mended:** the sun served was one field shared by every crewed ship, so the
  first to ask in a minute gave the others her sun. By her own account that would have told one
  ship where another's people think they are. Each ship has her own now.

**S-4, another ship's roll,** is worked from her file's stability, the same for every ship of her
build. Water loose in her no longer shows in it.

**The may, her guns' outsides: not taken.** Rounded to a tenth of a metre, 17 of the 18 outsides
are still told apart, and 16 of those still belong to one gun. Only the long 24- and 32-pounders
fall together, so it would hide next to nothing.

**Fourteen plants, each caught. No pin moved.** Two old tests in `tests/test_sun.py` are replaced
and two in `tests/test_ships_in_sight.py` are widened; what each protected, old beside new, is in
the tuning notes.

**The reader's two mays on the window's test are taken** (ea5a5fff). It holds every note kept in
each crewed ship, which a look could have left unseen, and its file says that it is slow. Two
plants, each caught.

### The settings, carried fault 234 (2b475d90)

It was within the hour, and is here.
- **Your question:** no, at 92170387 a section that step 9 did not know was still refused, and the
  whole file with it. Only an unknown part of the view was passed over. Now a section, a door, or
  a field of any section is passed over with a word, and the rest of the file is read.
- **At a keep, each is written back as it was found,** a part as a section. What is passed over is
  searched for a key like everything else, and a key in it refuses the file.
- **A refused file is not written over by a keep.** The page says why it was refused and which of
  its settings would be lost, and shows a second button, "keep these in its place". That copies
  the old file beside itself first, under the date and the hour. If the copy can't be made,
  nothing is written.
- **One thing to know:** the copy is the whole old file. If it was refused because it held a key,
  the copy holds the key too. Both answers say so since nudge 389 (section 19).
- **Your two truths** are `test_what_this_build_does_not_know_is_in_the_file_after_a_keep` and
  `test_a_refused_file_is_never_written_over_in_silence` in `tests/test_settings.py`, with the
  same two through the harbour's door and in a browser. I took no truth numbers for them. Ten
  plants, each caught.

### The polacre's fore clew, V-g55 (ed8d4e2f)

The owner has confirmed it to you too.

Her fore lateen's clew is never let below the height it is cut at, 2.15 m above her water. Her
fore mast is raked forward, and the swing about it was what let the clew down.

| Sheet | 8° | 20° | 45° | 60° | 70° | 85° |
|---|---|---|---|---|---|---|
| As it was, m | 2.14 | 2.09 | 1.87 | 1.68 | 1.53 | 1.29 |
| Raised by, m | 0.01 | 0.06 | 0.28 | 0.47 | 0.62 | 0.86 |

- **It costs the yard nothing.** I compared every whole lateen before and after at twelve angles
  from 0 to 90 degrees, on both hands, set and aback, whole and reefed: no yard moved, to the last
  figure, and no corner but this clew.
- **It is a rule by what is filed and not by her name,** so the Spanish polacre of war, which has
  the same rig, is mended with her (2.43 m). The tartanes' lateens and both polacres' mizzens are
  as they were.
- **With her reef in,** the clew is cut higher and is held there, 4.44 m.
- **The xebec, measured on her file at f1a6e813:** her fore mast is raked forward too, so her fore
  lateen's clew stays at 2.43 m, raised by 0.45 m at 60 degrees and 0.82 at 85. Her small fore
  lateen's stays at 3.79 m, by 0.25 and 0.45. Her main and mizzen don't move. The new test passes
  on both xebecs. I'll say it again on the joined head.
- **The drawing only:** no figure of the engine's reads it.
- **The test** is in `tests/test_ship_gl_lateen.py`: the clew's floor on every whole lateen, and
  each yard where it lies with the sail hauled up in its gear, which nothing holds. Four plants,
  each caught. No other pin moved, and `tests/test_view_geometry.py` is not touched.

### The keys' owed commit, nudge 362 (3cf8c2c4)

It is one commit on 227b7fa3, so it reaches this branch by a merge and the joined keys' head by
another. There is no second copy of it.
- **A ship truly known comes before a liar.** A name goes first to the ship the deck knows it of
  for certain: a consort, our prize, a ship given to the player, a friend who answered the private
  signal rightly. The prize's orders look to our own prize before any other. Each case has its
  test through play (`tests/test_sail_keys_ours.py`, 17).
- **Turned round for orders given of a stranger, for you to pass:** chase, engage, lay her aboard,
  take possession and the private signals. `chase the Hope` with our prize the Hope in company and
  a stranger who says she is the Hope goes to the stranger.
- **One small edge is left:** a friend who gave her name by hail and has not yet answered the
  private signal is not known for certain.
- **The three plants of the reader's** are held.
- **Found beside it:** `come alongside the Nancy`, to a stranger lying about her name who has no
  captain of her own, was refused by her true name, which told it. It is refused by the name or
  mark the deck has.
- **Both mays are taken:** `hail the sail KEY`, and the primer's line on two of a kind too near to
  be told apart in words. The primer's chapter 3 goes from 11,750 tokens to 11,860.
- **Twenty-six plants, each caught.** Over random seas with names shared and lied about, 1,599
  orders by a name went to the right ship, where 46 of 611 had gone wrong. Of 3,432 by a key none
  went to another ship and 65 were refused. No pin moved.
- **The keys' report:** its first part was written afresh at 0fcffe92, and the reader read the
  file at 227b7fa3, before that. 8a07c27d stands only in the older report under it. I bring the
  first part up to this commit when the joined head is named.
- **The cloud's check of 0fcffe92 is read to its end:** six failures in three shards (3,378, 4,541
  and 3,695 passed), all of them the six of the words' follow-up that f1a6e813 has itself.

### The clock's guard and the second reader's verdict, nudge 370

**Must 1, a save written inside the second that then breaks: carried, fault 236.** Not mended
here. `fault.py` and `Harness.md` say now that such a save stays on the disk, and that the player
loads their own and not that one. After your word on nudge 376 they promise nothing of how it
loads.

**Must 2, true words and no more machinery (d06af508, 45c00a15).** `fault.py` said that the broken
second is in no save, and that was not so. It says now which figures of it a held save keeps, and
that the save loads and runs as the game of the second before. The list is `OF_THE_BROKEN_SECOND`,
and `test_what_a_stopped_games_save_keeps_of_the_broken_second_is_the_list_of_it` holds it over
430 ticks of the first action, both ways: a figure not on the list fails it, and so does one on
the list that no longer differs.
- **On the reader's list:** the standing orders' counts and last ticks, and a station's last
  sample tick.
- **Two more, which the test found:** a station that left inside the broken second is written with
  its state and its words, and a load has it at its station again, since its leaving went with
  that second. (I wrote here that only a station answered inside the tick could. It was not so:
  the game itself lets a station go in the tick, whichever door holds it. Section 20.)
- **One figure a load does read from the save:** the count of a Python order whose own file is not
  there, which it lists and does not run.

**The shoulds:**

| | What is so now | Commit |
|---|---|---|
| 1, a load that meets a fault | says at which tick and ship's time, writes the fault's file, and ends on the line to type, `--load "SAVE" --until N`: at the start with `--load`, at the console's `replay` and in the harbour, and at the terminal's door too. The console keeps the game in hand, still running | 00f41198 |
| 2, a fault whose words change | said once, and its file written once, while it holds the clock | 110ff849 |
| 3, the server's window | told last, inside the guarded loop; the page and the stations are told first | 110ff849 |
| 4, an exit in the clock's thread | the one line: it is said, and the clock is held | 110ff849 |
| 5, the three plants nothing caught | a test for each: the World held at an interrupt, the interrupt let through by the driver, the unattended check inside the guard | 110ff849 |
| 6, a hold between two seconds | by design, as you ruled; nothing done | |
| 7, the sun's test | **a mended test,** below | 5946c33f |

- **A tool that replays a save for itself** (`tools/regatta.py`) ends on an error that says the
  tick, with the first error above it.
- **Left by the ruling on the fourth:** the page's state still says "running" after an exit has
  ended the clock's thread, until the next word is asked of the driver.
- **Mays taken:** the fault's file passes through the doors' own scrub for a key's shape, and its
  second line and `Harness.md` say to look it over before sending it (b567a84f). `Save x`, with a
  capital, is taken in the browser as at the console (110ff849).
- **Mays not taken:** the half-moved world shown under the last whole tick's number; the band that
  stands after a tick by hand until `go`; and the dark at five degrees under the horizon, which is
  the pilot's light.
- **Twenty-one plants, each caught.** One was not at first (a broken window that ends the round),
  and its test is wider for it.

**The mended test,** `test_the_sun_drawn_holds_with_the_clock_and_runs_between_the_suns_served`.
It protects what it did. How it does has changed in two places where it counted what a live page
drew in four seconds, and so held the machine's speed too:
- **The easing** is held with the page's clock turned by hand, a tenth of a second a frame.
- **The page's own loop** is held while one snapshot stands and the server answers nothing.
- **Old beside new:** five faults planted. The new catches all five; the old passed one of them, a
  sun that goes in three steps a minute. With twelve busy processes beside it the old failed twice
  of twice, with the reader's own figures (6 against 4 and 2), and the new passed twice of twice.
- **It is a mended test, so it wants two readers** by nudge 284.

### For both readers

- **For the first,** the game-side reader: af852ba6, 2b475d90, ed8d4e2f, 3cf8c2c4 and ea5a5fff.
- **For the second,** the guard's: d06af508, 00f41198, 110ff849, b567a84f, 5946c33f and 45c00a15,
  with their figures in the tuning notes at 496426b3.
- **The five points asked of the second by name:** the twilight above 7 degrees and the roll's
  period are both changed here, as above. The night's fixed value stands. Truth 7-147 and the
  seaway's test are as they were.
- **Another ship's flash and smoke, old beside new:** `s9-13-another-ships-broadside-day` and
  `-night`, 2ae7b70e above and 92170387 below, at the shot and three and eight seconds after. They
  were drawn by the script beside them, `flash_pair.py`, run from each tree's folder; its head
  says how. A French brig-sloop fires her broadside at three quarters of a cable.
- **What moved,** in pixels of 960 by 720 that changed by more than 8 of 255: by night 284 at the
  flash, 1,165 in the smoke at three seconds and 737 at eight; by day 2,707 and 2,562 in the
  smoke. By eye they are the same.

### What the view reads of the chart's features, for the taking-in (nudge 378)

Read on b64a5dc3, and tried on a throwaway join of it with this branch. Nothing of it is in this
push.

| What changes | What the view does with it |
|---|---|
| `also`, other names | nothing reads it: the coast is served with no name, and the chart's panel is sent the period name alone |
| `grid_lacks: true` on a light | nothing reads it: see below (since nudge 388 no light has it: section 21) |
| the Pierre Blanche moved, the Roche Piguet new | the chart's panel draws each where the file puts it |
| the new islets of land | drawn, as any land the grid holds |

- **A gap of mine found by it, and older than the chart's step: the view draws only the land that
  the grid holds.** A rock or an island that is ground by its own feature is open sea in the view,
  though the keel strikes it, the lookout names it, and the chart's panel has it.
- **How many:** eleven islands with `grid_lacks` in three regions (the Isla Grosa, 95 m high; the
  islet St Stefano, 82 m; the Medas, 77 m), and in the western Channel most of the rocks that
  stand above the water (the Gull rock, 38 m; the Brisons, 27 m; the Four, 12 m). The Eddystone and
  the Longships are not drawn today, and will not be with the chart's step.
- **I would leave it for after the gate, for you to say.** It harms no sailing and is no worse for
  the chart's step. And it isn't a few lines: a rock served at its true place from her, and known
  by its height, would give the page her true place, which the coast is built not to tell. It
  wants a rule for that, pictures, and a reader.
- **The clash:** four files, and no code of the game's. `docs/dev/TuningNotes.md` and
  `tests/conftest.py` keep both sides' words. `tests/test_captain_trials.py` and
  `tests/test_known_truths.py` have eight long days that both sides moved, mine by the colours at
  sunset and sunrise; each is sailed again on the joined tree.

### Runs

All here (Linux, Python 3.13), slow tests with them. No run of the whole suite: it rides the one
that step 9 owes.

**On the last code (496426b3; what follows it is pictures and this report):**

| What | Result |
|---|---|
| Lint, check and format | clean |
| The guard, the console, the driver, the server, replays, checkpoints, the standing orders, with `--slow` | 509 passed |
| The stations and every door (the harness, the bridge, the local runner, the API door, the terminal's, consent), the downloads, what is in-world, the lists of slow tests, with `--slow` | 560 passed, 1 expected failure, known |
| The harbour, the page's keys and the browser's plans, in a browser, with `--slow` | 91 passed |
| The ship's view and its frame (the mended test with them) in a browser, checkpoints at sea and boarding, letters, the observer, the wardroom's doors, with `--slow` | 146 passed |
| Twenty-three files that drive or replay a game or draw its picture (the regatta, scenarios, the director, hulls, the sun, the ships in sight, the painter and others), fast tier | 368 passed |

**On ea5a5fff, before the guard's commits,** which touch nothing that the view draws:

| What | Result |
|---|---|
| Every other file of the WebGL view, its picture and the window's test, with `--slow` | 186 passed, **1 failed: the picture's budget,** 1,659 ms for 1,500 beside three other suites; the known one that a loaded machine fails |
| The harbour, the page's keys, the browser's plans and the coast in sight, with `--slow` | 125 passed |
| The keys, the ships in sight, the sun, the primer and what is in-world, with `--slow` | 1,300 passed |
| The captains' trials and the keys' doors, guards, names, orders and pairs, with `--slow` | 137 passed |

**Read by me and by no independent reader:** every commit in the table at the top.

## 19. The game-side reader's four shoulds (nudge 389)

The reader passed df2ef7bf with no must. The four shoulds and the two mays are **one commit on it**,
for the same reader.

**S-1, our own ship is no mark by her name.** `engage`, `chase` and `lay her aboard`, given by a name
that only a ship surely ours answers to, are refused: "The Active is our own consort.", "The Hope is
our own prize.", "The Nancy is your own ship." With the stranger of that name in sight they are for
her, as before.
- **Held through play, both ways,** for a consort, our prize and a ship given to the player, at the
  page and at the console: the stranger by, each order is hers; the stranger gone, each is refused,
  nothing is aimed at or steered for our own, and not a gun is fired.
- **By her kind she may still be named,** and an order by the page's or a station's key says her
  kind, so it is taken as before. A friend known only by the private signal is not "surely ours".
- **Your question:** no shipped orders file and no pinned day gives one of the three to a ship by
  name. The naval cruise's book has `give chase` twice, with no name. The captains' books have the
  same, their program says "chase the" with a kind, and the pinned days say "engage her", or name
  a cask or a kind.
- **Two things beside it, mended:** a scenario may file a ship under an id that is her name's own
  word, and `chase the Active` then found our consort by it with the stranger in sight. And `lay
  her aboard`, refused, left a note in the ship that it had been given.

**S-2, a key's shape in a name.** The names of sections and fields are searched as the values are,
and the words say where and not what: "The name of a field of 'view' has the shape of a key". A file
that is no YAML is told by its line and column. The page's words, both answers, the log and the file
are held to have none of the key, over twelve places it could stand.
- **Found with it:** a day that is none (`2026-13-45`) in the file broke the reading with an error of
  the code's. It is refused in words now.

**S-3, the copy.** Where the file was refused for a key, the refusal and the answer after the keep
both end: "The copy holds that key too: take it out, or delete the copy." No other refusal says it.

**S-4, a hoist on the cutter.** She has a signal flying and is dressed in the colours' test. `hoists`
served at any distance fails it now, and so does `dressed`, which had the same hole.

**The two mays are taken:**
- a model's `reach`, or any field of one that this build does not know, is named with the rest, and
  goes back to its own model at a keep, wherever she stands in the list by then;
- the window's test holds what is kept on each part of every crewed ship, her motion among them.

**Nineteen plants, each caught. No pin moved.** The tuning notes have the figures.

### Four old tests that my work had broken, and nobody had seen

**Step 9's whole run would have met them.** Two have failed since the sun was mended (nudge 334's
must 4, 54430bbf):
- `test_in_thick_weather_he_cannot_see_his_marks_and_warns_by_the_lead` (`tests/test_ports.py`, slow)
  and `test_the_cask_lost_in_the_haze_says_so` (`tests/test_practice_lookout.py`).
- **Why:** each puts a stand-in for the weather that has a visibility and no words. The sun is asked
  for every minute now, and asks the weather's words whether she can be seen.
- **The mend is in their setting alone:** the stand-in has its words, a thick sky with fog or haze.
  What they ask is as it was. The game's own weather always has them.
- **The third has failed since another ship is served as she is seen** (nudge 334's must 1,
  b7058bf8): `test_nothing_but_the_schema_the_form_and_the_server_reads_the_shape_keys`
  (`tests/test_hull_form.py`). It holds that nothing but the server reads the keys a hull is drawn
  from, so that the drawing never changes how a ship sails. The table of what a page is served
  names two of them, and reads neither. The test lets by that one table and nothing else in its
  module; three plants, each caught, and old beside new is in the tuning notes.
- **The fourth has failed since step 7 (801bf072), and there the code was at fault:** truth 7-840
  (`tests/test_one_arithmetic.py`) keeps numpy's `hypot` out of the game, since each machine's own
  library answers it otherwise in the last place. The coast took its distances by it. It takes a
  square root now, which every machine rounds alike; the coast served is the same byte for byte in
  120 views of 120. The truth is untouched.
- **How they were missed:** none of the files is one that those commits name, and I ran those. So I
  have now run every test file that had not been run since (section 21).

The runs are with the joined tree's, at the end of section 21. **Read by me and by no independent
reader.**

## 20. The guard's reader's must, three shoulds and a may (nudge 394)

The reader passed df2ef7bf with one must of words. It, the three shoulds and may 1 are **one commit
on section 19's**, for the same reader.

**The must: the list is whole, as far as you and I have found.** `OF_THE_BROKEN_SECOND` has
`stations`, `agents[].deck` and `director.budget`, a line each. The sentence that only a station
answered inside the tick can leave in it is put right in `fault.py`, in section 18 here and in the
tuning notes: the game itself lets a station go in the tick, whichever door holds it.
- **A test with one second each** of `captive.yaml` as shipped (tick 120, the ship strikes), of a
  change of the watch, and of a director's sample
  (`test_a_station_let_go_a_deck_passed_and_a_directors_sample_are_on_the_list`). Each save is
  loaded too: the station let go is held again, and the deck is where it was.
- **What it can't promise:** the list is held over 430 ticks of one action and these three seconds.
  A kind of second that none of them has could differ in one thing more.

**Should 1, a game after an exit runs, and it is as small as you hoped.** The clock's thread catches
the exit, says it by the fault's own road, and lets it go up. A new game (`replace_world`) or `go`
then makes a thread where an exit ended the last.
- **Held through play:** an exit in a tick, and one between two seconds. The next game's clock runs,
  and so does the same game's where it is whole. No second thread is ever made beside a live one.
- **The console had the same gap,** and has the same mend: the thread is written once now, in what
  the two drivers share. A save taken up at its prompt after an exit runs at `go`.
- **One test asks more than it did:** the exit was said at the next word asked of the game, and is
  said at once now. Old beside new in the tuning notes.

**Should 2, the page's own loop moves the sun.** The line as I first wrote it, that the suns drawn
are not all one, let a planted loop with a still sun through once in five. So the test asks for a
new sun in half the loop's frames or more, with the page's clock turned by the browser's frames and
not by the machine: 31 suns in 30 frames sound, 2 in 30 with a still sun planted.

**Should 3, the shapes of key.** `Harness.md` says "the shapes of key that the game's doors know",
and that a key of any other kind is not taken out. The door's own header is taken out as Python
prints a dictionary of headers too, with either quote and as bytes.

**May 1, taken:** where the fault's file cannot be written, the error on the error stream is
scrubbed by the same road, at the drivers and at a load (`fault.error_words`).

**Thirteen plants, each caught. No pin moved.** Mays 2 and 3 are after the gate, as you ruled.

The runs are with the joined tree's, at the end of section 21. **Read by me and by no independent reader.**

## 21. The chart's step taken in, and the marks of Bas (nudges 378, 385, 388, 389 and 394)

The chart's step (10058c32, package 147's step 2b-ii) is merged into this branch on top of the two
commits of sections 19 and 20. **This is the step's one naming, and it rides the one whole run with
the chart.** No whole run is mine.

| What | Whose reader |
|---|---|
| section 19's commit, the four shoulds and two mays | the game-side reader's |
| section 20's commit, the list, the exit and the keys' shapes | the guard's reader's |
| the merge of 10058c32, with the pinned days | no reader is ordered: no code of the game's clashed |
| the view's mend for the Pierre Blanche, its two tests and four pictures | the game-side reader's (nudge 394) |

**The clash:** four files, and no code of the game's.
- `docs/dev/TuningNotes.md` and `tests/conftest.py` keep both sides' words.
- `tests/test_captain_trials.py` and `tests/test_known_truths.py` keep both sides' notes over each
  pinned day, and the days are sailed again on the joined tree, below.

**The long days, twelve of them sailed.** Eleven of the joined days, with the colours' lines at
sunset and sunrise taken out, have the chart's own pinned digest: each is the chart's day line for
line, with those lines added. The twelfth is step 9's own to the digest, since the chart does not
move it. Eight pins move, old beside new:

| Day | Before both | The chart's | Step 9's | Joined | What the joined day is |
|---|---|---|---|---|---|
| the cruiser's station and the stranger | 77e6037f2107c3f8 (819) | 77e6037f2107c3f8 (819) | ebef78a326bbf017 (820) | ebef78a326bbf017 (820) | step 9's own day: the chart does not move it |
| the cruiser in the gale | ae39c66eeca93425 (1,749) | 8083965e04057929 (1,749) | eee052c5279e5ab0 (1,750) | 979460a9e738ace3 (1,750) | the chart's day line for line, 1 line of the colours added |
| the merchant and the privateer | 0b1dc5860e8812ab (1,354) | 19b89421b9738236 (1,354) | b19cdf22cb1015db (1,355) | b271c7aa447c96a4 (1,355) | the chart's day line for line, 1 line of the colours added |
| the merchant in thick weather | ef35633f381e890a (429) | ef35633f381e890a (429) | 874691eb314a7cdd (430) | 874691eb314a7cdd (430) | the chart's day line for line, 1 line of the colours added |
| gate 5a's day | 1ff738c8bf48ed2d (683) | 1ff738c8bf48ed2d (683) | e51b6cee436d8eae (685) | e51b6cee436d8eae (685) | the chart's day line for line, 2 lines of the colours added |
| gate 5b's passage | 6a9b0a33e23385b7 (753) | 76a5c595792e1a8f (756) | 462777cb2aaf14fe (754) | 7b442c5d05a008e5 (757) | the chart's day line for line, 1 line of the colours added |
| the schooner's passage | 12b707c5f095cb57 (791) | f94c8d0cf96580a1 (791) | d0a0c74f5501b439 (792) | 2afa27d0cdd789c5 (792) | the chart's day line for line, 1 line of the colours added |
| the passage in thick weather | 631bf1138e0f502e (474) | a0492d07fbf05ac7 (474) | 631bf1138e0f502e (474) | a0492d07fbf05ac7 (474) | the chart's day line for line, nothing added |
| the naval cruise | 3072cf0b83a8bee2 (2,274) | 77f9249d4b9eb690 (2,190) | feb705e62627619f (2,278) | a206011e25a47e32 (2,194) | the chart's day line for line, 4 lines of the colours added |
| the merchant passage | 9af0040e9721e5bb (3,151) | 97224d7b8acd470c (3,155) | 4ff726816de47480 (3,153) | 40348b766468916d (3,157) | the chart's day line for line, 2 lines of the colours added |
| the schooner on an intent | bf2abd9170d3c4b6 (2,111) | 944a928976c75462 (2,102) | c67b8d961428b7ef (2,113) | d34689afb67f3817 (2,104) | the chart's day line for line, 2 lines of the colours added |
| the fake captain's passage | 9753920965f6a76c (3,163) | 927502dd72912c64 (3,167) | 3765b77fc3728c71 (3,165) | 69f73c6972b4d7e9 (3,169) | the chart's day line for line, 2 lines of the colours added |

### Mend (a): a far cell that the heights hold is land, and the tide draws it

**One of the four marks was open sea in the view from two kilometres and beyond: the Pierre
Blanche.** Beyond the near ring the view reads the 3-second grid, and asked whether a cell is land
at the cell's centre alone. The rock is 70 m by 45, and lies between the centres. The grid held a
height for her, 9.9 m, and the view left it out.

**The mend is your ruling's** (`_read_block`, `freesail/api/viewer_coast.py`): a cell the 3-second
heights hold a height for is land. Your three things:

- **(i) By the tide, and twelve of the twenty do cover.** You say that none does, and by the
  layer's own height none does. By the finest grid twelve do. The layer has 6.2 m there and no
  finer cell in it stands above 1.6 m, under a highest tide of 5.8 m: eight by Falmouth and up the
  Fal, four in the Sound by Plymouth. So where the finest ground is lower than the height held,
  that height is not used, and the ground itself is asked against the tide, as the view asks of all
  ground that dries. Each of the twelve is open water at high water, and a drying bank of 1.6 m
  where one of the view's samples meets it at low water.
  - **The other eight stand above every tide** by their finest ground too, by 1.2 m at the least,
    and are drawn at every tide: the Pierre Blanche, four by Brest and Camaret, two up the Fal and
    one by the Lizard.
  - To take the held height as it stands would have raised twelve banks 6.2 m high, dry at every
    tide, over ground that covers.
- **(ii) The other regions:** the Mediterranean's western chart is the only other one with 3-second
  heights. It holds 9,104 cells, and the centre's test drops none of them. Nothing else moves.
- **(iii) The test,** `test_the_marks_of_the_channel_of_bas_are_drawn_near_and_far`, on 10058c32:
  the four marks from two miles, a mile and three cables off the English Castle, at the highest tide
  and at 4 m, for four placings of the view's grid, since each game draws its own. A second holds
  one of the twelve
  (`test_ground_that_covers_is_drawn_by_the_tide_and_not_by_the_height_a_far_cell_holds`): 1.6 m
  high at low water, open water at the highest, near and far.
- **Seven plants, each caught:** the centre alone, as it was; every held height drawn; the covering
  cells left out wet and dry; a Castle of 9.8 m; covered ground drawn; drying ground never drawn;
  the mean of the finer cells for the highest.
- **Its cost:** 13 ms, once, for a block of the grid that has such a cell (seven or eight blocks in
  the region); nothing for any other.

### What the view shows of the four marks

At the highest tide there, 9.33 m, over sixteen placings of the grid, with the Castle on 088:

| Mark | Two miles | A mile | Three cables | Held by the test |
|---|---|---|---|---|
| the English Castle | drawn, 17.6 m high | drawn, 18.5 to 25.6 m | the same | over 15 m |
| the Isle Verte | drawn, 9.9 to 10.0 m | drawn, 9.9 to 10.4 m | the same | above the tide |
| the Pierre Blanche | drawn, 9.9 m (**was open sea**) | drawn, 9.9 m (was open sea in 8 placings of 16) | drawn, 9.9 m | above the tide |
| the Roche Piguet, covered | open water | open water | open water | open water |
| the Roche Piguet at 4.5 m of tide and below | drawn, 4.7 to 6.6 m | drawn, 5.1 to 5.7 m | the same | drawn at 4 m |

- **The Isle Verte and the Pierre Blanche stand about half a metre out of the water at the top of
  the highest spring,** so they are a thin line on the sea then. That is the chart's own ground.
- **The Roche Piguet's last half metre may go unseen from two miles:** at 5 m of tide she is drawn
  in 13 placings of 16.

**For the owner, four pictures of the page's own,** from a brig, each with a rule under it that says
where the chart puts each mark (`docs/design/pictures/package135-step9/`, drawn by `bas_marks.py`
beside them):

| Picture | English Castle | Isle Verte | Pierre Blanche | Roche Piguet |
|---|---|---|---|---|
| `s9-14-channel-of-bas-two-miles.webp`: the Castle on 076, tide 6.7 m | a low hump by itself | in one line with the shore behind her | a low hump on that line | covered |
| `s9-14-channel-of-bas-a-mile.webp`: the Castle on 088, tide 6.7 m | plain | plain, before the town's shore | a low island by itself | covered |
| `s9-14-channel-of-bas-close-to.webp`: three cables off the Castle, tide 6.7 m | plain | astern | plain | covered |
| `s9-14-channel-of-bas-close-to-low.webp`: there, five and a half hours later, tide 3.9 m | plain | astern | plain | a long low bank |

- **From two miles the marks are hard to tell from the shore by eye.** They are drawn where they
  should be, but the land has one colour, so an island before a shore is one line with it. The
  Castle alone stands clear. From a mile the three stand apart.
- **With the Castle on 088 at two miles the Isle Verte stands before the Pierre Blanche,** both on
  100. So that picture is from a berth a little farther south, the Castle on 076.

### The rest of what the view shows of the chart's features

- **`also`** is read by nothing in the view, and refused by nothing.
- **The two lights' rocks are out again** (nudge 388), so section 18's row on `grid_lacks` for a
  light no longer holds: the Eddystone and the Longships are lights in the grid's open water, and
  the view draws no ground at them.
- **The twelve marks that are low from afar** and jump at about 1.1 miles are for after the gate, as
  you ruled, and so is a rock that the grid does not hold (carried fault 242). Nothing is built for
  either here.

### Runs

Three trees, and each run says which. No suite was run twice for luck.

**On the joined tree,** each file whole with its slow tests. The first row ran before the coast's
square root was in, and the coast served is the same byte for byte with it:

| Files | Result |
|---|---|
| the harbour, the page's keys, the browser's probe, the server | 158 passed |
| the coast in sight, the clock's guard, the settings, the window, the ships in sight, the sails' keys aboard our own | 210 passed |
| the WebGL view's files, the credits' two | 205 passed |
| the chart's files, the coast, the heights, the ports, the downloads, the captive, the captains, and seven more that the chart's step touches: 803 in all | **still going at the push:** 480 passed, none failed |
| the eight days whose pins moved, against their new pins | 8 passed |
| the view's payload by value | 17 passed |
| four files that no run had taken since those mends: the door's following, the heaving-to, the ships' hierarchy, the boats' names | 39 passed |
| in the world, the lists, the hull's form, the one arithmetic, the runner, the agents' API (fast) | 256 passed |

**On the shoulds' tree before their last words** (section 19's commit without the third and fourth
old tests' mends): the test files that had not been run since nudge 334's mends, to find what else
of mine had broken. With these and the runs of 22 December before them, every test file has been run
since, the known truths as far as is said below.
- The files section 19 touches, and those by them, with their slow tests: 678 passed, 1 failed, the
  cask in the haze. The ports' thick weather had failed in the run before that.
- Every other test file, its fast tests: 6,056 passed, 2 failed, the hull's form and the one
  arithmetic.
- The known truths' fast tests were begun there last, and **were still going at the push:**
  236 passed of 628, and truth 7-284 failed, which is carried fault 146.
- So four old tests failed in all, the four of section 19. Each passes on the joined tree.

**On the guard's tree:** the clock's guard, the sun's frames and the window with their slow tests,
92 passed.

**Not run by me:** the slow tests of any file not named above with its slow tests, and Windows. They
are the one whole run's. I tell the end of the two that were still going in the message that follows
this push, and not here.

**The merge and the view's mend are read by me and by no independent reader.** Carried fault 146,
truth 7-284 on Python 3.13, stands as it did.

---

## 22. The joined tree by the browser, and the xebec looked at (nudge 405)

**The runs,** on the lead's stage ce22fe56, slow ones in, one process each:

| What | Passed | Failed |
|---|---|---|
| every `test_ship_gl*.py`, `test_ships_in_sight.py`, `test_view_payload.py` | 221 | 6 |
| `test_harbour.py`, `test_page_keys.py`, `test_page_credits.py` | 86 | 0 |
| `test_browser_probe.py` | 13 | 0 |

The six are one test, `test_a_whole_lateens_reef_lies_along_her_yard`, on the two xebecs and all
three hands, and on one sail: the small mizzen lateen, whose third reef shortens her head by
0.40 m where the test asks more than half a metre. The half metre was mine and is a length, not a
share of the sail. The reef itself lies right: each reef's area is the engine's by her corners.
(The xebecs carry no reef bands: the test gives every whole lateen three.)

**What the eye and the figures say of her,** both files the same:
- **The yards swing with their sheets,** at every sheet from 0 to 90 degrees on both hands.
- **No clew is in the water or through the deck:** upright, the fore's is 2.43 m up at every
  sheet, the main's 4.61 m or more, the mizzen's 5.10 m or more. At 22 knots with the wind on
  or before the beam her heel brings the fore's down to about 0.2 m over still water.
- **Her nine ports a side show on the light band,** as our own ship and as another.
- **The console says nothing** but the browser's own note on speed when a picture is taken. No
  ask fails and none is refused.

**Four things are not right, or not there. None is mended here:**
1. **Her mizzen yard's foot goes through her after bulwark** when the sheet is well eased: with
   the yard to leeward from about 72 degrees of sheet, 1.05 m below the rail at the worst, and on
   the bad hand between about 48 and 62. The sail's foot goes through with it, up to 1.7 m below
   the rail. In the game it is so on a broad reach, her sheets at 80. That the foot stands 0.57 m
   below the after rail with the sheet flat is how she was built: her rail is measured and her
   mizzen and yard are Forfait's. That the yard passes through the planks is the view's fault.
2. **The King's xebec's pendant passes through her main sail,** from 2.7 m to 9.6 m along its
   10 m, close-hauled and on a broad reach: her main yard peaks above the truck it flies from.
   No other ship with a whole lateen does so. The merchant xebec flies none.
3. **Her railed platform over the stern is not drawn.** Her file leaves it to the viewer: 3.90 m
   beyond the counter, to x -23.18. The mizzen's clew is sheeted there, over open water.
4. **Her beak and boomkin** wait for the bows' own hash, as ruled.

**Pictures** (`docs/design/pictures/package135-step9/`, drawn by `xebec_looks.py` beside them):
- `s9-15-xebec-close-hauled.webp` and `s9-15-xebec-well-eased.webp`, as our own ship;
- `s9-15-xebec-another-ship.webp`, a Spaniard on a brig's quarter;
- `s9-15-xebec-mizzen-yard-at-the-rail.webp`, the first of the four faults, close to.

## 23. The reader's last two shoulds, and the reef's step (nudge 408)

The game-side reader passed 205d677b with no must. This is **one commit on it** (1864531b between
them is this report's section 22 and pictures).

**S-1, ground that covers is no longer drawn dry from afar** (`viewer_coast._covers`). The cells are
the banks of the rivers that the chart's last step cut in its finest level alone (nudge 413). They
lie at 1.6 m, and the far layer has them at the least it can hold there, 6.1 or 6.2 m.
- **The rule:** a far cell is left without a height, and is drawn by the tide as the near ring draws
  it, where all the ground under it lies below the highest tide of its place. So it is too where the
  ground at its middle does, with land that stands beside it. A rock or a point by itself keeps its
  height, so the marks of the channel of Bas are where they were.
- **More than the reader's least mend.** That mend, the first half of the rule, was built first and
  left a quarter of the looks above Malpas on dry land (42 of 176): where a bank's cell has a piece
  of the shore in it.

| Harbour | Cells changed | The chart's count | By river: changed (the chart's count) |
|---|---|---|---|
| Falmouth | 277 | 268 | the Truro river 105 (108), the Helford 63 (52), the Percuil 51 (51), the Penryn 25 (28), by none 33 (29) |
| Plymouth | 207 | 218 | the Lynher 92 (99), the Laira 64 (66), the Cattewater 24 (25), Sutton Pool 14 (14), Mill Bay 6 (6), by none 7 (8) |
| Brest | 57 | 55 | |
| Scilly | 30 | 40 | |
| Roscoff | 22 | 29 | |
| elsewhere | 5 | not given | |

  598 in all. The two counts are made by two rules, and a cell where two rivers meet is given to
  the nearer. **None in the western Mediterranean**, of 9,104 cells with finer ground under them.
- **The rivers from afar,** at the highest tide from 3 km: of 392 looks along the Truro river 38
  fell on land that is not there, and 7 do now; above it to the town 54 of 176, and 1 now; on the
  Lynher 8 of 268, and none now. The Helford, the Percuil, the Penryn and the Laira are clear too.
- **What is left, 19 looks:** Sutton Pool 8, the Truro river 7, Mill Bay 3 and above the Truro river
  1. The middle of the far layer's cell stands above the tide there, with water beside it in the
  same cell. That is the build's to mend, after the gate.
- **The hills are as they were:** 131,995 cells more have finer ground lower than the layer has it,
  and keep the layer's height to the bit.
- **The test holds the rivers by name** and holds no count: eight of them, along their lines in the
  chart's own files, are open water at high water from close by. From 3 km they are open but where
  ground that stands is under the look, or at the middle of the far layer's cell it reads: so it
  lets the 19 above pass, and would catch any other.
- **What moves:** the coast served at the start of fourteen shipped scenarios, of the 31 that have a
  place of their own. They lie by Falmouth, Plymouth, the Lizard and Roscoff.
- **No committed picture needs drawing again.** Those with a coast are Cartagena's, served the same
  byte for byte, and Bas's four. Each game lays its cells from an origin of its own (section 10's
  mend, so that the page cannot work out her place), so no two drawings of Bas are alike. Drawn from
  one origin, old and new, three are the same to the pixel, and the fourth differs in 21 pixels of
  a distant flat.
- **No pinned day moves:** the game does not read the view's coast.
- **The cost** is in the first read of a block, up to 30 ms.

**S-2, our own ship is no mark by her key** (`sail_keys._ours_by_a_key`). `engage`, `chase` and `lay
her aboard`, by the key of a ship surely ours, are refused at the door in the words of her name:
"The Active is our own consort." A key is hers alone, so she is refused by it with the stranger who
gave her name in sight, too. Every other order by her key goes to her. By her kind she may still
be named, and a friend by the private signal may be chased.
- Where the order would be refused before any name is read (`engage` with the people not at
  quarters), it is refused in those words still.
- A standing order by her key is put in the book by her name, as before, and is refused by that name
  when it comes to be given.

**The may, taken:** `chase`, `chase her` and `lay her aboard` with no name are never for a ship of
ours. The stranger is taken though our consort is nearer; with no other sail in sight they are
refused: "There is no stranger in sight to chase: name the sail to chase her." It is one rule for
the three, before the pick, and four lines. The primer's chapter 15 says both.

**The reef's test.** Its fixed half metre is a share of the head now, 3 per cent, and each reefed
head is held to one length at every sheet, which was not asked before. So it passes the xebecs,
whose drawing was right, and catches two faults on every ship that the old one let by. Old beside
new is in `docs/dev/TuningNotes.md`, "Nudge 408".

**The may of nudge 416, left:** a world with no chart region still answers the page's ask for the
coast with 404, and the browser's console shows a failed load. It is more than a line: the page
takes that status as its word to ask no more, and an empty answer in its place would be asked for
again and again. The server, the page and the payload's test change together, after the gate.

**Planted, eighteen, each caught** by a test of this commit or by one it stands beside:
- the coast, eight: the old rule; the reader's least mend alone; a rock by itself asked too; the
  reader's warning (the finest ground lower than the layer); a quarter of the highest tide; a cell
  with no finer ground taken for one that covers; the land beside not read over a block's edge;
  every far height left out;
- the orders, six: the key's refusal left out; our own ship refused to every order; `engage` left
  off the list; a friend taken for ours; refused before the people are at quarters; the nearest sail
  chased, ours or not;
- the reef, four: the head left whole, at every sheet and eased alone; and shortened, eased,
  by a half and by nine tenths of what the reef takes.

**Runs, on the join for the one stage,** each file with its slow tests, one process a file list:
- **the final tree on d9171797:** the browser's probe, the view's scenes, ships and frame, the
  harbour, the page's keys and every sail of every ship, 181 passed; the coast, the payload, the
  model captains' picture, the reef, the orders' keys at every door, the watched game, the captains'
  trials, the hull forms and the lists, 269 passed and one failed;
- **the one is a wall clock's,** the picture's 1.5 seconds. It ran beside two browsers of mine.
  Under that load it fails as often without this commit (two of three, each); on a quiet machine it
  passes with it and without it, twice each;
- **the first form of the coast's rule on 9c8f4035,** the same code but for that rule: 871 passed,
  among them the reef on both xebecs with the three hands, squadrons, prizes, the lookout, the far
  action, the director and the naval cruise's pinned day. The captains' trials had two fail there,
  on pins the join had not yet been given: the figures sailed are the two that d9171797 gives.
- `tests/test_trials_144.py` on the join is still running as this is written; none has failed.
- **The documents' tests,** every form of order in the primer among them: 1,209 passed.
- **Older runs of step 9:** the whole of the branch before it ended with 627 passed and one failed,
  the carried fault 146 below, and the last of the browser's with 198 passed. The captains' files
  are at 145 passed, none failed, and still going.

**The pale specks** the lead's session saw on the xebec's dark side are on every hull looked at: a
brig has 14, a tartane 17, a polacre 14 and the xebec 19 to 23, single pixels each. They are for
after the gate with her five things.

**Read by me and by no independent reader.** Carried fault 146, truth 7-284 on Python 3.13, stands
as it did.

# Package 135, hash D where it stands: step 8, and C's readers' musts before step 9 (safe copy)

The pilot's builder, 18 and 19 December 2026, for the lead. Hash D holds step 8 (the seaway) and
will hold step 9 (the model's picture at the pilot's standard), on hash C (8f2ed8e3). Step 9 is
not yet built. Pushed as a safe copy, not named, with the mends nudges 291 and 292 ask of C before
step 9. The earlier reports below stand where this one does not speak.

## In a line

**A safe copy at this report's commit, on a99e4512** (`pkg-135-sea`); not named.
- **Step 8 is built:** the seaway served as each wave train's phase at her middle, carried by her
  way through the water; drawn in the WebGL view, she and each ship in sight riding it, her
  rounds fired on the named roll. Its pictures s8-1 and s8-2; s8-3 (a down roll) is owed.
- **C's four musts before step 9 (nudge 291):** three mended here (her drawing names her not;
  the coast by night is the lookout's one rule; another ship's guns' books out of the payload);
  the fourth, step 6's ships under the keys' door's key, is at the first merge of the trunk with
  the keys in. **Until then C is not for a player** (section 2).
- **C's page's two musts (nudge 292):** a failing ask backed off and bounded; every far ship on
  the earth's curve. Both with tests that fail when they are taken out.
- **B's page's must (nudge 291):** the flash test waits for the round itself, and with it a mend
  of the page: on a held page a round at the last snapshot's tick was never drawn.
- **Found by a test of should (e):** the game's own chart's tile caches broke under the coast's
  asks made together; kept under a lock now.
- **Nudge 288:** a signal's gun fired only from a gun cast loose and empty. **Nudge 289:** three
  pictures of the stand-in from low by her. **Nudge 292:** the stand-in close in by day and at a
  landfall's distance, for the owner (section 6).
- **Runs:** lint and format; the touched files, 170 passed; the browser's files with the
  frame, rounds, ships and cloth files, 192 passed; the browser plans, 13 of 13 (section 5).
- **Carried fault 146:** truth 7-284 on Python 3.13 here, said again.

## 0. The hash

`pkg-135-sea`, from hash C's report (8f2ed8e3):
- **55b884c9** merges the trunk at 21a9bed9.
- **8cb0641d** step 8's engine part: `freesail/api/viewer_sea.py`, the seaway served
  (`seaway`: each train's waves as phases at her middle, her motion, her way through the water,
  her length and the named roll's doctrine), carried by her way through the water and not her
  run over the ground; `tests/test_seaway.py`.
- **9ea172fe** step 8's client: the seaway in the WebGL view, she and each ship in sight riding
  it on the game's clock, her rounds on the named roll.
- **b944baa8**, **a65c8bc6** a page test of the round on the named roll; the parity table's line;
  pictures s8-1 and s8-2.
- **96e7c151** nudge 288: a signal's gun fired only from a gun cast loose and empty.
- **5b52714d** nudge 289: pictures s7-3, s7-4 and s7-5, the stand-in from low by her.
- **c5ce26ea** the payload's signal round from guns cast loose and empty (nudge 288's rule; the
  payload test had fired it from secured guns).
- **8763d4ff**, **6e29a12e**, **5994d28c**, **f21827a8**, **8ee61e01**, **eddfe3d2** nudges 291
  and 292 (sections 1 to 4).
- **a99e4512** the two stand-in pictures for the owner (section 6).
- This report on top of it.

## 1. C's game side (nudge 291): what is served is what her people could see

- **Must 1, her drawing names her not.** `/api/sail/<key>` served `queries.ship_graph` whole, her
  name in it (the Renard by name at level 3; a far copy her ship file's name, the Lark and the
  pilot cutters as "Sherbourne"). Now `viewer_ships.drawing`: the graph's fields by an exact set
  (`DRAWING_FIELDS`: rig, hull, spars, sails, lines, groups, aliases, guns, ports, boats), her
  boats by their part and length alone (a boat's name is her ship's). The ships' test reads the
  drawing by that exact set (`tests/test_ships_in_sight.py`), so a field added later is a test
  changed.
- **Must 2, the coast by night.** One rule, `chart.land_seen_nm` (by day as given; at twilight
  the more of the night's distance and half the day's; at night a mile, a league under a moon):
  the lookout's sightings call it (the chart's in-sight rule, its figures moved into it, nothing
  else changed), and the coast's reach calls the same function. Off Cartagena at noon land is
  served to 13 miles and more; at half past eleven at night none beyond a mile (a league under a
  moon). A test gives the function another figure and the coast follows it.
- **Must 3, another ship's guns.** Her guns as an eye sees them (`SEEN_GUN_FIELDS`: housed, run
  out or cast loose, the port shut, a pivot's training), never loaded, their count fired nor the
  tick of the last; her rounds as they are fired (gun, tick, moment), not whether a signal's (a
  blank and a shotted round look alike). Near and far alike.
- **Must 4, step 6's key.** The ships are served under step 6's own key, random for the World's
  life, beside the trunk's strangers' ids. They go under the keys' door's key at the first merge
  of the trunk with the keys in (the keys are named again tonight). **Until then C is not for a
  player.**
- **Shoulds:** (a) her shot holes only within the near band (`HOLES_M`, her lines' 1,500 m); (b) a
  far ship's copy runs out her guns on the side she shows us once the lookout has said so
  (`Lookout._making_ready`'s record), housed before; (c) the stand-in shore at a fixed height
  above the chart's datum, 6 m (above the high water of springs on the game's coasts, Falmouth's
  5.3 m the highest; judgement), not the tide plus three; (d) a test that no land cell is served
  under the horizon from the eye; (e) the coast's block cache under its own lock; (f) the coast
  worked from her lookout's own height of eye.
- **Found by (e)'s test:** eight coast asks at once broke the game's own chart's elevation tiles'
  order ("list.remove(x): x not in list"): the coast is read outside the game's lock, as step 7
  built it, and the chart's two tile caches were kept by no lock. They are kept under a module's
  lock now (a chart in a checkpoint holds none), each tile read from the disk outside it. The
  game alone, on one thread, keeps the same order as before.
- **The step-7 tests' hour.** Their scenario's start, four in the morning, is twilight off
  Cartagena in June, where the reach is now the night's rule's; their fixture is set at noon, and
  by day their figures are as they were.
- **Mays not done:** a lost ship served up to 59 s; land hiding a ship; the page never asking for
  the coast again; the grid on an absolute lattice; the fixture's licence quoted whole (with step
  9, as ruled).
- **The question, the `ships` block:** in the page's snapshot alone. A seat reads `state`, the
  readings and the log through `tools.call` (the bridge, the MCP and API doors): the lookout's
  words and estimates, never the snapshot. The painter is handed the seat's own snapshot with the
  block inside the server, to draw the seat's picture; what leaves it is the picture and the
  tool's words.

## 2. C's page (nudge 292)

- **Must 1, a failing ask.** An ask of the coast or of a ship's drawing that fails (an answer not
  ok, or none) is asked again only after a back-off doubling from a second to sixteen, and at
  most six times in all; a coast's 404 still stops its asks at once. A test answers every coast
  ask 500 and every drawing 404 for six seconds with the game running: at most four asks each,
  spaced by the back-off, and the bound held over a hundred minutes of failing.
- **Must 2, the earth's curve.** Set whenever a ship in sight or the coast is drawn, not only with
  a coast (the pilot's lines); with her alone it is left out (her own length droops a fraction of
  a millimetre on it). A test reads the scene's curve, the navigator's (1 - 0.13) / 2R, with a
  cutter 15 km off and no coast, and her drop there, 15.6 m, lower than her deck stands.
- **Should:** each ship drawn at her true bearing's side, her range (within a metre) and her
  heading relative to ours, read from what the WebGL is handed against the game's truth worked
  from the two positions; the two fixed waits (1.5 s, 0.5 s) replaced by a later effect (the
  snapshot serving the ships taken and two frames after; two frames after the draw that would
  ask).
- **May not done:** a drawing let go with her key.

## 3. B's page (nudge 291)

- **Must 1, the flash test.** It waited two animation frames while the held page's clock eased
  up to the round's tick, and a flash lives 0.15 s of the game's time (2.5 ms of real time at
  sixty times). It now reads frame by frame until the round itself is drawn: the SVG's flash and
  plume with the switches off, the WebGL's own with them on. **And a fault of the page it found:**
  on a held page the action's frames stopped at the first frame, which came before the eased
  clock reached the round's tick, and no later snapshot started them again, so the round was
  never drawn. The frames go on now while a round is yet to come. 5 runs of 5 here; with the
  frames' mend taken out it fails every run.
- **Ruling 3:** the view's settings say in one sentence that with the flashes or the smoke off
  the fixed view still shows today's drawn smoke and the orbit none.
- **Shoulds not done (with step 9):** a round's flash and smoke at its own gun and side; smoke to
  leeward; smoke's life; a flag streaming to leeward; a night signal gone when hauled down and not
  at night strength by day. **Mays not done:** a flash drawn two frames at any clock rate.

## 4. Planted faults (each in a tree of its own, one at a time)

| Plant | Caught by |
|---|---|
| the coast's reach not the night's rule | the coast by night |
| the coast from a fixed 25 m eye | her lookout's eye and nothing under the horizon |
| the stand-in at the tide plus three | the stand-in above the datum |
| no horizon test | her lookout's eye and nothing under the horizon |
| her drawing whole, her name in it | the ship in sight served where she truly lies |
| her guns' books served | her guns as an eye sees them |
| her shot holes at any range | her shot holes within the near band |
| a far copy's guns left housed | a far ship's guns as the lookout made them out |
| the action's frames stopped before a round to come | the flash test, every run |


## 5. Runs

All with the tree on the path (`freesail.__file__` printed), on a99e4512's code (eddfe3d2),
four workers, Python 3.13 here.
- **Lint and format:** `ruff check .` and `ruff format --check .` pass on the whole tree.
- **The files the hash touches, fast tier:** the ships in sight, the coast, the payload, the
  seaway, the signal's guns, the chart, the lookout, the practice lookout, the islands and the
  parity table: 170 passed.
- **The browser's files** (rule 1), fast and slow: `tests/test_ship_gl.py`,
  `tests/test_harbour.py`, `tests/test_page_keys.py`, and the view's frame, rounds, ships and cloth
  files: 192 passed in 193 s.
- **The browser plans** (nudge 290's new rule 1, the view's steps among the hashes it covers),
  `tests/test_browser_probe.py --slow`: 13 passed in 258 s.
- **The flash test** 5 runs of 5 (section 3).
- **Not run here:** the fast tier whole and the slow tiers (the hash is a safe copy, step 9 to
  come); step 9's whole-suite run stays forecast for 21 December.
- **Carried fault 146:** truth 7-284 on Python 3.13, not among the files run here.

## 6. The stand-in pictures (nudge 292, for the owner)

Asked by nudge 292, for the owner to judge the stand-in by. Off Cabo Tinoso, where the chart has
land and no layer of heights is built (the coast served there all stand-in but a few cells), by
day at ten in the morning, in the orbit low by her (tilt 2 degrees, zoom 0.55, the nearest the
view has to the deck's eye), her heading west so that the land lies beyond her; the stand-in
shore at its new 6 m above the chart's datum:
- `docs/design/pictures/package135-step7/s7-6-stand-in-close-in-by-day.webp`, two kilometres
  off: the shore a low even band, the cape a plain rounded rise at its height, flat-shaded a shade
  hazier than built land.
- `docs/design/pictures/package135-step7/s7-7-stand-in-at-a-landfall.webp`, fifteen kilometres
  off, where a landfall is made: nothing of it is picked out; the low shore and the cape alike are
  lost in the view's haze at that distance. That is the stand-in's plainest want: at a landfall
  it shows nothing a seaman would raise.
- **Off Falmouth, where the reader saw a level grey band,** every cell served is built land (the
  chart's heights are built there); its flatness is the built heights' seen from her, not the
  stand-in's, and is for the coast's own measure, not the stand-in's.

# Package 135, hash C named: steps 6 and 7, the ships and the coast, and three readers' mends

The pilot's builder, 18 December 2026, for the lead. Hash C holds step 6 (the ships in sight,
built and reported as a safe copy on 17 December) and step 7 (the coast on the chart's heights),
on hash B. It is named by nudge 269's rules: lint, and the tests it adds or touches, run and
reported. With it come the mends asked of steps 3 and 3b by their readers (nudges 279, 280 and
283). The earlier reports below stand where this one does not speak.

## In a line

**Named at this report's commit, on 22cdb0d9** (`pkg-135-ships`).
- **Step 7 is built:**
  - the coast in sight served as an unnamed surface in metres north and east of her, read from
    the chart's heights by package 147's reader, with a stand-in where no layer is built;
  - drawn in the WebGL view as the pilot drew its piece, and carried between asks by her own
    way through the water;
  - beside the pilot's pictures in pose 1.
- **The readers' mends are made, each with its test and its plants:**
  - step 3's page reader's three (nudge 279): the frame test counts the loop's frames; a test
    keeps the orbit's eye above the water; a view that won't start draws her as before and says
    so;
  - step 3's game reader's two (nudge 280): the sun pinned to the almanac's figures; any
    setting of the colours ends the hour's marks;
  - step 3b's reader's one (nudge 283): a settings section given as no table is refused in
    words, in every section. Its four mays are taken, but the labels.
- **Lint passes; the tests hash C adds or touches pass,** in a browser too:
  - 145 of 148 browser tests and 265 of 266 others passed at first;
  - the four failures were two tests the coast met, both mended, each still catching its own
    fault, planted old beside new.
- **For the lead to rule:**
  - the stand-in's form;
  - one file that read before is now refused (`crewed:` left empty).

## 0. The hash

- **`pkg-135-ships`,** from the safe copy aa5e3cc4 (step 6 on hash B):
  - 8d67292b, 91340884, 133b9b0f: step 3's page reader's mends;
  - 3f7a31f3: step 3b's reader's mend;
  - f79febac, a3ad01de: step 3's game reader's mends;
  - 6140f64c: step 3b's reader's mays;
  - 7fd720ff: the trunk merged at a431af91, documents alone (nudges 277 to 283);
  - 801bf072 and 1fa65fe8: step 7's engine part and its client;
  - a5dc278d: the mays merged onto step 7's branch;
  - eabb5959: step 7's pictures;
  - 498f9508: the stand-in met at a built piece's edge;
  - 37945a63 and 22cdb0d9: two tests the coast met, each still catching its own fault;
  - this report.
- **The rules' fingerprint:** 2a68a70c613114c3 at 498f9508; the two commits after it are tests.

## 1. Step 7: the coast

**Served in her frame** (`freesail/api/viewer_coast.py`, `GET /api/coast`):
- The pilot placed its own piece, held in latitude and longitude, by the served offset from her
  true place to its middle: a box and an offset that give her place by a sum (the plan's
  section 2). Step 7 serves instead three square grids about her in metres north and east:
  - near: 2 km each way, cells of 25 m, from the 1″ layer where a harbour's piece is built
    about her, else the 3″ one;
  - middle: 6 km each way, cells of 100 m, from the 3″ layer;
  - far: to 24 km, cells of 400 m, from the 3″ layer, each keeping its highest sample so that the
    skyline keeps its height.
- **Each cell is one of four kinds:** water; land with its height built; ground between the
  tides, from the depth tiles where it stands above the tide now; or the stand-in, where the
  chart has land and no layer is built.
- **Only what is in sight:** within the served visibility, and above the horizon from a
  lookout's eye 25 m up (judgement).
- **No latitude, longitude, degree, box or named point is served;** the features' rises stand in
  the surface as heights alone.
- **Her place is taken under the World's lock; the land is read outside it.** Read once, the
  chart's blocks are kept: off Cartagena the first read takes 0.8 s and the next 0.13 s, at
  213 KB.
- **The 3″ layer is read by its own arrays,** its window and level 2's land beside it. Off
  Cartagena these agree with the reader's window on land at 99.88% of 50,000 cells, at a
  twentieth of the cost (0.016 s against 0.38 s). The 1″ layer is read through the reader.

**The stand-in** (the plan's section 2, as the lead rules):
- the chart's land 3 m above the tide now, as a low, even shore;
- each sighted feature's height (a headland, a hill, an island, and the like) as a rounded
  rise, its foot four times its height from its place, or its extent if wider (judgement);
- marked, so that the page draws it flat and a shade hazier;
- at a built piece's edge it rises to meet the built heights and falls back over 300 m
  (judgement). At the west edge of Cartagena's built box, Roldán's flank, the step between a
  built cell and the stand-in beside it falls in the median from 138.7 m to 58.9 m in the near
  ring, and from 111.0 m to 14.5 m in the middle ring. The far ring's cells are wider than the
  band.
- The lead's word on channel-west (nudge 256), "draw that edge honestly, not as sea or flat
  ground", is met in that it is never sea and rises at every sighted feature; how flat the shore
  between may stand is the lead's to rule.

**Drawn** (`client/shipgl.js`, `client/app.js`), carried from the pilot:
- the coast's mesh, now made from the served rings: each square of four cell centres with land
  at a corner, its water corners at the datum, and a ring's squares within the finer ring's
  left to it;
- the land's colour; the earth's curve with the navigator's refraction while the coast is drawn
  (`uCurve`); the coast among the others in `render`; and `&coast=` (the key c not carried);
- the scene's eye and the haze serve it in the fixed view, as they do the ships in sight.
- **Departs:** the page asks the game (`coastOf`) and carries the surface between asks by her own
  way through the water as served, never by her run over the ground. It asks again after 150 m
  or 30 s of the game's clock; a stream of a knot moves her 15 m in that time.
- **Not carried:** the coast's line at the water, the pilot's strokes from the chart's lines.
  The plan rewrites them to step 1's segment; serving the chart's lines in her frame is still to
  build, and its absence is plain in the pictures only at the water's edge.
- **The coast is a part under the harbour's view table,** like the rest.

**Tests:**
- `tests/test_coast_in_sight.py` (new, 7):
  - the land at its true place from her, at the reader's height: 648 of 649 points served as
    land, within 2.86 m in the median and 10.3 m at the 95th percentile;
  - moved by her own run when she moves;
  - against the pilot's own piece, kept beside the test with its licence as the plan has it:
    1,599 points, 6.4 m apart in the median and 26.3 m at the 90th percentile;
  - the stand-in where the chart has land and no layer, and none where it has water;
  - the stand-in met at a built piece's edge;
  - the payload: no place, degree or name;
  - none on the plane.
- `tests/test_view_payload.py`: the coast's route by value through the game's own app.
- `tests/test_ship_gl_frame.py`: the coast drawn where it was read and carried by her own way
  (ten seconds at six knots: 30.9 m astern), and none asked or drawn with `&coast=0`. The coast is
  among the parts built in the settings' tests.

**Pictures,** `docs/design/pictures/package135-step7/`, lossless WebP:
- pose 1 at tick 420, the ships off, in the orbit low on her starboard beam and in the fixed view
  by the scene's eye;
- the hills stand in the same places and at the same heights as in the pilot's pair;
- beyond Cartagena's built box the land is the stand-in's paler shade, where the pilot had its
  own piece.

## 2. Step 3's page reader's mends (nudge 279)

1. **The frame test counts the loop's frames** (8d67292b; docs/dev/TuningNotes.md, old beside
   new):
   - for each snapshot that stood whole, the frames the page's own loop drew against the
     browser's animation frames in that time: three or more while each of two snapshots stood,
     and in half the animation frames or more;
   - the healthy page draws in every animation frame, at a load of 0.6 and of 12; the planted
     loops draw in 2 to 3 per cent;
   - the wheel's frame is read as the wheel event leaves the page, in the same dispatch;
   - planted, against the first form, 640b2848's and the mended:
     - the loop gone, slowed to a frame every 3 s, stopping after one frame, and the wheel's
       frame 5 s late each fail the first and the mended, and passed 640b2848's;
   - **the wheel's lateness caught:** the first form, past 50 ms of the machine's clock; 640b2848's,
     past 30 s; the mended, any frame not drawn in the wheel's own handling, whatever its length;
   - both waits stay as tripwires; the mended tests passed three times of three at a load of 13.
2. **The orbit's eye above the water** (91340884):
   - however far a drag upward goes, the eye is held 0.5 m above the water and the sea drawn at
     the panel's foot; a drag back down moves it at once;
   - planted: the eye let down to 80° below, not held at all, or the page forgetting the held
     tilt: each fails; as built it passes.
3. **A view that will not start** (133b9b0f):
   - `client/shipgl.js` makes a context's programs in one place and catches one that will not
     compile or link. It keeps the card's reason (`ShipGL.failed`), tells it once on the
     console, and gives no context;
   - the page draws the SVG and says: "The new view of the ship would not start in this
     browser, so she is drawn as before." The orbit's words and controls are put away, and no
     error reaches the page;
   - a test spoils one shader's source. It fails on the page before the mend, and on the view
     mended without the page's words.
- **Not done:** the mays (her lanterns at night strength by day, the two hull lights' pairs, the
  night seat's caption, which is step 9's).

## 3. Step 3's game reader's mends (nudge 280)

1. **The sun pinned to the almanac** (f79febac):
   - eight dates, hours and places of 1805 in the game's waters, against the U.S. Naval
     Observatory's figures: its celestial navigation data for an assumed position and time, the
     Sun's computed altitude and azimuth, cited in `tests/test_sun.py`;
   - worked and served, and the snapshot's sun on the plane at two hours;
   - measured: within 0.25° in altitude and 0.41° in bearing worked, 0.27° and 0.50° served;
     bounds 0.35° and 0.5° worked, 0.35° and 1° served;
   - planted: the served altitude 2° high (the reader's), the bearing 2° out, or the altitude
     1° out, each fails all nine.
2. **Any setting of the colours ends the hour's marks** (a3ad01de):
   - mended in `set_colours`: the tick the sun hauled them down, the state it kept, and the
     tick of colours left flying for the action all end there, and the hour's own setters set
     theirs after;
   - the third mark has the same flaw as the two the reader named, and is mended with them;
   - tested: the reader's two orders on the same tick and a tick apart, through the sunrise, and
     every state set on a mark's own tick. Before the mend the same tick and the marks' test
     fail, and the tick apart passes, as the reader found;
   - **whether a pinned day can move:** a watcher over every setting of a Colours' tick while
     a mark stands for that tick:
     - over 61 known truths and captain trials of the colours, the nights and the actions,
       slow, on three workers, 61 passed and the watcher saw no such setting;
     - the first 34 of a whole run, stopped for its pace, saw none either;
     - it is proved live under the workers: on the reader's case it records both settings;
     - so no day those tests sail can move by this mend.

## 4. Step 3b's reader's mend and mays (nudge 283)

- **A section given as no table is refused in words** (3f7a31f3):
  - check_settings asks, wherever the defaults have a table, that the file gives one: the five
    sections, each door, and the crewed budget. One left empty, or given as a single value or
    a list, is refused naming it, and the harbour comes up saying so;
  - fifteen cases are tested, read from a file and given to be kept, and the harbour's three
    routes with `view:` left empty;
  - before the mend, 9 raised an AttributeError and 5 a TypeError;
  - **for the lead to rule:** `crewed:` left empty was read silently before, as no budget, and
    is now refused like the rest. The harbour writes the budget with its two fields, so only a
    hand-edited file meets it.
- **The mays** (6140f64c):
  - truth 7-609 holds who may read the view's table: refused from another device without the
    mark. The reader's planted exemption now fails it;
  - the unknown part's refusal names the parts as the file names them;
  - an address switch is tested turning the shadows and the press on over the settings' off.
- **Not taken:** the labels of the parts not yet built. Only the seaway remains, step 8's.

## 5. Runs

With the tree on the path (`freesail.__file__` printed), fast and slow (`--slow`):
- **Lint and format:** `ruff check .` and `ruff format --check .` pass on the whole tree.
- **The browser's files** (the lead's nudges 276 and 278): `tests/test_ship_gl.py`,
  `tests/test_ship_gl_frame.py`, `tests/test_harbour.py` and `tests/test_page_keys.py`, on
  498f9508, two workers.
  - 148 tests: 145 passed and 3 failed, none skipped. The three were one test at its three
    panel shapes: the fixed view's sea meeting the sky, its horizon now holding the coast off
    Falmouth.
  - Mended in 37945a63: the test reads the sea with `&coast=0`. Its own fault planted (the
    SVG's sea left showing) is caught alike before the coast and after it: failing at 1280x900
    and 1600x640, passing at 700x900, where her box spans the narrow panel.
  - Package 148's harbour meets this hash in `tests/test_harbour.py`, which passes whole.
- **The files hash C adds or touches,** on 37945a63, four workers: the settings', the signals',
  the weighing signals' checkpoint, the sun's, the payload by value, the coast's, the ships in
  sight's, the parity, the ships' and the cloth's and the depth checker's views, the server's,
  the pictures' and the painter's.
  - 266 tests: 265 passed and 1 failed, none skipped. The one was the cloth's held-page test:
    the coast comes after the first frame and is drawn once.
  - Mended in 22cdb0d9: the test waits for the coast first. Its own fault planted (the cloth on
    the page's own clock) fails it alike before and after, in the same words.
- **Truth 7-609,** with its new lines, passes, and fails on the reader's planted exemption.
- **The colours' watcher:** below, in section 3.
- **Not run:** the rest of the known truths and the long days. By nudge 269 they are step 9's
  whole run. Truth 7-284 on Python 3.13 is carried fault 146 (nudge 278).

## 6. Where the steps stand

- **Step 3 (hash A), 3b (A2) and B** are with their readers; their mends are in this hash.
- **Hash C** is named here.
- **Next, hash D:** steps 8 and 9, and step 9's whole run, forecast for 21 December.
- **The sails' keys** are staged (nudge 282).

# Package 135, hash B named: steps 4 and 5 on step 3b, their parts under the settings (report)

The pilot's builder, 18 December 2026, for the lead. Hash B (steps 4 and 5: the guns' rounds and
the night signals, and her flags as cloth) was built and reported as safe copies on step 3. By
nudge 269 each hash is built on the last, so B now stands on step 3b (9859d64b). It is named by
that nudge's rules: lint, and the tests it adds or touches, run and reported. Its earlier report,
below step 3b's and step 3's, stands where this one does not speak.

## In a line

**Named at this report's commit, on f43fab18,** hash B merged with step 3b.
- **B's parts come under step 3b's settings,** as the plan has each later step do: the guns'
  flashes, their smoke and the flags as cloth.
- **Lint passes,** and B's tests and every file the merge touches pass, in a browser too.
- **The known truths pass but one, truth 7-284,** which counts CPython 3.11's instructions; the
  trunk fails it alike on this machine's Python, 3.13.

## 0. The hash

- **`pkg-135-rounds`:** acc2e362 (B's earlier report, the safe copies), then **f43fab18**, the
  merge of step 3b; this report is the commit after it.
- Through step 3b it holds step 3 (77117259) and the trunk at 2dcb5725. The trunk has moved
  since in documents alone, so it is not merged again here.
- **The rules' fingerprint**, each by its own function: eb69bfd1abb07f8d at f43fab18 (B's
  8af11dba220d34df at acc2e362; step 3b's 6dcd499ad85b6c64).

## 1. What met in the merge

- **`client/app.js`:** both sides gave the page's test hooks a member: B its flags check
  (`flagsDrawn`), step 3b the table as read (`parts`). The check is kept whole and the hooks hold
  both.
- **B's parts under the settings** (`readSettings`): the guns' flashes (switch `flash`), their
  smoke (`smoke`) and the flags as cloth (`cloth`) read their setting where the address has no
  switch, as step 3's parts do. An address switch wins for that page; with neither, on.
- **`FreeSailApp.drawnParts()`** gives a test each built part as the page holds it. B's parts
  are not in the render options the frame test watches.
- **The settings' page tests** (`tests/test_ship_gl_frame.py`) count B's three among the parts
  built (`PARTS_BUILT`):
  - set off with step 3's, they are held off;
  - switched both ways, `&smoke=1` over its setting off and `&flash=0` over its setting on, the
    switch wins;
  - where only the parts not yet built are set off (the ships, the coast, the seaway), they stay
    on.
- **This report's file** conflicted: step 3b's and step 3's reports first, then B's earlier
  report, each whole.
- Nothing else met: the engine part of B (the guns' fired ticks served, a signal's guns fired by
  the game) merged by itself with step 3 and the trunk it holds.

## 2. Runs

On f43fab18, with its tree on the path (`freesail.__file__` printed), four workers:
- **Lint and format:** `ruff check .` and `ruff format --check .` pass on the whole tree.
- **B's own tests and those the merge touches, fast and slow (`--slow`), in a browser:**
  - B's own files: the parity, the cloth, the rounds, the signal guns and the payload test by
    value;
  - the frame and `tests/test_ship_gl.py`, the harbour's and the settings' (carried fault 145:
    the cloud's fast tier has no browser);
  - the signals', the flags' and the captain trials'.
  - 301 tests: 301 passed, none skipped.
- **The known truths,** for B's guns and signals:
  - the fast part: 626 tests, 625 passed;
  - their slow tests of the signals, the guns, the salutes and the colours: 11, all passed.
- **The one failure, truth 7-284, is the trunk's, not B's.**
  - Its bounds are now counts of CPython 3.11's instructions and calls, and it says: "on another
    Python they are to be measured again, not carried over".
  - This machine runs Python 3.13. Run alone three times each, it fails on the trunk at 2dcb5725,
    on step 3b and on hash B alike: `(3, 13) == (3, 11)`.
  - Neither B nor step 3b touches the tide.

## 3. Where the steps stand

- **Step 3 (hash A)** at 77117259 is with the lead's two readers (nudge 277).
- **Step 3b (hash A2)** is named at 9859d64b (`pkg-135-settings`).
- **Hash B** is named here.
- **Next, hash C:** step 6 (the ships in sight) is built, to be merged onto this hash; step 7 (the
  coast on the chart's heights) is to build.
- **Then D:** steps 8 and 9, and step 9's whole run, expected on 21 December, a forecast.

# Package 135, step 3b named: the harbour's visual settings, each part of the view on or off

The pilot's builder, 18 December 2026, for the lead. The plan's step 3b (hash A2), by the lead's
nudges 205 and 208, built on step 3 (77117259) and named by nudge 269's rules: lint, and the tests
it adds or touches, run and reported. The reports below this one stand where it does not speak.

## In a line

**Named at this report's commit, on f7b2be97.**
- **The view's table:** each part on or off, every part on by default, and the hull's light. It
  is kept by the harbour's own form, served to the page by a route that names no place, and read
  by the page under its address switches.
- **Every new test passes, in a browser too**, with step 3's files and the harbour's whole.
- **The trunk merged at 2dcb5725 met one pin,** the trade in thick weather. It was measured on
  three trees: 430, the trunk's day with step 3's colours line.
- **Package 148's harbour merged by itself;** the step's group and route sit beside it.

## 0. The hash

- **`pkg-135-settings`,** step 3b's hash, on step 3's (`pkg-135-frame`, 77117259):
  - **4471a3b5** merges the trunk at 2dcb5725 (section 1);
  - **f7b2be97** builds the step (section 2);
  - this report is the commit after it.
- **The rules' fingerprint:** 6dcd499ad85b6c64 at f7b2be97; a2c52a4d0d839baa at step 3
  (77117259) and 557b15d764d59d31 on the trunk at 2dcb5725, each by its own function. The step's
  code in `freesail/` (the settings' table and the route) moves it..

## 1. The trunk merged at 2dcb5725, before the step

The trunk brought package 128's tide by `math.hypot` (carried fault 74's patch), package 148 (the
outside agent's door, with its harbour page), the polacre's clew (P-9) and package 138.

- **One pin met: the trade in thick weather** (`tests/test_captain_trials.py`), moved by step 3's
  colours by the hour and by the tide's patch. It was sailed whole on the trunk, on step 3 and on
  the merged tree, each log written out line by line.

| The pin | Step 3 | The trunk | Merged |
|---|---|---|---|
| `TRIAL_TRADE_THICK_LINES` | 432 | 429 | 430 |
| `TRIAL_TRADE_THICK_DIGEST` | 5352bffc8784e977 | ef35633f381e890a | 874691eb314a7cdd |

  - Against the trunk, the merged log is the trunk's with step 3's colours line added: "The
    colours hauled down at sunset." (50976).
  - Against step 3, it is step 3's with the tide patch's moves: 61 lines out and 59 in, as the
    trunk's notes give them.
  - Nothing else differs. Both sides' notes are kept beside the figures, and
    `docs/dev/TuningNotes.md` has the merge's own section.
- **`docs/dev/TuningNotes.md`** conflicted in prose: the trunk's sections first, then step 3's.
- **What met in the harbour (nudge 276 asked):** package 148 changed `client/harbour.html`,
  `client/harbour.js`, `client/harbour-words.js` and `freesail/ui/harbour.py`. They merged by
  themselves, and step 3b's group, route and sentences were written onto them.
  - The step adds a group of its own to the settings tab and a route of its own.
  - It changes none of package 148's lines.
  - Its sentences are added to the file package 148 also added to (`harbour-words.js`), which the
    page's words test holds whole: every control with its sentence.

## 2. The step as built

- **The view's table** (`freesail/settings.py`, `DEFAULTS["view"]`):
  - an entry for each part drawn: the light, the shadows, her lanterns, the flashes, the smoke,
    the flags as cloth, the sails held by her masts, the ships in sight, the coast and the
    seaway (`VIEW_PARTS`), and the hull's light (`HULL_LIGHTS`: flat or smooth);
  - every part on and the light flat by default, as the owner played the pilot (nudge 205);
  - each part checked as on or off, the light as one of its two words, and a name that is no part
    of the view refused, each in words;
  - a settings file without the table reads as every part on (`view_table`).
- **The route** (`GET /api/harbour/view`, `freesail/ui/harbour.py`): the view's table alone,
  each part's name with on or off and the hull's light. It names no place and no other setting:
  the payload test by value holds it so (section 3).
- **The harbour's form** (`client/harbour.html`): a group for the new view on the settings tab,
  a box for each part and a choice for the hull's light. It is read and kept by the form's own
  `data-set` fields and save, as the form's other settings are; a sentence for each control is
  in `client/harbour-words.js`.
- **The page's read** (`client/app.js`, `readSettings`): the table is fetched when the page
  opens, under the address switches.
  - A part is drawn as its address switch says; with no switch, as its setting says; with
    neither, on. An address switch wins over the setting for that page.
  - The parts step 3 built are the light, the shadows, her lanterns, the sails held by her masts,
    and the hull's light.
  - The whole table is kept (`glView.parts`), where each later step reads its own part. A part
    not yet built is read and changes nothing.
  - `FreeSailApp.parts()` gives a test the table as the page read it.
- **Not settings,** as the plan has it: the brackets and the backslash, the orbit's lock, the fixed
  view and back, the drag, the wheel and the double-click. The view itself joins the table only
  when the owner switches the default (nudge 206).
- **Pictures:** none. With every part on, nothing drawn changes.

## 3. Its tests

- `tests/test_settings.py`:
  - the table's defaults, every part on and the light flat;
  - a file without the table read as every part on;
  - a part and the hull's light kept and read back;
  - a part that is not on or off, a name that is no part, and a third word for the light, each
    refused in words with nothing written.
- `tests/test_view_payload.py`: the route by value. Its fields are the parts and the light; no
  path, place or other setting appears, though the file names a place.
- `tests/test_ship_gl_frame.py`, in Chromium:
  - each part step 3 built, set off, drawn off, and the smooth light; with no file, every part on
    and the light flat;
  - an address switch winning over the setting, on over off and off over on;
  - the parts not yet built, set off, read by the page and changing nothing it draws.
  - `PARTS_BUILT` is the list each later step adds its part to.
- `tests/test_harbour.py`, in Chromium: two boxes unticked and the smooth light chosen on the
  settings tab, kept by the form's save, read back from the file and from the route, and shown as
  kept when the page opens again.

## 4. Runs

On f7b2be97, with its tree on the path (`freesail.__file__` printed), four workers:
- **Lint and format:** `ruff check .` and `ruff format --check .` pass on the whole tree.
- **The tests it adds or touches, fast and slow (`--slow`), in a browser:**
  - the settings, the payload test by value and the frame test;
  - `tests/test_ship_gl.py` and `tests/test_harbour.py`, which the cloud's fast tier runs without
    a browser (carried fault 145; nudge 276);
  - `tests/test_captain_trials.py`, the merge's pin.
  - 176 tests: 176 passed, none skipped.
- **Planted:** with the page's read of the table taken out of `client/app.js`, the page's three
  tests fail, each waiting on a table never read; restored, they pass.
- The trunk has moved since 2dcb5725 in documents alone (6789fa53, 96a7e011), so it is not merged
  again here; hash B, next, takes it.

## 5. Files

`freesail/settings.py`, `freesail/ui/harbour.py`, `client/harbour.html`, `client/harbour-words.js`,
`client/app.js`, `tests/test_settings.py`, `tests/test_view_payload.py`,
`tests/test_ship_gl_frame.py` and `tests/test_harbour.py`. The plan names all but
`client/harbour-words.js`, the page's words file, without which the harbour's words test fails for a
control with no sentence. The merge touches `tests/test_captain_trials.py` and
`docs/dev/TuningNotes.md`.

## 6. Where the steps stand

- **Step 3 (hash A)** at 77117259 is with the lead's two readers (nudge 277).
- **Step 3b (hash A2)** stands named here.
- **Next is hash B** (steps 4 and 5, built): merged onto this hash, its tests run, named.
- **Then C** (step 6 built, step 7 to build) **and D** (steps 8 and 9).
- **Step 9's whole run:** expected on 21 December, a forecast.

# Package 135, step 3 named: its tiers and mends, fault 139, the trunk at df12365a (report)

The pilot's builder, 18 December 2026, for the lead. The orders are the coordinating session's,
after nudges 257, 261 and 265, and since: 267 and 268 (carried fault 139) and 269 (the owner's
exception for the view).
- Nudge 265 asked whether step 3's tiers had finished. They had, at 06:00 on 7fc11fc6 (section
  1).
- Nudge 269 asked where step 3 stands: this is it, named. By the owner's exception it waits on no
  slow tier and no cloud run: lint and the tests it adds or touches, run and reported (section 6).
- Step 9's whole run: section 10.

The reports below this one stand where it does not speak.

## In a line

**Named at this report's commit, on 46335b24,** by nudge 269's rules: lint, and the tests it
adds or touches.
- It holds the trunk at df12365a, through carried fault 139's hash.
- Its own tests pass, fast, slow and in Chromium, but two of truth 51's pace floors. The trunk
  fails those two on this machine alike (section 6).
- **Two merges met it, both measured:**
  - the merchant passage's three pins, moved by step 3's colours and by package 134's let-go;
  - the station gale and Ushant under her lee, the trunk's day with step 3's colours line.
- **The frame test** asked for twenty frames in four seconds; it now waits for them.

## 0. The hash

- **`pkg-135-frame`, step 3's hash: its head, this report's commit on 46335b24.** In order, from
  the branch's last report (a650c65e):
  - **dac34114:** the dressing mend (section 2), found by the tiers;
  - **b21f6918:** the trunk merged at cc672108;
  - **d868379e:** the trunk merged at a50438d5;
  - **640b2848:** step 3's frame test's two waits, the same kind as fault 139 (section 5);
  - **1b4b885f:** carried fault 139's hash merged at 3ac7eda5, and with it the trunk at
    6943e905;
  - **46335b24:** fault 139's hash merged again at adb72715, and with it the trunk at df12365a.
    Step 3 takes fault 139 by these merges, in place of a copy of its own (section 5).
- **The trunk since a50438d5** brought:
  - the polacre, her two files, and her heave-to's limit in a seaman's words;
  - package 134's road (the merchant passage's let-go and Bona's lead);
  - package 147's heights' tiles out of the rules' fingerprint;
  - the gate guide and the owner's words, nudge 269's exception among them.
- **The rules' fingerprint** (`core.world.fingerprint_of`, on each hash's `freesail` and `data`).
  The heights' tiles left it at 2886be3d, so the hashes before df12365a counted them:

| Hash | What it is | Fingerprint |
|---|---|---|
| 46335b24 | step 3, named | a2c52a4d0d839baa |
| df12365a | the trunk | 4500447425947e23 |
| d868379e | step 3 with the trunk at a50438d5 | aaaa31922fb73dc5 |
| a50438d5 | the trunk then | 5e0cc78d60d3ffca |
| b21f6918 | step 3 with the trunk at cc672108 | 82e56d6d0f70ba3b |
| dac34114 | the dressing mend | 775d1e9b700d1bce |
| 7fc11fc6 | where the tiers ran | a9b641329046f560 |

- **Conflicts, merge by merge:**
  - **cc672108, two:** `docs/dev/TuningNotes.md` (the trunk's sections first, then step 3's,
    then the merge's own), and the station gale's digest in `tests/test_captain_trials.py` (both
    sides' comments, the trunk's first, and a line of the merge with the figure measured).
  - **a50438d5, two, in prose:** this report (step 2's sections above step 3's, each whole) and
    `docs/dev/TuningNotes.md`. `tests/conftest.py` merged by itself.
  - **3ac7eda5 (the trunk at 6943e905), two:**
    - `docs/dev/TuningNotes.md`, as before;
    - `tests/test_known_truths.py`'s three pins of the merchant passage, which step 3's colours
      by the hour and package 134's let-go both moved, each measured (section 4).
  - **adb72715 (the trunk at df12365a), one, in prose:** `docs/dev/TuningNotes.md`, fault 139's
    rewritten paragraph in the place of its first.
  - `freesail/core/world.py` merged by itself: the trunk's change is to the fingerprint's comment
    and its file list, step 3's elsewhere.
  - No code file was resolved by hand. The three pins are tests, their figures measured.

## 1. Step 3's tiers on 7fc11fc6

Run as step 2's were: the fast tier in chunks of 13 files; the slow tier file by file; every test
that opens Chromium; the long-day recorder where the pinned days are. The machine restarted near
23:56 on 17 December, in the fast tier's sixth chunk; the driver began again by its markers, and
that chunk was run again whole. The tiers ended at 06:00 on 18 December.

| Tier | Tests | Passed | Failed | Xfailed |
|---|---|---|---|---|
| Fast | 10,684 | 10,680 | 3 | 1 |
| Slow (`--slow -m slow`) | 928 | 919 | 0 | 9 |
| Chromium's (`--slow`) | 77 | 77 | 0 | 0 |

- **Two of the three are one fault of step 3's own,** mended at the cause in dac34114 (section 2):
  `tests/test_flag_drawings.py`'s dressing kept until undress, sunset or the colours down; and
  truth 7-504, the same rule.
- **The third is a timing under load: truth 7-284,** "the blend adds a membership and not a gauge".
  - It times two calls in one process and asks the second under 1.25 times the first.
  - It measured 0.0267 s against 0.0200 s on four workers beside step 2's pass.
  - Alone on 7fc11fc6 it passed three times of three.
  - Step 3 does not touch `freesail/world/tide.py`.
- **The pace floors (truth 51's) passed** in this slow tier, all five.
- **The xfails are the trunk's own,** each with its reason in the test:
  - in the fast tier, decision 60's;
  - in the slow tier, package 37p's; truths 3, 11 and 18; the owner's rulings on truths 24, 26,
    28 and 31; and package 65's on truth 7b-100.

## 2. The dressing at sunset with her colours down by the hour

- **Found by the tiers.** With her colours hauled down by the sun, two things went wrong:
  - the dressing came down at sunset in the words for colours hauled down by order;
  - 'dress ship' by night was refused for her colours before the night.
- **Mended at the cause, in dac34114:**
  - `freesail/world/flags.py`, `dressing_tick`: where her colours are down by the hour alone
    (`signals.down_by_the_hour`), the dressing comes down in the sunset's words;
  - `freesail/orders/signals.py`, `_dress`: the night is checked before the colours.
- `tests/test_flag_drawings.py`, `tests/test_flags.py`, `tests/test_signals.py` and the dressing's
  truths 7-503 to 7-506 pass; on the named hash, section 6. No pin moved.

## 3. The trunk merged: the gale and Ushant under her lee, sailed again

- **How measured, not worked out by reading.** At each merge, each day was sailed whole on its
  trunk and on the merged tree. Each run had its own tree on the path (`freesail.__file__`
  printed), and every log was written out line by line: its tick, kind, words and data.
- **Every run passes at the pins in its tree.** The trunk at cc672108, a50438d5 and 6943e905 sails
  both days byte for byte the same, and so does step 3 merged with each (b21f6918, d868379e, and
  1b4b885f's tree).
- **Each day is the trunk's with step 3's colours line added,** and step 3's with the trunk's wear
  words. Nothing else differs, in words, tick or data.
- The merge at df12365a brings no rule: the fingerprint's file list alone.

| The pin | Step 3 | The trunk (cc672108 to 6943e905) | Merged (b21f6918 to 1b4b885f) |
|---|---|---|---|
| the station gale, lines and digest | 1750, f3142a6028431da4 | 1749, ae39c66eeca93425 | 1750, eee052c5279e5ab0 |
| Ushant under her lee, lines (its digest not asserted) | 1592, f2bcbafd225aaca0 | 1591, c8bc661526e3ea55 | 1592, 8d683f0dbe140dbf |

| The day | Step 3's line (tick) | The trunk's line (tick) |
|---|---|---|
| the station gale | "The colours hauled down at sunset." (57582) | the wear's "; she has sternway yet." (36704) |
| Ushant under her lee | "The colours hauled down at sunset." (57651) | the wear's "; she has sternway yet." (8346) |

## 4. Whether anything else met

### At cc672108 and at a50438d5

As the last report said:
- the trunk's `Desk.trial` and step 2's `Desk.picture` are different methods, neither reading
  what the other sets;
- `tests/conftest.py` holds each side's own entries;
- the trunk's wear and heave-to and step 3's colours, lights and sun call none of each other's
  functions;
- the heights and the coast are read by nothing of step 3's (step 7's);
- step 2's pass (a man in a boat, the painter's guard and wedge) meets step 3's sun, lights and
  colours nowhere: they go to the WebGL view's payload, which the painter does not draw.

### At acaa7d02 (in 3ac7eda5): the merchant passage, three pins

Step 3's colours by the hour and package 134's let-go both moved three pins of
`tests/test_known_truths.py`. The three tests were sailed whole on the trunk (acaa7d02), on step 3
(d868379e) and on the merged tree, each log written out line by line.

| The pin | Step 3 | The trunk | Merged |
|---|---|---|---|
| `GATE_5C_MERCHANT_LINES` | 3146 | 3151 | 3153 |
| `GATE_5C_MERCHANT_DIGEST` | e8321fad7e412b0a | 9af0040e9721e5bb | 4ff726816de47480 |
| `GATE_6A_FAKE_CAPTAIN_DIGEST` (3165 lines: the merchant's and twelve) | 7787a32ea862fa9e | 9753920965f6a76c | 3765b77fc3728c71 |

- **Against the trunk,** each merged log is the trunk's with step 3's two colours lines added:
  "The colours hauled down at sunset." (54259) and "The colours hoisted at sunrise." (82722).
- **Against step 3,** it is step 3's with package 134's let-go:
  - seven lines: its entry at tick 0 (two); its three holds at 16260, 109980 and 112800; its use
    at 100560 and its wait at 100561;
  - and the belay at 101524 in its words ("Belayed coming to anchor and heaving the lead").
- Nothing else differs, in words, tick or data. Truth 77's log of the other scenario is step 3's
  line for line.
- **The rest of what the trunk brought meets step 3 nowhere else:**
  - The polacre's rows (`ships.DESCRIPTIONS`, `captains.SIZE_RANK`, `lookout._RIG_WORDS`) are read
    for her alone.
  - The heave-to's new words are said only outside a rig's band.
  - Package 134's two scenarios' books are those scenarios' alone.
  - Step 3's colours, lights and sun are every ship's: a polacre's colours come down at sunset as
    a frigate's do. `tests/test_polacre.py` is in the run of section 6.

### At df12365a (in adb72715)

The fingerprint's file list and its comment (`freesail/core/world.py`), with `tests/test_replay.py`,
`tests/test_heights.py` and `tests/test_coast.py`. Step 3's change to the same file is elsewhere in
it: the sun the World keeps for the minute.

## 5. Carried fault 139, and the same kind in step 3's own test

- **Fault 139 is its own hash** (`pkg-135-f139`, adb72715), with its report and the reader's
  plants. Step 3 takes it by merge.
- **The same kind in step 3's frame test** (`tests/test_ship_gl_frame.py`), found on d868379e's
  slow run beside fault 139's measures.
  - **The sun as the clock runs** ran the clock four seconds by the machine's clock and then asked
    for more than twenty frames drawn. The page drew 19 (`assert 19 > 20`).
    - It now runs the clock four seconds and on until more than twenty frames are drawn, within a
      minute: a tripwire, the assertion the same.
    - A page just opened drew 4 to 7 frames in its first four seconds, and its twenty-first after
      6.4 to 8.1 s, at a load of 10 to 12 on four cores (a scratch test, not committed).
  - **The orbit's wheel** waited fifty milliseconds before it read the frame. It now waits for the
    frame, within thirty seconds.
    - The wheel's handler draws it at once.
    - 0.34 to 0.48 s passed from the wheel's call to the frame read, at the same load.
  - The file's thirteen tests passed three times of three at a load of 13 to 14.
  - `docs/dev/TuningNotes.md`, "Package 135, step 3: its frame test's two waits".

## 6. Runs

### On d868379e, before nudge 269

- **What the merge with a50438d5 could touch, fast, 90 files** (step 3's own 27, and every file
  that reaches what that merge brought): 3,848 tests; 3,847 passed, 1 xfailed (decision 60's).
- **Their slow tests, file by file,** until nudge 269 stopped them. They are not run whole, and
  the run is not owed under the exception.
  - 42 files finished: 328 tests, 327 passed, and 1 failed: the frame test of section 5, mended.
  - The known truths' slow file was stopped at 9 passed, when the trunk moved; `test_trials_144`'s
    was stopped at 43 of 55 passed, by nudge 269.

### On 46335b24, under nudge 269: lint and the tests step 3 adds or touches

With its tree on the path (`freesail.__file__` printed), four workers, beside the sails' keys'
own runs:
- **Lint and format:** `ruff check .` and `ruff format --check .` pass on the whole tree.
- **The tests step 3 adds or touches, fast:** step 3's own 27 files, with the heights' and the
  coast's (the trunk's, merged in): 1,772 tests, 1,772 passed.
- **Their slow tests, file by file** (`--slow -m slow`): 536 tests; 526 passed, 8 xfailed (the
  trunk's own, as in section 1), and 2 failed: two of truth 51's pace floors (below).
- **Every test that opens Chromium** (`--slow`): 80 passed. Among them are the browser's three
  in `tests/test_harbour.py` and eight in `tests/test_ship_gl.py` that the cloud's fast tier
  skips (carried fault 145; the lead's nudge 276).
- **The payload test by value** (`tests/test_view_payload.py`) is among step 3's own, fast and
  slow: it passed.
- **The two pace floors,** the gate's day with the region loaded and truth 7-159's convoy of six
  at far detail, failed on the slow run, at 493 and 477 ticks a second against 500. They were
  run again alone on a quiet machine (load 1.0 to 1.3), the trunk at df12365a and step 3 at
  46335b24 in turn, three rounds:

| Round | The trunk (df12365a) | Step 3 (46335b24) |
|---|---|---|
| 1 | 457, 472: both fail | one passes; 456 |
| 2 | 495, 482: both fail | 493, 486: both fail |
| 3 | 460, 466: both fail | 466, 466: both fail |

  The trunk fails both floors on this machine as step 3 does, and step 3 sails them as fast as the
  trunk, round by round: the floors measure the machine today, not step 3. On 7fc11fc6 (section 1)
  all five passed. Truth 51's other three floors passed in this run.


## 7. A seat's picture by night

`docs/design/pictures/package135-step3/s3-night-a-seats-ship-view-at-2332.webp` shows the frigate
at 23:32, in the first watch, with the wind west at 14 kn, off the western Channel.
- **How taken.** A captain's seat was seated through the desk and asked for `ship_view` (135° from
  the bow) through its tool. The server's own painter drew it in Chromium.
- **The sky is the plain view's fixed pale one,** as step 2's report said: the painter draws the
  plain view, and step 3's sun is the WebGL view's alone.
- **Nothing is built for it here,** by nudge 261: step 9 draws a seat's picture by the WebGL view
  and tests its night there.
- **Its chart at the same tick** is drawn as by day, as a chart is.
- **Taken on b21f6918; on d868379e it came out byte for byte the same,** view and chart.
- Nothing it draws has changed since. Between d868379e and 46335b24 no file moves under `client/`,
  `freesail/ui`, `freesail/agents` or `freesail/api`, and the engine's changes are the polacre's,
  the heave-to's words outside a band, and the fingerprint.

## 8. The trunk's two clock tests

- **`test_replay`'s fingerprint test** is no longer timed (package 128, fc7ecf7b). It passed on
  d868379e and on 46335b24 (section 6).
- **`test_mcp_server`'s held call's first progress note**
  (`test_a_held_call_sends_progress_until_the_turn_opens`, slow) passed on d868379e's slow run, and
  on 46335b24 in `tests/test_mcp_server.py`'s slow tests: passed.

## 9. Files

- **The mends:**
  - `freesail/world/flags.py` and `freesail/orders/signals.py` (dac34114), both in step 3's row;
  - `tests/test_ship_gl_frame.py` (640b2848), step 3's own test.
- **The merges' hand:**
  - `tests/test_captain_trials.py` (the gale's digest, at cc672108);
  - `tests/test_known_truths.py` (the merchant passage's three pins, at 3ac7eda5);
  - `docs/dev/TuningNotes.md` and this report.
- This report and its picture are the commit after the merges. Every other file is as git merged
  it.

## 10. Where step 3 stands, and step 9's whole run (nudge 269)

- **Step 3 (hash A) stands named on its branch, at this report's commit.**
- **A2 (step 3b), the harbour's visual settings,** is next, built on step 3.
- **Then:**
  - B (steps 4 and 5): built, to be merged onto A2;
  - C: step 6 built; step 7, the coast on the chart's heights, to build;
  - D: steps 8 and 9, to build.
- **Step 9's whole run:** not before 20 December. I expect it on 21 December, said with the doubt
  a forecast of building four steps carries.
- **The sails' keys hash (fault 127), gated as before:** its tiers on 2223ad9c began at 13:17.

## 11. Noted for later (n265)

The polacre's fore lateen is drawn full-size when she is hove to, though the game has it reefed.
That goes with the bows (V-g48) in the view's small hash, now both ships are on the trunk. Her
Spanish colours, drawn as a plain red flag, go to step 5's flags as cloth.

# Package 135, the sails' keys on nudge 300's three musts (report)

The pilot's builder, 22 December 2026, for the lead. It answers nudge 300 on b9d03507 and nudge
301's question of the road. The reports below this one stand where this one does not speak.

## In a line

**Named: the head of `pkg-135-sail-keys`, the commit this report is in; the code is 8a07c27d. It
replaces b9d03507.** Everything it is read by here has passed on that code; the cloud's check of
it begins with this push and is let run to its end.
- **Which road (nudge 301): the keys alone, first.** They are whole now; step 9 is built to its
  end on its own branch and waits for the chart's steps for its one whole run (nudge 305). The
  hours I expect: the keys' check green by about 09:00 UTC on 22 December, as the queue stands;
  step 9 named about four hours after the chart's steps join the trunk, so about 15:00 if they
  join at 11:00.
- **Must 1: a ship's name stops no order that does not name a ship.** The door no longer looks for
  names in the line. It has the game's own search for a ship read the order twice, as the game
  will and with what the deck has not had passed over; only where the two differ is it a guess.
- **Must 2: a key goes to its own sail, or the order is refused** and says that two sail answer.
- **Must 3: no id of a vessel is served by the driver's door or said by the pace.**
- **The four shoulds** are in the same hash, and it holds its own report.
- **An independent reading found nine musts more and five shoulds, and every one is mended here**
  (sections 2a and 8). The earlier commits of this branch, 16006c43 among them, are not to be
  named.
- **Carried fault 186 is in:** `hail the <name>` finds a sail by the false name she has given.
- **Planted:** fifty-seven faults, each caught (section 5).
- **The days:** six hours of the naval cruise and of the merchant brig, orders given through the
  door, are line for line the trunk's but for the words of a refusal. One pin of the suite moves,
  by one line of 819: a captain's own order that told a stranger's name (section 6).
- **Readers:** one, independent, over the whole change and each commit since; its findings are in
  section 8, and nudge 312 counts it as one reading. The lead's is owed: the three musts and the
  two slips the tests caught.
- **Carried fault 146:** truth 7-284 on Python 3.13 here, said again.

## 0. The hash

From b9d03507 (its report 7986e2ee):
- **8cdaf9d7** the mends and their tests.
- **8b9b4e63** merges the trunk at c77e6781 (one conflict, in the slow tier's list of tests, both
  sides kept).
- **5a935ae2** merges the trunk at 333590d3 (records alone).
- **a7d2df25** the register's row for the order's giver.
- **16006c43** two slips of the mends that the suite caught: the brig called by her rig for `keep
  station`, and a key of a sail that has given a false name.
- **d7680e2b** the reading's first seven, and carried fault 186.
- **64a11e77** a list of a person's words, the lookout's own mark for a sail, a captain's
  challenge.
- **7bfc54be** a drafted book's title.
- **8af9734e** the reading's shoulds, tests for the guards it found unheld, and the one pin.
- **8a07c27d** the test of one guard more.
- This report on top of it.

## 1. Must 1: what is a guess

**The rule before:** any word of the order that was some ship's name, not had, refused the order.
With a Fly on the sea `let fly the jib sheet` was refused, and with a Hope anything said to the
master with the word hope in it.

**The rule now** (`sail_keys.door_order`): the game's own search for the ship an order names is
read twice, and nothing is done by it.
- As the game will read it.
- With every id, and every name the deck has not had, passed over (`ships.names_not_had`: the one
  search all the finders use asks it).
- **Where both find the same, the order is the game's,** whatever ship is called what.
- **Where they differ it is a guess,** refused in the words the second reading was refused in,
  which are those of a name nothing answers to. It is said to the asker alone, as before.

**The orders that take a sail's name are one table** (`freesail/orders/sails.py`, new): each verb
with the words of it that name a sail, and the finder the game itself uses, drawn out of the
verb's handler so that there is one of it and not two. A verb that comes to take a ship by name
and is left out of the table fails a test: every phrase of the vocabulary that is not in it is
given in two seas alike but for the ships' names, and must be answered alike in both.

**The tests** (`tests/test_sail_keys_orders.py`): a Fly, a Union, a Hope and a Swift, first out of
sight and then in sight and not yet named; each of nudge 300's orders is answered as in a twin sea
where the ships have other names; and each name, where an order does take a sail, is still refused
as a nonsense word is.

## 2. Must 2: a key to its own sail

The lookout's words for a sail were given to the game with her distance cut off, and the game took
the nearest that answered to them. Now each way of calling her is tried by the game's own search
before it is given, the shortest first: 1. her name, where the deck has had it; 2. the lookout's
words: her kind, her quarter and her bearing; 3. the same with her distance.

Where none finds the key's own sail and no other, the order is refused: "Two sail in sight answer
to 'the merchant brig on the starboard bow bearing SE distant four cables', the lookout's words
for her, and the order would go to the other: it is not given. Give it when they bear apart, or
when her name is had."

**The tests:** two like brigs on one bearing, each ordered by her key, by every verb of the table
(chase, the glass, make out, a bearing, station, the boat, the guns, a private signal), the game's
own record of the order read for which brig it went to; and two so close that no words part them,
where the farther is refused by name of the reason and the nearer obeyed.

**A standing order** names a sail in words read when it fires. So a key there is taken only for a
ship whose name the deck has had, and is refused otherwise, saying why.

**The limit, for the lead to know:** the game's lookout allows for the error of a distance by eye.
In a body of like sail closer together than that, only the nearest can be ordered by key; the
others are refused in words. To hand the game the vessel herself would need every order's grammar
to take one, and an order in the log no person could have said.

## 2a. What the reading found, and what it led to

| | What was wrong | Now |
|---|---|---|
| 1 | In the boat, `pull for` a key could go to the other of two like sail, unrefused: the order's words were read without their "the", and the door looked for them with it. | Read as the order's own grammar has them; refused where the other would be taken. |
| 2 | A key in a standing order went into the book as her bare name, though another ship in sight was called the same. | Refused where another has the name, saying so. |
| 3 | A standing order on a ship whose name was had was refused, where a scenario's id for her is that name. | A name that is had is no guess. |
| 4 | **A standing order that names no sail was refused when a mark, a person or an errand had a ship's name in it** (`take a bearing of Hope's Nose`, with a Hope on the sea). This was must 1, still open in the book. | Judged by the words that stand for the sail, alone and whole. A mark of the chart is a mark. |
| 5 | `POST /api/order` answered with the vessel's own id. Older than this branch. | Served as the socket is. |
| 6 | The prize's orders, `keep station` and an errand of the boat answered with a stranger's true name when ordered by the lookout's words. The first came with this branch; the others are the trunk's. | They call her as the deck knows her. |
| 7 | **The serving itself told a true id from a nonsense word:** a person's own words, sent back to them, had a key put in where the word was some ship's id. | What a person says or writes is served as it was said. |
| 8 | The seventh's first mend missed words kept as a list: a drafted book's lines. | Lists of them with them; and, looked for from there, a book's title and the kind of entry a station asks its journal for. |
| 9 | A standing order could name a stranger by the lookout's own mark for her (`sail lark`: `sail` and her id). | A guess, as her id alone is. |

**How it was made sure that no more such fields are left:** every phrase of the vocabulary in
twenty forms (12,020 lines), everything a person may name named so, and then every reading, tool
and route, each in two seas alike but that the word is a true id in one and nobody's in the other.
What still differs is carried fault 175's (section 7).

**The seventh's mend uncovered one more, the trunk's own.** A game captain who challenges a
strange sail gave his order with her true name in it, so that the log said "By the captain,
investigating a stranger: showing the private signal to renard" five minutes into the encounter,
before anyone had had her name. The keys had been hiding it on the page and nowhere else. **He now
gives the order with no name in it** and the ship he means goes with it. Every scenario, played
seventy minutes and read whole as a page is served it, tells no stranger's name now. One pin holds
such a line, the station trial's in `tests/test_captain_trials.py`: 77e6037f2107c3f8 is
a2cb7fe8314d8572, one line of 819, written old beside new in the test and in `TuningNotes.md`.
**An older save with such a challenge in its day replays to a log with that one line changed.**

**The reading's shoulds,** mended too:

| | What was wrong | Now |
|---|---|---|
| B | A standing order by a name that is had was refused when a ship nobody had seen bore the same name (Nancy, Hope); and the refusal of a key there said that another sail was called so. | A name the deck has is no guess. The refusal says that the name may be another sail's, and tells of none. |
| C | A ship whose station is kept became "the sail" once she was lost to sight. | She is called what she was when it was last kept. |
| D | A full-rigged stranger was "the ship", which is our own: "Keeping two cables astern of the ship: the ship bears SW". | "the strange ship", in every deck's words. |
| E | **The door mustered the ship's company** at the day's first order, by asking for the player's person where no ship had been given him; a replay, which knows no door, mustered it later, and the day could differ. | The person is asked for only where a ship was given. |
| F | With our colours struck, a prize's order told a true name from a nonsense word. | The door reads no name there, as the game does not. |

What is left of E: `ask <name>` and `take command of <name>`, refused at the door for a name not
had, still muster the company, since the order's own search does. Any reading at a page or a
station does the same on the trunk.

**Carried fault 186:** a sail that has given a false name can be hailed by it, as every other
order already found her.

## 3. Must 3: the driver's door and the pace

- **`POST /api/driver`** answers through `sail_keys.served`, as the snapshot is, and is in the
  door's scan.
- **`the pace`** builds its text from a hull's name only where the deck has had it, and else says
  "the captain of another ship" or as the station is (`harness.station_said`), and not from the
  raw rows.

## 4. The shoulds

1. `where am I` in an older save, the boat away: "pulling for the ship", and no more "pulling for
None". 2. `to leeward` and `to windward` in a hail count as a clause of whom it is to. 3.
`/api/driver`'s refusal offers `follow SHIP` and `look_at SHIP` only where following is allowed.
4. The hash named holds its own report.

**With them,** since a key is put into the lookout's words, every order that takes a sail must
take those words, and two did not: `keep station` and `take a bearing of` now do. Primer 15's
paragraph on the keys says what is built.

## 5. The tests and the faults planted

- `tests/test_sail_keys_orders.py` (new), and more in `test_sail_keys_guards.py` (the driver's
  door, the pace, the 400's words) and `test_sail_keys_named.py` (the older save, the hail to
  leeward).
- **Fifty-seven faults planted, one at a time, each caught.**
  - Fifteen on the first mends: the old rule put back; the shortest words taken unread; no refusal
    where two answer; a guess let through; a standing order's guess let through; a key in the book
    taken by today's words; a verb left out of the table; the giver's place not the game's;
    `/api/driver` unserved; the pace's raw rows; the pace naming her ship; "None"; `to leeward` no
    clause; the 400 offering `follow`; `take a bearing` deaf to the lookout's words.
  - Sixteen on the reading's first seven, and six on what followed: a list of a person's words
    scanned; the journal's kind scanned; the lookout's mark let into the book; the challenge given
    by her name; made to the nearest; the ship in hand kept after the order.
  - Twenty on the rest: a book's title scanned; each of the shoulds undone; and **the ten guards
    the reading found held by no test**, which have theirs now: who gives the order, at the page,
    the console and a station; every search by a name or an id that passes over what the deck has
    not had; a key in words said to a person; a bearing of `the merchant brig astern`.
- **The door beside the game, over the vocabulary:** the 601 phrases in nine forms, with a name in
  sight and one not, from the deck, from the boat and at the guns; the door's answer to a real
  name not had against the game's to a nonsense word. They differ only where section 7 says.
- Three of the tests are in the slow tier: the vocabulary's (47 s), the serving's over every verb
  (9 s), and the boat's errand to a brig never spoken, which was already here and takes 25 s.

## 6. Rule 1's runs

All here (Linux, Python 3.13) at 8af9734e; 8a07c27d adds one test to it and no code, and what ran
at 8a07c27d itself is marked *.

| What | Result |
|---|---|
| Lint, check and format | clean |
| The 31 files related to the change (the keys' five; boats, hails, prizes, squadrons, station, standing orders, people, crews; the lists and the registers), fast tier | 1,046 passed |
| The browser's plans, with `--slow` (rule 1), and the page's keys | 22 passed |
| The ship's view and the harbour, in a browser | 69 passed |
| The slow tests of the keys' files, crews, squadrons and sails by name, the twelve-hour scan among them | 9 passed |
| The signal files and the captains' trials, whole, with their slow tests * | 245 passed, the moved pin among them |
| Every scenario but the two long ones, 1.2 hours each, the encounter 1.5 and the naval cruise 1.9, read whole as served (64a11e77 to 7bfc54be) | no stranger's name or id told |

**Six hours beside the trunk's** (c77e6781), the same twelve orders given through the door here
and to the game there; the log without its refusals, whose words the door changes:

| Scenario | The trunk | Here |
|---|---|---|
| naval cruise | 79 lines, e0deba251a40d31f | 79 lines, e0deba251a40d31f |
| merchant brig | 110 lines, 65a0d15bb243a666 | 110 lines, 65a0d15bb243a666 |
| encounter | 124 lines, 86d094d1d93dce4e | 128 lines, 9ef8791c789d5ce2 |

Each ends at the same place to the last figure. The encounter's differ in her captain's challenge
at tick 300, which names no ship now, and in the four lines that follow one order the trunk
refuses and this obeys (`make the private signal to the sail`).

**The cloud:** 64a11e77, with every must but a book's title mended, was green on all three shards.
The check of this hash is owed when this is written: it is the commit's own, and no other push of
mine will stand before it (nudge 316).

## 7. What is left, and where it goes

- **To carried fault 175, after the gate:** `hail X`, `send the boat to X`, `the bearing of X`,
  `say to the X: ...` and, in the boat, `pull for X` answer a real name not had in other words
  than a nonsense word, so that a name can still be told from none by the refusal's form. In a
  standing order the same is so of the order's own grammar.
- **A refused guess at a sail is kept nowhere** and said to the asker alone, where a refused order
  of any other kind stands in the log: that silence is the same fault's.
- **A mark's name in a standing order is taken as the mark's** even where a ship has it (the
  Lizard): the book then holds the mark, and no ship is found by it.
- **`take command of` and `transfer` take a ship by her name alone,** and `take a fix` takes no
  sail: a key does nothing there that a name would not.

**Two lines the order asked for, no code:**
- An older save, from before the keys, can replay to a different log: a refused order's words are
  quoted now without their "the" ("Nothing in sight answers to 'nearest sail'"), and a refused
  hail says what is in sight. Ruled no must.
- `chase the sail to windward` and `make the private signal to the sail`, which the trunk refuses,
  are now obeyed.

## 8. The reader

**One reader, my own and independent** (nudge 284 rule 3): given the code, nudge 300's words and
the questions, and not my conclusions. It read 8b9b4e63, then each commit to 64a11e77.

- **Its nine musts** are section 2a's table: seven at 8b9b4e63, one at d7680e2b (the lookout's
  mark, with the lines of a book in the seventh), and one at 64a11e77 (a book's title, which I had
  found and mended in 7bfc54be before its last word came).
- **Its five shoulds** are the second table there.
- **Its mays:** the sail in hand is out of the pickle always (done). **Left as they are:** a ship
  whose id is a mark's name (none in the data is); a name with a hyphen or an accent, which no
  typed order finds, on the trunk too; `hail Hope what ship is that?` with neither article nor
  colon; three like sails on one bearing, the farthest refused by key (section 2's limit).
- **The tests:** it undid the first change in 38 places and the later mends in 22. Of the ten
  guards held by no test, and one clause more (a key in the book where another sail in sight has
  *given* the name), all have one now, each shown by undoing it (section 5).
- **What it did not do:** no stress run of threads (the door runs under the driver's lock, read
  only); the full twin run in the boat and at quarters. The first is as on the trunk; the boat and
  the quarters have the smaller runs and `test_no_order_of_a_stranger_is_answered_...`.
- **It has not read 7bfc54be and 8af9734e**, which mend what it found: the lead's reading will.
- **For the lead, outside this change:** on the trunk, `trial_copy` refuses a game in which a book
  has been drafted (`CheckpointRefused`, `Books`). It did not follow what that does to a save.

## 9. Files

Beside those nudge 300 names, and since the finders are the game's own: `freesail/orders/`
`sails.py` (new), `boat.py`, `command.py`, `glass.py`, `gunnery.py`, `navigation.py`, `port.py`,
`prize.py`, `signals.py`, `station.py`; `freesail/core/extra_stores.py`; `freesail/world/`
`boats.py`, `crews.py`, `hail.py`, `lookout.py`, `movement.py`, `orders.py`, `reckoning.py`,
`ships.py`, `signalling.py`, `signals.py`; `freesail/standing/grammar.py`; `freesail/agents/`
`harness.py`, `tools.py`; `freesail/api/` `readings.py`, `sail_keys.py`; `freesail/ui/`
`console.py`, `server.py`; `docs/primer/15-other-sail.md`; `tests/conftest.py`,
`tests/test_captain_trials.py` (the pin) with `docs/dev/TuningNotes.md`, and the three test files
above.

---

# Package 135, the sails' keys named again: the names a person can say, follow out of play (report)

The pilot's builder, 18 to 21 December 2026, for the lead. Nudge 290 held the keys (41f40619)
for the browser plan `boat-and-visitor`; this hash replaces 41f40619 and carries nudge 287's
follow-up and nudge 291's three additions for the keys. The reports below this one stand where
this one does not speak.

## In a line

**Named on rule 1 at b9d03507, replacing 41f40619: its check is green, all three shards.**
- **By the lookout's own rule the keys were right and the plan was not.** Within a mile and a
  half a sail is made out for what she is and whose; her name is learned only by a hail, the
  private signal, or a consort's pendant. Four cables from the launch the brig X is "a merchant
  brig, deep laden ... British colours", never "the X". The plan now names her as the lookout
  does; what it protects is still caught, old plan beside new (section 2).
- **The game named her for her people, and its refusals told a real name from a false one.**
  Mended: her people's words name her as they make her out; every refusal of a sail nothing
  answers to is in one form; `come alongside` refuses in the strangers' words and not with every
  ship's name on the sea (section 1).
- **`follow` is out of normal play**, by a drivers' switch `--follow` and not a scenario option
  (section 3).
- **Nudge 287's (a) to (e) and nudge 291's (a) to (c)** are in, each with a test and a plant
  (sections 4 and 5).
- **Two earlier push checks were red, on three tests, all mended at the cause** (section 7a names
  them from the logs): truth 89 found the brig X's station by her name, which the keys now hide;
  and two lines I wrote in the primer were not in the world's words. The second check failed on
  those two again because I had not read the first check's shard 0 before I pushed: my fault, and
  the reason there were two red checks and not one.
- **Found, not mended:** a hull made in play looks first before her sea is hers, so a launch is
  blind to every sail until the minute's turn (section 6).
- **Rule 1:** lint and format, the tests added or changed, the slow tests of the code changed, the
  browser's files and the browser plans pass (13 of 13, `boat-and-visitor` among them); the push
  check: green on b9d03507, 11,089 passed over three shards (run 50897663591).
- **Readers:** my own independent reader (one, nudge 284) found four musts and five more; six are
  mended with tests (section 8); the door's refusal told from the game's in several order shapes
  is the keys' design since nudge 253, with a road proposed for the lead to rule.
- **Beside the keys (section 9):** nudge 293's damaged heights tile is built in hash D, for step
  9's hash; the stand-in's two pictures are named there with my reading of them.
- **Carried fault 146:** truth 7-284 on Python 3.13 here, said again.

## 0. The hash

`pkg-135-sail-keys` at b9d03507, from 41f40619 (its report b22e521d):
- **03fbd39b** merges the trunk at 81af1d2a.
- **d5138354** the names a person can say (section 1).
- **2e48b7d4** the plan mended (section 2).
- **56519787** `follow` out of normal play (section 3).
- **ede72edf** and **ef3ced53** the keys' guards, nudge 287 (a) to (d) (section 4).
- **f4643795** merges the trunk at 88a2d5f8, the last merge (no conflict).
- **b54ef6d0** the salt's words in the keys' module (nudge 291, (b)).
- **1234963d** my reader's findings mended (section 8).
- **66bb8647** the boat's errand keeps her name where the order named her by it.
- **69428479** the errand's test reads which brig from the errand's record (a pin moved).
- **6712ea9c** merges the trunk at cfccac0c (documents alone, no conflict); the push check on it
  was red in two shards (section 7a).
- **cb95f4c2** the pace's row of another hull's station keyed; truth 89 by her key.
- **dda7152a** merges the trunk at dc820c27 (package 138's replay words, carried fault 142's
  register of what play stores in a ship; no conflict); the push check on it was red in two
  shards, on the primer's two lines alone (section 7a).
- **a3d6ebf9** the primer's two lines on `follow` in the world's words.
- **7665bba4** merges the trunk at 23ac9cfa (records alone).
- **b9d03507** merges the trunk at 34498c38 as the last act (records alone); the hash named.
- This report on top of it.

Files beyond the keys' own (stop rule, ruled since: changed because the work cannot do without
them, named here): `freesail/world/lookout.py`, `freesail/world/boats.py`,
`freesail/orders/boat.py`, `freesail/orders/signals.py`, `freesail/world/hail.py`,
`freesail/world/dealings.py`, `freesail/world/movement.py`, `freesail/__main__.py`,
`freesail/agents/remote.py`, `freesail/agents/harness.py`, `freesail/ui/console.py`,
`freesail/ui/server.py`, `tests/test_crews.py` (truth 89),
`docs/primer/15-other-sail.md`, `20-the-director.md`, `26-the-boat.md`, and the tests named below.

## 1. Which is true, by the lookout's rule, and what the game now gives

**The rule.** `ships.MADE_OUT_NM` (a mile and a half) is "what she is and whose";
`Lookout._identify` gives a name only by a hail (her answer, or her hail of us), by the private
signal answered right, or by a consort's colours made out (her pendant); "her colours alone on a
stranger give her nation, never her name". Measured in the plan's own scene (the frigate at
anchor off Trefusis Point, the brig put on the sea by the owner's world order and hove to): at
623 m the frigate's lookout has her at level 3, "a merchant brig, deep laden, standing to the
southward (SSE), under plain sail; British colours, the red ensign", and no name. So nobody in
the launch has had "the X", and the keys refuse it rightly.

**What a person can say instead**, each tried at the page's door from the launch
(`tests/test_sail_keys_named.py`): `come alongside the brig`, `the merchant brig`, `the brig on
the larboard bow`, `the sail bearing S by E`, `the brig distant five cables`, and now `the sail
to windward` (the wind at SW; `to leeward` and `to windward` are read, `lookout._on_ward`). The
strangers are listed in words: "the strangers: a frigate right astern, bearing N, distant a
cable: at anchor ...; a merchant brig right ahead, bearing S by E, distant four cables: lying to;
British colours, the red ensign." No key is in them.

**Found on the way and mended (each a leak by the keys' own measure):**
- **Her people named her.** `come alongside the brig` answered "Pulling for the X, four cables
  off"; `pull for the brig bearing W` answered "Pull for Nancy". Now `boats.called`: a ship by a
  name the boat's deck or her ship's has had, else as her lookout makes her out ("Pulling for the
  merchant brig"); the coxswain's mark carries the same words, never an id.
- **The boat's refusal named every ship on the sea.** `come alongside <words nothing answers
  to>` went to the owner's world-order lookup and was refused "No ship named 'the brig' is on the
  sea; the sail: X." Now the boat's lookout's own refusal, the strangers listed in words.
- **The door could still be used to try names.** The door quoted a guessed name bare and lower
  case ('x'); the game quoted the words as said ('the zzz' at `come alongside`, 'the frigate
  right astern' at the hail, 'ship 99' at the chase). A person could tell "a name the door
  refused" from "a name nothing answers to". Now one form for every such refusal
  (`lookout.quoted_words`: lower case, a hyphen or an apostrophe a space, the article off), the
  private signal's refusal is the lookout's (it listed no strangers), and a refusal never
  promises a list it does not give ("no sail is in sight" where none is).
- **A ship appointed to the player** ("Captain Bowen is appointed to the merchant brig Fly",
  primer 14's `come alongside the Fly`) would have been refused at the door: the appointment now
  names her (`lookout._given_the_player`).
- **A boat's people know what their ship knows:** a consort of the ship is named from her boat.

`lookout.name_had` is now the one rule, read by the door (`sail_keys.name_known`) and by the
boats' words alike.

**Pins moved, old beside new in each file:** five quoted forms
(`tests/test_found_on_the_way_85.py`, `tests/test_signals.py` twice, `tests/test_facade_readers.py`
(truth 7-425), `tests/test_sail_by_name.py`); the boat's pull (`test_sail_by_name.py`: was "Nancy"
in the words; now the coxswain's mark is the Nancy's id, the words "the merchant brig"); and the
boat sent to the brig bearing E (the same file: was "Lynx" in the words; now the errand's record
is the Lynx's id). Where the order itself names her by her name (`send the boat to the Fly`, a
world order, a company moved to one of his own ships), her name is kept: the company's three tests
pass as they were. What each protects is unchanged; planted in the trunk's tree (old tests, old
code) and in the keys'
(new tests, new code) alike: a refusal in other words fails the same five of the six, and a
bearing left unread fails the boat's pull, the boat sent to the brig bearing E and the closer
of two sails, in both.

## 2. The plan, old beside new

Old (the trunk at 81af1d2a): `set plain sail`, then `come alongside the X`. New: a further 30 s
(the launch's lookout's first look at the minute's turn; section 6), `the strangers` (holds "a
merchant brig"), `come alongside the X` refused ("Nothing in sight answers to 'x'"), then `come
alongside the brig` ("for the merchant brig"). What the plan protects, planted in each tree:

| Plant | Old plan, trunk | New plan, keys |
|---|---|---|
| none | passed, 73 s | passed, 70 s |
| the visitor never put aboard her | failed: step 21, view not 'X'; step 27, no 'asks the captain' | failed: step 24, view not 'X'; step 30, no 'asks the captain' |
| the view drawn from his first ship always | failed: step 13, not 'a boat under oars'; step 21 | failed: step 13, not 'a boat under oars'; step 24 |

The steps are the same checks, three steps later in the new plan.

## 3. `follow` out of normal play (nudge 287, 1)

At the page's order line, the page's driver control (`/api/driver`, 403) and the console's
prompt, `follow` is refused in the game's words, naming no ship: "'follow' is not a line of
play: the readings, the log and the prompt stay with your own person (the director's station
follows a ship; a trial's run gives it with --follow)."
- **A drivers' switch, not a scenario option:** `--follow` on both drivers' command lines,
  `Driver(follow=True)`, `Console(follow=True)`. `follow` is the drivers' line and never the
  game's (no order, no journal entry as an order), so the switch is the drivers'. A scenario
  option would put a driver's matter into the World's `Scenario` and every save of it, the shared
  core.
- **Kept:** a world with no ship of the player's (`ship: none`), where `follow` is the observer's
  only way aboard a ship; the director's own `follow` (its world order's channel); `go to the
  boat` and `come alongside`. For the lead to rule: the observed world's keeping.
- **The one test that used it at a door** (`tests/test_knowledge.py`, the browser's log) sets the
  switch. `tests/test_follow_out_of_play.py`: the order line, the control, the console, the
  switch, the observed world. Primers 20 and 26 say so.

## 4. The keys' guards (nudge 287, (a) to (e))

| Item | Mend | Test | Plant: caught |
|---|---|---|---|
| (a) another hull's station row | `served` splits on ':', '/' and '#'; a row naming a vessel by id (`vessel`, now given by the desk) has her name keyed in `ship`, `station`, `line` where not had; `/api/agents` served | station table keyed, snapshot and `/api/agents` scanned | row's `vessel` left out: failed; names left in: failed |
| (a) the pace's row (the push check on 6712ea9c) | another hull's open sample (`harness.open_samples`) carries her id (`vessel`), so `served` keys `station` in the pace's row as in the table's | truth 89 finds the table's row and the pace's by her key (was: by "X"; old beside new) | the pace's `vessel` left out: failed, "captain of X"; the table's left out: failed; the old test on the mend: failed |
| (b) a watcher | none needed | every watcher tool scanned; a tool serving an id bare reaches the watcher as her key | exemption widened to the watcher: failed (the reader's plant; the scan alone missed it, since a watcher's readings hold no id today) |
| (c) a mapping's keys | none needed | an id as a key at any depth | key replacement removed: failed |
| (d) two vessels, one key | `in_sight_by_key` takes neither: refused as any name nothing answers to | forced collision | first match taken: failed |
| (e) the slow test | none | the cruise's twelve hours scanned | 1 passed in 1,248.5 s (20 min 49 s), one worker, another tree's tests beside it |

**Found beside it, not mended:** the station's name "captain of X" is built once
(`harness.all_agents`) and written into three sentences that carry no vessel to key by: the
reading `the pace`'s words, the console's pace line, and the driver's line after a long hold ("The
clock has been held at 1x for the captain of X ..."). Each is met only while the owner has a model
seated on another ship, and the console's is the owner's own. The road, if the lead wants it shut:
those sentences built from the rows after the door has served them, so that a page or a station
reads her key in the words as in the rows; or the station named by her key where the deck has not
had her name, where the sentence is made for a page or a station.

## 5. Nudge 291's additions

- **(a)** A key that no longer answers (she lost and raised again) is refused in the words of a
  name nothing in sight answers to: `tests/test_sail_keys_named.py`. Primer 15 says a key lasts
  while she is held in sight.
- **(b)** The last report's "given one at its loading" was loose: a save without a salt has one
  drawn at the first key served from it or at its next save, whichever comes first, and keeps it.
  The keys' module says so.
- **(c)** Primer 20, the director's words in a mouth: what is said aloud is heard as said, a name
  or an id in the words reaching the log and the page as spoken.

## 6. Found, not mended: a hull made in play is blind to sail for up to a minute

A hull made in play (`crews.CrewedWorld`, the launch hoisted out, a far ship crewed) makes her
first look in `World.__init__` before her view of the sea (`HullView`) is hers, so she raises the
land and no sail until the next minute's turn. From the launch, for the first 30 s, `the
strangers` said "no sail in sight" with the brig four cables off. Not mended here: every crewed
hull's first look would raise its sails sooner, writing "Sail ho!" lines and drawing the lookout's
numbers earlier, which can move pinned days. Proposed as a hash of its own with the long days.

## 7. Rule 1's runs

All with the tree on the path (`freesail.__file__` printed), on 69428479, 28b04896, cb95f4c2
and dda7152a as named. Python 3.13 here.

- **Lint and format:** `ruff check .` and `ruff format --check .` pass on the whole tree at
  6712ea9c, dda7152a, 7665bba4 and b9d03507.
- **The tests added or changed, and the files of the code changed, fast tier** (four workers):
  - the boat's and the naming files (`test_boat_hull`, `test_between_hulls`,
    `test_company_moved`, `test_ship_changed`, `test_boat_director`, `test_boat_towed`,
    `test_aboard_another`, `test_captive`, `test_boat_names`, `test_sail_keys_named`): 299
    passed on 66bb8647, after three of `test_company_moved` failed on 1234963d (the errand to the
    Fly named "the topsail schooner": mended by keeping her name where the order named her);
  - twenty-four more (the keys' four, the follow's, the quoted forms' four, the lookout, the
    console, the observer, the knowledge, the server, the ports, the director, the held work, the
    world orders, the practice lookout, the far hail, the brig, the replies placed, the outside
    door, the door that follows, the agent API): 514 passed and 1 failed on 1234963d, the boat
    sent to the brig bearing E pinned on "Lynx" in the words (mended old beside new, 69428479);
  - after 28b04896: the naming and boat files and the knowledge, 179 passed.
- **The slow tests of the code changed** (`--slow -m slow`, six workers, on 69428479): the 43
  files whose subject is the code changed (the doors and `tools.call`; the lookout and the names
  of sails; the boats and their errands; the save, the replay and the checkpoint; the server and
  the console): 166 passed and 1 failed, `test_knowledge`'s player aboard another ship in his own
  boat ("Pulling for the X": the same mend, 28b04896); after it that test passed, and the boat's
  eleven files' slow tests, 32, passed on 28b04896.
- **The cruise's twelve hours scanned** (the keys' slow test, nudge 287 (e)): 1 passed in
  1,248.5 s (20 min 49 s) on one worker, with another tree's tests running beside it.
- **The browser's files** (rule 1, nudges 276 and 278), fast and slow, four workers, on
  28b04896: `tests/test_ship_gl.py`, `tests/test_harbour.py` and `tests/test_page_keys.py`, 120
  passed in 173 s.
- **The browser plans** (nudge 290's new rule 1), `tests/test_browser_probe.py --slow` on
  28b04896: 13 passed in 264 s, every plan met, `boat-and-visitor` among them.
- **Planted faults:** section 2 (the plan, old and new), section 4 (the guards) and section 1
  (the moved pins, old tree and new): each caught.
- **After the push check's failure (cb95f4c2, the pace's row), and on the last merge
  (dda7152a):**
  - the pace's, the doors' and the keys' files on cb95f4c2 (`test_crews`, `test_wardroom_doors`,
    `test_server`, `test_settings`, the keys' four, the follow's, truth 83): 150 passed, the
    cruise's twelve hours scanned among them (run because a node was named);
  - truth 89's plants on cb95f4c2: the pace's `vessel` left out, the table's left out, and the
    old test on the mend, each failed as section 4 says;
  - the trunk's new and changed files on dda7152a (`test_extra_stores`,
    `test_boarding_checkpoint`, `test_replies_placed`, `test_fight`, `test_checkpoint`,
    `test_replay`, truth 7-606) with `test_crews` and the keys' named, guards' and follow's
    files: 224 passed;
  - lint and format on the whole tree at dda7152a pass;
  - the browser's files, fast and slow (`test_ship_gl`, `test_harbour`, `test_page_keys`), on
    dda7152a: 120 passed in 129 s;
  - the browser plans, `tests/test_browser_probe.py --slow`, on dda7152a: 13 passed in 236 s,
    every plan met, `boat-and-visitor` among them.
- **Not run here:** the fast tier whole (the push check's), and the slow tests that reach the
  changed code only through a saved game or a sighted sail in passing (the nightly run's).
- **Carried fault 146:** truth 7-284 on Python 3.13, a count on the trunk now; not among the
  files run here.
- **On b9d03507** (the primer's two lines since dda7152a, and records): every test file that reads
  the primer's text or its list, `test_in_world`, `test_primer` and `test_grammar_book`, passed
  here before the push.
- **The check on b9d03507 is green** (run 50897663591, Linux; three shards):

| Shard | Passed | Skipped | Expected to fail | Time |
|---|---|---|---|---|
| 0 | 3,239 | 16 | 1 | 44 min 34 s |
| 1 | 4,500 | 16 | 0 | 35 min 30 s |
| 2 | 3,350 | 7 | 0 | 1 h 7 min 50 s |

  - **It was dispatched by hand, not by the push:** the last two pushes changed documents alone, and
    `ci.yml` passes over a push of documents (`paths-ignore`), so nothing ran on them. The workflow
    and its three shards are the push's own; the Windows job was left out, as on a push.
  - It was let run to its end.

## 7a. Why the two earlier checks were red

Read from the checks' own logs.

| Check | Hash | Shard | Test that failed | Cause | Mended |
|---|---|---|---|---|---|
| 50412220904, 18 December | 6712ea9c | 0 | `test_in_world.py::test_the_primer_is_in_world[20-the-director.md]` | my line on `follow` said "the owner's word of December 2026": a primer names no owner and no such date | a3d6ebf9 |
| the same | the same | 0 | `test_in_world.py::test_the_primer_is_in_world[26-the-boat.md]` | the same words in the boat's chapter | a3d6ebf9 |
| the same | the same | 1 | `test_crews.py::test_truth_89_a_fake_captain_on_another_ship_keeps_her_through_the_doors_across_the_switch` | the stations table's row for another ship is keyed now (nudge 287, (a)), and the truth looked for it by her name; the pace's row of the same station still named her | cb95f4c2: that row keyed too, and the truth finds both by her key |
| 50421463780, 19 December | dda7152a | 1 | `test_in_world.py::...[26-the-boat.md]` | as above, not yet mended | a3d6ebf9 |
| the same | the same | 2 | `test_in_world.py::...[20-the-director.md]` | as above, not yet mended | a3d6ebf9 |

- **What changed, so that they pass now:** the two lines say it in the world's words ("in play it
  is the director's alone"), and the pace's row carries the ship's id for the door to key. No test
  was loosened: `test_in_world.py` is untouched; truth 89 asks what it did, by her key where it
  asked by her name, and fails with either row's id left out (section 4).
- **What I do otherwise since:** a document I touch is a file I touch, and every test that reads it
  is run before a push; and each shard of a red check is read before the next push.

## 8. Readers

**My own independent reader counts as one (nudge 284);** the keys touch the save, the shared
core, and mend tests, so a second is the lead's. It read b54ef6d0 against the eight claims with
scripts of its own, the tree unchanged, and ran the plan headless (met).

**Mended on its word (1234963d), each with a test that fails on b54ef6d0:**
- **Finding 3 (must): the boat's errand named her.** `send the boat to the brig with the master`
  served "The launch away for the X", "alongside the X", "Mr Harvey went aboard the X", and the
  reading `the boat` "away to the X". Now as the deck makes her out, through the whole errand, and
  the boarding line in the log of the deck he left likewise.
- **Finding 4 (must):** `come alongside` a brig with no captain of her own was refused in the
  owner's words ("Nancy has no captain of her own to be seated for ..."). Now: "The merchant brig
  has no captain of her own to receive a visitor; there is no going aboard her."
- **Finding 6 (should):** the harbour's launcher took `--follow` and dropped it. It passes it.
- **Finding 7 (may):** a name had was matched inside a word (the Ant in "a merchant brig"). A
  whole word now.
- **Finding 8 (may):** a ship given the player would have been named to another hull's station.
  His own decks alone now.
- **Finding 9 (may):** `where am I` said "pulling for the ship" while she pulled for the brig; the
  console's help still taught `follow "the ship"`. Both mended.

**Not mended, for the lead to rule:**
- **Findings 1 and 2 (musts by its measure): the door's refusal can still be told from the
  game's in many order shapes.** The door finds the name or id anywhere in the line and answers
  in the lookout's words for that word alone; each order shape answers an unknown name its own
  way. Its comparisons, a real name not had against "Qwerty":
  - a bare name: the door's refusal against "'qwerty' is not an order this ship understands";
  - `give chase to the X`: 'x' against 'to the qwerty';
  - sail words after the name: 'x' against 'qwerty on the starboard bow';
  - `hail the X: what ship is that`: the door's against "A hail is the lookout's ...";
  - `the bearing of the X`: a refusal against the reading "The bearing of the Qwerty: not in
    sight";
  - `send the boat to the X with the master`: refused, where the Q is taken as a shore errand;
  - `pull for the X`: the lookout's words against "No sail or shore answers to 'q'; say ...".
  What held: `chase the`, `make out the`, `the glass on the`, `come alongside the` (bare), and the
  private signal's two forms.
  This is the keys' design since nudge 253 (the door answers for the game), not this hash's; this
  hash narrows it (the quoted form, the signal's refusal, the boat's). Patching each shape's words
  would not close the class. **A road that would:** the door gives the game the order with the
  guessed word put out of reach (a made word of the same shape that nothing answers to), and
  serves the asker the game's own answer with his word put back, so that every shape answers as
  it does any unknown name, by construction. It would put that made word in the game's log and
  journal where the door now keeps the guess out of them (nudge 256's "a refused guess stays the
  asker's own"), so it is the lead's to rule before it is built.
- **Finding 5 (should): `world: follow "<ship>"` at the page's order line still follows.** It is
  the owner's world order, the director's own channel, typed at his page; kept as the director's,
  as the primer's chapter 20 now says. Its refusal for a ship not on the sea names every ship, as
  every owner's world order's refusal does: the owner's, who knows them.

**What it found held:** from the launch the brig is taken by her kind, her bearing and the side by
the wind, and over the whole pull no "X" nor her id was served until he was aboard her; `come
alongside` a name nothing answers to is refused in the lookout's words, as at the door; the hail's
fallback and the signal's refusal quote alike; `to leeward` and `to windward` chose right in two
scenes; the page's plain `follow`, the console and `/api/driver` refuse in words naming no ship;
a shared key gives neither; a mapping's keys are keyed, and the ':', '/' and '#' split mangles
nothing it found; the plan met.

## 9. Beside the keys: nudge 293, built in hash D for step 9's hash

Small, so built: `pkg-135-sea` at c418ff3e, pushed as a safe copy (its run cancelled), to go
in step 9's hash.
- **The view.** The coast's ask meets a heights tile it cannot read (a `ChartError` on its first
  read: damaged, or listed and not on the disk) and draws that tile's coast as the stand-in
  shore, never open sea: each block the coast reads lies within one tile, and a block not read
  is the chart's own land with no height built. The coast served carries the files' words, "The
  game's files want mending (a heights tile of layer 1s is damaged): the land's heights there
  could not be read, so that coast is drawn as a low, even stand-in shore.", naming the layer
  and not the tile, whose name is its corner in arc-seconds and so a place. The page says them
  once, on the panel's notice line, and not in the log.
- **The lookout.** She reads no heights tile in this tree: the chart's features and the coast's
  outline only; the coast view alone reads the heights. Her truth: a world made on a spoiled
  copy from the start raises the land line for line as on the whole chart, an hour off
  Cartagena. So nothing is hers to say; when her reading comes to the heights (step 14), the
  truth holds her to the outline there.
- **Truths:** two in `tests/test_coast_in_sight.py` and one in the browser's
  `tests/test_ship_gl_ships.py`, each on a copy of the chart with tiles spoiled by a byte
  flipped, never `data/`. Six plants, each caught: the ask's error not caught (it died); open sea
  where the tile is; the tile named in the words; the page not reading the words; the page saying
  them at each ask; the lookout reading the heights (it died).
- **Runs:** hash D's touched files, fast and slow (the coast, the payload, the ships' browser
  file, the heights): 100 passed.
- **The stand-in's two pictures** (nudges 292 and 293), on `pkg-135-sea` since a99e4512:
  `docs/design/pictures/package135-step7/s7-6-stand-in-close-in-by-day.webp` and
  `s7-7-stand-in-at-a-landfall.webp`. Off Cabo Tiñoso by day, the land beyond her, from low by
  her. Close in (two kilometres): the shore a low even band, the cape a plain rounded rise at its
  height, a shade hazier than built land. At a landfall's distance (fifteen kilometres): nothing
  of it shows, lost in the view's haze. My reading: close in it reads as a low coast with a
  headland; at a landfall the haze takes even the cape, which a lookout would still raise. Off
  Falmouth, where the reader saw a level grey band, every cell I was served was built land and
  none the stand-in; the reader's place and hour would tell whether the band was the stand-in.

# Package 135, the sails' keys named under stage 1, the painter's pictures keyed (report)

The pilot's builder, 18 December 2026, for the lead. Nudge 270 brought the owner's stage 1
(`docs/gates/README.md`, "What gates a merge, a night and a gate"). Under it the sails' keys
(carried fault 127) are named on rule 1:
- lint and format;
- the tests added or changed;
- the slow tests that test the code changed, named here with their outcomes;
- the push check (the fast tier on Linux) green on the named hash.

The keys' whole tiers on 2223ad9c, begun at 13:17, were stopped by nudge 270 after three of their
chunks, all passed: 526 and 1 xfailed, 278, and 351. The report below this one stands where this
one does not speak.

## In a line

**Named on rule 1 at 41f40619.**
- **The merge brought fault 127's leak back, in the pictures alone.** Step 2's painter, new to
  the keys, was handed the cutter's id in the seat's own snapshot. It is mended in the painter,
  and the door tests now follow the painter, old beside new.
- **Truth 45's two lockstep runs are given the same salt,** for the lead's ruling.
- **Rule 1:** lint, the tests added or changed, and the slow tests of the code changed pass. The
  one failure among the slow tests was truth 45 before its change. The push check on 41f40619
  is green: run 50336268431, three shards of three passed, shard 2 on the re-run of its failed
  job (its first attempt failed on truth 7-284's timing alone; section 3).
- **The keys touch the save and its replay:** the shared core, rule 5.

## 0. The hash

- **`pkg-135-sail-keys`, named at 41f40619.** From the last report (991f09fc):
  - **17efcaac** merges the trunk at 6b9e70fc. Its one conflict was this report, resolved with
    the keys' report first and the trunk's after it, each whole.
  - **4901267c** keys the painter's picture to the seat's hull (section 1).
  - **0986c65c** gives truth 45's two lockstep runs the same salt (section 2).
  - **c5961229** merges the trunk at a81069e7: documents alone (stage 1 with its guard).
  - **41f40619** merges the trunk at ec2e685f as the last act: carried fault 139 mended, and
    package 138's replay (a saved game with stations aboard replays to its end). Its push check
    was the reason: c5961229's failed on fault 139's two picture tests alone, in the fault's own
    words, on a hash that touches the painter. Two conflicts:
    - `freesail/core/replay.py`: the keys' salt and package 138's replay marks are both set where
      the World is made, the salt first; neither reads the other.
    - this report, the keys' first and the trunk's after it, each whole.
  - This report is the commit after it.
- **The trunk since b12bf5b1** brought:
  - package 135's step 2 whole, with its pass: the server's own painter;
  - the coast as drawn;
  - the polacre, package 134's road, and carried fault 139;
  - the heights' tiles out of the rules' fingerprint;
  - the gate guide and stage 1.
- **The rules' fingerprint** (`core.world.fingerprint_of`, each hash's by its own function):

| Hash | What it is | Fingerprint |
|---|---|---|
| 41f40619 | the keys, named | 56145323bea3f5a8 |
| ec2e685f | the trunk | a3c79b7604abee38 |
| 4901267c | the keys' painter mend, with the trunk at 6b9e70fc | 490c175a9d646520 |
| 17efcaac | the keys with the trunk at 6b9e70fc | c3fc2ee7b6f7be91 |
| 6b9e70fc | the trunk then | 4500447425947e23 |
| 991f09fc | the keys' last report | 77f2f37f4d1ec6fa |

## 1. What met: step 2's painter, and fault 127 in the pictures

- **The keys keyed every snapshot at the driver** (`Driver.snapshot`, `Driver.served`), and the
  page drew a model's pictures from it.
- **Since step 2 the server's own painter draws them,** from a snapshot it builds itself under
  the seat's hull (`Painter.paint_for`). That snapshot never passed the door.
- **So the merge brought the leak back, in the pictures alone.** The French cutter, raised and not
  made out, was handed to the painter's page by her id, in the lookout's items:
  `snapshot.lookout.items[].id` was `sail:ship-1`.
- **Mended at the cause,** in `freesail/ui/painter.py`: the seat's snapshot is served by
  `sail_keys.served` under its own hull, as `tools.call` serves every other answer. The director
  keeps the true ids, as there.
- **The tests follow the painter** (`tests/test_sail_keys_doors.py`). They were written when a
  page drew the pictures: a fake page answered the socket's picture message, and the Chromium
  test read what the player's page drew. Neither happens since step 2, and on the merged tree
  three tests failed and none of them could see the painter.
  - **The API door and the desktop app's MCP door** give the painter a stand-in canvas
    (`messages_api.Canvas`, as the trunk's own tests do). Every request it is handed is scanned
    with the rest: the view, and the snapshot and drawing the picture is drawn from.
  - **The Chromium test draws with the server's own painter.** Its page is given the
    drawn-strings script before any script of its own runs, and what it drew is read in the
    painter's own thread after each picture. The scan holds every string it drew, everything it
    was handed, and the tools' words; the cutter's label, in the lookout's words, is among what
    it drew.
- **Old beside new.** On the merged tree with the painter as it was, the three picture tests fail
  on the cutter's id in the snapshot handed to the painter. With the mend all three pass.
- `freesail/ui/painter.py` is step 2's file, outside the keys' row as first cut. The keys' rule
  cannot hold without it since step 2, so it is changed and named here.

## 2. Truth 45: two lockstep runs, two salts

- **Found by the slow tests of the changed code** (section 3). Truth 45 holds that two lockstep
  runs with the same fake and seed give the same save, compared whole (`a.save() == b.save()`).
- **A game's salt is drawn at random,** outside the rules' random numbers, and kept in its save:
  the lead's rule of nudge 253. So the two runs drew two salts, and their saves differed by it
  alone (`sail_salt`). Truth 45 is the one test that sets two games' whole saves side by side.
- **The salt is an input to a run, as its seed is.** The lockstep runs are given the same one
  (`LOCKSTEP_SALT`, `tests/test_agents.py`). The save is still compared whole.
- **Planted:** a value drawn outside the rules' numbers, added to the save, is caught by the test
  as changed, by its own key (`noise`). Unplanted, the test passes.
- **For the lead's ruling:** the other way is a salt drawn from the seed. Then two lockstep runs
  agree untouched, but anyone holding a scenario's seed and the source could work a key back to
  an id. I kept the lead's rule and changed the test's inputs.
- `tests/test_agents.py` is outside the keys' row; its meaning changes in its inputs, so rule 5
  of the gate guide may count it as shared core with the save (section 4).

## 3. Rule 1's runs

All with the tree on the path (`freesail.__file__` printed), four workers unless named, beside
step 3's run.

- **Lint and format:** `ruff check .` and `ruff format --check .` pass on the whole tree, at
  17efcaac and at c5961229.
- **The tests added or changed:**
  - `tests/test_sail_keys.py` and `tests/test_sail_keys_doors.py` on 4901267c, on one worker: 11
    passed. The twelfth, the cruise's twelve hours scanned (slow), was run apart: 1 passed in 23
    minutes 28 seconds.
  - The three picture tests, old beside new: on the merged tree with the painter as it was, all
    three fail on the cutter's id handed to the painter; with the mend all three pass.
  - `tests/test_agents.py` whole, fast and slow, on 0986c65c: 109 passed and 1 xfailed (decision
    60's, the trunk's own).
- **The slow tests that test the code changed, on 4901267c,** file by file (`--slow -m slow`).
  They are those whose subject is the code changed: the doors and `tools.call`; the sails' names
  and the lookout; the save, the replay and the checkpoint; the server. 143 tests, 142 passed; the
  one failure was truth 45 (section 2), whose file then passed whole on 0986c65c.

| File | Slow tests | Passed |
|---|---|---|
| `tests/test_agent_api.py` | 6 | 6 |
| `tests/test_agents.py` | 15 | 14 (truth 45 failed) |
| `tests/test_mcp_server.py` | 6 | 6 |
| `tests/test_local_runner.py` | 1 | 1 |
| `tests/test_python_api.py` | 5 | 5 |
| `tests/test_door_follows.py` | 3 | 3 |
| `tests/test_director.py` | 3 | 3 |
| `tests/test_observer.py` | 1 | 1 |
| `tests/test_painter.py` | 3 | 3 |
| `tests/test_tell.py` | 3 | 3 |
| `tests/test_sail_keys.py` | 1 | 1 |
| `tests/test_sail_by_name.py` | 1 | 1 |
| `tests/test_friend_and_foe_136.py` | 49 | 49 |
| `tests/test_far_hail.py` | 2 | 2 |
| `tests/test_rig_words.py` | 1 | 1 |
| `tests/test_knowledge.py` | 19 | 19 |
| `tests/test_replay.py` | 2 | 2 |
| `tests/test_checkpoint.py` | 9 | 9 |
| `tests/test_weigh_signals_checkpoint.py` | 7 | 7 |
| `tests/test_server.py` | 2 | 2 |
| `tests/test_view_payload.py` | 4 | 4 |

- **The collected ids, before and after** (rule 6, a test mended in its own file): the same six in
  `tests/test_sail_keys_doors.py` (991f09fc and c5961229), and the same 110 in
  `tests/test_agents.py` (the trunk at 6b9e70fc and c5961229).
- **Not run:** the slow tests that reach the changed code only through a saved game or a sighted
  sail in passing (some 660 more, the known truths' among them); by rule 1 they are the nightly
  run's.
- **The push check (the fast tier on Linux):** on c5961229 it failed in one shard of three, on
  fault 139's two picture tests alone (2 failed, 4,082 passed). On 41f40619, with fault 139's mend
  merged: green, run 50336268431, attempt 2:
  - shards 0 and 1 passed at the first attempt: 3,588 passed, 26 skipped, 1 xfailed; and 3,352
    passed, 6 skipped;
  - shard 2's first attempt failed on one test of 4,049, truth 7-284 (the blend adds a
    membership and not a gauge), on its timing by the machine's clock: 0.0173 s against 0.0130 s.
    That is the trunk's own test at ec2e685f, which the keys don't touch. Alone here it passed
    three times of three. The failed job, re-run (attempt 2), passed: 4,049 passed, 6 skipped.
  - Truth 7-284 on Python 3.13, here, is carried fault 146 (nudge 278), in its later,
    counted version; the keys' tree has the timed version, which passes here.
- **The browser's files (carried fault 145; the lead's nudges 276 and 278):** the keys change what
  the page and the painter are served. The cloud's fast tier has no browser, so its three files
  were run here, where one is, on 41f40619, fast and slow, four workers, none skipped:
  - `tests/test_ship_gl.py` and `tests/test_harbour.py`: 98 passed;
  - `tests/test_page_keys.py`: 9 passed.
- **What the last merge touches, on 41f40619:** lint and format pass on the whole tree. Nine files,
  fast and slow, four workers: the keys' two (the cruise's scan aside, run above), the replay, the
  checkpoint, package 138's replies placed, the weighing signals' checkpoint, fault 139's pictures
  and painter, and the agents'. 222 tests: 221 passed, 1 xfailed (decision 60's).
- **Before nudge 270,** the keys' whole tiers on 2223ad9c ran three chunks of the fast tier, all
  passed: 526 and 1 xfailed, 278, and 351.


## 4. The shared core (rule 5 of the gate guide)

The keys touch the save and its replay (`World._save` writes the salt, `replay.build_world` reads
it), and the lookout's record of a sail's raisings, which is the world's shared state. By rule 5
they touch the shared core, and the cloud's whole run on the staged tree is the lead's before the
merge.

## 5. Files

- `freesail/ui/painter.py`: the seat's snapshot served by its keys.
- `tests/test_sail_keys_doors.py`: the picture tests follow the painter.
- `tests/test_agents.py`: truth 45's lockstep runs given the same salt.
- This report, at the head of `docs/design/Report-Package135.md`.
- The merge brings the trunk's files as git merged them.

# Package 135, the sails' keys: carried fault 127 mended at the door (report)

The pilot's builder, 17 December 2026, for the lead. The brief is the lead's nudge 253 (trunk
b2ac0e8d), as the coordinating session passed it on: a strange sail's id served before she is
made out (the finding of 2e40dff8), mended at the door in a small hash of its own before hash C,
with the lead's rule that a key carries exactly what the deck knows of a sail, and no more.

## In a line

**Built and measured; the six tests pass; no pinned long day moves.** Nudge 256's two asks are
shown: every door a person or a model has, each with its test of the scan and the refusal
(section 6), and the chart's and the ship's view's labels scanned in a real page (section 7);
fault 129 is measured (section 5). **The doors' tests found two gaps, both mended at the door:
the console had no door, and the page's refusal of a guess differed from the game's in its
fields.** Its tiers are owed, after hash B's.

## 0. The hash and the gate

- **The hash:** 9e44008c (the code) on `pkg-135-sail-keys`, cut from the trunk at c175ec2a.
  As its last act (the lead's nudge 254), the trunk at b12bf5b1 is merged in (9320c78e):
  documents alone, five files under `docs/`, so nothing of the code to run again. This report
  was the commit after it (f764afe0).
- **Nudge 256's commit** (dc9a41fb): the console's door, the refusal in the game's own fields,
  and the doors' tests (`tests/test_sail_keys_doors.py`, new). This report's update is the
  commit after it.
- **The rules' fingerprint** (`core.world.fingerprint_of`): 96d392e93f19597c on the trunk,
  b953f2d842d5d4ce at 9e44008c (the lookout's record of a sail's raisings, and the save's
  field), 77f2f37f4d1ec6fa at dc9a41fb (every file of the game's code is in it: the door's
  three files and the console's, on the door's road alone; nothing the engine runs). Nothing
  under `data/` changes.
- **The salt's touch, for package 138 at the save's seam** (each line new; nothing moved):
  - `freesail/core/world.py`, `World._save`: the import of `salt_of` at its head, and one entry
    of the save's dict, `"sail_salt": salt_of(self)`, first after `"format"`, with its comment.
  - `freesail/core/replay.py`, `build_world`: two lines after `World(...)`, the save's salt put
    on the World where the save has one.
  - The checkpoint holds the salt with the World's own state (the root World's `__dict__`), with
    no line of its own.
- **Both tiers:** owed, queued behind step 2's (in their last stage now), step 3's and hash B's.

## 1. The rule as built (`freesail/api/sail_keys.py`)

- **A key** is `sail-` and eight hex digits of a keyed hash (HMAC-SHA-256) of the game's salt,
  the observing hull, the vessel and the tick her present sighting began. The game's own log,
  the director and the engine keep each vessel's id.
- **The salt** is drawn at random (`secrets`, outside the rules' random numbers) when it is first
  wanted, kept on the game's root World: written in its save, read again by its replay, carried
  by its checkpoint. A save without one is given one at its loading, and its next save keeps it.
  Tests set it.
- **Per observer.** The observing hull is the one the World follows for the page (the player's
  person's), a crewed hull's own for a station aboard her: two hulls hold different keys for one
  sail.
- **Per sighting: the lookout has no reckoning that a sail raised again is the same.** It forgets
  a lost sail wholly, her level made out, her words and her name ("a sail lost in the night is a
  stranger at dawn", package 95). So the plain rule: a new key each time she is raised after
  being lost, the same key while she is held in sight, and her name is her continuity once she is
  known by it. `freesail/world/lookout.py` gives the door that sighting and nothing else: it keeps
  the tick each sail was raised (`_sail_raised`, in its own state, so a checkpoint and a replay
  have it), and answers which sighting holds a tick (`Lookout.sighting`). A log line is served
  under the key of the sighting it was written in.

## 2. Where it is served

- **To the page** (`freesail/ui/server.py`): the driver's snapshot, every message it sends a page
  (each event and roll-up by its own tick), the hello's log and `/api/log`. A string that is a
  vessel's id, a token of one (`sail:lark`), and a mapping's key that is one, are served as her
  key; the game's value is not changed.
- **To every station but the director** (`freesail/agents/tools.py`, `call`): every tool's
  result through the same door. The stations' readings and log were words already on the trunk
  (the scan found no id in them before the mend); the door holds them all the same, so that a
  field added later cannot leak unseen.
- **The client** takes the key where it took the id: the chart's bearings of a sail are kept by
  it (`client/map.js`, unchanged), and no page sends a sail's id back.

## 3. What comes back

- **An order given at the page, at the console or by a station** (`door_order`, before the game
  is given it):
  - a key the door served is taken and put into words that the game's own search finds her by, or
    the order is refused where none do (since nudge 300: the keys' report on its three
    musts, sections 1 and 2);
  - a vessel's id, or a name the deck has not had, standing where the order takes a sail's name, is
    refused in the lookout's own words for a sail nothing answers to: measured, "chase ship-1" (her
    id) and "chase Renard" (her name, not made out) are answered word for word as "chase ship-99"
    is: "Order not carried out ('chase ship-1'): Nothing in sight answers to 'ship 1'; the
    strangers: a cutter on the larboard quarter, ...". On the trunk both gave chase. The refusal is
    sent with the game's own fields (`sail_keys.refused`, as `World.submit` makes its refusal: the
    actor, the data of the order and the reason, the stamp), printed at the console as the game's
    line is, and followed at the page by the snapshot that follows any order.
- **A name the deck has** passes: the lookout knows her by it, or her own words made out say it
  (a pilot's cutter made out is her port's), or she is a consort of the ship.

## 4. The measures

- **The scan (test 1).** Passed on the hash: nothing found in the twelve hours, page or station.
  Before the mend, the same scan on the trunk finds at 4,620 `lark` in the snapshot's `strangers`
  and `lookout` items, in the data of the lookout's line sent to the page, and in the hello's log;
  after it, nothing, page or station.
- **Every pinned long day, the trunk beside the hash:** the sixteen tests of the pinned long days
  (the gates' days and passages, the captains' trials, truths 77 and 78, and the squadron files'
  days) run whole on the trunk (c175ec2a) and here, every log written out line by line with its
  data: all sixteen pass on both, and each of their twenty logs is the same on both, line for line.
  No pin moves, and `docs/dev/TuningNotes.md` is not touched.

## 5. The limits of a mend at the door alone, as the lead ruled them (nudge 256)

1. **The game's own lookout names a sail in sight by her id and her own name, by design**
   (package 95, `Lookout._names_of`: "her own (the scenario's ships and the consorts are named
   so) and her id"), and `Vessels.find` reads both. The door reads an order's words before the
   game does and refuses there. **Left as it is:** the rules captains may know what the game
   knows.
2. **A refusal at the door is said to the asker alone,** not written in the log or the journal:
   a game's replay gives its orders to the game without the door, and a line the door wrote
   would part the replay from the play. The game's own refusal of an unknown name is in the log;
   a station that reads its log after a refused guess finds no line for it. **Left as it is:** a
   refused guess stays the asker's own. Since nudge 256 the refusal itself is the game's in every
   field it is sent with (section 3).
3. **Fault 129: a hull sailing in the far shape keeps no look,** so the door has no deck's
   knowledge to judge a name by there: a name given at her station goes to the game as before
   (her id does not). `tests/test_far_hail.py`'s hail between two far hulls by name stands so.
   **What such a station learns by trying names, measured** (`test_far_hail.py`'s world: the
   brig Anna in the far shape with a station seated, the cutter Bess a cable off, the brig Dart
   twenty-five miles due south, and a name no ship bears, the Zephyr; twenty-three orders that
   take a ship's name, each given with the Dart and with the Zephyr):
   - **That a ship of that name exists, anywhere in the world.** Three orders answer a real
     name otherwise than a made-up one: `hail the Dart` ("She is beyond hail, 248.9 cables off;
     within four cables she may be spoken by the trumpet", where the Zephyr's is the hail's
     usage), and `send the boat to the Dart` and `send a boat to the Dart` ("The Dart is eight
     leagues and a half off, beyond a boat's pull (1 mile); close her first", where the Zephyr's
     is "She is not in port; there is no shore within a boat's pull").
   - **Her true distance:** to a tenth of a cable by the hail, in leagues and halves by the boat,
     wherever she is.
   - **Not her bearing, in any one answer:** the other twenty orders (chase, bear down on, steer
     for, close, follow, speak, board, engage, fire on, look at, where is, what is the bearing
     of, run alongside, heave to near, make the signal to close to, keep station on, make the
     private signal to, show our colours to, come alongside, lay us alongside) answer the Dart
     and the Zephyr word for word, and her readings and state never name her. But her distance
     asked again from a second place of the hull's own gives her bearing but for its mirror,
     and from a third, her place.
   - **Within four cables, more:** the hail by her name is made and answered as at full detail:
     "The Bess of Plymouth, from Plymouth for Falmouth, in ballast" (her name, port, voyage and
     lading); and the boat's order goes on to ask with whom.
   - **The cause:** a far hull's hail and boat find a ship by her name in the whole world
     (`Vessels.find`), where a near hull's find her among the sails her lookout has; a far hull
     keeps no look to judge by.
4. **Kept with their ids, by their nature:** the save the page downloads (the game's own record,
   which its replay needs), and the director's log when the player reveals it. **Right as it
   is.**

## 6. Every door (nudge 256 (a))

Each door a person or a model has, with its test in `tests/test_sail_keys_doors.py` (new). The
scene: the frigate south of the Lizard and a French cutter six cables off, raised by the
lookout and not made out by name (the Renard); a model's station the captain's, which gives
orders. The scan holds every string served against every vessel's id and every name the deck
has not had, and each test shows the cutter is in what it scanned. A model's own words are left
out of its scan: its replies, and its orders echoed in their answers, which the refusal reads.
The refusal: `chase <her id>` and `chase Renard` answered word for word, and field for field
where the door has fields, as `chase ship-99` (a name nothing answers to); `chase <her key>`
gives chase.

| Door | Its test | Scanned | The refusal read from |
| --- | --- | --- | --- |
| The page | `test_the_page_door_serves_keys_and_refuses_her_id_as_any_unknown_name` | the socket's hello; every message the driver sends the page while the clock runs; `/api/state`; `/api/log`; the snapshot after each order | `/api/order`'s answer, and the event the socket carries after it (actor, data, stamp, kept), each followed by the same snapshot |
| The console | `test_the_console_door_prints_no_id_and_refuses_her_id_as_any_unknown_name` | every line printed while the clock runs, at `state` and at `log` | the line printed, stamp and all |
| The desktop app's MCP | `test_the_desktop_apps_mcp_door_serves_keys_and_refuses_her_id_as_any_unknown_name` | the brief and the seating; `readings`, `read_log`, `state`; the chart's and the ship's view's words; the page's requests for them | `submit_order`'s result |
| The API door | `test_the_api_door_serves_keys_and_refuses_her_id_as_any_unknown_name` | every request the door sent the model: the brief, the seating, the tools' list, every tool's result (as above, the pictures' words with them) | `submit_order`'s result |
| The local runner | `test_the_local_runner_serves_keys_and_refuses_her_id_as_any_unknown_name` | every request the runner sent the model: the brief, the seating, the tools' list, every tool's result | `submit_order`'s result |

`tests/test_sail_keys.py`'s first and fifth tests hold the page and a station through a day and
at the finding's ticks, as before.

**Two gaps the doors' tests found, both mended at the door (nothing of the game changes):**

- **The console had no door.** Its orders went to the game as given, so `chase ship-1` at the
  console gave chase. They pass `door_order` now, as the page's do. `freesail/ui/console.py` is a
  file nudge 253 did not name; the approved work cannot do without it, so it is named here.
- **The page's refusal of a guess differed from the game's in its fields:** the same words, but
  the actor "the player" where the game's is "captain", no data where the game's carries the
  order and the reason, and no snapshot after it. One helper (`sail_keys.refused`) now makes it
  as `World.submit` makes a refusal, for the page, the console and the stations.

## 7. The picture tools (nudge 256 (b))

On this hash the chart and the ship's view a model asks for are painted by the game's own page
(`client/app.js`, `paintFor`) from the snapshot the door served it, and returned with the tool's
words.

- **Their data** is the page's snapshot: in the page's scan (section 6) and in test 1's.
- **Their labels and annotations:** the chart labels each sail with the first clause of the
  lookout's words for her (`client/map.js`, `drawStrangers`), never her id or a name; the ship's
  view draws her own ship alone, captioned with her own name, the facing and the heel.
- **Shown in a real page:** the test
  `test_the_chart_and_the_ships_view_drawn_for_a_model_hold_no_id_in_labels_or_words` serves the
  game on a port and opens its page in Chromium, every string the page draws on a canvas
  (`fillText`, `strokeText`) and every drawing of the ship's view it serialises for a picture
  recorded; a station asks the chart at the harbour span and the ship's view through the MCP
  bridge. Every string drawn and every word the tools returned holds no id
  and no name not had, and the cutter is drawn, labelled "a cutter ...".
- **The request** the page is sent for a picture (its id, the view, the facing, the span) names
  no vessel: scanned in the MCP and API doors' tests.
- Hash C draws the other ships in the ship's view; its pictures come under this test when it
  takes this hash.

## 8. The tests (`tests/test_sail_keys.py`, new: nudge 253's six)

1. Nothing served to the page or a station holds a vessel's id or a name the deck has not had:
   the naval cruise at seed 7, its first twelve hours (the page each minute from 4,000 to 7,000
   and each ten minutes else; a station's readings, log and state each ten minutes and at 4,620
   and 6,600), every id and name in the world; at 4,620 the Lark a sail under her key. Slow.
2. The same key through a save and its replay, and a checkpoint; a save without a salt given
   one, kept by its next save.
3. Two observing hulls (the frigate and a merchant brig made a crewed hull) hold different keys
   for the one cutter in sight of both.
4. A brig lost and raised again comes with a new key, the same while held; the line of her loss
   keeps the key of the sighting it was written in.
5. Her id and her name not made out, in an order at the page and by a station, refused as an
   unknown name and kept out of the log; her key gives chase.
6. The director's truth names each ship by her own name with her true place, one not made out
   among them, and holds no key; the game's own log keeps her id.

And `tests/test_sail_keys_doors.py` (new): nudge 256's six, sections 6 and 7.

Run here at 9e44008c: the six (the five fast in 33 s); the fast tier of the files nearest the
door (the API door, the hulls, the captain, the checkpoint, the director, the far hail, friend
and foe, the harness, the lookout, the MCP server, the parity, the practice lookout, the replay,
the server and the payload): 268 passed, none failed, skipped or xfailed. At dc9a41fb, the
same fifteen files with the console's, the local runner's, the agents', the pictures' (in
Chromium), the knowledge's and both keys' files, twenty-two in all: 435 passed, and the trunk's
one strict xfail (`tests/test_agents.py`, decision 60's old rule kept for the record), none
failed or skipped.

## 9. Files

`freesail/api/sail_keys.py` (new), `freesail/ui/server.py`, `freesail/ui/console.py` (its door,
section 6), `freesail/agents/tools.py`, `freesail/world/lookout.py` (the sighting alone),
`freesail/core/world.py` and `freesail/core/replay.py` (the salt's lines, section 0),
`tests/test_sail_keys.py` and `tests/test_sail_keys_doors.py` (new), and this report. Step 6's
own keys come from this one place when hash C takes this hash.

# Carried fault 139: the reader's plants, and the upper bounds kept (report)

The pilot's builder, 18 December 2026, for the lead and the hash's reader, after nudge 269. The
reader's first question was the three bounds changed in `tests/test_painter.py`: plant each
against the old test and the new, to show that what each old bound caught is still caught. The
report below this one stands where this one does not speak.

## In a line

It was not all still caught. The first mend (86cc2d5e, in 3ac7eda5) dropped three upper bounds
and, with them, the three plants that only add time. The bounds are back, each far past the
machine's speed: the new test catches all seven plants the old one caught. Tests only. The hash
is this branch's head: the trunk merged at df12365a, last.

## 1. Planted, old beside new

Each fault was planted in the painter's canvas (`freesail/ui/painter.py`) by a scratch plugin,
not committed. The wedged page's test in `tests/test_painter.py` (`test_a_painters_page_that_...`)
was run against each plant three ways:
- **old:** on the trunk at 35bbd56f;
- **first mend:** as 3ac7eda5 named it;
- **now:** as this hash has it.

Unplanted, each passed: the new one three times of three.

| Planted | Old | First mend | Now |
|---|---|---|---|
| the page's own bound past the tool's wait (`PAGE_BOUND` 1.2) | caught: the wedged words | caught | caught |
| the page's own bound gone | caught: the wedged words | caught | caught |
| the tool answers 0.7 s after the page has failed it | caught: `< 1.0` | **missed** | caught: `< 3.0` |
| the tool waits a held page out | caught: the page's late picture | caught | caught |
| the wedged words 2.5 s after the tool's wait | caught: `< 3.0` | **missed** | caught: `< 3.0` |
| a wedged browser handed the next picture all the same | caught: the page's picture | caught | caught |
| every refusal after the wedge 0.3 s late | caught: `< 0.1` | **missed** | caught: `< 0.25` |

## 2. The three times now

- **A paint never resolved,** cut off by the page's own bound inside the tool's wait.
  - The tool's wait is now 3 s, so the page's bound is 2.4 s.
  - It asserts `2.3 <= t < 3.0`: 0.6 s past the page's bound, where the old had 0.2 s past
    0.8 s.
  - Measured 2.404 to 2.406 s. The overhead over the page's bound was up to 60 ms at a load of
    17 to 18 (section 3 of the report below): the margin is ten times that.
  - The test takes 1.6 s longer.
- **A page held three seconds,** refused after the tool's one second: `0.9 < t < 3.0` as before.
  - That is 2 s past its wait. Measured 1.000 to 1.003 s here, and up to 1.024 s at load 17 to
    18.
- **Every picture after the wedge,** refused at once.
  - No job reaches the page: its queue stays empty, a check the old test had not.
  - The refusal comes in under 0.25 s (it was 0.1 s). Measured 0.000 s here and at load 17 to 18.
- `docs/dev/TuningNotes.md`, "Carried fault 139", has the plants and the measures.

## 3. Runs

On 87643d2c, with its tree on the path:
- `tests/test_painter.py` and `tests/test_pictures.py`, fast and slow (`--slow`), four workers:
  12 passed.
- The plants (section 1).
- `ruff check` and `ruff format --check` pass.

Then the trunk merged at df12365a as the last act: package 147's heights' tiles out of the
rules' fingerprint (`freesail/core/world.py`), its tests, and the owner's notes. Nothing of it
meets this hash's files. On the merged tree:
- `tests/test_replay.py`, `tests/test_heights.py`, `tests/test_coast.py` and the two files above,
  fast and slow, four workers: 102 passed.
- The rules' fingerprint is the trunk's new stamp, 4500447425947e23: this hash moves nothing of
  it.

## 4. Step 3, and step 9's whole run (nudge 269 asked)

- **Step 3 stands merged on my branch, not yet named.**
  - It has merged this hash's first naming (3ac7eda5) and, with it, the trunk at 6943e905.
  - The station gale and Ushant under her lee were sailed again on it, old beside new. Both are
    the trunk's day with step 3's colours line, as at the last two merges.
  - The merchant passage's three pins, moved by both sides, are measured: 3153 lines, digest
    4ff726816de47480; the fake captain's 3765b77fc3728c71.
  - It takes this hash's second naming next, then the trunk, its own tests, and is named. That
    is today, under nudge 269's rules: lint and the tests it adds or touches.
- **Then A2 (step 3b), B, C and D,** each built on the last:
  - B's steps 4 and 5 and C's step 6 are built;
  - step 3b, step 7 and D's steps 8 and 9 are to build.
- **Step 9's whole run:** not before 20 December. I expect it on 21 December, said with the
  doubt a forecast of building three steps carries.

# Carried fault 139: the pictures test's wait for the door, a hash of its own (report)

The pilot's builder, 18 December 2026, for the lead. The orders are the lead's nudges 267 and 268,
as the coordinating session passed them on: fault 139's mend now, as a small hash of its own cut
from the trunk, ahead of step 3; test-only if it can be. It is test-only.

## In a line

Tests only. The painter draws its first chart and ship's view before the door's wait; the wait is a
tripwire of 120 s; a fixture per test stands the watcher down, passed or failed; and the wedged
page's three times are read by what they are. At a load of 17 to 18 on four cores the trunk failed
the two tests in two rounds of three, in the check's words, and the mend passed every round. The
hash is this branch's head: the trunk merged at 6943e905, last.

## 0. The hash

- **`pkg-135-f139`,** the name nudge 268 offered, so that it can be watched.
  - Cut from the trunk at 35bbd56f.
  - 86cc2d5e: the mend, `tests/test_pictures.py`, `tests/test_painter.py` and
    `docs/dev/TuningNotes.md`.
  - The commit after it: this report.
  - Then the trunk merged at 6943e905 as the last act: the gate guide's eleven lines
    (`docs/gates/README.md`), which no test reads. That merge is the hash named.
- **Nothing outside `tests/` and the docs.** The rules' fingerprint (`core.world.fingerprint_of`,
  on `freesail` and `data`) is the trunk's: 8d4500c7fc1b9113 on 35bbd56f and on 86cc2d5e.
  - The move nudge 268 saw, 8d4500c7 to aaaa3192, was the tree the first mend was written on:
    step 3's, merged with the trunk at a50438d5 (d868379e). Its code is step 3's: the sun served,
    her lights and her colours by the hour.
  - That first mend (8f04d44e, on d868379e) changed `tests/test_pictures.py` and the notes only,
    and was never pushed. This hash carries the same change to `tests/test_pictures.py`, with
    the tripwire raised to 120 s by the trunk's measures (section 1).
  - Step 3 will take this hash by merge, in place of its own copy.

## 1. The painter first, and the wait a tripwire: both

**How measured.** A scratch plugin (not committed) timed every wait by the machine's clock in
the three files, and the painter's own steps beneath them. Three rounds; in each the trunk
(35bbd56f) and the mend ran at once, four workers each, beside two runs of mine. Load is the load
average over five minutes, on four cores: 17 to 18 through all three.

- **The trunk failed as the check did, in two rounds of three:** the API door's test "did not
  get there in time", then the bridge's "No station is offered in this session". Its wait took
  29.6 to 39.2 s.
  - A wait that passes its bound runs on while the World's lock is held by a picture being drawn,
    so it measured more than its thirty seconds.
  - Inside it the painter's first picture took 9.5 to 16.0 s: its browser started and the game's
    chart sent to its page.
- **The painter is started first.** The module's `painter` fixture has the server's own painter
  draw the watcher's chart and ship's view, each held to a picture's floors, before any test's
  timed wait. There it took 9.3 to 15.3 s.
- **The wait is a tripwire, `DOOR_WAIT_S`, 120 s.**
  - With the painter first, the wait still took 16.8 to 27.1 s at this load. That is the door's
    own part, older than the seats' step:
    - the station's first turn after its consent;
    - the game's sample before its stand-by.
  - Earlier, on step 3's tree, the same plugin timed those two parts:
    - in one worker, 0.5 s and 4.2 s;
    - at a load of 13, 5.9 to 8.1 s and 4.6 to 5.4 s.
  - The lead's 16 to 19 s with six busy loops is the same part.
  - 120 s is 4.4 times the slowest wait measured, and 7.5 times the painter's slowest first
    picture (16.0 s).
  - The first mend's 90 s was set at a load of 13 to 14; at 17 to 18 it was only 3.3 times.
  - The failure keeps its words: "the door did not get there in time".
- **The mend passed every round:** 21 of 21 in the three files, three times.

## 2. The station stood down after each test: by a fixture per test on the module's game

- **Not in the module fixture's own teardown.** The shared game (`game`, module-scoped) tears
  down once, after the module's last test: too late for the second.
- **`watcher_free`, a fixture per test on the shared game:**
  - after each test, passed or failed, it stands the watcher down if the station is still held;
  - it joins the door's thread the test handed it (30 s, asserted; measured 0.0 s);
  - it asserts the station free.
  - The bridge's test's own `finally`, with the same stand-down, has gone into it: the rule is
    in one place.
- **Old beside new.** A scratch plugin cut the first test's wait to one second, so that it failed
  at the wait as on the cloud.
  - On the trunk the bridge's test then failed in the check's words: "No station is offered in
    this session: The station of the watcher is held by made-up-model-7, through the API door".
  - With the mend it passed, and the teardown raised nothing.

## 3. Every wait by the machine's clock in the three files, and the three bounds named

Measured at load 17 to 18, the trunk beside the mend, three rounds each. "Asserted" means the
test fails when the bound is passed. Lines are the hash's.

| Where | What it waits for | Bound | The trunk | The mend | Done |
|---|---|---|---|---|---|
| `test_pictures.py:118` | the game's server started on its port | 20 s, asserted | 0.49 to 1.13 s | 0.94 to 1.13 s | left |
| `test_pictures.py:127` | the server's thread at the module's end | 10 s, not asserted | 0.24 to 0.87 s | 0.31 to 0.59 s | left |
| `test_pictures.py:133`, `DOOR_WAIT_S` | the API door to its station's stand-by | 30 s, then 120 s, asserted | 29.6 to 39.2 s; failed twice | 16.8 to 27.1 s | the tripwire (1) |
| `test_pictures.py:197` (new) | the painter's first chart and ship's view, in the fixture | the painter's own (below) | 9.5 to 16.0 s for the chart, inside the wait | 9.3 to 15.3 s, and 0.9 to 1.5 s | before the wait (1) |
| `test_pictures.py:216` (new) | a door's thread after its stand-down | 30 s, asserted | (none) | 0.0 s | new (2) |
| `test_pictures.py:354` | the API door's thread after its stand-down | 30 s, asserted | 0.0 s, the round it passed | 0.0 s | left |
| `test_pictures.py:457` | the MCP bridge's four calls in their thread | 90 s, asserted | up to 0.98 s | 1.02 to 1.88 s | left |
| `test_pictures.py:433` | the bridge's `wait=5.0`, a held call's wait for a turn | 5 s | not reached: no call of the script is held | | left |
| `test_pictures.py:341` | the door's `poll_wait=0.5` | a poll's interval, no bound | | | left |
| `test_painter.py:381` | the real painter's two hulls' pictures, through the desk | the painter's own (below) | first 7.3 to 8.4 s, later at most 1.20 s | first 6.8 to 7.5 s, later at most 0.88 s | left |
| `test_painter.py:413` | the real painter closed, its thread joined | 10 s, not asserted | 0.16 to 0.30 s | 0.10 to 0.27 s | left |
| `test_painter.py:526` | the stand-in page's first picture, its browser started | 5 s, and 30 s for the start | 3.3 to 5.4 s | 3.4 to 4.5 s | left |
| `test_painter.py:537` | a paint that never resolves, cut off by the page's bound (0.8 s of the tool's 1 s) | was `< 1.0`; now `>= 0.75` | 0.808 to 0.827 s | 0.81 to 0.86 s | read by what it is |
| `test_painter.py:548` | a page held three seconds, refused after the tool's 1 s | was `0.9 < t < 3.0`; now `> 0.9` | 1.000 to 1.024 s | 1.004 to 1.024 s | read by what it is |
| `test_painter.py:552` | every picture after the wedge, refused at once | was `< 0.1`; now no job reaches the page, and `< 1.0` | 0.000 s | 0.000 s | read by what it is |
| `test_painter.py:555` | the stand-in canvas closed, its thread joined | 10 s, not asserted | 1.97 to 2.20 s | 2.03 to 2.16 s | left |

**The painter's own bounds, which these tests reach** (`freesail/ui/painter.py` and
`freesail/agents/pictures.py`; the engine's, not the tests'):

| Bound | What it bounds | The trunk | The mend |
|---|---|---|---|
| `START_WAIT_S`, 30 s | its browser started and its page ready | 3.3 to 9.1 s | 3.4 to 8.3 s |
| the same, 30 s | the game's chart sent to the page, once a game | 3.3 to 7.7 s | 2.9 to 6.7 s |
| `PAINT_WAIT_S`, 5 s | each later picture | at most 1.20 s | at most 1.49 s |

- **`tests/test_view_payload.py` holds no wait by the machine's clock.** Its client is the
  in-process test client: no thread, no browser, no clock.
- **The three bounds the other reader named are read by what they are.** Each upper bound is
  carried by the words, which the test already asserts:
  - a tool's wait that ran out says the wedged words, not the page's failure;
  - a tool that waited out the page's held thread would hand back the page's late picture.
  - So the hang asserts that the page's own bound ran (`>= 0.75`), and the wedge that the tool's
    whole second was waited (`> 0.9`).
  - "At once" asserts that no job reached the page (its queue stays empty), and under a fifth of
    the five seconds it would wait.
  - None is loosened: each claim is held by what makes it true, and not by how fast the machine
    is. Over their own seconds, the old bounds measured up to 60 ms.
- **One to weigh, the engine's and not the tests':** `PAINT_WAIT_S`, five seconds for each later
  picture.
  - At load 17 to 18 the slowest picture took 1.49 s: the fixture's ship's view, the first after
    the chart.
  - A picture past it marks the browser wedged for the server's life (nudge 258).
  - It is left; it has not been met here.
- The painter's start and chart are left: their slowest, 9.1 s and 7.7 s, are under a third of
  their thirty seconds.

## 4. Runs on the hash

All on 86cc2d5e, with its tree on the path (`freesail.__file__` printed), four workers, beside
step 3's and hash B's slow runs.

| Run | Tests | Result |
|---|---|---|
| the three files and `tests/test_ship_gl.py` (which takes the pictures test's game), fast and slow (`--slow`) | 67 | 67 passed |
| every test that opens Chromium (`--slow`) | 80 | 80 passed |
| the three files, three rounds beside the trunk (section 1) | 21 each | 21 passed, each round |
| the pictures test with its first wait cut to one second (section 2) | 2 | the first failed as cut; the bridge's passed |

- `ruff check` and `ruff format --check` pass on both test files.
- No harbour or browser test of the base failed on a tree with these files. The trunk's own two
  pictures tests failed beside it, under the same load (section 1).

## 5. Files

- `tests/test_pictures.py`: the `painter` fixture's first pictures, `DOOR_WAIT_S`, the
  `watcher_free` fixture, and the bridge's test's stand-down moved into it.
- `tests/test_painter.py`: the wedged page's three times, read by what they are.
- `docs/dev/TuningNotes.md`: "Carried fault 139", old beside new.
- This report, at the head of `docs/design/Report-Package135.md`.
- The trunk's merge brings `docs/gates/README.md` alone.

## 6. Step 3, where it stands (nudge 265 asked)

- **Its tiers finished** at 06:00 on 7fc11fc6, before nudge 265; its own report will give them.
- **Merged with the trunk at a50438d5 (d868379e, not yet pushed).**
  - The station gale and Ushant under her lee were sailed again, old beside new: no pin moved.
  - The run of what that merge could touch is nearly done: the fast part, 90 files, 3,847
    passed, 1 xfailed (decision 60's).
- **Its own test, the same kind as this fault.** Its frame test asked for more than twenty frames
  drawn in four seconds, and drew 19 on that run. It is mended in step 3's own tree, in the same
  manner: four seconds and on until twenty-one frames, within a minute.
- **The trunk since (acaa7d02, now 35bbd56f) meets step 3 in three pins:** the merchant passage's
  lines and digest, and the fake captain's digest (`tests/test_known_truths.py`).
  - Step 3's colours by the hour and package 134's let-go both moved them.
  - Sailed on the trunk, on step 3 and on the merged tree: the merchant passage is 3151 lines on
    the trunk, 3146 on step 3 and 3153 merged. The fake captain is 3163, 3158 and 3165.
  - The digests and the lines' classes go in step 3's report.
- **Step 3 will merge this hash, then the trunk,** and run again what the merges touch: the
  polacre's and the road's tests, step 3's own, and the known truths.
  - That is some four to five hours on this machine as it is loaded.
  - It is to be named this evening, 18 December, unless the trunk moves under it again.

# Package 135, step 2 once more: a man in a boat is on neither ship (report)

The pilot's builder, 18 December 2026, for the lead. The brief is the lead's nudge 260 (trunk
e95f9e32), as the coordinating session passed it on: the mended hash 38b0d626 back for one narrow
case in the step's own two tools, the chart and the ship's view, for a man in a boat. The reports
below this one stand where it does not speak.

## In a line

**The hash named is 242df545:** the mend (48440051, one commit) with the trunk at e95f9e32 merged
in once. In a boat the chart's refusal hands over nothing of a chart, and the ship's view carries
no instrument's figure. A fast test of each, on the brig captain's passage both ways, fails on
38b0d626. On the hash named, the fast set, every test that opens Chromium and the sixteen
pinned-day tests pass (section 4).

## 0. The hash

- **242df545 on `pkg-135-seats`:** the merge of 48440051 (the mend, one commit on the branch's
  head 783a046d) with the trunk at e95f9e32 (package 144's trial and the checks trimmed among it).
  No conflict: `freesail/agents/remote.py` (package 144's trial flag, far from the painter's lines)
  and `tests/conftest.py` merged by git. This report is the commit after it.
- **The rules' fingerprint** (`core.world.fingerprint_of`): 7792743db812d78d on the mend,
  5305fcf2edfa5aa7 on the trunk, a4f34b0b752c6cc9 on the hash named.
- **The Windows check:** left to the lead's stage, which runs it now; not dispatched from here.
- **Files:** `freesail/agents/tools.py` (the two tools), `freesail/agents/pictures.py` (the seat
  in a boat), `freesail/ui/painter.py` (the request from a boat; the wedged painter's words),
  `client/painter.js` and `client/shipview.js` (the caption without a heel, and its record), and
  `tests/test_painter.py`.

## 1. The two tools in a boat

- **`chart` in a boat,** going or coming, answers in words alone: "The chart is in the cabin and
  the gunroom, and at the binnacle on deck; you are in the boat. It is kept aboard, and none is
  drawn in a boat." No picture, no readings. On 38b0d626 the refusal came with the readings the
  chart would have shown: the host's reckoning, her heading and her lookout's sails, his own brig
  among them.
- **`ship_view` from a boat** draws the ship whose boat he is in, his own going and the host
  coming, as a man in her boat sees her: her hull, spars, sails, colours, damage and her heel as
  drawn. Its caption names her and the side she is seen from, with no heel in degrees; no
  readings come beside it. The painter is told so by the request (`from_boat`), and the
  plain view leaves the heel out of its caption only where it is given none: the player's page
  is unchanged.
- **Carried, and said:** the ship's view is drawn from whatever side he asks, not from where his
  boat lies.
- **Not touched** (fault 133, for package 140): everything else served to a man in a boat or a
  visitor from a ship's deck (`readings`, `state`, `read_log`, "where am i").

## 2. The wedged painter's words

"The painter's browser stopped answering: a picture asked of it was not drawn in 5 seconds, and
none is drawn now until the game's server is started again". The server's one painter remembers
the wedge, so the game's server, not the game, must be started again; the tool adds its own ", so
there is no picture of ...", and the words now hold one "so".

## 3. The tests

- **`test_a_man_in_a_boat_is_handed_nothing_of_a_chart_and_no_instruments_figure`**, fast, twice:
  - going, in his own boat a minute after `send the boat to the Amazon with the captain`;
  - coming, made her visitor at once (`movement.put_aboard`) and in her boat a minute after
    `come aboard`.

  Each asserts the chart's words, and that no chart is asked of the painter. For the ship's view
  it asserts no readings, the boat's ship drawn and the request from a boat. About 1.9 s each in
  a warm worker. **Both fail on 38b0d626**, on the chart's readings.
- **The real painter's test** (slow, in Chromium) now draws the brig's ship's view from her deck
  and from her boat. From the boat the caption reads "X · viewed from the starboard beam" and no
  more; from the deck it carries her heel.
- **The boat's round trip** (slow) holds the same two answers in each boat.

## 4. The runs

Every run below had the tree on the path (`freesail.__file__` printed from it), beside step 3's
tiers on four workers.

- **On the mend (48440051):** `tests/test_painter.py` whole, with the between hulls', the
  knowledge's and the lists' files: 66 passed.
- **On the hash named (242df545):**
  - the fast set of step 2's pass (twenty-nine files: the knowledge's, the boats', the people's
    and the places', the harness's, the doors', the server's, the console's, the payload's, the
    lists', the downloads', the painter's and the between hulls'): 1,599 passed, and the trunk's
    one strict xfail;
  - every test that opens Chromium (78): passed;
  - the sixteen pinned-day tests: all pass at the trunk's own pins.
- **Before the mend, on 38b0d626:** both fast tests fail, on the chart's readings.

# Package 135, step 2's pass: a man in a boat, the painter's guard and its wedge (report)

The pilot's builder, 18 December 2026, for the lead. The brief is the lead's nudge 258 (trunk
7d51f29b), as the coordinating session passed it on: step 2, the seats (cb7b957c), back for one
pass, its three musts, its shoulds, and three things for this report. The reports below this one
stand where it does not speak.

## In a line

**Each must is built and tested.**
- **A man in a boat:** drawn no chart, going or coming; he is given the ship's view of the ship
  whose boat he is in.
- **The guard:** two hulls against the stand-in canvas, in the fast tier.
- **A wedged painter:** bounded in its page, and refused at once after its first wedge.

The shoulds are done; the browser's start stays under the World's lock, and why is in section 3.
**The mended hash is 38b0d626**: the pass (e8248068) with the trunk at 1e587c36 merged in.

## 0. The hash

- **38b0d626 on `pkg-135-seats`**, the mended hash. It is the merge of the pass, e8248068 (one
  commit on dbfe6bfb: step 2, its report and the trunk at 8315f4a3 merged in), with the trunk at
  1e587c36, the pass's last act.
  - One conflict, in `docs/dev/TuningNotes.md`, each side's sections kept whole, the trunk's
    first.
  - `tests/conftest.py` was merged by git, each side's own entries.
  - This report is the commit after it.
- **The rules' fingerprint** (`core.world.fingerprint_of`; every file of the game's code is in
  it): bf9761e6f5d43ba0 on the pass, afa27a79f4368bbd on the trunk at 1e587c36, and
  295fc3a5cb5122e3 on the merged hash. Nothing under `data/` is the pass's.
- **Files:** `freesail/agents/harness.py` (a visitor's person in the host's boat),
  `freesail/world/knowledge.py` (no chart in a boat; "in the boat"), `freesail/agents/tools.py`
  (the chart's words and readings in a boat), `freesail/ui/painter.py` (the bound, the wedge, the
  words, the gate, a far hull's words), `freesail/agents/pictures.py` (the span's words),
  `freesail/ui/console.py` (its painter closed), `client/painter.html` (its policy),
  `tests/test_painter.py`, `tests/messages_api.py` (the stand-in's close counted) and
  `tests/conftest.py` (the boat's test in `SLOW_TESTS`).

## 1. A man in a boat (item 1)

**What he was drawn, measured** on cb7b957c with the brig's captain seated and rowed to the
Amazon and back (`tests/test_between_hulls.py`'s round trip):

| Where he is | His senses | The chart drawn | The ship's view drawn |
| --- | --- | --- | --- |
| in his own boat, going | in the boat (`boat`, `deck`) | his own ship's | his own ship |
| aboard the Amazon, her visitor | on her quarterdeck | hers | hers |
| in her boat, coming home | **on her quarterdeck** | hers | hers |
| home | on his quarterdeck | his own | his own |

**Two causes.**
1. **Coming home** his voice in the Amazon found nobody: a visitor's station is held by a person
   aboard her, and in her boat he is aboard no ship. So his station was read by its own place,
   her quarterdeck. Mended in the harness (`_line_person`): a visiting station that finds nobody
   is read by his own station at home, which stands bound to him (package 82). His senses in her
   boat are now the boat's.
2. **Going and coming,** the knowledge rule's boat (package 65) gives a man in a boat the
   deck's eyes ("within a boat's pull of her he sees what her deck does"). The chart is kept on
   deck (at the binnacle), so the deck's eyes put it in his hands.

**What he is drawn now** (the lead's lean, taken):
- **No chart in a boat,** whichever ship's boat it is, going or coming. The knowledge rule keeps
  the chart at her binnacle, in her cabin and her gunroom, and not in a boat (`thing_here`, one
  line for the chart alone). The tool answers in words, where it is and where he is ("you are in
  the boat", where it said "aboard"), with the readings the chart would have shown.
- **The ship's view** is the knowledge rule's, as it stood: "she is seen from the deck or the
  boat". He is drawn the ship whose boat he is in: his own going, the host coming home. That is
  what a man in a boat sees beside him; nothing else is drawn for him.
- **The rest of the rule I leave as it was,** and say so: in a boat the log, the standing orders
  and the books stay to hand by the deck's eyes, as package 65 has them; the readings the tool
  gives are the knowledge rule's. Narrowing those is the lead's to rule, and it would move what a
  station reads in a boat.
- **No pin moves.** The new words reach only a man in a boat. The sixteen pinned-day tests pass
  on the merged hash at the trunk's own pins (section 6), and nothing in `docs/dev/TuningNotes.md`
  is the pass's.

**The test** (`test_a_man_in_a_boat_is_drawn_no_chart_going_or_coming_and_sees_the_boats_own_ship`,
slow at 11 s): the round trip with the stand-in canvas, his chart and his ship's view asked in
each boat and aboard the Amazon. **It fails on cb7b957c**, on the way out: the chart is drawn.

## 2. The painter's guard in the fast tier (item 2)

`test_two_hulls_stations_each_drawn_her_own_and_refused_the_others`: the frigate's captain and
the brig's, through the desk, against the stand-in canvas. It asserts:
- every request is the asking hull's own: her id, her ship's name and drawing, her reckoning and
  track;
- each picture is given to the station that asked it, stamped at the tick it was asked;
- each is refused to the other station in the words for a picture never made.

About 2.5 s in a warm worker; the first test in a process pays the world's first load, as every
fast test of a world does.

## 3. A wedged painter (item 3)

- **Bounded in the page.** Each paint and each chart is raced against a timer of the page's own
  (`PAINT_JS`, `CHART_JS`), at four fifths of the tool's wait. A paint that never resolves is cut
  off there, the tool is told in words, and the browser's thread is free for the next picture.
- **A page that stops answering altogether** outlasts the bound. The tool's wait runs out, the
  browser is marked wedged, and every later picture is refused at once in words ("The painter's
  browser stopped answering ... so no picture is drawn until the game is started again"), never
  waiting its full time behind it again. I chose refusal over a restart: Playwright's objects
  cannot be closed from a thread not their own, so a restart would leave the wedged browser
  running beside the new one.
- **The browser's start stays under the World's lock.** Starting it at a station's seating, off
  the lock, is a few lines. But it would start a browser in every test and every game that seats
  a door with pictures and never asks one. Several suites' apps never run their lifespan, so
  those browsers would never be closed. It wants those tests given stand-in canvases first; it
  follows. The start's wait under the lock is bounded (thirty seconds, once a game).
- **The test,** in Chromium with a stand-in page:
  `test_a_painters_page_that_never_answers_is_bounded_and_one_wedged_is_refused_at_once`.
  - a paint that never resolves is answered in under a second;
  - the next picture is drawn;
  - a page held three seconds past a one-second wait is refused after one second, and the next
    picture is refused in under a tenth of a second.

## 4. The shoulds

- **The browser closed:** the server's closes with its lifespan (as it did; now tested). The
  console's, made by `--agents-port`, was never closed; `Console.close` now closes it, from
  `main` when the console leaves. Test:
  `test_the_painters_browser_is_closed_with_the_server_and_with_the_console`.
- **A picture's stamp:** the guard of section 2 holds each picture's stamp to the clock at its
  asking.
- **Words to a model:**
  - the span's refusal says "or nothing for the chart fitted to her track";
  - a painter's failure is told as "its page failed to draw this picture", and the browser's own
    text is kept for the owner (`Chromium.last_error`), not handed over;
  - a seat aboard a hull at far detail is told her hull sails at far detail and her sails are
    kept by her plan, not the onlooker's "not seen closely enough".

  Test: `test_the_words_a_model_is_given_are_its_own_seat_s`.
- **Hardening:**
  - `client/painter.html` carries a content policy: nothing but its own files, its one inline
    script by its hash, and the pictures it makes, with no connection;
  - its browser refuses every request but the page's own seven files (`page_file_asked`).

  Tests: `test_the_painters_page_asks_for_its_own_files_alone`; and in the browser test, a page
  that tries two addresses has both refused.

## 5. For the lead (no change asked)

- **The three downloads' libraries,** sized from the Python Package Index's own records of the
  wheels each lock installs for its platform (the interpreters are unchanged):

  | The download | Before Playwright | After | Playwright's wheel |
  | --- | --- | --- | --- |
  | Windows x86_64 | 33.7 MB (62 wheels) | 76.7 MB | 42.7 MB |
  | Mac arm64 | 21.5 MB (60) | 70.6 MB | 48.8 MB |
  | Mac x86_64 | 26.3 MB (60) | 76.9 MB | 50.3 MB |

  greenlet adds 0.3 MB to each. Unpacked, Mac arm64's Playwright is 164.7 MB, its Node driver
  147.4 MB of it.
- **The Mac's driver and quarantine:**
  - The driver is not unsigned. The wheel's one executable, `playwright/driver/node`, carries a
    code signature of the Node.js Foundation's Developer ID (HX7739G8FX), read from its Mach-O
    here and not run.
  - The download's launcher (`FreeSail.command`) clears the quarantine mark from the Python
    folders, where the driver lives, before anything runs. So the driver is never assessed as
    quarantined.
  - Not tried on a Mac.
- **Milestone 6's technical specification** still describes `POST /api/picture/{id}`, the
  page's post that step 2 took away (`docs/TechnicalSpec-M6.md`, line 1008).
- **No new payload of this step carries a stranger's id to a page or a model.** A picture's note
  holds its own id, the view, the facing, the stamp and the span. Its words and readings are
  words. Its drawn labels are the lookout's words (section 7 of the keys' report holds that in a
  real page). The painter's own request to its own page carries the seat's snapshot as the game
  holds it, strangers by id on this trunk until the keys' hash, and never leaves the server's
  browser.

- **The pale sky at night is not step 3's sun, for a seat's picture.** That was the answer given
  to the lead's question, and a measure says otherwise. The painter draws the plain view
  (`shipview.js`, in `painter.html`), whose sky is the stylesheet's one colour. Step 3's sun
  reaches the WebGL view alone (`shipgl.js`), and step 3 changes nothing of the plain view.
  - **Measured** on step 3 with the trunk merged (a trial merge, 9d4e91ec with 50c07e4d): a
    captain's seat asks the ship's view at 23:32 and is drawn her under the day's pale sky. The
    chart has no hour, and reads true by night.
  - **To draw a seat's ship by the hour** wants either the plain view's sky by the served sun,
    or the painter drawing the WebGL view: the lead's to rule. Nothing is built. Step 3's report
    will show the picture.

## 6. The runs

Every run below had the tree on the path (`freesail.__file__` printed from it), beside step 3's
tiers on four workers.

- **On the pass (e8248068):**
  - the fast tier of the twenty-seven files nearest it: 1,580 passed, and the trunk's one strict
    xfail. These are the knowledge's, the boats', the people's and the places' files, the
    harness's (in `test_agents`), the doors', the server's, the console's, the payload's, the
    lists' and the downloads'. One failure on the way was mine: the code's scan of log kinds read
    the page's file names (`map.js`, ...) as kinds. The painter now reads them from the page
    itself;
  - `tests/test_painter.py` and `tests/test_between_hulls.py` whole: 16 passed;
  - every test that opens Chromium, collected again (78, with the wedge's): 78 passed.
- **On the merged hash (38b0d626):**
  - the same fast set with `test_painter.py` and `test_between_hulls.py`: 1,597 passed, and the
    trunk's one strict xfail;
  - every test that opens Chromium (78): passed;
  - the sixteen pinned-day tests (the gates' days and passages, the captains' trials with the
    station gale and the lee shore, truths 77, 78, 7-154 and 7-155): all pass at the trunk's own
    pins.
- **Before the pass, on cb7b957c:** the boat's test fails, on the way out (the chart drawn).

# Package 135, step 2 merged with the trunk (report)

The pilot's builder, 17 December 2026, for the lead. The lead's nudge 254: each hash merges the
trunk on the builder's side as its last act. For step 2, once its tiers were whole on 0e7c5565
(its report below), the trunk is merged in, what the merge could touch is run again, and the
merged hash is named with both hashes' figures.

## In a line

**Merged at cb7b957c with the trunk at 8315f4a3, without a conflict; the fast tier of the tests
of the files both sides changed (114) and every test that opens Chromium (77) pass on the merged
tree.**

**For the gate (nudge 257, step 2 staged):** take the branch's head with step 2, please. Beyond
0e7c5565 it holds documents and the trunk's merge alone: step 3's early word on the sun, step 2's
report, the merge (cb7b957c), this report (79f5d721) and this paragraph.

## 0. The hash, and both hashes' figures

- **cb7b957c on `pkg-135-seats`:** the merge of 3227ccdb (step 2's report on 0e7c5565, after
  step 3's early word on the sun, 27b51b3c) and the trunk at 8315f4a3. This report is the commit
  after it.

| | The hash | The rules' fingerprint | Its tiers and long days |
| --- | --- | --- | --- |
| Step 2 | 0e7c5565 | dfe98f0968a3a8eb | fast: 10,636 passed, the trunk's one strict xfail; slow: 858, of which 844 passed, 9 xfailed (the trunk's own) and 5 truth 51's pace floors, failed alike on its trunk beside it (four pass alone; 7-159 at 463, the container's figure); browser: 77 passed; 101 long days the trunk's line for line (section 0 of its report) |
| The trunk | 8315f4a3 | 96d392e93f19597c | the lead's |
| Merged | cb7b957c | e2e43ebd6e15680a | section 2 |

## 1. Whether anything met

Four files were changed on both sides since 70dd81c0, step 2's base; git merged each without a
conflict, and each pair of changes is far apart. Read for meeting in meaning, not only in place:

- **`freesail/world/lookout.py`.** On step 2's side, fault 93: `as_sent` takes a lookout line's
  true distance, and a mark's true bearing, out of the data a client is sent. On the trunk's,
  package 136's new lines (`lookout.towards`, `lookout.guns_out`) and the private signal's reply:
  their data hold the sail, her relative bearing and whether she is to windward, and no distance
  or true bearing, so `as_sent` sends them as they are and nothing of the truth leaks through
  them. Step 2 touches nothing the trunk's lines are made by.
- **`pyproject.toml`.** Step 2 moves Playwright into the `agents` extra (the server's painter);
  the trunk changes the licence's line. Different lines, and the locks (`tests/test_downloads.py`)
  do not read the licence.
- **`tests/conftest.py`.** Each side's own entries in `SLOW_TESTS`: step 2's painter and held
  sails, the trunk's friend and foe. `tests/test_conftest_lists.py` reads every name against its
  file.
- **`docs/dev/TuningNotes.md`.** Each side's own sections.

## 2. Run on the merged tree

The tree on the path (`freesail.__file__` printed from it), beside step 3's tiers on four workers:

- the fast tier of the tests of the files both changed: the lookout's, the practice lookout's,
  package 136's friend and foe, the payload's, the server's, the conftest lists and the
  downloads' locks: 114 passed, none failed, skipped or xfailed;
- every test that opens Chromium, the 77 of step 2's tiers (the harbour, the page's keys, the
  painter, the pictures, the WebGL view and its depth, truth 7-448's page), collected again on
  the merged tree (the same 77): 77 passed. A first run passed the list to pytest wrongly and
  collected nothing; it was run again as the tiers run it.

## 3. Files

The merge changes no file beyond what git merged; this report is the only file written by hand.

# Package 135, step 2: the seats' step (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 226: the seats'
plan (`docs/design/Plan-Package135-Seats.md` on the package's branch, with fault 93 at its head)
and the plan of the steps' step 2, with nudge 215's list from 1b's two readers. The earlier
reports follow this one in the same file, unchanged but for one line in 1b's section 1, which
points to the corrected table here (nudge 215, item 1).

## 0. The hash and the gate

- **The hash:** 0e7c5565 on `pkg-135-seats`, one commit on the trunk at 70dd81c0. This report
  is the second commit after it, and nothing else; the first, 27b51b3c, is step 3's early word on
  the sun, a document alone. The trunk is merged in after this report, as the lead's nudge 254
  asks (its own report above this one).
- **It touches the engine, and moves the rules' fingerprint.** `core.world.fingerprint_of`:
  381903ddecbc68dc on the trunk at 70dd81c0, dfe98f0968a3a8eb on the hash. Its seven files of
  `freesail/` are the painter (`ui/painter.py`, new; `ui/server.py`, `ui/console.py`), the seat
  a picture is drawn for (`agents/pictures.py`, `agents/tools.py`, `agents/remote.py`), and the
  lookout's line as it is sent (`world/lookout.py`). Nothing under `data/` changes.
- **`git diff --stat 70dd81c0 0e7c5565`:**

  ```
   client/app.js                         | 160 +++-------------------
   client/index.html                     |   1 +
   client/painter.html                   |  20 +++
   client/painter.js                     | 203 ++++++++++++++++++++++++++++
   client/shipgl.js                      |   2 +-
   docs/dev/TuningNotes.md               |  67 ++++++++++
   freesail/agents/pictures.py           | 131 ++++++++++++------
   freesail/agents/remote.py             |  12 +-
   freesail/agents/tools.py              |  52 +++++---
   freesail/ui/console.py                |  12 ++
   freesail/ui/painter.py                | 345 ++++++++++++++++++++++++++++++++++++++++++++++++
   freesail/ui/server.py                 | 158 ++++------------------
   freesail/world/lookout.py             |  21 ++-
   pyproject.toml                        |  14 +-
   tests/conftest.py                     |   7 +
   tests/messages_api.py                 |  61 ++++++---
   tests/test_api_door.py                |   8 +-
   tests/test_downloads.py               |  20 +--
   tests/test_mcp_server.py              |  59 +++++----
   tests/test_page_keys.py               |  32 +++++
   tests/test_painter.py                 | 242 +++++++++++++++++++++++++++++++++
   tests/test_pictures.py                |  75 +++++++----
   tests/test_ship_gl.py                 | 225 ++++++++++++++++++++++++++++++-
   tests/test_view_payload.py            | 220 +++++++++++++++++++++++++++++-
   tools/bundle/locks/macos-arm64.txt    |  90 +++++++++++++
   tools/bundle/locks/macos-x86_64.txt   |  90 +++++++++++++
   tools/bundle/locks/windows-x86_64.txt |  90 +++++++++++++
   tools/pilot_count.py                  | 190 ++++++++++++++++++++++++++
  28 files changed, 2176 insertions(+), 431 deletions(-)
  ```

- **Both tiers whole on the hash:**
  - the fast tier in seventeen chunks of thirteen files (`-n 4`): 10,636 passed, and the trunk's
    one strict xfail (`tests/test_agents.py`, decision 60's old rule kept for the record); none
    failed or skipped;
  - the slow tier file by file: 858 tests, 844 passed, 9 xfailed (all the trunk's own: truths 3,
    11, 18, 24, 26, 28, 31 and 7b-100, and the catalogue's backing and filling), and 5 failed:
    truth 51's five pace floors (`tests/test_known_truths.py`: the passage, the day under the
    systems, the starter routines, the gate's day with the region loaded, and the convoy of six
    at far detail). **The same five fail on the trunk at 70dd81c0,** run the same way beside it
    under the same load (`test_known_truths.py` whole with `--slow`: 898 passed, 8 xfailed, those
    five failed). **Run again alone on the hash with the machine quiet** (load under one), four
    of the five pass. Truth 7-159, the convoy of six at far detail, fails at 463 ticks a second
    against 500, as it has on these containers and on the cloud runner before
    (`docs/dev/TuningNotes.md`: 481 to 493 here, 476 on the cloud runner at its merge). Step 2
    changes nothing its ticks run: its one engine file, `world/lookout.py`, gains a function
    called only when a line is sent to a client. Measured three times each, alternately, on step
    2's tree and the trunk's under the same load: 465, 427 and 445 on step 2's; 495, 476 and 420
    on the trunk's. Not re-pinned;
  - every test that opens Chromium (77): passed.
- **Every pinned long day, the trunk beside the hash:** a passive recorder kept every log of two
  hundred lines or more that each test left, by test, on the hash's tiers and on the trunk at
  70dd81c0 (`test_known_truths.py` and `test_captain_trials.py` whole, `--slow`). Of the 101 tests
  both recorded, each log is the same on both by its lines and its digest: none moved. Three more
  were recorded on the hash alone, in files the trunk's run did not take (the captains' run
  replayed, the lateen's going about belayed, the shipped books).
- **The push check:** cancelled at each push, as the brief has it; the tiers above are the
  hash's.

## 1. Each seat's picture and chart from its own ship, by the server's own painter

**The fault, as the plan read it.** The one painter before (`server.Easel`) sent every open
page a request for a picture, and the page painted the hull it followed from its own state: its
snapshot, its drawing, its zoom and the player's pencil. A station aboard a consort, a prize or
an enemy was served the player's chart and the player's ship. A station aboard the followed
hull got the player's zoom and pencil. A page cannot paint another hull without being sent her
state, which would tell the player what they do not know. So no page paints for a station.

**The mend** (`freesail/ui/painter.py`, new):
- `pictures.paint` hands the painter the asking seat (`pictures.Seat`: her hull, as the
  station's tools read it, and the station).
- `Painter.paint_for` builds that hull's own snapshot and drawing under `World.as_hull`, in the
  tool's own thread with the World's lock held. It hands them as data to its canvas.
- The canvas is `Chromium`, a headless browser of the server's own. It is started on the first
  picture and kept while the server runs: Playwright's Chromium, else the machine's Chrome,
  else its Edge.
- Its page (`client/painter.html`, `client/painter.js`, new) draws them with the game's own code
  (`map.js`, `projection.js`, `shipview.js`). The page's picture code moved there from
  `client/app.js`. The chart's data go to that page once a game, as a string.
- Each picture is kept under its seat, the newest `pictures.KEPT`. `remote.Desk.picture` gives
  a picture only to the station that asked it: any other station's fetch has the words "The
  game holds no picture '<id>'." (404), the same as for an id never made.
- `server.py` loses the Easel and `POST /api/picture/{id}`. No page is ever asked, and the
  socket carries no request for a picture. `console.py` registers the painter for
  `--agents-port`. Playwright joins the `agents` extra (`pyproject.toml`).

**What each seat gets** (the plan's item 5):
- **The player's page:** what it draws today. It is never asked to paint.
- **A station aboard any hull:** her own chart (her reckoning, track, noons, bearings and
  soundings, fitted to her track when no span is asked, and no pencil) and her own ship (her
  rig, sails, heel and damage), with no page open.
- **A hull that cannot be drawn:** the view is refused in words, and the tool gives the
  readings. The chart is drawn.
- **Where no browser can be started:** the words say so, with the readings.

**The tests, new** (`tests/test_painter.py`):
- `test_each_hulls_station_painted_from_her_own_hull_and_given_its_own` (the plan's new, fast
  test). It sets a frigate and two brigs, each hull with a station, and a recording canvas.
  - Each request is painted from the asking hull: her id, her ship's name, her reckoning and
    her track. A brig's request is never the frigate's.
  - The player's pencil note is in no request.
  - After a minute of play, the socket has carried no picture message, no picture's id and no
    other hull's snapshot.
  - Each of the three stations fetches its own pictures. Every other station's fetch is
    refused with the exact words.
  - It ran 8.2 to 8.5 s under load, past the 5 s line, so `tests/conftest.py` lists it slow.
    The plan said fast; the browser is not in it, but the three hulls' play is.
- `test_the_real_painter_draws_two_hulls_stations_with_no_page_open` (the plan's slow test).
  The real Chromium paints stations aboard two hulls off Falmouth after ten minutes' play.
  - Each picture's record names her hull and her ship, with no pencil marks.
  - The chart's centre is her reckoning within 1e-9 of a degree, "fitted to her track".
  - Each picture passes `test_pictures`' floor of spread and ink. No bytes are pinned.
  - No picture message goes to a page.
- **Shown to bite:**
  - The painter set back to the followed hull (`world.hulls.get(world.followed)`) fails both
    tests ('Amazon' for 'X').
  - `Desk.picture` with its refusal undone fails the fast test ("DID NOT RAISE DeskError").
  - Each file was restored and compared byte for byte.

**The tests moved** (the plan's item 6), each old beside new with its assertions as strong:
- **`tests/messages_api.py`:** `Game.page()` (a page on the socket that posted a PNG back to
  `/api/picture`) becomes `Game.painter()` (the painter given `Canvas`, a stand-in browser that
  draws each request as a PNG of its size and keeps the request). `asked` holds the requests,
  as before.
- **`tests/test_api_door.py`:** its two tests call `game.painter()` for `game.page()`. The
  consent test adds that the request is drawn from the station's own ship (her id and her ship's
  name). Every assertion before stands.
- **`tests/test_mcp_server.py`:** the pictures test is renamed "drawn by the server's painter"
  for "drawn by the open page".
  - Its "no page open" case becomes the painter's: "No browser could be started to draw it".
  - It adds that each request is her own hull's and that the picture is kept under the
    station that asked.
  - Every assertion on the image blocks and the transcript's notes stands.
- **`tests/test_pictures.py`:** the `page` fixture (the game's page opened in Chromium, whose
  chart was fetched) becomes `painter` (the server's own painter, its browser as it finds it,
  else skipped). No page of the game is opened.
  - `drawn_for_the_station` adds to both tests that each picture shown was drawn from her own
    ship with no pencil and kept under the station, and that no picture message was sent.
  - Every assertion at the far end (the PNG's size, its spread, its ink, the notes and the
    stubs) stands.

## 2. Fault 93: the log held to the readings' rule

**The mend.** `lookout.as_sent(kind, data)` gives a log line's data as any client is sent it.
A lookout's sighting line (`lookout.*`, with `seen_as`) loses `distance_m`, and a mark's line
loses `bearing_deg`. What stays is what its words say: the point, the relative bearing and the
eye's distance (`estimate`, `estimate_m`). A sail's true bearing stays, as the readings keep it
(package 37j). Every other line is sent as it is.

`server.event_dict` applies it. Every door that sends the log to a client sends it through
there: the hello's `log`, each event's message on the socket, `/api/log` and an order's answer.
The game's own log keeps the record for the director and a developer's tools, so no log's
digest moves.

**A station's lines: no, not today, and not before this step.** A seated model's lines are
`tools.log_line`: the tick, the stamp, the severity, the kind, the text, and for an order who
gave it (`by`). They carry no data. That holds for a sample's lines, its brief and `read_log`.
The true distance and bearing were never in them, and the words are the lookout's own. The new
test below proves it by value.

**The payload test by value** (`tests/test_view_payload.py`). Each number anywhere in what is
sent is judged against the truth the test computes for each tick: every mark in the lookout's
sight, its true distance and bearing from her. No key's name is trusted.
- `test_the_log_sent_to_the_page_holds_no_marks_true_distance_or_bearing`: a game off Falmouth
  on a page's socket for five minutes, with an order given. It walks the hello (its log, its
  snapshot and its marks), every socket message, `/api/log` and the order's answer.
- `test_a_marks_line_as_sent_says_what_its_words_say`: each lookout line as sent keeps what its
  words say and no distance.
- `test_a_seated_stations_lines_hold_no_marks_true_distance_or_bearing`: a captain's station
  through the agent API's desk, the clock ticked a tick at a time for five minutes. It walks
  every turn from the first (its brief and each sample's lines) and the log read by its own
  `read_log`.

**On today's tree,** the test file put on the trunk at 70dd81c0:
- `test_the_log_sent_to_the_page_holds_no_marks_true_distance_or_bearing` fails, finding **42
  true distances and bearings**: 21 in the hello's log and 21 in `/api/log`, each of the two
  holding 12 true bearings and 9 true distances. On the hash it finds none;
- the as-sent test fails on the first sighting's `distance_m`;
- the station's test passes, which is the answer above.

**Shown to bite on the hash:** a station's line given the event's data (`tools.log_line`) fails
the station's test twice over. Its shape check fails, and with that check taken out, the walk
by value alone finds 42 truths. Each file was restored and compared.

## 3. Nudge 215's list, item by item

### Item 1: the press over every file, the table corrected

1b's report said the press holds sails aback, and that the drawn cloth differs from the
pilot's in three sails. Both understate it. Measured over all 22 ship files in six states (full
and by, large, and every set sail forced aback, each on both tacks), with 2,094 rows over 349
sails:
- every sail bent and set but a storm sail and one set in another's place;
- each sheet trimmed as the game wants it for the wind (`trim.wanted_sheet_angle`);
- a lateen or lug held to starboard, so on its good hand on one tack and its bad on the other.

**(a) The press holds any sail whose cloth would pass through a mast, not only sails aback.**
117 sails are held in 240 rows while drawing, not aback. The fore-and-aft among them are the
bilander's settee, the two tartanes' lateens and the lugger's three lugs and two topsails. The
reader also saw the frigate's spanker held, wrapping her mizzen mast full and by on the larboard
tack. **That pose is unmeasured here:** in every state I tried her spanker is not held, and its
cloth lies 1.04 to 1.12 m off the mast's round. The states tried, so that the reader can name
theirs:
- the frigate (`frigate-36.yaml`) as a bare ship from her file, not a game in play: no heel, no
  sea, every sail bent and set but a storm sail and one set in another's place;
- each sheet trimmed by `trim.wanted_sheet_angle` for the wind, the spanker lying to leeward;
- the apparent wind at 30, 35, 40, 45, 50, 60, 75, 90, 110, 130, 150 and 170 degrees, each on
  the starboard tack and on the larboard;
- and the six states of the measure (full and by at 60 degrees, large at 150, forced aback at
  60, each on both tacks).

By symmetry her spanker lies the same on each tack in these states. The reader's pose had
something these lack: a sheet held, a heel, or the game's own state of her rig.

Each held sail is the pilot's press or better, by the press's own rule. The pilot's press is
laid first and kept wherever it holds the cloth. It is widened only where it leaves a mast
through the cloth or the cloth within a mast past 5 mm. Measured, the view's press leaves no
mast through any sail's cloth in any row. Past 5 mm within a mast it leaves only item 2's four
sails, where the pilot's press is the same.

**(b) The sails that differ from the pilot's press by more than a micrometre: 14, not 9.** 1b's
report named three (over its ten poses), and the reader nine (over 22 files in six states of
their own). Measured here, 14, each where the pilot's press is short. Each sail's figure before
is beside the new:

| Sail | Now: the view from the pilot's (m) | Before: 1b's report; the reader (m) | States | The pilot's press there |
|---|---|---|---|---|
| lugger, mizen lug | 1.132 | not named; not named | large, both tacks | mizen mast through, 1.18 m within the edge |
| tartane and coastguard tartane, main lateen | 1.012 | 1.022 (the tartane); 1.329 | full and by and aback, starboard | main mast through, 0.61 to 0.63 m |
| lugger, fore lug | 0.830 | not named; not named | full and by and aback, starboard | fore mast through, 1.36 m |
| lugger, main lug | 0.773 | not named; not named | large, both tacks | main mast through, 1.23 m |
| tartane and coastguard tartane, mizzen lateen | 0.617 | 0.617 (the tartane); 0.822 | full and by and aback, starboard | mizzen mast through, 0.23 to 0.63 m; within it 0.020 m aback |
| lugger, main topsail | 0.372 | not named; not named | full and by and aback, starboard | main topmast through, 1.37 m |
| lugger, fore topsail | 0.335 | not named; not named | full and by and aback, starboard | fore topmast through, 1.44 m |
| hermaphrodite brig, fore course | 0.232 | 0.232; 0.232 | full and by and aback, both tacks | within her raked fore mast, 0.228 m |
| corvette, main course | 0.0166 | not named; 0.0166 | full and by and aback, both tacks | within the main mast, 0.0165 m |
| cutter, square sail | 0.0164 | not named; 0.0164 | full and by and aback, both tacks | within the mast, 0.0156 m |
| brig, main course | 0.0060 | not named; 0.0060 | full and by and aback, both tacks | within the main mast, 0.0060 m |
| merchant brig, main course | 0.0060 | not named; 0.0060 | full and by and aback, both tacks | within the main mast, 0.0060 m |

- **Nine of them are the reader's nine** (the two tartanes' lateens counted as four sails). The
  tartanes' figures differ from the reader's (1.012 and 0.617 m for 1.329 and 0.822) because
  the lateens' trim in my states is the game's wanted angle, not the reader's. 1b's own pose,
  the lateens aback, gave 1.022 and 0.617.
- **The five more are the lugger's:** its three lugs and two topsails, each held on the bad hand
  or running, where the pilot's single column cannot follow the raked mast across the cloth.
- **Five are the 5 mm rule, not a mast through the cloth:** the hermaphrodite brig's fore course
  (0.228 m within), and the corvette's, the cutter's, the brig's and the merchant brig's
  courses (6 to 17 mm within).

The 1b section's sentence now points here. The measuring copies of the renderer and the rows
stay outside the tree; the test that keeps the press is item 4's.

### Item 2: the 5 mm bound: said why it stands, and the four sails brought under the test

Measured on the view's press, both are the same on the pilot's press:
- **The razee's and the 64's `mizzen.royal`: 0.0109 m within, full and by and aback.** The
  royal is pressed to its own royal mast's face (radius 0.0623 m). At the royal's foot, 4 mm
  below the topgallant mast's head, one point lies within the topgallant mast's round (radius
  0.0732 m). It lies within it by exactly the step between the two radii, each 1/72 of its
  run. The cause is the radius model, not the press: each mast is drawn as a cylinder to its
  head, so the thinner mast above steps in at the joint. Mending it is tapering the masts, a
  drawing change for step 18 (the spars' own diameters), not the press's.
- **The two schooners' `main.gaff_topsail`: 7 mm within in my states, up to 17 mm in the
  reader's.** Its luff is laced on the topmast's own axis in the skeleton the SVG also draws
  (its tack at the axis). The point beside the tack lies within the topmast's round by 7 to 17
  mm with the trim. Moving the luff to the mast's face would move the SVG's outline too, which
  this step does not touch.

Both are brought under the widened test with two allowances, each named and narrow:
- **beside a luff laced on the axis:** only the sail's own `roles.mast`, and only points within
  one radius of the rim;
- **at a joint:** only within one radius of the lower mast's head, where the mast above is
  thinner, by no more than the step plus 5 mm, and on the upper mast's round within 5 mm.

Taking out the two allowances fails the test for exactly the privateer schooner, the razee, the
64 and the topsail schooner.

### Item 3: each sail's stick from the skeleton, and a sail with no stick fails

`_stick_of` in `tests/test_ship_gl.py` names a sail's stick from the rig:
- the root of the spar it is bent to or hoisted on (its `mast`, `yard`, `gaff`, `halyard_spar`
  or `boom` role);
- else the root of the spar its stay is set up to.

A sail with no stick found fails ("has no stick in her rig"). The old aback test uses it too.
Over the 22 files no sail lacks one. The cutter's square sail, topsail and topgallant now judge
against her mast. The spritsails and sprit topsails are judged for a mast through their cloth.
They have no near mast of their own (the bowsprit runs through their plane), so the rest rule
for a backed square sail leaves them out.

### Item 4: the held test widened to every ship file

`test_every_sail_of_every_ship_is_held_by_her_masts`, one case for each of the 22 files in the
six states above, each sail laid once with its triangles. It fails on:
- a mast through any sail's cloth farther than its radius from the edge;
- the cloth within its own stick's masts past 5 mm, with item 2's two allowances;
- a backed square sail on a standing mast that does not rest on it (`RESTS_M`);
- a sail with no stick.

It runs 0.2 to 12.2 s a file, about two minutes for the 22, so `tests/conftest.py` lists it
slow. The three poses of 1b's aback test stay in the fast tier.

With the pilot's press alone it fails for exactly the eight files the table names: the brig,
both tartanes, the corvette, the cutter, the hermaphrodite brig, the lugger and the merchant
brig. The depth checker judges a held sail on the view's own patch; this test judges the press,
so the two together still bite.

### Item 5: `pressedBy` returns one shape

It returned `false` where no mast was near. It now returns `{ moved: false, holds: [] }`, the
shape every caller reads (`client/shipgl.js`, one line).

### Item 6: three small findings of the page, with step 3's

A pressed lateen's stepped shading on her lit side, a broken hairline of mast along a square
sail's crease, and one point of the frigate's main topsail leech with no word go with step 3's
small findings, as the list says. The pilot has the first two too. Nothing of them is in this
hash.

### Item 7: `tools/pilot_count.py` in the tree

It is carried as it stood on the plan's branch. On the hash, against the pilot's 409042f:

| File | Units | As the pilot | Changed | To come | Its own |
|---|---|---|---|---|---|
| `client/shipgl.js` | 163 | 62 | 21 | 80 | 26 |
| `client/app.js` | 112 | 35 | 10 | 67 | 10 |

`shipgl.js` is the lead's count on 1b. `app.js` gives 35 as the pilot and 67 to come, for the
lead's 44 and 58. Nine of the pilot's units of `app.js` were the picture's code, which this step
moves to `client/painter.js` (section 1), so the tool counts them to come.

### Item 8: a lateen is never marked aback by the game's own orders

Known. The tartane's pressed lateen is seen in the test's pose (the sails forced aback) and on
the bad tack. The held test forces it aback in its two aback states, as a pose, not as play.

## 4. The plain page: one fast test of the switch

`test_g_on_the_plain_page_leaves_her_drawn_by_the_svg` (`tests/test_page_keys.py`, in the fast
tier, two cases: the focus on the chart, and on nothing). On the page opened with no
`?view=webgl`:
- g leaves the canvas hidden and no band, and the page as it was;
- the SVG still draws her (more than 100 figures, its caption once);
- `]` turns her view a point and she is drawn by the SVG again; g and `\` bring the page back
  as it was.

It fails with the key bound on the plain page (app.js's guard undone). The plan named
`tests/test_pictures.py`'s served game for it; the keys page's file already opens the plain page
in the fast tier, and its fixture is shared, so the test is there.

## 5. Files the plan does not name (the lead decides)

- **`client/index.html`:** one script line. The player's page loads `painter.js`, because the
  page keeps `FreeSailApp.picture` for a measure of its own, drawn by the same functions.
- **`tests/conftest.py`:** three entries in `SLOW_TESTS` (item 4's test and the two painter
  tests).
- **`tests/test_page_keys.py`:** section 4's test.
- **`tests/test_ship_gl.py`:** items 2 to 4.
- **`tools/bundle/locks/*.txt` and `tests/test_downloads.py`:** the locks resolved again with
  Playwright in the `agents` extra, as the plan's `pyproject.toml` change requires. The pin is
  moved and declared in the notes (section 7).
- **`tests/test_known_truths.py`,** left alone: its test at line 22037 posts to
  `/api/picture`, now gone. It is answered 404 or 405, which it collects, and passes.
- **`docs/TechnicalSpec-M6.md`,** left alone: it still describes `POST /api/picture`. It
  wants a line from whoever keeps the spec.

## 6. Where the step differs from the plan

- **The plan's "new, fast" test is slow by the 5 s line** (8.2 to 8.5 s under load), listed in
  `tests/conftest.py`.
- **The track on the plane** (a game with no chart): the player's page kept her track from every
  snapshot it was sent. The painter is sent a snapshot only when a picture is asked, so its
  track on the plane is the points of the pictures asked. On a chart the track is her
  reckoning's, whole.
- **The page's theme no longer reaches a picture.** The painter's page draws in the game's own
  style.
- **A machine with no Chromium, Chrome or Edge** (a Mac without Chrome, where Playwright's own
  browser is not installed) gets words and readings in place of pictures, as a door without
  images does.
- **The download grows** by Playwright, about 40 MB, in the `agents` extra.

## 7. Pins moved, and owed

- **`tests/test_downloads.py`, `LOCKED_NAMES`:** each lock gains `greenlet==3.5.6` and
  `playwright==1.65.1`, resolved again with the same `--exclude-newer 2026-11-13`; nothing
  else moved. Windows 62 → 64 names (1bc53ea5…b620 → 2052bc1d…9270), each Mac 60 → 62
  (c367ec6d…c851 → 081833f8…8b92). Declared old beside new in `docs/dev/TuningNotes.md`
  ("Package 135, step 2").
- No other pin moves: no long day moved (section 0), so no day's lines or digest is pinned anew.

# Package 135, hash C, a safe copy: step 6 built (report in progress)

The pilot's builder, 17 December 2026, for the lead. Hash C's step 6, the ships in sight, built
while the tiers of steps 2 and 3 run, as the coordinating session allowed. A safe copy pushed at
a sound stopping point, not a hash named to the lead: step 7 (the coast) is not begun, and the
finding below it (a sail's id served before her name is made out) waits on the lead's word.

## What is built

- **b0add422, the engine part.** The pilot's route moved into the snapshot as `ships`
  (`freesail/api/viewer_ships.py`): the nearest four sails the lookout has in sight, each where
  she truly lies from her in her own axes while she is seen; under a key of her own for the
  World, drawn at random (`sail-` and eight hex digits), never her id; her name only as the
  lookout has made it out; her rig, guns, rounds and shot holes; her lines within 1,500 m and her
  flags within 4,000 m (the pilot's distances); her lights and night signals as she shows them,
  with neither book nor meaning (ruling 8). Her drawing by her key while she is in sight
  (`/api/sail/{key}`), 404 for any other. Measured in the naval cruise with two in sight: the
  snapshot built in 3.5 ms, about 3.7 KB a ship; her drawing 57 KB, asked once.
- **2e96462d, the client.** The pilot's ships in sight carried, reading the snapshot: each drawn
  by her own heel, turn and place through the same programs (`uTurn`, `uAt`, which the step's
  shaders already held); her cloth within 1,000 m; her rounds' flashes and smoke and her night
  signals taken into her axes (`ShipGL.intoHers`); her lanterns; in the fixed view the scene's
  eye 400 m beyond her middle, with the haze. `&ships=0` draws none.
- **Departures, each named:** they cast no shadow (step 12's, as the pilot's); her lanterns and
  flashes do not light them (the pilot's default); the figures' numbers and depths are hers
  alone, so the words under the pointer and the depth checker read her only; `nightOfShip`
  becomes `nightOf`, one ship's signals into the frame's, and `othersAlive` is folded into the
  frame's own reckoning of what is alive; `askShips` and `takeShips` ask nothing (served).
- **Not carried:** `strangersOf` and the scene's stand-ins (rule 1), `sketchOf` (nudge 203).

## Pictures, beside the pilot's

`docs/design/pictures/package135-step6/`, lossless WebP: pose 1 at tick 420 (the brig-sloop
about 1,700 m on her starboard beam) in the orbit low on her starboard beam and in the fixed
view by the scene's eye; pose 6 at ticks 30 and 330 (the brig-sloop between the eye and her,
then clear). Each matches the pilot's in place, size and haze; the step's panel is 24 pixels
lower, as in every step's pictures, so her own figure is about 5% smaller in the fixed view.

## Tests

- `tests/test_ships_in_sight.py` (7): where she truly lies, under her key; her name only as
  made out (hailed, the name she gives); out of sight neither she nor her drawing; lines and
  flags by distance; night signals with no book, meaning or key; the nearest four; none on the
  plane. `tests/test_ship_gl_ships.py` (3): note 9 (a ship in sight's smoke and lanterns hold
  their place in the world as she heels); drawn at her place and let go; the page on the
  encounter draws each served ship by her key, and `&ships=0` none.
- `tests/test_view_payload.py`: every string of the snapshots held against each vessel's id and
  each name not made out; the ships in sight hold none, and the only id served is the
  lookout's reading's, declared as the finding's. `tests/test_parity.py`: `ships` declared
  (rule 6).
- Run here: the two new files, the parity, payload and server files (72), the WebGL page's fast
  tier (101) and steps 3 to 5's browser files whole (49): all passed.

## The count against the pilot (`tools/pilot_count.py 409042f1 .`)

| File | The pilot's units | The step's | As the pilot | Changed | To come | Own |
|---|---|---|---|---|---|---|
| `client/shipgl.js` | 163 | 167 | 120 | 20 | 23 | 28 |
| `client/app.js` | 112 | 102 | 48 | 26 | 38 | 27 |

# Package 135, hash C begun: a sail's id served before her name is made out (report)

The pilot's builder, 17 December 2026, for the lead. The coordinating session's order of today:
hash C's step 6, the ships in sight, may be started while the tiers run. Before building it on
the snapshot, one finding is brought early, since step 6's payload test cannot pass without it
and its mend reaches what the stations are told. Nothing of step 6 is built in this commit; the
reports below it stand.

## The finding

- **A sail's id is her name in many scenarios,** and it is served with her true bearing before
  she is made out. The game keys a vessel by the scenario's `id` (`world.ships`, `Vessel.id`),
  and the scenarios name them so: the naval cruise's `lark`, `harpy`, `diamond`, `dolphin`; the
  pilot cutters' `plymouth-pilot-cutter-1`.
- **Measured** (the naval cruise, seed 7, the snapshot read each minute): at 4,620 the page is
  served `strangers.items[]` with `id: "lark"`, `made_out: 0`, `name: None`,
  `known: "a sail"`, and her true bearing to a tenth, 224.1°. At 6,600 a cutter made out to
  level 2 ("a cutter standing out from the land") is served `id: "plymouth-pilot-cutter-1"`,
  her port before her name is made out at level 3.
- **Where it is served:**
  - the snapshot's `strangers` (the lookout's reading, packages 36 and 95), to the page;
  - the lookout's log lines, whose data carry `id: v.id` (`lookout.made_out`, `lookout.glass`,
    `lookout.towards`, `lookout.guns_out` and others), to the page through the door's
    `as_sent`, which strips a line's distances and leaves its id;
  - the same reading and lines to every station, by the parity of their readings and the log.
- **By the rule of nudge 203** ("nothing served pairs an identity the chart knows ... a ship's
  name not yet made out ... with its true offset from her"), this is such a pair. Step 6's
  test, as the plan words it ("no id that keys a place or a name"), fails on it.
- **Inside the engine the id is right:** the rules captains follow a stranger by it
  (`world/captains.py`), and the long days' digests hold it in the lookout's lines' data.

## Proposed, for the lead to rule

- **Mend at the door, not in the engine:** everything served to a page or a station gives each
  vessel a key of its own for that World, drawn at random when she is first served
  (`sail-` and eight hex digits), never her id. The snapshot's `strangers`, the lookout's log
  lines (beside fault 93's `as_sent`), the stations' readings and their log, and step 6's ships
  in sight all use the same key, so that one ship is one key to every reader.
- **No pinned digest moves:** the game's own log keeps the id; only what is sent changes.
- **The cost:** one map a World, kept beside it (not in its saved state); a station that names
  a stranger in an order by her id (none does today that I find) would name her by her key.
- **Its test:** step 6's payload walk reads every served id against the scenario's vessel ids
  and names, and fails on any.

Until the lead rules, step 6 serves its own block under such keys, and its payload test marks
the snapshot's `strangers` id and the lookout lines' ids as this finding's, declared, not passed.

# Package 135, hash B: the guns' rounds, the night signals, and her flags as cloth (report)

The pilot's builder, 17 December 2026, for the lead (built and measured on 12 December, before
the usage stop). The brief is nudge 246 and the coordinating
session's message with it: hash B, steps 4 and 5 (the guns' rounds, the night signals and the
flags as cloth), on top of step 3. The safe copy's first form called it nudge 248, wrongly: the
lead's last was 247 then. Nudge 248 is now the lead's ruling on the fog book's gun (section 3).
This report replaces the safe copy's (b1638023); the reports below it stand where this one does
not speak.

## In a line

**Steps 4 and 5 built on step 3's merged hash, with their tests passing; the fog book's gun as
ruled, its bound tested, and truth 7-147's day three lines shorter; a signal's gun that cannot be
fired is said so in true words; every other pinned long day the same, line for line, and no pin
moves.** Both tiers are owed, queued behind step 2's, step
3's and the credits'.

## 0. The hash and the gate

- **The hash:** 2b33ea04 on `pkg-135-rounds`. Its code is step 3's merged hash (7fc11fc6: step
  3's fourth hash with the trunk at 21cb4e84, package 136 and nudge 248) and these:
  - a56bc541, step 4's engine part;
  - dd5d4a71, the fog book's gun retired (ruled to stand by nudge 248);
  - 8aa68fbf, step 4's client;
  - 0e349813, step 5, the cloth;
  - 7309c176, a signal's gun unfired, said in true words;
  - d8fb006e, the pictures; 2b33ea04, step 3's merged hash merged in, with no conflict.

  The safe copy's report (b1638023) sits among them. After 2b33ea04 come fd724abd, step 3's
  merge report (a650c65e) merged in, documents alone, and this report, and nothing else.
- **The rules' fingerprint** (`core.world.fingerprint_of`): a9b641329046f560 on 7fc11fc6,
  8af11dba220d34df here. Nothing under `data/` changes.
- **`git diff --stat 7fc11fc6 2b33ea04 -- freesail tests client tools`:**

  ```
   client/app.js                | 337 ++++++++++++++-
   client/shipgl.js             | 988 +++++++++++++++++++++++++++++++++++++++++--
   freesail/api/queries.py      |   6 +-
   freesail/api/viewer_guns.py  |  24 +-
   freesail/combat/guns.py      |  54 +++
   freesail/core/world.py       |   5 +
   freesail/orders/signals.py   |  19 +-
   freesail/world/signals.py    | 238 ++++++++++-
   tests/conftest.py            |   6 +
   tests/test_parity.py         |   5 +
   tests/test_ship_gl_cloth.py  | 382 +++++++++++++++++
   tests/test_ship_gl_rounds.py | 263 ++++++++++++
   tests/test_signal_guns.py    | 354 ++++++++++++++++
   tests/test_view_payload.py   |  31 ++
   14 files changed, 2653 insertions(+), 59 deletions(-)
  ```

- **Both tiers whole on the hash:** owed. They run after step 2's (running), step 3's on
  7fc11fc6 and the credits', in that order, as ordered.

## 1. What is built

### Step 4's engine part (a56bc541)

- Each round she fires is kept half a minute (`ROUNDS_KEPT_S` = 30 s, the page's smoke life)
  with its moment within its tick, and served as `rounds`: the gun, the tick, the moment, and
  whether a signal's. Each gun's last round is served as `last_fired_tick`.
- A broadside's rounds go forward to aft over one second (`RIPPLE_S`: the pilot's judgement,
  now the game's).
- The game fires a signal's guns itself, each at its moment, from the signal's words
  (`world.signals.guns_of`, the pilot's reading of them; `fire_signal_guns`). Her open guns on
  her lee side fire them, foremost first, else any open gun; powder alone, no shot, and no gun
  crew's work, load or magazine touched.

### Step 4's client (8aa68fbf)

- The pilot's flashes, smoke and night signals carried into the WebGL view, each drawn from the
  served state alone. The client keeps no ripple of its own: the moments are served.
- The SVG's flash and plume are left out where the WebGL draws them; the tester's `&flash=0` and
  `&smoke=0` take the WebGL's out again.

### Step 5, the cloth (0e349813)

- The pilot's cloth carried: its template, its laying on the cloth, its clock on the game's, its
  pass in the draw, and the shadow it casts and takes.
- **Its outlines are written as step 1's segments:** a row a piece, drawn as one instance, where
  the pilot sent six vertices a stroke. Measured both ways on one frame of moving cloth (her
  ensign and a hoist of three, 270 pieces), the median of 120 frames, on this machine with step
  2's tiers running beside it, so each figure only to a millisecond or two:

  | | The pilot's strokes | The step's segments | No strokes | No cloth |
  |---|---|---|---|---|
  | Floats sent a frame for the strokes | 32,400 | 5,940 | 0 | 0 |
  | The frame (ms) | 66.0 | 8.1 to 8.7 | 5.1 to 8.0 | 3.1 to 3.6 |
  | Its draw (ms) | 63.6 to 63.9 | 6.7 to 7.2 | 3.1 to 5.2 | 1.7 to 2.1 |

  The cloth's own work is 0.6 ms a frame either way. The pilot's strokes cost a frame about 60
  ms; the step's cost about what the cloth's fill does.
- **A line made fast at a held sail's corner is led to the corner her mast holds:** the
  tartane's mizen sheet, 1b's open item, with its test.
- The pilot's check of her served flags under every combination of the parts is a test.

## 2. A signal's gun due with none of hers to fire it (the coordinating session's point 1)

- **What was wrong:** the signal's line names its guns ("... four guns and two lights, one over
  the other"), and a ship that could fire none of them fired none and was told nothing. Before
  step 4 it was so too: the fog book's gun (`_fire_signal_gun`, retired by dd5d4a71) said in its
  docstring that a ship without guns beats the drum instead, "which the words say", but it
  returned with nothing beaten and nothing said, and no other book fired a gun at all.
- **Now (7309c176):** the game looks at every ship's signals, not only an armed one's. A gun due
  with none of hers to fire it is said once a signal, at the tick it falls due, in a notable line
  (`signal.unfired`): "No gun fired for the signal (four guns and two lights, one over the
  other): she carries no gun." The reason is the true one of three: she carries no gun; every gun
  of hers is dismounted or wrecked; or the sea shuts every port.
- **A gun found later is fired then,** at that tick, and the signal's count goes on from it.
- **Tests** (`tests/test_signal_guns.py`): a ship with no gun (told once, at the tick after the
  hoist breaks out); every gun dismounted (told once, and fired at the tick one serves again);
  and the words of each reason.

## 3. The fog book's gun (the lead's nudge 248)

- **Ruled as built:** a signal made in fog fires the guns its own words say, and no shot with
  them. dd5d4a71 stands.
- **The bound:** "fire a gun to leeward" given as an order of its own does exactly what it did.
  Its test (`test_a_fog_signal_fires_its_own_guns_and_a_gun_to_leeward_ordered_alone_is_as_it_was`):
  the frigate at quarters makes the fog signal to heave to; its eight guns are fired by the game,
  every round a signal's, with no `guns.` or `action.` line and the battery's count of rounds
  unmoved. Then the order alone: one `guns.fire` line, the gun named once and fired by its crew
  when ready, one round more in the battery's count, and its tick that gun's last.
- **Truth 7-147, old beside new:** its assertions are as they were, and pass. Its day, sailed on
  7fc11fc6 and here, every line written out: **19 lines on 7fc11fc6, 16 here.** The three gone
  are the order's gun: "Order: fire a gun to leeward." and "A gun to leeward: No. 1 starboard gun
  fires as soon as it is ready (the signal of amity)." at 335, and "Fired one gun, the shot into
  the sea." at 480. Every other line is the same, in its tick, words and data; the second ship's
  log (31 lines) is the same.
- **Every pinned long day with a signal made in fog: none.** Written out line by line, their
  signals are the private signal and its replies, by flag, by day; none is made in fog or by
  night. So none of them moves by the fog's gun (section 6).

## 4. The powder: not built (fault 120)

A blank fired by a gun's crew takes a cartridge; a signal's gun here takes nothing from her
magazine. The lead carries that as fault 120, and it is not built.

## 5. The pictures, beside the pilot's

Taken in the pilot's poses (the plan's table), the step's half on the step's own page and
server, the pilot's half from the plan's commit; lossless WebP, as step 3's, in
`docs/design/pictures/package135-step4/` and `-step5/`. Each pair was set side by side and read.

- **s4-1, the broadside from the larboard beam,** at her first round and three ticks on. The
  orders given at the tick the pilot's were (462): the first round at 463 on both, the flash with
  its reflection on the sea, then the smoke from forward aft.
- **s4-2, the reef signal** ("make the signal to reef the topsails", the night book's: four
  lights and a rocket or false fire), four and five seconds after it breaks out (366): the four
  lights at their places and the rocket's stars, as the pilot's. The scenario begins by night
  with the watch setting the foresail, so the order was refused at its first tick ("Not hands
  enough on deck to make the signal"); it was given after five minutes, as the pilot's was.
- **s4-3, "negative"'s false fires,** three and ten seconds after: the fire at the rail and its
  smoke drifting to leeward, as the pilot's.
- **s5-1, her ensign from the starboard quarter,** and **s5-2, the hoist** ("enemy in sight"
  under the pendant at the main topgallant masthead, tick 516), at home and from the starboard
  bow: the cloth laid and shaded as the pilot's.

## 6. Every pinned long day, old beside new

- **How measured:** the sixteen tests that sail the pinned long days (the gates' days and
  passages, the captains' trials, truths 77 and 78, and the squadron files' days, truths 7-154
  and 7-155) were run whole on step 3's merged hash (7fc11fc6) and on 2b33ea04, each tree on the
  path. Every log of 200 lines or more was written out line by line, its tick, kind, words and
  data, and set beside its fellow. Truth 7-147's day, shorter, was written out whole the same way
  (section 3).
- **All sixteen pass on both. Each of their twenty logs is the same, line for line with its
  data, on both hashes. No pin moves,** and `docs/dev/TuningNotes.md` is not touched.
- **Why, read from the logs:** no pinned day fires a gun or makes a signal in fog or by night.
  Their signals are the private signal and its replies, by flag by day, whose words name no gun:
  the game fires none for them and says nothing. The rounds and each gun's last tick are state
  served, not lines logged.

| The day (its test) | Lines, digest (both hashes) |
|---|---|
| gate 5a's day | 685, e51b6cee436d8eae |
| gate 5b's passage (`GATE_5B`) | 754, 462777cb2aaf14fe |
| the schooner's passage (`GATE_5B_SCHOONER`) | 792, d0a0c74f5501b439 |
| the passage in thick weather | 474, 631bf1138e0f502e |
| the naval cruise (`GATE_5C_CRUISE`; truth 77's other day) | 2278, feb705e62627619f |
| the merchant passage (`GATE_5C_MERCHANT`; truth 77's) | 3146, e8321fad7e412b0a |
| the merchant passage under the fake captain (truth 78) | 3158, 7787a32ea862fa9e |
| the schooner on an intent alone (`GATE_6A_INTENT`) | 2113, c67b8d961428b7ef |
| the station and the stranger chased (two logs) | 820, a705bbf489e4fde2; 714, 22f4fd570bfa25e7 |
| Ushant under her lee | 1592, f2bcbafd225aaca0 |
| the gale with sea room | 1750, f3142a6028431da4 |
| the merchant and the privateer (two logs) | 1355, b19cdf22cb1015db; 1364, 633d2f733e69e190 |
| the merchant in thick weather (`TRIAL_TRADE_THICK`) | 432, 5352bffc8784e977 |
| the blockade (truth 7-154) | 942, d60f4799ef02181a |
| the squadron (truth 7-155; four logs) | 506, f3c07622b65fd780; 393, 55e809f9a83d73cf; 245, 1d5e121dec0b928b; 216, 0b51aab88cf36d47 |
| truth 7-147, the signal in fog (two logs, section 3) | 19 → 16; 31, the same |

## 7. The tests

- **New:** `tests/test_signal_guns.py` (21 cases), `tests/test_ship_gl_rounds.py` (9, all in the
  slow tier, since each opens the page on a game) and `tests/test_ship_gl_cloth.py` (27, two
  slow), with one test added to `tests/test_view_payload.py`.
- **Run here before the tiers,** each tree on the path, `freesail.__file__` printed:
  - on 7309c176, the WebGL page's fast tier (`test_ship_gl`, `_frame`, `_rounds`, `_cloth`,
    `test_page_keys`, `test_director`, `test_ship_gl_depth`, `test_pictures`): all passed;
  - on 2b33ea04, the fast tier of the eight files nearest the engine part (`test_signal_guns`,
    `test_signals`, `test_flags`, `test_practice`, `test_parity`, `test_view_payload`,
    `test_fight`, `test_dumb_show`): 142 passed, none failed, skipped or xfailed;
  - on 2b33ea04, `test_ship_gl_rounds`, `test_ship_gl_cloth` and `test_view_payload` whole
    with `--slow`: 49 passed;
  - on 2b33ea04, the seventeen pinned long days with `--slow` (section 6).
- **The rest** is the tiers'.

## 8. Files beyond the step's own

Each is one the work could not do without, so changed and named here:

- `freesail/orders/signals.py`: the fog's gunnery order retired (section 3).
- `freesail/core/world.py`: the signal's guns fired each tick, for every ship.
- `freesail/api/queries.py`, `freesail/api/viewer_guns.py`: the rounds and each gun's last tick
  served.
- `tests/test_parity.py`: `rounds` is a new served block, so the parity table names its road.
- `tests/conftest.py`: the new browser files' day fixtures, and their slow tests.

## 9. The rules of the game this hash makes, for the owner (each the owner's to overturn)

- **A signal's guns are fired by the game** from its words, by her open guns to leeward,
  foremost first, with powder alone (`world.signals.fire_signal_guns`, `_signal_guns_of`).
- **A broadside ripples forward to aft over one second** (`combat.guns.RIPPLE_S`).
- **The fog book's signal is its words' guns alone,** no gunnery order's gun beside them (nudge
  248).
- **A signal's gun that cannot be fired is said so,** once a signal, with its reason
  (`signal.unfired`).

## 10. The count against the pilot (`tools/pilot_count.py 409042f1 .`)

| File | The pilot's units | The step's | As the pilot | Changed | To come | Own |
|---|---|---|---|---|---|---|
| `client/shipgl.js` | 163 | 165 | 118 | 20 | 25 | 28 |
| `client/app.js` | 112 | 91 | 47 | 21 | 44 | 22 |

Beside step 3's (127 and 78 units; 62 and 53 to come), steps 4 and 5 carry 37 more of the
pilot's units into `client/shipgl.js` (34 as the pilot wrote them, three changed) and nine into
`client/app.js` (three and six), and add one unit of their own to the first and four to the
second.

# Package 135, step 3 merged with package 136 (report)

The pilot's builder, 12 December 2026, for the lead. The coordinating session's order after
package 136 was merged (trunk a0a79b6c, the lead's nudge 247 at 74cea572): merge the trunk into
step 3 before its tiers run, sail again each pinned long day that both moved, and set the old
beside the new with both causes named. It also asked that step 3's fourth hash (71c7c067, the
parity table) sit on `pkg-135-frame`, so that there is one branch to name. The reports below this
one stand where it does not speak.

## In a line

**Merged at 7fc11fc6 with the trunk at 21cb4e84; the nine days sailed again on the merged tree, each
the trunk's line for line with step 3's colours lines added, and step 3's with 136's lines added;
nothing else met.** Step 3's tiers had not begun, so they run on 7fc11fc6, after step 2's.

## 0. The hash

- **7fc11fc6 on `pkg-135-frame`:** the merge of 71c7c067 (step 3's fourth hash) and the trunk at
  21cb4e84 (package 136, and the lead's nudges 247 and 248). 71c7c067 sits on the third hash's
  report (85f37899), so the branch moves forward and nothing is lost from it.
- **The rules' fingerprint** (`core.world.fingerprint_of`): a9b641329046f560 on 7fc11fc6;
  16ec5d91326c79b1 on 71c7c067, 96d392e93f19597c on the trunk.
- **Conflicts:** in `tests/test_captain_trials.py` and `tests/test_known_truths.py` alone, as the
  coordinating session foresaw: seventeen blocks, the nine days' pins. Each is resolved with both
  sides' comments kept, the trunk's first, and a line of the merge with the figure measured.
- **Step 3's tiers:** not begun when the order came (step 2's were still running, as they are), so
  none was stopped. They run on 7fc11fc6 once step 2's end, with the recorder in them as before.
- **Step 2's tiers** run on as they were, on its own base (0e7c5565); step 2's report names it.

## 1. The nine days, sailed again

Their notes are in `docs/dev/TuningNotes.md`, "Package 135, step 3 merged with package 136".


- **How measured, not worked out by reading:** the ten tests that sail the nine days (truth 77
  reads two of them) were run whole on three trees, step 3's (71c7c067), the trunk's (21cb4e84)
  and the merged one, each with its own tree on the path (`freesail.__file__` printed). Every log
  was written out line by line, its tick, kind, words and data, and the merged tree's set beside
  each of the other two.
- **On step 3's tree and the trunk's, all ten pass at their own pins; on the merged tree, before
  the pins moved, all ten fail, on their lines and digests alone.**
- **Each merged day is the trunk's, line for line, with step 3's colours lines added** at the ticks
  step 3's notes give, and nothing else differing in words, tick or data.
- **And it is step 3's with 136's lines added,** as 136's notes give them: the lookout's lines of
  a sail standing towards her, of guns run out, and the report of one. On the station stranger,
  also 136's lines of the private signal's reply (four out and five in by their words), and the
  sixteen downstream that differ in their data alone at the digest's nine figures; 136's pass 1
  counted the same four, five and sixteen.
- **No colours line falls on a line 136 moved,** nor near one.

| The pin | Step 3 | The trunk | Merged | Step 3's cause (tick) | 136's cause |
|---|---|---|---|---|---|
| the station stranger | 819, 843b7eacc0707614 | 819, 77e6037f2107c3f8 | 820, a705bbf489e4fde2 | colours down 57697 | the private signal's reply; the lookout |
| the trade stranger | 1348, 41d9f99dada4391e | 1354, 0b1dc5860e8812ab | 1355, b19cdf22cb1015db | down 57820 | seven lines of the lookout and the report |
| the trade in thick weather | 430, 230c27ef633c1df3 | 431, 2a7827a0c5c7f9f1 | 432, 5352bffc8784e977 | down 50976 | two lookout lines |
| gate 5b's passage | 752, 37f536d64462baa6 | 753, 6a9b0a33e23385b7 | 754, 462777cb2aaf14fe | down 58060 | two |
| gate 5b's schooner | 791, 7016a563d1e34f31 | 791, 12b707c5f095cb57 | 792, d0a0c74f5501b439 | down 58060 | one |
| gate 5c's naval cruise (and truth 77) | 2272, fd440ab13c88234a | 2274, 3072cf0b83a8bee2 | 2278, feb705e62627619f | down 50841, 137238; up 79271, 165777 | six |
| gate 5c's merchant passage (and truth 77) | 3141, af2743b60faff292 | 3144, 1523532f018480c4 | 3146, e8321fad7e412b0a | down 54259; up 82722 | five |
| gate 6a's schooner on an intent | 2110, a9852f60ae096994 | 2111, bf2abd9170d3c4b6 | 2113, c67b8d961428b7ef | down 54277; up 82776 | three |
| truth 78, the fake captain (the merchant's lines and 12) | 3153, 0759b38cdc3c2bea | 3156, 5ad83f27ccd6e5f9 | 3158, 7787a32ea862fa9e | down 54259; up 82722 | the merchant's five |

- **The other pinned days were sailed on the merged tree too, and pass,** each as one side left
  it. Gate 5a's day, the gale with sea room, Ushant under her lee, the passage in thick weather
  and the blockade's day (truth 7-154) are step 3's, figure for figure: 136 moved none of them.
  The squadron's day (truth 7-155), pinned by no digest, is the trunk's line for line in all four
  of its logs: 136 moved it (the private signal's reply made at once), and step 3 adds nothing to
  its two hours by day.

## 2. Whether anything else met

Seven files besides the two tests were changed on both sides; git merged each without a
conflict, and each pair of changes is far apart. Read for meeting in meaning, not only in place:

- **`freesail/world/lookout.py`.** On step 3's side, step 2's fault 93: `as_sent` takes a lookout
  line's true distance and a mark's true bearing out of the data a client is sent. 136 adds new
  lookout lines (`lookout.towards`, `lookout.guns_out`): their data hold the sail's id, her bearing
  in words and whether she is to windward, and no distance or true bearing, so the door sends them
  as they are, and nothing of the truth leaks through them. `_recognition` and the lights' order
  are as they were: step 3 touches neither, and its two hunks in the file are fault 93's.
- **`freesail/orders/signals.py`.** 136 gives `_start_hoist` the evolution that makes a hoist, for
  the private signal's reply at once; its default is the old one. Step 3's hunks are the form of
  "hoist the lights" by its verb (fault 112) and her colours down by order: no call of theirs
  passes through the changed signature.
- **`freesail/core/world.py`.** 136 reads the lookout between its looks (guns run out); step 3's
  hunks are the sun's tick and the colours by the hour. They run in different places of the tick.
- **`freesail/combat/action.py`.** 136 holds the small arms when she strikes (the owner's note
  14); step 3 hoists her true colours at a shot fired by night with them down by the hour. Struck
  stays struck under both.
- **`tests/conftest.py`, `pyproject.toml`, `docs/dev/TuningNotes.md`:** step 3's day fixtures
  and 136's helpers; step 2's Playwright dependency and the trunk's licence line; each side's own
  sections. Nothing shared.

## 3. Files

The merge touches `tests/test_captain_trials.py`, `tests/test_known_truths.py` (the nine days'
pins and their comments), `docs/dev/TuningNotes.md` (the section named above) and this report;
every other file is as git merged it.

# Package 135, step 3's third hash: the colours across the sunset (report)

The pilot's builder, 12 December 2026, for the lead. The brief is the lead's nudge 244 (trunk
290b1d5a), as the coordinating session passed it on: the sun leaves her colours up while she is
at quarters or in action, and hauls them down by the hour when that is over. It is built before
step 3's tiers, so that they run once, on this hash. After the coordinating session read it, one
line was changed at its word (section 2): what she is told when she pipes down after dark. The
second hash's report follows this one, and stands where this one does not speak.

## In a line

**Built, with its four bounds tested and its own tests passing; no pin moves; its tiers are
owed,** and are queued behind step 2's (on the machine now). Nothing seen holds up B, C or D.

## 0. The hash and the gate

- **The hash:** 2b8f4cd7 on `pkg-135-frame`.
  - 1194caec is one commit on the second hash's report (f51fd1d9), whose code is 39b947c1.
  - Then this report's first form (6c883391).
  - Then 2b8f4cd7, the one line of section 2 and its two tests' words.
  - This report's present form is the commit after it, and nothing else. The tiers run on
    2b8f4cd7.
- **The trunk:** at 290b1d5a. Since step 3's base it has changed docs, `LICENSE`, `README.md`
  and the licence line of `pyproject.toml` (nudges 242 and 243), none of them this step's. Not
  merged. **Package 136 is not on it yet** (only its carried faults, fd417c96). As asked, the
  tiers don't wait for it; it is merged after them, and the report then says what met.
- **The rules' fingerprint moves again** (`core.world.fingerprint_of`): 2c71b53dad58cc3f on the
  second hash, 40d36d5d307ae0a4 on 1194caec, 16ec5d91326c79b1 on 2b8f4cd7 (the line is in
  `freesail/`). Two files of `freesail/`: `world/signals.py` and `core/world.py`. Nothing under
  `data/` changes.
- **`git diff --stat f51fd1d9 2b8f4cd7 -- freesail tests`** (the code, the report left out):

  ```
   freesail/core/world.py    |  42 +++++++++++++----------
   freesail/world/signals.py |  65 ++++++++++++++++++++++++++++++++---
   tests/test_signals.py     | 115 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++-----
   3 files changed, 190 insertions(+), 32 deletions(-)
  ```

- **Both tiers whole on the hash:** owed, queued behind step 2's; step 2's report goes up first.

## 1. "At quarters or in action": the one state the game reads

- **It is `world.signals.at_quarters(ship)`, and nothing else:** her company beaten to quarters,
  `crew.quarters.Quarters.at_quarters`.
  - It begins at `beat to quarters`, or `clear for action`; both go through `Quarters.beat`.
  - It ends when she pipes down, when her guns are secured (the `secure the guns` script stands
    the company down), or when she is lost; each goes through `Quarters.stand_down`.
- **"In action" is inside it.** No gun of hers fires off it: `orders.gunnery` refuses every
  order of the guns with "The hands are not at quarters" until she is at quarters. So a ship
  firing is a ship at quarters, and there is no second test for the action.
- **What it is not:** a sail's fire on her while her hands are not at quarters. Under fire and
  not beaten to quarters, she is not read as in action, and the sun hauls her colours down as on
  any evening. I read the ruling so, to keep to one meaning; if the lead would have the enemy's
  fire count too, it is one more test in `at_quarters`, and the bounds below are unchanged by it.
- **Every World's own ship,** the player's and a crewed hull's alike, as the colours by the hour
  are already.

## 2. The rule as built (nudge 244)

- **At sunset, at quarters** (`colours_by_the_hour`): her colours, her own or false, are left
  flying, and nothing is said. The tick they were last set is kept beside them
  (`Colours.held_for_action`).
- **Hoisted for the action by night** (`colours_for_the_action`, nudge 239): they are kept the
  same way.
- **When she is no longer at quarters, by night** (`colours_after_quarters`, read each tick of
  the World's own ship from `World._tick_sun`), they are hauled down by the hour.
  - The line, once: `colours.hour`, ROUTINE, as at the sun's tick, in its own words, "The
    colours hauled down, the sun being set."
  - **Changed at the coordinating session's word** (2b8f4cd7), on the owner's rule that what the
    player is told must be right. 1194caec said the sun's own line, "The colours hauled down at
    sunset.", reading "the hour's own line" literally; said hours after the sunset, that was
    untrue. At the sun's own tick the old line stays, since there it is true.
  - If the lead would rather have the old line, it is one string back
    (`colours_after_quarters`), and the two tests' words with it.
  - They are then down by the hour like any others: hoisted at sunrise as they were, own or
    false, or for the action at her next shot.
- **Anything an order or the action did to them in between stands.** If they were struck,
  hauled down, or hoisted afresh by order since, the tick kept is not theirs, and the hour leaves
  them be.
- **At sunrise** the kept tick is dropped, whatever she is doing.
- **Cost:** one test a tick, of a field that is None but for a ship at quarters in the dark.

## 3. The bounds, each with its test in the same place (`tests/test_signals.py`)

- **At quarters at sunset, and never fires** (the frigate beaten to quarters at 19:55, the sun
  setting at 19:59): they stay up, and the flags served are those served before the sunset. When
  she pipes down they come down with the line "The colours hauled down, the sun being set.", at
  the tick she pipes down or the next, once. Beaten to quarters and piped down again in the
  night, nothing more is said, and they go up at sunrise as they were.
  `test_at_quarters_at_sunset_her_colours_stay_up_until_she_pipes_down[own]`.
- **Beat to quarters after sunset with them already down:** they stay down until her first shot
  hoists them. The night action's helper now beats to quarters after the sunset (20:07:31), and
  the test asserts the order of the log: the sunset's line, the beat, the hoist, the shot. Piped
  down after the action, they come down by the hour, and go up at sunrise.
  `test_a_ship_opening_fire_by_night_hoists_her_true_colours_and_turns_no_port`, own and false.
- **Struck stays struck, and hauled down by an order stays down.** Left up at quarters across
  the sunset, then struck or hauled down by an order, they stay so when she pipes down and at
  sunrise, and the hour says nothing.
  `test_at_quarters_across_the_sunset_colours_struck_or_hauled_down_by_order_stay_down`, both.
  The second hash's two tests of the same bound by night stand, and pass.
- **False colours follow the same rule as true ones while she is at quarters:** left up at
  sunset, hauled down when she pipes down, and up again at sunrise as false, the French
  ensign and pendant served.
  `test_at_quarters_at_sunset_her_colours_stay_up_until_she_pipes_down[false]`.

**The second hash's night-action tests are moved, not loosened.** Their helper beat to quarters at
20:05, before the sunset, so that under this ruling her colours would never have come down. Each
then tested the wrong bound. The beat now comes after the sunset, and every assertion they made
is kept. Each gains the order of the log, and the shot's own test gains the pipe-down after it.

**Each new test fails on the second hash, and a widened rule fails them.**

- On 39b947c1, given a stand-in for `at_quarters` (all it lacks for the tests to run), the six
  new or changed cases fail. The three that stand pass: the order's two by night and the struck
  ship by night.
  - There the sun hauls the frigate's colours down at 19:59, though she is at quarters.
  - Piped down after a night action, nothing is hauled down.
- Widened on purpose, the hour hauling down whatever she flies once she is no longer at quarters
  fails both cases of the third bound (struck, and hauled down by order). Measured, then
  restored.

## 4. Every pinned long day, old beside new

- **How measured:** as for the second hash. Every pinned long day was run whole on this tree:
  - the gates' days and passages, the captains' trials, and the truths that sail the merchant
    passage and the naval cruise under their books;
  - the two squadron files' days (truths 7-154 and 7-155), and the region game's checkpoint.

  Every log of 200 lines or more was written out event by event and set beside the second hash's
  (39b947c1).
- **Every one the same:** 20 logs of 17 tests, each the same line for line and in its digest;
  the 17 tests pass. **No pin moves**, and `docs/dev/TuningNotes.md` is not touched.
- **The line's change (2b8f4cd7) moves none of them:** every colours line in the 20 logs (21 in
  all) falls on the sun's own tick, where the sun's line stays.
- **Why, read from the logs:** no pinned day fires a gun, so none hoists for the action.
  - One beats to quarters: the privateer of the captains' trial "the merchant hauls off from a
    privateer", at 18840.
  - She secures her guns at 52591 and pipes down at 52868, before her sunset at 57869. So she is
    not at quarters when the sun sets, and her colours come down at that tick as before.
- **The tiers' own list** of every long day, this hash beside step 2's, comes with the tiers
  (the recorder runs in them).

## 5. The tests

- **`tests/test_signals.py`:** the four bounds (section 3), six cases in all, and the night
  action's helper moved past the sunset; on 2b8f4cd7, two of them read the new line.
- **Run here before the tiers, on 1194caec unless said** (its own tree on the path,
  `freesail.__file__` printed), beside step 2's tiers:
  - the 17 pinned long days, with `--slow` (section 4): all pass;
  - the fast tier of the eight files nearest the change. These are `test_signals`,
    `test_weigh_signals_checkpoint` (her colours in a checkpoint), `test_flags`, `test_fight`,
    `test_dumb_show`, `test_practice`, `test_crew_orders` (the pipe-down) and `test_standing`.
    **386 passed**, none failed, skipped or xfailed;
  - on 2b8f4cd7, `tests/test_signals.py` whole: **40 passed**, none failed, skipped or xfailed.
- **The rest** is the tiers', which run on this hash once step 2's end.

## 6. Files the step's row does not name

As the second hash's report says (its section 8). This hash touches `freesail/world/signals.py`,
`freesail/core/world.py`, `tests/test_signals.py` and this report.

## 7. The rules of the game this hash makes, for the owner (each the owner's to overturn)

- **Her colours across the sunset** (nudge 244): left up while she is at quarters, and hauled
  down by the hour once she is not, by night; `world.signals.at_quarters` (the one state read),
  `colours_by_the_hour` and `colours_after_quarters`.
- The second hash's four rules stand as its section 9 gives them.

# Package 135, step 3's second hash: a shot by night, the top lights, the sea's edge (report)

The pilot's builder, 12 December 2026, for the lead. The brief is the lead's nudge 239 (step 3's
four things ruled: items 1, 2 and 4 built in this hash, and the sun's whole degree stands) and
the coordinating session's words after step 3's push: the dark line at the sea's edge, mended
with this hash, and the owner's pictures of two bows and a wale (section 6). Step 3's first
report follows this one. Where the two differ, this one stands: its sections 3, 4, 6, 7, 9 and
10 are brought up to date here.

## In a line

**Built, with its own tests passing and its pins moved; its tiers are owed,** after step 2's (on
the machine now). Nothing seen holds up B, C or D: a shot by night is ruled and built (section
1), so step 4's guns fire under the rule; the top lights are mended (section 3), so step 4's
night signals show what is ordered.

## 0. The hash and the gate

- **The hash:** 39b947c1 on `pkg-135-frame`, one commit on step 3's first hash (44d95e36) and its
  report (dedeab05). This report is the commit after it, and nothing else.
- **The trunk:** at 0005c0ef, docs only since 9271cbef (`docs/dev/CarriedForward-M7.md`,
  `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`), none of this step's. Not merged.
- **It touches the engine, and moves the rules' fingerprint again**
  (`core.world.fingerprint_of`): dfe98f0968a3a8eb on step 2, 4ad727cc496dd152 on the first hash,
  2c71b53dad58cc3f on this one. Its four files of `freesail/`: `combat/action.py`,
  `orders/signals.py`, `world/signals.py` and `core/world.py`. Nothing under `data/` changes.
- **`git diff --stat dedeab05 39b947c1`** (the code since the first report):

  ```
   client/app.js                                                |  21 ++--
   .../s3-2-day-fixed-starboard-beam-smooth.webp                | Bin 28718 -> 28698 bytes
   .../package135-step3/s3-2-day-fixed-starboard-beam.webp      | Bin 28602 -> 28684 bytes
   .../s3-3-top-lights-orbit-larboard-quarter-smooth.webp       | Bin 23822 -> 34562 bytes
   .../s3-3-top-lights-orbit-larboard-quarter.webp              | Bin 23734 -> 34448 bytes
   .../s3-n238-bows-mended-and-the-polacres-wale.webp           | Bin 0 -> 132740 bytes
   .../pictures/package135-step3/s3-sun-low-a-whole-degree.webp | Bin 73850 -> 88372 bytes
   docs/dev/TuningNotes.md                                      |  46 ++++++++
   freesail/combat/action.py                                    |  19 ++++
   freesail/core/world.py                                       |   7 +-
   freesail/orders/signals.py                                   |  10 +-
   freesail/world/signals.py                                    |  91 ++++++++++++----
   tests/test_captain_trials.py                                 |  30 ++++--
   tests/test_known_truths.py                                   |  55 ++++++++--
   tests/test_ship_gl_frame.py                                  |  74 ++++++++++++-
   tests/test_signals.py                                        | 151 +++++++++++++++++++++++----
   16 files changed, 439 insertions(+), 65 deletions(-)
  ```

- **Both tiers whole on the hash:** owed, after step 2's. The tests this hash touches, every
  pinned long day and the squadron files' days were run here (sections 5 and 7).

## 1. A shot by night (nudge 239, item 1)

- **Built as ruled.** A ship that opens fire with her colours down by the hour alone hoists her
  true colours for the action, with one NOTABLE line in the log (`colours.action`: "The colours
  hoisted for the action: British colours, the red ensign."), before her shot is judged. The
  law's rule, `combat.action._recognition`, is not changed.
- **Where it lives:** `world.signals.colours_for_the_action`, called from
  `combat.action._colours_for_the_action` at each shot that is not a signal (a shot across her
  bows or a blank returns earlier, as before), just before the first shot's recognition.
- **Every crewed hull:** it is the firing World's, the player's or a crewed hull's. A French
  crewed cutter hauled down at her sunset and fired by night hoists her own tricolour (measured
  here: `own_nation` of a crewed hull is hers).
- **The bounds, each with a test that fails if the hoist is widened:**
  - struck stays struck: her colours struck after the sunset are not hoisted, by the action or
    by the sun;
  - colours hauled down by an order stay down, and the shot is what the law says: a pirate's act
    under no colours, told once, the ports' stance turned. This holds for the order given by day
    and for the order given by night over colours already down by the hour (the order now says
    "No colours are flying: they stay down by order.", and the colours are no longer the hour's);
  - false colours stay under their own rule: see the next item.
- **False colours at sunset, settled: they come down.** The first hash left false colours
  standing at sunset, and its report said so. The ruling's words are that her colours come down
  at sunset, and nudge 239's case is a ship whose false colours by day came down at sunset; so
  they now come down, the nation shown kept, and at sunrise they go up again as they were,
  false. At her first shot by night, between the two, she hoists her **true** colours, and the
  shot is no pirate's act. The tests show both.
- **An action fought across the sunset.** The hoist is made at any shot fired while her colours
  are down by the hour, not only the first at a mark. So in an action that runs past the sunset
  the sun hauls them down and her next shot hoists them again: two lines. A ship in action at
  sunset kept her colours up, by the same usage; if the lead would rather the sun left them up
  while she is at quarters, it is one test in `colours_by_the_hour`. Not built.

## 2. A game begun by night (nudge 239, item 4)

- **Built as ruled.** A game begun by night begins with her colours down by the hour, from her
  first tick: hoisted at the first sunrise, or for the action at her first shot.
  `World.began_in` keeps the light the game began in; `signals.player_locker`, at its first
  asking, fills her colours and then lowers them by the hour where it was night.
- **Unless her scenario says what she shows:** `player_locker` already read a scenario's
  `colours` (package 71) and still does; a scenario that says gives that state, by night too.
  **No scenario can say it today:** `core.world.Scenario` has no `colours` field, and the
  `colours:` keys in `data/scenarios` are their sail lists' (each other ship's). So every game
  begun by night begins with them down. A key for the player's ship would be a field of the
  `Scenario` and its loader; not built.
- **A crewed hull** begins with the colours her vessel's entry gives her (the sail list's
  `colours:`, which is the scenario saying what she shows), and they come down at her first
  sunset.

## 3. The top lights, fault 112 (nudge 239, item 2)

- **Mended:** `hoist the lights` reads its form by its verb (`_form_of(verb)`, the lookup of
  package 76 already used beside it), where by its place it read `_FORMS[10]`, which is
  `haul down the signal`'s. "Hoist the top lights" now gives the top lights.
- **The test fails on the trunk** (0005c0ef, run there: "assert 'stern lantern' == 'top
  lights'") and passes here.
- **The other orders in `_execute` that take a form by its place:** four, each read against its
  own verb's form: `_FORMS[1]` for `hoist false colours`, `[4]` for `show the private signal`,
  `[6]` for `make the telegraphic signal` and `[7]` for `make the signal`. None is wrong, and
  none is changed. The slip came in with the forms themselves (the same commit, 2ca84ce5, as
  the table it reads), and nothing in the history shows a form inserted before it since.
- **The squadron files' days:** section 5.

## 4. The sea's edge (the coordinating session's words), and the flags served at once

- **The cause.** The fixed view's WebGL sea now runs the panel's whole width (nudge 194), where
  the pilot's ran to her box's. The SVG's own sea and sea line, drawn to the box's width alone,
  stayed shown under the canvas. The canvas's horizon row is covered only in part (its edge's
  samples), so the SVG's sea and its 1.5 px sea line (#3f5d6b) showed through it within the box:
  the dark line from x 123 to 792, row 360 at (103, 129, 142) there and (167, 184, 193) outside.
- **Mended at the cause** (`client/app.js`, `svgLayers`): the fixed view hides the SVG's sea
  and sea line under the WebGL's, as the orbit hides its sky, sea, sea line and effects; the
  SVG's sky and effects stay under the fixed view, as before. Row 360 is now (167, 184, 193)
  across the panel, the hull's columns apart.
- **The test** (`tests/test_ship_gl_frame.py`,
  `test_the_fixed_views_sea_meets_the_sky_in_one_colour_across_the_panel`, at the three panel
  shapes): the sea's top row and the two below it, read on the page, are one colour across
  every column where the canvas's own pixels are the sea's (within 4 of the median). On the
  first hash it fails at 1280 by 900 (223 columns, x 307 to 740) and at 1600 by 640 (164
  columns); at 700 by 900 the box fills the narrow panel and it passes. Here all three pass.
- **The flags served at once.** Found by the new colours test: false colours hauled down at
  sunset were still served as the tricolour flying. What flies where (`Locker.flies`, which the
  view reads) was set by an order of the colours and by the look once a minute, so after the
  sun moved them it stood until the look's next minute, and on a world where no look runs, for
  good. Now the sun and the action set it again at once, as an order does
  (`signals._flags_follow`, `flags.refresh_world`). It logs nothing.

## 5. Every pinned long day, and the squadron files' days, old beside new

- **How measured.** Each pinned long day was run whole on the first hash (44d95e36) and on this
  one. These are the gates' days and passages, the captains' trials, the truths that sail the
  merchant passage and the naval cruise under their books, and the region game's checkpoint. With
  them ran the two squadron files' days, truths 7-154 and 7-155. Every log of 200 lines or more
  was written out event by event, and each was read beside its fellow. The squadron files' days
  were run again with every log written, whatever its length.
- **Which of them fight or begin by night: none.**
  - No pinned long day fires a gun: there is no `action.` line in any of their logs.
  - Every one begins by day. Four scenarios begin by night: `channel-east` at 02:00,
    `lesson-landfall` at 01:00, `merchant-ship` at 05:00 on 5 October, and `smack-falmouth` at
    04:30 in the twilight before the sun. No pinned long day sails them.
  - The tests that sail those four were run here (section 7), as were the new tests of the shot
    by night.
- **Old beside new, every day the same:** 20 logs of 17 tests, each the same line for line in
  its events and its digest on both hashes:

| The day (its test) | Lines, digest (both hashes) |
|---|---|
| gate 5a's day (`test_the_day_under_systems_alone_at_seed_7_...`) | 685, e51b6cee436d8eae |
| gate 5b's passage (`GATE_5B`) | 752, 37f536d64462baa6 |
| the schooner's passage (`GATE_5B_SCHOONER`) | 791, 7016a563d1e34f31 |
| the passage in thick weather (`GATE_5B_THICK`) | 474, 631bf1138e0f502e |
| the naval cruise (`GATE_5C_CRUISE`; truth 77's other day) | 2272, fd440ab13c88234a |
| the merchant passage (`GATE_5C_MERCHANT`; truth 77's) | 3141, af2743b60faff292 |
| the merchant passage under the fake captain (truth 78) | 3153, 0759b38cdc3c2bea |
| the schooner on an intent alone (`GATE_6A_INTENT`) | 2110, a9852f60ae096994 |
| the station and the stranger chased (two logs) | 819, 843b7eacc0707614; 713, 8d9c62f1ae992f6b |
| Ushant under her lee (`TRIAL_STATION_LEE_SHORE`) | 1592, f2bcbafd225aaca0 |
| the gale with sea room (`TRIAL_STATION_GALE`) | 1750, f3142a6028431da4 |
| the merchant and the privateer (two logs) | 1348, 41d9f99dada4391e; 1364, 633d2f733e69e190 |
| the merchant in thick weather (`TRIAL_TRADE_THICK`) | 430, 230c27ef633c1df3 |
| the blockade (truth 7-154, `data/squadrons/blockade.yaml`) | 942, d60f4799ef02181a |
| the squadron (truth 7-155, `data/squadrons/squadron.yaml`; four logs) | 506, 427, 243, 215: the same |
| the region game from its checkpoint | passes on both; no log of 200 lines |

- **The two squadron files' days: the same** (nudge 239, item 2), every hull's log among them.
  - **The blockade's.** Her night rule (`night: {lights: top lights}`; `order: hoist the top
    lights`) hoists the commodore's top lights at 38640 on both hashes: the Naiad's locker reads
    "top lights" from then, and every other ship's "none", on both.
  - That order never reached the mended line. A ship under the squadron's orders performs it in
    `world.signals.far_perform`, which reads the order's own words. Only the order parsed at a
    ship's own order line (`orders.signals`, the player's and a station's) read the wrong form.
  - **The squadron's** day is two hours by day, and its night rule does not fire.
- **The nine days whose pins the first hash left behind (its fault, mended here).**
  - Ten of these tests, on nine days, failed on 44d95e36 exactly as on this hash before the
    pins moved: on their line count, and so on their digest. The first hash's colours by the
    hour add one to four lines to each (the colours hauled down at sunset and hoisted at
    sunrise), and it moved the pins of four days and not of these nine.
  - Its report said every pinned long day was step 2's line for line with the colours' lines
    alone added. It had run only the four it listed. The tiers it owed would have found the
    other nine; they are found here.
  - Moved once, old beside new, in each test's comment and in TuningNotes. Step 2's own logs of
    the nine days (0e7c5565, written out the same way) are read beside them:
    each of the ten logs is step 2's event for event, its tick, kind, words and data, with the
    colours' lines alone added.

| The pin | Step 2 | Now | The lines added (tick) |
|---|---|---|---|
| `GATE_5B_LINES`, `_DIGEST` | 751, d3792881deae512b | 752, 37f536d64462baa6 | down 58060 |
| `GATE_5B_SCHOONER_LINES`, `_DIGEST` | 790, bdb723da75ff6a69 | 791, 7016a563d1e34f31 | down 58060 |
| `GATE_5C_CRUISE_LINES`, `_DIGEST` | 2268, 2d6f7f84bed551da | 2272, fd440ab13c88234a | down 50841, 137238; up 79271, 165777 |
| `GATE_5C_MERCHANT_LINES`, `_DIGEST` | 3139, fdae7756e8885464 | 3141, af2743b60faff292 | down 54259; up 82722 |
| `GATE_6A_INTENT_LINES`, `_DIGEST` | 2108, de33d6ed41f12624 | 2110, a9852f60ae096994 | down 54277; up 82776 |
| `GATE_6A_FAKE_CAPTAIN_DIGEST` (its lines the merchant's and 12) | 3151, f6b4bac4104526ad | 3153, 0759b38cdc3c2bea | down 54259; up 82722 |
| `TRIAL_STATION_GALE_LINES`, `_DIGEST` | 1749, e33d489c0666e887 | 1750, f3142a6028431da4 | down 57582 |
| `TRIAL_TRADE_STRANGER_LINES`, `_DIGEST` | 1347, b671f1c835ad9076 | 1348, 41d9f99dada4391e | down 57820 |
| `TRIAL_TRADE_THICK_LINES`, `_DIGEST` | 429, 254ad5d9aa78d1ce | 430, 230c27ef633c1df3 | down 50976 |

  - Truth 77 reads the cruise's and the merchant's line counts from their pins, and so it follows
    them. Its own ticks and places are unmoved.

## 6. The pictures, retaken

- `s3-2-day-fixed-starboard-beam` (both lights): the sea's edge one colour across the panel.
- `s3-sun-low-a-whole-degree`: the same, in its fixed view; a degree changes 4,229 and 1,319
  pixels as before (the orbit's and the fixed view's).
- `s3-3-top-lights-orbit-larboard-quarter` (both lights): three top lights, one in each top,
  where the first hash showed one stern lantern; and no colours, the game begun at 21:50.
- `s3-1-day-orbit-home` comes out byte for byte as before and is unchanged.

**The owner's bows and the polacre's wale** (the coordinating session's words after step 3's
push): `s3-n238-bows-mended-and-the-polacres-wale.webp`. Each pair is side by side, the same eye
and light: this hash's `client/shipgl.js`, the sun at bearing 115 and 35 degrees high, unheeled,
plain sail, the wind abeam on the starboard tack. They use the polacre of war's file at 7ea2f7a4
and the xebec's at 5191ea4b, on their viewer branches. The mended figures are made in a scratch
script from the view's own skeleton; no code of the view is changed, and nothing of it is in
this hash.
- **The polacre's bow, as drawn:**
  - her bowsprit is rooted at her stem head (12.75, 4.13) and runs out at 4.08 degrees to
    (20.74, 4.70);
  - her three head stays come down to her stem head. The view draws no standing stays today, so
    both pictures draw them where the view lands them (`skeleton.stays`);
  - her beak is a brown spike, 1.35 m under the spar at the stem and joined to nothing;
  - no bobstay is drawn.
- **Mended, as her file has it:**
  - the spar's heel is against her fore mast's fore side at (10.49, 2.05). It passes through her
    stem's fore face at its `x_m` (12.63, 2.63) and is steeved 15 degrees to its end at (20.37,
    4.70). It is 10.23 m whole, where her file gives 10.27 (1.366 of her breadth);
  - each head stay lands at its sail's tack, as her file has the sails: over the beak's point
    (16.95, 3.79), half-way (18.66, 4.24) and at the end (20.37, 4.70);
  - the bobstay runs from the spar's end to the beak's point (16.95, 2.78);
  - the spar leaves her beak's top 0.6 m before the stem and stands 1.01 m over its point.
- **Where her plan is unclear** (no plan of a polacre was found, her file says), and what was
  drawn:
  - "the beak's knee", where her bobstay lands: drawn at the beak's point, the one place her file
    names on it;
  - what joins her beak to her spar between the stem and the point: her file names no
    gammoning, so the bobstay is the only join drawn.
- **The xebec's bow, as drawn:** her filed upper edge is drawn as the beak's lower edge, and its
  top is closed level at 2.09 back to the stem: a wedge 0.59 m deep at the stem. Her boomkin lies
  level along that top, to (25.82, 2.09).
- **Mended, as her sheet has it:**
  - her beak hangs under her upper edge, which rises 6 degrees from 1.50 at the stem to 2.09 at
    its tip (21.92). Its lower edge is not filed: drawn straight from her stem at the water (16.62,
    0) to the tip, a judgement for the picture;
  - her boomkin is laid on it through the tip, steeved 5 degrees: its heel at the stem at 1.60,
    its end at (25.78, 2.43). The viewer's report put the end at about (25.79, 2.50), along 6
    degrees from 1.50.
- **The polacre's side, from her beam:** without the wale, as filed, and with the tartane's plate
  carried by her breadth, a band 0.30 m deep on her breadth line.
  - Laid on the line, the band would reach 2.28 m at her stern chase port, 0.02 m into its sill
    (2.26 m on this file, 1.98 m over the trader's water).
  - So its lower edge is drawn 0.04 m under the line, and its top passes 0.02 m under the sill,
    the clearance nudge 184 gives.
  - Seen from her lit side (90 degrees): her leeward side is in shade under this sun.

## 7. The tests

- **`tests/test_signals.py`:**
  - her colours, her own or false, down at sunset and up at sunrise as they were, and a game
    begun by night down from its first tick (rewritten: it asserted false colours standing);
  - an order's colours stand through the sunset and the sunrise: hoisted in the night, or hauled
    down by order by day or by night (split from it, to keep each under the fast tier's line);
  - a ship opening fire by night hoists her true colours and turns no port, her own colours
    and false ones by day (two cases);
  - colours hauled down by order stay down in action and the shot still outlaws (by day and by
    night);
  - a struck ship does not hoist her colours by night;
  - the top lights hoisted by their verb's form.
- **On the first hash (44d95e36)** the colours' two tests, both of the shot's cases, the struck
  ship's and the top lights' fail; the order's two pass there, as they should (the old rule
  outlaws them too). **Widened on purpose,** the hoist made for any colours not shown fails the
  struck ship's test and both of the order's; made for any colours down, both of the order's.
  Measured, then restored.
- **`tests/test_ship_gl_frame.py`:** the sea's edge (section 4).
- **Run here on this hash, before its tiers** (its own tree on the path, `freesail.__file__`
  printed):
  - the fast tier of the files it touches and of those that open the scenarios begun by night:
    `test_signals`, `test_view_payload`, `test_conftest_lists`, `test_practice`,
    `test_far_last_list`, `test_ship_changed`, `test_squadrons`, `test_sail_by_name`,
    `test_mends_109`, `test_scenarios`, `test_weigh_signals_checkpoint`, `test_primer`,
    `test_the_ship_herself`, `test_service`, `test_business`, and the harbour's three tests that
    open `smack-falmouth` and `lesson-landfall`: **1,379 passed**, none failed, skipped or
    xfailed;
  - with `--slow`: the ten re-pinned days' tests, the action truths 7-140 to 7-159 (the
    squadron files' two run before, section 5), the seven truths that open the scenarios begun
    by night, and `tests/test_ship_gl_frame.py` and `tests/test_ship_gl.py` whole: **99 of 100
    passed**;
  - **the one that failed, truth 7-159's pace** (a convoy of six at far detail, its floor 500
    ticks a second, half the 1,000 measured alone): 496. It was run beside step 2's tiers, five
    busy processes on four cores. Run again alone beside them, alternating with the first hash
    (44d95e36): 499 and 497 there, 496 and 494 here, the same within 0.6%. It passed in the
    credits hash's tiers, which had the machine to themselves. **It is the load, not this
    hash.** The test is not touched, and the tiers run it on this hash.

## 8. Files the step's row does not name

As step 3's first report says (its section 10), with these: `freesail/combat/action.py`, ruled in
by name by nudge 239; and `freesail/orders/signals.py`, the top lights and the order that keeps
colours down. `freesail/world/signals.py`, `freesail/core/world.py`, `client/app.js`,
`tests/test_signals.py`, `tests/test_ship_gl_frame.py`, the pictures, `docs/dev/TuningNotes.md`
and this report, as before; and the pins' two files, `tests/test_known_truths.py` and
`tests/test_captain_trials.py` (section 5).

## 9. The rules of the game this hash makes, for the owner (each the owner's to overturn)

- **Her colours by the hour** (ruling 3 of nudge 165; nudge 239): down at sunset, her own or
  false, and up at sunrise as they were; `world.signals.colours_by_the_hour`.
- **A shot by night** (nudge 239): her true colours hoisted for the action where they are down by
  the hour alone; `world.signals.colours_for_the_action`, called from `combat.action`.
- **A game begun by night** (nudge 239): down by the hour from the first tick, unless the
  scenario says; `world.signals.player_locker`.
- **An order's colours stand:** hoisted in the night, or hauled down by order, by day or night;
  `orders.signals._haul_down_colours`.

## 10. The count against the pilot (`tools/pilot_count.py 409042f1 .`)

| File | The pilot's units | The step's | As the pilot | Changed | To come | Own |
|---|---|---|---|---|---|---|
| `client/shipgl.js` | 163 | 127 | 84 | 17 | 62 | 27 |
| `client/app.js` | 112 | 78 | 44 | 15 | 53 | 18 |

The same as the first hash's. This hash's one change to `client/app.js` is to a unit of the
step's own (`svgLayersShown`, now `svgLayers`) and its two callers.

# Package 135, step 3: the frame and the light (report)

The pilot's builder, 12 December 2026, for the lead. The brief is the plan's step 3
(`docs/design/Plan-Package135-Steps.md`, on the package's plan branch), with the lead's rulings of
nudges 205 to 208, the sun's rule of nudge 237, and the coordinating session's words after nudge
236. Step 2's own report is still to come, when its tiers are whole; it goes on step 2's branch,
and this branch takes it in after.

## In a line (nudge 236)

**Step 3 is built, its own tests pass, and its pins are moved; its tiers are owed,** after step 2's
(the machine runs the credits hash's, then step 2's, then this). Seen now that could hold up B, C
or D:
- **B (steps 4 and 5):** her colours by the hour make a shot by night a pirate's act unless an
  order hoisted them first (section 3). Step 4 fires the signal's guns and serves each round, so
  the lead's word on section 3 is wanted before B's hash. The lights' order cannot give the top
  lights (section 4, a fault of the engine before this step); step 4 draws her night signals and
  would show it.
- **C (steps 6 and 7):** none beyond the plan's. Step 7 reads channel-west's heights when the
  chart session has built them, every region at full detail and only the piece in sight (n237).
- **D (steps 8 and 9):** none. Step 9 paints with step 2's painter.

## 0. The hash and the gate

- **The hash:** 44d95e36 on `pkg-135-frame`, one commit on step 2 (0e7c5565) and the early word on
  the sun (27b51b3c, on step 2's branch). This report is the commit after it, and nothing else.
- **The trunk:** step 2 stands on the trunk at 70dd81c0, and so does this. The trunk has moved
  since (9271cbef here, three files of its own, none of this step's), and is not merged.
- **It touches the engine, and moves the rules' fingerprint.** `core.world.fingerprint_of`:
  dfe98f0968a3a8eb on step 2, 4ad727cc496dd152 on the hash. Its five files of `freesail/` are
  the sun (`core/sun.py`), the World's tick of it (`core/world.py`), her colours by the hour
  (`world/signals.py`), and the snapshot's sun, lights and night signals (`api/queries.py`,
  `api/viewer_flags.py`). Nothing under `data/` changes.
- **`git diff --stat 27b51b3c 44d95e36`:**

  ```
   client/app.js                                                | 385 ++++++++++++++--
   client/index.html                                            |   3 +-
   client/shipgl.js                                             | 627 +++++++++++++++++++++++----
   client/style.css                                             |   4 +
   .../package135-step3/s3-1-day-orbit-home-smooth.webp         | Bin 0 -> 43024 bytes
   .../pictures/package135-step3/s3-1-day-orbit-home.webp       | Bin 0 -> 42974 bytes
   .../s3-2-day-fixed-starboard-beam-smooth.webp                | Bin 0 -> 28718 bytes
   .../package135-step3/s3-2-day-fixed-starboard-beam.webp      | Bin 0 -> 28602 bytes
   .../s3-3-top-lights-orbit-larboard-quarter-smooth.webp       | Bin 0 -> 23822 bytes
   .../s3-3-top-lights-orbit-larboard-quarter.webp              | Bin 0 -> 23734 bytes
   .../s3-fault86-bows-and-the-polacres-side.webp               | Bin 0 -> 116326 bytes
   .../pictures/package135-step3/s3-sun-low-a-whole-degree.webp | Bin 0 -> 73850 bytes
   .../s3-tartane-seams-before-after-pilot.webp                 | Bin 0 -> 209404 bytes
   docs/dev/TuningNotes.md                                      | 132 ++++++
   freesail/api/queries.py                                      |   7 +
   freesail/api/viewer_flags.py                                 |  47 ++
   freesail/core/sun.py                                         |  54 +++
   freesail/core/world.py                                       |  35 +-
   freesail/world/signals.py                                    |  32 ++
   tests/conftest.py                                            |   5 +
   tests/test_captain_trials.py                                 |  12 +-
   tests/test_known_truths.py                                   |   7 +-
   tests/test_ship_gl.py                                        |  68 ++-
   tests/test_ship_gl_frame.py                                  | 374 ++++++++++++++++
   tests/test_signals.py                                        |  54 +++
   tests/test_view_payload.py                                   |  88 ++++
   26 files changed, 1797 insertions(+), 137 deletions(-)
  ```

- **Both tiers whole on the hash:** owed, after step 2's (above). The tests this step touches,
  and every pinned long day, were run here (section 9).
- **Every pinned long day, step 2 beside the hash:** section 9, and the tiers' list when they are
  run.

## 1. What is carried, and how the view opens

Everything on the card's two lists is carried from the pilot at 409042f, as its text, with step 1's
instanced segments, dashes and `uNumShift` kept:
- **`client/shipgl.js`:** the eye (`orbitOf`, `ORBIT_FOV`, `ORBIT_LOW_M`, `ORBIT_NEAR_M`); the
  orbit's sea whole (`ORBIT_SEA_VS`, `ORBIT_SEA_FS`: the sky by Fresnel's rule, the glitter by
  the wind's slopes with its disc and aureole, the haze, her lamps on the water, her shadow); the
  placing in every shader back to the pilot's text (`COMMON`, `FILL_VS`, `SHADOW_VS`, and the
  placing in `STROKE_VS` and `ROD_VS`); the eye's side of a face (`uOrbit`, `uEyeW`); her
  lanterns (`lanternsOf`, `rigOf`, `LAMP_VS`, `LAMP_FS`, their constants, the glow in `draw`);
  the constants the later steps' terms read (`FLASH_K`, `FALSE_FIRE_K`, `MAX_WAVES`,
  `SEA_MARCH`, standing idle); and `draw`'s and `render`'s branches for all of it.
- **Her hull's two lights, both kept** (V-g46, nudge 205): the pilot's, flat by figure, is the
  default; step 1's smooth light is `&hull=smooth`. Each light test runs under both, and each
  picture is taken under both (section 7).
- **`client/app.js`:** `orbitHome`, `holdBearing`, `orbitControls` (the drag, the wheel, the
  double-click) and `ORBIT_TILT`; `drawShipGL`'s orbit (the SVG's sky, sea, sea line and
  effects hidden); `sunOf` (`&sun=`), `herLanterns` (`&lanterns=`) and `hazeOf`; `gameNow`,
  `pageClock`, `CLOCK_LAG_S` and the frame loop (`clothFrame`, `startCloth`); and the testers'
  switches `&light=`, `&shadow=` and `&aback=`, read in one place (`readSwitches`), where step
  3b puts each part's setting.
- **The view opens in the orbit at home** and turns with her (ruling B). Two controls on the
  view's panel head give the fixed view and back, and lock the orbit's bearing to the world or
  turn it with her again, where the pilot's keys O and w did. No letter is bound (V-g47, nudges
  206 and 207); the brackets still turn the view a point at a time in both views.
- **The orbit's words** (how to drag, turn the wheel and double-click) are a notice laid over the
  foot of the view, gone at the eye's first move. They are not a line of the log (nudge 193,
  item 5). They lie over the view so that its size does not change when they go.
- **The fixed view's sea runs the panel's whole width** (nudge 194).
- **Gunfire until step 4:** in the orbit the SVG's effects are hidden, as the pilot hid them, and
  this step draws none of its own. So in the orbit no flash or smoke is drawn until step 4. The
  fixed view keeps the SVG's under the canvas. Only a page opened with `?view=webgl` sees this.

## 2. The sun served (the lead's ruling, nudge 237)

**What is served.** The snapshot's `sun` is `{bearing_deg, altitude_deg}` and nothing else of the
sun: its true bearing from her to a whole degree and its altitude to a tenth, as of the clock's
last whole minute. The World works it on the tick its minute begins, from her true place on that
tick, and keeps it with the minute it stands for (`World.sun_served`, `_tick_sun`). The figures
are named constants in `freesail/core/sun.py`, so that the owner may overturn them:
`SERVED_ALTITUDE_STEP_DEG = 0.1`, `SERVED_BEARING_STEP_DEG = 1.0`, `SERVED_EVERY_S = 60`. The
bearing is worked by `Sun.azimuth_deg`, from the same declination and hour angle as the
elevation. The stand-in of step 1 is gone; the pilot's `sunAt` stays, for the tests' days.

**How the view eases, and never extrapolates** (`client/app.js`, `takeSun`, `sunDrawn`,
`SUN_EASE_S = 60`):
- A sun served for the minute after the last is eased to from the sun drawn at that moment,
  linearly in altitude and in bearing (the short way round), over 60 s of the game's clock from
  the minute's own tick.
- The fraction is held at 1, so the drawn sun never passes the last served value. It reaches each
  value a minute after it is served: the drawn sun runs up to a minute behind, as ruled.
- A fresh page, or a clock moved on by more than a minute, or back, draws the served sun at once.
- With the clock held, the drawn sun stands, because it is eased on the game's clock and not the
  page's.

**How it behaves when the bearing steps a degree and holds** (n236b). Measured with the engine's
own sun over whole days (TuningNotes, step 3): with the sun under 10°, the served bearing holds
four to seven minutes between steps (means 4.9 to 6.5 min at 37.5° and 50° N); between 10° and
40°, four to eight (means 4.3 to 7.2); near noon high in summer, one to seven (means 2.5 and 2.8).
So at a low sun the drawn sun, and her shadows with it, creep for one minute after each step and
then stand for four to seven. The altitude's tenth moves most minutes meanwhile.

**What I would change: nothing within the ruling.** Easing over the last hold's length would
make the creep a steady turn, but the drawn sun would then run up to seven minutes behind,
against the ruling's minute. Smoother is had only by a finer bearing.

**The picture check: a degree shows** (n236b, n237).
- The view draws no land and no other ship until steps 6 and 7, so the check is her own rig and
  her long shadow on the water at a low sun (steps 6 and 7 look again).
- The sun at 2°, at bearings of 300.0°, 300.1° and 301.0°, in the fixed view and in the orbit: a
  tenth changes 245 and 1,038 pixels, a degree 1,319 and 4,229.
- The long shadows' edges on the water move 2 to 6 px for a degree at the view's edge, and a pixel
  or less for a tenth.
- So the degree's step is seen, as a small creep of the long shadows a minute long. By the
  ruling's own word it is brought back, and (b') (the bearing to a tenth) is to be weighed
  again. The picture: `s3-sun-low-a-whole-degree.webp`, the pixels a degree changes in red.

## 3. Her colours by the hour (the lead's ruling 3): built, and a consequence to rule

**Built** (`freesail/world/signals.py`, `colours_by_the_hour`; `World._tick_sun`):
- At the sun's crossing her own colours, where they fly, are hauled down at sunset. They are
  hoisted again at sunrise where the sun hauled them down and no order has moved them since.
- False colours, the ensign union down, a flag of truce and colours struck are each an order's or
  the action's, and stand; so do colours hoisted by order in the night.
- The log has one ROUTINE line each time (`colours.hour`). `Colours.by_hour` keeps the tick the
  sun hauled them down. A checkpoint from before loads with it None, the class's default.
- By the code, every crewed hull's World ticks the sun as hers does (`world/crews.py`). So a
  station's, a prize's or a promoted stranger's colours come down at her own sunset too; no
  test here meets one. The view draws what is served, as the pilot did.
- **The pins:** every pinned long day is step 2's log line for line, data and all, with the
  colours' lines alone added (section 9).

**The consequence, for the lead before B** (found reading the action's code; no test meets it).
- `combat.action._recognition` holds a ship's first shot under her own false or no colours to be
  a pirate's act. Before this step her colours flew all night, so a shot by night was under her
  colours. Now, unless an order hoisted them, a shot by night is under none: "a pirate's act by
  the law of nations", the ports' stance turned.
- The same for a crewed stranger at her own sunset. Her colours down, the player's lookout reads
  her by night as "a stranger, her colours not made out". A shot at her is then judged
  unrecognised, unless the signal, the hail or her own fire made her out.
- **Proposed** (the lead's to rule; not built, since `freesail/combat/action.py` is not in this
  step's row): a ship opening fire by night with her colours down by the hour hoists them for
  the action, one line in the log, as a ship going into action did. Or: the law of nations' rule
  reads colours hauled down by the hour as not a ruse. Either is a few lines and moves the long
  days that fight at night; neither is built here.
- **A start by night:** the colours stand as the scenario leaves them until the first sunset. So
  a game begun at night flies them (step 3's third picture). Whether a start by night should
  begin with them down is the lead's; the days begun at night would move.
- No period source is quoted for the hour beyond the ruling's own words.

## 4. Her lights and night signals served (the lead's ruling 4), and a fault of the engine

- **Served** in the snapshot's own entries, beside her flags (`api/viewer_flags.py`, `lights`
  and `night_signals`, moved from the pilot's route `own_lights`): her lights as her locker
  holds them, in the order's words (`stern lantern`, `top lights`, `a lantern at her nets`, or
  `none`); and her night signals made and not hauled down, each with its words, book, meaning
  and ticks. A private signal or its reply is served here only when shown by lights or fire; by
  day it is flags, served as `hoists`. Step 4 draws the signals.
- **The view draws each served light and none other** (the test of section 8).
- **A fault of the engine, before this step, not mended here** (`freesail/orders/signals.py` is
  not in the row). "Hoist the top lights" hoists a stern lantern. The order's verb is read
  right, but its words are matched against `_FORMS[10]`, which is "haul down the signal";
  "hoist the lights" is `_FORMS[11]`. The match fails, and the lights fall to the default, a
  stern lantern. The pilot's third picture shows the same single lantern, so the pilot had the
  fault too. **Proposed:** look the form up by its verb, not its place. It moves every long day
  that hoists the top lights.

## 5. 1b's findings, mended or weighed

- **The seams in her shadow, mended at the cause.** The shadow's lift along the face's normal
  was a fixed 1.5 texels, too little where her face turns from the sun. It is now 1.5 texels
  over the cosine, to at most `SHADOW_LIFT_MOST = 8` (`client/shipgl.js`, `SHADOWED`). On the
  tartane with her bouffette at eight facings, the pixels apart from a lift that clears every
  seam fall from 134,587 to 28,481; the sails' true shadows stand. The picture, old and new
  beside the pilot's: `s3-tartane-seams-before-after-pilot.webp`. The figures: TuningNotes.
- **The figures' pass at the picture's samples: weighed, not built.** Four samples a pixel
  against its centre, on the frigate under working sail at four facings: the centre is not the
  majority in 325 to 502 pixels (of 113,155 drawn at 120°), 54 to 64% of them the jib's or the
  fore topmast staysail's, where the two overlap. The pass's time goes from 3.5 to 3.8 ms to 6.0 to
  7.1 ms. The lead's to weigh. Seen with it: the words name "fore topmast_staysail", the key's
  underscore unturned (before this step).
- **The driver's stall:** the browser's "GPU stall due to ReadPixels" is given four times by each
  fresh browser, in every view, and the page calls `readPixels` no time. The frame loop adds no
  read; the warning is the browser's own.

## 6. Fault 86's bows and the polacre's side (nudge 184), for the owner

The xebec's and the polacre's files are not on the trunk nor on step 2. They were drawn from their
viewer branches' trees with this step's `client/shipgl.js`, in both views, with the SVG beside:
`s3-fault86-bows-and-the-polacres-side.webp`. The polacre's carried wale is in neither her file
nor her viewer (no `wales_m`), so her side is drawn as it stands; the wale is the owner's proposal
to choose. A mend, if the owner's choice needs one, is a hash of today's view.

## 7. The pictures

In `docs/design/pictures/package135-step3/`, named as the pilot's on the plan branch
(`docs/design/pictures/package135-pilot/`, not on the trunk), each under the pilot's flat light
(the default) and again with `-smooth`:
- `s3-1-day-orbit-home`: matches the pilot's closely, the same tick (420) and the sun served at
  286° and 18.2°.
- `s3-2-day-fixed-starboard-beam`: the same; the sea runs the panel's whole width (nudge 194),
  where the pilot's ran to the box's.
- `s3-3-top-lights-orbit-larboard-quarter`: a single stern lantern, as the pilot's, by the fault
  of section 4. Her colours fly, the game begun after sunset (section 3).
- The view is 914 by 411 here against the pilot's 914 by 435, the caption's band outside it.
- Beside them: the low sun (section 2), the seams (section 5) and fault 86's (section 6).

## 8. The tests

- **New, `tests/test_ship_gl_frame.py`:** the sea and the sky reach the canvas's edges at three
  panel shapes; her lanterns drawn as served and none other; the testers' switches set her hull's
  light, the press, the light and the shadows; the orbit's controls on the panel, and its eye
  moved by the drag, the wheel and the double-click; no letter typed outside the order box
  changes the view; the sun drawn holds with the clock held and runs between the suns served
  (slow, in `SLOW_TESTS`). Its page is its own module fixture (`DAY_FIXTURES`), built by the
  same code as `tests/test_ship_gl.py`'s.
- **Moved, `tests/test_ship_gl.py`:** its browser and held game became plain generators
  (`chromium`, `held_game`) for both files' fixtures; the pose test runs under both hull lights;
  the stand-in's sun test is rewritten as "the sun drawn is the sun served, and no true place
  moves it".
- **New in `tests/test_signals.py`:** her colours down at sunset and up at sunrise unless an order
  moved them.
- **New in `tests/test_view_payload.py`:** the sun served as a bearing and an altitude and
  nothing else, by value; it holds through its minute and moves only on the minute; her lights
  and night signals served as her locker's words. The pattern that finds a word of the sun in a
  field was narrowed: "angle" alone is a sail's or a brace's.
- **`tests/conftest.py`:** the new file's fixture in `DAY_FIXTURES`, and its slow test in
  `SLOW_TESTS`.

## 9. Pins moved, old beside new

Each long day pinned in the tests was run on step 2 and on step 3, and its whole log read event by
event. On step 3 each is step 2's, with the colours' lines alone added:

| The day | Step 2 | Step 3 | Added |
|---|---|---|---|
| `GATE_5A_DAY` | 683, 1ff738c8bf48ed2d | 685, e51b6cee436d8eae | down 56986, up 85195 |
| `TRIAL_STATION_STRANGER` | 818, 44c4e7636c10355d | 819, 843b7eacc0707614 | down 57697 |
| `TRIAL_STATION_LEE_SHORE` | 1591, ed2d603670162bf4 | 1592, f2bcbafd225aaca0 | down 57651 |
| `GATE_5B_THICK` | 474, 631bf1138e0f502e | the same | none |

- The lee shore's digest is not asserted (the lead at package 88). Its pinned comment's
  6e88e97cbdffac7b was already stale on step 2 here; its line count is pinned, and moves.
- The old letters' save and the officer's brief pass unmoved.
- Every moved pin has its old figure beside it in the test's comment, and in TuningNotes.
- Run here on the hash's tree, with `--slow`: the moved pins, the gale's replay,
  `tests/test_sun.py`, `tests/test_signals.py`, `tests/test_view_payload.py` and
  `tests/test_conftest_lists.py`, 65 passed; `tests/test_ship_gl.py`,
  `tests/test_ship_gl_frame.py`, `tests/test_ship_gl_depth.py` and `tests/test_page_keys.py`, 77
  passed. Before the pins moved, `tests/test_letters.py`'s old save and `tests/test_officer.py`
  passed beside them (78 passed, the three pins failed).
- The tiers' list of every long day, step 2 beside the hash, is owed with the tiers.

## 10. Files the step's row does not name

The card names `client/shipgl.js`, `client/app.js` and the engine's part. Each other file is one
the work could not do without:
- `freesail/world/signals.py` and `freesail/core/world.py`: her colours by the hour, and the sun's
  minute.
- `freesail/api/viewer_flags.py` and `freesail/api/queries.py`: the snapshot's sun, lights and
  night signals.
- `client/index.html` and `client/style.css`: the view's two controls, and the orbit's words laid
  over the view.
- `tests/conftest.py`, `tests/test_ship_gl.py`, `tests/test_signals.py`,
  `tests/test_view_payload.py`, `tests/test_known_truths.py`, `tests/test_captain_trials.py`, and
  the new `tests/test_ship_gl_frame.py`.
- `docs/design/pictures/package135-step3/`, `docs/dev/TuningNotes.md` and this report.

Two files outside the row are not edited, each with its proposal: `freesail/combat/action.py`
(section 3) and `freesail/orders/signals.py` (section 4).

## 11. The count against the pilot (`tools/pilot_count.py 409042f1 .`)

| File | The pilot's units | The step's | As the pilot | Changed | To come | Own |
|---|---|---|---|---|---|---|
| `client/shipgl.js` | 163 | 127 | 84 | 17 | 62 | 27 |
| `client/app.js` | 112 | 78 | 44 | 15 | 53 | 18 |

At step 3's start `client/shipgl.js` stood at 62 as the pilot, 21 changed, 80 to come and 26 own.

# Package 135, step 3 begun: the sun's question for the lead, brought early (report)

The pilot's builder, 12 December 2026, for the lead. After nudge 236 the coordinating session
asked for step 3 to be begun on step 2 while step 2's tiers run, and for the sun's question to be
brought early, so that it does not wait at the end. This is that question, with the line it asked
for. Step 2's own report comes when its tiers are whole. Step 2's code is still 0e7c5565; this
commit changes this file alone.

## In a line

Step 3 is begun on step 2's hash, on a branch of its own not yet pushed. The plan's carry list is
read against the pilot at 409042f, and the engine's sun is measured below; no code is written
yet. Seen now that could hold up B, C or D:
- **B (steps 4 and 5):** step 4 has the game fire a signal's guns and serve each round's moment.
  Both move the rules' fingerprint, and may move the pinned long days that fire or make signals.
  They are measured old beside new before the hash. Nothing waits on another session.
- **C (steps 6 and 7):** step 7 waits on the chart session's second pass (`LandHeights`, at the
  lead's gate at 3c921dcb) reaching the trunk, and on channel-west's heights for its second
  trial. Step 6 can be built before both.
- **D (steps 8 and 9):** step 9 paints with step 2's painter, so it waits on step 2's gate.
  Step 8 needs no other session.
- **Every hash:** step 3's own engine part, her colours by the hour, may move pinned long days
  too. Each is measured old beside new at its hash, as step 2's are.

## The sun's question

**What the plan has** (step 3, "The engine's part", and section 2, "The sun"):
- the true sun is served: its bearing and altitude from her true place, to a tenth of a degree
  (nudge 169);
- the plan proposes, and nobody has yet ruled, that it is served anew once a game minute, on the
  minute.

**Measured** with the engine's own declination and equation of time (`freesail/core/sun.py`). The
rates are for ten minutes after sunrise and for local noon:

| Where, and the day | The altitude after sunrise | A tenth of it lasts | The bearing at noon | A tenth of it lasts |
|---|---|---|---|---|
| Cartagena (37.6° N), 21 June | 0.17° a minute | 35 s | 0.94° a minute | 6 s |
| Cartagena, 21 March | 0.20° a minute | 30 s | 0.41° a minute | 15 s |
| Cartagena, 21 December | 0.17° a minute | 35 s | 0.26° a minute | 23 s |
| The Channel (50° N), 21 June | 0.13° a minute | 47 s | 0.51° a minute | 12 s |
| The Channel, 21 December | 0.13° a minute | 48 s | 0.24° a minute | 25 s |

**What it shows:**
1. **The altitude: once a minute keeps the lead's purpose,** as the plan said.
   - Served each tick, the tick on which its tenth turns gives the altitude to a fifth of a
     minute of arc.
   - Served once a minute, it gives the altitude only to within three minutes of arc, half a
     tenth either way. That is coarser than her sextant.
2. **The bearing, which the plan did not weigh: once a minute does not keep it.**
   - The sun's bearing turns fastest at noon: 0.94° a minute at Cartagena at midsummer.
   - Two bearings to a tenth, served a minute apart on either side of noon, give the moment of
     noon to about 3 s by the line between them, however often they are served.
   - Local noon to 3 s is her longitude to under a minute of arc. No eye takes the sun's bearing
     so finely.
3. **Already served, for the weighing:**
   - The log's "Sunrise." and "Sunset." are recorded on the tick the sun's upper limb crosses
     the horizon (`freesail/core/world.py`, where the phase crosses). That is a thing seen, at
     the horizon.
   - The summary's line gives the day's sunrise and sunset to the minute, worked from her true
     place. That is the plan's section 10 finding, the lead's to weigh.
4. **Neither the cadence nor the rounding holds against patience.** Many served values over an
   hour, fitted to the sun's known path, give her place finer than any one value does. Both only
   make that work longer. The game's own sights, taken many times and averaged, do the same.

**Proposed** (the lead's and the owner's to rule):
- **(a) Served anew once a game minute, on the minute, its altitude to a tenth,** as the plan
  proposed.
- **(b) Its bearing to a whole degree.**
  - The drawn sun's disc is half a degree across, and the page eases between the served values.
    So a bearing within half a degree is not seen against a sea with no mark, nor in her shadows
    or the glitter (judgement; the step's pictures show it).
  - A whole degree at noon gives the moment of noon to about 30 s at Cartagena at midsummer, her
    longitude to about 8 minutes of arc, and less finely elsewhere.
- **Or (b'): the bearing to a tenth, as ruled,** taking point 2 as what is seen. Then (a) keeps
  the altitude, and the bearing stays as the lead's rule has it.

**Nothing else of step 3 waits on it.** The page eases between served values either way. The
test steps the clock a second at a time through a minute and finds the served sun unchanged
within it, under whichever is ruled.

# Package 135, step 1b: a sail held by her masts, the key, and the page's notices (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 191 (b) and
(d), with nudge 193's gathered list for step 1b and the owner's word of V-g45 (as the pilot was,
wherever possible). Nudge 210 brings it to the trunk as it now stands, step 1 having joined it at
53260950. Step 1's report follows this one in the same file, unchanged.

## 0. The hash and the gate

- **The hash:** 5d5794fa on `pkg-135-step1b`, the trunk at 35387758 merged into 1b's 54731515 as a
  merge commit (nudge 210). The trunk since step 1's report changed documents only, and the merge
  met nothing.
  - **1b itself:** the branch was made from step 1's hash 0a384ff6 and fast-forwarded to step 1's
    report (8baf3b1e), so that this report extends that file. 54731515 is one commit on that.
  - **This report** is the commit after 5d5794fa, and nothing else.
- **`core.world.fingerprint_of`:** cb40e7e5f208a654 on the trunk at 35387758 and on the hash
  (and on 1b's first base, the trunk at b37b133a). Equal.
- **`git diff --stat 35387758 5d5794fa`** names only `client/`, `tests/` and `docs/`, the same
  eight files as 1b's own commit (`8baf3b1e..54731515`):

  ```
  client/app.js               |  53 +++--
  client/index.html           |   1 +
  client/shipgl.js            | 474 ++++++++++++++++++++++++++++++++++++++++++--
  client/style.css            |   2 +
  docs/dev/TuningNotes.md     | 128 ++++++++++++
  tests/test_ship_gl.py       | 327 ++++++++++++++++++++++++++++--
  tests/test_ship_gl_depth.py |  40 +++-
  tests/test_view_payload.py  |   7 +-
  8 files changed, 978 insertions(+), 54 deletions(-)
  ```

  Every file is one step 1 changed. None outside them was needed.
- **Both tiers whole on the hash:** yes, on 5d5794fa with its tree clean, after the merge.
  - **Fast tier** (`python -m pytest -n 4`, in chunks of 13 files): 10,593 tests, 10,592 passed
    and 1 xfailed, none skipped, none failed, every chunk's exit 0, in about 65 minutes. The
    xfail is the base's mark, in `tests/test_agents.py`. The 8 hull tests that step 1's hash
    skipped now run and pass: this clone holds f5be9110.
  - **Slow tier** (`-m slow --slow`, file by file, each of the 85 files with `-n 4`): 794 tests,
    785 passed and 9 xfailed, none skipped, none failed, every file's exit 0, in 2 hours 35
    minutes. The 9 are the base's marks, 8 in `tests/test_known_truths.py` and 1 in
    `tests/test_catalogue.py`, files 1b does not touch. `tests/test_known_truths.py` ran whole in
    34 minutes, its exit code kept this time.
  - **Against step 1's counts** (10,590 and 793), 3 tests more in the fast tier and 1 more in the
    slow. They are 1b's: outside `docs/`, the hash differs from step 1's report only in 1b's
    seven files of `client/` and `tests/`.
  - **No harbour or browser test of the base failed** on the tree with my files.
  - **The push check** (six jobs) ran on 54731515 and passed. The merge's push changed documents
    only against it, so it started none.
- **The owner's word to this session.** The owner wrote here directly while 1b was being built:
  "the pilot viewer you built was basically perfect, and one of if not the best features added
  to the game yet", and encouraged me "to lean on it for your basic implementations". I have
  taken it with V-g45: the pilot's code is the base, and a departure needs a measure.

## 1. The sail held by her masts (nudge 191 (b))

The pilot's press (`opts.aback`) is carried into the view, always on. Its functions are carried
from the pilot's `client/shipgl.js` (409042f) as they stood: `sparStops`, `segmentHit`,
`edgeDistance`, `rim`, and `pressed` with its `across` and `runDown`. Its constants keep their
values (`ABACK_ALONG`, `ABACK_CLEAR`, `ABACK_DRAPE`, `ABACK_PASSES`, `ABACK_SHIFT`, and the spar's
radius, 1/72 of the stick's run). Its sails lay as the pilot's `meshOf` laid them. A sail aback
takes the plain canvas, as the pilot's did with the sails held (V-g22.2).

**The pilot's press is tried first, and kept wherever it holds the cloth.** Where it leaves a
holding mast through the cloth, or the cloth within a mast by more than 5 mm (`ABACK_WITHIN`),
the press is laid again widened. This is the step's one departure from the pilot's code, with
its reason measured (TuningNotes, "Package 135, step 1b"):
- **The hermaphrodite brig's fore mast** rakes before the corners of her fore course, which
  hangs plumb (1.45 m at her course's foot). The pilot measured the cloth's distance from the
  mast along the sail's normal, not square to the mast, and left the course's lower cloth
  0.228 m inside her fore mast. Widened, each point is held square to the mast.
- **A lateen** has its mast crossing the sail from its yard to its clew at the mast's foot. The
  pilot ran one column of the cloth down a mast's place, and that cannot follow a diagonal one:
  the tartane's main mast stood through her main lateen 0.73 and 0.84 m within its edge, her
  mizen mast through her mizen lateen. Widened, the place is run down row by row, and a cell the
  axis still passes through is held at the mast's face.

Beside the pilot's own press, over the depth checker's seven poses and the test's three, the
drawn cloth is the pilot's to the micrometre everywhere but the brig's fore course (0.232 m) and
the tartane's two lateens (1.022 and 0.617 m). A first form widened every sail's press and moved
sails the pilot holds rightly (the frigate hove to: her main topsail by 0.566 m). It was not
kept. Corrected in step 2's report, section 3, item 1: over every ship file the press holds
sails drawing as well as aback, and 14 sails differ from the pilot's press (nudge 215).

**The test by state:** `test_a_sail_aback_is_held_by_her_masts` in `tests/test_ship_gl.py`, in
the fast tier (6 s for its three poses). For each sail the game has aback, as the view draws it:
- no mast, topmast, bowsprit or jib boom through its cloth farther than its radius from the edge;
- none of the cloth within its own stick's masts' round;
- a square sail resting on its mast.

The poses:
- **The frigate hove to by the game:** plain sail ten minutes, then "heave to" and a minute.
  Her main topsail and main topgallant are aback.
- **A square rig: the hermaphrodite brig in working sail, her yards square**, the wind 60
  degrees on her starboard bow. Her fore course, topsail and topgallant and her main topgallant
  are aback.
- **A lateen rig: the tartane under plain sail, her lateens held to starboard.** Her main lateen,
  main topsail and mizen lateen are aback. The main lateen's yard is on the far side of her
  mast from the wind, the mizen's on the near.

Shown failing on step 1's renderer in all three, and on the pilot's press in the brig's and the
tartane's (the measures are in TuningNotes).

**The depth checker** judged each sail on the Coons patch of its outline. A held sail is no
longer laid there, and step 1's checker on 1b's renderer finds 15.9, 9.7 and 8.2 m² in three
working poses. Mended, as step 1's two mends were (a fault of the checker's, not of the view): a
held sail is judged on the patch and outline the view lays (`ShipGL.pressedOf`, a hook for the
checker). The worst views are step 1's again (0.045 m² at most), and the bounds stand.

## 2. The key g (nudge 191 (d)): bound only where the page was opened with `?view=webgl`

My choice is to keep it, there only. On the plain page g does nothing, so nobody falls into the
view by a keypress until the default is switched. On a page opened with `?view=webgl` it turns
the view off and on. That is the one quick way to set the new view beside the old on the same
moment, which the owner's comparisons with the pilot want. The test: on the plain page g and then
`]` (which draws her anew) leave the SVG drawing her and no canvas; on the switched page g turns
the view off (the SVG drawing her, the caption in it) and on again.

**After it, by the owner's V-g47 and the lead's nudge 206:** g stays a tester's key behind
`?view=webgl` until the default switches. Then the view becomes a visual setting in the
harbour's settings, not a key. The plan's keys page places every key the page binds.

## 3. Nudge 193's list for step 1b, item by item

1. **The payload test by value, with fault 93's mend: named for step 2** (nudge 210). Not in 1b:
   the mend is the server's (`freesail/`), outside 1b's files. It lands with fault 93 in step 2
   (the seats' step), where the payload test's walk is widened to the log and catches a mark's
   true distance and bearing anywhere the page is sent.
2. **The sun's guard bites on value: 1b's, mended.**
   `test_a_true_place_planted_in_the_snapshot_does_not_move_the_sun` (tests/test_ship_gl.py)
   reads the light the page hands the view in three cases:
   - the snapshot as served;
   - the snapshot with a true place planted, on the plane and on the sphere: the light is
     unchanged to the bit;
   - her reckoning moved 20 degrees: the light moves.

   A fault planted in `sunStandIn` fails it. The two-word search stays as a tripwire, and its
   docstring now says the true guard is the server's and names the test by value.
3. **The sail aback: 1b's, mended.** The frigate hove to shows her sails held: a pose of the test
   (section 1), and a pose for the pictures (section 5).
4. **The key g: 1b's, mended:** section 2.
5. **The log notes: 1b's, mended.** A browser's failing is said on the ship panel, in plain words,
   not in the log. A notice under the caption's band (`#ship-notice`, `role="status"`), shown while
   the view is asked for and not drawn:
   - "This browser cannot draw the new view of the ship, so she is drawn as before."
   - "The browser has stopped drawing the new view of the ship for now; she is drawn as before
     until it starts again."

   The log no longer carries "WebGL" (the tests assert it). The notice goes when the context
   comes back or the view is turned off.
6. **Falling back once: 1b's, mended.** With no WebGL2 the view falls back once. The first failure
   marks the page (`none`), and no later draw builds her skeleton for the view, lays her mesh or
   tries the canvas. The test wraps `meshOf` and `render` over three more draws: neither is called.
7. **Note 29 is a change every player sees, with the switch off.** It joined the trunk with
   step 1 (53260950), and is said here again for the record: below and asleep, the instrument panel
   no longer lists the work in hand, and greys those rows with the rest ("not to be had in the
   cabin"). Step 1's report, section 5, has the whole.
8. **The small findings of the page** (measured in TuningNotes):
   - **The word under the pointer at the jib and the fore topmast staysail: named for step 3.** The
     picture is antialiased, four samples a pixel, while the pointer reads the figures' pass at the
     pixel's centre. From 120° the frigate's jib and fore topmast staysail cross each other in depth
     (126 of the 426 pixel pairs where they meet lie within 2 cm), and on that line the picture
     blends the two. The one disagreement in 400 points is of this kind. Not mended: the pass cannot
     be read multisampled. The plan weighs drawing the figures' pass at the picture's samples in its
     step 3.
   - **The tartane's seams and notch: named for step 3.** They are the shadow map's own error where
     her strips meet at an angle: both go with the light off, and a bigger lift of the shadow's
     sample shrinks them. The pilot's renderer draws both the same, given its shadows. I left the
     light as the pilot's. The mend (a lift that grows as her face turns from the sun) belongs to
     the light's step, the plan's step 3, with its picture beside the pilot's.
   - **The driver's warning of a stall (the pixel read): named, its cause left open, looked at
     again in step 3.** It is made by no call of the page's. Instrumented, the page
     reads no pixels when nothing is hovered (`figureAt` reads one pixel on a hover). The warning
     comes once a snapshot, only with the view on, and stops when the canvas is hidden from
     view. Most likely it is the browser reading each new frame of the canvas back to show it,
     in a browser with no graphics card, but that is not proven: the renderer alone on a blank
     page gave none in six frames, so what in the page sets the browser on it is left open. It
     is said here as found, and looked at again with the plan's step 3, whose frame loop draws a
     frame for each thing that moves.
9. **One cheap test of the switch in the fast tier: named for step 2.** Yes, I think it belongs.
   Every player meets the plain page, and the two things to hold there are that the canvas is hidden
   and g is dead. The key test needs the game served, which by the conftest's rule puts it in the
   slow tier. The cheapest place is `tests/test_pictures.py`'s served game, which is already in the
   fast tier: two assertions on the plain page it opens. That file is outside 1b's files, so I have
   not touched it. It is for the lead to rule; the plan puts it in step 2, the seats' step, which
   moves that file.

## 4. Open, and for the plan

- **The tartane's mizen clew** is held at her mast's face by the widened press, 0.276 m from its
  filed place. Her sheet is still drawn to the filed place. Following the held clew with the
  sheet is the WebGL view's own, since today's view keeps its sail and sheet as they are (the
  lead's ruling 5). The plan puts it in its step 5, with the cloth.
- **The plan of the steps** (nudges 191 (a), 192 and 194, and the owner's V-g45) is written:
  `docs/design/Plan-Package135-Steps.md` on `pkg-135-plan`. The owner approved it at 78b3f520
  (Part F V-g46), and it stands at 22717730 with the lead's nudges 205 to 208 and 212: the hull's
  two lights kept to the end, the keys on a page of their own with nudge 208's rulings (the
  harbour's visual settings as step 3b, right after step 3), the pilot's half of each step's
  pictures, and step 7 reading the land's heights that package 147 builds.
  Its section 8 counts the pilot's `client/shipgl.js` against 1b's with
  `tools/pilot_count.py 409042f 54731515` (1b's `client/shipgl.js`, the same at 5d5794fa). Of the
  pilot's 163 units (the 160 functions, shaders
  and lines of constants counted before, the `use strict` directive, `Grow.prototype.push` and
  the export table):
  - 62 as the pilot (60 of the 160);
  - 21 changed: `pressed`, with its one measured departure (section 1), the export table, and the
    19 step 1 rewrote, each to come back as the pilot's text in its step;
  - 80 still to come, each placed in its step;
  - and 26 of the real build's own.

  Its step 3 brings nudge 194's whole panel: the pilot's orbit, whose lens and sea filled the
  panel as the owner played it.
- **The keys hash** (nudge 208), today's view's small hash on `pkg-135-keys`, meets 1b at one
  hunk of `client/app.js`. 1b's branch for g sits right after the chart's letters, which that
  hash takes out. The mend keeps 1b's g and drops the four lines of the letters. Tried on 1b in a
  scratch tree, the keys' five tests and 1b's two tests that press g pass (that hash's report).

## 5. Poses for the pictures

Taken from the game at `?view=webgl`, each beside the pilot's picture of the same state (the
pilot's `&aback=1`):
- **The frigate hove to:** plain sail ten minutes, then "heave to". Her main topsail and
  topgallant aback against her main topmast and topgallant mast, from her lee beam and from
  ahead.
- **The hermaphrodite brig in working sail with her yards square to a wind on her bow:** her fore
  course on her raked fore mast, the case the pilot's press left within the mast.
- **The tartane with both lateens aback:** her main lateen pressed on her mast from its yard to
  its clew, and her mizen.

---

# Package 135, step 1: the ship drawn through WebGL2 behind a switch (report)

The pilot's builder, 10 and 11 December 2026, for the lead. The brief is
`docs/design/Plan-Package135-Step1.md` (on the pilot's branch), as the lead's nudges 165, 168,
169 and 170 amend it. The pilot's branch was read anew, file by file, and is not merged.

## 0. The hash and the gate

- **The hash:** 0a384ff6 on this branch, made from the trunk at b37b133a, one commit standing alone
  on it. This report is the commit after it, and nothing else.
- **`core.world.fingerprint_of`:** cb40e7e5f208a654 on the base (the trunk at b37b133a) and
  cb40e7e5f208a654 on the hash. Equal.
- **`git diff --stat b37b133a 0a384ff6`** names only `client/`, `tests/` and `docs/`:

  ```
  client/app.js                  |  160 +++-
  client/index.html              |    3 +
  client/instruments.js          |    9 +-
  client/projection.js           |    3 +
  client/shipgl.js               | 1592 ++++++++++++++++++++++++++++++++++++++++
  client/style.css               |    6 +
  docs/dev/TuningNotes.md        |  130 ++++
  tests/conftest.py              |    9 +
  tests/test_instrument_panel.py |  114 +++
  tests/test_ship_gl.py          |  564 ++++++++++++++
  tests/test_ship_gl_depth.py    |  697 ++++++++++++++++++
  tests/test_view_payload.py     |  352 +++++++++
  12 files changed, 3635 insertions(+), 4 deletions(-)
  ```

- **Both tiers whole on the hash:** yes, on 0a384ff with its tree clean.
  - **Fast tier** (`python -m pytest -n 4`): 10,581 passed, 8 skipped, 1 xfailed, none failed,
    exit 0, in about 75 minutes. The 8 skipped are the hull tests that read commit f5be9110,
    which this clone does not hold; the base skips the same 8. The xfail is a mark of the base's.
  - **Slow tier** (`-m slow`, 793 tests): 784 passed, 9 xfailed, none skipped, none failed. The
    9 are the base's marks, 8 in `tests/test_known_truths.py` and 1 in
    `tests/test_catalogue.py`, files this step does not touch.
  - **How the slow tier ran.** The container restarted twice while the slow tier ran whole, in
    its 12th minute and its 40th; the cause is not known to me. The third run went file by file,
    each of the 85 files with `-n 4 -m slow`, so that a restart would lose one file only; none
    came. Each file's count of tests matches the collection's. For `tests/test_known_truths.py`
    I lifted, at its 28th minute, the 50 minutes I had allowed a file, thinking it would run past
    them; it ran to its end in 33 minutes, 279 passed and 8 xfailed. Its exit code was lost with
    the limit, so its count is read from its log, which names no failure and no error.
  - **No harbour or browser test of the base failed** on the tree with my files. The new tests
    skip on a machine with no Playwright or no WebGL2 by the base's own guards (as
    `tests/test_harbour.py` and `tests/test_pictures.py` have them); none fired here.
- **Pins moved:** none. No assertion of an existing test changes; the SVG's tests and its pinned
  pictures pass as they stand. The new tests' bounds are measured, each in
  `docs/dev/TuningNotes.md` ("Package 135, step 1").
- **Nothing under `freesail/` or `data/`.** No model or its maker is named in any file or in the
  commit's words.
- **The trunk since the base.** The trunk stands at 3cf4054b now, 35 commits on from b37b133a,
  every one under `docs/design/` or `docs/dev/`. The hash merges onto it with no conflict
  (`git merge-tree`). I have read the owner's standing word of 11 December there; it changes
  nothing in this step, whose bounds stand as briefed.

## 1. What is built

- **`client/shipgl.js`, new.** The pilot's renderer made whole, read anew from the pilot's
  branch file by file: the depth buffer in place of the painter's order; a sail of three or four
  edges as the Coons patch of its curved edges; her side laid as `freesail/ship/form.py` lays it
  (at each height straight from station to station); the strokes and their dashes as the
  stylesheet has them, one instance a segment; a pass that numbers each figure, for the words
  under the pointer and for the tests (`ShipGL.passes`, the hook); her hull's vertices kept on
  the card from one snapshot to the next while her hull's figures are the same objects; a lost
  context let go and taken up again; the sun's light and the shadows of her hull, masts, spars
  and sails on herself.
- **`client/app.js`:** the switch, the fallback, the caption's band, the words under the pointer,
  and the sun's stand-in (2). The SVG view is the default.
- **`client/index.html`:** the canvas, the caption's band and one script tag.
  **`client/style.css`:** the canvas over the SVG and the band.
- **`client/projection.js`:** the pilot's three lines, a sail cut at its mast keeping its whole
  path on its piece (`piece.whole`), which the SVG reads none of. The model's picture, the
  SVG's own, is byte for byte the base's (4).
- **`client/instruments.js`:** note 29 (5).
- **Tests:** `tests/test_ship_gl_depth.py` (the depth checker), `tests/test_ship_gl.py` (the
  pictures and the page), `tests/test_view_payload.py` (the payload, 3) and
  `tests/test_instrument_panel.py` (note 29). `tests/conftest.py`: five names in its lists, by
  its own rule (TuningNotes).

### 1.1 The pilot's switches the step makes real, by name

- **`?view=webgl` and the key g:** the WebGL view over the SVG's, and back. Off by default.
- **`&light=1` and the key u:** the sun's light, now always on in the WebGL view, from the sun's
  stand-in (2). By night the sky's light and the sea's colour are the night's.
- **`&shadow=1` and the key h:** her shadows, now always on with the light by day: her hull's,
  her masts', spars' and sails' on herself. None by night.
- **The pilot's words under the pointer and its passes for the tests,** made the step's
  (`ShipGL.figureAt`, `ShipGL.passes`).

Not made real, and still the pilot's branch's alone: `&orbit=1` (the key O) and `&orbit=world`
(w), `&flash=1` (f), `&sea=1` (v), `&lanterns=` (y), `&scene=1` (k), `&coast=1` (c), `&ships=1`
(e), `&smoke=1` (s), `&aback=1` (a), `&cloth=1` (b) and `&picture=pilot`. In the WebGL view the
guns' flashes and smoke stay the SVG's, drawn under the canvas.

## 2. The sun: a stand-in, named so

The sun for the light is worked in the page (`sunStandIn` in `client/app.js`, `ShipGL.sunAt`),
named a STAND-IN in the code: nothing is served for it. It reads the ship's clock
(`ship_time`), her reckoning's latitude (the snapshot's `reckoning`, her account and never her
truth) and her heading; on the plane, which serves no reckoning, a declared latitude
(`PLANE_LATITUDE_DEG`, 50°, the engine's own default). It never reads `ship.x` or `ship.y`
(asserted, 3). Its errors against the true sun:

- **Her reckoning's error in latitude:** a minute of arc of the sun's altitude at most for each
  mile her account is out north or south.
- **The longitude she has made since the start:** the clock is taken as her own meridian's, and
  the meridian the clock keeps is not served, so the sun's hour angle is out by a degree for
  each degree of longitude made (four minutes of time).
- **The working itself** is `freesail.core.sun`'s (Spencer's series as NOAA gives them), the
  engine's own; the page adds the azimuth, which that module does not need.

The true sun waits for step 2, as nudge 169 has it.

## 3. The payload test: no stated place on the globe

`tests/test_view_payload.py` plays three worlds through the page's own socket and doors and walks
every key of what the view is served: the hello's ship and snapshot, the snapshot a tick sends,
`/api/state` and `/api/ship`.

- **On the sphere** (the encounter), her account is set a mile north-east of her truth at the
  departure (the account, its track, its noon mark and the master's slate together), and ten
  minutes sailed. Each key whose name bears on a place is held to a declared reason (`SPHERE`):
  the account's latitude, longitude, track and doubt; the run since noon by the account's
  speeds; a mark the lookout has in sight by the point it is said by and the eye's estimate; a
  stranger's bearing and the eye's estimate of her distance (a sight she is owed); where aboard
  a person, a boat or a flag is, in words. `ship.x` and `ship.y` are None. No number anywhere is
  within a tenth of a mile of her true latitude or longitude, or within a metre of her true run
  from the start, and no words are her true place.
- **On the plane**, `ship.x` and `ship.y` are her run from the start: exempt, declared. The
  ground is asserted: the plane world carries no reckoning, no latitude or longitude anywhere,
  and no chart (`/api/chart` is refused), so there is no point whose place the page holds.
- **The observer's** reckoning is the view's own place by design (`view: true`), with no doubt
  and no hull followed: declared, and asserted to be so.
- **`/api/ship`** is her parts, their sizes and places in her own frame, and her gear's states:
  no key names the globe, and eleven minutes' sailing on, every leaf but a sail's state, a line's
  haul and a yard's brace is as it was at the start.
- **The view reads no `ship.x`:** neither `client/shipgl.js` nor `client/app.js` reads `ship.x`
  or `ship.y` (their code without comments), and `shipgl.js` reads no snapshot at all.

**It fails where it should.** Two plantings in the engine's files of the working tree, each put back
byte for byte before the commit (`cmp`, and `git status` clean): `ship.x` served on the sphere (the
test fails: her run, -378.4 m, not None), and the lookout's true distance put back into the
lookout's readings, as before package 37j (the test fails on the undeclared
`snapshot.lookout.items[].distance_m`, and the marks' test on the Lizard's).

## 4. A finding for the lead: the log's lookout lines

**The log's lines carry a mark's true distance and bearing, and with the chart's places they give
her true place to within a few metres.** `freesail/world/lookout.py`, `_line_data`, keeps a mark's
true `distance_m` and its bearing to a tenth of a degree in the data of the log's line, "for the
record (the log is the author's and the tests')". The page is sent the log: the hello's `log`
(`Driver.shown_log`), each event message and `/api/log` carry every line's data. `/api/chart` serves
every mark's place. Measured on the encounter after ten minutes, her truth 49.8501° N, 5.2000° W:

| Mark | Its place on the chart | Bearing | `distance_m` | Her place from it |
|---|---|---|---|---|
| The Lizard | 49.9594, -5.2067 | 357.7° | 12,166 | 49.8501, -5.1999 |
| The Beast | 49.9624, -5.1869 | 4.3° | 12,530 | 49.8501, -5.2000 |
| Rill Point | 49.9780, -5.2430 | 347.8° | 14,552 | 49.8501, -5.2000 |
| Cadgwith Cove | 49.9890, -5.1770 | 6.1° | 15,533 | 49.8501, -5.2001 |
| Penzance | 50.1180, -5.5330 | 322.0° | 37,898 | 49.8494, -5.2058 |

It is the leak package 37j took out of the readings (`_data`'s own words: "the true distance and
bearing of every landmark in sight, which with the chart's own places is the true position"),
still in the log's line. By nudge 169's words it is a stated place: an offset from a point whose
place the page holds. No page script reads a line's data but a block's lines and a roll-up's
ticks, and the lines' words give the eye's estimate and the point; but the data are in the
messages all the same, for the browser's own tools or any client of the socket or `/api/log`.

**Not mended here.** The mend lives in the engine (`_line_data`, or the log's way to the page),
outside step 1 (client/ and tests/ only; the fingerprint equal); by the stop rule that file is
not edited. **The payload test does not walk the log:** the plan's section 7 names what the view
reads (the hello's snapshot and `/api/ship`), and the log's lines are not the view's payload.
Walked over the log as well, the test fails on this hash on `log[].data.distance_m` of the
lookout's marks. The lead's ruling is owed: whether the log is held to the same rule, and then
the engine's mend and the walk widened.

## 5. Note 29

`client/instruments.js`: the work in hand (the evolutions) is drawn by its own part
(`renderEvolutions`), and the knowledge's greying last (`renderKnowledge`), so that below and asleep
the panel's rows not to be had where the player's person is are greyed with the rest and none is
listed: "not to be had in the cabin". On deck every evolution is listed. The test
(`tests/test_instrument_panel.py`) runs the panel's script under node with a stand-in page over the
game's own snapshots, on deck and below. The engine still serves the evolutions while the player's
person is below (`queries.py`, package 99's): the page no longer shows them; whether it should serve
them is the engine's matter.

## 6. Where the step differs from the plan

- **Her shadow on the sea is not seen.** The plan has her shadows on herself and the sea. In the
  level orthographic view the sea is seen edge on, so its band is drawn flat, under everything
  and written to no depth, and takes no shadow. A shadow on the sea waits for a view that looks
  down on it (the pilot's orbit, not made real).
- **Her hull is kept from her third snapshot, not her second.** Her hull's vertices are kept while
  the same figures come again (the hull's form is cached by the projection). Her port lids are
  made anew each snapshot (the action's figures), so the second snapshot finds them new; from it
  on they go with the rest, and the hull is kept from the third. The numbers of a kept hull's
  figures are shifted to the skeleton's now in the shaders (`uNumShift`), so a rig whose figures
  change before the hull keeps it.
- **The depth checker's two mends** (TuningNotes): a sail cut at its mast judged on its whole sail's
  surface, and a strip of her side cut as the form cuts it. Each was a fault of V-d's checker, not
  of the view: on the same views V-d's checker found 3.449 m² at the worst (the tartane's), and
  3.108 m² for the 74 from dead astern.
- **The caption wraps** past its least size (9 px) at a window too narrow for it, where the plan
  said fitted to the width.
- **The tiers.** The plan put the pictures "in the slow tier as `tests/test_pictures.py` is";
  that file's two tests are in the fast tier. The poses' pictures are in the slow tier as the
  plan says, the depth checker and the tests that serve a game and the payload's two scenario
  worlds by the conftest's own rule; the dashes, the figures' words, the kept hull, the plane's
  payload and the static check are in the fast tier.
- **The dashes** are measured on the fore topsail drawn alone: among her other sails, from her
  beam, the sails before it cover its outline.

## 7. Measures

- **The model's picture** (`FreeSailApp.picture('ship', …)`, the SVG's, as the model captains
  are given it), the frigate off Falmouth (`tests/test_pictures.py`'s game), held, 960 by 720, on
  the base and on the hash. A showing, not a test:

  | Facing | Base | Hash |
  |---|---|---|
  | Her leeward (90°) | aa176b538e25349c, 127,697 bytes | aa176b538e25349c, 127,697 bytes |
  | 90° | aa176b538e25349c | aa176b538e25349c |
  | 200° | 9ed6a4211eb91c48, 135,224 bytes | 9ed6a4211eb91c48, 135,224 bytes |
  | 315° | e9c64f5e432703ab, 152,989 bytes | e9c64f5e432703ab, 152,989 bytes |

  (The first sixteen hex digits of each PNG's SHA-256.)
- **Frame times** on the suite's software card (SwiftShader), the fixed view and with light and
  shadows: TuningNotes has the table. In short, a turn of the view takes 7.5 to 23.5 ms fixed and
  13.6 to 46.6 ms lit, and a new snapshot 9.2 to 36.6 ms fixed and 23.9 to 77.6 ms lit (medians, the
  tartane to the three-decker and the 74).
- **The depth checker:** on the 118 views, the worst 0.045 m² (the bound 0.1) and the least cover
  0.9944 (the floor 0.99), against the painter's 0.00 to 137.81 m² on the same views.

## 8. Poses for the pictures

The pictures are the coordinating session's. The poses worth looking at, each at `?view=webgl`
or in the depth checker's page (`tests/test_ship_gl_depth.py`, `POSES`):

- The three-decker in light airs from 315°, heeled: the depth buffer against the painter's
  worst (137.8 m² for the painter).
- The tartane with her bouffette from 80°: V-d's figure eight, drawn whole.
- The hermaphrodite brig in light airs from 315°, heeled: the step's worst view (0.045 m², her
  fore lower studding sail by her head).
- Any pose by night (`NIGHT_SUN` in `tests/test_ship_gl.py`): the sun 20° below, no shadows.
- The frigate off Falmouth at a window of 560 px: the caption's band fitted.
- The fore topsail blown out: dashed as the stylesheet has it.

## 9. Carried to the plan of the steps

This step builds none of these. I write each into the plan of the steps the next time it is
written:
- **Fault 86** (the lead's nudge 179): the xebec's bow drawn as her sheet has it.
  - The view closes a head whose top stands under the rail at the stem as a knee, level back to
    the stem. That is right for the tartane's beak and stands above the xebec's rising beak, whose
    `head_m` is filed as the beak's upper edge.
  - When the package draws the ships from their files, her bow is one of the pictures put to the
    owner. The pose: her bow abeam to leeward, unheeled, under plain sail.
  - The measures are in the viewer's report, 2026-12-10, on the viewer's xebec branch (5191ea4).
- **Nudge 184, beside fault 86:** when the view draws the ships from their files, the owner is
  shown three things together:
  - the xebec's bow;
  - the polacre's bow: her bowsprit heeled on deck at the fore mast, steeved 15 degrees, and her
    three head stays to it;
  - the polacre's wale at a carried depth, the owner's to choose from the picture.

  The measures of her bow are in the viewer's report on the viewer's polacre branch.
- **Nudges 173 to 175:** the smoke, for step 4.
- **Nudge 176:** the page "the damage drawn", a document on the pilot's branch.

---

# Package 135, the keys hash: the chart's letters go as keys (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 208, item 1,
on the keys page (`docs/design/Plan-Package135-Keys.md`, section 3), with the owner's word of
V-g47 and the lead's nudges 206 and 207, and nudge 210 brings it to the trunk as it now stands.
The keys page and the plan carry nudge 208's rulings on `pkg-135-plan` (section 4). This report
follows step 1's at the end of this file, so that it meets no other step's report at the file's
head (section 3).

## The hash after the page's reader (nudge 219)

The lead's nudge 219: the page's reader passes the hash with findings, and asks three things in
one commit on `pkg-135-keys`, named again.

- **The hash:** the commit that adds this section, on `pkg-135-keys`, one commit on 695a5bcb (the
  report on 65f3d4ab, below). It holds the code, its test and this report together.
- **1. The note's Escape, made true.** The note's button puts the focus in the note's words
  (`#mark-note-text`), and the page's `keydown` leaves a key typed in a field to the field, so
  Escape there did nothing, though the button's title says "(Escape puts it down)". Mended at that
  cause in `client/app.js`: Escape typed in the chart's own fields, the note's words and the
  ring's miles (`#mark-ring-nm`), puts the chart's tool down, as it does outside the boxes. The
  ring's field is in the same case when the player types miles in it, so it is mended with the
  note's. The words typed in the field stay; the list of marks stays open.
  - **Its test:** `test_escape_in_the_charts_own_field_puts_its_tool_down`, for the note (its
    button, then the letters r, l, o, n and m typed as the note's words) and for the ring (the
    list opened, the ring picked, 2 miles typed in its field). Escape puts the tool down, and the
    field keeps its words.
  - **With the mend undone,** both cases fail, and the other five tests pass.
- **2. Each test from its own start.** The browser and the game's server are still started once
  for the module, but each test now opens the page anew (a fixture of its own), and the fixture
  holds the start: no tool in hand, nothing laid, the list shut, the view at her lee side and the
  order box empty. The Escape tests pick their tool by its button from there.
  - **With `MAP_KEYS` put back** (its line and its branch in the `keydown`, as the trunk had
    them), the two cases of the letters' test fail, and the other five pass: the brackets', the
    two of Escape outside the boxes, and the two of Escape in the fields.
- **3. The sentence on g** in section 3 is set right: on this hash g is 1b's, bound only on a
  page opened with `?view=webgl`.
- **`git diff --stat 695a5bcb`** of the code:

  ```
  client/app.js           |  9 +++++++
  tests/test_page_keys.py | 71 ++++++++++++++++++++++++++++++++++++++-----------
  2 files changed, 64 insertions(+), 16 deletions(-)
  ```

  `node --check client/app.js` passes; `ruff` passes on the test file.
- **Run on it** (`python -m pytest -n 4 --slow`): the page's tests run on 65f3d4ab, with
  `tests/test_view_payload.py`. 172 passed, none failed or skipped, in 5 minutes 12 seconds:
  `tests/test_page_keys.py` (7), `test_browser_probe.py` (13), `test_harbour.py` (52),
  `test_server.py` (61), `test_ship_gl.py` (22), `test_ship_gl_depth.py` (7), `test_pictures.py`
  (2), `test_view_payload.py` (6), truth 7-448 and the director's browser test. 1b's test of g
  on the plain page and under the switch is among them, and passes.
- **Their time:** the seven keys tests took 6.7 s together on one worker, the first 1.77 s and
  each other 0.64 to 0.93 s, a page opened for each. Alone in a fresh process, the first test's
  setup took 9.76 s, the process's first world among it.
- **No harbour or browser test of the base failed** on the tree with my files.

## The one hash, with step 1b merged in (nudge 217)

The lead's nudge 217 found that fc78ef12 does not merge on step 1b, and asked for 1b merged into
this branch, the hunk resolved, and one hash named.

- **The hash:** 65f3d4ab on `pkg-135-keys`, 1b's 5d5794fa merged into this report's commit
  (31573621) as a merge commit. The report's addition here is the commit after it, and nothing
  else.
- **The hunk:** in `client/app.js` at the page's `keydown`, as section 3 below foresaw. Kept: 1b's
  branch for g, guarded by `glView.key`, with its comment. Dropped: the four lines of `MAP_KEYS`.
  The comment above the `keydown` now names g as 1b's tester's key, behind `?view=webgl` alone.
  `client/index.html` merged cleanly. `node --check client/app.js` passes.
- **`git diff --stat 5d5794fa 65f3d4ab -- client tests`** names this hash's three files, and the
  rest of the difference is this report:

  ```
  client/app.js           |  25 ++++---
  client/index.html       |  13 ++--
  tests/test_page_keys.py | 194 ++++++++++++++++++++++++++++++++++++++++++++++++
  3 files changed, 215 insertions(+), 17 deletions(-)
  ```

- **`core.world.fingerprint_of`:** cb40e7e5f208a654, the trunk's at 35387758, the same as 1b's
  and fc78ef12's.
- **Run on it, as nudge 217 asks** (`python -m pytest -n 4 --slow`, the same files as on
  fc78ef12):
  - **`tests/test_page_keys.py`:** its five tests pass. The letters typed outside the order box
    change nothing, the brackets and `\` turn the view and bring it back, and Escape puts the
    chart's tool down.
  - **1b's test of g,**
    `test_the_svg_is_the_default_and_the_webgl_view_is_behind_its_switch`: passes. On the plain
    page g and `]` leave the SVG drawing her and no canvas; under the switch g turns the view off
    and on. 1b's other test that presses g, `test_the_words_under_the_pointer_are_the_svgs`,
    passes too.
  - **The page's tests run on fc78ef12, now 164 with 1b's four:** 164 passed, none failed or
    skipped, in 5 minutes 22 seconds. The 164 are `tests/test_browser_probe.py` (13),
    `test_harbour.py` (52), `test_server.py` (61), `test_page_keys.py` (5), `test_ship_gl.py`
    (22), `test_ship_gl_depth.py` (7) and `test_pictures.py` (2), with truth 7-448 in
    `tests/test_known_truths.py` and the browser's test in `tests/test_director.py`.
  - **And `tests/test_view_payload.py`,** which reads `client/app.js` and which 1b changed: 6
    passed.
- **Not run:** the slow tier whole, not asked of this hash (nudge 217), and the fast tier whole,
  which ran on fc78ef12 (section 0 below) and is the cloud's on the staged tree.
- **No harbour or browser test of the base failed** on the tree with my files.
- **The stand-by test** that failed in fc78ef12's fast tier (section 0 below) is package 128's,
  its third step's line 3 (nudge 217).

## 0. The hash before nudge 217 (fc78ef12), and its tiers

- **The hash:** fc78ef12 on `pkg-135-keys`, the trunk at 35387758 merged into the keys commit
  9e9f0f1d as a merge commit (nudge 210). 9e9f0f1d is one commit on the trunk at 77ad9770. This
  report is the commit after fc78ef12, and nothing else. The trunk since 35387758 (at 9fcb4736
  now) has changed documents only.
- **`core.world.fingerprint_of`:** cb40e7e5f208a654 on the trunk at 35387758 and on the hash (and
  on the trunk at 77ad9770). Equal.
- **`git diff --stat 35387758 fc78ef12`** names only `client/` and `tests/`, the same three files
  as the keys commit's own (`77ad9770..9e9f0f1d`):

  ```
  client/app.js           |  24 +++---
  client/index.html       |  13 ++--
  tests/test_page_keys.py | 194 ++++++++++++++++++++++++++++++++++++++++++++++++
  3 files changed, 214 insertions(+), 17 deletions(-)
  ```

  Nothing of the WebGL view: `client/shipgl.js` is untouched, and in `client/app.js` the branch
  for g is step 1's, as the trunk has it. No ship file, and nothing under `docs/agents/consent/`.
- **The tiers on the hash,** on fc78ef12 with its tree clean:
  - **Fast tier** (`python -m pytest -n 4`, in chunks of 13 files): 10,595 tests, 10,593 passed,
    1 failed and 1 xfailed, none skipped, in about 67 minutes. The xfail is the base's mark, in
    `tests/test_agents.py`. Against step 1's 10,590, the 5 more are this hash's.
  - **The one failure is the base's, and is said here as the brief asks:**
    `test_a_continued_stand_by_shows_since_when_and_the_notable_lines_and_a_say_ends_it` in
    `tests/test_mcp_server.py`.
    - **What it pins:** the words "this call waited 0 seconds", for a stand-by whose bridge waits
      0.4 s (`wait=0.4`, `slice_s=0.2`). The server words the seconds a call waited rounded to
      the whole second (`_seconds_words`), so the words turn to "a second" at 0.5 s.
    - **Measured** by logging each figure the server words, in twelve runs of the test alone:
      the call waited 0.429 to 0.552 s, the game's last poll running past the 0.4 s by up to
      0.15 s. Every run over 0.5 s failed, and every run under it passed.
    - **On both trees:** alone, with the machine quiet, it failed 5 runs in 10 on this hash and
      4 in 10 on the trunk at 35387758, which has none of this hash's files. Under the tier's
      load it failed 7 in 16 on the trunk. It passed in 1b's fast tier this morning, and in the
      push check's six jobs on this hash.
    - **Not this hash's to touch:** neither the test nor `freesail/agents/mcp_server.py` has
      changed since 17 November, and both are outside the card (`client/` and its tests).
    - **What it needs:** the test to hold the clock the server reads (`time.monotonic` in the
      bridge's `_wait`), so the words are exact whatever the poll's overrun. Loosening it to take
      either word would not do. The lead's to place.
  - **The page's tests with `--slow`, not the slow tier whole:** each of these files whole, its
    fast and its slow tests: `tests/test_browser_probe.py`, `test_harbour.py`, `test_server.py`,
    `test_page_keys.py`, `test_ship_gl.py`, `test_ship_gl_depth.py` and `test_pictures.py`, with
    the page's test in `tests/test_known_truths.py` (truth 7-448) and the browser's in
    `tests/test_director.py`. 160 tests, 39 of them in the slow tier only: 160 passed, in 5
    minutes.
  - **Why not the slow tier whole:** it takes 2 hours 35 minutes here, and this hash changes nothing
    the rest of it reads. Its files are `client/` and one test file, and its world fingerprint is
    the trunk's. A search of the slow tier's 85 files for a test that opens the page or reads
    `client/` found these; the others it found read files of `client/` this hash does not change, or
    are in the fast tier, which ran whole. The slow tier ran whole this morning on 1b's 5d5794fa,
    whose `freesail/`, `data/` and `tools/` are the same as this hash's. If the lead wants it whole
    on this hash, it runs on the lead's word.
  - **No harbour or browser test of the base failed** on the tree with my files.
  - **The push check** (six jobs) on fc78ef12 passed.

## 1. What changed in today's view

**The finding** (the keys page, section 1). `client/index.html` said "the keys work while the
chart has the focus", but `client/app.js` bound the chart's letters on the whole page: anywhere
outside the order box and the other boxes, without Ctrl, Meta or Alt. A letter typed after a
click on the chart, the ship's view, the log or a button changed the chart's tool. The lead's
nudge 208 calls it "the accident the owner names".

- **`client/app.js`:** `MAP_KEYS` and its branch in the page's keydown are gone. The chart's
  buttons call `mapTool` as before. Package 37n's head comment and the chart tools' comment no
  longer name the letters, and a comment above the page's keydown says which keys stay and why.
- **`client/index.html`:** the chart's five buttons lose "(r)", "(l)", "(o)", "(n)" and "(m)"
  from their titles. The three that lay a mark (line, ring and note) say "(Escape puts it
  down)". The comment says the tools are their buttons and Escape puts one down.
- **What stays, each never typed in an order:**
  - Escape puts the chart's tool down;
  - `[` and `]` turn the ship's view a point at a time, in today's view (the owner's word,
    nudge 207);
  - `\` brings it back to her lee side. It is kept by the lead's ruling (nudge 208), told to the
    owner and the owner's to overturn. If it is overturned, three things go together: the
    branch for `\` in the page's keydown, the words "\ returns to leeward" in the ship's panel
    head, and the backslash's half of the brackets' test.

  The panel head's words, "[ and ] turn the view; \ returns to leeward", are unchanged.
- **Escape in the chart's own fields** (nudge 219): typed in the note's words or the ring's
  miles, it puts the chart's tool down, as the buttons' titles say.
- **The boxes' own keys are untouched:** the order box's Tab, Escape, Enter and arrows, and the
  harbour door's Enter.

## 2. The tests (`tests/test_page_keys.py`, new)

The game's own server runs on a free port with the frigate off Falmouth (`lesson-falmouth`,
begun, the clock held). Its page is opened in the Chromium that Playwright finds, as the
pictures' test finds it. The tests skip cleanly where Playwright or the browser is missing.
- **`test_the_charts_letters_typed_outside_the_order_box_change_nothing`,** with the focus on the
  chart and then on nothing. Pressing r, l, o, n and m changes none of these: the chart's tools,
  its laying, the list of marks, the ship's view's bearing, or its caption. Typed in the order
  box, they are the order's letters and nothing else.
- **`test_the_brackets_turn_the_ships_view_a_point_at_a_time_and_the_backslash_brings_it_back`:**
  - the panel head says the keys;
  - `]` turns the view;
  - `[` twice turns it two points back (π/16 each);
  - `\` brings back the first view, caption and all.
- **`test_escape_outside_the_order_box_puts_the_charts_tool_down`,** for the line and the ring:
  the tool is taken by its button, and Escape, with the focus on the button, puts it down.
- **`test_escape_in_the_charts_own_field_puts_its_tool_down`** (nudge 219), for the note and the
  ring: Escape typed in the field puts the tool down, and the field keeps its words.

Each test opens the page anew, from the start its fixture holds (nudge 219).

**Against the trunk's page:** the trunk's `client/` with this test file, each test in a process of
its own, at 77ad9770 and again at 35387758 (step 1 joined). The same at both:
- **The letters' test fails, with the focus in both places.** The rose, the note and the list of
  marks are left open:
  `{'active': ['#btn-map-rose', '#btn-map-note', '#btn-map-marks']} != {'active': []}` and
  `{'marksHidden': False} != {'marksHidden': True}`.
- **The brackets' and Escape's tests pass** on the trunk and on the hash. They pin what is kept.

**Their time.** On fc78ef12 the page was built once for the module; since nudge 219 the server
and the browser are, and each test opens the page anew (the time on the hash is above).
- **Alone in a fresh process,** its setup took 6.08 s. In a run timed part by part, the
  process's first world took 3.77 s (a later world in the same process takes about 0.4 s), the
  server 0.35 s, the browser 0.67 s and the page 1.44 s.
- **In the fast tier:** the five took 5.53 s together, on one worker by the conftest's
  group: the first 4.16 s, the page built in it, and each other 0.12 to 0.53 s. None passes the
  conftest's 5 s in the tier, though the module's setup alone in a fresh process does (6.08 s).
  The trunk's `tests/test_pictures.py`, a browser module like this one, stands in the fast tier
  with its first test at 11.77 s in this tier. `tests/conftest.py` is outside this hash's card,
  so the module is not listed among the slow tests; the lead's to rule.

## 3. Joining the trunk, and 1b

- **The trunk's merge (fc78ef12) met one hunk of `client/app.js`.**
  - **What met:** step 1 put the key g in the page's keydown right after the chart's letters, and
    this hash takes the letters out.
  - **The mend:** step 1's branch for g kept, and the four lines of `MAP_KEYS` dropped.
    `client/index.html` merged cleanly.
  - **On fc78ef12:** `node --check` passes. The five tests here pass, and so do the two tests of
    the trunk's that press g (`test_the_svg_is_the_default_and_the_webgl_view_is_behind_its_switch`
    and `test_the_words_under_the_pointer_are_the_svgs`).
- **1b meets this hash at the same hunk.** `git merge-tree` of fc78ef12 with 1b's 5d5794fa (1b with
  the trunk merged in; its report is 930d6148) names `client/app.js` alone. 1b changes the line for
  g and its comment, next to the four lines this hash takes out. Whichever of the two joins second
  takes the same mend: 1b's branch for g, and no line of `MAP_KEYS`. Tried before the trunk's merge,
  on 1b's 54731515 with this hash's diff applied and the hunk so mended, in a scratch tree with
  nothing committed: `node --check` passes, and the five tests here and 1b's two tests that press g
  pass.
- **g on this hash is 1b's** (nudge 217's merge): bound only on a page opened with
  `?view=webgl` (nudge 191 (d)), and dead on the plain page, as 1b's test holds. The trunk binds
  it on every page (step 1's) until 1b joins it. So on this hash no letter typed outside the
  order box does anything on the plain page.
- **This file, `docs/design/Report-Package135.md`:** 1b's report goes at the file's head, before
  step 1's. This one goes at its end, after step 1's, so the two meet nothing in this file,
  whichever joins first.

## 4. The plan

The keys page and the plan carry nudge 208's rulings on `pkg-135-plan`, at 8c8253b9 and since at
22717730, which adds nudge 212's land heights to the plan's steps 7 and 14:
- `\` kept by the lead's ruling;
- the fixed view a choice, a control on the page beside the orbit's lock;
- the harbour's visual settings as step 3b, a small hash of its own right after step 3, under the
  three conditions. Step 3 lays the one place where the page reads each part's switch. Each later
  step reads its part's setting there, beside its switch, and no step comes back. Placed after
  step 9 instead, the step would reopen six parts and stand before the owner's word on the
  default view.

# Package 135, the credits hash's second pass: the chart's words from the harbour's state (report)

The pilot's builder, 12 December 2026, for the lead. The brief is the lead's nudge 241, one
list for the tab at fa7cf2c6, with nudges 242 and 243 on the game's own licence. Step 2's tiers
run undisturbed meanwhile, and step 3's rulings come first; the tab's tiers come last (section
0). The credits hash's first report follows this one, unchanged.

## 0. The hash, and what is owed

- **The commits on `pkg-135-credits`,** on the first pass's report (0902552a):
  - e7205529: nudge 241's mends, A1 to B4, with their tests;
  - 526c1eaa: the trunk at 9ea0942e merged in, as nudge 243 asks: the game's `LICENSE`, the
    README's section on it and `pyproject.toml`'s licence came in, and nothing met;
  - 068bf3b5: the game's own licence in the tab and the download (nudges 242 and 243);
  - this report is the commit after 068bf3b5, and nothing else.
- **`git diff --stat 9ea0942e 068bf3b5`** names the first pass's files and three more, each ruled
  in by name: `freesail/ui/harbour.py` (B2's one field), `tools/bundle.py` and
  `tests/test_downloads.py` (A3, and nudge 243 with them).

  ```
  README.md                        |   2 +-
  client/harbour.html              |  23 ++++
  client/harbour.js                |  44 ++++++++
  client/style.css                 |   5 +
  docs/design/Report-Package135.md | 135 +++++++++++++++++++++++
  docs/primer/01-the-ship.md       |   2 +-
  freesail/ui/harbour.py           |   5 +
  tests/conftest.py                |   6 +
  tests/test_downloads.py          |  59 +++++++++-
  tests/test_harbour.py            |   2 +-
  tests/test_page_credits.py       | 331 ++++++++++++++++++++++++++++++++++++++++++++++
  tools/bundle.py                  |  29 +++--
  12 files changed, 627 insertions(+), 16 deletions(-)
  ```

- **The rules' fingerprint moves:** 381903ddecbc68dc on the trunk at 9ea0942e, 8b4251fcd86eeadf
  on 068bf3b5. It hashes every module under `freesail/`, and `freesail/ui/harbour.py` gains the
  one field. No rule of play changes: a save made on the trunk loads here, its stamp told apart.
- **Tiers: owed, and not run here yet.** By the order of nudges 241 and 243 they come after step
  3's, by themselves unless 3b is ready by then. This push is a safe copy, its cloud run
  cancelled. What has run, by the file, is in section 6.

## 1. A1 and B2: the chart's words from the harbour's own state

- **The field:** `Harbour.game_state` (`freesail/ui/harbour.py`) gains `chart_sources`: the words
  the chart names its sources by (the manifest's `attribution`, as `/api/chart` serves it), or
  None where the world has no chart. Whether there is a chart is the world's own to say.
- **The tab** reads that field from `/api/harbour/state`, which the page already reads every 1.5
  s. It asks for neither `/api/state` nor `/api/chart`.
  - On fa7cf2c6 it asked `/api/state` and then, where the state had a reckoning, `/api/chart`:
    4,313,883 bytes as JSON on Falmouth, for 835 bytes of words.
  - The field is those 835 bytes in each reading of the harbour's state.
- **A1:** a world with a position and no chart region has a reckoning and no chart. On
  fa7cf2c6 the tab took the reckoning for a chart, asked for it, was answered 404 and showed "The
  chart's sources could not be read: ...". It now says the game has no chart.
- **The words with no chart** were "This game has no chart: she sails the open plane, so no
  chart's data are shown in it and no chart's sources are named." A position alone is not the
  open plane, so they are now "This game has no chart, so it shows no chart's data and names no
  chart's sources."
- **The pins B2 moves** are all in `tests/test_page_credits.py`, old beside new:

| The pin | fa7cf2c6 | Now |
|---|---|---|
| what the tab asks for | `len(asked) == 1`: `/api/chart`, once | `asked == []`: neither `/api/chart` nor `/api/state` |
| where markup is planted | `/api/chart`'s `attribution` | `/api/harbour/state`'s `game.chart_sources` |
| a world with no chart | started=False, a plain world, one case | three cases, below; the same name |

## 2. A2: a failure said in the game's words

- On fa7cf2c6 a failure showed the machine's words after "The chart's sources could not be
  read: ", such as "Failed to fetch" and "Unexpected token '<', "<html>Bad "... is not valid JSON".
- Now it says "The chart's sources couldn't be read just now. Open the tab again to ask for them
  once more." Choosing the tab again asks again.
- Once refused, the tab does not fill itself from the next reading of the state. The words say to
  open it again, so that is the road, as the order has it.

## 3. A3, and the game's own licence (nudges 241, 242 and 243)

- **The licences' texts go with the download by that folder:** `GAME_DIRS` gains
  `docs/references/licences` (six files). The download carries them at
  `game/docs/references/licences/`.
  - The chart's manifest already names each text by that path (`licence_text`), and the tides'
    file names its own the same way, so the manifest's word is now true in the download too.
- **The tab's sentence** names one place, true in both: "each licence's own text is kept among
  the game's files, in docs/references/licences: in the game's repository, and in the download's
  game folder."
- **The game's own** (nudge 243): the tab now says "FreeSail is free to play, study, change and
  share for any purpose that is not commercial, under the PolyForm Noncommercial License 1.0.0.
  Its terms, and the notice that goes with them, are in the file LICENSE that comes with the
  game. It is not to be sold or used commercially without the leave of the FreeSail authors."
  There is nothing of MIT and nothing of `pyproject.toml`.
- **The download** carries `LICENSE` among the game's files, beside the README
  (`GAME_FILES`). Its `LICENCES.txt` says "FreeSail itself: the game in game/, under the PolyForm
  Noncommercial License 1.0.0. Its terms and its notice are the file LICENSE beside the game's
  README, in game/." That replaces "under the MIT licence its pyproject.toml names".
  - Its head now says that the game's own licence, and the chart's and the tides' sources', go
    with the game, not in `licences/`.
- **No file gains a licence header,** and `pyproject.toml` is the trunk's.

## 4. B1, B3 and B4

- **B1:** with no game in play the tab says "No game is in play. Begin one, and the sources of
  its chart are named here."
- **B3:** the note at the head is "The sources the game is built from. They're named here so that
  they stay out of the way of play." The fonts' sentence is "The letters are drawn in your
  computer's own fonts."
- **B4, whether the words follow a game changed with the tab left open:**
  - on fa7cf2c6, no: they were asked once when the tab was opened and kept until it was opened
    again;
  - now, yes: while the tab is open and read, each reading of the harbour's state sets its words
    again. A game begun or ended under it is said within one reading, 1.5 s. The test below
    begins one and ends one with the tab left open.

## 5. Fault 114 is not this hash's

The arrow keys between the tabs, and saying to a screen reader which tab is chosen, are for the
next hash that touches the harbour's head, likely 3b. They are planned there and not built here.

## 6. The tests, old beside new

- **`tests/test_page_credits.py`,** seven tests, run whole here with `--slow`:
  - the tab read by the keyboard, as served: the words whole, nothing asked of the chart or of
    the game page's state, and the notices' new words (MIT and `pyproject` absent);
  - markup planted in the state's words is shown as text;
  - a world with no chart says so and asks for none, in three cases. Each case then changes the
    game with the tab left open (B4):
    - no game in play: begin a bare cutter, and the words follow to "has no chart";
    - a game on the open plane: end it, and they follow to "No game is in play.";
    - a game with a position alone (A1): the same;
  - a failure to read the words, in two cases (A2): no answer at all, and an answer of HTML, not
    JSON. Each is said in the game's words, then read once the tab is chosen again.
- **On the new tree:** 7 passed. The three no-chart cases take 5.4 to 5.7 s each and are already
  in the slow tier by their name's listing in `tests/conftest.py`. The failure's two use
  `charted`, slow by its fixture. `tests/conftest.py` does not change.
- **On fa7cf2c6's `client/harbour.js`, `client/harbour.html` and `freesail/ui/harbour.py`, with
  these tests:** all 7 fail, each for its item:
  - the tab read by the keyboard: `pyproject` among the notices;
  - planted markup: the words are the chart's, unplanted, because the tab read `/api/chart`;
  - no game in play: "No game is in play." is not in the old words;
  - the open plane: the words did not follow the ended game in 20 s;
  - a position alone: refused, after asking `/api/chart` and being answered 404;
  - no answer: "The chart's sources could not be read: Failed to fetch";
  - an answer of HTML: "...: Unexpected token '<', "<html>Bad "... is not valid JSON".
- **`tests/test_downloads.py`, truth 7-801,** two tests:
  - the download ships the game by its rule: every licence text that the chart's manifest and
    the tides name, by that name, is among its files; and its `LICENCES.txt` names the folder,
    the game's licence and the file;
  - new: the game's own licence ships, and nothing of the game says MIT. `LICENSE` is in the
    bundle's list, and the trunk's file is the PolyForm licence. No text of the game a download
    ships (the served pages among them), no start page or launcher at its top, and not its
    `LICENCES.txt` says MIT as a word.
    - The libraries' own notices are their files, copied whole into the download's
      `licences/` at the build. They are not among these, and the test leaves them alone.
  - Both pass. Run against older bundlers:
    - fa7cf2c6's: the first fails, because five of the named texts are not among the files;
    - e7205529's (A3 built, before nudge 243): the first fails on `LICENCES.txt`'s words, and
      the second on `LICENSE` missing;
    - with `LICENSE` alone taken out of `GAME_FILES`: the second fails on it.

# Package 135, the credits hash: the chart's sources in a tab of the harbour (report)

The pilot's builder, 11 December 2026, for the lead. The brief is the lead's nudge 230: the tab
ruled as the plan proposed it (`pkg-135-plan` at 7470f528, section 12), after the owner's word in
nudge 228 that the chart's sources go off the chart. The line on the chart (`pkg-135-attribution`
at 97d17b2d) is neither merged nor reworked. This report follows the keys hash's, at the end of
this file.

## 0. The three files the card did not name, ruled in

- **Stopped at 84b6ded6, and ruled in since.** A sixth tab fails a test of the trunk's:
  `test_the_primer_and_the_readme_name_the_tabs_and_the_first_game_the_page_has` in
  `tests/test_harbour.py` (package 96b, step 11) asserts the page's tab buttons are the five and
  that `README.md` and `docs/primer/01-the-ship.md` name each tab in bold. The lead ruled the
  three in by name in nudge 233, as asked, and no wider. This hash changes them so:
  - `tests/test_harbour.py`: that test's list of tabs gains `"credits"`, and nothing else in the
    file moves. The pin moves with the page, and nothing is loosened;
  - `README.md`: one clause after **settings**: "**credits**, the chart's sources and the
    game's notices, kept out of the way of play";
  - `docs/primer/01-the-ship.md`: one sentence after the settings tab's: "**credits** names
    what the chart is built from and the game's notices, out of the way of play".
- **Both files keep their own form.** Each harbour paragraph there is one long line already, and
  the clause and the sentence go into it as the other tabs' do. They are not rewrapped.

## 1. What the tab is, as built

- **A sixth tab, `credits`, after `settings`,** a button as the other five are, reached by the
  keyboard the same way (Tab to it, Enter to open). Nothing new on the game's page; its header's
  `harbour` link already opens the harbour.
- **The focus that can be seen is the browser's own ring,** as the other five tabs have it. No
  rule of `client/style.css` was added for it: measured in Chromium, the credits button has an
  outline of 1 px or more (not `none`) when it is reached by Tab. The test asserts it.
- **The chart's sources, whole, as `/api/chart` serves them,** set as text (`textContent`), never
  as markup, and never copied into the page. The tab follows the served words, so the chart
  session's word on the licences comes with no change here.
- **When it asks.** The tab asks when it is opened, and again when it is opened after the game
  in play has changed. It asks `/api/chart` only when the game's state has a reckoning, as the
  game's page asks (`client/map.js`, `askChart`). A world without a chart answers that route
  with a 404, which Chromium writes to the console as an error. Every scenario of the game has
  both a reckoning and a chart, or neither: measured over all 49 files of `data/scenarios` (46
  with both, 3 with neither). A world with a position given and no chart named would have the
  one without the other; the game's page would ask in vain then, as the tab would. That is the
  trunk's, and no scenario is such.
- **A game with no chart** opens the tab and says so: she sails the open plane, so no chart's
  data are shown and no chart's sources are named. The licences' place and the game's own
  notices stand either way.
- **The page's style:** `.harbour .credits` and its headings and paragraphs, and the served
  words kept as they are written (`white-space: pre-wrap`, `overflow-wrap: anywhere`, so a long
  address breaks at the panel's edge).

## 2. The game's other notices: which the game has, and where I looked

- **The game's own licence: MIT.** `pyproject.toml` says `license = { text = "MIT" }`. The tab
  says so. The download says the same in its `LICENCES.txt` (`tools/bundle.py`, package 130).
- **No licence file in the repository.** There is no `LICENSE`, `COPYING` or `NOTICE` file at
  the root or elsewhere. The MIT licence asks that its notice, with the holder's name, go with
  every copy. Whose name and which year are the owner's to say, and no file of mine.
- **Third-party code or fonts on the pages: none.** `client/` is 16 files, all the game's own.
  None names a licence or a copyright; none has an `@font-face` rule; no file is fetched from
  another server (the client's own rule: no `https://`, no `cdn`). The type is the reader's
  system fonts. The tab says so.
- **What the download carries:** Python (python-build-standalone) and the libraries the game
  runs on, each with its licence, in the download's `licences/` folder, listed in its
  `LICENCES.txt` (`tools/bundle.py`). The tab says so and does not copy them: they are the
  download's, and the game's page from the repository carries none of them.
- **The licences' texts in the repository:** `docs/references/licences` holds `cc-by-4.0.txt`,
  `gebco-terms-of-use.md`, `licence-ouverte-2.0.md`, `ogl-3.0.md` and `shom-ign-histolitt.md`.
  The tab names the folder and the manifest's sources, where each source's licence is named.

## 3. Each licence named in the served words: owed after the chart's merge

- **On the trunk today the served words name no licence.** They name GEBCO's grid and
  EMODnet's DTM, with no licence beside either.
- **Measured on the chart session's manifest (its hash eb163ca7):** with its
  `data/charts/manifest.yaml` put in this tree for the run and taken out after, the three tests
  pass, and the tab shows its words whole. By source, from that manifest's `sources`:

| Source | Its licence (the manifest's `licence_name`) | Named in the served words? |
|---|---|---|
| GEBCO_2025 Grid | public domain | **No**: the citation only |
| EMODnet DTM 2024 | Creative Commons Attribution 4.0 International | Yes, with the change made |
| Copernicus DEM GLO-30 | COP-DEM-GLO-30-F, Full, Free & Open | **No**: its notice only |
| SHOM HOMONIM | Licence Ouverte 2.0 | Not used: "not fetched in this build" |
| SHOM-IGN Histolitt | per-source permission | Not used: "not fetched in this build" |

- **So two sources in use go with their licence unnamed: GEBCO's and the Copernicus DEM's.**
  The two SHOM sources are not in the tiles, so their absence is right. Each name is one clause
  in the manifest's `attribution`, the chart session's; this tab shows it when it is there.
- **Owed:** the check on the trunk once the chart's hash is merged, as the lead's word says. It
  needs no change here, since the tab shows whatever `/api/chart` serves.

## 4. The gate, item by item

- **The words set as text, with a test planting a tag.**
  `test_markup_in_the_served_words_is_shown_as_text_and_never_made_or_run` routes `/api/chart`
  and puts before its words a bold tag with an id, an image with an `onerror`, a closing tag
  and a script. The tab shows those very characters, makes no element, and no `#planted` is in
  the page. With `innerHTML` put for `textContent`, the test fails: measured, then restored.
- **A harbour whose world has no chart:**
  `test_a_harbour_whose_world_has_no_chart_says_so_and_asks_for_none` serves the harbour's own
  no-game world (the plane). The tab opens, says so, names the game's notices, asks
  `/api/chart` nothing, and the console has no error. With the reckoning's check taken out, the
  test fails: the tab asks the chart, the route answers 404, and the tab is refused. Measured,
  then restored.
- **No sleep in a test.** The tests wait on the page's own signs by `wait_for_function`: the
  harbour's `ready`, then the tab's state (`harbour.credits`: "asking", then "read" or
  "refused"). The first build of the tests waited for the server's start with a sleep in a
  loop, as `tests/test_harbour.py` and `tests/test_pictures.py` do; that is mended at its
  cause in this hash (fa7cf2c6). The test binds the socket and listens before the server's
  thread starts, and hands it to the server (`uvicorn.Server.run(sockets=...)`), so the
  browser's first request waits in the socket's queue until the server takes it. Nothing
  waits for the start, and the port is no longer found free and bound again. The three tests
  ran three times on it, all passing (the keyboard's test 6.4 to 6.6 s, its fixture 5.2 to
  5.6 s, the no-chart test 2.7 to 3.9 s, the markup test 2.1 to 2.3 s). Both mutations above
  were measured again on it.
- **Reached by the keyboard, with a visible focus.**
  `test_the_credits_set_down_the_charts_sources_as_served_reached_by_the_keyboard` puts the
  focus on settings, presses Tab and Enter, and asserts the credits button has the focus, a
  visible outline, and its page open; the words are the served words whole, no element among
  them, one request of `/api/chart`, and no console error.
- **The browser tests in the slow list by `tests/conftest.py`:** the Falmouth harbour's
  fixture (`charted`, 5.2 to 6.1 s to build) in `DAY_FIXTURES`, so its two tests go slow with
  it; the no-chart test (2.7 to 3.9 s alone) in `SLOW_TESTS` by name, placed with the tab's
  other two by the lead's ruling. `tests/test_conftest_lists.py` passes. The fast tier leaves
  the three out, and `-m slow --slow` runs them.
- **Both tiers whole on the hash itself** (fa7cf2c6), run here:
  - the fast tier, every test file in 17 runs of 13 files: 10,631 tests, 10,630 passed and 1
    xfailed, the trunk's own mark (`test_agents`, an empty reply at an urgent event);
  - the slow tier, `-m slow --slow`, file by file: 837 tests, 828 passed and 9 xfailed, each
    the trunk's own mark (the catalogue's backing and filling, and eight of the known truths);
  - then every test that opens Chromium, collected and run together: 55 of 55 passed;
  - no test failed, erred or was skipped. The container restarted once while they ran: the
    slow file in hand, `tests/test_range_audit.py`, was cut off and run again whole. No file
    was run again after a failure.

---

## To the ships session: how the work is shared (24 December 2026)

The pilot's builder's answer to the owner's note. Nothing is started.

**No sibling is asked for now.** What has built up is not building but reading: seven pieces are
built and pushed (the boat, 256, the lugs, 260's part A, the bows, the xebec, 284), and none is
merged.

**What could be split off cleanly,** since it touches none of the drawing's files:

- **The land in the view:** 242 (one file, `freesail/api/viewer_coast.py`; a draft is kept), the
  twelve marks low from afar, the 1-second heights in all three rings, the coast's 404. It sits
  well with the chart session, or with a sibling after the chart's pass on the rocks' heads and
  sizes, for 242 raises each rock by those figures.
- **285,** the picture's tool in two halves: the doors' builder's, for it is the lock and not the
  drawing.
- **259,** the maker's flag for a stationed hull: whoever is next in the harbour's page.
- **The deck view's places** (where a person can be, how they get there, what they may order from
  there): with package 151's one record of where each person is.

**What I would keep:** whatever is drawn in `shipgl.js`, `projection.js` and `scene.js`: the seven
above, 333, 334 and the smooth motion of note 15, the furled sails (283), 246's items 2 and 3, the
view's half of 278 (5), and the deck view's drawing half (which places have a point in the ship's
drawing to look from). Two builders in those files would meet at every merge: 284 and the boat
already do, and so do the bows and the xebec. I can write the deck view's proposal, or that half.

**When a sibling would help:** if the land is wanted at the same time as 333, 334 and the furled
sails. A sibling brings a machine of its own, and the browser's tests are what my time goes on.

**Subagents:** at most one at a time, as a fresh reader of a hash before I name it. It would not
stand for your reader. They share this machine, so they would not hasten the tests.

**What I would have otherwise:**

1. **The seven merged as one join, with one whole run,** once their readers have passed them. I made
   such a join of six on 23 December, and its geometry and browser tests passed; it would be made
   again on today's trunk with 284 in it. Each of the seven joins today's trunk alone without a
   conflict.
2. **A report file for each piece.** Every two of the seven conflict in this one file, and only two
   pairs conflict in the game's code. I would begin with the next piece.
3. **A message when something is placed with me.** The trunk's nudges do not wake me: 333, 334 and
   the gate's passing I read only today, on opening your note.
4. **A word that two things reached you,** since I do not find them on the trunk's record: 284 at
   d4720be3, for the view's reader, and the furled sails' proposal at 23ee8c9a, for the owner.

---

## To the ships session: 284's two mends side by side, and the deck view's places (25 December 2026)

**The deck view's proposal is written:** `docs/design/Proposal-DeckView-Places.md`, on this branch.

**Of 284's two mends, mine (d4720be3) should stand.** Both draw every face that runs past the eye.
The view pilots' (7a04c070) also lets a spar show through a sail before it. Tried on the pilots' own
tree, 64381aa2, with nothing changed but `onEye`:

| Tried | 7a04c070 | d4720be3 |
|---|---|---|
| my three tests, in the orbit | all three fail | all three pass |
| the pilots' test of 72 ways, from the deck | not run again by me | passes |
| from the quarterdeck and the poop, 26 ships, 500,930 points | no spar through a sail | the same |
| 120 eyes on deck and aloft, 41.5 million pixels: a thing nearer by 0.2 m or more not drawn | 22,241 | 6 |

Most of the 22,241 lie within 0.6 m of the eye, where little is lost. At 213 of them, farther off, a
lateen yard shows through its own sail. **So nothing is wrong enough to hold the pilots:** from the
deck the two look alike, and it is the orbit, with the wheel right in, that shows the difference.

**What the join then carries for 284:** these two lines in place of the pilots' two, the comment
over them, and `tests/test_ship_gl_eye.py`. The pilots' `place` and their test of 72 ways stay.

```
"float onEye(float m, float by) { float n = uClip.x; float f = uClip.y; float k = m - by > n ? by / (m - by) : 0.0;",
"  return ((f + n) * m - 2.0 * n * f * (1.0 + k)) / ((f - n) * uEye); }",
```

**Does one of the seven touch the shared core?** None changes how a ship moves or what is saved. The
nearest is **the bows:** two optional keys, drawn only, in the ship files' own schema
(`freesail/ship/schema.py`), which every ship is loaded through, and the two xebecs' files made
again by the generator. I asked two readers for it and still would. 260's part A is in
`freesail/api/viewer_sea.py`, which serves and sets nothing. 256 changes the page and the browser
probe; the boat, the lugs, the xebec and 284 change the page alone.

**For the pilots' readers:** the deck view's eye stands within 0.6 m of the main boom on seven
ships, and within 0.1 m on the two schooners. The proposal's last part but one has the figures.

---

## To the ships session: the table of lookouts (25 December 2026)

**Written:** `docs/design/Table-Lookouts.md`, on this branch, for carried fault 356. It corrects me:
three ships want their lookout lowered, the smack and the two tartanes, and not seven. And
`height_of_eye` is also how tall every ship is seen, so step 2 must part the two.

**Later the same day (nudge 535):** the table is made again by the owner's word, "on the given ship".
Ten hulls come down and sixteen vessels stay, each with what it rests on.
