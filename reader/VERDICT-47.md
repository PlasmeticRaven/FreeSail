# VERDICT-47: 0d73ec92 (`claude/ships-own-pace`): the roll at her own pace, and another ship's smoke

**PASS on 0d73ec92ef28789d326c2acfe49715daa8290354. No must.** Read 1 January 2027, on Python 3.11.18 and headless Chromium on Linux, beside the trunk at 093ee7da0.

**For the owner: the jitter is gone, at 1x, in every view.** In the owner's calm the frigate went over and back in 0.7 to 1.8 seconds on the page; now it is 8 to 10, and her own roll is 8.2. Two things remain to choose about or know: her rise and fall still keeps time with the short waves (small), and at 10x and 60x she still rolls ten and sixty times as fast.

## 1. The lead's bar (MEASURED: an hour of game time, three draws of the sea)
Four ships, thirteen seas and headings with the engine's own wave periods: **43 of 52 within a tenth in both pace and size.** The frigate, seconds over and back, and degrees:

| Sea | Engine's size | Now | Trunk |
|---|---|---|---|
| calm, swell abeam | 0.68 | 8.2 s, 0.68 | 3.1 s, 0.68 |
| calm, swell astern, ripples abeam | 0.20 | 8.2 s, 0.20 | 1.1 s, 0.20 |
| wind sea 0.5 m, abeam | 1.21 | 8.2 s, 1.21 | 2.5 s, 1.19 |
| wind sea 1 m, abeam | 2.74 | 8.2 s, 2.75 | 3.8 s, 2.75 |
| 1.5 m and swell 1.2 m, abeam | 5.13 | 8.2 s, 5.15 | 4.6 s, 5.14 |
| gale, abeam | 22.97 | 8.1-8.5 s, 23.2-24.1 | 6.8-7.4 s, 22.8 |

The seventy-four (9.8 s), the brig (7.1) and the cutter (4.4) hold the same way, and so does a ship in sight.

**The nine outside:**
- Eight are pace alone, with waves longer than her own roll: the 12 s swell under all four ships (11.4 to 11.7 s), and the cutter in a gale on three headings and in a 7 s swell (4.7 to 7.8 s).
- One is size: the seventy-four in a gale abeam, one draw of three 13% under the engine over the hour (16.4 for 19.0). Her pace there is right. Where the waves are near her own period the two parts of her roll sometimes work against each other.

**Is going with a longer wave right?** I judge so: a ship on a wave long beside her period lies to its slope and comes and goes with it. The eye sees her and the water agree.

## 2. The owner's words as the test: anything left that jitters at 1x?
MEASURED at the page itself, frame by frame, the calm laid on with the ripples abeam, 26 seconds a view:

| View | Her roll now | Trunk |
|---|---|---|
| the view it opens in | 9.5 s | 0.7 s |
| fixed view | 8.7 s | 1.6 s |
| bearing held | 8.7 s | 1.7 s |
| from the deck | 9.7 s | 0.8 s |
| from the deck, the glass | 8.3 s | 1.8 s |
| the plain drawing | not drawn | not drawn |

The fastest she moves is a quarter of a degree a second, where it was 1.5 to 1.8. The cutter in sight: 4.6 to 4.9 s, where it was 1.7 to 2.5. Masts, guns and the deck's eye move with the hull and with nothing of their own. The horizon is held level.

**Left: her rise and fall.** It still goes with each wave at the wave's pace, as on the trunk: in the calm 3 centimetres every 3 seconds; in a 1 m sea ahead 23 centimetres every 2.7 seconds for the frigate, 63 for the cutter. So yes, in this one thing a ship still follows waves shorter than herself. In the calm I do not think it can be seen; in a 1 m sea it may be.

## 3. Her pitch
It is not drawn, on this hash or the trunk (`client/scene.js:91`), so it can show no such fault. What is drawn in its place is the rise and fall above, which is the same fault in kind and much smaller.

## 4. The same on every page (MEASURED)
Two pages on one game, one opened afresh, and one opened after six seconds' play: the same roll to the fifth place, ours and the cutter's. A save opened begins mid-swing, where she was, within a hundredth (0.220 degrees for 0.223).

## 5. The guns
The gun's moment is still the engine's; nothing goes back from the page (READ). Of 2,800 rounds on a named roll over seven seas, every one the page placed leaves as she passes level going the way named, none the wrong way. The wait is longer in short seas: 4.3 s at the mean for 2.4, the longest 12.3. In a lull some find no such roll and are drawn at their own second, wherever she is in a small swing: 30 in 400 for the frigate in ordinary seas, where the trunk had 0 to 14.

## 6. Fault 333 (MEASURED at the page, she and we rolling up to 19 degrees, she 320 m off)
**Her smoke, her flash and her lanterns stand where her own hull puts them, to the millimetre,** in the view it opens in, the fixed view, from the deck and through the glass, at seven or eight looks over 12 seconds (the flash not in the fixed view). On the trunk each stood up to 24 to 27 m off. What I laid on was her gun and her signal put into the page's own snapshot, not a consort ordered to fire.
- A boat of ours under oars draws no view at all (VERDICT-42), so there is nothing of a boat's to see.
- Ours stay with us in roll. **Edge, as on the trunk:** our own smoke, flash and lanterns leave out our rise and fall in the views that draw it: a metre out in my sea, and up to four in a gale.

## 7. The models' picture
Drawn by the same code and changed with it. At one moment the picture and the owner's page have the same roll to four places (-0.473). Fault 278's other half, the side and distance she is seen from, is not touched.

## 8. Tests and plants (TRIED)
The seaway, every `test_ship_gl*.py`, the pictures, the painter, the page's and the id-leak doors: **453 passed, 1 skipped**, slow in (a pace test that will not run beside workers; alone it passed). Fourteen faults planted in a scratch copy, **eleven caught**: every wave followed as before; what she does not follow lost; her pace a fifth slow; every ship in step; her phase told from the game's start; each page its own swing; a wave overtaken slowly; her runs cut short; another's smoke without her roll, and without ours; another's signals without ours.

**Three not caught, and worth a test each, though what they guard is right today (I measured all three above):**
- another ship's gun flash placed without our roll (`client/scene.js`, `othersFlashes`): the new test counts the flash and does not ask where it is;
- the model's picture drawn without her roll (`client/painter.js`);
- the page drawing her hull without her roll (`client/app.js`, `besides.heel`): eight files of the view, 137 tests, all green with her hull drawn as if she never rolled. I did not try it against every file.

## What the owner will see at ten-fold and sixty-fold (MEASURED, the frigate, by the wall's clock)
- **1x:** over and back in 8.7 seconds. Steady.
- **10x:** in 0.84 seconds. Quick, but one can follow it; still too quick to look like a ship.
- **60x:** in 0.19 seconds or less, faster than the pictures come. It will look like shaking, whatever is done at 1x.

**My recommendation, one line:** above four-fold, hold her roll at its four-fold pace (about two seconds for the frigate), and let everything else keep the game's time.

## EDGES (hold nothing)
- Followed from another ship's deck, a ship changes her swing: a ship in sight swings by her own key, the followed one always by the same number, so there is one jump as the view goes aboard her.
- In the view it opens in at anchor, the eye goes round to her other side as her lee side changes: one jump of some 160 degrees in 26 seconds, on both trees.

**Not checked:** the owner's own save (the calm is made from its figures), Windows, other browsers, `tests/test_harbour.py`'s browser tests, a fight played through, a boat in tow.

Probes: `reader/probes/p49/`.

## ADDED, 1 January 2027: cac17c25 (one commit above)

**PASS on cac17c25f7d9dca10d71c4da62cf53c2b6f0e48b.** Python 3.11.18, Linux, Chromium.

- **The three plants again, each alone (TRIED):** another's flash without our roll, the model's picture without her roll, the page without her roll. Each turns its own test red and neither of the others.
- **The line in `client/painter.js` changes nothing drawn (TRIED):** three identical requests drawn by 0d73ec92's client and this one gave the same pictures, byte for byte. **Nothing more goes to a model (READ):** the line writes to the picture's record; the server keeps that apart from the picture, takes one thing from it for a model's words (which ships are in the frame, as before), and nothing but the tests reads the rest.
- **The three files whole, slow in, two workers:** 115 passed, 1 skipped (the pace test that will not run beside workers).

**EDGE:** the model's picture's test believes the record. With the picture drawn without her roll and the record still saying the rolled heel (`client/painter.js:581`), it stays green. The page's own test watches the drawing itself and would not be fooled so.
