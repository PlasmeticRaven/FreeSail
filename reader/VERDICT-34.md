NOT YET for the boat's view, 8d06fb8c7. One must, with a mend of two lines that I tried; two shoulds. The boat herself is right.

The thirty-fourth reading, 1 January 2027: `claude/ships-boat-look` at 8d06fb8c7, beside the trunk 24bb47386. OBSERVED means I ran it and saw it, in the page in a real browser where it is the page's; INFERRED, that I read it in the code. Linux, Python 3.11.18, Chromium drawing by software.

## THE MUST. OBSERVED, on both trees.

**With the clock held, the view shows the wrong ship until the clock next moves.**

| the clock held, `lesson-falmouth` | the title and caption | the picture, trunk | the picture, 8d06fb8c7 |
|---|---|---|---|
| `go to the boat` | the Amazon's launch | none, and why in words | **the frigate** |
| one tick after | the Amazon's launch | none | the launch, rightly |
| `come alongside`, he is aboard | Amazon | the frigate, rightly | **the launch** |
| one tick after | Amazon | the frigate | the frigate, rightly |

I waited 45 seconds and it did not change. With the clock running the next tick puts it right. This is the owner's own check, and the way back is worse than on the trunk.

**Why.** `drawShipGL` (client/app.js) keeps her skeleton by the snapshot alone. The first snapshot from the boat is drawn with the frigate's drawing, since the boat's has not come yet; when it comes the snapshot is the same, and the frigate's skeleton is used again. The trunk drew nothing for a boat, so it did not meet this on the way back.

**Least mend,** tried in a copy: `same` asks also `glView.graph === state.ship`, and `glView.graph = state.ship` is set beside `glView.snap`. All four steps are then right, and `test_ship_gl_boat.py` and `test_ship_gl_frame.py` pass (31). The test for it must look at what was drawn. The title, the caption and `state.ship` are right throughout, and the builder's test reads those and a skeleton that it builds itself.

## (1) The owner's check, once the clock has moved. OBSERVED.

- The view follows him into the launch; she has her floor, thwarts, ten oars, and her ensign on its staff.
- With the mast stepped and the lug set, the lug is drawn, from off her and from her stern sheets, on the proper side on each tack.
- Two and a half miles off, the ship is served at 4,644 m astern and 485 to larboard, where she truly lies to the tenth of a metre; so at 53 and 445 m.
- Back aboard, the view is the ship's.

## (2) What is served of another ship's boat. OBSERVED.

Her own launch, pulling away, from the frigate's deck:

| | last served with her oars | not in sight at |
|---|---|---|
| a clear day | 3,573 m | 3,811 m |
| night, no moon looked for | 1,161 m | 1,910 m |
| fog, a cable | 15 m | 265 m |

Nothing is served once the lookout has lost her, and it is the lookout's sight alone that gives her (INFERRED), so a headland hides her where it hides a sail from him.

**SHOULD 1: her oars are served whole for as long as she is in sight:** ten, ten manned and the stroke, at two miles by day and at six cables in the dark. Nobody counts oars there. Her lines and her shot holes stop at 1,500 m (`LINES_M`). Least mend: the oars by the same limit, and by night nearer still, or only whether she pulls. It is not a must: her reefs and sheets are served as far, and at those distances the picture shows no oar to count.

## (3) What a model in the boat is given. OBSERVED.

- "In the Amazon's launch", where the trunk said "on the quarterdeck". True.
- Pictures from her stern sheets, ahead and astern, and of the frigate through the glass, each where she lies, with words that agree; the boat from off her by `orbit`, as in any ship.
- The readings beside the picture are the trunk's: her heading, her heel and the apparent wind in figures. Nothing is new there.

## (4) The four changed tests.

All pass: 103 with their files' others, 23 and truth 7-544. Each still protects what it did. `test_mends_109` and truth 7-544 hold that the drawing served is the hull's he is in, and now name the lug; `test_ship_gl_frame` holds that a hull not drawn leaves no last picture, by a sleeping ship; the plan holds the name. **None of them would see the must.**

## (5) A save made in the boat. OBSERVED.

With her lug set and her oars out it opens by the checkpoint and by the acts alike: he is in the launch, his place is her stern sheets, and her oars, her sails and the ship's place are served the same.

## SHOULD 2, the trunk's own, met on the owner's road

**Back from the boat he looks from the forecastle for good.** The page and the model say "on the quarterdeck" and the view from the deck is "from her forecastle", at once after `come alongside` and half an hour later, on both trees. Before he went he looked from the quarterdeck. If it is not mended here it wants a number, for the owner will see it in this very check.

## EDGE

A boat pulled straight on goes through her own ship: the launch was inside the frigate's side, and the view from her showed the planks. The game lets her; the view shows it truly. On both trees, for the carried list.

## NOT TRIED

Windows; a real graphics card; the plain view; a boat of another nation's ship; a boat behind a headland; the whole browser plan.

The scripts are in `reader/boat-view-34/`.
