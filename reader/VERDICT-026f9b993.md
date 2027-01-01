# Player A, reading: 026f9b993, a game saved before every boat had a hull (the successor of 9c68a67ff)

VERDICT: **NOT YET. One must, of a line of words; the saves themselves are sound.**

1 January 2027. Saves made by me on the trunk `1eed84bda` (the fourth merge: 32, eight ships) and on `3b8de5d7b` (the third, the owner's play copy: 12, three ships), opened on
`026f9b993` and, since it stands on an older trunk, on my own merge of it into `1eed84bda` in a scratch tree, clean. In-process, and at the console and the harbour's server. No model.

## MUST. The line names a ship the deck has not made out, an enemy under false colours among them

A fight saved on the trunk (`ff`: an enemy under British colours near a true British frigate). Opened here, the first words the owner reads, at the console and at the harbour alike:

> This game was saved before every boat of a ship could be taken as a vessel: every boat of the Amazon, the Lively **and the Gloire** can be now ('the boats' lists them).

while the lookout of that same moment has "a frigate abeam to starboard ...; a frigate on the starboard bow ...", both under British colours. The frigate beside the British one is told for
French by her name. The same in `fa`, in `first-action` (the Renard) and of the merchant brig Nancy, whom the lookout calls "a merchant brig". The trunk says nothing. It is any save with
another ship near enough to be crewed. And the words are no use of hers: her boats are not the owner's to take.
**Read:** `gained._boats_hulls_given` gives the name of every crewed ship whose boats gained a file. The ship followed, or no name at all, would do. (The older line about guns is made the same way.)

## The saves

Each ship with all boats in, a boat on an errand with a man in her, the boat towing, the captain in a boat; where the trunk refuses the tow or the boat, saved as she was. `old_make.py`, `old_read.py`.

- **By the checkpoint, on the merge: 32 of 32** open at the same tick and log, go on twenty minutes with the same log as on the trunk, and say the line once. On the hash by itself I read 22 of
  the 32: the same but for the errands, which lack one line, "is aboard the merchant brig still ... beyond a boat's pull": the fourth merge's own words, which the hash has not.
- Saved here and opened again: the line is not said again.
- **The third merge's saves: 12 of 12** the same way, on the merge; there the errands have that one line MORE.
- **Every save made by `save NAME`, and by a station's leaving or the exit, has its checkpoint beside it.** One has none if the disk had no room for it, if the owner moves the .json alone, or if
  it was the page's download (`/api/save`), which is the .json alone (read).

## "Without one it is refused in words": it is NOT, for any save made now

With the checkpoint taken away every one of them OPENS, replayed: "It was written by another build, and is replayed from its orders under this one's rules". With a stand-in's station in it too:
"..., its stations as they played". Only a save whose stations' acts are not whole in it, from before package 42, is refused, and that is the old rule, unchanged here.
- Where nothing in the play asked for a boat that had no file, the replay is the same game to the same log.
- Where the trunk had REFUSED `tow her with the boat` or `go to the <boat>`, the replay carries the order out, and it is another game from there. It says so, truly, and where: "Its replay parted
  from the game as it was played at Forenoon watch (10:10), tick 600". By her checkpoint the same save is the game as it was. So nothing is lost that has its checkpoint.

## Every boat that had no file, taken in an old game (`old_boats.py`, on the merge)

All 19 in the eight ships: hoisted out, the captain in her, three to four knots, back by `return to the ship`, hoisted in, the captain home. The tow, with a light breeze and bare poles, in all eight,
0.6 to 1.2 knots after forty minutes; not measured beside the old boat's.
**The punt** (the cutter's): 3.7 knots made good against the boat's 3.3, for twenty-five minutes, with the same four oars. It shows, by a tenth, and no one is likely to see it: an edge.

## Smaller

- EDGE, read: the line says "every boat of" a ship where ANY gained a file; one whose kind or length the file has changed stays without.
- As the builder says: a save of the new game opened on the fourth merge stops with an error at `go to the punt` ("data/ships/boat-punt-12.yaml: no such ship file"). An owner who goes back to an
  older copy of the game with a newer save meets it.

## Tests

On the merge, `--slow`, two workers: the files this hash changes: 544 passed, none failed.

## Not played

The owner's own saves, which are not in the repository; a model's station carried on after the load; a save from before the third merge; the three ships' towing speed beside the trunk's.
