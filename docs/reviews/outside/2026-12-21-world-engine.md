# Report 6 · World engine refinements and development proposal

- Trunk reviewed `04e70dfffb8937116b3859bcad4cfc1d580f65bb`
- Experimental build `d0b0029bebd2b4caef46059f4f4fa5c3c01d39ac`
- Windows build 26300 · CPython 3.11.16
- Outside reviewer · 2026-12-21 21:17:57 UTC

This is a design proposal for the lead and owner. The first five cases are independently reproducible on both the experimental branch and the indicated trunk. The later sections are proposed changes and playtests. [Report 5](2026-12-21-pending-watch.md) covers the priority of withdrawal during pending waits. Address that before extending waits.

Paths below refer to the experimental commit. Short module paths start under `freesail/`. For trunk, see the line references and [reproduction commands](#reproduction) below.

## Decision in brief

Adopt this rule for new work and for repairs to existing features.

> Describe the action in terms of the people, objects, places and obligations involved. Identify what entitles the actor to perform it. The player can be any of those people, a witness, or absent.

Keep the convenience of “my ship”, “the boat” and “the captain” in speech and at the prompt. Resolve those words in the speaker’s situation when the order is taken. Carry the resolved meaning through execution, interruption, handover, observation and saving. Consult the person looking at the result only when deciding what they can perceive.

This still allows real asymmetries. A captain has powers a visitor lacks. A pilot knows waters a stranger does not. A player can pause and select a viewpoint. The director may have an owner’s mandate to intervene. Each difference has an identifiable cause. The simple review question is **“If I put the same qualified person on the other ship and watch from here, which result should change, and why?”**

### Commission in this order

| Order | Change | Demonstrable return | Estimated reach |
|---|---|---|---|
| 1 | Deliver a letter to its actual destination | Prevent a reproducible wrong delivery and loss of the original | Small, two delivery paths and one destination rule |
| 2 | Resolve who holds the prompt once | Free unoccupied captains while protecting real voices | Small first fix, moderate to unify all callers |
| 3 | Give explicit whereabouts priority over narrative defaults | Prevent a successful order creating a man on the wrong ship | Small if limited to explicit place phrases |
| 4 | Expose existing work estimates to eligible stations | Give officers a reasoned time to look again | Small reading change, behavioural benefit to test |
| 5 | Put the right officer in command of the launch | Restore independent boat handling, including the ability to stop | Moderate, involves movement, orders, relief and restoration |
| 6 | Make orders, messages and watch conditions refer to the right operation | Prevent false success and waiting for a result that cannot occur | Moderate, one action family at a time |
| 7 | Separate person, posting, controller and observer | Preserve identity and responsibility through changes of ship | Incremental, with save migration risk |
| 8 | Use physical boats for ordinary errands | Keep the convenient command and gain a visible, interruptible journey | Substantial, start with one route |
| 9 | Make background activity and persistence independent of the camera | Coherent distant action without paying full cost everywhere | Experimental, benchmark and compare play |
| 10 | Give the director explicit powers of repair and authorship | Bridge missing mechanics without inventing a captain’s decision | Experimental policy plus cross-system changes |

The ranking is engineering judgment. The failures and readings below were observed. No development hours or improvements in win rate have been measured. I would put 1–4 through review independently and make 5 the first substantial gameplay milestone. The configuration experiment in 9 can start immediately. No item requires a wholesale rewrite, new physics, or a change to consent.

## What is already worth keeping

The stations experiment builds on the stable coast. In a separate comparison I ran the same 14 focused cases from `tests/test_pilot_client.py` and `tests/test_station_identity.py` against each version. All 14 failed before the station changes and passed afterwards. Thirteen concern game or station behaviour. One checks the launcher’s invitation only. [Report 4](2026-12-21-stations-trial.md) identifies the component commits.

- The pilot cutter now stores its requesting hull and uses the client’s motion. The three-client fixture found one distinct cutter ID before the changes and three after. This is the pattern to copy for other commissioned journeys. It does not prove which vessel requested a particular historical pilot.
- The trial distinguishes namesakes’ books, remote voices, passenger references and release of particular seats. Keep those fixes. A home plus local identifier is useful while the home remains constant. Treat that as a migration aid for transfers of permanent allegiance.
- The registry, the movement operation, physical hulls, hearing by place, existing work scheduler and local readings are good foundations. The first improvement is usually to make another caller use them consistently.
- Keep the shared clock and deterministic order of operations. Isolate the use of a default hull at the human interface first. Move shared scheduling out of the followed ship’s update only with a demonstrated need and tests for phase order.

## First changes | Existing mechanics with inconsistent outcomes

### 1 · A passing cutter must keep someone else’s letter

**Observed.** In a fresh world the letter named X, identity ship-1. I put the carrier 120 m from the player with X 5,713 m from the cutter. Within 60 simulated seconds the player’s log recorded message.aboard, X had no letter entry and the carrier no longer held the letter. The existing ordinary delivery test still passes. Its route never tests the wrong ship getting within hail first.

**Cause.** In freesail/world/ships.py:2138–2139, delivery to other hulls runs before the general hail. If X is too far away, the letter survives the first pass. Lines 2434–2447 then give any remaining letter to the current ship during a general hail. There is a second hazard at 1231–1241 and 2367–2372. A missing named destination can fall back to the player as if no destination had been supplied.

**Smallest change.** Use one destination lookup for movement and both delivery paths. Distinguish an omitted address, a valid explicit address and an unavailable explicit address. Preserve the historical player-bound interpretation for old unaddressed letters. Record the intended hull at dispatch for new journeys. Keep a named personal addressee separate from the delivery hull. A stranger can hail the cutter without acquiring its mail. A previous hail must never prevent later delivery to the proper vessel.

**Acceptance.** Sail past the player first, then X. One delivery to X and no disclosure of contents to the player. Repeat with the view following X, another ship and the original ship. Save between encounters. Remove X before arrival and require a pending or failed journey with a reason. No silent redirection. A deliberately intercepted letter would require a separate action. Keep normal player mail and sealed personal letters working.

### 2 · One actual prompt, consistent protection of people

**Observed.** A two-ship fixture lists both Captain Bowen and Mr Bradley as held by the one player prompt. The director cannot speak as Bradley but can direct X through him. This happens with no human at X and no model occupying Bradley’s post.

**Smallest change.** In freesail/world/orders.py:3137–3181 treat an implicit prompt as a single world-level fact. Enumerate genuine seated holders on every hull, then add the actual prompt owner once if applicable. Consult that same fact at the direct ship-order check near 1950. Keep separate rules for speech, movement, spending and issuing orders. Initially retain the present meaning of follow.

**Second change.** At 3193–3246 replace global lookups by plain person or station name with checks against the resolved person or a particular post on a particular hull. Check the current binding before carrying out the order. A released session cannot release its successor. A station kept at home during a visit does not put its occupant physically in two places.

**Acceptance.** Two unoccupied captains, then one held remotely, then the player in an officer’s seat. Include identical names, changing the prompt, a visitor, a released model and a reassignment during an outstanding reply. The correct holder stays protected in every case. A refusal identifies the actual duty and ship.

### 3 · Tell the difference between a place and a description

**Observed.** With one actual launch afloat, making a seaman “in the boat” placed him in the parent ship’s cabin. Naming the launch explicitly placed a second seaman on the correct hull, still at a place called cabin. The first failure explains how an apparently successful intervention can leave a message unheard.

**Smallest change.** In freesail/world/orders.py:2357–2465 resolve explicit physical phrases before folding unused text into biography or assigning a trade’s default place. For a boat resolve the appropriate parent, the actual manned hull and a valid spot aboard. Validate that the target supports the selected place. Reuse the same resolution in preview and execution. A description such as “once in the boats at sea” need not become an instruction to move.

**Acceptance.** One reachable boat resolves. With no boat, multiple plausible boats or an impossible spot, name the problem and create nobody. An omitted location preserves the historical default where valid. Report the actual resolved location. Verify the intended listener can hear the new speaker under normal hearing rules. This does not authorize remote speech.

### 4 · Give both audiences the same useful work information

**Observed.** In a reefing fixture the fore course was already being set. Its estimated time remaining changed from 227.8 to 204.1 seconds over 24 ticks, with 12 hands assigned. The entire work_in_hand reading stayed identical. The requested reefs were waiting their turn. Those estimates belong to the ongoing setting work, not the queued reefs.

**Smallest change.** Reuse the runner’s estimate and hands in freesail/evolutions/runner.py:852–867,3171 onward. Project them through freesail/api/readings.py:1696–1746 and agents/tools.py:238. Preserve the existing lists and headings. Add a concise estimate for active work in period language and provide exact internal values for diagnostics. Keep waiting, held and belayed distinct. A nominal duration for a queued job does not predict when it will finish.

**Acceptance.** One job progresses, a second waits for its turn, a third loses hands. Show the reason and any defensible estimate. Estimates may rise when conditions change. Test two ships with the same sail names and the officer going below. Use the existing knowledge filter. Avoid waking anyone or rewriting a long briefing just because a countdown decreased.

### 5 · Restore authority in a manned boat

**Observed.** The trial’s fresh frigate fixture put an officer in his own ship’s launch with the coxswain and oarsmen. The officer had the visitor domain and no devolved command. The filter refused easy all, give way and helm a-lee. A particular instruction can authorize a pull without authorizing the officer to stop the boat later. An independent test should exercise both operations.

**Why it is close.** docs/design/Design-BoatAndPersonAboard.md:57–63 already specifies the distinction. world/boats.py:342–348 records someone taking the boat. world/movement.py:379,435 exempts boat hulls in prompt checks, whereas 1014–1035 and 1136–1164 assign the moving harness a visitor’s domain. A blanket boat exemption would also give the wrong passenger authority. world/reports.py:705 and agents/tools.py:966–1025 already distinguish command from a particular instruction.

**Smallest complete change.** Decide who effectively commands this vessel using its parent, present eligible officers, delegation, fitness and seniority. Apply the decision in the boarding transaction and recompute on departure, incapacity, relief and recovery. Use it for the brief, command log, human prompt, station permissions and director checks. Preserve the original post, personal journal and session. Give the officer the commands of this boat. The parent ship and the vessel alongside retain their own chains of command. Only announce a change when command actually changes.

**Acceptance.** Officer alone with the crew can order oars, stop, turn, hail and come alongside subject to the physical requirements. A passenger and a visitor from a third ship cannot. The captain joins, takes charge and leaves again. One effective commander at each step. Repeat with the officer human-controlled, model-controlled through a test stand-in, and the player watching from the other ship. Save afloat and restore. Hoist in once and verify crew, posts and the folded log. Preserve the freedom to mistake a target or make a poor approach.

## Next changes | Make relationships survive ordinary play

### 6 · Follow an operation through to its outcome

Start with two cases, a hail and a sail evolution. Use the existing event stream and work runner. Assign a distinct operation reference where none exists. A sail type and subject are reusable, so a second order after a cancellation must never satisfy the first order’s wait.

- Record the issuer, acting person if different, applicable duty, subject, resolved target, time and status. The director’s intervention can be private while the in-world attribution remains truthful. Do not put the absent captain’s name to a command.
- Speech has a source, place, medium, intended recipient and real hearers. Build on world/hearing.py:62–175. A sentence spoken to someone out of reach can still be overheard locally. Give the speaker feedback justified by their situation, such as “He is away in the launch” if known. Avoid revealing a hidden recipient or an exact distance the speaker cannot know.
- Work has an accepted order, one or more tasks and an outcome. Completion of a pull order is distinct from reaching a moving target. Station-keeping is a continuing duty with a named reference ship, bearing relative to an agreed frame, separation, tolerance and release condition. A pilot closing a client and a frigate holding line ahead can share targeting without sharing steering behaviour.
- Extend stand-by through agents/tools.py:1385 and the existing event checks in agents/harness.py:1699 onward. Offer a watch on this particular task ending, being interrupted, losing its target or failing to make observable progress. Respect a real sleep, a deliberate wait, urgent events and existing hearing limits. Coalesce repeated unchanged warnings. No polling every simulated minute and no automatic tactical correction.

**First trial.** After a ship begins working sail, let the officer stand by for the task, then cancel it, reissue it and move the officer below. Test which event reaches the officer and when. Compare missed decisions, unnecessary samples and recoveries with the ordinary stand-by. Preserve a long quiet passage without needless interruptions. Introduce a new default only if it helps both cases.

### 7 · Add durable references at the points where current ones break

| Record | Existing foothold | First addition |
|---|---|---|
| Person | world/people.py:369,572,637 | Immutable world ID, retained when home, role or name changes |
| Duty | Local stations and world/seats.py:294 | Ship, post, person, start and end. A boat duty can temporarily supersede a home duty |
| Control | Existing harness and seat | One admission ID per tenure. End, extend and charge only that admission |
| Memory | agents/journal.py:82–159 | Personal journal keyed to person. Ship log stays with vessel. Post handover has explicit content |
| Observation | core/world.py:619–747 | Separate viewed subject, active prompt and human person. Existing follow continues to hand over the prompt |
| Journey | Pilot client, letter destination and boat state | Trip ID and explicit destination kind. Retain the same boat ID on its next trip |

A destination can mean **a hull**, **a person** or **whoever holds a post**. These have different behaviour if the original officer transfers. A sealed letter addressed to a person stays sealed for that person. A signal to the commanding officer reaches the current duty holder. A pilot request belongs to the commissioning vessel through a change of captain. A physical delivery hull can be a rendezvous without being the personal addressee.

**Migration.** Allocate IDs deterministically in the simulation. Import older references using their recorded hull and local identifiers while unambiguous. Preserve old aliases for reading, record unresolved references and prevent accidental reassignment. Save assignments, pending actions and the next allocation state. First use these IDs for one personal journal and one round trip with two identical names. Add a permanent change of company and a late response after replacement. Leave old saves on their existing replay rules if a change would reinterpret historical orders.

**Observation.** Offer an explicit “observe” operation alongside follow. Never grant extra in-world knowledge by changing the camera. Use existing privileged views only where allowed. Switch view during the same pre-recorded commands and compare recipients, permissions, position, exposure to weather and outstanding jobs. View-only changes should have no such effects.

### 8 · One boat, many ways of using her

The most useful precedent is world/boats.py:512–531,615–623,821–850. The launch remembers the hull she is fast to. A simple constraint keeps the geometry meaningful to the next visitor and to the viewer. Apply that standard to journeys currently handled by world/dealings.py:2782–2872,3317 onward.

1. Keep the one-line errand. Reserve one available boat, the necessary hands, a manifest and a target. Use one journey whether the principal goes personally or delegates it.
2. While away, retain a physical hull reference and a queryable position. A routine distant passage may use a coarse route between scheduled events. Promote before a hazard, encounter, observable arrival or direct intervention. A new observer may request finer representation without changing the journey’s destination or identity.
3. Let only one system advance the boat at any moment. On promotion settle the old movement to the transfer tick and invalidate its pending completion. On demotion preserve progress. A stale event must check the voyage ID and phase before it can move people or unload cargo.
4. At arrival move the same people, goods and letters through the established transfer operations. On recovery close the trip, fold the appropriate log, return the hands and stow the same boat. On loss, mark the fate of the boat and manifest exactly once.

**First route.** Send a visitor from one vessel to another and return, then repeat with only a letter. Compare a personal trip and an errand. Watch from both ships, save while alongside, move the receiving ship, reload, cast off, recall and hoist in. Intercept a subsequent trip and verify that the original timetable cannot deliver it too. Keep the old scripted route until the new one handles delays and failures at an acceptable cost. Use one execution path per journey.

## Experiments | Choices for playtesting

### 9 · Vary continuity separately from simulation cost

**Start with a setting that exists.** In a copied test scenario use the following setting under the scenario’s crewed configuration, merging it with any existing keys.

```yaml
crewed:
  stationed: always
```

world/crews.py:781–825,867–965 already supports this exception to the distance rule. The existing test with a stationed hull fifteen miles away passed. It does not promise unlimited promotions. The cap, eligibility, special allowance for certain held captains and the zero-cap case still matter. The station check uses the hull’s agent collection. Verify released seats, visitors, remote officers and a full cap before treating this as synonymous with “any occupied station always at full detail”. Keep the normal default until measured. A viewer request alone should not require a permanent full physics tick.

**Proposed persistence tiers.** These govern what must be retained. Simulation detail is a separate choice.

| Tier | Retained state | Promotion and retirement |
|---|---|---|
| Incidental traffic | Deterministic traffic origin, route and sufficient state to maintain observed continuity | May retire outside the active area once unseen, unreferenced and free of obligations. Promote before it can acquire a durable relationship |
| Known vessel or person | Stable identity, last state and time, company, commitments, material events, itinerary and relationships | Keep across region changes. Allow coarse motion or archival storage. Reappearance must respect prior history |
| Continuing service | Above plus active duties, knowledge, personal history, unresolved transactions and links to dependants | Seats, passengers, commissions, custody, messages, outstanding cargo and consequential encounters qualify. A controller leaving cannot erase the history. Return to known status after obligations settle |

Play three variants on the same traffic and recorded inputs. In A, retain only consequential contacts and obligations. In B, also retain every identified contact. In C, retain everyone spawned at least as a compact historical record. Never discard an outstanding dependency. Judge by whether reconnections feel earned, how often the player or a station finds a contradiction, save growth per simulated day, reload cost and time spent advancing the world. Decide the boundary from those results.

**Environmental consistency.** Today world/crews.py:426–431 copies the followed hull’s conditions every minute and resets far reckoning to position with a fixed uncertainty. Inspect local visibility and accumulated navigation error first. Use the existing weather and tide processes sampled at position and tick. Retain each navigator’s own observations. Separately test the same bed, tide and datum for grounding and terrain, while keeping uncertain chart position and submerged ground hidden where appropriate. A camera can change the visible shore. It cannot move the shoal.

**Benchmark.** Use the same seed, orders, weather and simulated duration, with a warm-up and at least three comparable runs per condition. Start with 0, 1, 4 and 8 independently occupied hulls at fixed near and distant positions. Include a distant pair in company, one launch and an empty passage. Compare the default with stationed always. Use scripted seats first, then real play separately if desired. Record achieved compression, median and 95th-percentile tick time, peak memory, promotions, missed events, save size and observable divergences. Include an idle and a loaded PC result separately. Measure optional terrain requests separately from movement. An improvement in speed cannot excuse the wrong recipient or a lost hull.

### 10 · Make interventions effective, then expand discretion

Keep the current grammar, admission, owner budget and ordinary commands. agents/director.py:1674–1728 separates form, available station, budget, reach, brief and doubt. An override for one barrier cannot repair a different one.

**First add a common preview and receipt.** Identify the resolved actor, target, place, permitted action, concrete change, outstanding work and a way to check the result. A successful utterance does not certify delivery. Creating an object called wine does not establish commercial freight. A real freight or payment order already exists. Show the distinction before charging an act. Start with placement, letters and command. Offer a compact watch on those stable subjects instead of rereading the world.

| Proposed mode | Default authority | Launch example |
|---|---|---|
| Voyage | Ordinary action by eligible actors | Arrange a real hail and report whether it could reach the boat |
| Referee | Owner grants standing permission to repair evidenced inconsistencies | Restore the boat officer’s command, report the change and let him decide |
| Author | Owner permits discretionary changes by subject and category | Arrange a rescue or impose a physical outcome, with consequences and truthful attribution |

Use Voyage for compatibility. Offer Referee as the suggested playtest profile. In Author, allow effects on an occupied person without inventing a voluntary decision, testimony or consent. Keep external spending subject to the owner’s grant. Revalidate stale actions, cancel incompatible work, record each intervention once and notify people according to what they could know. Stage multi-object changes before committing them. Until an operation can preserve its dependencies, expose a clear limitation. A narrative ruling alone cannot guarantee a physical outcome.

## Defaults for the owner’s judgment

| Existing interaction | Keep by default | Proposed change worth trying |
|---|---|---|
| Implicit references in ordinary orders | Natural wording and local context | Require clarification only for real ambiguity. An explicit impossible destination must never silently become the player |
| Follow a ship | Current prompt transfer | Add observation alone. Consider making camera controls observe by default after testing |
| Send the boat | Single high-level errand | Physical journey behind it. Preserve player choice to embark or delegate |
| Boat command | Existing intended seniority and legitimate relief | Apply the same authority to a qualified human or model. Announce actual handovers |
| Work and stand-by | Familiar orders, existing urgent interruptions and intentional long waits | Compact estimates by default after knowledge tests. Optional watch on an action’s outcome |
| Controller and memory | Existing seat names and handovers | Extend a particular admission in place within a grant. Never manufacture a duplicate seat to renew it |
| Distant traffic | Existing caps and scenario settings | Compare persistence variants separately from the existing always-awake option |
| Director | Familiar voyage behaviour | Referee for diagnostic voyages, Author by explicit scope |

## Optional harbour appointments · one before the voyage, one after

These are design proposals. They need no command of a live ship. Give each a commission, source material and an explicit end to the assignment. The owner decides what to save, issue or share.

**Drafter of sailing orders.** Build on the scenario maker’s read, prove and save operations in `freesail/ui/harbour.py`. Let the drafter work openly with the owner or deliver a packet of sealed orders. Preview each change to the order of battle and give each captain only the papers meant for that ship. Check that the formal superior agrees with the written instructions, that recall signals can be made and understood, and that the unoccupied ships have plans the engine can actually carry out. Flag conflicts before play. For example, compare the direct assignment in `world/ships.py:1818–1820` with the rejection of self-command in `world/orders.py:1431`. Test an invalid superior, a cycle and a legitimately independent vessel.

> Sir, the schooner is to be chased to leeward. How long may the polacre follow before she is to return to you, and where shall she look for you if the weather closes in?

**Chronicler.** Start with a single saved voyage. Make source access part of the commission. A secretary writes a dispatch from one ship’s book. A later historian compares both ships’ accounts. An inquiry invites the owner to give further testimony. The reader can unseal another packet and ask how the writer’s conclusions change. Keep fictional elaboration an explicit choice. Keep private journals outside the source set unless selected.

Build an index of events and witnesses from replay or a matching checkpoint. Preserve the distinction between order, attempted execution, observation and outcome. Keep a margin reference for statements and quotations. As a first test, have two vessels fire together, one missing and one hitting. In the experimental build `combat/action.py:268,422–424` records recent attackers and names the first one in the damage report. That is weak evidence for attribution. A witness may report the name he heard. An editor should flag conflicting firing returns and leave an uncertain hit unassigned. Stop the account at the last known event.

The common record is the set of orders as actually issued. At the end the owner can ask which orders were received, which were understood, and which the ship carried out. This is also a useful test of the record-keeping proposed in §6.

## Reproduction

Run [world_checks.py](world_checks.py) from the repository root with the project’s test dependencies. To compare with another checkout, change to its root and supply the absolute path to this script. It uses the code and fixtures in the current working directory. Each case constructs a fresh synthetic world. The command with no case argument prints all five observations.

| Section | Priority and reason | Trunk locations |
|---|---|---|
| 1 | Must. Private cargo news can go to the wrong ship and leave the carrier | `world/ships.py:1188,2094–2095,2312–2344,2390–2403` |
| 2 | Must. A false claim of human control blocks a legitimate speaker | `world/orders.py:1950,3115–3205` |
| 3 | Should. A plausible description produces a different physical location | `world/orders.py:2357–2465` |
| 4 | Should. A useful estimate already exists and is absent from the work reading | `api/readings.py:1696–1746`, `evolutions/runner.py:852–867,3171` |
| 5 | Must. The responsible officer cannot stop his own boat under the tested authority | `world/boats.py:342–348`, `world/movement.py:1014–1035,1136–1164` |

Outputs below are from the experimental commit. The same five outcomes occurred on trunk. The incidental course in the cutter’s hail differed. The commands are observations of current behaviour, not assertions that those defects should persist.

### 1 · Wrong delivery

```sh
python -B docs/reviews/outside/world_checks.py letter
```

```text
ship-1 ship-1 5713 False
retained False
the ship [('world.order', 'World order (t): a cutter sent from Falmouth with a letter from the agent for the X.'), ('sail.within_hail', 'A cutter is within hail, standing to the northward (N), under plain sail; she has a letter for the ship.'), ('message.aboard', 'A letter from the agent came aboard by the Falmouth cutter; Mr Jarvis took it aft for the captain, who is on the quarterdeck.')]
ship-1 []
```

### 2 · Duplicate prompt

```sh
python -B docs/reviews/outside/world_checks.py control
```

```text
the ship ship-1 [('captain', 'Captain Bowen', 'the player at the prompt'), ('captain', 'Mr Bradley', 'the player at the prompt')]
Dry run, nothing performed and no act spent: it would be refused, by the rule of reach: Mr Bradley is the captain's, held by the player at the prompt: his words are his holder's own, and nobody speaks as a held station.
Dry run, nothing performed and no act spent: it would be performed, as one of the day's acts (48 of 48 left): X's captain gave it as his own, at full detail (By the captain: heaving the lead); her captain holds by it until 10:31 or the next order to her, then sails by his intent again
```

### 3 · Wrong place

```sh
python -B docs/reviews/outside/world_checks.py place
```

```text
actual boat the ship:launch the Amazon's launch
World order (t): Yann Reed, seaman, in the boat; made from words, in the cabin.
[('Yann Reed', 'the ship', 'cabin')]
World order (t): aboard the the Amazon's launch: John Green, seaman; made from words, in the cabin.
[('John Green', 'the ship:launch', 'cabin')]
```

### 4 · Work estimates

```sh
python -B docs/reviews/outside/world_checks.py work
```

```text
order.accepted
121 ['belayed', 'doing', 'held', 'waiting', 'words']
{'id': 'set_square', 'subject': 'fore.course', 'step': 'sheet_home', 'remaining_s': 227.8, 'waiting': False, 'waiting_for': None, 'paused': False, 'hands': 12}
same reading True
145 ['belayed', 'doing', 'held', 'waiting', 'words']
{'id': 'set_square', 'subject': 'fore.course', 'step': 'sheet_home', 'remaining_s': 204.1, 'waiting': False, 'waiting_for': None, 'paused': False, 'hands': 12}
```

### 5 · Boat command

```sh
python -B docs/reviews/outside/world_checks.py command
```

```text
The launch hoisted out and manned: her coxswain and 10 oarsmen in her, lying off the lee quarter by Mr Pearce. Mr Pearce went down into the Amazon's launch. The oars in.
True True True False
('easy all', "The officer of the watch, of the amazon, aboard the the amazon's launch may not easy all without the captain: level 1 is beyond the station.", '')
('give way', "The officer of the watch, of the amazon, aboard the the amazon's launch may not give way without the captain: level 1 is beyond the station.", '')
('helm a-lee', "The officer of the watch, of the amazon, aboard the the amazon's launch may not helm a-lee without the captain: a visitor aboard another ship gives no order of her deck, and none of his own ship's from there (hail her, make a signal or send a letter; 'come aboard' takes him home).", '')
```

### Limits

The first case deliberately places the courier near the wrong ship. The control case uses dry runs. The placement case inspects person records. The work case compares the reading to the snapshot. The boat case tests permission before physics. I did not run the full suite, benchmark distant activity or use live inference for these comparisons. The priorities are recommendations to the owner and lead. No change to the gate or the simulation is implied.
