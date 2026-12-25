# The reader's twenty-second verdict: the view pilots' mend (8e9a2144)

Read and run on the stage 843457a5 (tree d8a07ebd), **on Python 3.11.18**, in a scratch environment with the project's pinned test tools. OBSERVED unless I say READ or INFERRED. No real agent program was started, and no model called.

**PASS WITH FINDINGS: no must, one should, three mays.** M1, M3, M4 and both shoulds of my twenty-first are closed. M2 is not on this stage, and closes when the outside door's mend is beside it: I tried the two together.

| of the twenty-first | now |
|---|---|
| M1, the refusal confirms a guess | **closed** |
| M2, a name with an accent | open here, by design; **closed with 10710904** |
| M3, the description promises what most games refuse | **closed** (see the should) |
| M4, the book's call opens another picture | **closed** |
| S1, the leak's test did not compare the refusals | **closed** |
| S2, `facing="nan"` | **closed**: the words of any other wrong facing |

## M1, at every door

I asked for a ship in sight whose name the deck has not had, in 14 spellings of her name and her id, and for a name of no ship in the same shape. I compared the words, the readings and whether there was a picture:

- under `orbit`, `webgl`, `plain` and no painter;
- as captain, officer, master, lookout, passenger, watcher and director;
- by seven ways of asking (from the deck or not, with a glass, a wrong glass, a facing, a wrong facing);
- with the captain on deck, and again in the cabin.

With the accented names below, that is **7,056 comparisons. No plain name differed.** "The sail" and her key still give the picture.

## A name with an accent, here and with the other mend

| | here | with 10710904 |
|---|---|---|
| `focused_on` "Flŷ", "ﬂy" (one joined letter), "Ｆｌｙ" (wide letters), "shíp-1" | the picture, "looking at a sail" | refused, as a name of no ship is |
| the same names under `plain`, `webgl`, no painter | refused, as a name of no ship is | the same |
| "take a bearing of Flŷ" | "A sail bore SE …" | "Flŷ is not in sight …" |

With both in one tree, all 7,056 comparisons are alike, the accented ones too. The two go together without a conflict.

## The words now served with a picture

Four ships in sight, at 95, 130, 202 and 275 degrees, and two the lookout has not: a frigate sixty miles off, and a ship forty miles off with the land between.

- "Of the 4 other ships in sight, 1 is in the picture; 1 lies that way and cannot be made out in it, so far off. Others lie 121 degrees from the bow to starboard, 165 degrees from the bow to larboard."
- **The count is the lookout's own.** The two it has not seen are not counted and not placed.
- **No name, kind or nation is said,** and nothing tells one ship from another.
- **The bearings are to a degree.** That is finer than the lookout's own line ("bearing SE"), and no finer than the game gives for the asking: "The bearing of the sail: SE (132°)". The ships in question are all ones the station can ask it of. I count it as earned.

## SHOULD

**S1. The clause that closes M3 can be lost unseen.** With it taken out of the description, the 42 tests of pictures and painters pass. One line would hold it. (My other four plants were caught.)

## MAY

1. The clause says the three words are answered "only in a game started to draw its pictures from the new view". `--picture webgl` is also called the new view, in the launcher's own help, and refuses them. Nor can a model know how its game was started. "In many games these are refused, in words; ask once, and you will know" would serve it better.
2. In the book, a name with an apostrophe breaks the call: `focused_on='the King's Own'` (READ).
3. The mays of the twenty-first about "a place to stand" from the deck, `glass` with no `from_deck`, and the boat's "readings … instead" stand as they were.

## The cost at a seating

`ship_view`'s description and its words: 630 characters before the pilots, 1,513 when I last read, **1,662 now**. I put that at some 415 tokens, about 260 more than before the pilots, for every model at a door that carries pictures. (INFERRED from four characters to a token.)

## Planted faults, in copies

| planted | |
|---|---|
| the old refusal put back | caught |
| the hidden name let through to the lookout | caught |
| the book's call by `facing` alone | caught |
| a facing that is no number let through | caught |
| the description's clause taken out | **not caught** (S1) |

## Tests run on the stage, Python 3.11

`test_picture_gl`, `test_pictures`, `test_painter`, `test_server`, whole: **105 passed**, none failed.

## The probe of M1

```python
# w: the frigate off Cartagena; the French brig "Fly" six miles off, made out as "a sail"
for painter in (Painter(canvas=kept, gl=True, orbit=ORBIT), Painter(canvas=kept, gl=True),
                Painter(canvas=kept), None):
    pictures.set_painter(w, painter)
    for station in STATIONS:
        for way in WAYS:                      # {"from_deck": "yes"}, {}, {"glass": "low"}, ...
            for name in SPELLINGS:            # "Fly", "the Fly", "ship-1", "Flŷ", ...
                nobody = same_shape(name)     # "Zqx", "the Zqx", "ship-9", "Zqŷ", ...
                a = tools.call(w, station, "ship_view", {**way, "focused_on": name})
                b = tools.call(w, station, "ship_view", {**way, "focused_on": nobody})
                assert words(a).replace(name, "@") == words(b).replace(nobody, "@")
                assert readings(a) == readings(b) and has_picture(a) == has_picture(b)
```

## Not checked

- Whether "in the picture" is true of what is drawn: the other reader's. In my seven pictures the count agreed with the page's own record of what it drew.
- More ships in sight than are drawn, a ship hidden by our own side, night and fog.
- The real bridge program and API service; I used the tools they call.
- The whole suite.
