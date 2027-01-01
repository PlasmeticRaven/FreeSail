# Report: carried fault 568, a fog gone when the captain is in his boat

Found by the reader of package 154's step 1 (standard cases, player B); mended by package 154's builder in a hash of its own, with nothing of that package's step 2 in it. It touches the shared core: `freesail/core/world.py`, two functions.

## The fault, in two halves (each tried)

1. **A sky pinned by the scenario** was read from the scenario of the hull followed (`World._observe_weather`). Every hull but the game's first is made with no sky pinned, so with the player in his boat, or another ship followed, the pin was gone: the weather fine, and every far captain seeing to the horizon. Back aboard, the fog was back.
2. **A ship awake and not followed** took her weather from the game's first hull (`World._tick_weather_minute`), where its own words say the followed hull's. The first hull is herself not followed while the captain is in his boat, so her weather stood as it was when he left her: her lookout had the boat in sight half a mile off in a fog of a cable come down since. By reading, this half is of any weather, the systems' own with it.

A fog the weather's systems make was the same from the ship and from her boat before the mend (tried): the first half is the pinned sky alone.

## The mend

- The pin is read from `first_hull`, which keeps the game's scenario for the whole game.
- Another hull has the conditions of the hull that is followed, whoever she is, as a sleeping hull already had (`crews.far_tick`).

## What the lead asked

- **The first hull when the player's ship is lost or left for good:** the pin does not die with her. She is never given up (`crews.py`, "the game's first hull is never given up"; `tests/test_ship_changed.py` holds it), and a test here follows another ship, takes the first from the sea, and has the fog ten minutes after.
- **A save made before the mend** (tried: made on the trunk's code at 950c6954 aboard and in the boat, with a pinned fog and without, and opened on the mended code):

| Save | By its checkpoint | By its replay |
|---|---|---|
| made aboard, fog or none | the same digest, and the same five minutes on | the same |
| made in the boat, no fog pinned | the same, and the same on | the same, and the same on |
| made in the boat, a fog pinned | opens as it was saved, the weather fine, with the same digest; the fog comes down within the minute and the game parts from the old one there, as it should | the fog is there from the start; the boat's own log is the same to the save |

  The load says already that the save is another build's and is played on under this one's rules. It says nothing of the fog by name.

## Tests

`tests/test_pinned_sky.py`, four: one fog from the ship, from her boat, for a far captain, in a save made in the boat, and back aboard; the same with another ship followed; the ship's own weather while the captain is away; the pin outliving the first ship. On the code before the mend the first two fail; with the first half alone the third does.
