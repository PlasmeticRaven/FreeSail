# Verdict 41: the new view as the default (f508a86d)

One commit above d7944c93. Python 3.11.18, Linux, four cores, no graphics card. Read by rule 10.

**PASS for f508a86d.** No must. The slowed clock is real, its cause is older than this commit, and I advise no mend of it today.

## The ordinary road, played at the page

- **The first start, no settings file** (TRIED, looked at): she is drawn in the round from off her lee side, with "Drag to turn the view round her and tilt it, the wheel to come nearer or go farther, a double-click for her lee side again." below, and "from the deck" among the buttons.
- **No WebGL** (TRIED, looked at): the plain drawing, and above it "This browser cannot draw the new view of the ship, so she is drawn more plainly." The new view's three buttons are gone. An order is taken and said, the view turns by its key, the chart is drawn, and the page raises no error.
- **The settings file** (TRIED, `opens.py`):

| The file | The page opens in |
|---|---|
| none; one of before with nothing of the view; `new_view: true` | the new view |
| one of before with the light and the sea off | the new view; the two are still read as off |
| `new_view: false` | the plain drawing, no notice; with no WebGL either, the same |
| `new_view: 'no'` | refused in words, as the other boxes are; the page opens in the new view |

## 1. One fact, or two

**Two, on purpose, and the words say so.** The page goes by the settings' box (`view.new_view`), read by one road, with the address before it. A model's picture goes by the server's `--picture`, now `orbit` unless told otherwise. Unticking the box does not change a model's picture; its hint speaks of "the game's page" alone.

**A model's picture IS changed for a seated model that asked for nothing** (TRIED). A bare `ship_view()`:

| | Before | Now |
|---|---|---|
| what it is of | her, from off her lee side | what is seen from where the model stands |
| its size | 960 by 720 | 1280 by 720 |
| how long it holds the game's lock, on two cores here | 0.2 s | 1.6 to 1.8 s |
| on one core | 0.2 s | 2.0 to 2.6 s |

The first of each takes one to two seconds more, for the browser to start. The order's description covers both, and says which it is. It follows the owner's "From the deck as default". `--picture plain` has it as before.

## 2. The seven test files

READ, each change. Where a test opened the page for the plain drawing it now says `?view=plain`; where it said `?view=svg`, a word the page never knew, the same. The two of the old default hold the new one, and the plain one by the address and by the key as well. The settings' box has a test of its own. Nothing is let through that was held. TRIED: the six files of the page whole, slow ones in: passed. `test_picture_gl.py` and `test_settings.py`, whole, slow ones in: passed.

## 5. The slowed clock

**The page holds up nothing by a lock. It takes the processor, and the clock then loses the seconds** (TRIED, `clock.py`: a real server and a real browser on the same cores).

| Cores, speed | The page plain | The page as it now opens |
|---|---|---|
| one, 1x | 0.9 a second | 1.0 |
| one, 10x | 8.0 | 6.0 |
| two, 60x | 40.0 | 35.7, 39.8 and 43.7 in three runs |

- At 1x nothing is lost, even on one core. On two cores the difference is within what one run differs from another.
- **Even with no page open the clock keeps about 41 of 60.** Why: the clock's thread (`freesail/ui/console.py`, `_clock_thread`) counts each round as a tenth of a second and then sleeps a tenth, however long the round took. Whatever slows a round is lost for good.
- **The picture dropping drawings first** I tried in the page, by a rest after each slow frame. It gained nothing: on such a machine nearly every drawing is one for a snapshot come from the game, and not the page's own.
- **The mend that works is in the clock:** count the time that passed since the last round (I held it to half a second at most), in place of the fixed tenth. Four lines. With it, on two cores at 60x, 55.8 of 60; on one core at 10x, 7.3 for 6.0. **Not for today:** it makes every game on every machine run faster than it does now at the same setting, and wants its own tests and reading.

## Edge

- `smack-falmouth` opens with a merchant brig of the sea's traffic four metres from us, and the new view shows it: her hull across ours and her sails filling the picture. In ten minutes she is a cable off. The place is the game's, and this commit does not touch it; the plain drawing never showed her. The lookout says "distant a cable".

## Not checked

Windows; a machine with a graphics card; the harbour's box clicked by hand (the builder's test keeps it through the file).

The probes are in `reader/probes/p43`.
