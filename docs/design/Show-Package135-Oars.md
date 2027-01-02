# The oars and the sweeps that move: for the owner's eye (package 135)

*2 January 2027. Branch `claude/pkg-135-oars`, from the trunk. Your words: "do the sweeps move at all? If
not, they should be animated for ships and boats eventually" (V-g101). Nothing is merged and no hash is
named. Four taste calls are yours, in part 2.*

**They move now.** A boat's oars and a ship's own sweeps are pulled by one stroke: catch, pull, feather,
return. It runs on the game's clock. You see it on your own ship, in your boat and on every ship near
enough for her sweeps to be counted. Nothing that moves a ship or a boat was touched.

**Nothing is asked of you about GitHub's run.** All its tests passed but the time of a model's first picture, 10.46 s
against ten; you had already ruled that the ten may have exceptions (V-g90), and the mended test comes in at the join.

## 1. Pictures

**The brig at her sweeps in a calm, a swell still running** (two strokes, in true time):

![The brig swept](pictures/package135-oars/moving-brig.webp)

**The frigate's first cutter, the men giving way:**

![The cutter pulled](pictures/package135-oars/moving-boat.webp)

**Another ship: a Spanish privateer xebec, 510 metres off, through the glass from the brig's deck:**

![The xebec at her sweeps](pictures/package135-oars/moving-other.webp)

**Old beside new,** each pair at one moment. The trunk drew no sweeps, and a boat's oars as still lines:

![The trunk and the new, side by side](pictures/package135-oars/old-new.webp)

**What is drawn is what is true.** Held out level when the men lie on them; only as many pulling as are
manned; none when they are laid in:

![Lying on them, and half of them manned](pictures/package135-oars/states.webp)

Six moments of one stroke: [the brig](pictures/package135-oars/strip-brig.webp),
[the xebec](pictures/package135-oars/strip-xebec.webp), [the cutter](pictures/package135-oars/strip-boat.webp),
[the other ship](pictures/package135-oars/strip-other.webp).

Each picture is of a game really played, but one: in "eight of sixteen manned" I set the number by hand.

## 2. Your taste calls

My pick is the first in each, and is what is built.

**A. How fast is the stroke?** Left to right: my pick, slower, faster.

- Sweeps: **16** strokes a minute, 11, or 23.
- Oars: **28**, 21, or 36.

![The pace of the sweeps](pictures/package135-oars/taste-pace-sweeps.webp)
![The pace of the oars](pictures/package135-oars/taste-pace-oars.webp)

**B. How deep does the blade go?** My pick just covers it. Shallower, you see more of the blade at work.

![The depth of the blade](pictures/package135-oars/taste-depth.webp)

**C. How large are the blades?** My pick, half as broad again, or slender.

![The size of the blades](pictures/package135-oars/taste-blade.webp)

**D. What colour is the wood?** My pick is plain ash, which shows against the sea. Dark is nearer her spars.

![The colour of the wood](pictures/package135-oars/taste-wood.webp)

Each of the four is a figure or two to change.

## 3. What is judged, and not sourced

- The stroke's pace, its reach fore and aft, its depth, and the blades' size. No source at hand gives them.
- The sweeps' length: 27 to 32 feet on the brig and the xebec, 39 on the frigate, 20 on the cutter.
  Röding's 30 to 45 feet for frigates and privateers, in the sweeps' report, is the nearest to a source.
- **Where the sweeps come out.** One between each pair of guns, nearest amidships (Steel), through a small
  port drawn only while the sweep is out.
  - On the brig this falls within three inches of seven of the eight ports her own sheet has. The foremost
    is some sixteen inches off.
  - The cutter's sheet has her ports where her file now has guns, so hers are spaced clear of the guns.
  - The privateer schooner, the topsail schooner and the tartane have theirs spaced evenly, clear of their
    guns.
  - The lugger has no gun ports. Hers go over the rail where it is low, and through the side where it is high.
- Which are manned when some are not: those amidships, as many a side.

## 4. What to try

The scenario is a calm with a swell, your brig, and the xebec a quarter of a mile off:

```bash
py -m freesail.ui.server --scenario docs/design/pictures/package135-oars/calm.yaml
```

Type these in turn. I played them all on this scenario.

1. `speed 60` for a quarter of a minute, then `speed 1`: the xebec has her sweeps out, on your larboard
   quarter. Look at her from the deck, with the glass.
2. `sweep her`. In three or four minutes of the game yours are out and pulling.
3. `easy all`, then `lie on your sweeps`, then `give way`.
4. `speed 10`: the stroke goes ten times as fast.
5. `in sweeps`, and when they are in, `go to the boat`, `give way`, `easy all`, `lie on your oars`, `boat your oars`.

## 5. What it costs

By software, with no card, the trunk and this turn about, twice each:

| | The trunk | This |
|---|---|---|
| A frame, the brig at her sweeps (1280 by 800) | 164 and 161 ms | 165 and 161 ms |
| A frame, the boat pulled | 207 and 200 ms | 205 and 195 ms |
| Of that, the page's own work | 2 ms | 3 ms |
| A model's picture of the brig, the first | 1.9 and 1.8 s | 2.3 and 2.1 s |
| A model's picture of the brig, those after | 0.47 and 0.44 s | 0.44 and 0.42 s |

So a frame costs the same. The first picture on a fresh page took some 0.3 s longer for the brig, and up
to 0.1 s for the boat.

**The limit that GitHub's run broke.** It times five pictures from the frigate's deck, a brig in sight and no
sweeps out. Only the first is near ten seconds: for it the painter starts its browser.

| The first picture from the deck | |
|---|---|
| GitHub, this branch | **10.46 s**, over the limit |
| GitHub, `claude/ships-rooms-glass` the same day, with none of this work in it | **10.24 s**, over the limit |
| Here, the trunk, three times | 6.22, 5.48 and 5.98 s |
| Here, this branch, turn about with it | 5.45, 4.84 and 5.36 s |

The first picture was at the limit on GitHub's machines before this came. By the mended test
(`claude/ships-rooms-glass`) it may take thirty seconds, and each after it ten; these times are within both.
The four pictures after it took 3.5 to 6.1 s there.

## 6. What is left, or wrong

- **GitHub's run stands as red** on the time of that first picture, by the test as it was. It was not run again: the
  ships session has the mended test, and this branch takes it in when it joins.
- **No men are drawn,** at the sweeps or in the boat. The brief has the men in a boat going with their oars,
  but the view draws no man in a boat today, so there was nobody to move.
- **With the clock very fast the stroke is a flicker.** At 60 times, a sweep makes 16 strokes a second.
  Somewhere past 30 times, the blades may seem to stand still or go backwards.
- **A change of order shows at once.** From `give way` to `easy all` the blades go straight to their new
  place in the stroke. Nothing is remembered from one picture to the next, so that the page and a model's
  picture always agree.
- **In the plain view they move only as each new moment comes from the game,** not between.
- **Far off in a trough, the blades can reach a little below the ship's own waterline.** They meet the
  water where it really is; a hull is cut off at the sea's mean level, as it was before this work.
- **Rolled far over,** the blades on her high side miss the water. A sweep can only be lowered so far.

For the ships session:

- Besides `client/oars.js` and the oars' part of `projection.js`, I changed a few lines each in `shipgl.js`,
  `scene.js`, `app.js`, `style.css`, `index.html` and `painter.html`, and added one name to the scripts' list in
  `tests/test_ship_gl_depth.py` and in `tools/measuring/rigged_frames.py`. Nothing new is served.
- Tests: the new file, and the files of what I changed, with their slow tests, pass here, but for one. That
  one is on the trunk too: `test_a_page_slow_to_draw_keeps_to_the_present` (WebGL) measures time, and sits at
  the edge of its limit on a machine with no card. It failed once here with other tests running beside it. Run
  alone, this branch passed it three times in three, and the trunk failed it twice in three.
- `tests/test_picture_told.py` now runs from the client's own folder, since `projection.js` needs the new file
  beside it. What it checks is as it was.
- I could not answer your message: this session is refused messages to a session on the owner's own
  computer. Your condition is kept: `freesail/` is not touched at all.
- Seen, and not touched: the orbit's sea works out its depth "so that a crest hides what lies below it"
  (`shipgl.js`, `ORBIT_SEA_FS`), but it is drawn with the writing of depth switched off.
