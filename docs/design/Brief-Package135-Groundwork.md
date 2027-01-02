# Brief: the groundwork for every ship (package 135)

*For the view's builder, from the ships session, 2 January 2027. The owner's go is V-g104: "Yes, start
then", when the frigate's rooms are merged. The plan is `Plan-Package135-EveryShip.md`; the ground is
your own section, "For any other ship", in `Plan-Package135-Frigate.md`.*

**Goal.** What is drawn for the frigate can be drawn for any ship whose file says she has it. No second
ship is built here. The razee is the next thing, after package 90 is closed.

**Base.** The trunk with the rooms in it, and `claude/ships-rooms-glass` above it (two small mends of the
glass from below, in `client/below.js`, `client/shipgl.js`, `client/painter.js`, `world/stands.py`).

## What to do, each its own commit

1. **The cabin placed by its own walls** (`client/rooms.js`): the thirty-five places now written as the
   frigate's numbers. A thing a smaller cabin has no room for is left out.
2. **Her light and her water by a word of their own**, and not by `bulkheads_m`. Then on for every ship
   that has them from her lines today.
3. **A skylight**, for a cabin under a flush deck: a window of another kind, by day and by lamp. Built so
   that a file can ask for one; no ship's file asks yet.
4. **More than one tier of stern windows, and the deck's name, from her file.**

5. **The quarter galleries' outside, as made for the frigate (V-g105), for any ship that has them**
   (the owner, V-g106): from her file's own tiers, her stern's rake and her sheer, one tier or more.
   What the owner chose on the frigate is the pattern (V-g107): with the rails across her stern and
   along her quarter, where a ship's own sheet shows them.

Leave for each ship's own session: her rooms' figures, her ropes' sizes, whose each cabin is.

## What is to be tested, and nothing more

| What | How | When |
|---|---|---|
| The frigate looks the same, to the pixel | your tests that hold her pictures | after 1, 3 and 4 |
| No ship sails or fights otherwise | ONE new test: each ship's file with what is only drawn taken out is the same as a kept sum of it | once made, always |
| What you changed | `test_rooms`, `test_below`, `test_inside`, `test_her_wake`, `test_picture_gl`, `test_deck_places` | before you name |
| Everything else | GitHub's Linux run, ONCE, on the hash you name | at the naming |

No whole suite of your own, and no run again of the whole after a mend: only the files it touches.
Visual work merges on this (rule 13, the owner's).

## What the owner sees, before it is named

- **The water and the light on five other ships, at sea** (`blockade.yaml`, which has a sea), beside what
  they look like today: the razee, the 74, the brig, the cutter, the xebec. What is taste is the
  owner's.
- A skylight tried over a cabin in a scratch copy of the brig, one picture by day and one by lamp.

## Its cost, told and not guessed

The time of a frame and of a model's picture, drawn by software with no card, for the 74 and the
three-decker, today and after: they have 74 and 112 guns to the frigate's 40.

## Who reads it

One reader, the view's. A must is a crash, a save lost, an ordinary order that cannot be carried out, or
a ship that looks or sails worse than today. All else is listed and holds nothing.

## Done is

One hash on `claude/pkg-135-groundwork`, its pictures in `docs/playtests`, and a report of one page: what
changed, what it costs, what the razee's builder should know.
