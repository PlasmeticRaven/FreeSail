# VERDICT 73: the frigate's view trial, steps 1 to 3, f8a8983131b59cb37de12bdd6b9f10662f0fd3aa

**NOT YET, by one must. It is in the model's picture alone; the player's page is right.**

Read whole against 76071352c, on Python 3.11.18, with the cloud machine's Chromium, and for the times
also with the headless browser "as downloaded".

## The must

**In a model's picture her wake is not the way she has come.** TRIED and READ. Each picture makes a
new scene and so a new road (`client/scene.js`, `waterIn`), and a new road is laid straight for 340 m
by the heading, leeway and speed of that instant (`client/water.js`, `begun`). The plan says "It lies
along the way she has really come: it bends when she turns". In 20 knots, plain sail, `wear ship`, the
far end of her road in metres (ahead, to starboard of her middle):

| | The page that watched her | A road begun at that tick, as a picture's is |
|---|---|---|
| steady | -320, -2 | -320, -2 |
| 40 s into the wear | -240, +192 | -317, +42 |
| 80 s | -59, +255 | -314, +60 |
| 120 s | -145, +209 | -318, +39 |

The painter's own picture a minute into a wear, her head 72 degrees round, has the straight wake. The
trunk drew none. The page has the same fault only when it is opened or reloaded just after a turn.
A mend, in words: hand the painter what the page would have kept (heading and way every few seconds of
the last two minutes, in metres about herself), or draw no road where it is not known.

## The lead's four questions

1. **Is anything drawn that is not true of her, or not earned?** But for the must, nothing found.
   TRIED beside the trunk: close hauled, before the wind, at rest, in 45 knots, by night, topgallant
   masts struck, main shrouds and a backstay parted (the gang is gone and its stubs left; the rest
   stands), guns run out (sea seen through the quarterdeck ports, the deck through the gun deck's),
   at anchor, and from her boat. A strange frigate at 100, 310, 400, 1,450 and 1,600 m, ports open and
   shut: her two aftermost ports stay dark, shut ports stay shut. What is newly served of a stranger is
   her file's channels and walls, the same for every ship of the class; her parted lines were served
   within 1,500 m before, and are drawn now as thin as they are. I find no state told that an eye with
   that glass would not have.
2. **The 1.5 s limit: the deck's picture was never under it.** READ, old beside new: the test
   `test_the_picture_is_drawn_within_its_budget` is the same to the letter on both trees. It asks for
   the fixed picture from off her at three bearings, by a painter that is given neither the orbit nor a
   place on deck. No other test on either tree holds a time for the deck's picture but the painter's
   10 s wait. So nothing a test protected is given up. But the deck's is the picture a model gets
   unless it asks for another, and it has no limit of its own: **whether V-g28's 1.5 s was meant for
   it is for the owner.** TRIED, the page's own milliseconds, median of five bearings (two rounds for
   the deck), and the dearest bearing:

   | | Trunk | This hash |
   |---|---|---|
   | as downloaded: from off her | 1,442 | 1,416 |
   | as downloaded: deck | 1,442 and 1,549 | 1,644 and 1,588 |
   | as downloaded: deck, looking to larboard | 1,740 and 1,946 | 2,980 and 3,135 |
   | the cloud's browser: from off her | 1,018 and 1,253 | 505 and 485 |
   | the cloud's browser: deck | 1,082 to 1,185 | 566 to 672 |

   The deck was already at or over 1.5 s on the trunk. It is a little dearer at most bearings and half
   as dear again or more at the worst. The limit's own test passes on both trees with both browsers.
   Without the sky's light, as downloaded, the same hash's deck takes 1,179 at the median for 1,619
   with it, and about 1,870 to larboard for 2,978 and 3,362. So the sky is most of what the deck gained.
3. **The browser's tests.** TRIED, `--slow`, two workers, this machine having a browser. The eighteen changed or new
   test files with `test_coast_in_sight.py`: 2,925 passed, none failed, one skipped for being a pace
   test, which I then ran alone: passed. Then `test_painter`, `test_pictures`, `test_page_keys`,
   `test_page_present`, `test_harbour`, `test_ship_gl_boat`, `_rounds` and `_scene`: 146 passed, none
   skipped. Files that name a browser and that I did not run: `test_browser_probe`,
   `test_browser_skips`, `test_clock_fault`, `test_known_truths`, `test_page_credits`,
   `test_sail_keys_doors`, `test_workflows`.
4. **The jib stays: no sail's area, place or drive is changed.** TRIED: for all 48 ship and boat files,
   the sails, the spars (but for the new `channel`) and the lines as the game reads them are the same
   on both trees, and so is a run of each in 16 knots (sail made, trimmed, full and by, 20 minutes:
   place, heading, heel, sheets). What moved is where the picture hangs them.

## Changed tests

READ. Of the older files: the script lists of nine harnesses; the settings' three new parts; the exact
list of what is served of a stranger, longer by the channel and the walls; the four small craft's jibs
taken out of the stem-head list by V-g81. All pass their purpose on. **One pin moved:** the frigate
"clear by the eye" is asked at 2.35 miles and not 2.4, where by the notes she falls with her shrouds to 18 pixels of
the 20 wanted. The builder says so in the notes. It is a slight loss of what a model is told, at the
very bound.

## Edges, which hold nothing

- At 1,500 m a strange frigate's whole rigging goes at once, plain to see through the 20-times glass.
- READ, not tried: a gap of more than 60 s of the game's clock between two snapshots begins the road
  anew, straight. Above 60 times the clock a dropped snapshot would do it.
- Going astern her wave is still laid by her stem. Under 3 knots there is no white in it.

## Not checked

Save and checkpoint by play (player B's); a real graphics card; Windows; frame times with twelve
ships; the whole suite.
