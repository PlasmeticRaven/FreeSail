# The two-deckers in the newest view: for the owner (package 135)

*The 74* Bellerophon *and the 64* Indefatigable *as built. From their builder, on
`claude/pkg-135-two-deckers`, 2 January 2027. Nothing of it is merged.*

Both have everything the frigate has, and what she never had: two gun decks open one over the other, two
rows of stern windows, a wardroom with its guns in it, and **an open gallery across the stern, which you
see through your cabin's windows.** Nothing that sails or fights either of them has moved.

![The 74 and the 64 from off them, as they were and new; and the 74's stern gallery, from astern and from the cabin](pictures/package135-TwoDeckers/first.webp)

*Every picture here is the page's own drawing of one game at sea: `blockade.yaml` off Ushant, with each in
the frigate's place, a quarter of an hour in.*

![Their quarters and the 64's stern, as they were and new](pictures/package135-TwoDeckers/quarters.webp)

![From the forecastle and on the quarterdeck, as they were and new](pictures/package135-TwoDeckers/decks.webp)

![Their cabins, wardrooms, galleys and the sick berth](pictures/package135-TwoDeckers/rooms.webp)

## Two taste calls

**1. The stern gallery: open, or closed? I would keep it open.** Both ships' class sheets draw it open,
with the cabin's windows set back in a wall before it. The other way, the windows are in the stern itself,
as the frigate's are, and the cabin is some 4 ft longer. It is one line in each ship's file.

![The stern gallery open and closed, from astern and from the cabin](pictures/package135-TwoDeckers/call-1.webp)

**2. Would you have a way down to the lower gun deck? I would, as a small piece of work by itself.** It is
drawn, and you see it from outside through the lower ports, or from here with a made-up eye. But the game
has no place there to send a person to, and I have not made one. It would want lanterns, for it is dark.

![The lower gun decks of both, as they are drawn now](pictures/package135-TwoDeckers/call-2.webp)

## What their own sheets say of them that is not the frigate

Read on the museum's pictures at Greenwich, and cited in `tools/ships/bellerophon.py` and
`tools/ships/indefatigable.py`. Nothing was read that you had not approved, but for two sheets of the same
classes that their files already rested on (ZAZ1359 and ZAZ1279).

| | Where |
|---|---|
| The captain lives on the quarterdeck under the poop: the cabin, and before it the coach. The 74's coach goes from side to side; the 64's has the bed place beside it | ZAZ1247's reverse; ZAZ1282 |
| The officers' wardroom is under the captain, on the upper gun deck, with four guns in it and no cabins drawn | ZAZ1247's reverse; ZAZ1284 |
| The stern gallery's rail is 3 ft 3 in high in the 74, and 3 ft 10 in in the 64 | ZAZ1359; ZAZ1279 |
| The galley is under the forecastle with a wall before it, and the boatswain's and the carpenter's cabins each side. The 74's stove stands back in a recess | ZAZ1247's reverse; ZAZ1284 |
| The channels are over the upper deck's ports, and the chains come down between them | ZAZ1357; ZAZ1279 |
| The 64's sheet draws every deadeye, and each is where it has it | ZAZ1279 |

## What is judged and not sourced

- **Everything in the rooms:** tables, chairs, lockers, the painted cloth, the colours. They are the
  frigate's, which were judged there. One long table for the wardroom is mine; a later pencil note on the
  64's sheet has one of 20 ft by 4.
- **The sick berth,** in both: under the forecastle to starboard, by the galley's fire. No sheet has one;
  ships of the line had it there from about 1798.
- **The 74's shrouds and backstays:** how many by Steel's tables, and where along the channel by me, clear of
  her ports. In the 64, which of the deadeyes are for backstays.
- **The 74's quarter galleries:** how far they stand out and where their windows are.
- **The height of the 64's stove,** and the box over her rudder's head, which are the 74's.
- **The ends of their decks,** carried level, or on their own slope, to the stern and the bows.

## What to try

```bash
py -m freesail.ui.server data/ships/seventy-four.yaml --scenario data/scenarios/blockade.yaml
```

and the same with `data/ships/sixty-four.yaml`. Then `steer west by north`, and in the view from the deck:
`go to the cabin`, and walk to the windows; `go to the wardroom`; `go to the galley`;
`go to the sick berth`; `come on deck`; and `clear for action`, and go to the cabin again. From off her, look
at the stern from close in.

## What it costs

By software with no card, 1280 by 900, on four cores with nothing beside. Old and new were timed in turn in
the same hour, two takes of each and three of the 74 now; a take's figure is the middle of fifteen frames. The
takes spread widely, so both ends are given.

| | The 74, as she was | The 74 now | The 64, as she was | The 64 now | The frigate, same hour |
|---|---|---|---|---|---|
| From off her, a frame | 174 to 194 ms | 251 to 376 ms | 151 to 153 ms | 265 to 277 ms | 238 ms |
| From off her, far | 209 to 218 ms | 312 to 433 ms | 180 to 195 ms | 340 to 389 ms | 303 to 320 ms |
| From her deck | 306 to 322 ms | 450 to 581 ms | 219 to 224 ms | 433 to 434 ms | 421 to 502 ms |
| In her cabin | | 473 to 497 ms | | 416 to 506 ms | 374 to 457 ms |
| A model's picture from off her, the first | 4.5 s | 4.3 to 5.2 s | 3.1 s | 4.2 s | 4.2 to 4.7 s |
| the longest after it | 0.9 s | 2.4 to 2.8 s | 0.7 s | 2.6 to 2.9 s | 2.3 to 2.4 s |
| A model's picture from her deck, the longest | 1.0 s | 1.4 to 1.6 s | 0.9 s | 1.3 s | 1.3 to 1.7 s |

The 64 costs about what the frigate costs. **The 74 costs something more, by a sixth or so, and by a third from
close off her: about two frames a second from her deck with no card.** No card has been timed. A model's
pictures are all inside your ten seconds.

Most of it is her light and her water, which the groundwork gave every ship: without them the 74 is about
200 ms from off her. If it is too much, the soft shade is what I would leave out first, for a ship seen from far off,
where it can hardly be seen.

## Left, or wrong

- **One stoops in both cabins.** The poop is drawn flat, at the height it has at her side, 10 in lower than
  along her middle. So there is about 5 ft 3 in of headroom in the 74's cabin where her sheet has 6 ft 3, and
  about 5 ft in the 64's.
- **You cannot step out on to the stern gallery.** It is seen, and not walked on.
- **Not drawn:** the 74's pantry and small room before her coach, and the skylight over it; the wheel; and on
  the lower decks the riding bitts and the manger.
- The 64's little stools for her backstays are drawn as one with her channels.
- In the sick berths thin lines of light show between the folds of the canvas.
- The 64's ensign has a red and blue patch in the corner of its Union. It was there before.
- **Mended on the way:** the small pale mark over the 74's upper windows was her poop's planks coming out
  through her stern. And both ships' sides, where they turn in under the stern, were drawn with flat pieces
  cutting across inside them; in the 74 one stood 17 in into the wardroom.
- **For the ships session.** The three-decker's quarter has that last fault too. I turned the mend on only
  for a ship with a wardroom, so she is as she was; it is there for her when her turn comes. I made changes in
  the shared files of the view: `client/shipgl.js` (two commits of their own), `rooms.js`, `below.js`,
  `inside.js`, `galleries.js` and `rigging.js`; and in `freesail/ship/schema.py`, `freesail/world/stands.py`
  and `freesail/core/replay.py`, for the wardroom and for old saves. Fourteen other ships' hulls were
  compared and are the same to the last triangle, and the frigate's rooms and rigging are the same. The razee differs in one thing: her two
  lower studding-sail booms stop at her side, where they had been drawn across her.

## How it is held

- **They sail as they did.** What is not drawing in both files is the same as before. The old files and the
  new ones, given the same orders, have each ship on the same heading, heel and speed after a quarter of an
  hour, to the last figure.
- **A new set of tests** holds both: no chain crosses a port, but that one of the 64's comes 2 in over a
  port's corner; no shroud goes through a braced sail; no piece of her side stands within her rooms; and
  nothing is set where a gun stands.
- **GitHub's Linux run** on what is shown here: 17,281 passed and two failed. One was mine, an old save's
  galleries read in the wrong part of the program; the other was the razee's, a check of her gun deck's line.
  Both are mended, and those tests and their neighbours pass here; the whole run was not made again.
- **An old save** of either opens with all of this. I tried it with both ships' files as they were before this
  work, not with a save of a real game. The 74 from an old save keeps the small pale mark over her windows.
