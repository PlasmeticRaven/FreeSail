# For the morning: every ship drawn as the frigate is (package 135, the groundwork)

What was drawn for the frigate alone can now be drawn for any ship whose file says she has it. Two
parts of it are on already, for every ship, and need nothing in her file: her light and her water,
and her quarter galleries where she has them. The frigate herself is the same to the last pixel in
the pictures you chose her by.

Nothing that sails or fights a ship is touched. A test now holds that, for every ship's file.

## At sea, today beside new

In the blockade's sea, all plain sail, 8 to 9.4 knots. She throws a bow wave and leaves a wake by
her own speed and her own lines, and where the sky does not reach she is darker. Nothing was tuned
for any of them: it is the frigate's rule.

![Five ships at sea, today and new](pictures/package135-groundwork/at-sea.webp)

## Her quarter galleries

They were plain boxes with black marks for windows. Each ship now has them from her own file: as
many tiers as she has, leaning with her own stern, the rails rising with her own sheer, and her
stern's rows of windows running on into them.

![Four ships' quarters, today and new](pictures/package135-groundwork/galleries.webp)

## A skylight

For a cabin under a flush deck, which has no stern windows to light it: the brigs, the schooners,
the lateen craft. No ship's file asks for one yet. These are of a brig in a scratch copy, with a
cabin made up for the trial; where hers truly was is for her own sheet to say.

![The skylight by day and by lamp, from below and from her deck](pictures/package135-groundwork/skylight.webp)

## Two questions of taste

**1. Until a ship's own sheet is read, does she have the rails across her stern and along her
quarter?** You took them for the frigate, whose sheet shows them, and said they go where a ship's
own sheet does. The razee, the 64, the 74 and the three-decker have them now; one word in her file
(`rails: no`) takes them off. My pick is A: without them a tall side looks unfinished.

![The 74 with her rails and without](pictures/package135-groundwork/choice-rails.webp)

**2. Is a skylight a pair of lids sloping up to a ridge, or nearly flat?** My pick is A: it sheds
water, and it is seen for what it is from anywhere on her deck.

![A skylight with sloping lids and with flat ones](pictures/package135-groundwork/choice-skylight.webp)

## What is judged, and not sourced

- **How far a gallery stands out, where its windows are in it, and the finishing under it,** for
  the four ships above: the frigate's in proportion. Her own file's figures take their place as
  each ship's builder reads her sheets.
- **Her windows with no room behind them** are dark glass. By night they stay dark.
- **Everything of the skylight:** its slope, its panes, its coaming.
- **Nothing was read from any new source.**

## What to try

Any ship, at sea, in the new view: walk round her from off her quarter, and look at her wake from
aloft. The razee and the 74 change most. The frigate's rooms should be as you left them.

## What it costs

By software, with no card, at 1,280 by 900, the middle one of sixteen frames, and of a model's
pictures the longer of two runs. On a card it should be far less; that is not measured here.

| | Today | New |
|---|---|---|
| The 74, a frame from off her | 132 ms | 203 ms |
| The 74, a frame from her deck | 220 ms | 374 ms |
| The three-decker, a frame from off her | 133 ms | 213 ms |
| The three-decker, a frame from her deck | 288 ms | 469 ms |
| The 74, a model's first picture, and the longest after it | 3.9 s, 0.9 s | 4.0 s, 1.3 s |
| The three-decker, the same | 2.6 s, 0.8 s | 3.0 s, 1.1 s |

It is all her water and her light, which the frigate has had since the trial. Her galleries cost
nothing that can be measured. The first picture has the starting of the browser in it.

## What is left, or wrong

- By night a ship's stern windows are dark unless her cabin is drawn. A great ship with her
  captain aboard would have shown light there.
- The frigate's rails, and the 64's, run over the heads of some of her quarterdeck's ports, by
  18 cm at the most. The frigate's you chose so.
- The 74's stern has a small pale mark over her upper windows. It is there today as well, and is
  for her own builder.
- On a ship in sight the galleries are drawn from 1,500 m in, as her rigging is, and are plain
  boxes beyond it.

## For the builders

What each part wants in a ship's file is in `Plan-Package135-EveryShip.md`, under "The groundwork:
what is ready to stand on". The razee's two changes to `client/rooms.js` and `client/galleries.js`
(71c80f764 and 83d4aee94) are in this branch, joined with the skylight: where her branch meets it
in `rooms.js`, take this one's side. `tests/test_drawn_only.py` passes on the razee's, the
two-deckers' and the oars' branches as they stood at 14:45 UTC. `tools/measuring/ship_times.py`,
on the razee's branch, asks `sk.opened` for a ship's water and light; they go by `sk.stirs` and
`sk.lit` now, and without that a ship with no rooms is measured too cheap.
