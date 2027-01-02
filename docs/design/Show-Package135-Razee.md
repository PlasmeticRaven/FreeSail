# The razee *Indefatigable* in the newest view: for the owner (package 135)

*From her builder, on `claude/pkg-135-razee`, 2 January 2027. Nothing of it is merged.*

She has everything the frigate has: her rigging and tops, her decks open and her ports holes, her light
and her water, her quarter galleries, and her cabin, gunroom, galley and sick berth. **She costs what the
frigate costs to draw, and nothing that sails or fights her has moved.**

![From off her, from her quarterdeck and from her forecastle, as she was and new; and her gunroom, galley and sick berth](pictures/package135-razee/first.webp)

*Every picture here is the page's own drawing of one game at sea: `blockade.yaml` off Ushant with her in
the frigate's place, a quarter of an hour in.*

![Her cabin by day, by lamp, from outside, and cleared for action](pictures/package135-razee/cabin.webp)

![Her quarter galleries from four sides, as they were and new](pictures/package135-razee/galleries.webp)

## Three taste calls

**1. Her gunroom: twelve cabins, or eight? I would keep twelve.** Her own plan draws six cabins a side
opening on one room, and no wall across it. The frigate has four a side, with the gunner, the boatswain,
the carpenter and the clerk outside her wall.

![Twelve cabins, and eight](pictures/package135-razee/call-1.webp)

**2. Her cabin floor: the frigate's painted cloth, or bare planks? I would keep the cloth.** It was your
taste on the frigate, and no sheet says either way. The question is whether every captain has the same.

![The painted cloth, and bare planks](pictures/package135-razee/call-2.webp)

**3. The front of her captain's rooms, on the open quarterdeck: plain, or painted white? I would keep it
plain,** as the walls under her decks are. Hers is the first ship where this wall stands out in the
weather, in sight of everyone on deck.

![Plain, and white](pictures/package135-razee/call-3.webp)

## What her own sheets say of her that is not the frigate

Her plans of 1794 at Greenwich, read on the museum's pictures of them and cited in
`tools/ships/indefatigable.py`.

| | Where |
|---|---|
| Her captain lives a deck higher, on the quarterdeck, under a short roundhouse that ends abaft the mizzen. His door opens on the weather deck, and cleared for action his cabin is one with the quarterdeck | ZAZ2375 |
| No wall stands anywhere on her gun deck, from her stern to her bows | ZAZ2374 |
| Her tiller is on the gun deck, so none sweeps over the gunroom; her bread room is abaft the gunroom, by a scuttle from the gun deck, so there are no bins in it | ZAZ2374 |
| Her gunroom, which the sheet calls the mess room, has six cabins a side, and the sheet names whose each is | ZAZ2373 |
| The mizzen stands in a step some 7 ft 5 in long on the lower deck | ZAZ2373 and ZAZ2371 alike |
| Her channels lie between her two rows of ports, each deadeye bunched clear of both | ZAZ2371 |
| Her quarter gallery's rails rise aft by one in nine, and it hangs low: one steps down into it from the cabin, by a low door | ZAZ2371 |

## What is judged and not sourced

- **Where her gunroom ends forward:** at the captain's pantry, whose door opens forward of it, as the
  frigate's does. This is the first taste call.
- **What is in her cabin:** the table, chairs, lockers, floor cloth and lamp are the frigate's, which were
  judged there.
- **Her sick berth,** on no sheet: canvas to starboard by the galley's fire. Her guns stand wider apart
  than the frigate's, so the cots hang abaft the gun there and not before it.
- **Her stern's five windows and the blind one each side:** the five from the 64 as built (ZAZ1953), the
  blind ones from the frigate's pattern. No sheet of the razee shows her from astern.
- **Her backstays' stools** are drawn as one with their channels. The mizzen's stand 5 ft farther forward
  than the sheet has them, clear of her aftmost port.
- **Her decks' ends,** carried level to her stern and toward her stem from where each was measured; the
  height of her stove; the breadth of the fore mast's deadeyes.

## What to try

```bash
py -m freesail.ui.server data/ships/razee-44.yaml --scenario data/scenarios/blockade.yaml
```

Then `steer west by north`, and in the view from the deck: `go to the cabin`, and step with the wheel into
a gallery and the coach; `go to the gunroom`, and into a cabin, whose owner is named; `go to the galley`;
`go to the sick berth`; `come on deck`. Then `clear for action`, which takes her nineteen minutes, and
`go to the cabin` again.

## What it costs

By software with no card, 1280 by 900, on four cores with nothing beside; the middle of twelve frames.

| | As she was | Now | The frigate, same build |
|---|---|---|---|
| From off her, a frame | 123 ms | 232 ms | 234 ms |
| From off her, far | 140 ms | 310 ms | 275 ms |
| From her deck | 182 ms | 417 ms | 392 ms |
| In her cabin | | 356 ms | 376 ms |
| A model's picture from off her, the first | 3.2 to 4.0 s | 3.8 to 4.0 s | 4.0 s |
| the first from her other side, once | 0.5 s | 3.9 s | 4.7 s |
| every one after that | 0.5 s | 0.6 to 0.7 s | 0.6 to 0.7 s |
| A model's picture from her deck, the longest | 0.7 s | 1.1 s | |

Within a run single frames spread widely (from off her, 211 to 388 ms now). **One picture in a game is
slow that was not: the first from her other side,** when the programs that draw what is within her are
made. The frigate has the same. All of them are inside your ten seconds and under five. No card has been timed.

## How it is held

- **She sails as she did.** A kept sum of her file, with what is only drawn left out, is from before this
  work. The old build and this one, given the same orders, have her on the same heading, heel and speed
  after a quarter of an hour.
- **An old save of hers,** a real one from October, opens with all of this.
- **GitHub's Linux run** (d235d63ba): 17,195 tests passed and one failed, truth 7-186, which pairs her gun
  deck with the 64's point for point and did not know of the deck's new end at her bows. That test is mended
  since and passes here; nothing else has changed after the run, and the whole was not run again.
- **The frigate is as the groundwork has her,** her rooms and rigging to the last face.

## Left, or wrong

- The step of her mizzen is drawn as long as the frigate's, 1.6 m for her 2.3.
- Mended: the light dash on her wale in the old pictures, under her aftmost lower port, was a gun's rope coming
  out through her side. No other ship of ten looked at had it.
- **Older than this work, and true of the frigate too:** furled staysails are drawn as short loose rolls
  clear of their stays, and a royal yard sent down on deck lies through the guns.
- For the ships session: I made small changes in the groundwork's files, each its own commit:
  `client/rooms.js` (a gallery that lies low), `client/galleries.js` (its rails' rise from her file),
  `client/below.js` (a gunroom without bins or tiller, the cots, the bitts) and `client/inside.js` (a mast
  before a deck's end, a yard clear of a wall); and `client/projection.js` for the
  gun's rope. Two commits are the two-deckers' builder's own, taken in.
