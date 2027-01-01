# VERDICT-64: 978512ee, the boat's view's successor

`claude/ships-boat-look`, the one commit above 8d06fb8c (my VERDICT-58). 1 January 2027, Python 3.11.18, Linux, Chromium.

**PASS on 978512eeb5f1aafb4a1aab2120e3a6bd72d736b0.** No must, no should.

## 1. The must of VERDICT-58: mended (TRIED)
My own scene, the orders typed in the page's box with the clock held; the length of the hull on the canvas beside the hull the page names:

| | 8d06fb8c | here |
|---|---|---|
| into the launch | the frigate, 52 m, under the launch's name | the launch, 9.4 m |
| back aboard | the launch, 9.4 m, under the frigate's | the frigate, 52 m |
| in and out again | the same two | right both times |

- **From the deck, held:** now from the launch's stern sheets, her thwarts ahead of the eye, and not under a frigate's bottom; back, from the frigate's quarterdeck.
- **Three orders as fast as they can be typed** (in, out, in): the launch.
- **Back aboard on the last tick before a hold:** the frigate, and the quarterdeck.
- **`follow` with the clock held, from the deck:** six hulls one after another without going home between, then three at once, then a minute on, then home: the right hull each time. No page error in any.

## 2. Carried fault 611: mended (TRIED, but for the last)
The words of his place and the eye, side by side:
- **Back from the boat:** "on the quarterdeck", and the eye there. `go to the galley` has the forecastle's view as before, and `go to the quarterdeck` brings him aft.
- **A save of the parent's made in that state,** by its checkpoint and by its journal: the quarterdeck, and so a minute on.
- **Visiting another ship by the boat's errand:** her quarterdeck; her galley has her forecastle's view.
- **Below:** no view, as before.
- **Home again by the errand** sets him on the same "deck" (`dealings._aboard_again`), which the rule turns. READ.
- `stands.where` now says of "deck" what `hearing.spot_of` says, in the same one line. A station's model is given its eye by the same road (`tools.py:1778`).

## 3. Another ship's boat's oars (TRIED, by day and at eleven at night)
Served at 100, 900 and 1,400 metres with her lines; neither at 1,600 or 2,500.

## 4. The tests
- **The new ones on the parent's game:** four tests chosen, four red: the two held clocks, the quarterdeck after the boat, the oars by distance.
- **Run here:** every browser test of the new view (`test_ship_gl*`), the pictures, the deck's places and the viewer's action, which the commit says were mostly not run again on it: 484 passed, none red, a few skipped, the last dozen or two still running as I write.

**My three edges of VERDICT-58 stand,** as the commit says: hoisted in she is in sight for up to a minute more, a boat just manned does not see her ship till the next, and the oars are drawn in one pose.

**Not checked:** other browsers; a graphics card; the whole suite.

Probes: `reader/probes/p65/`.
