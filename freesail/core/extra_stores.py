"""The register of every place the game's code stores into a ship's `extra` (carried
fault 142).

A checkpoint (`freesail/core/replay.py`) is a pickle of the World, every ship's `extra`
in it. A new kind of state put there and never met by the checkpoint's census broke
every later checkpoint of a game that made it, in silence, until someone went to look:
the store of shot plugs (carried fault 123) and the fight on deck (142). This register
names each place (its module and its key, as the code writes the key) and what holds it,
and `tests/test_extra_stores.py` keeps it true: its fast half fails on a store the code
makes with no row here, and its slow half plays each world named here, checkpoints it,
reads it back and sails both on.

WHAT A BUILDER DOES WHEN THE FAST HALF FAILS ON A NEW STORE. The store you added will be
in every checkpoint of a game that makes it, so a world must play it. Name the census
world that does (`tools/checkpoint_names.py`, `jobs`: a world already there, or one you
add to `MADE` beside the others), then run the slow half and the checkpoint's census
(`python tools/checkpoint_names.py`; `--write` if it names a new class), so that the
store is shown to read back. Where the store never outlives the call that makes it, say
so with the line that takes it out (`GONE`). A new store is never added as `WANTING`.
`python tools/extra_stores.py` lists the places with no row.

The rows wanting a world are a debt, pinned by name (`WANTING_ROWS`) and by count
(`WANTING_A_WORLD`): the fast half fails on a wanting row the pin does not name, and asks
for the pin to be lowered when one leaves it. A store shown not to read back is a fault
of its own, held as `FAULT` by its carried number under the same rule (`FAULT_ROWS`,
`KNOWN_FAULTS`), until it is mended.

The world a row names is one that runs that row's own store line, not one that holds the
key because another module or a kept save put it there; each row was so shown when the
register was made, by tracing the lines each world runs (2026-12-18). The slow half then
checks the key held at the world's checkpoint, which a key two modules write passes when
either does: a row names its world by the line, which the slow half cannot tell.
"""

from __future__ import annotations

WORLD = "world"  # the census world that plays it (`tools/checkpoint_names.job_name`)
GONE = "gone"  # taken out within the call that makes it: the place that takes it out
WANTING = "wanting"  # no census world plays it yet: what would
FAULT = "fault"  # it does not read back: its carried fault's number
EMPTY = "empty"  # an empty `extra` given whole, holding no store: whose it is

# The count of rows wanting a world; it may only fall
WANTING_A_WORLD = 48
# The count of rows held as known faults; it may only fall
KNOWN_FAULTS = 0

# The rows wanting a world, by name: a row may leave this set (its world named, or
# taken out within its call), never join it
WANTING_ROWS: frozenset[tuple[str, str]] = frozenset(
    {
        ("freesail.combat.action", "'outlaw'"),
        ("freesail.combat.boarding", "'struck'"),
        ("freesail.combat.hits", "'helm_lost'"),
        ("freesail.evolutions.repair_scripts", "'helm_by_tackles'"),
        ("freesail.evolutions.repair_scripts", "'helm_rate_share'"),
        ("freesail.evolutions.repair_scripts", "'spare_cordage_fathoms'"),
        ("freesail.evolutions.repair_scripts", "'spare_sails'"),
        ("freesail.evolutions.repair_scripts", "'spare_spars'"),
        ("freesail.evolutions.scripts", "'braced_for_helm'"),
        ("freesail.evolutions.scripts", "'hove_to'"),
        ("freesail.evolutions.scripts", "'lying_to.hands'"),
        ("freesail.evolutions.scripts", "'spare_cordage_fathoms'"),
        ("freesail.evolutions.scripts", "'spare_sails'"),
        ("freesail.evolutions.scripts", "'spare_spars'"),
        ("freesail.evolutions.scripts", "LATEEN_CAST"),
        ("freesail.evolutions.scripts", "LATEEN_IN_IRONS"),
        ("freesail.evolutions.scripts", "LATEEN_LEFT_ABACK"),
        ("freesail.evolutions.scripts", "LATEEN_PRACTICE"),
        ("freesail.orders.crew", "WATCH_CALLS"),
        ("freesail.orders.fight", "'laying_aboard'"),
        ("freesail.orders.gunnery", "'struck'"),
        ("freesail.orders.storm", "KEPT"),
        ("freesail.orders.storm", "PENDING"),
        ("freesail.orders.storm", "SEEN"),
        ("freesail.orders.verbs", "YARDS_BY_HAND"),
        ("freesail.physics.integrate", "'by_hand'"),
        ("freesail.physics.sails", "'by_hand_full'"),
        ("freesail.physics.sails", "LATEEN_PRESSED"),
        ("freesail.ship.parts", "'booms'"),
        ("freesail.ship.parts", "'cordage'"),
        ("freesail.ship.parts", "'sail_room'"),
        ("freesail.ship.parts", "'spare_cordage_fathoms'"),
        ("freesail.ship.parts", "'spare_sails'"),
        ("freesail.ship.parts", "'spare_spars'"),
        ("freesail.world.boats", "'boat_in_tow'"),
        ("freesail.world.boats", "'tow'"),
        ("freesail.world.boats", "TOWED_TOO_FAST"),
        ("freesail.world.captains", "SPAR_WORK_WEATHER_HELD"),
        ("freesail.world.command", "'water_depth_m'"),
        ("freesail.world.crews", "'far_danger_tick'"),
        ("freesail.world.fishing", "'gear_drag'"),
        ("freesail.world.ground", "'aground'"),
        ("freesail.world.ground", "'leak_m_per_h'"),
        ("freesail.world.hail", "'hail_pending'"),
        ("freesail.world.orders", "'glass_broken'"),
        ("freesail.world.relations", "CHANGED_HANDS"),
        ("freesail.world.water", "'foundered'"),
        ("freesail.world.water", "'leak_m_per_h'"),
    }
)
# The rows held as known faults, by name, under the same rule
FAULT_ROWS: frozenset[tuple[str, str]] = frozenset()

REGISTER: dict[tuple[str, str], tuple[str, str]] = {
    ("freesail.agents.seat", "'player_seat'"): (WORLD, "wardroom"),
    ("freesail.api.sail_keys", "FROM_HIS_COT"): (
        GONE,
        "api.sail_keys _as_the_giver takes it out in its finally, the order read at the door",
    ),
    ("freesail.api.sail_keys", "ORDER_ACTOR"): (
        GONE,
        "api.sail_keys _as_the_giver takes it out in its finally, the order read at the door",
    ),
    ("freesail.api.session", "'crew'"): (WORLD, "plugs"),
    ("freesail.api.session", "'on_world'"): (
        GONE,
        'core.replay takes it out as the World is made (`on_world = ... .pop("on_world")`)',
    ),
    ("freesail.api.session", "'routine'"): (WORLD, "plugs"),
    ("freesail.api.viewer_ships", "'signals'"): (
        GONE,
        "api.viewer_ships _Copies.snap takes it out in its finally, the far copy's snapshot made",
    ),
    ("freesail.combat.action", "'outlaw'"): (
        WANTING,
        "a ship known for an outlaw by her colours, in a fight",
    ),
    ("freesail.combat.action", "'struck'"): (WORLD, "orders"),
    ("freesail.combat.action", "'struck_seen'"): (WORLD, "plugs"),
    ("freesail.combat.boarding", "'fight'"): (WORLD, "boarding"),
    ("freesail.combat.boarding", "'grappled_to'"): (WORLD, "boarding"),
    ("freesail.combat.boarding", "'struck'"): (
        WANTING,
        "a deck carried by boarders from a far sail with no company of her own modelled",
    ),
    ("freesail.combat.guns", "'battery'"): (WORLD, "plugs"),
    ("freesail.combat.hits", "'boats_stove'"): (WORLD, "world 0"),
    ("freesail.world.boats", "'boats_lost'"): (WORLD, "boat lost"),
    ("freesail.combat.hits", "'damage'"): (WORLD, "plugs"),
    ("freesail.combat.hits", "'helm_lost'"): (
        WANTING,
        "a fight on until a shot carries away her wheel",
    ),
    ("freesail.combat.marks", "'practice'"): (WORLD, "practice"),
    ("freesail.combat.morale", "'morale'"): (WORLD, "boarding"),
    ("freesail.combat.small_arms", "'musketry'"): (WORLD, "boarding"),
    ("freesail.core.world", "'agent_journals'"): (WORLD, "plugs"),
    ("freesail.core.world", "'agents'"): (WORLD, "plugs"),
    ("freesail.core.world", "'bottom'"): (WORLD, "boarding"),
    ("freesail.core.world", "'motion'"): (WORLD, "boat"),
    ("freesail.core.world", "'navigation'"): (WORLD, "boarding"),
    ("freesail.core.world", "'rng'"): (WORLD, "plugs"),
    ("freesail.core.world", "'standing'"): (WORLD, "plugs"),
    ("freesail.core.world", "'stations'"): (WORLD, "plugs"),
    ("freesail.core.world", "'tide_state'"): (WORLD, "boarding"),
    ("freesail.core.world", "'water'"): (WORLD, "boarding"),
    ("freesail.core.world", "'water_depth_m'"): (WORLD, "boarding"),
    ("freesail.core.world", "FROM_HIS_COT"): (
        GONE,
        "core.world World._submit_awake takes it out in its finally, the order carried out",
    ),
    ("freesail.core.world", "ORDER_ACTOR"): (
        GONE,
        "core.world World._submit_awake takes it out in its finally, the order carried out",
    ),
    ("freesail.core.world", "ORDER_BY_STATION"): (
        GONE,
        "core.world World._submit_awake takes it out in its finally, the order carried out",
    ),
    ("freesail.crew.health", "'health'"): (WORLD, "plugs"),
    ("freesail.crew.quarters", "'quarters'"): (WORLD, "plugs"),
    ("freesail.evolutions.action_scripts", "'cleared'"): (WORLD, "orders"),
    ("freesail.evolutions.action_scripts", "'cleared_boat'"): (WORLD, "cleared"),
    ("freesail.evolutions.action_scripts", "'cleared_parts'"): (WORLD, "put back"),
    ("freesail.evolutions.repair_scripts", "'helm_by_tackles'"): (
        WANTING,
        "her helm lost and the relieving tackles rove",
    ),
    ("freesail.evolutions.repair_scripts", "'helm_rate_share'"): (
        WANTING,
        "her helm lost and the relieving tackles rove",
    ),
    ("freesail.evolutions.repair_scripts", "'shot_plugs'"): (WORLD, "plugs"),
    ("freesail.evolutions.repair_scripts", "'spare_cordage_fathoms'"): (
        WANTING,
        "preventers rigged from her spare cordage",
    ),
    ("freesail.evolutions.repair_scripts", "'spare_sails'"): (
        WANTING,
        "a leak fothered with a sail drawn from her spares",
    ),
    ("freesail.evolutions.repair_scripts", "'spare_spars'"): (
        WANTING,
        "a jury mast rigged from her spare spars",
    ),
    ("freesail.evolutions.runner", "'evolutions'"): (WORLD, "plugs"),
    ("freesail.evolutions.runner", "'true_wind_kn'"): (WORLD, "plugs"),
    ("freesail.evolutions.runner", "YARDS_WORKED"): (WORLD, "practice"),
    ("freesail.evolutions.scripts", "'astern_s'"): (WORLD, "astern"),
    ("freesail.evolutions.scripts", "'boxed_off'"): (WORLD, "scenario captive.yaml 600"),
    ("freesail.evolutions.scripts", "'braced_for_helm'"): (
        WANTING,
        "her yards braced up for the helm: a square sail set, no anchor down, no helm work on",
    ),
    ("freesail.evolutions.scripts", "'hauled_for_helm'"): (WORLD, "lateens"),
    ("freesail.evolutions.scripts", "'hove_to'"): (
        WANTING,
        "a ship hove to and held so at the checkpoint",
    ),
    ("freesail.evolutions.scripts", "'in_irons_s'"): (WORLD, "scenario captive.yaml 600"),
    ("freesail.evolutions.scripts", "'lying_to.hands'"): (
        WANTING,
        "a ship lying to with her hands told off to it (a gale's lying to)",
    ),
    ("freesail.evolutions.scripts", "'spare_cordage_fathoms'"): (
        WANTING,
        "a rope rove anew from her spare cordage",
    ),
    ("freesail.evolutions.scripts", "'spare_sails'"): (
        WANTING,
        "a split sail replaced by one drawn from her spares",
    ),
    ("freesail.evolutions.scripts", "'spare_spars'"): (WANTING, "a spar shifted from her spares"),
    ("freesail.evolutions.scripts", "'told_astern'"): (WORLD, "astern"),
    ("freesail.evolutions.scripts", "FILLED_WATCH"): (WORLD, "orders"),
    ("freesail.evolutions.scripts", "LATEEN_CAST"): (
        WANTING,
        "a lateen ship luffing until her yard is cast",
    ),
    ("freesail.evolutions.scripts", "LATEEN_IN_IRONS"): (
        WANTING,
        "a lateen ship caught in irons coming about",
    ),
    ("freesail.evolutions.scripts", "LATEEN_LEFT_ABACK"): (
        WANTING,
        "a lateen ship's wear given up, left aback",
    ),
    ("freesail.evolutions.scripts", "LATEEN_PRACTICE"): (
        WANTING,
        "a lateen ship's yards practised (a xebec's or polacre's practice set)",
    ),
    ("freesail.evolutions.scripts", "WATCH_BRACED"): (WORLD, "scenario lesson-falmouth.yaml 600"),
    ("freesail.evolutions.trim", "'trim.sheet_geometry'"): (WORLD, "practice"),
    ("freesail.orders.crew", "WATCH_CALLS"): (
        WANTING,
        "the watch called by an officer's order while the watch below sleeps",
    ),
    ("freesail.orders.fight", "'laying_aboard'"): (
        WANTING,
        "lay her aboard given against a ship in range",
    ),
    ("freesail.orders.ground_tackle", "'evolutions'"): (
        GONE,
        "orders.ground_tackle check puts hers back, or takes the stand-in out, in its finally",
    ),
    ("freesail.orders.gunnery", "'struck'"): (
        WANTING,
        "the colours struck by the gunnery's own rule in a ship fought with no World about her",
    ),
    ("freesail.orders.navigation", "COURSE_PENDING"): (
        WORLD,
        "scenario exercising-the-great-guns.yaml 600",
    ),
    ("freesail.orders.navigation", "HELD_FOR_SAIL_LAST"): (WORLD, "practice"),
    ("freesail.orders.navigation", "STERN_WATCH"): (WORLD, "plugs"),
    ("freesail.orders.navigation", "SWEEPS_COURSE"): (WORLD, "sweeps"),
    ("freesail.orders.resolve", "'orders.nouns'"): (WORLD, "practice"),
    ("freesail.orders.station", "'station'"): (WORLD, "scenario captive.yaml 600"),
    ("freesail.orders.storm", "KEPT"): (WANTING, "a gale with the jibs kept on her"),
    ("freesail.orders.storm", "PENDING"): (WANTING, "a gale's storm canvas ordered and pending"),
    ("freesail.orders.storm", "SEEN"): (WANTING, "a gale with the jibs kept on her"),
    ("freesail.orders.verbs", "YARDS_BY_HAND"): (WANTING, "the yards braced by hand"),
    ("freesail.physics.hull", "'hull'"): (WORLD, "plugs"),
    ("freesail.physics.integrate", "'by_hand'"): (WANTING, "the yards braced by hand"),
    ("freesail.physics.oars", "'oars'"): (WORLD, "boat"),
    ("freesail.physics.oars", "SWEEPS"): (WORLD, "sweeps"),
    ("freesail.physics.sails", "'by_hand_full'"): (WANTING, "the yards braced by hand, full"),
    ("freesail.physics.sails", "'helm_mark'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "'helm_mark_alone'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "'helm_mark_sail'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "'helm_rest'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "'helm_rest_sail'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "'luff_angle'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "'sails.backed_by_order'"): (WORLD, "practice"),
    ("freesail.physics.sails", "'sails.backed_for'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "'sails.backed_said'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "'sails.blanket_reach'"): (WORLD, "plugs"),
    ("freesail.physics.sails", "'sails.bowlines'"): (WORLD, "plugs"),
    ("freesail.physics.sails", "'sails.load_paths'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "'sails.spar_places'"): (WORLD, "plugs"),
    ("freesail.physics.sails", "'sails.square_rigged'"): (WORLD, "plugs"),
    ("freesail.physics.sails", "'sails.yard_level'"): (WORLD, "boarding"),
    ("freesail.physics.sails", "LATEEN_PRESSED"): (
        WANTING,
        "a lateen yard pressed past its strain in a breeze",
    ),
    ("freesail.physics.sails", "RIG_KEY"): (
        GONE,
        "physics.integrate step takes it out in its finally (`release_rig`)",
    ),
    ("freesail.physics.strain", "'strain'"): (WORLD, "plugs"),
    ("freesail.physics.strain", "'strain.parts_by_kind'"): (WORLD, "plugs"),
    ("freesail.ship.graph", "<the whole extra>"): (
        EMPTY,
        "Ship.__init__: every ship's own extra, made empty at her making",
    ),
    ("freesail.ship.parts", "'booms'"): (
        WANTING,
        "her spare spars first read, a spar drawn from them",
    ),
    ("freesail.ship.parts", "'cordage'"): (
        WANTING,
        "her spare cordage first read, a rope drawn from it",
    ),
    ("freesail.ship.parts", "'ground_tackle'"): (WORLD, "practice"),
    ("freesail.ship.parts", "'magazine'"): (WORLD, "plugs"),
    ("freesail.ship.parts", "'sail_room'"): (
        WANTING,
        "her sail room first read, a sail drawn from it",
    ),
    ("freesail.ship.parts", "'spare_cordage_fathoms'"): (
        WANTING,
        "her spare cordage first read, a rope drawn from it",
    ),
    ("freesail.ship.parts", "'spare_sails'"): (
        WANTING,
        "her sail room first read, a sail drawn from it",
    ),
    ("freesail.ship.parts", "'spare_spars'"): (
        WANTING,
        "her spare spars first read, a spar drawn from them",
    ),
    ("freesail.world.boats", "'boat_in_tow'"): (WANTING, "a boat in tow astern"),
    ("freesail.world.boats", "'tow'"): (WANTING, "a boat towing her"),
    ("freesail.world.boats", "TOWED_TOO_FAST"): (
        WANTING,
        "a boat in tow at a speed that swamps her",
    ),
    ("freesail.world.captains", "<the whole extra>"): (
        EMPTY,
        "spares_of: a stand-in made inside the call, of no world, to read her spares by",
    ),
    ("freesail.world.captains", "SPAR_WORK_WEATHER_HELD"): (
        WANTING,
        "a captain holding spar work for the weather in a gale",
    ),
    ("freesail.world.captive", "'parole_asked'"): (WORLD, "scenario captive.yaml 600"),
    ("freesail.world.captive", "'prisoners'"): (WORLD, "scenario captive.yaml 600"),
    ("freesail.world.command", "'water_depth_m'"): (
        WANTING,
        "a ship taken up at an anchorage and laid at her anchor, not at a berth",
    ),
    ("freesail.world.crews", "'far_danger_tick'"): (
        WANTING,
        "a far ship in danger, a lee shore under her",
    ),
    ("freesail.world.crews", "'signals'"): (WORLD, "boarding"),
    ("freesail.world.crews", "'vessels_view'"): (WORLD, "boarding"),
    ("freesail.world.fishing", "'gear_drag'"): (WANTING, "a fishing ship crewed with her gear out"),
    ("freesail.world.ground", "'aground'"): (WANTING, "a ship run aground"),
    ("freesail.world.ground", "'leak_m_per_h'"): (WANTING, "a ship run aground and leaking"),
    ("freesail.world.ground", "'well_sounded'"): (WORLD, "orders"),
    ("freesail.world.hail", "'hail_pending'"): (WANTING, "a hail made and its answer pending"),
    ("freesail.world.musters", "'crew'"): (WORLD, "scenario captive.yaml 600"),
    ("freesail.world.orders", "'glass_broken'"): (
        WANTING,
        "the glass broken by a world order's effect",
    ),
    ("freesail.world.prize_court", "'prize_accounts'"): (WORLD, "wardroom"),
    ("freesail.world.prizes", "'prisoners'"): (WORLD, "scenario captive.yaml 600"),
    ("freesail.world.prizes", "'prize_crews'"): (WORLD, "scenario prize-home.yaml 600"),
    ("freesail.world.prizes", "'signals'"): (WORLD, "scenario captive.yaml 600"),
    ("freesail.world.relations", "CHANGED_HANDS"): (
        WANTING,
        "a mark that changes hands, a prize retaken",
    ),
    ("freesail.world.signals", "'signals'"): (WORLD, "boarding"),
    ("freesail.world.water", "'foundered'"): (WANTING, "a ship foundered"),
    ("freesail.world.water", "'leak_m_per_h'"): (WANTING, "the leaks stopped after a hole"),
    ("freesail.world.water", "'well'"): (WORLD, "plugs"),
}
