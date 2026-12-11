# Package 135: the damage drawn

The pilot's builder, 11 December 2026, for the lead (nudge 176). It is a document only, and
nothing here is built. The coordinating session carries it to the package's branch.

The owner asks for damage drawn properly now that the viewer has cloth and detail: a piece shot
away, whether gone or hanging; a mast hanging to leeward in its rigging; a sail flapping when its
sheet is shot away. V-g43 holds the cloth to the look alone: a flapping sail is drawn from a state
the game holds, never a shape the sail's physics lacks.

It is read against:
- **the trunk** at 00b1792, for what the game holds and serves;
- **the pilot** at 409042f on `pkg-90-webgl-pilot`, for what the pilot draws;
- **step 1** at 0a384ff6, whose view draws damage as the pilot's does.

The files named, all under `freesail/`:

| Short name | File |
|---|---|
| parts | `ship/parts.py` |
| strain | `physics/strain.py` |
| sails | `physics/sails.py` |
| hits | `combat/hits.py` |
| repairs | `evolutions/repair_scripts.py` |
| scripts | `evolutions/scripts.py` |
| queries | `api/queries.py` |

**In short:**
- The game holds no side and no place for a wreck. Nothing says whether it hangs aloft, lies
  alongside or is on deck, and "cleared" is one word for sent down on deck and cut away over the
  side.
- A wreck's only physics is its windage, taken where the spar stood. Nothing of it drags in the
  water.
- Several states are held and not served: a jury mast, a sail's holes, its wear, its flogging,
  the helm shot away, the water in her, a lost anchor, a boat stove.
- A ship in sight that sleeps is drawn whole, since her far body holds her damage only as counts.

## 1. What the game holds, serves and draws

Today's view (`client/projection.js`) and the pilot draw damage by the same rules. The pilot's
`client/shipgl.js` draws today's figures in the stylesheet's colours, solid where today's are
dashed, and a figure with no fill as its outline alone. So the pilot's column differs from today's
only where it says so.

### Spars

| State | Held | Set by | Served | Today's view | The pilot |
|---|---|---|---|---|---|
| wrecked | `Part.wrecked`, with every part that depends on her (strain `_wreck_spar`) | the strain; a grounding; a shot (hits); cut away (repairs); the far fight | `spars[].state` "wrecked" | in her standing place, dashed and muted | the same, solid |
| cleared | `wrecked` with `sent_down` | clearing the wreck; cutting away a mast | "cleared" | not drawn | the same |
| sent down | `sent_down` | the evolutions | "sent_down" | not drawn, but for a housed topmast or a yard on the cap | the same |
| sprung, wounded | no flag: `condition` under 60 is sprung (repairs) | a shot takes 40; the strain wears it | `spars[].condition` | nothing | nothing |
| fished | no flag: `condition` raised to 70 | fishing the spar | only through `condition` | nothing | nothing |
| jury | `Spar.jury` | rigging a jury mast | not served: she reads "sound", her length unchanged | the whole lower mast | the same |
| yard swung | `StrainState.swung` | a brace parted | `brace_angle` | the yard at that angle | the same |

**Does a wreck hang anywhere in the state? No.**
- "Hanging to leeward" is in the log's words alone (strain `_wreck_spar`, "in the slings" for
  every yard).
- Over the side or on deck is worked from the spar's class while the wreck is cleared (scripts
  `OVER_THE_SIDE_CLASSES`: the mast and the bowsprit) and never stored.
- A wreck's physics is its windage alone, taken at the spar's standing height and lever. Its area
  is three times its own (sails `WRECK_MULTIPLIER`), along the apparent wind. Nothing of it drags in
  the water: the strain's opening note says the wreck "hangs to leeward and drags", and the
  physics has the windage of that alone. Once cleared, its windage is nil.

### Sails

| State | Held | Set by | Served | Today's view | The pilot |
|---|---|---|---|---|---|
| blown out | `SailState.BLOWN_OUT` | the strain | `sails[].state` | a torn outline, no fill, dashed; her yard stays hoisted | the outline alone |
| wrecked | `Part.wrecked` (her spar carried away) | the strain | "wrecked" | drooping, one clew fallen | the outline alone |
| holes | `holed_m2`, a total area, and its share of the sail | a shot (hits) | not served: only `area_effective` | nothing | nothing |
| wear | `condition` | the strain; the far fight | not served | nothing | nothing |
| sheet parted | loosed, and `StrainState.flogging`, whose snatching loads her yard | a parted sheet | "loosed", with the line's "parted"; the flogging not served | as any loosed sail, with no belly | the same |
| halyard parted | in the gear | a parted halyard | "in_the_gear" | in the gear, her yard on the cap | the same |

A loosed sail is windage in the physics, not a sail drawing (sails), and a sail flogging wears at
three times the rate of one set (strain). So a sail whose sheet is gone, drawn flogging with no
belly, is drawn as the physics has her.

### Lines

| State | Held | Set by | Served | Today's view | The pilot |
|---|---|---|---|---|---|
| a running line parted | `LineState.PARTED` | the strain; a shot | `lines[].state` | a brace's or sheet's end hangs from its yardarm or clew; a lift's hangs 2.5 m; dashed | solid; and no lines on a ship beyond 1,500 m |
| a shroud, stay or backstay parted | the same | the same | the same | not drawn: no standing rigging is drawn in either view (the stays only place the staysails) | the same |
| the gear of a wrecked spar | `Line.wrecked` | the strain | not served: it reads "belayed" | drawn whole | the same |

### Guns

| State | Held | Set by | Served | Today's view | The pilot |
|---|---|---|---|---|---|
| dismounted | `Gun.dismounted` | a shot (hits) | `guns[].state` | the barrel off its carriage, tipped on the deck at its port, at the view's own angle | the same |
| the carriage wounded | `Gun.condition` | a shot | not served | nothing | nothing |
| a port | only shut or open | the battery | `guns[].shut` | the lid shut or open | the same |

No damage to a port is held, and `Gun.wrecked` is never set.

### The hull

| State | Held | Set by | Served | Today's view | The pilot |
|---|---|---|---|---|---|
| shot holes | `extra["damage"].holes`: the tick, side, place along and up from the waterline, diameter and pounder of each (hits) | a shot; the far fight | `damage.holes[]`: side, place, diameter, plugged | an octagon on the drawn side, a plugged one in its own colour, on a hull with a profile | the same; a hole below the water cut at the waterline |
| water, a leak, foundering | `WaterState`, `Leak`, `water_in_well_m`, `free_surface_m` | the water's keeper | not served, but through her heel | nothing | nothing |

### The helm, the boats, the colours, the anchors

- **The helm shot away:** `extra["helm_lost"]` (hits) and the helm by tackles (repairs). Not
  served. No wheel or tiller is drawn in either view.
- **The boats:** a boat stove is in `extra["boats_stove"]`; a boat lost is `BoatState.lost`.
  "lost" is served only for the errands' boat and a boat in tow. A boat stove on the booms reads
  "aboard". Only a boat in tow is drawn, in either view.
- **The colours:** struck is held (`Colours.state`, `Vessel.struck`), and served as no flags, so
  no ensign is drawn. Colours shot away are not held.
- **The anchors:** lost when the cable parts (`AnchorState.LOST`), with the cable's condition.
  Neither is served or drawn.

## 2. The drawing proposed, from the state alone

**The rule for all of it:** the same state gives the same picture, in the view and in the model's
picture. Where the game holds no place for a thing (a break, a hole in a sail, a ribbon), it is
placed by a rule of the view's from the ship's file and a hash of the part's id. It is then the
same each time and never moves while the state stands. Such a place is the view's look, said so in
the code, and the place a later engine field gives replaces it.

The pictures are of the ship as the state has her. Where the game holds no side or place for a
wreck, the proposal draws it so as not to show what the physics does not do (section 3).

| Damage | Drawn | From |
|---|---|---|
| A topmast or topgallant mast wrecked, not cleared | Broken at the cap below her. She hangs to leeward in her lee rigging, her head down at a set angle, with her yards and sails (each served "wrecked") hanging from her, their cloth slack. Leeward is from the served apparent wind, so she is hung on the side the wind had at the picture's tick. | `spars[].state`; the ship's file for the cap and her dependents; `wind.apparent_angle` |
| A lower mast or the bowsprit wrecked, not cleared | Two forms, for the lead (section 3, question 1). (a) As a topmast: broken a set share above the deck, the wreck fallen to leeward across her lee rail and held there by its rigging, above the water. (b) Over the side in the water alongside, only once the game holds that it lies there and drags. | the same |
| A yard wrecked | Broken in the slings, as the game's own words have every yard: each half hangs from its lift by its yardarm, the inner ends down along the mast, her sail (served "wrecked") draped from both halves. | `spars[].state`; the ship's file |
| A sail with her sheet parted | Flying from her yard, her clew free and the cloth streaming to leeward, flapping on the game's clock. Her belly is nil, as the physics has her. | the sail "loosed" with her sheet "parted"; the flogging served, when it is (section 3) |
| A sail blown out | In ribbons from her head: the cloth cut in strips down from the yard, their lengths by a hash of her id, to a set share of her drop; flapping, with no belly. | `sails[].state` |
| Holes in a sail | Round holes of the shot's size in her cloth, their count from her holed share, their places by a hash of her id. | the share of `holed_m2`, once served |
| A shot hole in the hull | As the pilot: on her side at its place, a plugged one in its own colour, cut at the waterline. | `damage.holes[]` |
| A gun dismounted | As today: the barrel off its carriage on the deck at its port. Its angle by a hash of the gun's id, not one angle for all. | `guns[].state` |
| Colours struck | As today: no ensign. | no flags served |
| Colours shot away | Not drawn until the game holds it (section 3). | |
| A parted shroud, stay or backstay | Its ends hanging from where it was set up, once the standing rigging is drawn: neither view draws it now, and section 5 proposes it with this step. | `lines[].state` |
| Sprung or fished | Fished: the fishes and woolding at her middle, once the game holds it. Sprung: nothing; a number is not a place. | `condition`; a flag, once held |
| A jury mast | Drawn at her served length, with its stump, once served. | `Spar.jury`, once served |
| Water in her | Her waterline higher on her side, by her served draught, once served. | `water_in_well_m`, once served |

**The cloth (V-g43).** A sail's flapping and her ribbons are cloth for the look alone, drawn only
for a state the game holds: "loosed" with her sheet "parted", or "blown_out". The cloth never
gives a sail a shape the physics lacks. A sail with a belly is never drawn flogging.

## 3. Where the state is too coarse for an honest drawing

These are the engine's questions, for the lead, and for the owner where they touch what a ship
does. The drawing in section 2 stands without them; each answer lets it be truer.

1. **Where a wreck lies.** No side, no place, nothing saying aloft, alongside or in the water.
   - What the game would hold: on the wrecking, the side it falls (to leeward by the apparent wind
     at that moment, or the side the shot came from) and where (in its rigging aloft, alongside,
     or on deck). Served as two words beside "wrecked".
   - Whether the physics acts as the picture shows: a wreck drawn alongside in the water and
     sailed past unhindered is the picture and the game parting. If the owner wants the wreck
     alongside, it needs its drag in the water, pulling her toward that side and slowing her,
     until cleared. That is physics, the owner's word before a line is built, as step 19's is.
   - "Cleared" would say "on deck" or "over the side". Today the class decides it and it is not
     kept.
2. **Where a spar broke.** No height is held, only the spar that carried away and what depends on
   her. Held as a share of her length, it places the break; until then the view's rule does.
3. **Sprung, fished and jury.** Sprung is a number, with no place along her. Fished has no flag
   (a spar fished reads as one worn to 70). A jury mast is not served, and keeps the old mast's
   length. Proposed: a `fished` flag, and `jury` with its length, served with the spar.
4. **A sail.**
   - Her holes are a total area with no place or count. Serving the share is enough for the
     view's rule.
   - How much of a blown-out sail is left is not held. A share would let the ribbons be the
     game's.
   - The flogging flag is held and not served. Served, the view draws her flogging from the
     game's word, not from "loosed" with "parted".
   - Whether a sail whose sheet is gone draws is held: she is windage, not a sail drawing.
     Whether she flogs herself to pieces is not held as such. Her cloth wears three times as fast
     while she flogs, which lowers the strain she bears, but no state says she is in rags until
     she blows out. The picture follows that: flying loose, then in ribbons once "blown_out".
5. **The standing rigging.** Which shroud or stay parted is held and served. Neither view draws
   the standing rigging, so a parted one cannot be shown until it is.
6. **A gun dismounted.** Where she lies is not held; the view places her.
7. **Not served at all:** the helm shot away; the water in her and her settling; a lost anchor; a
   boat stove on the booms; colours shot away (not held either); the gear of a wrecked spar (it
   reads "belayed").

## 4. Ships in sight

An enemy's damage that can be seen is drawn as hers is, by the same code from the same state, as
far as it can be made out (nudge 165's rule).
- **A ship awake** is drawn in the pilot from her own snapshot (`awake_snap`): her spars', sails'
  and lines' states, her guns, her shot holes and her flags. So the pilot draws another ship's
  wrecks, her sails in rags, her parted lines, her dismounted guns, her shot holes and her colours
  struck. Step 6 carries this.
- **A ship asleep** is drawn in the pilot from a fresh copy of her file, whole, with no holes. Her
  far body holds her damage only as counts: hits and the weight of shot, and at her sleeping the
  numbers of spars gone, sails blown out, guns dismounted and holes (`Vessel.damage`). Those are
  carried into her parts when she wakes. A count cannot be drawn honestly: which spar is gone is
  not held.
  - Proposed: the far body keeps the ids of her spars wrecked and her sails blown out when she
    sleeps, beside the counts, and they are served as hers are. The shot she takes while asleep
    stays a count until she wakes.
  - Until then a sleeping ship's damage is not drawn, and that is said in the step's report.
- **The lookout's words,** for a station without pictures, say what the picture shows (the lead's
  rule 6). Today they say only "her colours struck", from the second level made out. Proposed, from
  the same state, each at the level from which it can be made out:
  - a mast gone, from the second level;
  - a sail in rags or flying loose, from the third;
  - shot holes in her side, from the fourth.

  The levels are judgement, the lead's to set.
- **The payload test** holds the damage served of a ship in sight to her own parts and her own
  frame: a part's id and state, a hole's place on her side, and no place of hers on the globe.

## 5. Where it falls in the steps, and its cost

It is step 13, "the damage drawn; the cloth, grander", in the plan of the steps
(`Plan-Package135-Steps.md` on `pkg-135-plan`). Its parts by what they need:

| Part | Needs | Size |
|---|---|---|
| The upper masts hanging to leeward; a yard in the slings; a sail flying from her yard; a sail in ribbons; the dismounted gun's angle by a hash | nothing of the engine: today's served state | the view: a few hundred lines in `client/shipgl.js`, with the cloth of step 5 |
| The standing rigging drawn, and a parted shroud or stay | nothing of the engine | the view: medium |
| The flogging served; a sail's holed share; how much of a blown-out sail is left | the engine to serve what it holds | small |
| `fished` and `jury` served | a flag and a length held and served | small |
| Where a wreck lies, and on which side | held at the wrecking and served | small to hold; the drawing medium |
| A wreck's drag alongside | physics | the owner's word before it is built |
| The water in her, served as her draught | the engine to serve it | small |
| A sleeping ship's wrecked spars and blown-out sails kept by id | the far body | small |
| The lookout's words of damage | the lookout | small |

**Its tests:**
- the same state gives the same picture on a fresh page and in the model's picture;
- each state in section 1's tables drawn, and a wreck cleared drawn as gone;
- a sail flapping only when the state holds it, and never with a belly;
- the payload test for the damage of a ship in sight.

**Its pictures,** beside the pilot's of the same state:
- the frigate with her fore topmast carried away, hanging to leeward;
- her main topsail's sheet shot away;
- her fore course blown out;
- a brig-sloop in sight after a broadside.

**Found while surveying, not this page's:** the opening note of `combat/hits.py` names
`extra["shot_holes"]`, which does not exist; the holes are kept in `extra["damage"]`.
