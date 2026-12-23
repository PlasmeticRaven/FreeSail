# Report: carried fault 142, the fight on deck in a checkpoint, and the guard over a ship's `extra`

Branch `claude/pkg-142`, from the trunk at 30f89cf0. Asked by the lead on 18 December 2026 (15:28 UTC); the ground report was read and the build given at 15:40 UTC, with one change (the guard lands green, by a ratchet) and three small things. Every run here is on Python 3.11.18, on this container's four cores.

## 1. The fault

After a boarding no checkpoint of that game was read back. The fight on deck (`combat.boarding.Fight`) is one object in both ships' `extra`, kept there when the fight is over. It held both `Ship`s and both worlds: `attacker_world` was the attacker's hull façade (`world.own`), `defender_world` the other ship's crew. Its name was not admitted, so the checkpoint was refused by it. Admitted by name alone, the checkpoint is read but its World is not rebound: on the trunk's `Fight` with its name admitted, the boarding world's checkpoint is refused with `AttributeError: played_under` (measured here, `replay._rebind` meeting a hull façade inside a ship's `extra`).

## 2. The mend

- **The Fight made plain data.** It keeps `attacker_id` and `defender_id` (it had both) and no ship or world. `sides(f, world)` finds the two ships and their worlds by those ids from either side's world, by the roads the module already used (`_other_body`, `_other_world`). Measured before the change, from both the World and the hull, for a boarding each way: each finds the very ship and world the `Fight` held.
- **One function for which side a ship is on**, `side_of(f, ship, world)`, in `boarding.py`. No reader asks `f.attacker is ship` or `f.defender is ship` any more: `cast_off`, `boarders_away`, `repel`, `describe`, and the captains' `_damage_work` (`world/captains.py`). The round (`_round`), the crossing fire and the fight's end (`_end`, `_officer_on_her_deck`, `_possess_the_deck_won`) are given the world that ticks and find the sides by it.
- **The name admitted by its tool**: `python tools/checkpoint_names.py --write --jobs 4` (922 s here). The diff of `freesail/core/checkpoint_names.py` is one line, `("freesail.combat.boarding", "Fight")`: 336 names before, 337 after.
- **The census holds a boarding** (`boarding_world`): the frigate at quarters, a French frigate crewed ten metres off her beam at quarters too (as `tests/test_fight.py` lays her), grappled, the small arms served out, the boarders away and a round fought, the fight on. And the everyday orders (`orders_world`, section 4). Truth 7-606 has both cases; its move is in `docs/dev/TuningNotes.md`, old beside new.
- **Truth 7-908 e** (`tests/test_boarding_checkpoint.py`): the boarding world's checkpoint read back MID-FIGHT (round 1, the fight not over) and after it (ten minutes on, the fight decided, the `Fight` kept on both ships). Each time every hull's log digest is the play's, the fight as both ships hold it is the same (one object on both, its count, its sides by the ids alone, the World's hull of each id holding that ship, and as each ship's reading says them), and both again after ten minutes sailed on. It fails on the trunk as it stands (`CheckpointRefused`: the checkpoint names `freesail.combat.boarding.Fight`); with the name admitted alone, `AttributeError: played_under`. 25 s, in the slow tier's list.
- **The sides whichever hull the drivers follow** (found by my reader of 6e23ae0b, section 6). The fight first found its ships by the module's old roads, through the sea as the followed hull sees it (`HullView`), which lacks her own body: with the drivers following one side, the fight lost that side. Following the French frigate as she boarded the player's ship, both ships read as the defender, the cast-off was refused ("Her boarders are on our deck") and the fight went on to "carried" where the trunk's ended "repulsed"; with two far ships fighting it crashed. The ships are found now by the World's own hulls, by id (`_hull_by_id`), and by the old road only for a ship kept in no hull. **Truths 7-908 f and g** pin the sides and the outcomes to the trunk's figures (30f89cf0, whose `Fight` held both ships and could not lose a side), for the player's ship boarded with the boarder followed (f, 18 s) and two far ships fighting, followed neither, one and the other (g, 38 s). Both fail on 6e23ae0b (`('defender', 'defender') == ('attacker', 'defender')`) and pass on the trunk and on the mend. In the slow list. (The sides those two assert are the readings', which `side_of` makes; what holds `side_of` to the truth there is the outcome and the losses pinned to the trunk's, and in 7-908 e the ids.) A residual, found by my second reader and not reached: a hull not in the full shape is left to the sea's road, as the trunk's fight took its defender, so a live fight with one ship asleep would lose her side; the two ships lie ten metres apart and a hull sleeps by her distance from the followed one, and following a ship sixty kilometres off left both awake.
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

Today: 128 rows from 154 places in 48 modules. 74 rows name a world (11 worlds), 4 are taken out within their call (the order's actor, in `World._submit_awake`'s `finally`; the ship factory's `on_world`, by the replay as the World is made; the rig held for a tick's forces, in `integrate.step`'s `finally`; the ground tackle's stand-in reading, in `ground_tackle.check`'s `finally`), 2 are empty extras (every ship's own, made at her making; a stand-in in `captains.spares_of`), and **48 want a world** (`WANTING_ROWS`, `WANTING_A_WORLD = 48`; `FAULT_ROWS` empty, `KNOWN_FAULTS = 0`).

The count is 48, not the 36 of 6e23ae0b, because 6e23ae0b's register said more than was true (section 3.3): 12 rows more want a world than it said, one store it had missed is added wanting, one row it called wanting is taken out within its call, and two wanting rows are paid. Each row's world was shown by the lines it runs, not by the key it holds.

### 3.2 The fast half: the store that does not exist yet

`tests/test_extra_stores.py::test_every_store_into_an_extra_is_in_the_register` reads the syntax of every module under `freesail/` that names `extra` or a dict `ex` (`tools/extra_stores.py`) and fails:
- on a store with no row, naming its module, line and key, and pointing at the register's head;
- on a row whose store the code no longer makes;
- on a wanting row the pinned debt does not name (`WANTING_ROWS`): a new store rowed as wanting fails though an old one is paid at once and the count kept;
- when the wanting rows are fewer than the pin names, asking for the paid ones to be taken out of `WANTING_ROWS` and `WANTING_A_WORLD` lowered to match; the same for `FAULT_ROWS` and `KNOWN_FAULTS`.

So a new store is found at the builder's own fast run, strict from the first day, and the debt can only shrink, by name. A second fast test checks that every world a row names is one of the census's.

It takes 3.3 s here, against 2.7 s for 6e23ae0b's scan on the same machine at the same hour (the hand-offs between functions are followed now, section 3.4). Not "under a second", as my ground report said: the package is some 6 MB of source, and parsing what names `extra` is most of it.

**Plants**, each put in alone and taken out again; each failed the fast half:
- a new `ship.extra["new_thing"] = 1` in `boarding.py`;
- the same through a local name (`ex = ship.extra; ex["new_thing"] = 1`);
- by `setdefault`, and by `update({...})`;
- into a dict handed to a function as `extra` (`boats._towed_too_fast`);
- into a dict handed to a function of the module under another name, by place (`_put(ship.extra, 1)` writing `store["planted"]`) and by keyword (`_put(1, store=ship.extra)`);
- through a name bound by a tuple (`ex2, n = ship.extra, 1`), by a loop over extras (`for e in (a.extra, b.extra)`), and in a function nested in the one that binds it;
- both of `boarding.py`'s stores of `"fight"` taken out (the row stale);
- a row made wanting (37 for 36, on 6e23ae0b);
- a wanting row given a world with the pin not lowered (35 for 36, on 6e23ae0b);
- a real new store rowed as wanting while an old wanting row is given a world, the count kept: failed on the name ("Rows want a world that the register's pinned debt does not name: [('freesail.combat.boarding', "'planted'")]").

### 3.3 The slow half, and what the rows' worlds were shown by

`test_each_census_world_holds_its_stores_and_its_checkpoint_reads_back`, one case for each world a row names: the world played; each key the register gives it held by one of its ships at the checkpoint, in her `extra` or in an `extra` held in it (the hull state's, `ship.extra["hull"].extra`, which the helm's and the evolutions' stores write into: my reader showed that the case could never show those rows held); no key of a row said to be taken out within its call held there (a key another row writes too left to that row); the checkpoint written and read back with the World's and every hull's log digest the play's; and both again after five minutes sailed on. In the slow tier's list. A plant: the practice world's own store (`combat.marks 'practice'`) marked as taken out failed it ("practice holds stores the register says are taken out").

**The rows' worlds, traced.** My reader of 6e23ae0b traced the store lines each world runs and found rows naming a world only because another module, or a kept save, had put the key there. I traced them again (`python tools/extra_stores.py --played WORLD`: the lines of every function holding a store, watched as the world is made; about four times the world's own time, so a survey and not a test) over the twelve named worlds. 17 rows named a world that runs none of their store lines; the reader's list exactly:
- `musters 'crew'` (plugs) and `prizes 'signals'` (boarding): the captive scenario runs them, and holds them; named there now.
- `orders.ground_tackle 'evolutions'` (plugs): a stand-in, put back or taken out in its call's `finally`; gone.
- `orders.gunnery 'struck'` (orders: the orders world's `"struck"` is `combat.action`'s), `world.command 'water_depth_m'` (boarding: the World's tide writes the key), and twelve rows of the spares and the parts (`ship.parts` `sail_room`, `booms`, `cordage` and their `spare_*`; the repair scripts' and the scripts' `spare_*`), all named for the kept cutter's checkpoint, whose keys came with the save and whose store lines it never runs: wanting.
And `physics.sails RIG_KEY`, called wanting, is taken out in `integrate.step`'s `finally` (every world runs it): gone. `scripts 'boxed_off'` and `'in_irons_s'`, called wanting, the captive scenario runs and holds: named there. The kept cutter's checkpoint names no row now and is no case of the slow half.

The slow half still checks a row's world by the key held, not by the line run: a key two modules write (`"struck"`, `"leak_m_per_h"`, `"water_depth_m"`, `"crew"`) is held when either does. The register's head now says that a row names the world that runs its own store line, and how to show it; the trace is the builder's to run, not the test's (its cost would make the slow half four times as dear).

Before the register was made, every short census world was surveyed (70 worlds: the kept checkpoints, the kept saves played on, every scenario at ten minutes, the fight, the port, the far world and the made worlds). **Every one read back to the same digests and sailed on the same**, the boarding with the mend. So no store is held as a known fault today, and none is brought to the lead as a new one.

### 3.4 What the scan cannot see

It sees a store by the forms its head lists: `X.extra[k] = v` (and `+=`), `getattr(X, "extra")[k]`, `setdefault`, `update`, `__setitem__`; the same through a name a function binds to an `extra` (by `or`, a conditional, a walrus, a tuple's place, a loop over extras), in a function nested in the one that binds it, or handed to a function as `extra` or `ex`, or under any name by a call in its own module that hands it an `extra` or a name bound to one (by place or keyword; to the end of the chain); and the whole `extra` given (`X.extra = {...}`, `|=`).

6e23ae0b's report said none of what it could not see was in the code. **That was wrong**: my reader found `evolutions/scripts.py`'s `_brace_up_for_the_helm(ship, runner, memo)`, handed the hull state's `extra` and writing `memo["braced_for_helm"] = True`. It is seen now, and rowed (wanting). It cannot see:
- an `extra` handed to a function of another module under another name (`other.put(ship.extra, k, v)`), or handed through `*args`, `**kwargs` or `functools.partial`;
- an `extra` reached through a container or another object (`extras = [s.extra for s in ships]; extras[0][k] = v`, `a, b = pair` where `pair` holds extras, or `self.ship_extra = ship.extra` kept and written in another method);
- a method of a class handed an `extra` by a call on another name than `self` (`obj.put(ship.extra)` is followed to every function of the module named `put`, rightly or not);
- an `extra` bound by a loop over a comprehension (`for ex in [s.extra for s in ships]`), returned by a helper (`ex, n = _get(s)`), bound by a walrus inside the store itself (`(ex := s.extra)["k"] = v`), mapped (`map(lambda s: s.extra, ...)`), or handed by an unbound class call (`K._keep(self, ship.extra)`, the arguments misaligned); these my second reader planted and the scan missed, none of them in the code today (a probe for hand-offs to functions of other modules and for functions returning an extra found none);
- `dict.__setitem__(ship.extra, k, v)`, `setattr` or `vars()` on it;
- a store a module makes by executing text.
I found none of the last two in the code (a text search); for the others the scan is the only net, and the reader's find says what that is worth: a builder adding such a store is not caught by the fast half.

### 3.5 The rows wanting a world (48)

Each wants a census world that runs its store line and holds it at the checkpoint; one line each on what would.

| Module | Key | What would play it |
|---|---|---|
| `freesail.combat.action` | `'outlaw'` | a ship known for an outlaw by her colours, in a fight |
| `freesail.combat.boarding` | `'struck'` | a deck carried by boarders from a far sail with no company of her own modelled |
| `freesail.combat.hits` | `'helm_lost'` | a fight on until a shot carries away her wheel |
| `freesail.evolutions.repair_scripts` | `'helm_by_tackles'` | her helm lost and the relieving tackles rove |
| `freesail.evolutions.repair_scripts` | `'helm_rate_share'` | her helm lost and the relieving tackles rove |
| `freesail.evolutions.repair_scripts` | `'spare_cordage_fathoms'` | preventers rigged from her spare cordage |
| `freesail.evolutions.repair_scripts` | `'spare_sails'` | a leak fothered with a sail drawn from her spares |
| `freesail.evolutions.repair_scripts` | `'spare_spars'` | a jury mast rigged from her spare spars |
| `freesail.evolutions.scripts` | `'braced_for_helm'` | her yards braced up for the helm: a square sail set, no anchor down, no helm work on |
| `freesail.evolutions.scripts` | `'hove_to'` | a ship hove to and held so at the checkpoint |
| `freesail.evolutions.scripts` | `'lying_to.hands'` | a ship lying to with her hands told off to it (a gale's lying to) |
| `freesail.evolutions.scripts` | `'spare_cordage_fathoms'` | a rope rove anew from her spare cordage |
| `freesail.evolutions.scripts` | `'spare_sails'` | a split sail replaced by one drawn from her spares |
| `freesail.evolutions.scripts` | `'spare_spars'` | a spar shifted from her spares |
| `freesail.evolutions.scripts` | `LATEEN_CAST` | a lateen ship luffing until her yard is cast |
| `freesail.evolutions.scripts` | `LATEEN_IN_IRONS` | a lateen ship caught in irons coming about |
| `freesail.evolutions.scripts` | `LATEEN_LEFT_ABACK` | a lateen ship's wear given up, left aback |
| `freesail.evolutions.scripts` | `LATEEN_PRACTICE` | a lateen ship's yards practised (a xebec's or polacre's practice set) |
| `freesail.orders.crew` | `WATCH_CALLS` | the watch called by an officer's order while the watch below sleeps |
| `freesail.orders.fight` | `'laying_aboard'` | lay her aboard given against a ship in range |
| `freesail.orders.gunnery` | `'struck'` | the colours struck by the gunnery's own rule in a ship fought with no World about her |
| `freesail.orders.storm` | `KEPT` | a gale with the jibs kept on her |
| `freesail.orders.storm` | `PENDING` | a gale's storm canvas ordered and pending |
| `freesail.orders.storm` | `SEEN` | a gale with the jibs kept on her |
| `freesail.orders.verbs` | `YARDS_BY_HAND` | the yards braced by hand |
| `freesail.physics.integrate` | `'by_hand'` | the yards braced by hand |
| `freesail.physics.sails` | `'by_hand_full'` | the yards braced by hand, full |
| `freesail.physics.sails` | `LATEEN_PRESSED` | a lateen yard pressed past its strain in a breeze |
| `freesail.ship.parts` | `'booms'` | her spare spars first read, a spar drawn from them |
| `freesail.ship.parts` | `'cordage'` | her spare cordage first read, a rope drawn from it |
| `freesail.ship.parts` | `'sail_room'` | her sail room first read, a sail drawn from it |
| `freesail.ship.parts` | `'spare_cordage_fathoms'` | her spare cordage first read, a rope drawn from it |
| `freesail.ship.parts` | `'spare_sails'` | her sail room first read, a sail drawn from it |
| `freesail.ship.parts` | `'spare_spars'` | her spare spars first read, a spar drawn from them |
| `freesail.world.boats` | `'boat_in_tow'` | a boat in tow astern |
| `freesail.world.boats` | `'tow'` | a boat towing her |
| `freesail.world.boats` | `TOWED_TOO_FAST` | a boat in tow at a speed that swamps her |
| `freesail.world.captains` | `SPAR_WORK_WEATHER_HELD` | a captain holding spar work for the weather in a gale |
| `freesail.world.command` | `'water_depth_m'` | a ship taken up at an anchorage and laid at her anchor, not at a berth |
| `freesail.world.crews` | `'far_danger_tick'` | a far ship in danger, a lee shore under her |
| `freesail.world.fishing` | `'gear_drag'` | a fishing ship crewed with her gear out |
| `freesail.world.ground` | `'aground'` | a ship run aground |
| `freesail.world.ground` | `'leak_m_per_h'` | a ship run aground and leaking |
| `freesail.world.hail` | `'hail_pending'` | a hail made and its answer pending |
| `freesail.world.orders` | `'glass_broken'` | the glass broken by a world order's effect |
| `freesail.world.relations` | `CHANGED_HANDS` | a mark that changes hands, a prize retaken |
| `freesail.world.water` | `'foundered'` | a ship foundered |
| `freesail.world.water` | `'leak_m_per_h'` | the leaks stopped after a hole |

Giving each a world is a census world apiece in most cases (a gale, a lateen ship, a boat in tow, a ship aground or foundered, a hail pending, a ship's spares drawn on). The orders world (`orders_world`: the well sounded, cleared for action, the watch called, hove to and filled away, kept full and by, the colours struck; 45 minutes, 10 s) was the cheap one; the rest I list, as the lead asked.

## 4. Truth 7-606's census

Two cases more: `a-boarding` (`census_of_boarding`) and `the-everyday-orders` (`census_of_orders`). The list is the tool's, written with the boarding in the census (one name more); the orders world was added after, and its 7-606 case passing shows it holds no name the list lacks.

## 5. What was run, and on which tree

Python 3.11.18, this container's four cores, other runs beside each (the load average 5 to 12). The lead's gate (15:28 and 15:40): lint, the tests added or changed, the slow tests of what the change touches, the push check; not both tiers whole.

- **Lint**, on 7c338d5d: `ruff check .` and `ruff format --check .` clean.
- **The gate's run, on 053a9b4f** (a clean worktree; `-n 4 --slow -m "not pace"`): the boarding truths (`tests/test_boarding_checkpoint.py`, 7-908 e, f, g), the guard (`tests/test_extra_stores.py`, both halves: eleven worlds), `test_conftest_lists`, the fights' own (`test_fight`, `test_far_action`, `test_between_hulls`), the files that read a ship's stores back through a checkpoint (`test_ports`, `test_ships`, `test_take_up_at_anchor`), the replay's and the checkpoint's (`test_replay`, `test_checkpoint`, `test_replies_placed`), and the truths 7-606 (the census, with its boarding and orders cases), 7-605, 7-607, 7-139, 7-180, 7-181, 7-325, 7-354, 7-355, 7-358, 7-359, 7-368, 7-384, 7-628, 7-631 (the fights' and the checkpoints' truths): **367 passed**, 40 min.
- **The same files on 6e23ae0b**: 365 passed, 1 failed, the replay's fingerprint test (`fingerprint_of` read twice gave two hashes): I was editing `freesail/combat/boarding.py` in that tree while it ran, and the test fingerprints the code. Alone, after, four runs passed; on 053a9b4f, in a tree nobody edited, it passed in the gate's run.
- **On 7c338d5d** (053a9b4f and the second reader's shoulds: the lookup through `world_of`, 7-908 e's ids, 7-908 g's name, the report): the boarding truths, `test_fight` and `test_conftest_lists` (21 passed); `test_far_action`, `test_between_hulls` and the guard's fast half (34 passed). Not run again on it: the slow half, the census, the replay's and the ports' files (run on 053a9b4f; the change between is the lookup's import and the tests named).
- **The census**: `tools/checkpoint_names.py --write --jobs 4` once, on the mend of the `Fight` (922 s); the `Fight`'s fields have not changed since, and truth 7-606 passes on 053a9b4f.
- **Plants and surveys**: section 3.2 (the fast half, each caught), 3.3 (the slow half's gone-store check, caught; the line trace of the twelve named worlds), section 2 (truths 7-908 f and g failing on 6e23ae0b, passing on the trunk and the mend).
- **Left out**: both tiers whole (the lead's rule); the scenarios' and the passages' truths that board nobody.
- **The push check**: on 7c338d5d, said in the message that names the hash.

## 6. The readers

Two readers, neither of them me, each in a worktree of their own.

- **Of 6e23ae0b**: two musts and five shoulds. The musts: the fight lost its sides with the drivers following one of its ships (section 2), and the scan missed `braced_for_helm` (section 3.4); both mended in 053a9b4f. The shoulds: the slow half could not see a store in the hull state's `extra`; rows named a world that does not run their store (section 3.3); the ratchet counted rows and not which; 7-908 e checked the sides with `side_of` and failed on the bare trunk at its own helper; the report's and the comments' figures out of step. All taken in 053a9b4f.
- **Of 053a9b4f**: no musts. It ran truths 7-908 f and g on 6e23ae0b (failing), 053a9b4f (passing) and the trunk (every pinned figure the trunk's), an observed world with no player's ship followed three ways (the same on the mend and the trunk), and `--played` on the orders and the captive worlds (every row named for them played). Its shoulds, taken in 7c338d5d: 7-908 e's sides still came through `side_of` by the readings (the ids now checked apart); the lookup re-made `world_of` (used now); 7-908 g's name said "alike" where its pins differ by the ship followed (renamed); a sleeping hull left to the old road (said in section 2, a residual as on the trunk); the scan's further misses (listed in section 3.4); the wanting count risen against its own rule (said in section 3.1).
