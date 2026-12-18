# Report: carried fault 142, the fight on deck in a checkpoint, and the guard over a ship's `extra`

Branch `claude/pkg-142`, from the trunk at 30f89cf0. Asked by the lead on 18 December 2026 (15:28 UTC); the ground report was read and the build given at 15:40 UTC, with one change (the guard lands green, by a ratchet) and three small things. Every run here is on Python 3.11.18, on this container's four cores.

## 1. The fault

After a boarding no checkpoint of that game was read back. The fight on deck (`combat.boarding.Fight`) is one object in both ships' `extra`, kept there when the fight is over. It held both `Ship`s and both worlds: `attacker_world` was the attacker's hull façade (`world.own`), `defender_world` the other ship's crew. Its name was not admitted, so the checkpoint was refused by it. Admitted by name alone, the checkpoint is read but its World is not rebound: on the trunk's `Fight` with its name admitted, the boarding world's checkpoint is refused with `AttributeError: played_under` (measured here, `replay._rebind` meeting a hull façade inside a ship's `extra`).

## 2. The mend

- **The Fight made plain data.** It keeps `attacker_id` and `defender_id` (it had both) and no ship or world. `sides(f, world)` finds the two ships and their worlds by those ids from either side's world, by the roads the module already used (`_other_body`, `_other_world`). Measured before the change, from both the World and the hull, for a boarding each way: each finds the very ship and world the `Fight` held.
- **One function for which side a ship is on**, `side_of(f, ship, world)`, in `boarding.py`. No reader asks `f.attacker is ship` or `f.defender is ship` any more: `cast_off`, `boarders_away`, `repel`, `describe`, and the captains' `_damage_work` (`world/captains.py`). The round (`_round`), the crossing fire and the fight's end (`_end`, `_officer_on_her_deck`, `_possess_the_deck_won`) are given the world that ticks and find the sides by it.
- **The name admitted by its tool**: `python tools/checkpoint_names.py --write --jobs 4` (922 s here). The diff of `freesail/core/checkpoint_names.py` is one line, `("freesail.combat.boarding", "Fight")`: 336 names before, 337 after.
- **The census holds a boarding** (`boarding_world`): the frigate at quarters, a French frigate crewed ten metres off her beam at quarters too (as `tests/test_fight.py` lays her), grappled, the small arms served out, the boarders away and a round fought, the fight on. And the everyday orders (`orders_world`, section 4). Truth 7-606 has both cases; its move is in `docs/dev/TuningNotes.md`, old beside new.
- **Truth 7-908 e** (`tests/test_boarding_checkpoint.py`): the boarding world's checkpoint read back MID-FIGHT (round 1, the fight not over) and after it (ten minutes on, the fight decided, the `Fight` kept on both ships). Each time every hull's log digest is the play's, the fight as both ships hold it is the same (one object on both, its count, its sides by `side_of`), and both again after ten minutes sailed on. It fails on the trunk (`CheckpointRefused`: the checkpoint names `freesail.combat.boarding.Fight`). 19.6 s, in the slow tier's list.
- The `Fight` is not taken off the ships at the fight's end.

**The lead's reader's "five modules".** The importers of `combat.boarding` besides itself are seven: `agents/director.py` (its figures for the director's brief), `api/damage_readings.py` (`describe`), `combat/action.py` (`boarding.tick` each tick), `evolutions/fight_scripts.py` (the grapple's range and `grapple`), `orders/fight.py` (the orders: `cast_off`, `boarders_away`, `repel`), `world/captains.py` (`fight_of` twice) and `world/prizes.py` (the rising's figures). Of these only `captains.py` read the `Fight`'s ships (`f.defender is ship`); the others take functions or figures, which keep their signatures. I take the reader's five to be those that reach the fight through `boarding`'s functions (`action`, `orders/fight`, `damage_readings`, `captains`, `fight_scripts`); none of them changes but `captains`. One test read the `Fight`'s ships: `tests/test_fight.py`'s cast-off test (`f.defender is w.ship`), now `B.side_of(f, w.ship, w) == "defender"`.

## 3. The guard

### 3.1 The register

`freesail/core/extra_stores.py`: every place the code stores into a ship's `extra`, by its module and its key as the code writes it (a string by its words, a module's constant by its name), and what holds it:
- `WORLD`: the census world that plays it (`tools/checkpoint_names.py`'s jobs, by `job_name`);
- `GONE`: taken out within the call that makes it, with the place that takes it out;
- `EMPTY`: an empty `extra` given whole, holding no store;
- `WANTING`: no census world plays it yet, with one line on what would;
- `FAULT`: shown not to read back, by its carried number (none today).

Its head says, in plain sentences, what a builder does when the fast half fails on a new store: name the census world that plays it, or add one beside the others, run the slow half and the checkpoint's census, or say where it is taken out; a new store is never added as wanting.

Today: 127 rows from 153 places in 48 modules. 87 rows name a world (12 worlds), 2 are gone within their call (the order's actor, taken out in `World._submit_awake`'s `finally`; the ship factory's `on_world`, taken out by the replay as the World is made), 2 are empty extras (every ship's own, made at her making; a stand-in in `captains.spares_of`), and **36 want a world** (`WANTING_A_WORLD = 36`, `KNOWN_FAULTS = 0`).

### 3.2 The fast half: the store that does not exist yet

`tests/test_extra_stores.py::test_every_store_into_an_extra_is_in_the_register` reads the syntax of every module under `freesail/` that names `extra` or a dict `ex` (`tools/extra_stores.py`) and fails:
- on a store with no row, naming its module, line and key, and pointing at the register's head;
- on a row whose store the code no longer makes;
- when the rows wanting a world are more than `WANTING_A_WORLD` (a store added as wanting, or a row made wanting), and when they are fewer and the pin has not followed (asking for it to be lowered); the same for `KNOWN_FAULTS`.

So a new store is found at the builder's own fast run, strict from the first day, and the debt can only shrink. A second fast test checks that every world a row names is one of the census's.

It takes 2.7 s here, scanning, with other runs beside it (not "under a second", as my ground report said: the package is some 6 MB of source, and parsing what names `extra` is most of it).

**Plants**, each put in alone and taken out again; each failed the fast half:
- a new `ship.extra["new_thing"] = 1` in `boarding.py`;
- the same through a local name (`ex = ship.extra; ex["new_thing"] = 1`);
- by `setdefault`, and by `update({...})`;
- into a dict handed to a function as `extra` (`boats._towed_too_fast`);
- both of `boarding.py`'s stores of `"fight"` taken out (the row stale);
- a row made wanting (37 for 36);
- a wanting row given a world with the pin not lowered (35 for 36).

### 3.3 The slow half

`test_each_census_world_holds_its_stores_and_its_checkpoint_reads_back`, one case for each world a row names: the world played, each key the register gives it held by one of its ships at the checkpoint, the checkpoint written and read back with the World's and every hull's log digest the play's, and both again after five minutes sailed on. In the slow tier's list. Its twelve worlds took 2.8 s to 86 s each (the wardroom the dearest) with four workers.

Before the register was made, every short census world was surveyed the same way (70 worlds: the kept checkpoints, the kept saves played on, every scenario at ten minutes, the fight, the port, the far world and the made worlds). **Every one read back to the same digests and sailed on the same**, the boarding with the mend. So no store is held as a known fault today, and none is brought to the lead as a new one.

The slow half checks a row's world by the key, not by the module that wrote it: a key two modules write (`"struck"`, `"leak_m_per_h"`) is held when either does. Where the module matters it is said in the row: `boarding._end`'s `"struck"` (a deck carried from a far sail with no company) is wanting, though the orders world holds `"struck"` by the colours struck.

### 3.4 What the scan cannot see

It sees a store by the forms its head lists: `X.extra[k] = v` (and `+=`), `getattr(X, "extra")[k]`, `setdefault`, `update`, `__setitem__`, the same through a name the function binds to an `extra` (by `or` or a conditional too), into a dict a function is handed as `extra` or `ex`, and the whole `extra` given (`X.extra = {...}`, `|=`). It cannot see:
- an `extra` handed to a function under another name and written there (`def put(store, k, v): store[k] = v`, called with `ship.extra`);
- an `extra` reached through a container or another object (`extras = [s.extra for s in ships]; extras[0][k] = v`, or `self.ship_extra = ship.extra` kept and written in another method);
- `dict.__setitem__(ship.extra, k, v)`, `setattr` or `vars()` on it;
- a store a module makes by executing text (none does).
I found none of these in the code today (by the scan's net and a text search for the last three); they are listed so that they are not believed absent.

### 3.5 The rows wanting a world (36)

Each wants a census world that plays it; one line each on what would.

| Module | Key | What would play it |
|---|---|---|
| `freesail.combat.action` | `'outlaw'` | a ship known for an outlaw by her colours, in a fight |
| `freesail.combat.boarding` | `'struck'` | a deck carried by boarders from a far sail with no company of her own modelled |
| `freesail.combat.hits` | `'helm_lost'` | a fight on until a shot carries away her wheel |
| `freesail.evolutions.repair_scripts` | `'helm_by_tackles'` | her helm lost and the relieving tackles rove |
| `freesail.evolutions.repair_scripts` | `'helm_rate_share'` | her helm lost and the relieving tackles rove |
| `freesail.evolutions.scripts` | `'boxed_off'` | kept full and by and boxed off |
| `freesail.evolutions.scripts` | `'hove_to'` | a ship hove to and held so at the checkpoint |
| `freesail.evolutions.scripts` | `'in_irons_s'` | kept full and by and caught in irons |
| `freesail.evolutions.scripts` | `'lying_to.hands'` | a ship lying to with her hands told off to it (a gale's lying to) |
| `freesail.evolutions.scripts` | `LATEEN_CAST` | a lateen ship luffing until her yard is cast |
| `freesail.evolutions.scripts` | `LATEEN_IN_IRONS` | a lateen ship caught in irons coming about |
| `freesail.evolutions.scripts` | `LATEEN_LEFT_ABACK` | a lateen ship's wear given up, left aback |
| `freesail.evolutions.scripts` | `LATEEN_PRACTICE` | a lateen ship's yards practised (a xebec's or polacre's practice set) |
| `freesail.orders.crew` | `WATCH_CALLS` | the watch called by an officer's order while the watch below sleeps |
| `freesail.orders.fight` | `'laying_aboard'` | lay her aboard given against a ship in range |
| `freesail.orders.storm` | `KEPT` | a gale with the jibs kept on her |
| `freesail.orders.storm` | `PENDING` | a gale's storm canvas ordered and pending |
| `freesail.orders.storm` | `SEEN` | a gale with the jibs kept on her |
| `freesail.orders.verbs` | `YARDS_BY_HAND` | the yards braced by hand |
| `freesail.physics.integrate` | `'by_hand'` | the yards braced by hand |
| `freesail.physics.sails` | `'by_hand_full'` | the yards braced by hand, full |
| `freesail.physics.sails` | `LATEEN_PRESSED` | a lateen yard pressed past its strain in a breeze |
| `freesail.physics.sails` | `RIG_KEY` | a rig held for the sails' forces between ticks (a lateen or settee rig) |
| `freesail.world.boats` | `'boat_in_tow'` | a boat in tow astern |
| `freesail.world.boats` | `'tow'` | a boat towing her |
| `freesail.world.boats` | `TOWED_TOO_FAST` | a boat in tow at a speed that swamps her |
| `freesail.world.captains` | `SPAR_WORK_WEATHER_HELD` | a captain holding spar work for the weather in a gale |
| `freesail.world.crews` | `'far_danger_tick'` | a far ship in danger, a lee shore under her |
| `freesail.world.fishing` | `'gear_drag'` | a fishing ship crewed with her gear out |
| `freesail.world.ground` | `'aground'` | a ship run aground |
| `freesail.world.ground` | `'leak_m_per_h'` | a ship run aground and leaking |
| `freesail.world.hail` | `'hail_pending'` | a hail made and its answer pending |
| `freesail.world.orders` | `'glass_broken'` | the glass broken by a world order's effect |
| `freesail.world.relations` | `CHANGED_HANDS` | a mark that changes hands, a prize retaken |
| `freesail.world.water` | `'foundered'` | a ship foundered |
| `freesail.world.water` | `'leak_m_per_h'` | the leaks stopped after a hole |

Giving each a world is a census world apiece in most cases (a gale, a lateen ship, a boat in tow, a ship aground or foundered, a hail pending). The orders world (`orders_world`: the well sounded, cleared for action, the watch called, hove to and filled away, kept full and by, the colours struck; 45 minutes, 10 s) was the cheap one and gave five rows their world; the rest I list, as the lead asked.

## 4. Truth 7-606's census

Two cases more: `a-boarding` (`census_of_boarding`) and `the-everyday-orders` (`census_of_orders`). The list is the tool's, written with the boarding in the census (one name more); the orders world was added after, and its 7-606 case passing shows it holds no name the list lacks.

## 5. What was run, and on which tree

(Filled at the end.)
