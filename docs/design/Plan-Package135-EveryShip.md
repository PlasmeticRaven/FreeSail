# Every ship to the frigate's view: the plan

2 January 2027, the ships session. **A proposal: nothing of it is begun.** The owner (V-g99): "then
we'll probably be clear to try bringing every ship up to the same spec, where possible. I'll be here
to call it when it really comes down to taste ... probably one ship to a session, or maybe by type or
some grouping." The lead (nudge 1084) asked for one short plan. What is general and what is the
frigate's alone is in `Plan-Package135-Frigate.md`, "For any other ship", by her builder.

## What "the same spec" is

1. **Aloft:** tops, shrouds with their ratlines, deadeyes, backstays, each rope by its own size.
2. **Her decks:** open under what is raised, ports that are holes, guns on their carriages, the sky's
   light in the shadows.
3. **The water:** her bow wave, her wake, her wet side.
   **And her quarter galleries from outside, where she has them** (the owner, V-g106: "part of the new
   standard"): raked with her stern, their rails with her sheer, closed fore and aft, their finishing
   below; from her own sheets, and plain, with no carving.
4. **Her captain's cabin**, with its windows or its skylight, by day and by lamp.
5. **The rooms a person can be sent to** and she has: a gunroom, a galley, a sick berth.

A ship without one of these in life does not get it. A smack has no gunroom.

## First, before any second ship

- **The frigate herself on the trunk** (the lead's condition): 3feaec1bd, then her rooms.
- **The general work, once, by her present builder:** the cabin placed by its own walls (one file,
  some thirty-five figures; the frigate's pictures stay to the pixel); a skylight, for a cabin under
  a flush deck; the light and the water switched on for any ship and not by the frigate's own key.

## The ships: twenty of them, on sixteen hulls

By their files as they are: the two xebecs are one hull figure for figure, and so are the two
schooners; the brig and the merchant brig, and the two tartanes, differ in their ports alone.

| Session | Ships | Hulls | What she is drawn from (the owner's list) | What is new in it |
|---|---|---|---|---|
| 1 | **the razee** | 1 | her own deck plans, R1 to R5 | nearest to the frigate; shows that the general work is general. Alone, and first |
| 2 | **the 64 and the 74** | 2 | their classes' own decks, R6 and B1 | two tiers of stern windows, a poop, a second gun deck |
| 3 | **the brig, the merchant brig, the hermaphrodite brig, the bilander** | 3 | the brig's own sheet, S8; the merchant model, M4 | the skylight; a deck below, which their files have not. The bilander has no reference: by the merchant brig |
| 4 | **the three-decker** | 1 | her sister's decks, B4 and B5 | three tiers; the cabins as a British yard refitted them, to be read with care |
| 5 | **the two schooners** | 1 | the *Grecian*, G1 and G2 | a flush deck and a cabin right aft |
| 6 | **the corvette** | 1 | her own plan, with D1 | a cabin under a flush deck, with guns in it |
| 7 | **the cutter, the lugger, the smack** | 3 | S2, S18, S6 and S20 | small cabins; the smack's fish well |
| 8 | **the xebecs, the polacres, the tartanes** | 4 | Chapman's xebec, M6; little else | rigging of another kind; the most judgement, and so the last, and the most for the owner's eye |

**Two sessions at a time at most,** since all write in the same few files of the page: the razee
alone; then 2 with 3; 4 with 5; 6 with 7; 8. **The razee's hash is named and passed before 2 and 3
begin** (the lead, nudge 1089): she shows that the general work is general.

**Whether and when a session is launched is the owner's word to the lead, direct.**

**Beside them, the sweeps and the oars that move** (the owner, V-g101 and V-g102: "they should be able
to run together"): a ship's own sweeps drawn, which they are not today, and they and a boat's oars
pulling in time with the stroke. It goes BESIDE THE RAZEE, who carries no sweeps, so that the two
meet in as little as can be; it is then there for the brigs, the corvette, the cutter and the xebecs
as each comes to her turn. It counts as one of the two sessions at a time.

## For each ship, in order

1. A small sheet of her references, and what is judged where there is none, **to the owner before
   building.**
2. Built, in her own file wherever it can be. What only code can do is made for any ship.
3. **A live preview to the owner, in a scenario with a sea.** What is taste goes to the owner as
   pictures side by side.
4. **Her picture's time on a machine with no card, before she is named.** For a ship of the line it is
   a condition of the name and not a note after it.
5. One hash a session, one reader: the view's.

## What it adds

- **To a save:** the frigate's rooms are 879 bytes of a checkpoint of 302,144, and they are figures of
  her file, not a new kind of thing a checkpoint must be allowed. A ship saved before hers is given
  them from her file as she is opened. So for each of the others. **Read once, well:** the frigate's rooms
  and the general work by two, the view's reader and the door's: a save from before opened by each
  road, and a save made in a room opened by an older copy. After that each ship brings a test of an
  old save of her own, and one reader.
- **To the picture's time,** by software and with no card: the frigate's deck 147 to 158 ms a frame
  before her rooms and after; in the gunroom 22, in the sick berth 111, in the galley 182. **The
  ships of the line carry 64 to 112 guns to her 40 and have not been timed.** Each session times its own,
  for a laptop with no card, and says so before it is named. The owner's aim for a model's picture
  (under ten seconds, three the ideal) stands.
- **To the game:** nothing, **and a test holds it, to be made with the general work:** every ship's
  file with what is only drawn taken out (`ship.schema.DRAWN_WITHIN`, the tops, the channels, the
  ropes' sizes) is the same, figure for figure, as a kept sum of it. A session whose hash moves a
  figure that sails or fights a ship turns that test red, and no reader takes it on trust. The files
  are written by `tools/gen_ships.py`, as ever.

## Not in it

The cockpit, the sail room and the hold, until asked for; more places to stand on deck and the
furled sails (V-g73's own steps, which may go between these); new ships; what a model is told with a
picture from below, which is the lead's to rule.

## The groundwork: what is ready to stand on

On `pkg-135-groundwork`, each pushed as it stands. Take it in by a merge.

| Of the brief | Ready | What a ship's builder should know |
|---|---|---|
| 1, the cabin by its own walls | **yes** | `client/rooms.js`, `within`: each thing stands by the wall, the lockers, her side or the partition it is nearest, and is left out where `room` finds none for it. Her file's `cabin_m` gives the walls, the partition and the doors; nothing in the code is the frigate's any more |
| 2, her light and her water | **yes, and on for every ship** | by two words of the skeleton's, `lit` and `stirs` (`client/inside.js`, `opened`): any hull drawn from her lines has both, an open boat neither. `bulkheads_m` says only what walls she has |
| 4, more than one tier of stern windows; the deck's name | **yes** | `cabin_m: {deck: quarterdeck, ...}` puts her captain's rooms on that deck (the upper, where the file says none), and `bulkheads_m` gives that deck's walls. The deck over them, the row of her stern's windows and the tier of her gallery are found by height, from her own profile. The file must give `wall`, `partition` and `doors`; `rudder_head`, `gallery_lights` and `gallery_foot` only where her sheet has them. `lockers: [x]` says where the lockers under the windows begin: give it where her deck's line in the file ends short of her stern, as the razee's, the 64's and the 74's do, by 3 to 4 m. Tried on the razee with rooms made up for the trial (`RAZEE` in `tests/test_rooms.py`): no reading of her sheets |
| 5, the galleries of more than one tier | **yes, and on for the razee, the 64, the 74 and the three-decker** | `client/galleries.js` makes them from what the file has already: `galleries_m` (a tier each), `lights_m`, her stern's line, her side, her rail and her decks. Windows with no room of hers behind them are blind. Where her sheet shows more, `quarters_m` says it, and only what the sheet shows: `lights`, a row for each tier from the lowest, `[x aft, x fore, foot aft, foot fore, top, number]`, or null; `foot: [z]`, the lowest of the finishing; `rails: no`, where it shows none across her stern and along her quarter. Without it her lights, her finishing and how far she stands out are the frigate's in proportion, which is judged |
| 3, a skylight | **yes; no ship's file asks for one** | `cabin_m: {skylight: [x aft, x fore, half breadth, height]}`, in metres, the last its coaming's height over the deck it is in. For rooms under a flush deck: the brigs, the schooners, the lateen craft. Her profile's `decks_m` must have the deck her cabin is on. Where there are no stern windows at its height there is a bulkhead abaft the lockers. Tried on the brig with a cabin made up for the trial (`BRIG` in `tests/test_rooms.py`): no reading of her sheet |
