# Package 90: the ship's boat hoisted in and towed astern, for every ship (a design for the owner's rulings)

The engine's builder, 2026-12-05, for the owner's answer T-h (the lead's nudge 166). **Nothing here is built.** It is a design and a plan, for the owner's rulings and the lead's review. Named from `Report-Package90-Engine.md`.

The owner's words (T-h): "For the boat order, I think that this deserves a look as I believe some of my rulings may have been the wrong ones. The boat needn't be towed astern as a default state, the view should re-scale when the boat is towed astern or away/aboard, and the hoisting aboard/veering astern can be built to be generalized across ships. We can focus on the basic functionality first, allowing for some further refinement and expansion once the lead has their input. For now, the hoist in and veer/tow astern orders, and clearing for action towing the boats astern, visualized by the single boat for now for generality."

Read on `claude/pkg-90-served` at `c477f93b`; line numbers are of that tree. The boat as a hull of the world, manned and away, and towing the ship by her boat are package 82's (`Design-BoatAndPersonAboard.md` §5 and §6), unchanged here.

## 1. What there is today
- **A towed boat is towed for good.** `towed` is a key of a boat in her ship file (`ship/schema.py:1052`, default false), read every tick. Nothing at run time can take her in or put her out.
- **No committed file tows a boat** (`tests/test_probes_90.py`, `KEY_CARRIERS["towed"]`). Only her two files on her branch do, by decision 11 (`DesignProposal.md:606`) and her design's §11 (`Design-Ship-Tartane.md:845-847`).
- **The generator has no `towed` slot.** A boat is a tuple in each builder (`tools/gen_ships.py:4116`, `Builder.boats` at 1255-1278), and no committed builder writes `towed`. Her builder writes it on her branch.
- **A boat in tow** (`world/boats.py:969-1016`, `_in_tow`, `keep_in_tow`):
  - She drags on the ship's way, by her own hull, at 0.6 of its resistance (`physics/integrate.py:144-150`, `TOW_WAKE_FACTOR`).
  - Towed too fast, she is said to sheer about and ship water. That is words only, with no loss (`_towed_too_fast`).
  - A shot amidships staves her and cuts her adrift (`combat/hits.py:230-253`).
  - She is not in tow when away, lost, or stove, **or with no hull file of her own**. The errands' boat (the largest) has a file only on the brig, the cutter, the frigate and the lugger: on the other eleven ships she could never be in tow.
- **Her errands** (`send the boat`, `lay out a kedge`) take her from where she is (`evolutions/scripts.py:12215-12246`):
  - from the tow, she is hauled up alongside in 60 s and veered astern again in 60 s (`BOAT_HAUL_ALONGSIDE_S`, `BOAT_VEER_ASTERN_S`);
  - from the booms, she is hoisted out in 300 s and hoisted in again in 300 s (`BOAT_HOIST_OUT_S`, `BOAT_HOIST_IN_S`; `ports.py:308-315`).
  - Neither looks at the way, the wind or the sea. Manning her does (`man_boat`: 3 kn of way in tow, 2 kn from the booms; `boats.py:73, 83`).
- **Clearing for action** secures the boats where they lie and moves nothing (`evolutions/action_scripts.py:143-179`, package 127). Its line is "The boats griped fast on the booms; the ship is clear." (pinned on the brig, `tests/test_words_and_waits.py:405-429`). Its boats share is 0.2 of her clearing time: 180 s in a frigate, 60 s in a cutter.
- **The viewer** draws a towed boat 12 m astern on her painter while the snapshot says `in_tow` (`client/projection.js:4325-4410`). Her box is in the frame always, "so that the view does not rescale as she is sent away and comes back" (4337-4339, 4372). That is T-f's fixed frame, taken for the boat by the same convention (`Report-Package90-Viewer.md:911-916`).
  - It is pinned by `tests/test_view_geometry.py:8831` (`away["frame"] == in_tow["frame"]`).
  - The served graph names towed boats alone, and the snapshot gives `in_tow` alone (`api/queries.py:325-329, 614-627`).
- **Fault 69:** "hoist out the boat" is read as `set` (whose synonym is "hoist") and refused "There is no such part as the out in this ship."

## 2. The design

### 2.1 Where her boat is: a state, aboard by default
- **A ship's boat has a place at run time:** aboard (griped on the booms), in tow (veered astern on her painter), away (on an errand, as now), or lost (as now). `BoatState` (`world/ports.py`) already holds `away` and `lost` for her one boat. It gains `in_tow`, kept in the checkpoint; a checkpoint of before reads as her file says.
- **Every ship starts with her boat aboard.** A boat's `towed: true` in a file is read once, at the world's start, as "starts in tow", for a scenario that wants one so.
  - Her two files drop `towed: true` (her builder's, one line each, through her own builder on her branch). Every committed file is unchanged, since none sets it.
  - This revisits decision 11 and T-bt, as T-h asks.
- **One boat stands for all, for now:** the errands' boat, the largest (`errands_boat`), the one `send the boat` sends and `BoatState` stands for.
- **A boat with no hull file of her own** (the launch of eleven ships of today) is towed by a stand-in hull: the committed boat file nearest her in kind and length (`data/ships/boat-*.yaml`: cutters of 23 and 28 ft, launches of 25 and 31 ft, a yawl of 16 ft). It is chosen in the engine (`_towed_hull`), not written into the files. That is choice Q2 below.

### 2.2 Two orders, for every ship
Both are ship verbs of the boat, beside `cut the boat adrift` and `tow her with the boat` (`orders/boat.py:50`). Each is an evolution, as her errands are: it can be belayed, and its line says where the boat is left. Both are said in the boat's name, as her errands' lines are.

**`hoist in the boat`**, also "hoist the boat in", "hoist the boat aboard", "haul the boat aboard", "take the boat aboard" and "get the boat in".
- **Time:** hauled up alongside, 60 s, then hoisted in, 300 s (`BOAT_HAUL_ALONGSIDE_S`, `BOAT_HOIST_IN_S`). These are the port's own figures, as her errands use them.
- **Hands:** `send the boat`'s, 11 ordinary of the forecastle, afterguard and waisters. A company short of them takes longer by the runner's factor, as her errands do.
- **Said:**
  - on start, "Haul the launch up alongside and hoist her in.";
  - when done, "The launch hoisted in and griped on the booms." (the gripes of clearing's line).
- **Refused:**
  - no boat, away or lost, in `send the boat`'s own words (`dealings.py:2775-2799`): "She carries no boat: the ship's file lists none.", "The launch is away already.", "The launch is lost: …; a new one is the yard's.";
  - the boat aboard already: "The launch is aboard, griped on the booms.";
  - over 3 kn of way (`HAUL_ALONGSIDE_WAY_MS`, as manning a towed boat): "She has too much way to haul the launch alongside; heave to or shorten sail first.";
  - a sea that would swamp her, the table `tow her with the boat` refuses by (`SWAMP_STATES_SMALL`, `_LARGE`; `boats.py:91-93`): "Too much sea to hoist the launch in; she would be stove against the side." That is choice Q4.

**`veer the boat astern`**, also "tow the boat astern", "stream the boat astern", "hoist out the boat" and "hoist the boat out". The last two mend fault 69: the boat hoisted out and left in the water is towed astern.
- **Time:** hoisted out, 300 s, then veered astern, 60 s (`BOAT_HOIST_OUT_S`, `BOAT_VEER_ASTERN_S`).
- **Hands:** the same 11.
- **Said:**
  - on start, "Hoist out the launch and veer her astern on her painter.";
  - when done, "The launch veered astern on her painter."
- **Refused:**
  - no boat, away or lost, as above;
  - the boat in tow already: "The launch is towing astern on her painter already.";
  - over 2 kn of way (`HOIST_OUT_WAY_MS`, as manning a boat from the booms);
  - a sea that would swamp her, as above: "She would swamp astern in this sea."
- **`veer the boat` alone** stays the cable's (`veer cable`, "Veer how much?"). The boat's words all name "astern".

**Belayed:**
- belayed before the boat is in the water, she is left aboard;
- belayed after, she is left in tow or alongside, as her errands' belay words already say (`dealings.py:3069-3074`).

### 2.3 Clearing for action tows the boat astern
- **In its boats share**, clearing for action hoists the boat out and veers her astern where her way and the sea allow (the limits of `veer the boat astern`). It is said "The launch hoisted out and towing astern on her painter; the ship is clear."
  - All hands are at the work, so it is done in the share's own seconds (180 s in a frigate). Her clearing takes no longer than today. That is choice Q3.
- **With too much way or sea**, she is left griped on the booms and said so: "The launch left griped on the booms, too much way on her to hoist her out; the ship is clear." The player can then heave to and give `veer the boat astern`.
- **A boat in tow already** stays so, said as today. A lost boat is said lost, as today.
- **A shot amidships staves a boat in tow** and cuts her adrift, as today (`combat/hits.py`). Once she is towed, that is what clearing guards against. A boat on the booms is "stove on the booms by a shot", as today.
- **Package 127's line** ("No boat is hoisted out by clearing for action") is replaced, and the brig's pin moves, old beside new (§4).

### 2.4 Her drag, and her errands from aboard or from the tow
- **The drag is unchanged:** the physics sums what `keep_in_tow` keeps, and nothing under `physics/` changes.
  - `_in_tow` reads her state (in tow, and not away, lost or stove), not her file's `towed`.
  - The stand-in hull of §2.1 gives a launch with no file her drag.
  - The words when towed too fast are unchanged.
- **`send the boat` and `lay out a kedge` start from where she is,** as they do today by her file: from the tow, hauled alongside in 60 s; from the booms, hoisted out in 300 s.
  - Back, she goes where she came from: veered astern again, or hoisted in. Only the source of "where" changes, from her file to her state.
- **`go to the boat`, `come alongside`, `tow her with the boat` and `cut the boat adrift`** keep their meanings and their way limits.

### 2.5 The viewer, a short list for the viewer's builder
1. **Every ship's boat is served.** The graph names her one boat for every ship that carries one (id, name, length). The snapshot gives her place (`aboard`, `in_tow`, `away`, `lost`), with `in_tow` kept as it is.
2. **She is drawn astern on her painter**, 12 m as now (`TOWED_ASTERN_M`), while she is in tow, for every ship, by the drawing V3 has.
3. **The view rescales** when she is veered astern, hoisted in, or sent away. Her box is in the frame while she is drawn, and out of it when she is aboard or away. This revisits T-f's fixed frame for the boat alone (`projection.js:4337-4339, 4372`). The lateen yard's fixed frame stays as ruled.
4. **The pin `test_view_geometry.py:8831` moves**, old beside new: away and in tow no longer give the same frame. `8848` ("no committed file draws a boat") moves with the first boat veered astern in a test.
5. **Aboard, she is not drawn** for now (§3).

### 2.6 The split, and the tests at each cause's level
- **Engine (mine):**
  - `world/boats.py`: her place, `_in_tow`, `_towed_hull`'s stand-in, the two actions;
  - `world/ports.py`: `BoatState.in_tow` and its words;
  - `world/dealings.py`: her errands' "where she came from", and the words;
  - `orders/boat.py`: the two ship verbs and fault 69;
  - `evolutions/scripts.py`: the two scripts;
  - `api/queries.py`: the served fields.
- **Engine, not in my row, to be named before I touch them (the stop rule):**
  - `data/vocabulary.yaml`, for the words;
  - `data/evolutions/hoist_in_boat.yaml` and `veer_boat_astern.yaml` (new), for crew and time, as `send_boat.yaml` holds its own;
  - `evolutions/action_scripts.py` and `data/evolutions/clear_for_action.yaml`, for clearing. The YAML's comment "the boats hoisted out to tow astern" becomes true;
  - `ship/schema.py:1050`, whose comment "read by nothing yet" is stale;
  - the grammar page and `docs/primer/26-the-boat.md`, which `tests/test_grammar_book.py` asks of every verb.
- **Ship files:** her two files drop `towed: true`, through her builder. Nothing else.
- **Viewer:** `client/projection.js`, `client/shipview.js`, `tests/test_view_geometry.py`, as in §2.5.
- **Tests:**
  - **The place and the drag** (`tests/test_boat_towed.py`, its probe set aboard by default):
    - she starts aboard, with no drag and not served in tow;
    - `veer the boat astern` puts her in tow at 360 s, with the drag on;
    - `hoist in the boat` puts her aboard at 360 s, with the drag off;
    - each refusal is pinned by its words;
    - a checkpoint either side of each;
    - the stand-in hull's drag on a ship with no boat file, the bilander.
  - **Her errands:** sent from each place, the 60 s against 300 s, and back to where she came from. The existing tests at 87 and 130 are read again with her veered astern first.
  - **Clearing:**
    - the brig in tow at the share's end, the drag on, and the line;
    - with 3 kn of way, left on the booms, said;
    - the brig's old pin moved, old beside new.
  - **The words:** "hoist out the boat" is understood, which is fault 69 mended. "veer the boat" still asks how much.
  - **Today's twenty:** byte for byte where the new words are not given and she is not cleared for action. Clearing for action moves for every ship with a boat (her line, her drag afterwards). I would measure it on the twenty, old beside new, and declare it.

## 3. Left for after the lead's input
- each boat her own place, drag and drawing, and a string of boats astern (one stands for all today);
- the captain hoisting the boat in, or veering her long, in a blow (her design §11, JUDGEMENT; `world/captains.py` is not mine);
- a boat in tow swamped or lost in a sea, which today is words alone at speed;
- the boat drawn on the booms when aboard;
- the errands' boat (the largest) against the boat `go to the boat` mans (the first with a file). On the merchant brig these differ: the long boat against the jolly boat;
- the stand-in hulls against the generator writing a `file:` for every boat;
- a boat cast adrift in a chase.

## 4. The owner's choices
Each is a plain question, with my pick and what a player sees either way.

**Q1. Does every ship start with her boat aboard, with no way for a file to start her in tow?**
- My pick: aboard always by default, the file's `towed: true` kept as "starts in tow" for a scenario that wants it. Her two files drop it.
- A player sees every ship of today and the tartane start with the boat on the booms either way. The key only matters to a scenario's author.

**Q2. A ship whose boat has no hull file of her own (eleven of today's fifteen with boats): tow her by a stand-in hull, or refuse?**
- My pick: a stand-in, the committed boat file nearest her in kind and length.
- With it, a player can veer any ship's boat astern and sees her drawn and feels her drag.
- Refused, eleven ships answer "The long boat cannot be towed", and only four ships and the tartane can tow.

**Q3. Clearing for action: within its own time, or longer by the hoist?**
- My pick: within its boats share (180 s in a frigate), all hands at the work.
- A player sees clearing take as long as today and the boat astern at its end.
- The other way, clearing takes up to five minutes longer in a frigate, and the drum beats later.

**Q4. Clearing, or `veer the boat astern`, with way on (over 2 kn) or in a sea that would swamp her?**
- My pick: the boat left on the booms and said so, and the order refused in words that say what to do.
- A player cleared for action in a chase under all plain sail keeps the boat aboard (said), with no drag, and a shot may stave her on the booms.
- The other way, she is towed whatever her way, and her drag (a launch's, some tenths of a knot) slows the chase.

**Q5. `hoist in the boat` in a heavy sea: refused, or always allowed?**
- My pick: refused in the seas that would swamp her, as `tow her with the boat` is.
- A player must hoist the boat in before the sea gets up, as a seaman would.
- Allowed, she is hoisted in in any sea, and nothing is lost by waiting.

**Q6. "hoist out the boat" (fault 69): the same as `veer the boat astern`, or refused with the errands named?**
- My pick: the same. Hoisted out and not sent, she is towed astern.
- A player who types it sees her hoisted out and veered astern, not "There is no such part as the out".

**Q7. The view's rescale: at a step when she goes into or out of the tow, or eased over some seconds?**
- My pick: a step, the viewer's builder's to refine.
- A player sees the ship drawn smaller the moment the boat is veered astern, and larger again when she is in, or eased between the two.
