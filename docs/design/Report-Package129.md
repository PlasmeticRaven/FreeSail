# Package 129: the trader at the Little Road, the harbour's King's ship, the prisoner's checkpoint

The design and report of package 129: faults 16, 17 and 18 of `docs/dev/CarriedForward-M7.md`, section 4, two of them found by the owner in their own play (their notes of 27 November). Each was reproduced first, its cause found, and mended at the cause. New truths 7-790 to 7-799: 7-790 to 7-793, 7-795 and 7-796 in `tests/test_weigh_signals_checkpoint.py`, 7-794 and 7-798 in `tests/test_harbour.py`, 7-797 and 7-799 in `tests/test_checkpoint.py`. No pin of before moved. The first build (c22aa834) was not passed; the lead's list of it and what was done is below ("The second build"), and the sections here are as the second build has it.

## Fault 17: a far trader at anchor never sails, and costs the game its pace

**Seen.** The owner's cruise off Dover (channel-east, from 05:00 of 12 June 1805, seed 1805, the hermaphrodite brig a King's ship by her papers, climatology and the business on) drew `business-16`, "trade 33 tons of brandy from the Havre to Dover", lying in the Little Road of the Havre. On the trunk (66d2db30) she laid her passage 193 times between 08:00 and 21:00 of the first day and never moved; the laying cost some 204 s of the day's play, and about 120 layings an hour at the next dawn. Put at the Little Road by herself (7-790's ship), she laid it 179 times between 10:00 and 13:00 and lay at 0.0 nm.

**Cause.**

1. The Little Road is three miles inside the Great Road, the Havre's outer road, beyond the 2 nm the far captain takes for "in port" of it; so she is drawn "at anchor".
2. Her first resolve saves her plan, `[anchor le-havre]`; her weigh after the hour at anchor restores it, and she lies.
3. The next minute she weighs again, and lays her passage afresh. The Havre's track to sea begins with the Little Road, a mark of kind `anchorage`, and the plan of such a leg ends with an anchor: her plan begins `("anchor", "le-havre")`, and she lies where she is.
4. And so every minute of daylight.

The body's own course out of a port (`ships.port_course`) drops the departing port's anchorage legs already; the far captain's plan did not.

**Mend** (`freesail/world/brains.py` alone; the planner and `captains.py` untouched):

- `FarCaptain._weighed_from`: every port's track to sea begins at its own anchorage (the 67 ports with a track to sea, each with the anchorage first). Where she lies at it as she weighs (within its leg's reach), that one leg is left out: it is where she is, not a mark to anchor at. Only it: a passage laid later, home to that port, anchors her there. Where it was the only anchorage of the legs (the planner lays the destination's anchorage only when the legs hold none, `Planner.legs_for`), the destination's is laid at their end, so that she comes to in the port she is bound for.
- `perceive_vessel`: a ship who has arrived is in port by the world's own rule (`Ports.in_port_at`), within the port's reach of its outer road, its anchorage or its mooring, where the far captain had read the outer road alone (`bound_ports`): the port her intent is bound for; and, while she is in port, the port she lies in, till she sails. Not the port she sails from (the lead's ruling on the third build): lying ready there, drawn for her voyage out (`Business._anchored_in`) or placed, she is at anchor as on the trunk, and weighs by the wind and the daylight. A trader bound for Dover come to at its anchorage is in port, and does her business there. A ship the business draws lying at the Havre's Little Road, three miles inside the Great Road, for her voyage out, is at anchor, weighs after the hour, and sails; so is a ship come to for shelter at a port on her way to another, as on the trunk.
- `FarCaptain._plan` (the third build): a passage laid at sea is laid from where she is; the port she weighed from is forgotten once she is beyond its reach (`_lying_at`), where its track to sea turned her back.
- A weigh from an anchorage that lays a fresh plan is marked in her business (`WEIGHED`, its tick; `WEIGH_TRIES`, how many in a row). Each weigh that leaves her riding there doubles the wait before the next, from `AT_ANCHOR_LEAST_S` (an hour, as before) to `AT_ANCHOR_MOST_S` (a day, JUDGEMENT), by day and in clear weather as before; the count begins afresh when she comes to anew.
- The first weigh, which restores a saved plan, is as it was.

**Old beside new.** The Little Road's trader: 179 layings in three hours and 0.0 nm off, against 1 laying and 9.74 nm off at 13:00, on passage for Dover by the track's mark 49 33 N 0 05 W. On the fourth build, at anchor as drawn: 2 layings in three hours, under way at the hour, in port at Dover at 36 h.

### The ports whose track to sea begins at an anchorage

Every port with a track to sea (67) begins it at its own anchorage. For ten of them the lead asked whether the mend covers a trader drawn lying there: for each, a trader drawn lying at its anchorage as the business draws her (`Business._anchored_in`; the probe's ship as 7-790's), bound to a port the business pairs it with, sailed 48 hours with the player's ship in mid Channel or mid sea, out of the near detail's reach of her (below).

| port, bound for | trunk | c22aa834 (the first build) | this build: her voyage in 48 h |
|---|---|---|---|
| the Havre, for Dover | lay looping, never moved | reached Dover at about 40 h, `done` 0.13 nm off, nothing sold | in port at Dover at 37 h; wine sold; salt beef bought for the Havre; sailing at 46 h |
| Favignana, for Trapani | 2,341 layings, never moved | in port at Trapani | in port at Trapani at 10 h; wine sold, salt bought; in port at Favignana at 27 h, salt sold; home to Trapani at 37 h |
| Palermo, for Milazzo | 2,341, never moved | `done` 0.08 nm off Milazzo, never in port | in port at Milazzo at 30 h; wine sold, wine bought for Palermo; sailing at 39 h |
| Portsmouth, for the Havre | 1,887, never moved | rode at the Havre's anchorage "on passage" | in port at the Havre at 24 h; wine sold, brandy bought for Portsmouth; sailing at 33 h |
| Trapani, for Favignana | 1,556, never moved | in port at Favignana, home | in port at Favignana at 16 h; wine sold; home to Trapani, in port at 27 h, done |
| San Fiorenzo, for Bastia | sailed | sailed | in port at Bastia at 17 h, wine sold, cheese bought; in port at San Fiorenzo at 37 h, cheese sold; sailing home at 46 h |
| Syracuse, for Augusta | 2,341, never moved | `done` 0.11 nm off Augusta | in port at Augusta at 17 h; wine sold; home to Syracuse, in port at 32 h, done |
| Torbay, for Dartmouth | 1,904, never moved | traded, then rode at Torbay "on passage" | in port at Dartmouth at 16 h; wine sold; home to Torbay, in port at 28 h, done |
| Weymouth, for Poole | 2,341, never moved | rode at Poole's anchorage "on passage" | in port at Poole at 18 h; wine sold; home to Weymouth, in port at 42 h, done |
| Lampedusa, St Helier | not drawn | not drawn | not drawn |

Every trader of the table ends her voyage in port with her cargo sold, and none is `done` at sea or rides "on passage" at rest. The causes of the first build's ends:

- `done` off the port (the Havre, Palermo, Syracuse): her track out held the passage's only anchorage, so the planner laid none at the destination (`Planner.legs_for` lays it only when the legs hold none), and the first build then left that one out. Her plan ran out off the port. Mended: the destination's anchorage is laid where it was the only one (`_weighed_from`).
- riding "on passage" at an anchorage (Portsmouth at the Havre's, Weymouth at Poole's, Torbay home): the anchorage is beyond 2 nm of the outer road (the Havre's Little Road 3.2 nm, Portsmouth's 4.2, Torbay's 2.2), and the far captain read "in port" by the outer road alone; anchored there "on passage", no transition of her doctrine took her from it (`merchant.yaml`: `on passage` goes `in port` only `on anchored in port`). Mended: in port by the world's own rule (`Ports.in_port_at`).

**With the player's ship at the destination's road** (as the first table was sailed, the player put at the road the trader is bound for): she passes within two miles of the player's ship, and for those minutes the game's own crewed captain sails her (`ships.NEAR_DETAIL_NM`). Found, not mended (`captains.py`, outside the one check opened to this package): the crewed captain lays her passage with the port she left as the port departing (`Captain._plan`, `departing = p.in_port or self._departing`), so the track out of that port is laid again from mid sea, its anchorage first; the far body takes that plan when she leaves the near detail, and sails back to the port she left. Torbay for Dartmouth, the player at Dartmouth's road: crewed at 12 h, far again at 13 h with the plan "Brixham road, anchor at Torbay", in port at Torbay at 16 h, nothing sold. The Havre's trader, the player off Dover: crewed in Dover's road, in port there and sailing nine hours on with her cargo unsold (the crewed captain's sale is by the boat and the prices, `Captain._sell`, not `business.transact`). It is the crewed captain's own form of this fault; the far captain's is mended.

Lampedusa and St Helier: the business draws no trader lying there, on the trunk or on this package. Every port tried as her destination (Licata, Valletta, Girgenti, Porto Palo, Pantelleria, Syracuse; St Peter Port, St Malo, Alderney, Weymouth, Poole) gives a plan the land guard refuses, and the business passes the pair over (`Business.refused`). Found, carried by the lead.

**Found, not mended: ships that take the ground.** In the first build's table (the player at the road), Syracuse's trader beating out was aground 6.2 nm off at 21 h, Portsmouth's going in at the Havre at 27 h, Trapani's at 6 h and off again. With the player away none of these took the ground in 48 hours; Favignana's, outward again after her round, was in distress at 32 h in the run with the player at the road. Their courses are the planner's tracks and the body's beating, unchanged by this package. Carried by the lead.

### The tile cache

`chart.Level` kept 16 tiles, the first in let go first. One laying of the Havre's passage reads 33 distinct tiles of one level and 31 of another, so with 16 every laying loaded them all again (37 loads; 0.62 s of 3.4 s over three layings). The bulk of a laying is the planner's own search (`nearest_shore`), not the tiles. Mended: the least lately read is let go, and 64 are kept (`TILE_CACHE`, JUDGEMENT, measured). A tile is the same read from the cache or the disk, so no answer changes: the same legs are laid with 16 and with 64 kept (7-792).

**Memory.** The chart has four levels: two fine, two coarse (one tile each in the owner's sea). In the owner's sea over 24 hours, the game's resident memory at its most was 116 MB on the trunk and 209 MB on this package, the fine levels holding 61 and 64 tiles at the end. The bound is 64 tiles a level, about 64 MB a fine level, so some 230 MB at the most. The same day ran in 293 s against the trunk's 705 s.

### The truths of the passage

- 7-790 (slow): the Havre's trader at the Little Road is in port, sails, and her plan ends at an anchor in Dover, never at the Little Road; and a smack twelve miles off Dover, the port she weighed from, runs home and comes to in it (the lead's finding (1): the first build left every anchorage of that port out, and she was `done` at sea).
- 7-791 (slow): a ship riding at sea, out of any port's reach, whose every weigh anchors her again: the waits run an hour, two, four, then eight through the night; after twenty, a day and once; and come to anew, the hour again.
- 7-792: the tiles, as before.
- 7-793 (slow, the lead's finding (4)): the owner's sea a day, no far vessel laying her passage more than three times in any hour, nor, her anchor down, more than three times in the day (measured at most two); and the Havre's trader comes to in Dover within 42 hours (measured 37), sells her wine there, and sails with a return cargo.

## Fault 18: the harbour's King's ship has no private signals

**Seen.** A ship made a King's ship in the harbour (the naval cruise, the hermaphrodite brig, papers `service: kings`): "the private signal" read "The private signal: none aboard."

**Cause.** `signals.table_of` gave the table by the captain's place alone (a King's ship's, a cruiser's, a commodore's) or by `papers: {private_signals: true}`. The hermaphrodite brig's captain has the Neufchatel's place, a privateer's; the papers' service was not read.

**Mend.** Where her captain's place gives no table, a King's ship by her papers (`service.papers_service`, `kings`) carries her nation's. `private_signals: false` still takes it from any ship and `true` still gives it; a privateer's or a merchantman's papers carry none, as before. The primer's chapter 23 says so.

**The other readers.** `flags.world_role` reads the papers first already, so her colours and her role were right. Found, not mended (the lead carries them):

- a privateer's or a merchantman's papers under a captain of a King's place still carry the table: the place wins;
- a King's ship by her wardroom alone, her captain given no such place and her papers no service, carries none, as the primer now says.

7-794 is the harbour's own form (the naval cruise made a King's ship and started: the table read; and with no service, none). 7-795 is `table_of` over eight papers.

## Fault 16: the first action's checkpoint refused

**Seen** (the owner's): a game of the first action, begun from the harbour's page, the colours struck and the parole given aboard the Renard, saved by the game's own save; loaded, the checkpoint was refused ("names pathlib.PosixPath") and the game replayed.

**Two walls, both on this road.**

1. **A path object in the world.** The server, made with the harbour's place of the consent records, put it in the world as it was given (`world.consent_records_dir`, for the seat hook), and again in every world the harbour begins or takes up. Given as a path, as `tests/test_harbour.py`'s harbour and any caller passing one gives it, every save of every game so begun held a `PosixPath` (a `WindowsPath` on Windows), a name the loader refuses. Found by `tools/checkpoint_holders.py` (below) on the first action begun through the harbour's own start and saved by the driver: "`pathlib._local.PosixPath` held by `consent_records_dir`". Mended: the server and the console keep the place as words (`str`), which the one reader (`seats._consent_record`, through `consent.check`) takes as it took the path.
2. **The prisoner's header.** With the player aboard her captor, the world's per-ship names (seed, journal, inputs) read the Renard's hull, and the checkpoint was headed with them: seed 1673561565 against the save's 7. The loader found it "not this save's" and replayed. Mended: `replay.write_checkpoint` heads it with the first hull's seed, journal and inputs, as the save is written. The digest is as before.

**What the owner's own road puts there.** `py -m freesail` with the settings' `consent_records` empty passes none, and the server puts nothing in the world; with a place given, it is words already (the start resolves path flags to strings). So the first wall is not certainly the owner's: the lead remembers the owner may have written the checkpoint again on the build machine in reading it, and the harbour began with a path there would hold one. The owner's save is not to hand. Tried, and no other path found: every shipped scenario begun as the harbour begins it, run ten minutes, saved and read by names (7-797); the first action through the harbour's start, with the place given as a path and as none, saved a prisoner by the driver (7-798); the census's own worlds, and five hours of captivity, earlier. When the save comes, `python -I tools/checkpoint_holders.py <save>.checkpoint` names what it holds and where, without loading it.

**The reader of names.** `tools/checkpoint_holders.py` walks a checkpoint's opcodes (`pickletools.genops`) and the memo as the loader would, and calls nothing in the file: no class is looked up, nothing built. For each name not admitted it prints the strings pushed nearest before it (the attribute or key that holds it), the classes about it and the strings after it (its words). 7-799 plants a path in a scenario and reads it back so, the unpickler made to fail if called.

**Truths.** 7-796: the first action, guns fired, colours struck, parole given, saved and loaded through the server's start: by its checkpoint, the same digest, and the same after ten minutes more. 7-797: every shipped scenario (49), begun as the harbour begins it, run ten minutes and saved, holds no path and no refused name, and loads by its checkpoint as saved. 7-798: the first action begun through the harbour's start, a prisoner, saved by the driver, read by names (no path, nothing refused), taken up again from the harbour by its checkpoint, the same digest; the server's own first world keeps the place as words.

## What moves

**The shipped scenarios.** All 49, begun as the harbour begins them, were run 13 hours on the trunk (ae16dc3e) and on this build, compared every ten minutes: every far vessel's position, state, done mark and first leg, and the log's lines. 42 are the same in every row. Seven move, every one with the business on and every one at Brest, and the player's log is the same in all seven:

| scenario | from | what moves |
|---|---|---|
| merchant-brig | 9 h | business-17 and business-18, drawn lying in the Bay of Brest, the port's anchorage, are in port and wait out their business there, where on the trunk they weighed at the hour as at anchor; at 13 h in port at Brest, where the trunk had them at sea off the Goulet; business-14, a privateer, chases where she ran on |
| merchant-cutter | 9 h | the same two; business-14 evades a little east of the trunk's |
| merchant-schooner-plymouth | 9 h | the same two, in port at 13 h |
| merchant-ship | 8 h | business-22, the same |
| smack-falmouth | 9 h | business-23, the same; and three Brest fishermen run home and land their catch at Brest (0.5, 0.6 and 2.1 tons sold), where on the trunk they were still "on passage" off Brest at 40 h, and the business draws three ships more in their place |
| prize-home | 10 min | business-26 in the Bay of Brest in port; the ships about Brest a little elsewhere, and two cruisers keeping station where on the trunk they were engaging |
| the-channel-observed | 10 min | business-26, the same; the ships about Brest a little elsewhere, and one ship more drawn |

The Bay of Brest, Brest's anchorage, is 8.1 miles inside the road of Bertheaume, its outer road. The business means such a ship to be in port ("a ship drawn lying in a port, at anchor at its anchorage, her business there part done"); the far captain now reads her so. The business-on scenarios run faster, as in the first build (merchant-brig 576 s to 295 s on this machine, prize-home 439 to 337).

**Pins.** No pin of before moved. This package's own truths of the first build were restated for the lead's list (7-790, 7-791 and 7-793; above).

**What a player or seat sees:**

- a far trader drawn lying at an anchorage beyond two miles of its outer road (the Havre's Little Road, the Bay of Brest, Portsmouth's, Torbay's) is in port there, and sails when her business in port is done (up to the twelve hours of `IN_PORT_WAIT_S`, less the hours the draw gives her), where on the trunk she weighed at the hour, or never;
- the far traders make their voyages: in port at the destination, the cargo sold and the return voyage begun, home and in port;
- a far ship bound home to a port beyond two miles of its anchorage comes to in it, where on the trunk she rode at it "on passage";
- a far ship that cannot get away from an anchorage is asked to weigh at an hour, two, four, eight and so to a day, not every hour;
- the private signal read in a ship made a King's ship by her papers;
- a game begun in the harbour, and a prisoner's game, load by their checkpoints.

## Mutants

Each mend taken out in a worktree of the hash, the truths that read it run. The first build's, all killed:

| mutant | killed by |
|---|---|
| no departing-anchorage filter in `_plan` | 7-790; and 7-793 |
| no `WEIGHED` wait | 7-791 |
| sixteen tiles kept | 7-792 |
| first in, first out (64 kept) | 7-792 (its eviction check) |
| no table by papers | 7-795 |
| the header from the followed hull | 7-796 |
| the place a path in the server's first world | 7-798 (its first-world check) |
| the place a path in a world taken up | 7-798 |
| the names' reader forgets the memo | 7-799 |

The lead's of the first build: the place a path in the console survived (62 tests passed); now killed by 7-798's console truth (`tests/test_console.py`). The second build's, all killed:

| mutant | killed by |
|---|---|
| every anchorage of the port she weighed from left out (the first build's) | 7-790, the smack home |
| no destination's anchorage laid | 7-790, the Little Road |
| in port by the outer road alone | 7-790, the Little Road |
| no doubling of the wait | 7-791 |
| doubling without its bound | 7-791 |
| the count not begun afresh when she comes to anew | 7-791 (its check added when this one first survived) |
| a name fetched again from the memo not told | 7-799 |
| "within" every object on the stack | 7-799 |
| an object told by its maker (`replay._new`), not its class | 7-799 |

The third build's eight, each killed by a fast truth of 7-790:

| mutant | killed by |
|---|---|
| the in-port rule for any port (1cc954df's) | the in-port rule's cases |
| her destination not counted | the in-port rule's cases |
| the drawn port not counted before her first state | the in-port rule's cases |
| the port she lies in not kept while in port | the in-port rule's cases |
| the port weighed from never forgotten at sea | a passage laid again at sea |
| lying at any port she weighed from | a passage laid again at sea |
| the anchorage left out beyond its reach | the course out on a laid list |
| no destination anchorage laid | the course out on a laid list |

## The trunk merged

The trunk was merged at 93cf624c (nineteen ship files, the corvette Diana; package 126's second part, its `captains.py`, `runner.py` and `scripts.py`). One conflict, in `docs/dev/TuningNotes.md`, where both sides had added a section at the end: both kept whole, 126's second part first, then this package's. No code conflicted; `captains.py` was not touched here. Nothing of this package counts the ship files: 7-797 takes every scenario the trunk ships, as it finds them. The tiers were run on the merged hash.

The trunk was merged again at 9c6a5c3e (documents only since 93cf624c: the work packages, the carried list, the ships' nudge, the proposal); no conflict.

The trunk was merged a third time at b122b23e, as merge ed173ca0. It was not documents only: package 90's A9 (`freesail/crew/quarters.py`, `freesail/orders/gunnery.py`, `tests/test_three_decks.py`) and its viewer (`client/projection.js`, `tests/test_view_geometry.py`), with their reports and pictures. One conflict, in `docs/dev/TuningNotes.md`, where both sides had added a section at the end: both kept whole, package 90's viewer first, then this package's. No code conflicted; no file of this package was touched by it. The tiers were run again on the merged hash.

The trunk was merged a fourth time at d4652eb3 (package 125, package 90's passes, the viewer's rules), as merge 9a3bb182: no conflict; none of its files is this package's but `docs/dev/TuningNotes.md`, where its sections stand before this package's.

And a fifth time at 202e3e57 (package 90's served step: `freesail/api/queries.py`, `freesail/evolutions/runner.py` and `scripts.py`, `freesail/orders/verbs.py`, `freesail/ship/graph.py`, `freesail/world/boats.py` and `dealings.py`, three test files), as merge 51e2729e: no conflict, none of its files this package's but the notes.

And a sixth time at f8fc8c7d (documents only: `docs/dev/M7-WorkPackages.md` and `docs/dev/ShipsNudge.md`, the ships' nudge 107), as merge 85c60384, while the slow tier ran on 039e1037: no conflict. No code moved; the one test that reads those files (`tests/test_practice.py`, a heading of the work packages) was run again on the merged tree: 25 passed.

And a seventh time at c16f40f2 (package 130, the downloads: `freesail/__main__.py`, `freesail/agents/consent.py`, `freesail/settings.py`, `freesail/ui/console.py`, `tests/test_downloads.py`, `tools/bundle*.py` and its locks and licences, two workflows, its report), as merge 73000179, which stopped the slow tier then running on 039e1037. No conflict. `freesail/ui/console.py` is the one file both sides changed, in different places, and both are kept: package 130's `out=None` with `self.out = out if out is not None else sys.stdout`, and this package's `consent_records_dir = str(records_dir)`. 

And an eighth time at d190376b (package 130's mend of truth 7-800, `tests/test_downloads.py`, which now runs its game in a fresh process; the viewer's `client/projection.js`, `shipview.js` and `style.css` with `tests/test_view_geometry.py`; documents), as merge 7d682385: no conflict. In `docs/dev/TuningNotes.md` the trunk's sections merged before this package's, which stays last. No file of this package's code is touched by it.

And a ninth time at bbe086f1 (package 90's engine: `freesail/evolutions/runner.py` and `scripts.py`, `freesail/orders/verbs.py`, three test files; documents), as merge 29a3e342. One conflict, in `docs/dev/TuningNotes.md`, where both sides had added a section at the end: both kept whole, package 90's first, then this package's, which stays last; the notes differ from the trunk's by this package's lines alone. No code conflicted; no file of this package's code is touched by it.

And a tenth time at 5af7c7ef (package 126's mend of truth 7-778, `tests/test_mends_126.py`; documents), as merge 478aac4d: the one conflict again in `docs/dev/TuningNotes.md`, both kept whole, package 126's section first, this package's last. No game file is touched by it, so the probes of the fourth build (on 1500414c, the trunk bbe086f1) stand.

## The second build: the lead's list of c22aa834

The first build was read by an independent reader and the lead and not passed, on six things; each was taken up here.

1. **A ship bound home to the port she weighed from never anchored there** (a regression of the first build). The first build left out every anchorage of the port in `_departing`, which is never cleared at sea, so a passage home to it lost its own anchorage. Mended at its cause: the one left out is the anchorage she lies at as she weighs, the first leg of the track out, when she is within its reach (`_weighed_from`). The reader's probe (a smack 12 nm off Falmouth, Plymouth and Dover, departing it, running home, 18 h): the trunk in port at all three; the first build `done` 1.7 nm off Falmouth and 0.1 nm off Dover, "on passage"; this build in port at all three, at the same hours as the trunk. smack-falmouth's fishermen: above. Pinned, 7-790's smack.
2. **The trader sailed and never arrived.** Two causes, both mended (above, the ports' table): the destination's anchorage laid where the track out held the only one; in port by the world's rule. `Planner.legs_for` is untouched: its check would have moved the crewed captain's plans too, so the mend is in `brains.py`. The riding cases' cause, and the crewed captain's form of the fault, are told above.
3. **7-799 on Python 3.11.** A path pickles as its words whole on 3.13 and as its parts on 3.11; the truth now holds the place by its words on either (`Path(*words)`). The tiers were run on Python 3.11 (below).
4. **7-793 could not tell health from a slow loop.** Restated (above). The weigh's wait doubles to a day (`AT_ANCHOR_MOST_S`, JUDGEMENT), pinned by 7-791.
5. **The console's road.** The console's `serve_agents` keeps the place as words as the server does; a truth of 7-798 in `tests/test_console.py` hosts the agents with a place given as a path, saves, reads the names (no path), and loads by the checkpoint.
6. **The reader's "within".** It named the last classes pushed before a path, not the objects holding it. Now the reader keeps the loader's stack by each opcode's own account (`pickletools`), and "within" is the objects on the stack whose state is given them after the name (their BUILD later), outermost first, an object made by the game's `replay._new` told by its class. A name fetched again from the memo is told as its own place, where the first build told a class only where it was first named: a second path in the same checkpoint was missed. A planted scenario path is told within `World < Hull < World < Scenario` (the world's façade), a planted `consent_records_dir` within `World`. Its words are the strings it is called with: a path's words on either Python.

## The third build: the lead's list of 1cc954df

The second build was read again and not passed, on what the new in-port rule does to a ship in shelter; one short list, taken up here. The trunk was merged first as it stood (d4652eb3: package 125, package 90's passes, the viewer's rules), as merge 9a3bb182, clean.

1. **N2, a ship sheltering at a port's anchorage was in port there.** Mended: the world's rule (`Ports.in_port_at`) says in port only where she has arrived (`brains.bound_ports`): the port her intent is bound for; before her first state, the port she lies in drawn for her voyage or sails from; while she is in port, the port she lies in, till she sails. Elsewhere the outer road alone says it, as on the trunk. A ship come to for shelter on her way to another port is at anchor, and weighs by the weather and the hour. My own probe (the reader's ships not in hand: a trader at a port's anchorage on her way to another, the wind west 12 knots, the player's ship sixty miles off, 30 h): Torbay, from Plymouth for Portsmouth, the trunk at anchor, weighs at 07:03, 92.6 nm made good; 1cc954df in port at 06:01, weighs at 18:02, 73.2 nm; this build as the trunk, hour by hour, and in port at Portsmouth at 28 h. The Havre's Little Road, from Boulogne for Portsmouth: 83.6, 47.8, 83.6 nm. The ten traders and the smack home, again: as reported (in port, sold, home; the smack in port and done at Falmouth, Plymouth and Dover within 0.11 nm). Pinned: 7-790, the in-port rule's three cases (fast) and the Torbay shelter sailed (slow).
2. **N1, the far captain re-laid her old port's track out from mid sea.** Mended in the far captain: a passage laid at sea is laid from where she is; the port she weighed from is forgotten once she is beyond its reach (`FarCaptain._plan`, `_lying_at`). The probe's two ships given Plymouth and Boulogne as the ports they weighed from: the trunk 17.8 and -0.2 nm made good in 30 h (turned back), this build 92.6 and 83.6. Pinned: 7-790, a trader thirty miles out of Plymouth lays her passage again and heads on for Portsmouth, her plan with no anchor at Plymouth, six miles nearer in three hours. The crewed captain's form (`Captain._plan`, captains.py 4445, `departing = p.in_port or self._departing`) is not mended: the one place both captains read is `Planner.legs_for`, where two lines would keep a departing port only while `start` lies within its reach; that moves the crewed captain's plans, and is the lead's to carry.
3. **The Brest movers, again.** The 49 shipped scenarios, 13 h, the trunk d4652eb3 beside this build: 42 the same; seven move, the player's log the same in each: merchant-brig, merchant-cutter, merchant-schooner-plymouth, merchant-ship, prize-home, smack-falmouth, the-channel-observed. Vessel by vessel, the cause of each: a ship the business draws during the run lying at the Bay of Brest's anchorage, 8.1 nm inside its road, by `Business._anchored_in` ("a ship drawn lying in a port", her business there part done): merchant-brig and merchant-cutter business-17 (trade wine from Brest to Falmouth) and business-18 (a fisherman, Brest her home); merchant-schooner-plymouth the same two; merchant-ship business-22 (wine, Brest to Falmouth); prize-home and the-channel-observed business-1 (salt, Brest to Falmouth), business-23 and business-24 (fishermen of Brest), business-25 and business-26 (canvas and wine, Brest to Plymouth); smack-falmouth business-23 (wine, Brest to Falmouth). None is bound for Brest; each lies in the port her voyage sails from, drawn so, and is in port there by the rule's "before her first state"; on the trunk she was at anchor and weighed at the hour. The others that move follow them: the cruisers that chase them (business-11, 14, 21), the convoy in their company (hirondelle, palinure), and prize-home's King's ship business-22 (cruising off the Lizard, not drawn in port: her first state, on passage, at 06:51 against 05:00; not traced further). merchant-schooner-plymouth moves also by item 2: business-3, at sea, lays her passage again at 06:40, on the trunk beginning with Plymouth's track to sea, on this build for her destination. A choice for the lead: if a ship drawn lying in her port of departure is to be at anchor and not in port, it is one clause of `bound_ports`, and 7-790's Little Road and arrived truths pin it now. CORRECTED (the lead's reading of e3561c8f): the player's log was not the same in merchant-schooner-plymouth (153 lines on the trunk, 149 here), and her mover, business-3, was at sea off Plymouth and not at Brest; the true account is the fourth build's, item 2.
4. **Not measured before.** A prize sent in (`prizes._give_intent`, "carry the prize to <port>"): to Portsmouth, the trunk at its anchorage 0.08 nm by hour 11 and never in port nor done (at 30 h still "on passage"), 1cc954df and this build in port at hour 11, done at hour 12; to Plymouth, whose anchorage is within its road's reach, the same on all three (done at hour 8). A convoy and a squadron (`squadrons.py` 833 and 871 read "commander in port" from the commander's state and his perception's port): smack-falmouth's convoy-18 (Falmouth to St Mary's) and the Brest blockade, 40 h, byte for byte the same on the trunk, 1cc954df and this build, the anchor signal made once at 39:45, at St Mary's by its road. A commodore anchored in a road on his way was not sailed: `Business.draw_convoy` refused every pair of the probe's Channel ports on all three trees (the way out crosses the land). By the rule he is at anchor there, as on the trunk; on 1cc954df he was in port, and his convoy signalled to anchor.
5. **The fishermen.** Both claims stand, of two draws, each to be run again: smack-falmouth begun as the harbour begins it (`tools/checkpoint_names.scenario_world(path, 0)`, the scenario's own seed), 40 h. The business's own draw, its fishermen on their grounds at the start (business-7 to 10): four land on this build and on 1cc954df (three at Brest, 0.5, 0.6 and 2.1 tons; one at Plymouth, 0.5), one on the trunk (Plymouth's): the Brest three come to at the Bay of Brest's anchorage, their destination, and rode there "on passage" on the trunk. The reader's draw, four more leaving home (`Business._fisherman(at_start=False)` after the scenario's own): one lands on all three trees (business-24, 0.2 tons at Plymouth); the others are fishing or on their way home.
**Read by a reader other than the builder** (one, on d8e74336, against items 1, 2 and 6): the code does what items 1 and 2 say, no shelter case in port by the new branch; no test of before changed, loosened, removed or moved slow. Gaps, each closed: the "or sails from" clause pinned on its own (a ship placed at her intent's port of origin, no port weighed from given); the track out pinned where she lies within the port she weighs from; the course out's "beyond reach" pinned a mile off, beyond the leg's half mile though within the port's two; the Torbay truth's name, docstring and setup made true (she lays her passage afresh as she weighs, as on the trunk, the at-anchor state holding the anchor as her plan to take up; its count of layings was set to one within this build, before any report, and a setup line that did nothing removed; on 1cc954df she weighed at 18:02 and did not turn back, the trunk did); `bound_ports` returns an empty tuple, not None.

6. **Fast pins** (7-790): the in-port rule's three cases (arrived, sheltering, drawn lying, and in port where she lies till she sails); `_weighed_from` on a laid list of legs (the lying anchorage left out alone; the destination's laid when none remains; beyond reach, or another port's, untouched); a passage laid again at sea heads on. Eight mutants, each killed in the fast tier (below).

## The fourth build: the lead's list of e3561c8f

The third build was read and its code held; four things, taken up here. The trunk was merged first as it stood (bbe086f1), as merge 29a3e342, and again before the tiers (5af7c7ef, as merge 478aac4d; above).

1. **The ruling: a ship drawn lying in her port of departure is at anchor, as on the trunk.** The before-first-state clause of `bound_ports` is gone: she is in port by the world's rule only at the port her intent is bound for (drawn or placed lying there, or come to in it) and, while she is in port, where she lies till she sails. Drawn lying for her voyage out (`Business._anchored_in`), or placed, in the port she sails from, beyond its road's reach, she is at anchor and weighs after the hour by day and in clear weather. OLD (e3561c8f): in port there, she waited out the business's twelve hours less her drawn hours doing nothing, and left eight to ten hours after the draw by a rule that reads neither light nor fog. Pins moved (this package's own, 7-790): the in-port rule's drawn and placed cases now at anchor, with a new case, drawn lying in the port she is bound for, in port; and the Little Road's trader at anchor as drawn, weighing between `AT_ANCHOR_LEAST_S` and five minutes after it (it had pinned "in port"). The ten ports again: every trader ends her voyage in port with her cargo sold, home or sailing with a return cargo; the four beyond their road's reach (the Havre, Portsmouth, Torbay, San Fiorenzo) weigh at the hour and arrive sooner (the Havre's at Dover at 36 h, against 37; Portsmouth's at the Havre at 17 h, against 24; Torbay's at Dartmouth at 4 h, against 16; San Fiorenzo's at Bastia at 9 h, against 17). The fishermen's draw A again: the same four land.

2. **The shipped scenarios, the account made true.** The third build's account said the player's log was the same in all seven movers and every move at Brest; in merchant-schooner-plymouth it was not. After the ruling, the 49 again, the trunk bbe086f1 beside this package at 1500414c, 13 hours, the far ships every ten minutes and the player's whole log line by line: **48 the same**, far ships and log; the six that moved at Brest move no longer. **One moves: merchant-schooner-plymouth, and her player's log changes**, 153 lines on the trunk, 149 here. Her business-3, the schooner from Plymouth bound for 47 55 N 6 30 W, is the same on both to tick 23940, where she lays her passage again 5.7 nm from Plymouth's anchorage in the Sound (beyond its 2 nm reach), 5.9 nm from the player's ship. On the trunk she still holds Plymouth as the port she weighed from, lays its track to sea from there, turns back for its mark at 50 18.3 N 4 08 W, beats toward it (3.9 nm SE of the player at 25200), and is in distress from 28980, 4.3 nm ESE of him to the end. Here she has forgotten it and stands on south for her destination (7.6 nm off at 25200; out of sight by 39000). That is N1's mend doing right. The player's log, trunk beside new:

   | tick | the trunk | this package |
   |---|---|---|
   | 25140 | Forenoon watch (11:59) Sail ho! A schooner abeam to larboard, bearing SE, distant three miles. (business-3) | (none) |
   | 26820 | Afternoon watch (12:27) The schooner on the larboard quarter is out of sight. | (none) |
   | 39120 | Afternoon watch (15:52) Sail ho! A sail on the starboard quarter, bearing ESE, distant four miles. (business-3, in distress) | (none) |
   | 42540 | First dog watch (16:49) Sail ho! A sail abeam to starboard, bearing SW by W, distant four leagues. | ... distant three leagues. |
   | 43080 | First dog watch (16:58) The sail abeam to starboard is out of sight. | (none) |

   The sail at 42540 is business-9, keeping her station 12.0 nm SW by W of the player at the same place on both: the lookout draws the eye's error for each sighting in turn from the `sail` stream (`lookout.py`), and with two sightings of business-3 fewer before it her estimate draws another, "three leagues" for "four". Every other line is the trunk's, at the same tick. The run took 452 s on the trunk and 260 s here.

3. **A reach taken twice as wide.** Pinned (7-790, fast): a reach and a half out, three miles south of Plymouth's road and in no port's reach, a trader who weighed from Plymouth forgets it as she lays her passage. With `_lying_at` reading `nearest_to` within twice `reach_nm` the truth fails (`'plymouth' == ''`).

4. **The browser's round-trip.** Its four saves timed on a quiet machine (load about 1), the trunk bbe086f1 and this package at 1500414c in turn, three times each, by a scratch plugin around the test's own waits, the test unchanged. Mean seconds, `busy` set to `busy` cleared, trunk beside new: smack-falmouth 14.90 and 13.41; lugger-roscoff 11.46 and 10.22; directed-passage 4.39 and 4.37; dispatches-falmouth 4.21 and 4.05; the fifth save 4.20 and 3.89; the whole test 67.1 and 62.4. This package makes no save slower; nothing owed, the test untouched.

**Mutants of this build** (`freesail/world/brains.py`, each in a copy of the tree, the fast truths of 7-790 run): nine, each killed in the fast tier.

| mutant | killed by |
|---|---|
| M1 the in-port rule for any port (1cc954df's) | the in-port rule |
| M2 her destination not counted | the in-port rule |
| M3 the port she sails from counted before her first state (e3561c8f's) | the in-port rule |
| M4 the port she lies in not kept while in port | the in-port rule |
| M5 the port weighed from never forgotten | a passage laid again at sea |
| M6 lying at any port she weighed from | a passage laid again at sea |
| M7 the anchorage left out beyond its reach | her course out |
| M8 no destination anchorage laid | her course out |
| M9 the reach taken twice as wide (the lead's) | a passage laid again at sea |

**Read by a reader other than the builder** (one, on 1500414c, against items 1 and 3): `bound_ports` and `perceive_vessel` give in port at the destination, not at the port of departure before her first state (drawn or placed), in port where she lies while in port, and nothing else changed; no path leaves a ship drawn at her departure port beyond the road's reach in port there before she sails. The moved pins pin that, the Little Road's more strictly than before; nothing loosened. The doubled reach fails the new case. Its one gap, the truths' module words still telling the old rule, closed in 63b7f166.

## The tiers

On Python 3.11.18 (the default `python3` here is 3.13.18), four workers, `__pycache__` cleared before each run.

**The slow tier, whole, on 3b72b033** (this package with the trunk at c16f40f2 merged): every file that holds a slow test, 78 files and 689 tests, `--slow -m "slow and not pace"`. In total: 678 passed, 11 xfailed, none failed.

- `test_known_truths.py`: 265 passed, 8 xfailed (1 h 7 min).
- Twenty files: 182 passed (1 h 7 min). They are `test_mends_126`, `test_bellerophon`, `test_agents`, `test_far_action`, `test_range_audit`, `test_ships_hierarchy`, `test_checkpoint`, `test_reckoning`, `test_captains`, `test_readings`, `test_weigh_signals_checkpoint`, `test_lying_to`, `test_routine`, `test_captain_trials`, `test_chart`, `test_flags`, `test_longitude`, `test_rollup`, `test_strain` and `test_weather_script`.
- Nineteen files: 34 passed (9 min). They are `test_crews`, `test_evolutions`, `test_rig_geometry`, `test_tell`, `test_bilander`, `test_captive`, `test_director`, `test_fishing`, `test_orders_m4a`, `test_prize_scenarios`, `test_server`, `test_chart_audit`, `test_far_last_list`, `test_log_lines`, `test_observer`, `test_prize_court`, `test_sail_by_name`, `test_tackle_orders` and `test_visitor_name`.
- Nineteen files: 161 passed, 3 xfailed (19 min). They are `test_take_up_at_anchor`, `test_knowledge`, `test_browser_probe`, `test_staying`, `test_catalogue`, `test_business`, `test_hands`, `test_studding`, `test_ports`, `test_sea`, `test_agent_api`, `test_mcp_server`, `test_standing`, `test_python_api`, `test_court`, `test_harbour`, `test_regatta`, `test_signals` and `test_weather`.
- Nineteen files: 36 passed (16 min). They are `test_canvas`, `test_door_follows`, `test_prizes`, `test_sun`, `test_trim_order`, `test_boat_names`, `test_crew_orders`, `test_far_hail`, `test_held_hulls`, `test_orders_places`, `test_replay`, `test_subtypes`, `test_company_moved`, `test_local_runner`, `test_neufchatel`, `test_parity`, `test_rig_words`, `test_sights` and `test_via`.
- `tests/test_api_door.py`: 19 passed.

The whole slow tier was run, not a list of reach: 31 of these files lay outside the reach list of the build before, so all of them were run.

**The fast tier, whole, on 3b72b033:** 9605 passed, 1 xfailed, 1 failed (1 h 40 min). The one failure was the trunk's truth 7-800 (`tests/test_downloads.py`, "no chart tile was opened"). On 3b72b033 it passed alone and in its own file (19 passed). On the trunk at c16f40f2, with none of this package's code, it failed in the same way after a test that had run the tender's world. Its helper emptied the `functools` caches but not the charts' module dict (`freesail/world/chart.py`, `_CHARTS`). Package 130 has since mended it, and the mend is merged here at d190376b.

**The fast tier, whole, on 7d682385** (merged with the trunk at d190376b, the hash reported): 9671 passed, 1 xfailed, none failed (1 h 43 min). Truth 7-800 is among them.

The slow tier was not run again for that merge: the merge changes no game file and no slow test. The commit that adds this section changes this report alone.
