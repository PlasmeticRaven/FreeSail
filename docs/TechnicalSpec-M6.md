# FreeSail: Technical Specification, Milestone 6 (Officers and captains)

**Draft of 2026-10-09; the owner's seven rulings given the same day (§31, decision 39).** Companion to `docs/TechnicalSpec-M0-M2.md`,
`-M3.md`, `-M3b.md`, `-M4.md` and `-M5.md`, whose conventions hold. Milestone 6 is three
short gates and a chart line that runs beside them:

- **6a. People and the captain's station:** the ship's company as people with stations
  and places; the captain's station a model may hold, under the same contract as the
  officer's; the rules-based captain as the floor under every station nobody holds; an
  officer's own reckoning; the lessons in the primer.
- **6b. The wardroom:** several models on one ship through several doors, with the
  player or without him; the pace rule; the deck's conversation; the API door; the
  replay driven by the transcript.
- **6c. Other ships with captains, and the regatta:** the crewed promotion of a near
  ship under a rules-based captain; a model captain of another ship under the player's
  compression; the regatta harness and the parity tests; the director's seat as a hook.
- **The chart line: the voyage to Madeira.** The Channel east to about one degree west,
  the French and Iberian coasts with their ports, Madeira, and the sea between at the
  Atlantic's level, as five Opus blocks and one Fable package for the stitching.

*Proves: parity; the game can be played by a model, at any station and on any ship.*

Owner's decisions that shape this chapter (2026-10-08 and 09, on the review of gate 5c's
playtests and the fold-in of m5c-c; decision 38): the wardroom is wanted, several models
on one ship with the player or without; a jump to 1x on any model's sampling in any role
is the testing setting; the director manages mostly by world orders and seats an agent
only for the durable, interaction-heavy roles, so that a few sessions cover many roles,
which rests on a model captain commanding through standing orders and the rest of the
order hierarchy, and on the rules-based captain as a reliable stand-in; ships, then the
director, then combat (M6, M7b, M7); the $200 of API credit goes to play through an API
door, not to building; the next chart goal is a voyage with few or no marks, from where
we are to Madeira with the French and Iberian coasts and the logical ports, and the
Channel to about one degree west, as four or five Opus blocks with a Fable subagent for
the cross-region stitching. The lessons of the ten playtests are the review's second
edition (`docs/playtests/2026-10-05-gate-5c-review/report-2.md`, G19 above all) and the
tuning notes of 37d to 37l. The commitments in `docs/agents/README.md` and decisions 16
to 18, 23, 25, 30 and 33 to 38 of the proposal are requirements here.

Three rules run through every section. The two of milestone 5 hold: **everything inward
is reachable by an order or a reading; everything outward arrives through something the
ship models**, and **the world keeps the truth and the captain keeps his account**. The
third is this milestone's: **a station is a person aboard, and a person aboard is a
station; what no model holds, the rules hold.** Every officer of the ship's company is a
person with a place and a state whether a model holds him or not; a model that takes a
station takes that person's place and no more; and the rules-based captain, the mate who
keeps the deck by the book, the master who works the account, are what the game does when
nobody is seated, so that a ship with no model aboard sails, trades and keeps her station
exactly as she did in milestone 5, and a ship with three models aboard is the same ship
with three of her people spoken for.

---

## Part 6a: People and the captain's station

### 1. What 6a proves

A model can command. The captain's station exists on the same contract as the officer's,
with everything the player could see and do; the ship's company are people with stations
the game fills by rule when no model holds them; the officer may keep a reckoning of his
own; the primer teaches the duties a model said it would want to have done before it took a
command.

### 2. The ship's company as people (`freesail/world/people.py`, `data/people/*.yaml` new, `tools/gen_ships.py`)

Milestone 5 named the few people the story needed (the master, the mate, the pilot, the
purser) as data and a line, each with a place and a state (M5 §22). 6a names the
**wardroom** of each of the four ships: the captain, the lieutenants (three on the frigate,
none on the rest), the master and his mates, the boatswain, the gunner, the carpenter, the
purser and the surgeon on the frigate; the master (who is the captain) and the mate on the
schooner, the cutter and the brig in trade; the commander, a lieutenant and the master on
the brig-sloop. Each is a person: a name drawn from the period's lists under the seed, a
rank, a station, a place aboard, a state (on deck, below, asleep, at a task, sick), a
skill as M3 has it, and the character outline the proposal's §3.5 asks for (a few traits,
a line of history, a station brief), written as data in `data/people/<ship>.yaml` and
drawn by the generator into the ship file's complement. The crew of M3 stay counts and
ratings.

Stations are the people's. The harness's stations (M4 §11; M5 §29) bind to a person at
seating: the officer of the watch is the first lieutenant on the frigate and the mate on
the rest, as now, and the binding is data (`station: first lieutenant`) and not a name
in code. A station nobody holds is held by its person under the rules (§4). `the people`
lists them with their places; `send for`, `pass the word for`, `go below`, `come on
deck` move them as M5's orders do; the officer's `where the officer is` of 37g reads the
same state.

**As built (package 40, 2026-10-09).** The wardroom files `data/people/frigate-36.yaml`,
`topsail-schooner.yaml`, `cutter.yaml` and `brig.yaml` hold, for each ship, the posts the
generator draws into the ship file's complement (`tools/gen_ships.py` reads them; the
four ship files regenerate identical) and the wardroom's entries: role, post or drawn
rating, messenger, rank, station, place at the start, traits, a line of history, a
brief and a note. `people.Wardroom` and `Outline` read them; each person of the muster is
given the file's outline by his role, in the file's order where a role is held twice
(`Person.outline`, `rank`, `station`, `outline_words`); the names are drawn under the seed
as before. **Stations are bound by data**: `People.holder(station)` is the person whose
entry says `station: captain` or `station: officer of the watch`, and the harness's
`agent.station_holder` reads it; a ship without a file keeps package 37's rule. A scenario
may name any person of the muster (`people: - {role: master, name: Mr Travers}`). `the
people` says who is in command: the person at the captain's station with the deck, or,
when nobody holds it and the rules-based captain sails her by an intent, the person the
station is bound to. The person's dict that rides the log's lines (`person.came`) is not
changed, so that no recorded passage's digest moves for the file: the rank and the
station are read from the person and from `People.wardroom_lines`. `tests/test_wardroom.py`.

### 3. The captain's station (`freesail/agents/agent.py`, `tools.py`, `harness.py`; `docs/agents/ConsentBrief.md` revised once, with 6b)

The captain's station is the third station and the first with the player's whole
surface: every reading, every order at every level, the standing orders as his own book,
the port's business, the people, the papers, the deck to give and take. Its brief says
the voyage (the scenario's words: the cargo, the station, the letter), the ship, the
people aboard, the captain's own standing orders as he inherits them, and the same
contract as the officer's: the opt-out token, the three ways of leaving, the journal,
the budget of a turn, the detector (the conflict rule over his own orders, as 37's), the
stand-by that must name an event or a bell while his book holds the deck. A model
captain commands as the player does: by direct orders, and by writing standing orders,
which are his book; when his door is silent the book holds the deck (§4), and the log
says so as it says it for the officer.

**The owner's place, and the player's seat** (the owner's ruling 1, 2026-10-09). The
player is always **the owner at the door**: whatever station he holds or none, he holds
what no station holds, the consent question and the drill, the stop, `you may` and `stand
down` for any station, the save and the clock, and the responsibility when things have
gone wrong and no remedy can be had. Beside that, **the player and a model are at parity
for the roles on ships**: the player may take any station on any ship, as a model may,
through his own door (the console or the browser seats him at a named station with that
station's authority and the primer as his brief), including a lesser named role under a
model captain, a passenger on another ship (a station with presence and no orders), or
none. A model may hold a ship whose officer is the player, or whose captain is another
model. The owner's words reach a station as the owner's and never as another station's;
the player's words at a station reach the others as that station's. The captain's
station, whoever holds it, gives `you may` to the officer as the player does now, and the
owner's word stands over all.

**As built (package 40, 2026-10-09).** `agent.CAPTAIN`, `CAPTAIN_DOMAIN` (every level,
every object: `EVERY_OBJECT`, nothing kept back, `Domain.is_captains`), `Authority.CAPTAIN`,
`CAPTAIN_BRIEF` and the `captain()` station factory, the person from the wardroom file's
binding; `DOMAINS` saves and loads a station's domain by name. The brief head's situation
item opens with the voyage (`agent.voyage_words`: the scenario's name, the intent or the
book, the ship and her nation, the people with their outlines) and the authority item
carries the book he inherits. **The deck is his by right of the station**: `Harness.start`
gives it with a notable line; `tools.judge` lets the stations' sentences through for the
captain's domain, so `you have the deck`, `you may ...`, `tell` and `ask` go to the officer
from this station by the player's own words, logged `By the captain: you have the deck.`;
a plain order is logged as a captain's (`By the captain: shaping a course for ...`) and
not journaled, the station's replies being its transcript. **His door silent or paused**,
`Harness._lose_deck` lends the deck to his book (urgent, `the rules-based captain's
judgements stand in` where the scenario gives an intent; `the standing orders hold the
deck` otherwise) and `Harness._sync_captain` tells the rules-based captain he stands in;
`tools.call` gives the deck back on his next `submit_order` (`Harness.deck_back`, notable);
`hand_over` lends it with his note and he stays; `resume the captain` and `stand down the
captain` are the owner's (`Harness._release` tells the rules the station is empty). The
fake captain (`fake.captain_of_the_ship`) takes the command, gives the orders it is
handed one a sample, answers questions, and stands by or falls silent. `--station
captain` at the MCP bridge (the prompt `take_command`), the local runner and the REPL;
`remote.STATIONS` has the factory. `tests/test_captain.py`. No model is seated at this
station before the consent brief's revision, drafted as
`docs/playtests/drafts/consent-brief-m6-draft.md`, is approved and the re-asks run (§15).

**The player's seat, as built** (`freesail/agents/seat.py`; `--seat officer` at the
console and the server). `PlayerSeat` is not a harness and not in `world.agents`: it lives
on the World as `player_seat` and on the ship as `extra["player_seat"]`, with the officer's
`Station`, an `AgentState` and the station's journal, and borrows the harness's deck and
grant methods whole (`give_deck`, `take_deck`, `allow`, `disallow`, `allow_general`,
`disallow_general`), so that the player is given the deck and allowed things by the same
rules and lines. The three places that look a station up fall back to it: the orders'
station sentences (`orders.stations._held`), the authority filter (`tools._holder`) and
the reading `the officer of the watch`. A line typed at the prompt while the seat is held
goes through `PlayerSeat.route`: the stations' sentences, a world order and `answer ...`
are the owner's; everything else is the seat's, judged by `tools.judge` with the officer's
domain, refused without the deck or outside it as a driver's line (an input, so a replay
says it again), and given under the seat's actor `the officer of the watch (the player)`,
which the World journals (`crew.whose_order` reads the station before the bracket). The
seating is a driver's line (`seat.taken`) that a replay seats the player again at
(`core.replay._give`); a checkpoint carries the seat. `tell` keeps the words with what he
was told, `ask` stands at the prompt until `answer <words>`. One seat at a time, the
officer's only (`SEAT_STATIONS`); a door asking for a station the player holds is refused
as it is for a station a model holds. **Since package 41** the seat takes the lesser
stations too (`--seat master`, `--seat lookout`, `--seat passenger`; `seat.seat_station`
reads the name through the ship's binding, so a station bound to a named person is the
seat's by that name), each with its station's authority and no deck (`PlayerSeat` asks the
domain whether it has a deck before it asks for one), and the conversation's sentences
(`say`, `tell`, `ask`) typed at the prompt are the seat's station's, under its name and
place; the owner's sentences stay the owner's.

**What the captain's station adds to the consent brief**: a station not described (the
captain's), with more authority than is described; by the owner's ruling of 7 October
(decision 37) that puts the question again, once, batched with 6b's changes (§15).

### 4. The rules-based captain (`freesail/world/captains.py` new; `data/captains/*.yaml` new; `freesail/standing/`; `freesail/world/ships.py`)

What the game does when nobody is seated, made explicit and shared between the player's
ship and every other. The owner's principles of 2026-10-09 (decision 40): a rules-based
captain is functional without being pre-planned, never a fixed route that relies on a
weather; the world's ships go about the business of commerce, war and the sea on any day,
between any ports, reacting to the weather, to what they see and to their goal, by sound
game AI; the baseline is stable and detailed enough that nothing goes wacky while the
world is dynamic, and a director and model captains plug into it to enhance, from no
seat at all to every ship seated with a director over the whole. So a rules-based captain
is **intent, plan and behaviour**, in three layers, and a goal, a book and a few
judgements are how the layers are written:

- **Intent** is the goal and its parameters: trade this cargo from A to B, keep this
  station between these points, fish this ground from this port, escort this convoy, carry
  this letter, run home. A scenario's or the world's (§19); the director's to change.
- **The plan** is a sequence of legs derived from the intent at sea, never written in
  advance: a passage planner over the chart's own data, the period's common tracks, the
  headlands to clear with an offing, each port's pilot station, the dangers on a shaped
  course. Each leg is shaped with the player's own `shape a course for`; a course the wind
  will not allow is beaten by a rule (stand on the tack that makes the most good, go about
  when the other tack makes better or when the offing closes); the plan is worked again on
  an event.
- **Behaviour** is a state machine whose states are books in the dialect, loaded on
  entering the state: on passage, beating, hove to for weather, running for shelter, at
  anchor, in port, investigating a stranger, chasing, evading, keeping station, in
  distress, and engaging (present from the start, empty until M7). A transition is an event
  the ship perceives.
- **Perception** on the player's terms: a captain sees through the lookout's rules, the
  horizon and the visibility, and reads the glass and the sky as readings; at far detail
  that is pairwise distance and visibility at the roll-up's cadence. No captain knows where
  another ship is until his lookout could.
- **Doctrine as data**, role by role (`data/captains/<role>.yaml`): the stimulus (a
  stranger made out of a hostile nation, the wind over a force, the visibility under a
  mile, the land closing within two leagues, a signal) against the role (a King's ship on
  station, a merchant, a fisherman, a packet, a convoy's commodore) giving the transition
  and its thresholds. A King's ship on station closes and makes out a stranger, chases an
  enemy, returns to station; a merchant hauls off from a hostile stranger, heaves to in a
  gale with sea room, claws off a lee shore without it, runs for the nearest road in thick
  weather; a fisherman works his ground by day and comes home at evening or when the glass
  falls. The owner tunes it with a text editor, as the books.
- **The rule of the road as 1805 had it**: no regulations yet, but the custom that the ship
  close-hauled on the starboard tack stands on, the larboard-tack ship gives way, and a
  ship running keeps clear of one by the wind; a reflex at a few cables at near detail,
  said in the log, and a cheap check of crossings between plans at far detail.
- **One brain, two bodies.** The same state machine runs at far detail, cheaply: the
  states resolve into the plan (hove to is no way; beating is the made-good speed along the
  leg; investigating is a plan toward the stranger), and the crewed promotion (§19)
  changes the body only, so that behaviour does not change when a ship is promoted. This
  is the design point held hardest: it is what makes a dozen ships affordable and the one
  in sight honest.

Written as a goal, a book and a few judgements:

- **The goal** is the scenario's or the vessel's (M5 §25: trade this route, patrol this
  station, carry this letter, run home), with its waypoints and its ports.
- **The book** is a standing-orders file in the dialect of M4, as the scenario books of
  5c already are: the passage's courses, the watch routine, the trim, the tide's windows,
  the pilot taken, the anchor let go. The merchant passage and the naval cruise are
  already sailed by their books with no captain seated; 6a names the thing and gives it a
  home.
- **The judgements** are the few decisions a book cannot make by its own conditions and a
  captain must: shortening sail for the weather (the starter book's heavy-weather routine,
  which is already a judgement written as rules), the lee shore (stand off when the land
  closes and the wind is onshore), the chase and the chase given up (the cruise's rules),
  the port refused when the nations table says hostile, the pilot taken or declined, the
  anchor on a foul berth. Each is a rule with its figures in `captains.py` and its source
  in the tuning notes, never a special case in the evolutions.

The rules-based captain holds the player's ship when the player and every model are
absent (the game as it runs the recorded passages today), holds a near ship under the
crewed promotion (6c), and is the stand-in a model captain's book falls back on when the
door is silent: the deck passes to the book, as it does for the officer, and the judgements
stand in for the captain's. He is the floor and the parity baseline: the regatta (6c)
sails him first on every course.

**As built (package 40, 2026-10-09; `freesail/world/captains.py`, `data/captains/*.yaml`).**
`Intent` is read from the scenario's words (`intent:` beside `standing_orders:`;
`read_intent` against the chart's places and the ports' goods: `trade <goods> from A to
B`, `keep the station between A and B`, `carry a letter to A`, `run home to A`, `make a
passage to A`), or given by the world order `captain: <intent>` (the scenario's and the
director's; refused at the prompt as every world order is). `Doctrine` is the role's file
(`merchant`, `kings-ship`, `packet`, `commodore`; `role_for` by the ship's nation and
rig): thresholds with their sources, a book for each of the twelve states in the dialect
with placeholders the captain fills from his plan (`{mark}`, `{radius}`, `{port}`,
`{anchorage}`, `{anchorage_fathoms}`, `{cast_in}`, `{course_in}`, `{light_sail}` and the
thresholds), and the transitions as rows (`from`, `on`, `to`, `unless`). `Planner` works
the legs over the chart's own data: each port's `tracks` (`to_sea`, `from_sea`, `in`, in
`data/ports/*.yaml`) and the common tracks of a region (`tracks:` in
`data/charts/features/<region>.yaml`, which the features loader ignores and `load_tracks`
reads), joined by a shortest path over the marks whose lines the shore clears
(`chart.line_shore`, `line_passes`), a headland rounded with its offing (`OFFING_NM`), the
port's road, anchorage and pilot water as the port's data. `Captain` is the state machine:
`tick` judges every `JUDGE_EVERY_S` after `JUDGE_FIRST_S`, perceives through the readings
registry only (`Perception.read`: the mean wind, the heading and speed, the visibility,
the daylight, the land and the nearest land, the anchor, the manoeuvre, the strangers, the
port, the pilot, the boat, the manifest, the purse, the prices, the tide by the almanac,
the glass's tendency, the dangers), enters a state by loading its book under the state's
name (`Runtime.load_book`, `Rule.book`; the player's own rules are kept and listed beside
it) and leaves it by unloading, fires the transitions the doctrine gives on the stimuli
it perceives, and makes the few judgements in code: buying the cargo when the boat is
alongside and the purse allows (`tons = min(room, purse * 0.95 / price)`), sailing on the
tide that serves (`_tide_serves`, by the almanac), the boat sent for the prices once
brought up, selling at the port of the intent, the anchor on a foul berth
(`ANCHORAGE_FATHOMS`, the anchorage's book rule), the lee shore (`DANGER_BERTH_NM`), the
stranger investigated, chased, evaded or lost by the role, and **the rule of the road as
1805 had it** (`_rule_of_the_road`: the starboard-tack ship close-hauled stands on, the
larboard-tack ship gives way, a ship running keeps clear of one by the wind; at
`ROAD_CABLES`, never for a pilot boat or a sail spoken). Every doing is an order through
`World.submit` under the actor `captain's rule '<state>'` with a said line (`By the
captain, <state>: <gerund> (<why>)`), not journaled, replayed by the rules, and a
checkpoint holds him. `captains.resolve_state` is the far-detail interface: a far ship's
`Vessel.state` resolves into her plan for two states (`on passage`: her legs; `hove to for
weather`: no way, the plan saved in `saved_plan`), and refuses the rest until the crewed
promotion (43). **The floor**: `data/scenarios/merchant-intent.yaml`, the schooner with
`intent: trade tin from Falmouth to Brest` and no book, buys forty-seven tons on the boat's
return, sails on the ebb by the eastern channel, beats off the Lizard and lays the course
again, casts for the soundings south-west of Ushant, takes the pilot of Brest in the
Iroise, anchors in the Bay in twelve fathoms and a half, sends for the prices and sells
at £270, by rules alone and with no model seated (pinned in `tests/test_known_truths.py`).
**Nothing in `captains.py` reads the world's truth**: a test greps the module for every
road to it, and two ships of one seed whose true places differ and whose accounts are one
are perceived alike (`tests/test_captains.py`). The merchant passage and the naval cruise
keep their books and their digests: a scenario with a book and no intent has its captain
named and standing aside (truth 77).

**The trials, as built (package 40c, 2026-10-09, the lead; `data/scenarios/trials/`,
`tests/test_captain_trials.py`).** Five scenarios sailed by the captain alone under a
weather script and the scenario's world orders, pinned by the states he enters: the
King's ship on her station with a stranger (investigating, chasing, within hail, the
station again), in a gale with sea room (hove to, filled away for the land under her lee,
beating, by turns) and with Ushant five miles under her lee when it comes on; the merchant
with a privateer within two miles (evading, the passage resumed, the voyage done in port)
and in thick weather (running for shelter, at anchor in the outer road until it clears).
What they changed in the captain: the station off a place is the point the radius from it
with the most sea room, to the westward among equals (`station_off`), never the place;
`aground` is `in distress` from every state at sea; `under way` is false while an anchor is
being brought to (the work in hand read); the nearest shore by the account on the chart
stands in for the lookout's in thick weather and by night (a lee shore, the land's
nearness); a King's ship is known by her wardroom file's binding of the captain's station,
read by the ship's source and not by mustering her people; a passage, a letter or a run
home is done at its destination; a sailing state entered while she lies to fills her away
first, and the gale rows heave her to only with sea room (`no sea room`, `sea_room_nm`)
and leave it for a lee shore within `lee_shore_nm`; the at-anchor book goes in only when
the visibility is better than a mile; a port's spot is filled by its chart name. **The
player's hand** (decision 41; `Captain.player_hand`, `carry_on`; the world order `captain:
carry on`): an order of the ship's at the prompt once the captain is in command strikes
his book and he stands aside, said once (`captain.aside`), until the world order gives
her back and his plan is worked afresh; a reading, a station's sentence, the scenario's
opening orders and the player's seat under him are not a hand; `the captain` says he
stands aside. What the trials found in the ship and not the captain is in the tuning
notes (the ship aback in a gale for hours, driven to leeward; `shorten sail` and the
headsails), for a package of its own.


**As built (package 45, Part B, 2026-10-11; the owner's notes of gate m6a's first runs).**
*The helm full and by* (`physics/hull.py`): the helmsman's mark is the highest sail only
under the period's trim by level, where it lifts before the rest (`helm_mark_staggered`,
`STAGGER_LEAST`); with every yard braced to its limit the courses lift first and he keeps
her by the old rule, the mean luff and its margin (four knots and more, never aback,
`tests/test_gale.py`); and full and by is forward of the beam whatever the yards stand at
(`FULL_AND_BY_MOST`, seven points apparent), the mean luff of yards braced for a quartering
wind having kept her "full and by" at a hundred and thirty degrees onto the Dodman; the
watch braces sharp up for a helm kept full and by with the yards for another wind
(`scripts._brace_up_for_the_helm`, `helm.brace_up`), once an episode, and hauls whole lateens'
sheets in for him to her close-hauled point by her own canvas
(`scripts._haul_lateens_in_for_the_helm`, `helm.haul_in`, said once for each time she is put
full and by; package 90, X-9). *The pilot*
(`world/ports.py`): aboard within his port's ground and in sight of his marks he fixes her,
the account brought to the truth with a cable's doubt every five minutes and said once
(`port.pilot_fix`); his warnings name the hand to leave the danger on; `let the pilot
take her in` / `out` gives him the conn (`give_conn`, `port.conn`), and he conns her
along his port's track from where she is under the rules actor (`PILOT_ACTOR`), each
course a helm order of his in the log, a danger on his line kept off two points on the
hand his warning names (`_conn_keep_off`; a first version ran her onto the Black Rock while
he warned of it), the berth said at the last mark; `I have the conn` or any helm order of
the officer's takes her back, said. The captain's doctrine gives him the conn in pilot
water and keeps its course lines quiet while he has it (`Captain._conn_for`, the hourly "the
leg" left out); the merchant passage's book keeps its own Goulet points, and a standing order's course
does not take her back from him (he gives his own again). Not built: the Goulet by his conn,
the port's `in` marks being the book's points pricked for an account that lags her, which
conned on the truth put her ashore under Petit Minou (the tuning notes); Brest's track for
the pilot is the lead's. *The merchant's entry* (`captains.py`): the inner track judged leg by leg
from the leg in hand, a leg nearer the wind than `ENTRY_POINTS` (six) not beaten, and she
anchors at the last road or anchorage she can reach (`_entry_stop_for`); at anchor within
the port's reach (`Port.reach_nm`, two miles by default; Falmouth's outer road and Carrick
Road within) she is in port and trades from the road by the boat. *Tack or wear*
(`orders/navigation.py` `put her about`, `put_about_choice`): she wears with no head sail
set, the topsails close-reefed, the wind over `wear_wind_kn` (thirty) or stays missed
within the hour, tacks regardless with the land to leeward within `tack_regardless_nm`
(two), and the log says why (`ship.put_about`); the beating and station books put her
about by it. *Sail after the gale* (`Captain._weather_work`): the wind under `sail_again_kn`
for `sail_again_minutes` and he makes sail again whatever his state (the topgallant masts
swayed up, the reefs out, plain sail), a head sail blown out bent anew from the sail
room (`bend a new jib`). *The glass* (`_read_trend`): worsening when the glass falls fast or
the wind has risen a force within the hour, mending when it rises or the wind has eased
as much; worsening brings the gale row and the book's shorten-sail line a force sooner
and holds the gale-over line down with them, mending brings the gale-over line four knots
sooner and halves the half hour; the gale-over row waits `gale_over_minutes` (ten) under
its line, not a lull. *The land to leeward* (`_lee_land_nm`): the lee sector six points
either side of dead to leeward, read along the chart's coast from the account by rays a
point apart, in place of the nearest coast point's bearing (which flipped between two
shores off Ushant and had her heave to and fill away by turns fifty times in a
forenoon). *The storm canvas* (`ship/parts.py`, `tools/gen_ships.py`): rated for seventy
knots apparent (`STORM_CANVAS_APPARENT_KN`), the cause of the owner's blown-out storm
staysails being a rating by the plain canvas's square metre. The thresholds are in the
doctrines with their sources; the trials' figures and the pins moved are in the tuning
notes (package 45). Not built: the station's circle through the land is still met by
"the offing" line and not by a mark round it; after the gale the frigate under plain
sail by the wind is aback by turns for an hour (the tuning notes, and M5 §33).

**As built (package 45c, 2026-10-16; package 45's tail).** *Sail after the gale, by steps*
(`Captain._weather_work`, the thresholds `topsails_again_minutes` and
`courses_again_minutes` in every doctrine): the topsails set when the wind has been under
his shorten-sail line ten minutes; under `sail_again_kn` (twenty-five) for
`sail_again_minutes` (half an hour, a quarter with the glass rising) the topgallant masts
swayed up only with the land not under her lee within `lee_shore_nm` (else when it is no
longer, said so), the reefs shaken out, a blown head sail bent anew and the jib set; the
courses last, `set plain sail` a quarter of an hour after the reefs are out (`Perception.
topsails_all_set`, `courses_set`); the book lines that made all sail at once are gone, and
the hove-to book's "under way again" sets plain sail only under the sail-again line. A
King's ship keeping station is put about for `land ahead` and `land close ahead` (the lee
shore trial ran on at dusk under plain sail at seven knots past both cries). *The chase*
(`orders.navigation._chase_course`; the rule in `data/captains/kings-ship.yaml`): `give
chase` takes a stranger in sight first and keeps the chase in hand only while she is one (the
admiral's cutter, her colours made out and her letter read, was chased two hours more with
the Palinure in sight); the lead is
reckoned from the chase's drift across the line of sight and the chaser's own way across
it from her run between the two bearings (`Lookout.own_run`, pegged each look), capped at
seventy degrees (`CHASE_LEAD_MAX_DEG`; forty-five left a brig crossing at her own speed
ahead of her); a bearing drawn more than `CHASE_CROSSED_DEG` (forty-five) since the last is
a chase that has crossed, and the course is laid for her bearing again. *The pilot's conn*
(`world/ports.py`): Brest's `tracks: in` pricked again for the true channel from the
chart's soundings, north of the Mingan and the Fillettes in eight fathoms and more
(`data/ports/brest.yaml`, the merchant passage's book keeping its own points); his conn is
promised only along his track from his station inward (`inward_track`, `_joined_track`):
at the station or inside a leg from there, else by a clear line to the first mark of the
track ahead of her (the station or one beyond it), else by a joining leg round the land laid with
the captain's planner in the pilot's own offing and berth (`Planner.clear` and
`_round_headland` with `offing_nm`, `berth_nm`, `end_skip_m`; `PILOT_JOIN_OFFING_NM`,
`PILOT_JOIN_BERTH_NM`), and where none is clear within the planner's rounds he says "bring
her to the station first, ... and I will take her in"; leg by leg he cons for a point on
the leg two cables ahead of her (`_along_the_leg`), takes up the next leg when she is
beyond his mark (`_beyond_the_leg`), keeps her off only a danger his line runs over and no
farther than his mark, allows for the stream across his line (`_for_the_stream`), cons no
nearer the wind than she lies (`_as_she_will_lie`, "as near as she will
lie"), and has the yards trimmed at his word for a turn of two points and more
(`PILOT_TRIM_POINTS`). *His warning's hand*: the deeper side of a shoal ahead is the
channel's, read a mile either side by half a fathom's margin
(`chart._deeper_side`), and the hands are named from the ship's head
(`ports._warn`); at the owner's place off the Isle of Aix it reads to starboard, where the
old two-cable rule read to larboard. The figures, the Goulet's proof from the owner's
wardroom save and the cruise's finding are in the tuning notes (package 45c).

**As built (package 43, 2026-10-16): one brain, two bodies.** The judgement is one class
shared by the two bodies (`captains.Judgement`: the weather's trend, the chase's log and
every stimulus of the doctrine's table on a `Perception`, whoever built it), `Captain` the
near body (the player's ship, and a promoted vessel in her own World, whose doings are
orders) and `brains.FarCaptain` the far body (whose doings are a plan). The far captain's
perception is built from the vessel's own truth (`brains.perceive_vessel`), which is why he
lives in `freesail/world/brains.py` and not here: `captains.py` keeps its proof of reading
no truth. Two stimuli and a row are new: `overmatched` (an enemy of a bigger class within
the hostile distance, by `SIZE_RANK` from the lookout's words or the vessel's description;
the player's own class by her file) and `stranger near` (a stranger within `investigate_nm`),
the cruiser's doctrine's (`data/captains/cruiser.yaml`, the fifth role: a brig-sloop or a
cutter of the Navy on passage); and `chase stale` (a chase that has not gained a mile in
`chase_stale_hours`, three, given up), the King's ship's and the cruiser's. The strangers'
items of the perception carry each sail's class. `resolve_state` moved to `brains.py` with
every state resolved for a vessel with a brain, and keeps its two-state form for one
without; `captains.resolve_state` still answers through a lazy hook. The crewed promotion
(§19) changes the body only: the brain's state is folded into the near captain
(`FarCaptain.fold_in`: `_enter` loads the state's book) and back (`fold_back`).

**As built (package 58b, 2026-10-23): the captain's sea sense, third pass.** *A leg laid
again as the stream changes* (`Captain._stream_changed`; `RELAY_OFF_LINE_NM`,
`RELAY_GLASS_H`, `RELAY_LEAST_S`, `RELAY_TURN_LEAST_S`): a course shaped allows the stream
the master allows at that hour and no other, so on passage and running for shelter the
captain lays the leg again when the master's tide turns or she passes by his account into
other waters (his `reckoning.tide` line, answered ten minutes after a laying at the
soonest and kept till then), and when the stream the master allows now, against the one
the course allowed, would carry her more than a cable off the line in the next glass
(a glass between such layings); the perception carries the master's tide
(`Perception.tide_allowed`, from `the reckoning`), and a course shaped before she had way
is shaped again when she has it. *Casts on a long leg* (`Captain._casts`; the doctrines'
`cast_glass_fathoms`, `cast_hour_fathoms`, `cast_inshore_nm`, `cast_bring_to_hours`;
`Perception.chart_fathoms`, the depth of water by the chart at the account): the hand
lead every glass where the chart has under twenty fathoms, the deep-sea lead every hour
inside the hundred-fathom line with the land in sight or within five leagues by account,
cast as she goes under four knots and brought to for it over them once a watch at most,
never beating, in a blow or with the land under her lee within her sea room, filled away
when it is had; not in pilot water nor with the pilot aboard; the first cast a glass or an
hour into the leg, not at its laying. *The wind across the stern*
(`orders.navigation.watch_the_stern`, each tick from the evolutions' runner;
`STERN_CROSSED_DEG`; the owner's ruling of 2026-10-23, nothing ordered by the helm): the
sails answer as 43b and 37m built them, unchanged, and when the wind has come a point past
dead astern onto the other quarter with a dipping lug left against its mast or a square
yard braced for the old tack, one notable line says so (`sail.across_the_stern`: "the
foresail and the mainsail are against their masts; dip them when you will"; "the yards
are braced for the starboard tack, by the lee; brace them round when you will"), once a
crossing, nothing done, a manoeuvre's own crossing its own; the rules captain's next
orders are the sail work (`Captain._across_the_stern`: each lug dipped, `trim sails` for
the yards, `trim the sheets` for a boom that came over by itself). *The course given when
she gathers way* (`orders.navigation.gathering_way`, `GATHERED_WAY_KN`; a `pending` course
held `for way`): after the anchor is aweigh a course given her (a helm order, a course
shaped, a chase's, a standing order's) is held while she casts and until she has a knot
of headway with her sails drawing, said at the aweigh and steered then (`helm.course_given`,
"She has gathered way, ... knots, her sails drawing"); the starter book's words say so.
*The gale book's mending* (57's debt): a head sail straining at its bolt-ropes in a wind
over the shorten-sail line is taken in by the captain before it blows out
(`_head_sails_straining`); filling away from lying to with the wind still over that line
the topsails are set as they stand close-reefed, to go through the water, "to claw off the
land under her lee" where it is (`_sail_to_fill_away`); a lugger, having no topsail to lie
a-try under, lies to under her own storm canvas, the storm lug (the taille-vent) in the
main lug's place and the storm jib in the jib's, hove to when it is set. The two gale
trials' pins wait for the lead's playtest of the book (the tuning notes, "Package 58b").
*The pilot's conn in a stream* (`world/ports.py`, package 68's debt): he judges each leg
of his track ahead before he stands into it (`_leg_made`, `_foul_leg`), with the stream
his water will have on it when she comes to it and the wind over that water, at a way of
`PILOT_JUDGE_WAY_KN`: a leg she lies, or sags off by less than a point, serves; one that
sags more serves only if her sagging track has water under her and passes no danger, the
next leg judged from where it leaves her. When one will not serve he brings her up where
she is in no more than `PILOT_WAIT_MOST_FATHOMS` (`port.pilot_waits`, the hour he looks for
the stream to serve, or the wind), looks again every `PILOT_WAIT_LOOK_S` once she rides,
weighs when the legs will serve by the time she is under way, takes up his track again
from where she lies, and judges it for that hour until it has come, and for three quarters
of an hour from the weigh (`PILOT_COMMITTED_S`) does not bring her up again; in deeper
water he says he cannot bring her up and cons her on as before. He gives no course over a
tack or a wear in hand. His own turn of two points and more onto a course within eight
points of the wind and a point and more nearer it has the yards trimmed for it first and
the helm put over a minute later (`PILOT_TRIM_FIRST_S`); a correction of the course he
is on is trimmed after, as before. A course of his that the helm holds till she has way
for it is not given again over itself, and a weigh of his that is refused (her boat away)
is asked again each half hour (`PILOT_WAIT_REFUSED_S`). While the pilot has the conn, by
the captain's word or the officer's, the captain's book is written without "the leg". The
two Goulet cases from the owner's wardroom save are no longer expected failures. Truths
7b-127 to 7b-129.

### 5. The officer's own reckoning (`freesail/world/reckoning.py`; `freesail/agents/tools.py`)

G19's small step, true to the period: an officer may keep a reckoning of his own from the
same log board, tide table and sights, as lieutenants and the young gentlemen did. The
tool `work my reckoning` gives him the master's slate (the courses and distances since the
last fix, the set allowed, the sights) and takes his own position back; it is shown beside
the master's at noon in the log and moves nothing; the captain may adopt it with `set the
reckoning to ...`, which he already has. A master's station a model could hold, whose
working would be the ship's reckoning, is 6b's wardroom (§11) and takes the same slate.

**As built (package 40b, 2026-10-09).** Two orders of the order language (the vocabulary's
`work my reckoning` and `my reckoning is`, object `navigation`; `orders.navigation`), so
that the player at the officer's seat, a model at the station and the captain at either
place have them by the same words, and a reading:

- `work my reckoning` (`work up my reckoning`, `show me the slate`, ...) answers with
  `Navigation.slate()`: the master's slate since his last fix, as words and as data. Its
  kind, `query.slate`, is in `core.world.UNLOGGED_KINDS`: `World.submit` hands the answer
  back as an Event it does not record, so it is the asker's reply and never a line the
  whole log keeps (a model reads it in `submit_order`'s result; the console prints it and
  the server sends it to the pages as a line, kept nowhere). It draws nothing and changes
  nothing: a ship whose officer asks for it every hour keeps the log, to the digest, of
  one whose officer does not.
- `my reckoning is <position>` (the form `set the reckoning to` takes; refused in its
  words for a position that is not one) keeps the station's own figure in
  `Navigation.own`, by the station's name (`officer of the watch`, from the officer's
  station or the player's seat; `captain`, from the prompt or the captain's station),
  with the person bound to the station (the wardroom file's) and the miles the boards had
  run when it was given. It moves nothing. It is run on by the log-board: the miles east
  and north every board has made by account since the departure (`Reckoning.run_east_nm`,
  `run_north_nm`, which no observation moves) and the board in hand, so that what the
  sights did to the master's account is the master's and not in it. It is kept with who
  gave it (`holder`: a model's harness and its seating, the player's seat and the tick
  he was seated, or the player at the prompt), is replaced by a new `my reckoning is`, and
  is forgotten only when that holder leaves the station: the model stood down or
  withdrawn (or the station taken again in a later seating), the player's seat left
  (`Navigation._owns`; the lead's ruling on the package's report).
- At noon, the noon's line is followed by one notable line (`reckoning.own_noon`) for each
  own reckoning held: the station's and the person's, when it was worked, the position run
  on to noon, its distance and point from the master's account **before the sight**, and
  whether it lies within what he would trust that account (twice his doubt, as the ellipse
  lies), and where the observed latitude lies from it. It is then carried on from that
  noon figure (its base set to the position the line gave), as each day's work began
  from the last, and said again at the next noon; it does not lapse (the lead's ruling;
  the package had first emptied `own` at noon). A noon by order
  (`observe the sun`) has its own line written after the order's, so the officers' lines
  follow at the next tick. With none held there is no such line and nothing else moves:
  the recorded passages have none (package 40b ran the gates' slow truths to prove it).
- `the officer's reckoning` (`readings.officers_reckoning`) reads the officer of the
  watch's own as it stands, run on, with its distance from the master's account now;
  "none held" otherwise. The captain adopts it with `set the reckoning to`.
- **Who may give them.** Both are in `OFFICER_DOMAIN`'s verbs, so the officer gives them
  without a word of the captain's, and they want no deck (`tools.own_reckoning_order`:
  `tools.call` and `PlayerSeat.submit` let them through without it, and from the captain's
  station they do not take back a deck lent to his book): the lieutenants and the young
  gentlemen kept their reckonings whatever their watch. A standing order may give neither:
  the dialect refuses them at entry (`standing.grammar._parse_actions`), and an order under
  a firing's or the rules-based captain's actor is refused in words
  (`navigation.own_station`).

**The slate, as data** (for 6b's master's station, which takes the same):
`Navigation.slate()` returns `(words, data)`, and `data` is

- `from`: where the slate begins: `tick`, `lat_deg`, `lon_deg`, `what` (the departure; the
  reckoning set by the captain's order; the fix by cross bearings, with its marks and what
  it did to the account; an observation that laid the account down, "..., which laid the
  account down"; or, for a checkpoint from before 40b, "the account as it stood"),
  `ellipse` and `doubt` (the master's sentence) as they stood there;
- `entries`, in order, each a **board** or a **sight**. A board (laid down by
  `Navigation.bring_up`, one for every working of the account: the heave of the log, a
  new board at two points' alteration, a noon, an observation, an order of the
  reckoning's) is `{kind: "board", from, to (ticks), course_deg (true, as the master laid
  it down: his variation and his leeway allowed, the helmsman's wander as the traverse
  board pegged it), hours (under way), knots (her way by the log's read, allowed by eye
  for what she gained or lost), by_eye, run_nm, close_hauled, hove_to_h, tide (miles east
  and north he allowed), tide_by ("book", "captain" or "none"), drift (miles east and north
  hove to), made (what the board made by account, miles east and north)}`; past
  `SLATE_BOARDS_KEPT` (48) boards the oldest two are summed into one with `carried: true`.
  A sight is `{kind: "sight", tick, what (the noon latitude, a cast of the lead, a
  bearing of a mark with the lookout's distance, a transit, a longitude by chronometer, a
  lunar), how ("weighed" or "kept", the master's verdict), moved (miles east and north the
  account moved)}`;
- `in_hand`: the board since the last was laid down, as the mate would chalk it now (no
  draw), or None;
- `tide`: the tide he allows now (`Navigation.tide_allowed`).

The slate begins again at the departure, at the reckoning set by hand, at every fix by
cross bearings whatever it did to the account, and at an observation that laid the
account down (`Reckoning.begin_slate`, `slate_sight`). Worked by its own figures (from `from`,
each board's run along its course with its tide and drift, each sight's move) it comes to
the master's account now, to the rounding (`tests/test_reckoning.py`); worked from its
words, as a model reads them, to within a tenth of a mile (truth 80). The words give each
course to the point and the degree, each distance to the tenth of a mile, her way to the
quarter knot, and the tide and drift as miles toward a point; they do not give the
account the slate works to, which is the working.

### 6. The lessons in the primer (`docs/primer/18-lessons.md` new; Opus)

The officer of game 9, asked whether a command would interest it, named what it would want
to have done first: "a few more landfalls on my own reckoning", "taken her in and out of a
road or two without your hand on the con". G19 proposes the lessons as worked passages,
each a duty an officer must be able to do alone: a landfall on one headland; a pilotage by
cross bearings; heaving to for a pilot; coming to in a tideway; a night standing off a lee
shore; and, from what neither the officer nor the owner knew the ship could do, the
allowance for a set, the amplitude, what `let go` veers by itself, what `veer to` and
`weigh` act on, when a bearing's distance is laid down. Each gives the period's rule with
its source, the orders in the game's language, what the log says when it goes right, and
the usual mistake. The officer's two conditions are written down as the path to a command,
and the captain's station brief points at the chapter. A writing package on Opus; the
primer is the same book for the player and the model (parity).

**As built (package 40b, 2026-10-09).** The chapter is `docs/primer/18-lessons.md` (17 is
the captain's since package 40), in the README's table, with a word in its "where to
start" that an officer reads 16 and 18 before a first watch. Six lessons: a landfall on one
headland (with the amplitude at sunrise and the bearing's distance laid down); the
officer's own reckoning (§5, the slate worked by the traverse table and judged at noon); a
pilotage by cross bearings, with the set found between two fixes and allowed; heaving to
for a pilot; coming to in a tideway (what `let go` veers by itself, what `veer to` and
`weigh` act on); a night standing off a lee shore. Each is sailed in a scenario of its own
(`data/scenarios/lesson-landfall.yaml`, `lesson-reckoning.yaml`, `lesson-falmouth.yaml`
for the three of pilot water, `lesson-lee-shore.yaml`), all the frigate on 14 June 1805
at seed 7, the weather pinned and no book, so that a reader can sail them at the console
and the orders are the officer's alone; the log is quoted from one run of each, made once
with `tools/lesson_run.py` (the orders and their minutes in the tuning notes), and the
usual mistake from one more run where it is the log's own (a course given hove to, the
tide left out of the working, a night trimmed for a reach on a lee shore). The rule of each
is cited from Falconer, the Regulations of 1806, Luce 1866 and Bowditch. A table names
where each of the things neither the officer nor the owner knew is shown. The officer's
two conditions close the chapter, in its words, as the path to a command. `OFFICER_BRIEF`
and `CAPTAIN_BRIEF` gain a sentence each pointing at primer 18 (the officer's says his own
reckoning is kept with the deck or off watch, the captain's names `the officer's
reckoning`); the consent files are not touched. `tests/test_primer.py` reads chapter 18's
blocks as every chapter's (and chapter 17's, which it had not read; chapter 13's stays out,
its `# rejected: heave short the kedge` refused by the cable script's own check when the
evolution starts, which the test's instant runner never makes), and checks that the lessons' scenarios load at seed 7 with no book and that the
officer's words stand.

### 7. Orders and readings for 6a

`the people` extended to the wardroom and their states; `the captain` as a reading (who
holds the station, the book's name, the deck); `you may` from the captain's station to
the officer with the same grammar as the player's; `work my reckoning` and `the
officer's reckoning`; `stand down the captain`; the station's name at each door
(`--station captain`). The captain's station brief head (M4 §11) says the voyage.

**As built (package 40).** `the people` (`readings.people`) says each person's rank by the
wardroom file and who is in command; `the captain` (`the captain`, `who commands`;
`readings.captain`) says who holds the station and through which door, whose the deck is
(his, lent to his book, or the rules' own), the book he sails by and the books loaded,
and the rules-based captain's name, role, intent and state; `stand down the captain` and
`resume the captain` are the owner's through the stations grammar; `you have the deck`,
`you may ...`, `tell` and `ask` from the captain's station are judged as the captain's own;
`show the standing orders` lists a state's book beside the player's, each rule marked with
its book; the world order `captain: <intent>` sets the intent (`orders.CHANNELS` and the
vocabulary's channels); `--station captain` at the bridge (`take_command`), the runner
and the REPL; `--seat officer` at the console and the server, and `answer <words>` at the
seat.

**As built (package 40b).** `work my reckoning` (the master's slate, in the reply and never
in the log), `my reckoning is <position>` (a station's own reckoning, said after the noon's
line) and the reading `the officer's reckoning`, all §5's; their forms are in the tables of
primer 10 and 16.

### 8. Truths for 6a (behavioural)

77. The merchant passage and the naval cruise sail under the rules-based captain named,
    with no model seated, to the same digests as before (the floor is the game as it was).
    *Built by 40*: `test_truth_77_*` in `tests/test_known_truths.py`, the captain named
    and standing aside on both, the digests as pinned by 37m; and the new scenario of the
    schooner trading on an intent alone (`merchant-intent.yaml`) pinned whole.
78. A fake captain through the harness commands the merchant passage from Falmouth to Brest
    by its book and six direct orders, and the log is the same book's log with his six
    orders in it under his mark. *Built by 40*: `test_truth_78_*` (the passage whole) and
    `tests/test_captain.py` (its first two hours).
79. A silent captain's door passes the deck to his book within the station's patience, the
    log says so, and the book brings her to the anchor. *Built by 40*: `test_truth_79_*`
    on the same run (the six orders given, then silence: the deck to the book at the
    patience, the pause at twice it, the book's anchors and the sale as with nobody
    seated), and on the intent scenario in `tests/test_captain.py` (the rules stand in).
80. An officer's reckoning worked from the slate agrees with the master's within the
    master's doubt when both are right, and the log shows both at noon. *Built by 40b*:
    `test_truth_80_*` in `tests/test_known_truths.py` (the fake officer, off watch, asks for
    the slate, works its words by the traverse and gives his own; at noon the line after
    the noon's has it within one of the master's doubts of his account before the sight
    (a twentieth of one at seed 7), and the same slate worked without its tide lies further off by about what the
    tide set her); `tests/test_officer.py` (the fake officer and the player's seat give
    both orders and are refused a position that is not one) and `tests/test_reckoning.py`
    (the slate works to the account, never logged, drawing nothing; a book gives neither).
81. No reading at the captain's station gives the truth by any road (37j's proof extended
    to the new tools). *Built by 40*: `test_truth_81_*` and
    `tests/test_captain.py::test_the_captain_and_the_people_readings_give_who_commands_and_no_truth`.

### 9. Gate 6a (outline)

The gate's point, in the owner's words (decision 41): the rules-based captain's behaviour
against the behaviour the spec describes, and the game as played: whether strange
behaviours are seen in play, and whether the player's own acts cause any against the
captains "in their natural habitat". The runs:

1. **The captain's trials** (the lead, package 40c, before the gate): pinned scenarios of
   the frigate on a station intent off Ushant and the schooner on her trade, each with a
   weather script and world orders at ticks (a stranger of a nation at war, a gale with the
   land under her lee, thick weather near the land), proving the states entered and the
   books loaded by name against the doctrine's table, the rule of the road at a few cables,
   and the log reading as a captain's; the gate's evidence, so that the owner's runs check
   the play and not the mechanism.
2. **The natural habitat** (the owner at the console as the director): the trials' scenarios
   watched whole with no order of the ship's given, world orders only, the log read against
   §4's description, every surprise written down.
3. **The player among the captains**: the owner at the officer's seat under the rules-based
   captain (`--seat officer` on an intent scenario), given the deck by the captain's book's
   own words and the ship worked under his books; and the owner at the prompt on an intent
   scenario giving a direct order, which makes the captain stand aside until `captain: carry
   on` (40c's rule): the owner's acts against the captain, and what they cause.
4. **The merchant passage with a fake captain by the console** (truths 78 and 79), and a
   model officer reading the lessons before its watch, with the difference, if any, in its
   journal.
5. **A model captain** (Opus 5.5 through Claude Desktop) on the cutter's free passage, the
   owner as the owner at the door: after package 42a's consent revision is in the repository
   and the re-asks are run (decision 41 brings the revision forward from 42).

The lead's first play is at the director's station, when it exists (his ruling 6), and no
gate waits on it.

---

## Part 6b: The wardroom

### 10. What 6b proves

Several models hold several stations on one ship at once, through several doors, with the
player or without him, under one clock whose pace is the owner's rule; they speak to one
another as officers do; a game with them in it is saved, replayed and reviewed; and a model
can be seated through an API door with no chat client in the loop.

### 11. Several stations through several doors (`freesail/agents/remote.py`, `mcp_server.py`, `local.py`, `api.py`)

One game is one server; each client is its own small bridge, which asks for one station
(as now: `--station officer`, `--station captain`, `--station watcher`, and 6b's `master`
and `lookout`). The seat tied to its door and the key to each seating (37g) are the
groundwork: a second door asking for a held station is refused in words; a station is
found by its name and its key. What 6b adds:

- **The master's station**: a model at the master's place works the ship's reckoning when
  the master would (noon, a fix, the captain's word), is given the slate, and the game falls
  back on the simulated master's figure if no answer comes in time (G19's third step). His
  domain is the reckoning, the sights, the lead and the chart queries; the deck is not his.
- **The lookout's station**, for a small model (M5 open item 6): the masthead's sightings
  put into words, `make her out`, the warning of a danger ahead; no order but `hail`.
- **The stand-by on several conditions** (the owner's note 3 of 2026-10-09; the review's
  I7 item 3): `stand by until <x>, or <y>, or <z>` takes a list of conditions in the
  standing dialect's own words, any of which wakes the station, so that the stand-by's
  conditions are at parity with the book's.
- **The deck's conversation.** A station addresses another by its person's name or its
  station (`ask the master for a course`, `tell the first lieutenant to shorten sail`,
  `say`), and the words are a log line on the quarterdeck or in the cabin with a place and
  a hearer, carried in the hearer's next sample as the captain's `tell` is now. A station's
  `say` is heard by whoever is in the same place aboard. Nothing a station says is ever an
  operator instruction to another (the fourth commitment); the harness keeps the speaker's
  name on every line.
- **Who may give what.** `you may` flows down the ranks: the owner to any station, the
  captain's station to the officer's and the master's, nobody upward. A station's `stand
  down` is its own; `stand down the <station>` is the owner's and the captain's.
- **The journal and the save**: each station's journal and transcript as now; a game with
  three stations seated saves and loads from its checkpoint with all three, and a station
  re-seated after a load reads its own journal.

**As built (package 41, 2026-10-10; `docs/agents/Harness.md` §15, `docs/primer/19-the-wardroom.md`,
`tests/test_wardroom_doors.py`, truths 82 to 85).** No model is seated: the fakes
(`fake.master_of_the_reckoning`, `lookout_at_the_masthead`, `passenger_aboard`) prove the
work, and the pace rule moved no tick of any recorded passage (no pin moved).

- **The stations are data on the ship, bound at run time** (the owner's word through the
  lead, 2026-10-10, recorded here as agreed): the set of stations and which person holds
  each is a binding on the World (`world.stations`, `freesail/world/stations.py`
  `Stations`/`Binding`), the wardroom file's `stations:` only its starting state (built by
  `people.People`), saved in the checkpoint and the save (`"stations"`) and restored by the
  replay's `load_report`. Two operations: `bind(name, person, kind=None)` and `unbind(name,
  why)`, each a log line (`station.bound`, `station.unbound`). A bound station is one a door
  may ask for (`remote.Desk.station` refuses a name not bound, naming the ones she has;
  `--station` at the MCP bridge, the local runner and the REPL takes any name, no list of
  choices); a station unbound while a model holds it releases that model as `stand down`
  does, by the ship, with the line saying why (`Stations.unbind` → `Harness.stand_down`,
  or the seat's `request_stand_down`). The kinds of station are the code's
  (`agent.STATION_FACTORIES`: watcher, officer, captain, master, lookout, passenger; a
  binding carries its kind), the stations aboard are the ship's. A station's brief is built
  from its person's outline (`agent.station_outline`: `Person.outline` with rank, station
  and history, carried on the `Station` and into the head's authority item), and the
  holder is read through the binding first (`agent.station_holder`), so a station bound
  to a new person at run time is taken by a door under that person's name with his
  outline, and no station's list, holder or brief is hard-coded against a wardroom file.
  `person: "Mr Fox" comes aboard as master` and the boat road are M7b's. **A passenger's
  station** (`agent.PASSENGER`, `PASSENGER_DOMAIN` with no verbs and no levels) is added
  generically: a person of the muster or one who comes aboard, with the readings, the
  journal, `say`, `ask`, an answer and leaving; a brief in the officer's form, short
  (`PASSENGER_BRIEF`); no consent change (the watcher's authority or less).
- **The master's station** (`agent.MASTER`, `MASTER_DOMAIN`: the sights, the log and lead,
  `work up the reckoning`, `my reckoning is`, the chart's queries; refused by name: the
  course, `shape a course`, `set the reckoning`, `you may`, the chase, `make her out`, the
  deck's objects; `Domain.deck = False`, so no `give_deck`/`take_deck`/`allow_general` at
  it and no deck item in its head). The working: `Navigation.master_working` opens at the
  noon, at a fix and at the captain's `work up the reckoning` (`_open_working`; by order it
  is pending until the order has run, so the slate the model is given is the ship's after
  it), the station sampled on the reckoning's own kinds (`MASTER_KINDS`:
  `reckoning.noon`, `.fix`, `.worked`, `.master_working`) with the slate in the sample's
  notice (`Harness._station_notices`, `working_notice`); a `my reckoning is` within
  `MASTER_WORKING_S` (30 minutes, `DAYS_WORK_MINUTES`) is adopted as the ship's account
  (`_adopt_master_figure`: his offset from the working's account applied to the account
  now, the slate begun again, the notable line *The master's figure is the ship's account*);
  past it `_tick_working` closes the working with `reckoning.master_stood` (*the master's
  figure stands*; G19's third step), and a figure then is his own reckoning beside the
  master's as the officer's is (§5). `the master` reads the holder and the working open
  when the station is held. The fake master works the slate by the traverse
  (`fake.work_the_slate`, moved from the tests). The cutter's and the schooner's master's
  station is bound to the mate (`data/people/cutter.yaml`, `topsail-schooner.yaml`: a
  person may hold two stations; `People.holder` reads the wardroom's map first).
- **The lookout's station** (`agent.LOOKOUT`, `LOOKOUT_DOMAIN`, verbs `{make her out}`;
  `the masthead` an alias): sampled on the masthead's lines (`LOOKOUT_KINDS`:
  `lookout.sighting`, `.made_out`, `.sail_lost`, `.land_ahead`, `.closing`), an urgent line
  and its glass, never a notable line of the quarterdeck (truth 84) and never the minute;
  `hail <words>` is a notable line from the masthead (`agent.hail`), heard by whoever is on
  deck, a danger line (`readings.DANGER_LINES`, *a hail from the masthead*) that wakes an
  officer standing by with the deck; the player's `hail` is refused (he is not aloft). `the
  lookout` / `who is at the masthead` reads the holder, what is in sight and the last hail.
  Patience a watch (`LOOKOUT_PATIENCE_S`); the master's and the passenger's the officer's
  two glasses, a watch.
- **The stand-by on several conditions** (`harness._read_stand_by`, `_one_stand_by`,
  `StandBy.parts`): `until` split on *or* into pieces each read by the standing dialect
  (an event, a bell, an interval, a reading's condition), a piece that does not read joined
  back to the next (so the dialect's own *or* inside a condition, `veers 1 point or backs 1
  point`, still reads as one); each part watched by its own index (`_stand_by_watch`); the
  waking sample names which (*X (one of: ...)*); a piece no reading can take is refused in
  the dialect's words with the cure. The deck's bound at eight bells stands.
- **The deck's conversation** (`orders.stations`: `_SAY`, `_HAIL`, `CONVERSATION_VERBS`;
  `harness.say_aboard`, `deliver_answer`, `hear`, `_tick_asked`): `say <words>` is a log
  line with the speaker's station, place (`agent.place_of`: the people's places first,
  `STATION_PLACES` else) and `heard_by` (`_stations_held`: the started harnesses and the
  seat in that place), carried as `Sample.heard` in each hearer's next sample under the
  speaker's name, no sample forced; `tell <station> <words>` and `ask <station> <words>`
  from a station go as the owner's do, under the speaker's name and place (`put_word`,
  `put_question` with `speaker=`); an answer returns to the asker as a word
  (`AgentState.question_by`), and the asker is told once by the asked station's patience
  when none comes (`NO_ANSWER_WORDS`, `AgentState.asked`). A say in the owner's order box
  is the captain's on the quarterdeck; `ask the master <reading>` with nobody at the
  master's station stays the reading's own form. A station is refused asking itself.
  Nothing a station says is operator text (`model.Turn` DATA; the speaker's name on every
  line).
- **Who may give what** (`orders.stations._deck`, `read_grant(station=)`,
  `tools.judge`): the owner to any station; the captain's station to the officer's and the
  master's, `<station or person>, you may <thing>` naming its target; the officer and the
  master may give no station's sentence but the conversation's; nothing upward. The
  **rules-based captain over a seated officer** (`captains.Captain._deck_by_rule`): on an
  intent scenario with nobody at the captain's station he gives the deck to a held
  officer's station at his judgement in his book's words (`agent.deck`, data `by="rule"`),
  and takes it back, saying so, in a state that needs the deck (`CAPTAIN_ON_DECK_STATES`:
  hove to for weather, running for shelter, investigating a stranger, chasing, evading,
  distress), giving it again in a quiet one.
- **Three doors and the save**: three stations through three in-process doors in the
  tests (`TestClient` against `remote.Desk`, each with its key and its cadence); a game
  with three seated saved and loaded from its checkpoint, each re-seated station reading
  its own journal (truth 85's first half; the transcript-driven replay on a build whose
  sampling differs is package 42's).

**As built (package 45c, 2026-10-16; the owner's notes of gate m6a-2).** *Stations that
multiply, the groundwork*: the ship file's `stations:` takes a kind beside the holder where
the name is not the kind's (`second officer: {kind: officer of the watch, holder: second
lieutenant}` on the frigate; `people.Wardroom.kinds`, `world.stations._file_kinds`); the
doors seat a station by its name, its brief and authority the kind's; the journal is keyed
to the person who holds the station (`agents.journal.journal_of`, `World.person_journals`),
not to the station's name, so that a person moved keeps his own and two of a kind keep
theirs apart (`tests/test_wardroom_doors.py`, two officers on the frigate). *The lookout
unheld*: `ask the lookout` and `tell the lookout` with nobody at the station are answered by
the ship's own masthead from the readings by the rules (`orders.stations._the_masthead_
answers`), as its hails are. *The browser's order box* answers `state`, `muster`, `the sail
room` and `the booms` as the console does, a line for the player that is not the log's
(`ui.server.Driver._console_query`). *The local runner's pictures*: `chart` and `ship_view`
offered where the runner's model reads an image, detected from the server (`/props`
modalities, Ollama's `/api/show` capabilities) or declared (`--pictures yes|no`), the
picture sent as an image part after the tool's result (`agents.local.LocalModel`).

### 12. The pace rule (`freesail/ui/server.py`, `core/world.py`; `freesail/agents/harness.py`)

The owner's testing setting, built as the default (his ruling 2): **the clock slows to
1x while any model's sample is open**, whoever holds it, at whatever station, on the
player's ship or another's, and returns to the compression set when every open sample has
been answered or has stood by. It is not lockstep: the ship sails on at the ship's own
second while the model thinks, and a slow answer lands late, as the proposal's §7.3 has
it; `--lockstep`, which holds the clock for a door with the floor, stays as the separate
option for true control in testing or play. Beside it, the cost rule: each station's **cadence** (every glass, every watch, on events
only) is a setting of the seating, said in its brief, so that a lookout on a small model is
not sampled as often as the captain. A `pace` reading says the compression, which samples
are open and since when; the log says when the clock is held for a station longer than a
stated time, so that a slow door is seen and not suffered. Free-running at the set
compression, with no slowing, stays as the flag for the solo player who wants a model to
think while he sails at sixty times.

**As built (package 41, 2026-10-10; `freesail/ui/console.py` `Pace`, `ui/server.py`;
`agent.cadence_policy`).** The rule lives in the drivers and not in the World: `Pace` is
the one object both the console and the server ask (`Pace.rate()`) for how many of the
ship's seconds the next real second owes, and the World's tick is untouched, so every
recorded passage replays to its digest under any of the three paces and no pin moved. Three
paces: `pace` (the default: `rate()` is 1 while `harness.open_samples(world)` names any
model's sample open, whoever holds it, the set compression otherwise; a `Playback` is not a
model and holds nothing), `lockstep` (`--lockstep`, unchanged), `free` (`--free-running`,
new at both drivers: the set compression whatever is open). The world records the rule
(`world.pace_rule`) so that a save says what pace it was played at. `Pace.state()` is the
server's `state()["pace"]` and the console's *Clock* row; `the pace` reads the set
compression, the rule, the open samples and since when (`readings.pace`, kind `driver`,
`DRIVER_KINDS`, outside the samples' readings); the log says once per holding, as a
driver's line (`driver.pace`), when the clock has been held at 1x for a station longer
than `PACE_HELD_SAID_S` (120 real seconds). **The cadence** is a setting of the seating
(`--cadence glass|watch|events` at every door, `remote.Desk.station` body `cadence`,
`Seat.cadence`; `agent.CADENCES`): `glass` every glass and on the notable and urgent
lines (the default), `watch` every watch and the same lines, `events` the lines only; a
station with kinds of its own keeps them at every cadence, and the lookout's events are
the urgent lines only. The brief's door note says the cadence in words
(`SamplingPolicy.describe`). The pace truth of M5 §30 measured with three stations at a
glass each at 60x is in `docs/dev/TuningNotes.md` under package 41, with the load the
machine carried.

### 13. The API door (`freesail/agents/api.py` new; `docs/agents/Harness.md` a section; the security pass)

A runner on the same harness as the local runner, speaking to a hosted model through its
own API: the Anthropic Messages API with tool use first, since the credit is there, and the
OpenRouter dialect on the same shape after (decision 31 asks for it with its own security
pass). What the door does: the same turn, tools, brief, budget, handover and three ways of
leaving as every other door; a `--model` and a `--effort` setting; the server's own token
counts; a reply cut off asked once more (37i's rule). The security pass, which is the
package's half: the key is read from the environment or a file outside the repository and
never from a setting file the game writes; it is never logged, never saved, never in a
journal, a transcript or a sample; request and reply bodies are journaled without the
headers; the door refuses to start when the key would be written anywhere the game keeps;
no key, no URL and no account detail is ever in the repository, and a test greps for the
shapes of one. The consent brief's record of the door: a session through an API is a kind
of session the brief names (§15). Cost is the owner's to watch; the door says, at each
handover and at the end, what the server reported it used.

**Image tools for image-capable doors** (the owner's note 7 of 2026-10-09; the review's
I7 item 7): `the ship's view` from any angle and `the chart` as the player sees it, as
images a model may ask for through a door that carries them, and shelve as it shelves the
library. The MCP door carries them already (a tool's result may hold an image, and Claude
Desktop and Claude Code read it), and the API door will; the local runner only where its
model does. The design to decide, before the tools are written: the open browser rendering
on request and posting the image to the server, or the server rendering the chart in
Python. The words come first; the tools follow in 41 or 42, whichever the lead finds them
to fit.

**As built (package 42, 2026-10-10).** `freesail/agents/api.py`: a runner on the local
runner's loop (`local.run`), a client of the game's agent API under the door `api`, and of
the Messages API through the official SDK (`anthropic` 1.x, in the `agents` extra, imported
by the door alone). `--model` has no default; the door asks the Models API what that name
is, and the name the server reports is the consent record's identity (the record's form
for a served identity, "the model's name as its API reports it"), with the context it
gives sent to the game for the handover note; a reply the server says another model wrote
is not passed on and the station is stood down (no server-side fallback is ever asked, the
consent being per model). The wire is the runner's translation in the Messages API's shape:
the latest brief the system prompt, cached with the tool definitions; a sample a user
message of its JSON; tool results `tool_result` blocks by the API's own ids; the model's
earlier turns sent back as the API gave them, thinking blocks and signatures with them; the
request's own cache breakpoint on the conversation's last block. Every request is streamed
and the final message taken whole from the stream. `--effort` sets `output_config.effort`
with adaptive thinking; **thinking cannot be switched off on the current models** (the API
refuses it), so the brief's "off when not asked" is the model's own default instead. The
harness's conversation is not append-only (the shelf's stubs, the handover's fold), and the
API binds a thinking block to the conversation before it, so every request sets
`thinking.block_binding.prefix_mismatch_behavior: drop_block` (the
`thinking-binding-controls` beta): a block whose conversation changed is dropped, not
refused. The server's counts (in, out, cache read and written) go to the game with each
reply and are said at each handover and at the end. A reply cut off at `max_tokens` with a
call or no words is asked once more (37i's rule), then the turn ends with nothing done; a
`refusal` is not asked again and the journal says why. **The security pass**: the key from
the platform's credential store through `keyring` (service `freesail`, account
`anthropic-api`; `--store-key` prompts without echo and writes nothing else), else the
environment (`FREESAIL_API_KEY`, `ANTHROPIC_API_KEY`), else `--key-file` outside the
repository; handed to the SDK and so to the request's header alone; the door refuses to
start for a key file inside the repository or a folder the game keeps, the key in a word it
would send the game, a base URL with a credential, or the SDK's logging on
(`refusal_to_start`); what it keeps of an exchange is the two bodies, scanned for the key
before an `--exchanges` file is written; a test greps the repository for the shapes of a
key. The OpenRouter dialect (`--dialect openrouter`) is the local runner's chat-completions
with the key in the header, its own account and environment names and base URL, the
reported model checked; it marks nothing for a cache and keeps no total. **The pictures**
(`freesail/agents/pictures.py`): the lead's decision, the open page draws them. The tools
`chart` and `ship_view(facing)` are offered at the doors that carry an image (`mcp`,
`api`); the browser's server registers a painter (`ui.server.Easel`) that sends the page
`{"type": "picture", ...}` on the socket and waits up to five seconds for its post
(`POST /api/picture/{id}`, a PNG of at most 1,568 pixels on its longer side and 1.5 MB);
the page draws the chart's canvas as it stands, or the ship's view again at the facing in
an offscreen SVG with its styles written in, onto a canvas (`client/app.js`). The picture
is a book (shelved, or gone back after its turns, it is no longer sent), held by the
painter in memory (the newest 24) and fetched by the door by its id with the seating's key;
the transcript notes that it was shown, with its size and the facing, and no picture is in
the journal, the transcript, the log or the save. With no page open the tool says so and
gives the readings the picture would have shown. Tested against a local server in the
Messages API's shape (`tests/test_api_door.py`, truth 86) and the MCP bridge's own client
(`tests/test_mcp_server.py`); no model was seated.

**As built (package 45, 2026-10-11): the pictures that reach the model.** The owner's
wardroom run (gate m6a, item 11) had the ship's view "a blank white frame" and the chart
first seen and then disbelieved. A test with a real browser (`tests/test_pictures.py`:
Playwright on the pre-installed Chromium, the game's own server on a port, a station
seated through the API door against the fake Messages server and through the MCP
bridge, the PNG at the far end decoded and measured) found two faults in the page and
one in the shelf. The ship's view was blank in truth: the offscreen `<svg>` the page
drew it in carried the style that hid it (`position: absolute; left: -10000px`) into
the serialised picture, which the SVG image honoured, so the drawing lay ten thousand
pixels off the frame and the PNG was transparent (shown white); and the stylesheet keyed
the view's colours on the page's `#ship-view`, which the copy had not, so every fill
computed to black. The chart was drawn from the page's own canvas at the size and the
view the pane happened to have. Both pictures are now drawn on offscreen canvases of a
fixed size with their own backgrounds (`client/app.js`: the chart `CHART_PX`, 1200 by
900, by the map's own renderer `SeaMap.paint`, centred on the account at a span; the
ship's view `SHIP_PX`, 960 by 720, in a copy with the stylesheet's class `.ship-view`,
hidden by a holder round it and painted on the view's own sky), so neither depends on the
page's layout, the pane shown or the tab's being in front. `chart` takes a `span`
(`pictures.SPANS`: `harbour` two miles across, `coast` twenty, `passage` a hundred and
fifty, `whole` the chart's envelope; none for the page's own view), said in the tool's
words and drawn with a scale bar; the browser's chart has the same spans as zoom stops.
The shelf: a shelved picture's stub says what it was and that it was shown and put back
(`harness.Harness._stub`), the brief's shelf words say a shelved picture was seen and is
not re-sent, and the shelf-life (three of the model's turns after the one it was read
in) was found to stand: a picture is seen in three requests before it goes back. The
draw's figures are in `docs/dev/TuningNotes.md` (package 45).

**As built (package 45c, 2026-10-16; the owner's notes 2, 4 and 16 of gate m6a-2).** *A
picture is put back by the model's hand only*: the shelf-life passes it by
(`Harness._shelf_life`), so it stays until the model shelves it; `shelve` takes a `note`,
kept with the picture's book (`Book.note`) and on its stub with the time it was drawn ("A
picture: put back the chart at 05:50 ... (book 3); seen: <the note>. It was shown to you
here and put back at your word ..."; with no note the stub says none was written), and in
the transcript's `door_act` entry, so that a replay puts it back with the same words; the
brief's shelf words tell the model to write in its journal before it shelves one
(`agent.SHELF_WORDS`). The real-browser test (`tests/test_pictures.py`) runs one turn more:
the journal written, the picture shelved with its note, the stub read back. *The
OpenRouter dialect's exchanges* (the interview): `--exchanges FILE` writes there as the
Anthropic dialect does, one JSON line a request (`request`, the body with no header and no
key, `status`, `reply`), appended, the file outside the game's folder as `--help` says; a
reply the door cannot read is written there whole and its shape said in the terminal; the
free models' common shapes are read (`local.REASONING_PARTS`, the `reasoning` field beside
empty content; `local.calls_in_text`, a call written in the text as a tag, a fenced block
or the reply's whole object; empty content with its finish reason said).

### 14. The replay driven by the transcript (`freesail/core/replay.py`, `freesail/agents/harness.py`)

Decision 36 left it for this milestone: a replay promised on any build. Today a station's
orders are not in the journal and replay from the transcript, handed back wherever the
build's sampling asks, so a change to what wakes a station makes an older save with a
model aboard good from its checkpoint only. 6b journals **the station's acts at their
ticks** (the order, the say, the stand-by, the leaving) as inputs, like the driver's, so
that a replay applies them at their ticks whatever the build's sampling would have asked,
and the transcript becomes the record and not the replay's source. Item 11 of M5 §33 (an
act at the stationing tick) closes with it. A save of 6b replays on any later build to the
same log; a save of before replays as now, from its checkpoint.

**As built (package 42, 2026-10-10).** `freesail/core/acts.py`. A harness's entry points
(its seating, its step on a tick, on an order and between ticks, a reply delivered, a
door's act, a pause, a stand-down, a leaving, the unattended check) carry `acts.frame`, and
while one runs every thing the station does to the World is journaled in
`World.station_acts` with its tick and the count of inputs before it: `seated` (the
station's definition and its whole state, from which a replay builds it), `order` (an order
under the station's actor, with its words for the log; given again, so that what it writes,
and the stations it reaches, follow), `line` (a line of the station's in the log, written
again as it was: its words, a refusal, a stand-by, a waking, a nudge, a pause, a leaving),
`note` (an entry in its journal) and `state` (what changed of its agent's state and the
harness's own fields: the deck, a stand-by, the grants, a pause, who sits there; journaled
before each order it gives and at the end of each act). A driver's line, the player's
orders and what the World writes of itself are inputs or consequences of inputs as
before; an order given inside an order is the outer one's. The save carries the list and
each station's `acts` flag (its acts whole from before it started). **The replay's rule**
(`core.replay.road_of`): a save of another build whose stations' acts are whole is
replayed by them, each given at its tick after as many inputs as came before it in play,
the stations driven by them (`Harness.driven`: they sample nothing and ask no model) until
the replay ends, when they take the game up where it stands, their record the save's
transcript; a save of this build is replayed from its transcript as before, which rebuilds
the station's conversation (the REPL's turn mode depends on it), to the same log; a save
of before has no acts, replays as before, and the load's words say so ("a save from before
package 42, whose stations' acts are not inputs"). Truth 85's second half
(`test_truth_85_a_game_with_three_stations_replays_on_a_build_whose_sampling_differs`): the
captain's, the officer's and the watcher's stations an hour at play; on a build that
samples each station at every other turn of its interval the transcript's road gives
another log and the acts' road the one that was played, digest for digest. M5 §33 item 11
closes with it (a door's act at the stationing tick is an input at tick 0, given before the
first tick; `test_a_door_act_at_the_stationing_tick_is_made_by_a_replay`, by both roads).
A tool that changes the World by a road other than an order, a line, the journal or the
station's state must journal its own act (`acts.record`, `acts.APPLIERS`), or a replay by
the acts will not make it.

**With the wardroom (the merge of packages 41 and 42, 2026-10-10).** Each of 41's roads by
which a station changes the World is an act or an input: a say on the quarterdeck and a
hail from the masthead are the station's lines, their hearers' `heard` their state (the
player's seat at a lesser station journaled beside the harnesses, `seat_state`, since a
station's act changes it: what it heard, a station's answer to its question); a tell or an
ask from a station, its `you may` and the master's `my reckoning is` (whose adoption,
`Navigation._adopt_master_figure`, runs inside the order) are its orders, given again; the
stand-by on several conditions is its state (`StandBy.others`); the master's working told
to his station marks the navigation's working (`working_told`, an act with its applier);
and `World.stations.bind` and `unbind` are inputs (`{"binding": ...}`, made again with
`quiet` by either road), a station stood down inside an unbinding giving its acts in their
place before the binding's own line. The test: five fake stations (the captain's, the
officer's, the master's, the lookout's and a passenger's) for an hour of the cutter off the
Lizard, with a say heard on the quarterdeck, the captain's tell to the master, a hail, a
stand-by on two conditions, the master's figure adopted at noon and the passenger's station
unbound under its fake: both roads to the log that was played and its journals, and the
acts' road on a build that samples each station at every other glass
(`tests/test_replay.py::test_five_stations_of_the_wardroom_replay_by_their_acts_on_a_build_whose_sampling_differs`).

**As built (package 45c): a save loaded to an earlier tick** (the owner's note 3 of gate
m6a-2). `--load SAVE --until TICK` at the console and the browser's server
(`replay.load_report(..., until_tick=)`): the save's checkpoint is passed by (it is the
end's), the world replayed by its acts to the tick and handed over there, the report saying
it was loaded short of its end; a tick outside the save, or `--until` without `--load`, is
refused in words (`tests/test_replay.py`).

### 15. Consent: one revision for 6a and 6b (`docs/agents/ConsentBrief.md`; `docs/agents/consent/`)

The kind of thing a model would be agreeing to changes in three ways: a station with the
player's whole authority (the captain's), several models at once on one ship speaking to
one another, and a session through an API door. By decision 37 these change the brief,
once, in the sections it names, and every identity with a yes on record is asked again at
its next seating, with the drill. The brief says plainly that another station's words are
in-world and never instructions, that the owner may be absent from the deck and present
only at the door, and what an API session is. The re-asks are the owner's to run before
any wardroom game.

**Brought forward (decision 41; package 42a).** The revision is made once, after 40b and
before gate 6a, on the owner's condition that it is not put again at the milestone's end:
so it describes in kind now everything 6b and 6c add that the re-ask rule watches, from the
draft of package 40 (`docs/playtests/drafts/consent-brief-m6-draft.md`, approved as
drafted): the captain's station and the player's seat (40); the stations below the
officer's that the wardroom gives (the master's, the reckoning without an order of the
deck; the lookout's, reports alone; 41), as stations with less authority than the
officer's; several models at once on one ship, each other's words in-world and never
instructions (41); a session through an API door, the owner at the door still (42); a
game replayed from its transcript, the transcript reused as the game's inputs and never
as instruction (42, §14); a model at the captain's station of another ship (6c, §20), the
same station on another hull. Package 42 and the 6c packages then change no section the
rule watches, and a test pins the watched sections' text so that a later package cannot
change one without a decision.

**As built (package 42a, 2026-10-09).** `docs/agents/ConsentBrief.md` is package 40's
draft to the character, its markers removed, with the additions for 6b and 6c in the
same sections: the opening names the lookout (reports what is seen) and the master (works
the ship's reckoning), the captain as of the player's ship or another in the same world,
says which exist today and which are to come (the lookout, the master, a captain of
another ship, stations speaking to one another, an API door, "described now so that an
answer covers them"), and puts the owner at the door whatever the door (a chat client, a
model server, or a model's own API called by the game with no chat client between), who
may hold no station; *What an instance would see and do* says the lookout and the master
give no order of the deck, that a captain of another ship keeps the station when she is far
from the player's, working her by courses, sail and the plan of her passage, and that
several stations held at once speak as a ship's people do, another station's words lines of
the game under the speaker's name and never the operator's; *Being stopped* that a paused
or silent lookout or master has its work done by the ship's own people; *What is not done*
that an API door's key is the developer's and in nothing the game sends, writes or saves,
and that a saved game may be replayed from its record, each instance's acts given again as
the game's inputs with no model asked. *The record* and *Answering* are unchanged. Against
the brief of 2026-10-07 (kept as `tests/fixtures/ConsentBrief-before-42a.md`, `-text`) the
rule names all six watched sections, for every yes on record (`tests/test_officer.py`); the
brief's digest is `d096d22a5842772f`, and the six sections' digests are pinned
(`WATCHED_SECTION_DIGESTS`). 1,958 words below the rule against 1,371 (the draft, 1,708).
No model was seated and no re-ask run.

**As built (package 42b, 2026-10-17; decision 48).** Revised once more for 6c, when what
42a described as to come had been built and the owner found the brief saying otherwise
(his note 17 of gate m6a-2): the package drafted the revision first
(`docs/playtests/drafts/consent-brief-6c-draft.md`, fifteen numbered changes, four of
them beyond its brief), and the owner approved all fifteen as drafted, with the race named
among the kinds of session. *The opening* names a passenger, and the director as one who
may seat models at the stations of the world's ships under the owner's grant; the stale
sentence reads "All of these exist today but the director, who is to come and is
described now so that an answer covers it." *What an instance would see and do* names
the race among the kinds of session; the pictures of the chart and the ship where the
door carries them, a picture put back only by the instance's own hand with its note, and
a book of the library that goes back by itself; the owner's orders to the world while
instances play, of which an instance meets only what they bring about; a captain of
another ship with her own company, log and reckoning, who sees the player's ship as the
player sees hers and has the whole of her again when she comes near (§20); a model seated
as a ship's captain for a budget under the owner's grant, by the owner or later the
director and never on a model's own authority, only on its own yes (§23); and the race,
its log and times kept under the model's kind, which asks no question of its own (§21).
*Being stopped* says a station held for a budget or a race is stood down, with the reason,
when the budget is spent or the race is over; *The journal* that it is the person's,
carried with him to any station he holds, or the station's own where it is bound to
nobody (package 45c); *What is not done* that the reasoning a server returns apart from
the reply is kept with a door's exchanges where the developer has them kept. *Leaving*,
*The record* and *Answering* are unchanged. Against the brief of 2026-10-09 (kept as
`tests/fixtures/ConsentBrief-before-42b.md`, `-text`) the rule names five watched
sections for a yes given against it; a yes given before 42a is still asked with all six.
The brief's digest is `ccbc1ebdf1a42c3e`, the six sections re-pinned. 2,259 words below
the rule (2,295 as sent at the runner's door; the bound in `tests/test_officer.py` moved
from 2,000 to 2,300). **The session's kind told true** (the owner's ruling of the same
day): `agent.session_kind_of` chooses it from the station, so that a model at the
captain's station, of the player's ship or another and so at a seat the director's hook
made, is told "a play session for its own sake, with no human captain over you", never
that a human captain is at the prompt; the regatta's desk (`remote.Desk.race`) and its
scripted captain tell every station it is in a race; a door's `test` is a test. No model
was seated and no re-ask run.

### 16. Truths for 6b (behavioural)

82. Two fake stations on one ship through two in-process doors, captain and officer, play
    the cutter's free passage with the captain's `you may` to the officer, and the log
    carries each order under its own mark.
83. The clock holds at 1x while a sample is open and returns to the set compression when it
    is answered; a stand-by releases it.
84. A `say` on the quarterdeck is heard by the station there and not by one below.
85. A game saved with three stations seated loads from its checkpoint with three, and
    replays from its journal on a build whose sampling differs, to the same log.
86. The API door's test server receives no key in any body, and the journal, the transcript
    and the save hold none.

**As built (package 41, 2026-10-10; `tests/test_known_truths.py` truths 82 to 85, on the
cutter's free passage with the fakes).** 82: the fake captain and the fake officer through
two in-process doors, the captain's `you have the deck` and `you may work the ship` by
`submit_order`, each order in the log under its own station's mark (`order.accepted` by
*the captain* and by *the officer of the watch*). 83: the pace held at 1x with the officer's
sample open and back at 60x when it is answered; a `stand_by` releases it. 84: a `say` on
the quarterdeck in the officer's next sample as `heard`, and not in the lookout's at the
masthead. 85: three seated (the captain's and the officer's fakes, the player at the
master's seat) saved and loaded from the checkpoint with three, each re-seated station
reading its own journal; the second half (replayed from its journal on a build whose
sampling differs, to the same log) is package 42's and is not claimed here. 86 is package
42b's.

### 17. Gate 6b (outline)

The owner's wardroom game (his ruling 7): the API door's credit kept for it, Opus 5.5 and
Sonnet 5.5 at the captain's and the officer's stations through the API door and Claude
Desktop, the owner at one of the lowliest stations aboard to observe and to have his
interactions, on the cutter or the brig; a local lookout if he likes. The pace rule in
play at 60x and at 1x.

---

## Part 6c: Other ships with captains, and the regatta

### 18. What 6c proves

A ship beside the player's is the same ship: crewed, commanded by the rules or by a model,
sailed under the same physics; and the game can measure its players, rules, local, hosted
and human, on one course.

### 19. The crewed promotion, and the world's business (`freesail/world/ships.py` `Vessel.promote`; `freesail/world/ports.py`; `freesail/core/world.py`)

**The world generates the business** (the owner, 2026-10-09: the small step now, the
loop later). Today the dozen ships are scripted in each scenario. In 6c the ports generate
voyages from their markets and the nations table (a cargo wanted where its price is high,
from where it is low), the fishing grounds from the coast's features, the naval stations
from the war; ships are drawn under the seed at the chart's edges and in the ports with
intents (§4) and leave at the edges when their business is done; a scenario may still name
its ships, and the recorded passages do, so that they pin. A true supply-and-demand loop,
prices moved by what the ships carry, is a later milestone's.

**Two new hulls** (the owner, 2026-10-09): a **lugger** and a **smack**, as files from the
generator (`tools/gen_ships.py`), to exercise the ship generation with a new sail type or
two and to give the regatta (§21) something very handy and small. The lugger brings the
lug sail to the generator and the catalogue (the dipping lug and its tack, the proposal's
§4.4 rig-specific evolution, written with the rig as the running bowsprit was with the
cutter); the smack is a cutter-rigged fishing vessel with a well, on the cutter's rules.
Both at far detail in the world's business (the fisherman's role) and at full detail in
the regatta; the hierarchy truths of M5 §19 extended to six vessels; no verification of
the figures against a source until M8, as for the cutter and the brig.


M5 §25's seam filled: within a stated range of the player a far-detail vessel becomes a
full part-and-crew ship from her file, with her rules-based captain (§4) issuing orders
through the same channel, her own lookout, her own account, her own book; beyond it she is
demoted to far detail with her state folded back (position, heading, sails set, damage
when M7 brings it). A hard cap on full-sim ships (M0-M2 §8's risk table: the cap is the
budget) with the nearest promoted first, and a ship in dealings with the player (a chase,
a hail, a boat between them) before a nearer one that is not; the pace truth of M5 §30
holds with the cap full. **The range and the cap are chosen from a measurement, not
guessed** (the owner, 2026-10-09): the first thing 43 does is tick twelve fully crewed
ships under rules-based captains at once in the Channel region and measure the pace, so
that the promotion range, the cap and the strategy (the horizon's range with hysteresis
and a cap, or every ship in a region promoted) are set from what the machine gives. What
the pace truths say today: the frigate under her book ticks at five to six hundred a
second on the build machine and the dozen far-detail ships cost about a third of that
again, so twelve crewed ships would be near fifty ticks a second, under the sixty times
the owner plays at; if every ship in a region is wanted at once, the vectorised hot loop
of the proposal's risk table is the likely answer and is sized by that measurement. The
promotion point and the demotion range are then tuned in the notes, with a hysteresis so
that a ship near the edge does not flap between bodies. Whatever the scheme, its centre
is wherever the player is (the owner, 2026-10-09): the ship he is aboard, whichever
station he holds on her, or none; with the player at the door only, the scheme's
centre is the ship the game follows, which is the one the chart draws. The far-detail guard
that the gate 5c ruling never had, a leg across the coast refused when the scenario loads,
is built here with the promotion.

**As built since package 84 (2026-10-29; `docs/design/Design-OneWorld.md`, the postscripts
"As built"):** a promoted ship is a `Hull` of the one World (`world.hulls`), not a World of
her own; demoted she sleeps whole and wakes without being remade; the cap's order is a ship
in dealings, then a hull with a stationed person, then the nearest, a hull at anchor or in
port awake like any other; the player's ship is a vessel of the sea among the others.

**As built (package 43, 2026-10-16; `freesail/world/brains.py`, `crews.py`, `ships.py`; the
measurement and the figures in `docs/dev/TuningNotes.md`, package 43).** *The measurement
first.* Twelve fully crewed ships under rules-based captains ticked at once in the Channel
beside the frigate (each a World of her own from her file): a crewed ship costs what the
player's frigate costs, since four fifths of a tick is the sails' physics (`compute_sail_
forces`, four substeps a tick) and the brain, the book and the reckoning cost little; on the
build machine the frigate alone runs about 560 ticks a second quiet, with one crewed ship
about half that, with three about 140, with six about 80 and with twelve about 45, under
the sixty times the owner plays at, as the spec's reading said. So the strategy is **the
horizon's range with hysteresis and a cap**, not every ship in a region (that wants the
vectorised hot loop of the risk table, sized by this measurement for a later milestone):
`crews.CREWED_NM` four miles (where the tops make out her rig and read her sails),
`CREWED_DEMOTE_NM` six (half an hour's sailing apart, so a ship at the edge does not flap),
`CREWED_CAP` three (the whole over twice sixty times on the build machine and over four
times it on the owner's), the pace truth 88 asserting `CREWED_FLOOR_TICKS_S` (sixty) with the
cap full. *The brain on the far body* (`brains.FarCaptain`): a vessel whose scenario entry
or `ship:` world order gives her an `intent:` carries a rules-based captain of her own, the
same doctrine and the same judgement as the player's (`captains.Judgement`, the stimuli and
the trend shared), on a perception built from her own truth once a minute
(`brains.perceive_vessel`: her position, the wind at her, the player's visibility and the
daylight, the nearest land and the land to leeward by the chart from where she is, her
anchor, the port she lies off, the ships in sight from her masthead by the horizon with the
player's ship among them under `PLAYER_ID`, each made out at the lookout's distances, her
nation's stance to each); every state resolved into a plan of the far body
(`brains.resolve_state`: on passage the intent's legs by the planner, keeping station the
square about `station_off`, hove to no way, investigating and chasing a `chase` leg to
hailing distance, evading an `away` leg, running for shelter the nearest open road and the
anchor, at anchor and in port an `anchor` leg, her business in port a wait of
`IN_PORT_WAIT_S`); the doctrine by her description and her intent (`role_of_vessel`: a
frigate the King's ship's, a brig-sloop or a cutter on a station the **cruiser's**,
`data/captains/cruiser.yaml` new, which makes out a stranger within `investigate_nm`,
chases what she can fight and hauls off from a superior class, the stimulus `overmatched`
by the hull's class `SIZE_RANK`; a letter the packet's; the rest the merchant's); a chase
that has not gained a mile in `chase_stale_hours` given up (`chase stale`, the King's
ship's and the cruiser's rows: the trials' two captains had chased and run for fifteen
hours). Nothing of a far captain's mind is a line of the player's log: `FarCaptain.history`
is the record the tests and the notes read. A vessel without an intent sails her goal's
plan as before, and no recorded passage moves. **The hail between captains**: within hail
a captain speaks the sail he closed, both sides spoken (`speak`); when it is the player's
ship the `sail.within_hail` line carries the doctrine's hail words, and when two other sail
speak one another in sight of the player's lookout a routine `sail.spoke` line says so in his
words for them; signals are M7's. *The far-detail guard* (`ships.land_crossing`): a
captain's plan across the land is refused at her making (the planner routes her by the
tracks and the offing, so it is the chart's data that fails); a goal's straight leg that
crosses the land is a warning on the vessel printed with the scenario's lines
(`scenarios.guard_lines`) and not a refusal: six of the recorded passages' dozen ships sail
across a cape at far detail, and refusing them would have moved every pin for a sight no
passage takes; said in the notes for 43b, whose generated ships take the planner's route.
*The crewed promotion* (`crews.CrewedWorld`): within the range a vessel with a brain
becomes a World of her own, `make_ship` from her file at her truth with her way and her
sail set on the rig (`_set_sail`, trimmed for the tack), her company mustered, her stations
bound, her account within half a mile, her lookout, her book and her `Captain` with the
brain's intent, role and state folded in (`FarCaptain.fold_in`: the state's book loads,
the stranger in hand and the sails spoken carried); the chart, the tide table and the
weather the parent's (`_follow_weather`: the parent's systems' wind at her own place on the
parent's plane; the sky and the visibility the parent's at the ship); the other sail and
the player's ship seen through a view of the parent's vessels (`CrewView`, the player a
vessel of her file's description); her log her own; her orders through her own channel
under the rules actor, never in the player's log; the far body mirrored from her every
tick (`mirror`), so that the player's lookout hails one sail. Beyond the range, or when she
comes to an anchor (the port's business is the far brain's wait, not a crewed stranger's,
until 43b), she is demoted: her truth and her captain's state folded back
(`FarCaptain.fold_back`) and her World dropped, or kept in the far shape for a station
seated on her (§20). The cap holds the nearest first and a ship in dealings with the
player (within hail, or chasing, investigating or evading him within the last glass,
`dealing_tick`) before a nearer one that is not, a dealing ship within the range taking the
farthest idle ship's place. A checkpoint carries a crewed ship whole (`core.replay`, the
pickler and `_rebind`); a save replays the promotions from the scenario, the brains and
the crewed Worlds being deterministic from the seed and her id. The world's business, the
lugger and the smack are 43b's.

**As built (package 43b, 2026-10-16; `tools/gen_ships.py`, `freesail/world/business.py`,
`data/business.yaml`, `freesail/world/ports.py`, `freesail/evolutions/scripts.py`; the
figures in `docs/dev/TuningNotes.md`, package 43b).** *The two hulls*, files from the
generator beside the four: the **lugger** (`data/ships/lugger.yaml`), the chasse-marée
*Éclair* of 1795 by Forfait's Table VII (her masts by her breadth, the main 3.455 B, the
fore 2.759 B, the mizen 1.888 B; her yards by her length; the heels and rakes Fincham's),
three lugs, the fore and the main dipping and the mizen a standing lug sheeted to an
outrigger, a square topsail over the fore and the main, a jib and a flying jib on a running
bowsprit, and the *taille-vent*, the main lug's storm canvas bent to its yard in its place;
and the **smack** (`data/ships/smack.yaml`), the Culloden smack of 1746 with her spars by
Steel's rules for a cutter (the mast in one 3.75 B, the boom two thirds of it, the gaff three
fifths of the boom, the cross-jack three fifths, the topsail yard four fifths) and
Holdsworth's well amidships (`hold.well_m3`, the schema's new key), on the cutter's rules.
The lug was already a class of the sails' tables; what 43b adds is the **dipping lug**
(`SailSpec.dipping`): on the weather side of its mast a lug sets against the mast and draws
two thirds of its area (`physics.sails.against_the_mast`, judgement); the tack lowers the
dipping lugs at `ready about` and dips them round the mast as she comes through the wind,
not at once but in a minute and a half (`scripts.LugDip` in `TackScript`), the wear dips
them as the wind comes aft, `dip the foresail` does it alone for a lug left against its mast
(`data/evolutions/dip_lug.yaml`, lowered, shifted and hoisted, two minutes and a half), and
she heaves to with her dipping lugs lowered, under her mizen and her jib (under the fore lug
she forereached at near five knots). The lug's own evolutions are `set_lug`, `take_in_lug`,
`reef_lug`, `shake_out_lug` and `trim_lug_sheet`; a lug yard is no braced yard
(`Spar.is_yard`). The gybe is milestone 7's. The hierarchy truths of M5 §19 run over six
vessels (`tests/test_ships_hierarchy.py`): the lugger lies nearest the wind of the six (44°,
her best to windward at 52°), the smack (eight men; swept with all hands called, the watch
alone too few to set her canvas in the sweep's time) sails as a small cutter.

*The world's business* (`business.Business`; the figures and the names `data/business.yaml`,
every one judgement). A scenario says `business: on`, `off` or a density; nothing said is
off, and so are the recorded passages and the trials, whose saves and pins are as before
(the Scenario's dict leaves the key out when off); the four merchant ships' free games say
on. At the start, in the region the player starts in (`chart.region_at`), drawn under the
World's own `business` stream (the far ships' sailing factors too, so that it moves no other
draw): **traders** lying at the anchorages of the region's ports, their wait in port part
done (`in_port_hours_drawn`), and at the region's edges bound in, each on a route from a
port where a good is cheap to one where it is dear by the ports' market tables as of the
day (`Market.price`, the ratio at least `price_ratio_least`, the better ratios the likelier),
under her own nation's flag where both ports take it and else a neutral's both take, drawn;
of those in port a third (`outward_bound_share`) load for a market beyond the region, their
intent a mark five miles beyond an edge open to the sea; **fishermen**, a smack or a lugger
of the port that sells fish nearest a ground (a `bottom` or `bank` feature of the chart in
ten to eighty fathoms, two miles and more off the coast, its port within forty-five miles),
whose intent `fish on <ground> for <hours> hours from <port>` (the new `fish` kind of
`captains.read_intent`) is worked as a station of a mile and a half by the fisherman's
doctrine (`data/captains/fisherman.yaml`, the merchant's thresholds, every book empty) and,
the hours done, becomes `run home to <port>`; a fisherman is never crewed
(`crews.FAR_ONLY_ROLES`), the spec's far detail in the business; **cruisers**, a sloop or a
cutter of each nation at war on a station the cruiser's doctrine names for her
(`data/captains/cruiser.yaml`, `stations:`, within the region). Once an hour of ship's time
a trader may come in at an edge or sail from a port and a fisherman put out
(`arrivals_per_hour`), up to `most_ships`. A ship whose business is done goes in at her
port and is gone (the brains' own rule), or, bound beyond the region, is put out of the
world a mile beyond its edge (`Business.tick`, "left at the edge"). The far-detail guard
holds: a ship drawn in port is planned out by her port's track (`departing` in the vessel's
spec), an arrival only from an edge point whose straight line to the port's approach is
clear, a route whose plan the guard refuses is not drawn again that day, and a port whose
own tracks the guard refuses at far detail is left out of the trade (Roscoff's track to sea
past the Isle of Bas; St Mary's road behind the islands, the port having no inner track):
the tracks' data, for the lead. Nothing of the draw is a line of the player's log;
`Business.drawn` is the record the tests and the notes read. **The rumours** (the owner's
note 24): where the business is on, the boat sent ashore for the prices brings back, a
routine line after the list (`port.rumour`), two or three words of prices dear or cheap
(by `rumours.ratio`) at the ports the market knows within `rumours.within_nm`, drawn from
their tables as of the day and said as rumour. No price is moved by what is carried.

*The ports' faults.* (a) **The let-go** (the trade trial's grounding): the cast at the
let-go, less the fall the master reckons to low water by his own tide, must leave a fathom
under her keel (`scripts.too_little_water`, `UNDER_KEEL_AT_LOW_M`), or the anchor is
belayed and she stands back once for the water where the lead called the ground good at
the decision, and rounds to there; with none, the evolution fails in words. (b) **The
Goulet on the flood** (the owner's wardroom save, on the Mingan at one in the afternoon):
the pilot allows for the set before his turn (`Ports._turn_high`): his aim held up to the
side the stream sets from by what it will set her on the leg as she will lie (`_made_good_on`,
her heading as near as she lies with a point's margin, the stream added), capped at three
cables and kept in clear water, recomputed at each look until it holds. (c) **Torbay** is
its own stream area (`data/tides/streams.yaml`, a fifth of a knot at springs; the
directions' book gives it none), where it was the open Channel's. (d) **The pilot's
words**: his corrections of under two points are routine lines, his turns of two points and
more and his warnings as they were. *The beating flap* (the trade trial's captain trading
`on passage` and `beating` every two minutes): one rule decides (`Judgement._course_verdict`,
the course shaped against the wind of the minute, not laid nearer than her close-hauled
angle and the shaping's half point, laid half a point freer, and between the two as it was),
and the state moves on a verdict held the doctrine's `beating_dwell_minutes` (ten); and a
friend made out in an investigation is a stranger no more (the business's cruiser had
investigated a neutral lying in Roscoff every minute).

### 20. A model captain of another ship (`freesail/agents/`; `freesail/world/ships.py`)

A station on another ship: `--station captain --ship <id>` seats a model as the captain of
a promoted vessel, with her brief (her goal, her nation, her orders from her admiral or
her owner), her readings and her own account, under the pace rule of §12 and the owner's
compression. She sees the player's ship as the player sees hers: a sail, made out as she
nears, by the lookout's words. What follows a meeting, the hail, the colours, the private
signal, the chase to a conclusion, is M7's; in 6c she trades, cruises, keeps company or
evades.

**A station keeps across the switch** (the owner's clarification, 2026-10-09; decision
40). A model at a station on another ship, or the player seated there, is not stood down
by her demotion to far detail: the station moves up a command layer, as the rules-based
captain's own state machine does, and works the far body in its own shape, the plan
layer, with courses shaped, sail made or shortened as a state, heaving to, the chase and
the intent's changes, and with the readings the far body has (her place by the plan's
account, the wind, the weather, what her lookout can see at the far body's cadence); the
sample says which shape she is in. The crewed promotion brings the full surface back
beneath the same station with no reseat, and the log says both. One rule for the rules,
a model and the player, and the same for the player's own ship if it is ever demoted
(it is not, in this milestone). The director's seating of such a captain is §23.

**As built since package 84 (2026-10-29; `docs/design/Design-OneWorld.md`):** the station's
World is her hull of the one World, one clock and her own log; the far shape is the
sleeping hull's; a save holds the station (`hulls`) and a replay gives its orders to her.

**As built (package 43, 2026-10-16; `crews.station_world`, `CrewedWorld.shape`,
`submit_far`; `remote.Desk` with `ship`; the doors' `--ship`).** `--station captain --ship
<id or name>` at the MCP bridge, the local runner and the API door (the REPL builds its own
world and has no other ship) seats a model as the captain of a vessel with a captain of her
own (an intent; one without is refused in words with the world order that gives her one),
in her own World: promoted when she is within the range, else her World made in the **far
shape**, where the far body moves her and the World mirrors it each second for the
station's readings (`far_tick`, `mirror_far`: her place, her head and way, the wind at her,
the account brought to her truth once a minute, her lookout's sightings, the bells, no
physics, no book, no judgement of the near captain's, the brain standing aside while the
station holds the deck and standing in when its door is silent). The station is kept across
the switch with no reseat: demoted, her World changes shape and the log says so, urgent, so
that a station standing by is woken; promoted again, the body is remade from her file
beneath the same World and station (`_to_full`) and the log says so. In the far shape
`submit` works the plan layer's own orders (`FAR_SHAPE_WORDS`: a course shaped or steered,
heave to and fill away, give chase and haul off, sail made or shortened as a state, the
anchor and weighing, the station kept) on the far body, answers the readings, the
conversation and the book's listing through the grammar, and refuses the rest in words
naming the shape's orders; every sample carries a notice of the shape when it changes
(`Harness._station_notices`, `crews.shape_words`). The desk keys such a seat by the ship
and the station (`seat_key`), every call carrying `ship`; the pace rule, the unattended
check, the desk's listing and `--lockstep` walk every ship's stations
(`harness.all_agents`); the brief's head says her voyage, her ship and her people from her
own World. A fake proves it (`tests/test_crews.py`, truth 89); a model is the owner's run.
Left undone: the player at `--seat captain --ship` (the drivers' centre, chart and prompt
follow the player's ship; the observed world is M7b's), and a save of such a game replays
the parent's stations only (a checkpoint carries the station on the other ship whole).

### 21. The regatta harness (`tools/regatta.py` new; `data/regatta/*.yaml` new; `tests/test_regatta.py`)

The proposal's §7.5: a fixed seed, a fixed course, a set of agents sailing it, and a score.
A course is a scenario with a start, a finish line (a place and a radius) and a time
limit, and may have marks to round; the first courses are the 5b passage (Ushant to
Falmouth), the merchant passage's crossing, and the voyage to Madeira (§26) when the chart
reaches it. The agents are the rules-based captain, a fake with a script, a local model
through its runner, a hosted model through the API door, and a human replay (a save's
journal). The score is elapsed time to the line, with damage, grounding, the crew's fatigue
and the purse as columns. The harness runs the course under each agent at lockstep,
writes a table and a log per run under `docs/playtests/regatta/<date>/`, and refuses to
run a model whose consent is not on record. It is the owner's tool for tuning the physics
for honesty and the documentation for the models, and it is the first competitive mode.

**As built (package 44, 2026-10-16; `tools/regatta.py`, `data/regatta/*.yaml`,
`docs/agents/Harness.md` section 18).** A course file names its scenario (the ship, the
seed, the time, the pinned weather, the people, the ports and the other sail), leaves out
what is the scenario's own captain (its book and its first orders), and says what every
agent is given at the gun (`start_orders`, plain sail; `standing_orders`, none on the first
courses), the start where it moves it (`start`: a time, a position, a heading, a speed;
`ship`, or `--ship` for one run, another ship file on the same course), the finish (a chart
feature or a position, and a radius), the limit and the marks. A mark
is rounded when her true track crosses the line laid from it to seaward (`ray_deg` for
`ray_nm`), so a ship that cuts inside it has not rounded it; the finish is hers when her
true position is within the radius with every mark rounded in order. The judge
(`regatta.Judge`) reads the truth tick by tick and nothing of it reaches an agent. The
first three courses: `ushant-to-falmouth` (the 5b passage's frigate to Falmouth's outer
road, a mile), `falmouth-to-bertheaume` (the merchant passage's schooner from off
Falmouth, its business and its Goulet left out, to three miles about the road of
Bertheaume, which takes in the Goulet's mouth the pilot's track passes) and
`falmouth-to-funchal` (the schooner of the voyage for Corunna to Funchal road on the whole
chart, Ushant and Cape Finisterre each left to larboard). **The agents**: `rules`, the
rules-based captain on the course's `intent` with nobody seated; `fake`, the scripted
captain at the captain's station (`fake.captain_on_the_course`: the course's orders at the
gun and at each glass, `{point}` the trim for the point of sail she is on), sampled every
glass and on the notable and urgent lines in lockstep, answering within the tick; `local`
and `api`, a model at the captain's station through the local runner or the API door,
the game hosted by the regatta (the browser game's app served to the door in the same
process, as the doors' tests serve it) and the door run beside it with its own flags
after `--`, the clock held at the gun until the station is taken and while the door has
the floor after (`--lockstep`'s rule, run as fast as the machine allows between), the
station stood down by the owner's sentence when the course is run; `replay`, a human's
save of the course (begun from `--start-save`, the course at the gun) replayed by its
journal and judged as it sails (`core.replay.replay`'s `on_tick`), a save of another start
refused in words. **Consent**: the regatta's desk takes a model only on a record that
stands (`remote.Desk.on_record_only`): no record, a brief changed since it, a re-ask or a
drill due are refused before the gun in words that say why, with no consent conversation
begun and nothing written; the question is put in a game. **The score** (`regatta.score`):
the elapsed time to the line, or the miles to go at the limit; the marks with their
times; the damage (spars carried away, sails blown out, lines and cables parted, from the
log's kinds); each grounding with its time and words; the crew's fatigue (the company's
mean at the end and the most an hour's mean reached); the purse at the end with its
change; the log's lines and digest. **The records**: each run's log (every line as the
log has it) and row (`<agent>.json`) under `docs/playtests/regatta/<date>/<course>/`, the
date's `table.md` written again from every row, the finishers first by their time; an
agent named by its kind and its door, and a model's name, wherever the log has it, put as
its kind before anything is written, so that no model is named in the repository; the
run's save under `saves/regatta/`, from which it replays to its digest (truth 90). The
first table (the rules-based captain and the scripted captain on the three courses at
seed 7, and the trims by a point of sail judged on the first) is in
`docs/playtests/regatta/2026-10-16/` and the tuning notes (package 44). No model was run.
Tested in `tests/test_regatta.py`: the courses read, the judge's marks and line, a short
course under the two scripted agents with the table and the replay, the model named as
its kind, the local runner and the API door against the fake model server and the fake
Messages server (seated with a record, refused without), a human's game replayed, and,
slow, truth 90 on the first course.

### 22. Parity tests (`tests/test_parity.py` new)

The proposal's fourth principle made a test: the captain's station's observation surface
is the player's (every reading the console answers, the station answers the same, from the
same function), its action surface is the player's (every verb the vocabulary has, the
station may submit, filtered only by the station's authority), and nothing is reachable
by one that is not by the other. A test enumerates both from the registries and fails on
any difference; a second seats a fake captain and the console on the same game and gives
the same orders to the same log.

**As built (package 44, 2026-10-16; `tests/test_parity.py`).** Five enumerations and the
log. (1) **The readings**: every row of the registry (`api.readings.REGISTRY`), a
parametric row with a parameter, asked at the console's prompt and by the captain's
station's `submit_order` at the same tick, gives the same words (`orders.prompt`, the one
function); every row a sample carries is in the `readings` tool with the registry's own
words; the rows it does not carry are listed with their road (a parametric row asked by
name, the sails' states as the tool's `sails`; an absent row refused alike; the pace, the
driver's, asked by name and never carried). (2) **The verbs**: every verb of the
vocabulary passes the captain's station's domain but the driver's (`hold`, `go`, `time`,
`read the standing orders from`, `muster`), which the grammar refuses to the ship from the
console's line and the station alike (the console takes them first as its own commands).
(3) **The console's commands** (its help and the browser's order line): each has the
station's road (`state` the `state` tool; `the sail room`, `the booms` and `standing
orders` through `submit_order`; `log` the `read_log` tool; the stations' sentences through
`submit_order`; `help` the `library` tool) or is the owner's by design (the clock, the
save and the load, reading a book from the disk, `quit`, and a world order, which is the
scenario's, the director's and the owner's and refused to the captain at both). (4) **The
browser's snapshot**: each block names the readings or tools that show the station what it
shows. (5) **The station's tools**: each names the player's counterpart, or why it is the
station's own (the journal, the stand-by, the shelf, the hand-over, the stand-down and the
opt-out). A row, a verb, a command, a block or a tool added without its road fails the
test until it is given one. **The gap found and closed**: `muster`, the watch bill station
by station, which the console printed and the browser answered (45c) and the grammar
refused to a station as a console command; a station's `submit_order('muster')` (and the
vocabulary's other words for it) is answered now from `api.queries.muster_lines`, as the
console prints it, logged by neither (`agents.tools.is_muster`). **The same orders, the
same log** (truth 91): a fake captain at the captain's station of the 5b passage's world
(its book and first orders left out), a console on the same game, gives ten orders one a
sample in lockstep (sail, a reading, the helm, the trim, the muster, a store's question,
an order refused, a standing order, the log, a sail); the console gives the same ten at
the same ticks to a second game of the seed; the logs are the same line for line, but for
whose each order's own line says it was, and the stores' answers, which the console prints
for the one who asked where a station's is its tool's result and the log's line (listed by
design). No other difference was found.

### 23. The director's seat as a hook (`freesail/world/orders.py`; the director itself is M7b)

The world-order channel gains two orders with the director in mind, so that M7b has only to
write the agent: `seat: <model> as captain of <ship> for <budget>` (a model named by its
consent record, seated through a door the owner has opened for the director's use, for a
budget of samples or hours; refused when no record holds a yes, when the owner's grant does
not name that model, or when the budget of seats is spent) and `unseat: <ship>` (a
stand-down with the director's note). The budget is the owner's setting: how many model
seats the director may hold at once and in a voyage. A model seating a model is a kind of
thing the consent brief must say (§15 names it for the re-ask with the rest). Nothing else
of the director is built here.

**As built (package 45c, 2026-10-16).** *A world order not shown as sent* (decision 46):
the channel's line (`world.order`) is for the record only (`core.events.RECORD_ONLY_KINDS`,
`for_the_record`): kept in the log, the save and the digest, left out of every station's
sample, its `read_log`, and the browser's play log and `/api/log`; a scenario file's world
orders the same; a letter sent by world order is seen in no sample before the boat brings it
(`tests/test_agents.py`). *A point of interest* (the owner's note 23): `mark: <description>
at <place or position>`, from a scenario file or the harness, puts a feature of the world
(`World.marks_of_interest`, never the shared chart's) that the lookout sees as a mark is
seen, by day and twilight at a mark's height (`orders.MARK_HEIGHT_M`), its line its
description, where it lies from her head, its bearing and its distance ("A wreck, her masts
showing above the water abeam to larboard, bearing E, distant three miles."); saved and
replayed as every world order is, refused at the captain's prompt (`tests/
test_world_orders.py`).

**As built (package 43, 2026-10-16; `world/orders.py` `_seat`, `_unseat`; `crews.
enforce_budgets`; `ui/console.py` `live_world_order`).** `seat: <the model's exact name>
as captain of <ship> for <n> samples` (or `<n> hours`) is refused in words when no consent
record holds a yes with the drill passed for that model (the game's own records, the
directory the drivers were started with), when the owner's grant does not name it or there
is none (the scenario's `director:` block: `models`, `seats` at once, `seats_in_voyage`),
when the seats at once or in the voyage are spent, when the ship is not on the sea or has
no captain of her own; else the seat is held on the World (`director_seats`, by the ship's
id, with the budget and its tick), her World made in the shape her distance gives, and a
door that comes for that model and that ship is admitted as any door is, the game counting
the budget once a minute and standing the station down, with the reason, when it is spent.
`unseat: <ship>[, <note>]` stands a station held on her down by the director with his note
and gives the seat back. The director's own door and agent are M7b's; the hook assumes no
player's ship where that costs nothing (a bare World refuses in words). **The live world
order** (the owner's interview of 2026-10-15): `world: <order>` at the console's prompt and
in the browser's order box is the owner's order to the world through the channel, journaled
at its tick with the source "the owner", saved and replayed (truth 72); the bare order stays
the captain's grammar's refusal (truth 71). Decision 46 holds: the order's own line is for
the record, as package 45c marks it. **For the consent brief's revision (42b)**: a model
seated as the captain of another ship, a ship beside the player's with her own company and
log, whose orders are hers and whose station keeps across the far-detail switch; and a model
seating a model, the director's seat under the owner's grant and budget, by his word and
never a model's own.

### 24. Truths for 6c (behavioural)

87. A brig promoted within the range sails the same track at full detail as her polar gave
    her at far detail, within the stated tolerance, and demotes to the same plan.
88. With the cap full the pace truth of M5 §30 holds.
89. A fake captain on a promoted brig keeps her plan through the same orders channel, and
    the player's lookout sees her as a sail.
90. The regatta runs the 5b passage under the rules-based captain and a scripted fake and
    scores both; the rules-based captain's run replays to its digest.
91. The parity test finds no reading and no verb on one surface and not the other.

*As built (package 43): 87 in `tests/test_crews.py` (the brig promoted within four miles
sails within a mile and a half of the far body's easting over the hour and demotes to the
same plan), 88 the `pace` test there with the cap full against `CREWED_FLOOR_TICKS_S`, 89
the fake captain seated on the brig through the agent API with `ship`, kept across the
switch; the far-detail captain's trials in `test_captain_trials.py` and `test_brains.py`
(the two captains' states read from the brain's history and the log); the seat hook and the
live world order in `test_seat_hook.py`. As built (package 44): 90 in `tests/test_regatta.py` (the first course under the rules-based captain and the scripted captain, both scored, the rules-based captain finishing within the limit and his run replaying to its digest at the line), 91 in `tests/test_parity.py` (the enumeration of both surfaces, and the fake captain and the console giving the same orders to the same log).*

### 25. Gate 6c (outline)

The owner's run: the cruise with the *Palinure* promoted and her rules-based captain
evading; a model captain of the brig under his compression; the regatta on the 5b passage
with three agents and the table read; the Madeira course if the chart is there.

---

## 26. The chart line: the voyage to Madeira

The owner's chart goal for this milestone (2026-10-09): a voyage with few or no marks, from
where we are to Madeira, with the French and Iberian coasts and the logical ports, and the
Channel east to about one degree west. The study `docs/design/ChartData.md` (C) planned
for it: a region is tiles at levels 2 and 3 and a features file, the Atlantic tier at
level 1 comes from GEBCO with no new code, and "adding a region later is adding tiles and
a features file, nothing else". One engine limit stands in the way: the runtime holds one
region, named by the scenario, so a passage cannot cross from one region to the next. The
line is therefore one Fable package first and five Opus blocks after, each block a region
on the pattern of 35b (Roscoff's patch from Bellin, the port file, the tiles rebuilt).

**The stitching (Fable).** The chart becomes the whole manifest and not one region: a
query asks the finest level that has a tile under the point, across every region, and
falls back to the corridor at level 1 and the world at level 0; the features of every
region are loaded and indexed together; the scenario names a chart (`chart: atlantic-east`)
or nothing, and `region:` is kept as a synonym for one; the lookout, the dangers, the
shaped course and the tide's gauges work across a region's edge without a seam (the tide's
streams by area and the gauges by nearest, as now, over a larger table); the weather's
climatology gains boxes (W §5: the Channel box today; Biscay, the Portuguese coast and the
trades off Madeira as three more, each PROVISIONAL from the same sources' kind until the
owner has a printed table), and a scenario's weather is seeded from the box she is in,
blending at the edges; the **corridor** at level 1, 30" cells from 51°N to 32°N and 20°W to
1°W, is built from GEBCO and committed (about 2,300 by 2,300 cells, some 11 MB raw, half
that compressed: C §5.3's arithmetic), since a clone must play the voyage; the world at
level 0 stays fetched. The fingerprint of the rules takes the new files as it takes the
rest. The far-detail ships' plans and the pilots' stations are per port and need nothing
new. The package also writes the recipe form the blocks fill (`REGIONS` in
`tools/build_charts.py` with a region's harbour groups) and the checks a block must pass
(the allowed-licence test, the shore swept for GEBCO's fill, M5 §33 item 16).

**As built (package 38, 2026-10-09).** The manifest gained `charts:` (`atlantic-east`:
the regions it holds, in the order their features are indexed and their coasts drawn,
and the corridor under them) and `corridors:` (`atlantic-corridor`, level 1 from
GEBCO_2025's area extract over 32 N to 51 N and 20 W to 1 W, 30 tiles of 5.9 MB
compressed with their distance field, committed under `tiles/1/atlantic-corridor/`,
the one level-1 folder `.gitignore` lets through; the source, the licence, the
extract's checksum and each tile's recorded). `load_chart` takes a chart's name or, as
before, a region's, which is a chart of that region alone with its own levels and
bounds, so that every scenario of the Channel reads what it read; the corridor is a
named chart's. A query asks the finest level with a tile under the point, falls back to
the corridor at level 1 and the world at level 0 where built, and answers None beyond
them (a corridor tile reaches past its fetch box; its empty cells answer nothing); the
features of every region are indexed together, an id given twice an error in words;
`contains`, `bounds` and `bounds_words` are the whole's (the corridor's envelope).
**The seam** (measured off Penmarch, where the Channel region's tiles end at 47.81 N):
the depth steps 1.3 m in seventy (EMODnet at LAT against GEBCO at mean sea level: the
two sources' own difference, and the corridor's datum is the level's, mean sea level,
as the brief had it), the shore's distance steps a corridor cell and a quarter (its
grain), no danger is lost, the shore is hailed once; the field's own read
(`coast_distance`) falls through to the corridor where a region's tiles end within the
distance it gives and not between a harbour patch and its region, and the coast's
trend prefers a region's level to the corridor's, so a Channel scenario on the whole
chart reads the Channel scenario's breeze. **The lookout's honesty**: where the finest
level's cell is wider than `lookout.COARSE_CELL_M` (300 m; the corridor's is 930) the
shore is "the land" and never "the land about" a point, no rock is named (the corridor
has no features), and the line's data says the level's `use`. The scenario file says
`chart: atlantic-east` or `region:` or both, the chart winning. **The weather's boxes**:
`climatology.yaml` is `boxes:` with `bounds` (the Channel's, package 30's table under
its own name and every figure as it was; Biscay, the Portuguese coast with the summer
northerlies and the sea off Madeira with the north-east trade, PROVISIONAL and judgement
in every row, each row's `note` saying so), a scenario seeded from the box she starts
in (`Weather(box=...)`, the default on the plane), located once a minute; the stated
simple rule at an edge: the systems in play are kept (centres in the plane), the next
draw comes from the box she is in, and the background and the gradient move from the
one box's to the other's over `BOX_BLEND_H` (six hours); the draws are made about a
centre that steps with her by `CENTRE_STEP_KM` (500 km), which no scenario of the
Channel reaches. **The tide**: the gauges within `interpolation.reach_nm` (400 miles,
more than the Channel's region is from Dover, so every Channel position blends the
eleven as pinned) are blended, a position beyond the reach of every gauge takes the
nearest alone (`TideState.far`) and the master says it ("so far from any place of the
table the tide here may differ by hours", beyond `FAR_PLACE_NM`); `streams.yaml`'s areas
carry `chart:`, an area with no polygon reaches its `bounds:` and no farther, and
beyond every area the stream is nought (`NO_STREAM`). **The recipe form** is the
comment over `REGIONS` (`sources` added), `CORRIDORS` and `CHARTS` beside it; `--region`
and `--corridor` build one and carry every other entry and the sources' earlier fetches
over; `--check` prints the five checks of `docs/dev/ChartBlocks.md` and the build adds
the shore's sweep for GEBCO's fill. The ships' plans and the pilots' stations needed
nothing: a port file is read by its port, whichever region holds it. The recorded
passages and the gate's day replay to their digests (`tests/test_known_truths.py`);
the figures are in `docs/dev/TuningNotes.md`.

**The blocks (Opus, one package each, in the order the voyage sails them):**

1. **The Channel east** (`channel-mid`, about 49°N to 51°N, 4°W to 1°W): Dartmouth and
   Torbay, Portland and Weymouth; Guernsey and St Peter Port, Jersey and St Aubin's,
   Alderney and the Race; St Malo and Morlaix. The period data: Mackenzie's Hurd sheets for
   the English side, Bellin's Petit Atlas for the French and the islands, Faden 1793 and the
   Channel pilots for the directions; the lights of 1805 dated (the Casquets, Portland).
   Nations: the islands British, St Malo and Morlaix hostile to a King's ship.
   **As built (package 39a, 2026-10-09).** `channel-mid`, 48.5 to 51 N and 3 to 1 W,
   abutting channel-west at 3 W (the south lowered to take St Malo): 35 level-2 tiles and
   44 level-3 tiles in six harbour patches (Dartmouth and Torbay, Portland and Weymouth,
   Guernsey, Jersey, Alderney, St Malo), about 9 MB with the coast; the seven tiles of the
   seam's column are channel-west's and were neither written again nor listed (the tool's
   seam rule, `tiles another region lists: 7 kept`), and nothing of channel-west's
   changed; GEBCO's fill under the tiles raised to the chart's datum by the world's mean
   level (`fill_to_chart_datum`), which St Malo's 6.8 m wants. 123 features from Faden
   1793, White 1835 and Imray 1874, the lights dated from Trinity House's and the French
   encyclopaedia's pages (1805 sees the Casquets, Portland's two, the Needles' cliff-top
   light, Hurst's first, Barfleur and Fréhel); Dartmouth and Torbay, in channel-west's
   bounds where it has no level-3 tile, are the block's patch and marks; Morlaix's marks in
   channel-west's features file (its index not rebuilt: the lead's decision). Two patches:
   St Malo's road from Bellin's 'St Malo et environs' (1764) at full resolution, the
   Dart's channel from Imray's depths; the islands' and the English harbours' patches left
   (Bellin's island sheets are at four leagues to the scale, Mackenzie's not found), their
   ports `datum: unverified`. Eight port files (Dartmouth, Torbay, Weymouth with Portland
   Road, St Peter Port, St Helier, Alderney, St Malo, Morlaix). The tide: TICON's file has
   no gauge at St Peter Port, Dartmouth or Portland; Bournemouth and Portsmouth read and
   held (a twelfth gauge moves every Channel position's blend); the Race, the Swinge, the
   two Russels, the Déroute and Portland Race as stream areas, the directions' limits to
   1 W, Moore's table five places more. The scenario `channel-east.yaml`, the frigate from
   Torbay to Guernsey through the Race on the whole chart; figures in
   `docs/dev/TuningNotes.md`.
2. **Biscay north** (`biscay-north`, about 46°N to 48°N, 5°W to 1°W): the Raz de Sein and
   the Penmarks, Lorient and Port Louis, Belle Île and Quiberon, the Loire's mouth to
   Paimboeuf, the Pertuis, La Rochelle and Rochefort with the Basque Roads (where the
   cruise's enemy is "reported out of Rochefort"). The Neptune François and Bellin for the
   sheets; the French pilots for the directions. Hostile throughout.
   **As built (package 39b, 2026-10-09).** `biscay-north`, 45.9 N to 48 N and 5 W to
   0.9 W (the south and the east lowered a tenth so that Rochefort lies within, the tiles
   the same), abutting `channel-west` at 48 N: 55 level-2 tiles and 37 level-3 in six
   harbour groups, 12.0 MB with its coast and features, committed; the five tiles that
   straddle 48 N are the Channel's (the seam rule, `tiles_listed_elsewhere`, printed by
   `--check`: "tiles another region lists: 5 kept") and no file the Channel lists
   changed. 100 marks from Faden 1793 (the Penmarks to the Pertuis and Rochefort), the
   lights of 1805 the Baleines and Chassiron, those of the 1830s dated out; the Raz de
   Sein's ten marks in `channel-west.yaml`, its bounds' (its index rebuilt from the file
   for them and Morlaix's at the merge with 39a, no tile or coast touched). One period patch, the road of Aix from Bellin's
   sheet of 1764 (five brasses where the modern grid has silted to under three metres,
   the datum the RAM's 1.00 m); five port files (L'Orient, Palais, Paimboeuf, La
   Rochelle, Rochefort), French, hostile to a King's ship and open to a neutral. The
   tide: TICON's nine gauges of the block read and **held** out of the blend (a gauge
   within the 400 miles' reach moves the Channel's tide: the engine wants a gauge's own
   water, the lead's decision), so the world's tide over the block is still the eleven's
   blend, two hours late at Aix; six stream areas (the Raz before the Iroise, the
   islands' passages, the Loire's mouth, the two Pertuis, the road of Aix, the open bay)
   with the directions' statements and their limits widened to 45.9 N and 0.9 W; ten
   places of Faden's in the epitome. The weather: Biscay's box stays PROVISIONAL (no
   printed table read). The scenario `biscay-north.yaml`: the cutter from the road of
   Groix to the Bay of Quiberon by the Teignouse, at anchor in ten fathoms and a half
   at 13:11. The recorded passages replay to their digests. The figures are in
   `docs/dev/TuningNotes.md`.
3. **Biscay south and Galicia** (`biscay-south`, about 43°N to 46°N, 9°W to 1°W): the
   Gironde to Bordeaux's river mouth (the river itself is M8's), Santander, Ferrol and
   Corunna, Vigo. Tofiño's *Atlas Marítimo de España* of 1789 (public domain; the scans at
   the national libraries, **unverified** which are at full resolution) for the Spanish
   sheets; the *Derrotero* of Tofiño for the directions. Spain at war with Britain in
   June 1805: hostile to a King's ship, open to a neutral.
   **As built (package 39c, 2026-10-10).** `biscay-south`, 42.0 N to 45.9 N and 9.33 W
   to 0.9 W, abutting `biscay-north` at 45.9 N and the Portuguese block at 42.0 N (the
   west moved from the brief's 9.0 W to the tile column's edge so that Finisterre,
   Touriñán and Villano lie within, the tiles the same): 129 level-2 tiles and 30 level-3
   in seven harbour groups (Royan and Verdon, Santander, Gijón, Ferrol, Corunna, Vigo,
   Bayona), about 19.3 MB with its coast and features, committed; the ten tiles of the
   northern row that Biscay north lists are its and the two of the southern row that
   Portugal lists are Portugal's (the seam rule, "tiles another region lists: 12 kept"),
   and the 59 tiles with no water at the datum (Castile, León, the Landes) are computed
   and not written (`skip_dry_tiles`, package 39d's key); no file another region lists
   changed. GEBCO's fill raised to the datum by the French gauges' mean level, 2.5 m
   (`fill_mean_level_m`). 136 marks from
   Tofiño's *Derrotero* of 1789 (the Atlantic volume, read whole for the coast from the
   river of Bayonne to Cabo Prior and from Cabo Prior to the Minho) and Faden 1793 for
   the Gironde and Arcachon; the lights of 1805 the Tower of Cordouan, the Tower of
   Hercules and the lanthorn of St Sebastian on Igueldo, those of 1839 to 1854 (Cape
   Mayor, the Estaca, Machichaco, Peñas, Finisterre, Villano) dated out from the
   Lighthouse Directory; four small isles the grid has as water (Santa Clara, Mouro,
   Santa Marina, the Estelas) given as rocks of their height and extent. No period patch:
   Tofiño's plans of Ferrol and Santander were read at full resolution from his *Atlas
   Marítimo* of 1789, but no table of the low water of springs above the Spanish chart's
   datum was reached, and the how-to makes no patch without it; the port files say
   `datum: unverified`. Five port files (Royan with the roads of Verdon and Royan,
   Santander, Ferrol, Corunna, Vigo with the road under the Isles of Bayona), Spain's
   hostile to a King's ship and open to a neutral, Royan France's. The tide: TICON's
   eleven gauges of the block read and held (four French with the RAM's mean levels,
   seven Spanish with theirs unverified), so the world's tide over Galicia is still the
   Channel's blend, two hours late at Santander; five stream areas (the Gironde's
   passes, Santander's mouth with Tofiño's three-knot ebb, Ferrol's narrows, the Sisarga
   passage with his flood from the west, the open bay over the block's box), the block's
   box among the directions' limits; nine places in the epitome, the Spanish
   ports' "at three in the afternoon". The weather: Biscay's box and the Portuguese
   coast's hold the block; both stay PROVISIONAL (no printed table read). The scenario
   `biscay-south.yaml`: the cutter from the road under the Isles of Bayona round
   Finisterre to Corunna. The recorded passages replay to their digests. The figures
   are in `docs/dev/TuningNotes.md`.
4. **Portugal and Cadiz** (`portugal`, about 36°N to 42°N, 10°W to 6°W): Oporto's bar,
   the Berlings, Lisbon and the Tagus, Cape St Vincent, Cadiz and its bay. Tofiño again
   for the Spanish sheets; the Portuguese coast from the period's English directions
   (Norie, Faden) and Tofiño's Portuguese sheets; Portugal neutral in 1805, Cadiz
   blockaded, which the nations table gains as a state of a port.
   **As built (package 39d, 2026-10-10).** `portugal`, 36.4 to 42 N and 10 to 6 W,
   abutting Biscay south at 42 N and the Strait at 36.4 N (neither built beside it: the
   rows of tiles straddling 42 N and 36.4 N are written by this block and the lead keeps
   one listing at the merge). 68 level-2 tiles of the 140 that meet the bounds (the 72
   all of land, the interior of Portugal and Spain, computed for the field and not
   written: the recipe's `skip_dry_tiles`, the corridor answering there) and 48 level-3
   tiles in six harbour groups (the Douro, the Tagus from Cascais to Lisbon, Setúbal,
   Lagos, Faro, the bay of Cadiz), about 18 MB with the coast and the features; GEBCO's
   fill raised by the coast's own mean level, 2.0 m (`fill_mean_level_m`: the world's over
   a held block is a far gauge's, and raised by Le Conquet's four metres the estuaries
   EMODnet lacks stood above low water). The period source is Tofiño's: his *Derrotero*
   of 1789 for 139 marks from the Minho to the bay of Cadiz (his frigate's survey of the
   Portuguese coast with Pimentel's directions quoted, the King's pilots' instruction for
   Cadiz), his *Plano del Puerto de Cadiz* at full resolution for the one patch, the inner
   bay given back its 1805 water where the modern grid has the free-trade zone and the
   shipyard of Matagorda (the channel of Puntales at 4 2/6 brazas; the datum low water of
   springs, 0.40 m above LAT by REDMAR's Huelva, whose tide is Cadiz's to a centimetre; the
   new unit `brazas`); the English directions were looked for and not found in the
   period's (the *Oriental Navigator* has no Lisbon). The lights of 1805: the Senhora da
   Luz, the Rock, the Guide, São Julião, the Bugio, Carvoeiro and Espichel, the convent's
   on Cape St Vincent (whether it burned in 1805 unverified) and San Sebastián's; the
   Berlenga's (1842) and the tower of St Vincent (1846) not yet. Five port files: Oporto,
   Lisbon, Setúbal and Lagos, Portuguese and neutral, open to all; Cadiz, Spain's and
   blockaded. The tide: TICON has Cascais, Lagos, Huelva, Bonanza and Cadiz (none at
   Leixões, Lisbon or Setúbal), read and held (they lie beyond every Channel position's
   reach, so blending them would move no recorded passage: the lead's decision with the
   other blocks'), and the world's tide over the block is Le Conquet's alone, far, twice
   the range and late; six stream areas (the bars of the Douro, the Tagus and the Sado,
   the river before Lisbon, the bay of Cadiz, the open coast); the directions' limits are
   a list of boxes, the block its own, and the open Channel's statement keeps to its own
   bounds (`tide.Directions.boxes`, `BookStream.bounds`); Tofiño's hours at Lisbon, Cadiz,
   San Lucar and Ayamonte in the better epitome. The weather: the Portuguese coast's box
   stays PROVISIONAL (no printed table read). The scenario `portugal.yaml`: the American
   topsail schooner from the road off the bar of Oporto down the coast before the
   northerly, through the Berlings' passage and over the bar of Lisbon to the road of
   Belém; its run is in `docs/dev/TuningNotes.md`.
   **A port's state** (package 39d; `freesail/world/ports.py`, `freesail/world/nations.py`).
   What was built: a port file says `state: open` (the default) or `state: blockaded`
   with `blockade:` (`by`, the blockaders' nation, required; `station`, where their ships
   keep it; `since`; `source`), and a scenario's `ports:` entry lays a blockade or lifts
   one (`state: open`); `Nations.stance` takes the blockaders and makes the port
   **closed to every nation at war with them**, its own nation's ships and its allies'
   among them, the table's to the rest (a King's ship finds Cadiz hostile as any Spanish
   port, a neutral neutral); a closed-by-blockade port's pilot hails his refusal in the
   blockade's words ("Cadiz is blockaded by the British squadron; no pilot will take the
   Spaniards in past their ships"), and its trade, yard and hands are shut as any closed
   port's; `the port` says "blockaded by the British"; `Ports.blockades()` lists each
   blockaded port with its blockaders and their station, and `Ports.watched_by` names
   them: **the one place 6c's world's business reads** to put the squadron on its
   station. What was left to 6c and milestone 7: the squadron's ships themselves (no
   ship is drawn or moved by a blockade), the stopping and searching of a neutral and
   the turning away of one bound in (the law of blockade of the period, which closed a
   declared blockade to neutrals too), prizes and the prize court, a blockade raised or
   laid by the news of the war.
5. **Madeira** (`madeira`, about 32°N to 33.5°N, 17.5°W to 16°W): Funchal and its open
   road, Porto Santo, the Desertas; the island's lights and marks as 1805 had them; the
   Portuguese trades in the climatology; the voyage's end as an anchorage in a road with a
   swell. The period sources are thinner (**unverified**: a plan of Funchal Road in the
   English pilots of the 1790s; the Admiralty's survey is later), so the block says what
   it rests on, as 35b did.
   **As built (package 39e, 2026-10-10), with the Western Islands of decision 44.** Two
   regions alone in the ocean, no tile of theirs another's: `madeira`, 32 to 33.5 N and
   17.5 to 16 W, 25 level-2 tiles and 5 level-3 (Funchal, Porto Santo), 3.4 MB; and
   `azores`, 36.5 to 40 N and 31.5 to 24.5 W, 153 level-2 tiles and 7 level-3 (Angra,
   Ponta Delgada, Horta and the Fayal channel), 40.5 MB, most of it open sea (131 tiles
   with no land within three miles; a rule writing only the tiles near land would save
   30 MB once the corridor reaches them: the lead's). Both committed after the coast's
   blocks in `atlantic-east`, GEBCO's fill raised by the world's mean level. 28 marks of
   Madeira from the Oriental Navigator of 1801 (Howe's sketch of 1787 under it) and Norie
   1805, 59 of the islands from Tofiño's *Derrotero* of 1789, every light dated after
   1805 (Madeira's first the Ponta de São Lourenço's of 1870, the Azores' the Arnel's of
   1876); the Formigas, the Cabras and three more islets are water in EMODnet's grid and
   stand as the features' alone. No period plan was read for a road (Tofiño names his
   plans of Angra and of Fayal; not found), so no override and every port `datum:
   unverified`. Five port files (Funchal, Porto Santo, Angra, Ponta Delgada, Fayal),
   Portuguese and neutral to all. The tide: TICON's five gauges of the islands read and
   held (no mean level read; they lie beyond the reach of every Channel position, so
   their blending is the lead's to order once they have one); Norie's Table XLI of 1805
   read from the page images for Funchal (12h 4m, 7 feet), Angra Bay and Fayal Road;
   Tofiño's stream between Fayal and Pico, in a box of the directions' limits of its
   own (`book_limits`, package 39d's list of boxes), where the open Channel's statement,
   of its own bounds, does not reach. The
   weather: an Azores box, PROVISIONAL and judgement. **The lookout at a peak's height**:
   a feature taller than `chart.SEARCH_HEIGHT_M` (300 m) is looked for wherever she is,
   and in the clearest weather seen to its own geographic horizon
   (`chart.CLEAR_VISIBILITY_NM`): the Peak of Pico from 113 miles at a frigate's
   masthead; no feature of the Channel is so tall. **The corridor widened to 32 W** in the
   tool's recipe and built from a fresh GEBCO extract (48 tiles): every one of its 30
   existing tiles changes with it (the old west column's empty strip filled, the field
   where the Azores are the nearest land, the half-metre ties of a new sampling origin),
   which no pinned scenario reads; the rebuild is held uncommitted for the owner's word,
   and the chart's tiles are written from now on so that the same arrays give the same
   bytes (`save_tile`). Two scenarios: the schooner from Funchal Road to Porto Santo and
   back (`madeira.yaml`), the frigate from Funchal to Angra (`azores.yaml`, sailed on the
   widened corridor in the working tree); figures in `docs/dev/TuningNotes.md`.
6. **The Strait** (`strait`, about 35.5°N to 36.5°N, 6.5°W to 5°W; the owner's ruling 4,
   with the Mediterranean to come): Tarifa and the Strait's streams, Gibraltar and its
   bay, Ceuta, Tangier and the African shore between, Cape Spartel's light. Tofiño for
   the Spanish side; the period's English directions for the Strait's currents (the
   constant inset and the tides over it, which the tide model takes as a stream by area);
   Gibraltar British, Ceuta Spanish, Tangier Moorish (the nations table gains Morocco).
   Built last, as the door to the Mediterranean's own chart line.
   **As built (package 39f, 2026-10-10).** `strait`, 35.5 N to 36.4 N and 6.5 W to 5.0 W,
   abutting `portugal` (package 39d, built beside it and merged first) at 36.4 N: Cadiz and
   its bay are that block's, Sancti Petri, Cape Roche, Conil and Cape Trafalgar this one's.
   Twelve level-2 tiles of the fifteen that meet the bounds (the two of the row from 36.29
   N west of 5.92 W are `portugal`'s by the seam rule, rebuilt against the merged
   manifest; one, the hills of Medina, all land, `skip_dry_tiles`) and fourteen level-3 in
   four harbour groups (the Bay of Gibraltar and Algeciras, Tarifa, Ceuta, Tangier), 4.0 MB
   with the coast and the features, committed; GEBCO's fill raised by the world's mean
   level (the block's own, `fill_mean_level_m`, sank Tarifa's island while the world's
   tide there is Le Conquet's). 100 marks from Tofiño's *Derrotero* of the Mediterranean
   (1787) and of the Atlantic (1789; Sancti Petri to Cape Trafalgar, pp. 121 to 130) and
   Purdy 1826, their places on Tofiño's bearings where the grid does not resolve them (the
   Cabezos, the Pearl, the Aceytera, the Marrajotes, the Laja de Plaste, the Juan Vela); **no light of 1805** in the block, every
   light dated later (Tarifa's first recorded in 1826, Europa's of 1841, the Almina's of
   1855, Trafalgar's of 1860, Spartel's of 1864, Carnero's of 1874). One period patch:
   the water about the Green Island before Algeciras from Tofiño's plan of the bay (1786),
   where the modern port's fill stands, in brazas of two Castilian varas (a unit the tool
   gained), the datum low water judged 0.3 m above LAT from TICON's constants. Five port
   files (Gibraltar British; Algeciras, Tarifa and Ceuta Spanish, hostile to a King's ship
   and open to a neutral; Tangier Moorish); the nations table gains **Morocco**, at peace
   with every nation in June 1805, so a Moorish port is neutral to all and open to its own,
   each relation with its source or judgement (`relations:`, read by nothing yet). **The
   tide**: TICON's Ceuta, Tarifa, Algeciras and Gibraltar read and held (none at Tangier),
   so the world's tide over the Strait is Le Conquet's alone, marked far (an M2 of 2.0 m
   where Gibraltar's is 0.31, two hours late); they lie beyond the reach of every Channel
   and Biscay north position, so blending them would move no recorded passage (the lead's
   decision). **The constant inset** is a stream by area added to the tidal stream: an
   area's `current:` (`toward_deg`, `kn`) in `streams.yaml`, added as a velocity to the
   area's tide in `Tide.at` (`StreamArea.current_kn`), and its `book:`'s `current:` (a point
   and a rate), which the master works into his account as one more course and names in
   his tide's words (`BookStream.current_kn`, `BookTide.current_words`); an area naming none
   has none, so no stream elsewhere moved. The middle of the Strait sets two knots east under
   a tide of two and a half at springs, the eastern mouth a knot and a half, the western
   approach half a knot; the shores, the bay and Tangier's water the tide alone, the flood
   west on the rising water (Tofiño 1787, p. 8). The directions reach the Strait by its own
   box in `book_limits` (package 39d's list form), the block's bounds. Four places of the epitome
   (Norie's: Cape Trafalgar, Tarifa, Gibraltar, Tangier; Moore's: Gibraltar). The weather:
   the Portuguese coast's box holds the block north of 36 N; south of it (and on the
   Moroccan coast west to 9 W) no box does, and the nearest, Portugal's, answers by package
   38's rule; nothing changed, the Strait's Levanter and Poniente a box of their own for a
   printed table. The scenario `strait.yaml`: the
   frigate from five miles south-west of Cape Trafalgar (not Cadiz bay, `portugal`'s) through
   the Strait with the inset (the brief's "against" read as the passage out has it) to
   Gibraltar road, at anchor at 12:52 in six fathoms off the Old Mole. The figures are in `docs/dev/TuningNotes.md`.
   **As built (package 79b, 2026-10-29), the Channel's east block of milestone 7's line.**
   `channel-east`, 49 to 51.5 N and 1 W to 2.5 E, abutting `channel-mid` at 1 W: 57
   level-2 tiles (the seam's column of six channel-mid's, kept) and 73 level-3 in eight
   harbour patches (Spithead and Poole in channel-mid's water where it lists no level-3
   tile, the Downs, Dover, the Havre, Boulogne, Calais, Dunkirk), 13.2 MB with the coast and
   the features, every tile written (no corridor east of 1 W); 137 marks from Faden 1793,
   Moore 1799, Norie 1805, White 1835 and Imray 1874, the lights dated by Norie 1805's own
   list (1805 sees the Forelands', Dungeness's, the Owers' and the North Goodwin's floating
   lights, Cape la Heve's two, Lailly's, Dieppe's and St Valery's, Dunkirk's fanal and
   Boulogne's lanthorn; not the Nab, 1812, nor Calais, Gris Nez or Gravelines); no patch,
   no sheet having been read with its datum. Eight port files (Portsmouth with the King's
   yard, Poole, the Downs, Dover; the Havre, Boulogne, Calais and Dunkirk French and
   hostile). The tide: Newhaven, Le Havre, Dieppe, Boulogne, Calais and Dunkirk read and
   held (the world's range over the block is the eleven's blend, a fifth of Newhaven's and
   Dieppe's own: the lead's decision); eight stream areas, the Looe's rates Mackenzie's;
   Norie 1805's Table XLI for 27 places. The Channel's weather box to 2.5 E. The scenario
   `spithead.yaml`: the frigate from the Downs to Spithead by St Helens for the night.
   **As built (package 79c, 2026-10-29), the Mediterranean west of milestone 7's line.** Past
   the brief's 40 MB in one region (57.5 MB), built as two by the lead's ruling:
   `mediterranean-west`, 35 to 40.5 N and 5 W to 0.05 E, abutting `strait` at 5 W (its
   column of three kept), 165 level-2 tiles and the patches of Málaga, Almería, Cartagena
   and Oran, 26.5 MB; and `balearics`, the same rows to 4.5 E, abutting it at 0.05 E (the
   column of fourteen kept `mediterranean-west`'s), 154 level-2 tiles and the patches of
   Palma, Port Mahon, Ivica and Algiers, 30.9 MB; every tile written (no corridor east of
   1 W). 182 marks from Tofiño 1787 with Purdy, Vargas Ponce, Grasset, Michelot, Bérard and
   Smyth, the lights of 1805 three (Málaga's mole, Porto Pí's, Algiers'), the isles the grid
   lacks as rocks of their height, Port Mahon placed by hand by Tofiño's plan of its entry;
   no patch, no sheet having been read with its datum. Eight port files (Málaga, Almería,
   Cartagena with the King of Spain's arsenal, Palma, Ivica, Port Mahon with its arsenal,
   Spain's and hostile; Oran and Algiers, the regency's and neutral) and the regency of
   Algiers a nation of data alone. The tide: nine gauges read and held, their mean levels
   from REDMAR; seven stream areas with no tidal stream and the period's currents; the
   epitome's places with the pilots' foot of rise. The weather: the box `mediterranean-west`,
   its check rows the Admiralty's meteorological tables (1913). The scenario `mahon.yaml`:
   the frigate from Gibraltar road to the mouth of Port Mahon, anchored without the ledges
   through a northerly.
   **As built (package 79d, 2026-10-29), the Gulf of Lion and the Tyrrhenian.** Three
   regions, the Gulf split at the column edge 7.73 E by the lead when its tiles measured
   46 MB: `gulf-of-lion` (40.56 to 44.5 N, 3 to 7.73 E; 120 level-2 and 32 level-3 tiles,
   28.1 MB; Toulon, Marseille, the Hyères road, Villefranche), `ligurian-sea` (41 to 44.5 N,
   7.74 to 11 E; 72 and 32, 20.6 MB; Genoa, Leghorn, Porto Ferrajo, San Fiorenzo, Ajaccio,
   Agincourt Sound; Bastia without a patch) and `tyrrhenian` (38.5 to 42.5 N, 8 to 15.5 E;
   158 and 26, 38.0 MB, its 32 tiles north of 40.99 N and west of 11.15 E the Ligurian
   sea's; Cagliari, Alghero, Civita Vecchia, Gaeta, Naples, Ponza); every tile written; 377
   marks from Michelot 1709 and 1715, Purdy 1826, Norie 1831, Purdy 1840, Lamberti 1844, the
   Derrotero 1849, Smyth 1828 and 1854 and James vol. 3, the islets the grid lacks as rocks,
   the lights dated so that 1805 sees the fanals of Cette, Port-Vendres, Marseille, Genoa,
   Leghorn, Civita Vecchia, Anzio and Naples and none of the 1830s and 1840s; no patch, no
   sheet read with its datum. Sixteen port files (the French coast, Corsica and Elba hostile;
   Genoa the Ligurian Republic's and then France's by a dated nation; Leghorn, the
   Maddalena, Cagliari, Alghero, Civita Vecchia, Gaeta and Naples neutral); the nations
   `sardinia`, `naples`, `etruria`, `liguria` and `papal-state` as data. The tide: 24 TICON
   gauges read and held; current-only stream areas (the Riviera's and Provence's westward
   set, Bonifacio's, the Roman coast's); Smyth 1854's tide-hours for Toulon, Spezia and
   Naples. Two weather boxes, `gulf-of-lion` (Marseille's table, the mistral's lows) and
   `tyrrhenian` (Naples' table). The scenario `agincourt-sound.yaml`: the frigate from the
   Maddalena to look into Toulon and back.
   Figures in `docs/dev/TuningNotes.md`.
   **As built (package 101, 2026-11-10), the Catalan coast.** The hole the chart had north of
   `balearics` (40.56 N) and west of `gulf-of-lion`'s first tile column (2.61 E) closed by
   one region, `catalan-coast` (40.56 to 41.9 N, 0.3 to 3 E, abutting both): 24 level-2 tiles
   written and the Gulf's column of 4 kept by the seam rule, 46 level-3 tiles (Barcelona,
   Tarragona with Salou, and the Alfaques over the Ebro's delta, whose land GEBCO lays under
   mean sea level and which keeps the eleven's raise by package 93's rule), 6.07 MB with the
   coast and the features; 45 marks from Tofiño 1787 with Michelot, Purdy, Norie and Smyth,
   and twelve each for Rosas and Palamós (`gulf-of-lion`) and Valencia and Alicante
   (`mediterranean-west`) by the features files and their indexes alone; Barcelona's lantern
   lit in 1805, its new mole's (1823) and Tarragona's mole lantern (1826) dated after; no
   patch from a sheet, the modern ports and delta the grid's. Seven port files, Spain's and
   hostile in 1805, Barcelona, Rosas, Tarragona and Valencia France's by dated nations for the
   French holding. The tide: Barcelona's gauge (TICON, REDMAR's level); the coast's
   south-westerly set as a current. The weather box `catalan-coast` from Barcelona's table
   (Admiralty 1913, p. 726). The scenario `tarragona.yaml`: the frigate from Port Mahon to
   Tarragona's road in May 1809. Figures in `docs/dev/TuningNotes.md`, "Package 101".

Each block (the Strait's included) is a port file per port on 35's machinery, a patch per harbour where a period
sheet can be read, the features file's marks with their sources in the references'
form, the tiles rebuilt, the nations index, the tide's gauges and streams where the
directions give them, a scenario per block that sails its stretch (a free passage, not a
gate's), and the tuning notes' section. The size of each region is the Channel's (about
18 MB committed); six of them and the corridor bring the chart to about 130 MB, the
largest thing in the repository by far. The owner's ruling 5: committed, a price to pay
for now, made more efficient later or accepted.

**The chart whole in play (package 45, 2026-10-11).** A scenario's `region:` is the
region she starts in on the chart that holds it (`chart.chart_holding`: `atlantic-east`
for every region of the line), so every scenario under `data/scenarios/` and every trial
sails the whole chart with no flag; `chart: <region>` names a chart of one region
outright, which only a test does. The browser's block (`queries.chart_block`) carries
every region's coast and features and the chart's envelope (1.7 MB for the whole), the
map culls its coast and features to the view and decimates the coast to the pixel at
small scales (`SeaMap.setChart`, `drawChart`), and the whole chart draws in about twenty
milliseconds on screen and ten to twenty as a picture, the harbour span in three. **The
chart in play, from Falmouth to Funchal road** (the owner's question of 2026-10-11,
answered by reading and one sail): nothing is unmerged. Every port of the eight regions
loads on the whole chart with its pilot, its market and its yard or chandlers; the
Channel's and `channel-mid`'s ports carry the planner's `tracks:` (to sea, from sea, in),
the other blocks' ports none, so a captain approaches Brest by the Goulet's marks but
Corunna, Lisbon or Funchal by their outer road and anchorage alone (the planner's rule
for a port without tracks); every port outside the Channel but Cadiz, Gibraltar, Algeciras,
Rochefort and St Malo says `datum: unverified`. The straight line from Falmouth's outer
road to Funchal road (211°, 1,175 miles) is clear by the chart in the captain's hands
once she is off the land (a mark off Falmouth first): the Channel region's tiles to
48 N, the corridor's water across the Bay and down to Madeira with Biscay south's tiles
touched at the Galician corner, no coast nearer than sixty miles, and `bound for
Funchal` from Falmouth is one leg of 1,100 miles after the port's track to sea. The tide
is the Channel's blend to about 45 N and the nearest gauge alone beyond it, marked far
(off Lisbon and at Funchal the master says the tide here may differ by hours); the
weather's boxes are PROVISIONAL from Biscay south. Sailed once: the schooner from off
Falmouth round Ushant into the Bay by the player's own courses
(`data/scenarios/falmouth-to-corunna.yaml`, `shape a course for Corunna via Ushant`): the
point off Ushant passed abeam at 20:58 on the first day, fifteen hours out, the course
shaped for Corunna by the master, the Channel's seam at 48 N and Biscay north's at
45.9 N crossed with nothing odd in the log (the land out of sight, the noons within the
master's doubt, 148 and 119 miles a day as the wind went north and light); sixty hours
brought her to 45° 29' N, 6° 51' W, and the whole passage to Corunna is about four days
at her pace. Found and fixed on the way: a port's name was not a place a course could
be shaped for or a distance asked to where the chart has no town feature named for it
(Corunna, Funchal road), and is now, its road standing for it; the Falmouth pilot's
cutter followed a ship she could not catch a hundred miles to Ushant and hailed her
there, and now goes home beyond twice her cruising ground. Left: the planner routes
nothing (a `via` lays the marks, §4), the blocks' ports want their tracks, and the
regatta's course is still to be sailed whole.

The voyage itself, Falmouth to Funchal, is a course for the regatta (§21) and the first
free passage with no marks for a week: the reckoning by the log and the noon sight alone,
the lunar if the moon serves, the landfall on Porto Santo. It is what the owner asked for.

**As built (package 93, 2026-10-30): the blocks' fill on their own water.** GEBCO's fill
under every block is raised by the world's mean level there (`mean_level_grid` is
`Tide.constants_at` at each cell: the block's own gauges within its bounds, package 94's
taper and seams' gauges, the eleven alone outside every block): `channel-east`,
`biscay-north` (the key taken), `biscay-south` and `portugal` (their fixed
`fill_mean_level_m` taken out), the Strait's column east of 5 W, `mediterranean-west`,
`balearics`, `gulf-of-lion`, `ligurian-sea` and `tyrrhenian` rebuilt, the sources fetched
again; Madeira and the Azores unmoved by the rule and not rebuilt; Agincourt Sound's patch
keeping the eleven's raise until a sheet is read (`fill_raise: eleven`). No recorded
passage moved; the blocks' scenarios sailed again, their figures in
`docs/dev/TuningNotes.md`, package 93; truths 7-305 to 7-309.

---

## 27. Performance

The pace truth of M5 §30 with the full-sim cap filled (§19); the wardroom's three
stations sampled at a glass each under the pace rule at 60x, measured on the build machine;
the chart's queries across regions no slower than within one (C §5.5's figures). *As built
(package 43): the frigate with the cap full, three crewed ships beside her, holds sixty
ticks a second on the build machine (`crews.CREWED_FLOOR_TICKS_S`; measured about 140
quiet), the sixty times the owner plays at; the figures of one to twelve crewed ships are
in the tuning notes.*

**As built, after the gate (the lead, 2026-10-17).** The owner's machine ticks the frigate
alone at 1,111 a second, twelve crewed ships at 95 (`tools/pace.py`, the tuning notes). So
the crewed promotion's budget is a setting and not a constant: `crewed: {cap: N, range_nm:
X}` in a scenario file, `--crewed-cap` and `--crewed-range` on the console and the server
winning over it, the build machine's three and four the defaults, the demotion two miles
beyond the range, a ship in dealings with the player still first; and the compression runs
to 1000 (M4 §20 said 300), the drivers easing to what the tick gives with crewed ships
beside and to 1x while a model's sample is open as before.

**As built, after the gate of milestone 8a (carried fault 443; the owner's word).** Whether a ship
with a station held aboard is kept at full detail however far off (`crewed: {stationed: always}`,
package 84) is a choice of the harbour's settings (`game.crewed.stationed`), of its start's form and
of the scenario maker, and `--crewed-stationed` on the console and the server, as the cap and the
range are; the cap counts her as before.

## 28. Packages (outline; the heavy ones to Fable)

In waves, written for the owner's approval in turn, each launched on his word:

- **38 (Fable): the chart stitched**, the corridor, the climatology's boxes, the recipe
  form for the blocks. First, since the blocks wait on it and the regatta's long course
  wants it.
- **39a to 39f (Opus): the six blocks**, launched as 38 lands, two or three at a time.
- **40 (Fable): the ship's company and the rules-based captain** (§2, §4), with the
  captain's station (§3) and the officer's reckoning (§5); the consent brief's revision
  drafted for the owner, held until 42.
- **40b (Opus): the lessons** (§6) and the officer's own reckoning (§5, truth 80; moved
  from 40 at the owner's word, 2026-10-09); the primer's chapter and the forms table.
- **41 (Fable): the wardroom** (§11, §12), the pace rule, the deck's conversation, the
  master's and the lookout's stations.
- **42 (Opus): the API door and its security pass** (§13); the transcript-driven replay
  (§14) if it proves to be plumbing, else to 41. The consent brief revised once here, with
  40's and 41's changes, and the re-asks the owner's.
- **43 (Fable): the crewed promotion and a model captain of another ship** (§19, §20),
  the far-detail guard, the director's seat hook (§23). The captain's three layers of §4
  (the planner, the state machine, the doctrine files) are 40's; 43 gives them a second
  body.
- **43b (Opus): the lugger and the smack** (§19) from the generator, with the lug sail's
  rules written in the brief by the lead; the world's business (the ports generating
  voyages) with them.
- **44 (Opus): the regatta harness and the parity tests** (§21, §22).

Gate 6a is cut after 40b, 6b after 42, 6c after 44; the chart line's blocks land as they
come and are checked at whichever gate follows.

## 29. What this milestone does not do

Combat and everything after a meeting (the hail, the colours, the private signal, the
prize: M7); the Mediterranean beyond the Strait (its own chart line, after this one); the
director as an agent (M7b: only its seat hook and the budget's setting are
here); the deck view and the tutorial (M8); the Gironde and the Tagus as rivers (M8);
individual hands as people; a model holding the carpenter's, the gunner's or the surgeon's
station (data for them, no brief); the Atlantic west of 20°W and the world beyond the
level-0 picture.

## 30. Open items carried from milestone 5

From M5 §33, as they stand after the fold-in and the K batch: the far-detail leg across the
coast (built in 43); `the port` and `the depth of water` by the captain's means (37j,
landing); the platform difference in the schooner's passages (item 24: the cause open; the
comparison by `ci.yml`'s manual run); a plain `steer` through the wind (the owner's ruling
3, package 37m); the pumps and the well, the carpenter with something to say (M5 I6 item 9: with 40's
people if the owner rules it); the datum offsets at three ports (item 3); the GEBCO fill
swept once (item 16, in 38's checks); the hints and phrasings 37l leaves.
- **The roach of the square sails** (the owner, 2026-10-10, on the aquatint of the Nimble cutter in `docs/references/images/`): the foot of a square topsail was cut with a deep roach, and the viewer's sails show none; the roach should be a variable of the sail model and drawn, for the vessel library (M8) or the viewer's next pass.


## 31. The owner's rulings on the draft (2026-10-09; decision 39)

1. **The owner's place.** Always at the door, so that he may and at times must see and
   act even in a game whose ship he is not aboard; beside that, the player and a model are
   at parity for the roles on ships: any station on any ship or none, a lesser named role
   under a model captain, a passenger on another ship, an officer under another model's
   captain. The player carries the responsibility where things have gone wrong and no
   remedy can be had (§3).
2. **The pace rule** as the default: the clock slows to 1x on any model's sampling, not to
   the model's own pace; lockstep stays a separate option for true control (§12).
3. **A plain `steer` through the wind** tacks or wears her automatically as the ship and
   the course allow; a course given directly into the wind's eye is steered and she is
   taken aback. The lead's refinement, accepted in advance as refinement: the result line
   says what she does ("across the wind's eye from her head; she is put about for it"), so
   that a model captain reading it can countermand, and the three orders that bring her
   to a course (`steer`, `shape a course for`, `give chase`) share one rule. Package 37m,
   Opus, after 37k lands.
4. **Gibraltar and the Strait**: yes, as a sixth block, with the African shore in its
   vicinity, since the Mediterranean is to come (§26).
5. **The chart's size**: committed, a price to pay for now (§26).
6. **The lead's own watch**: withdrawn rather than deferred (the owner, later the same
   day). The lead's first play is at the director's station (M7b), the role it is expected
   to excel in, on a cruise that is not preplanned, as the owner's own playtests were, so
   that it sees the door as it is; taken when the week's Fable usage is near its end. No
   gate waits on it, and gate 5c's officer's watch is not owed.
7. **The API door's credit**: kept for testing the wardroom with Opus 5.5 and Sonnet 5.5,
   the owner at one of the lowliest stations aboard to observe (§17).

**The owner's principles for the rules-based captain and the world's ships** (later the
same day; decision 40) are §4 and §19: functional without being pre-planned; a dynamic
world of ships about their business on any day, reacting by sound game AI; the baseline
stable and detailed enough that nothing goes wacky, so that a director and model captains
plug in to enhance, from no seat at all to every ship seated with a director over the
whole; the small economy now and the loop later; the lugger and the smack this milestone;
the states from the start, engaging empty.
