# Feldherr and FreeSail: a study of fit

*A reading, not a build. Nothing in either repository was changed. Written 30 November 2026 for the owner of both projects. Feldherr is private: this study describes its design in its own words and quotes none of its prompts.*

*Brought into this repository on the owner's word of 30 November 2026, with the owner's ruling added as the last section. The reader's logs and scratch files named near the end were not kept.*

---

## Summary, verdict first

**Do not join the two engines, and do not hand off at the shoreline yet. But the idea is not empty, and one small thing is worth doing.** The two projects already share the ideal that matters most: a model's answer is stored as a *recorded input*, and the game is rebuilt from that record by deterministic code, with no model asked again. I checked this on Feldherr's side by running it. A Feldherr game rebuilt itself turn by turn from its journal alone, and the rebuilt state matched the stored one. FreeSail does the same with a seated model's acts and the director's world orders. So the "first test" written into FreeSail's carried-forward list passes in principle: a land result could enter a FreeSail save as one recorded input, and the save would still replay. What stops a real join is a mismatch of scale and of world, not of plumbing. Feldherr fights brigades to armies on 500-metre squares in half-hour turns. Its one era pack is Prussians, Russians and Austrians against the French in Germany in 1813, with no seamen, no marines, no boats and no coast. FreeSail's land needs are mostly a landing party of tens to a few hundred men, a cutting-out, a signal station or a battery. Those are below Feldherr's resolution and close to what FreeSail's own boarding and fight-on-deck code already does. FreeSail also has nothing ashore yet to hand over or take back: no land terrain inland of the coastline, no garrisons, and no batteries except as words in port files. The worthwhile part is smaller: (1) a short note of conventions each project could borrow from the other; and (2) one offline "paper landing", done outside both repositories, which would show in a day or two how far the two data models are from meeting. The proper home for any of this is the design package FreeSail already plans on "how far the land goes" (decision 79). Feldherr's patterns are good material for that package, though not yet a dependency of it.

---

## A. What Feldherr is, as built today

**The status labels disagree, and the gates are the truth.** The README's table still says Stage 5 is complete and Stage 6 (the window) is in progress (`README.md`, "Status"). Its working agreement (the file the project gives its builders) and the gate sheets say stages 0 to 7 are approved: G7 was approved *with conditions* on 5 September 2026 (the working agreement, opening; `docs/gates/stage_7_signoff.md`, "Result"). Sign-off sheets exist for stages 0 to 7 (`docs/gates/stage_0_signoff.md` … `stage_7_signoff.md`). The only commit in this shallow clone is the merge of stage 7 ("Gate G7 approved with conditions"). The program's own `--version` prints "0.5.0 (stage 4 …)" while `pyproject.toml` says 0.1.0. Both labels are stale; neither matters to play.

**Done and signed (G0 to G7):**
- Frozen contracts: typed data shapes for every seam (`feldherr/contracts/`).
- Configuration, keys in the OS credential store, and a gateway to several kinds of provider with retries, a spend ledger and a network allowlist (`feldherr/config/`, `feldherr/gateway/`).
- A seeded RNG, saves, and a hash-chained journal (`feldherr/core/rng.py`, `persistence.py`, `audit.py`).
- The setup parser, the scenario generator with a deterministic fallback, the era-pack loader, and the command line (`feldherr/agents/`, `feldherr/era_packs/`, `feldherr/cli/`).
- The enemy commander behind the information firewall (`feldherr/core/firewall/`).
- The umpire, the delta merge, the dice tables and the turn loop (`feldherr/agents/umpire.py`, `core/delta_engine.py`, `core/dice_tables.py`, `core/turn_loop.py`).
- A desktop window, signed at G6 (`docs/gates/stage_6_signoff.md`; `feldherr/gui/`).
- Adversarial QA and tuning, signed at G7 with ten conditions (`docs/tuning_report_v1.md`; `docs/gates/stage_7_signoff.md`).

There are 107 numbered amendments to the frozen design (`docs/amendments.md`, up to A-107).

**Not done:**
- Stage 8 is planned but not begun (`docs/gates/stage_8_plan.md`). It covers the after-action report writer, export, the fact-trace tool, and G7's ten conditions. I found no report-writer agent in `feldherr/agents/`.
- The prompt freeze was refused at G7 ("PROMPT FREEZE declared for beta: NO", `stage_7_signoff.md`).
- Stage 9, a second era pack to prove that eras are data only, is not done. The era list names five eras (`feldherr/contracts/common.py`, `Era`), but only `napoleonic_1813` has data (`feldherr/era_packs/data/`).
- Stage 10, packaging and beta, is not done.

**What runs** (I ran the first three, offline; see the last section):
- `feldherr new … --generator heuristic --dry-run` builds a scenario from a seed with no network. The offline generator ignores the written brief and says so.
- `feldherr play --offline` plays against a scripted opponent, with a table-driven umpire.
- `feldherr selftest` covers determinism, the audit chain and the firewall.
- `feldherr play` with live roles, `feldherr gui`, and `feldherr sweep` also exist. I did not run them: the first and third call providers, and the window needs Tkinter, which is missing here.

**Its model of the world:**

| Aspect | How Feldherr represents it | Where |
|---|---|---|
| The map | A grid of square cells, 4 to 200 a side. Six terrain codes: open, forest, hill, water, road, town. Named features such as a bridge or ford. Water cannot be crossed except at a named bridge or ford. | `contracts/scenario.py` (`MapGrid`); `contracts/common.py` (`TerrainCode`); `era_packs/data/napoleonic_1813/ruleset_digest.md` ("Movement") |
| Scale of a cell | 500 metres. The offline maps are 16×14, 24×20 or 32×26 cells, so the medium map is 12 by 10 km. | `ruleset_digest.md` ("Scale and Time"); `agents/heuristic.py` (`MAP_DIMENSIONS`) |
| Scale of a turn | Configurable from 1 to 1,440 minutes; 30 by default; 12 turns by default, about six hours | `contracts/config.py`; my dry run printed "12 turns of 30 minutes" |
| Time | A dated clock (day, month, year, hour, minute), advanced a turn at a time | `contracts/common.py` (`GameClock`) |
| A unit | A formation: a battalion of 640 to 800, a cavalry regiment of about 400, a battery of 6 or 8 guns with 110 to 130 men, a staff of 40. The smallest are a howitzer section of 60 and a company of rifles or voltigeurs of about 300. | `era_packs/data/napoleonic_1813/unit_templates.json` |
| Unit types | Infantry, cavalry, artillery, engineer, headquarters, train. This is a frozen list. | `contracts/common.py` (`UnitType`) |
| Size of a command | Brigade, division, corps or army | `contracts/common.py` (`ForceLevel`) |
| A unit's state | Strength (a count, not named men), morale as a percentage, ammunition in four steps, supply in three (supplied, strained, cut off), formation (column, line, square, skirmish, limbered, unlimbered, entrenched), fatigue, its standing order, and status (active, shaken, routed, destroyed, captured, withdrawn) | `contracts/units.py` (`UnitState`); `contracts/common.py` |
| Weather | Clear, overcast, rain, heavy rain, fog or snow, each with a movement and fire factor and its effect on the ground underfoot | `weather_effects.json`; `contracts/common.py` |
| Supply | A state the umpire may change, not a modelled line of supply. In the parts I read I found no computation of supply from position. | `contracts/units.py`; `core/delta_engine.py` (supply is one of the fields a delta may set) |
| Morale | Triggers with thresholds and rally rates: light losses, heavy losses, flank threatened, charged, under artillery, commander lost, and others | `morale_rules.json` |
| Command delay | Every order is a dispatch. A formation within 2 cells of its headquarters gets the order at once. Any other waits for a courier on the era's messenger table (a mounted courier rides 8 cells a turn and is lost 6 times in 100; a foot runner 3 cells; signals 20), and acts on its last standing order meanwhile. News rides back to headquarters the same way. | `messengers.json`; `docs/design_notes/orders_as_dispatches.md`; `docs/design_notes/reports_by_rider.md`; `docs/design_notes/headquarters.md` |
| An era pack | Data only: a manifest with sources; tables of movement, fire effect by weapon and range band, melee odds, morale, messengers, visibility, weather, casualty bands; unit templates by nation; commander personas; scenario seeds; a glossary; a rules summary in prose for the prompts | `era_packs/data/napoleonic_1813/`; `docs/proposal_v1.0.md` §4.5 |
| Eras that exist | One: "the German Campaign of 1813". The sides are the French against Prussians, Russians and Austrians. There are no British, Spanish or Portuguese troops, no seamen, no marines, no boats and no sea. | `era_packs/data/napoleonic_1813/manifest.json` ("belligerents") |

**So, for 1792 to 1815:** yes, there is a pack in the period, at the scale of battalions and batteries grouped into brigades and up. It is not at the scale of companies and single guns. Weapon names are free text in a pack, so a carronade could be added as data. Terrain codes, unit types and the two-sided design are frozen in the contracts, so a beach, the sea or a unit of seamen would each need an amendment and a gate.

---

## B. Where the model decides and where rules and dice decide

**The model roles** (`contracts/common.py`, `AgentRole`; `docs/proposal_v1.0.md` §4.3 and Appendix A; temperatures in `docs/tuning_report_v1.md` §2):

| Role | When | What it is given | What it returns |
|---|---|---|---|
| Setup parser | Once | The player's request in words, and the lists of allowed values | A settings card. Blanks are filled by the program, never by the model. |
| Scenario generator | Once | The settings and the era's limits | The whole scenario: map, both orders of battle, objectives, victory conditions, briefings. If it fails three repairs, the deterministic generator is used instead and the player is told (`agents/scenario_gen.py`). Every side is given a headquarters by code if the draft lacks one (`headquarters.md`). |
| Enemy commander | Every turn | Only its own side's projection: its formations, its objectives, the reports that have *reached its headquarters*, what its riders carry, last turn as it was told it, a persona and an aggression dial | An orders packet: one order per formation, dispatches, requests for intelligence |
| Umpire, first pass | Every turn | The board and both sides' orders as in effect, *with no dice* | A list of the dice it wants thrown (which pairs fire, which melees, which morale tests, and so on), and whom the player's orders address (`design_notes/dice_on_demand.md`) |
| Umpire, second pass | Every turn | Everything, including the true state, the rules summary, the dice already thrown, which requests were refused and why, and the courier dice as the engine has already read them | Changes rather than a new state: moves, strength, morale, ammunition, supply, status, formation, fatigue. Each carries a cause, and a die or a rule where one applies. Also unit events, per-side narration, standing-order updates, courier rulings, a log of discretionary calls, and a yes or no when the engine proposes the day is decided (`contracts/resolution.py`; `umpire_adjudicates_the_end.md`) |
| Digest writer | On a cadence | Compressed history; the numbers in it are computed by code | A short narrative summary |
| After-action writer | Once (Stage 8) | The journal | Not built |

**What code does after the model** (`core/turn_loop.py`, the phase list at the top of the file):
1. The player's text is cleaned of instruction-shaped phrases addressed to the umpire, the rules or the dice. The original is kept beside the cleaned copy (`core/firewall/sanitize.py`).
2. The enemy's orders are checked against what it was actually told. An order aimed at ground it never saw is replaced with "hold" and recorded (`agents/enemy_commander.py`; `contracts/audit.py`, `commander_violations`). If the commander cannot be reached at all, every enemy formation holds.
3. Orders are posted as couriers.
4. The engine plans its own dice, then checks the umpire's requests against a short list of plausibility rules: too far apart to fire, could not meet, not in play, a duplicate. It throws all the dice **once**, and refuses a second throw for the same turn (`dice_on_demand.md`; `turn_loop.py`).
5. The engine reads the courier dice against the messenger table itself, before the umpire sees them.
6. **The delta merge** (`core/delta_engine.py`, `screen_resolution` and `apply_resolution`). Every proposed change is applied, clamped or rejected, with a verdict recorded for each. Four guards are absolute and cannot be relaxed (the working agreement, "The umpire gets the leeway"; `proposal_v1.0.md` §2.4):
   - a change caused by chance must cite a die actually thrown, and since A-098 one thrown for that unit;
   - strength and status never change on discretion;
   - a strength or status change read from a table must cite it;
   - destroyed, captured and withdrawn are final.

   Outside those four, the owner's rule is *leeway*: apply the ruling and record the irregularity, rather than refuse and substitute "nothing happened".
7. Sighting is recomputed by code from where the units *ended* the turn. The umpire is told not to narrate what outposts can see; the engine adds that line itself (A-051 in `proposal_v1.0.md`, Appendix A.4).
8. Messages advance. The turn is sealed into the journal.

**The dice.** Python's stock Mersenne Twister generator, one stream per purpose: fire, melee, morale, rally, messenger delay, messenger loss, detection, order confusion, weather, initiative. Each stream is seeded from a SHA-256 of the scenario seed, the purpose and the turn, so turn 7's dice do not depend on turns 1 to 6. Each die has an id, a stream offset and a label, and a ruling cites it by that id (`core/rng.py`; `contracts/dice.py`; `contracts/common.py`, `DicePurpose`).

**The audit log.** One file per turn (`turn_0001.json` …) and an append-only chain file (`audit.jsonl`). Each turn record holds:
- the player's submission;
- the enemy packet;
- the umpire's dice request and the refusals;
- every die thrown;
- every model call: role, provider, model, temperature, **a hash of the prompt** (not the prompt itself), the **raw reply text**, tokens, cost and retries;
- the parsed resolution;
- the merge's verdicts;
- the full ground-truth state after the turn, with its hash;
- the anti-cheat findings and firewall redactions;
- a hash of the era pack's contents and of the scenario;
- the previous record's hash.

Turn 1 chains from the scenario's hash, so editing the scenario breaks the chain (`contracts/audit.py`, `TurnRecord`; `contracts/gateway.py`, `LlmCallRecord`).

### The key question: can a Feldherr game be replayed without calling a model?

**Yes, and it is designed to.** `core/replay.py` separates *reproducing* a game, which re-runs the engine over the recorded model outputs, from *re-playing* it, which would call the models again and could not be deterministic. It does the first:
- It takes the recorded player text, enemy packet, umpire dice request, dice and resolution from each turn record.
- It re-runs the same open, merge and settle functions the live turn used.
- It compares the rebuilt state with the stored state for each turn, and reports the first turn where they part.

This is not a test-only path: **every time a saved game is resumed, it is reproduced from its journal first**, and refused if it diverges (`feldherr/session.py`, the resume path near the call to `reproduce`). The tuning report records live-model journals reproducing "to the byte" on the build that wrote them (`docs/tuning_report_v1.md`, F3).

**I verified it.** I played a 4-turn offline game into a scratch folder and called Feldherr's own `reproduce` on the journal alone. All 4 turns were faithful. The game-determinism self-test played 12 turns twice and every record hash was identical.

**Is the model's answer recorded in a form that can be fed back?** Yes, twice over:
- the validated, parsed structures (`OrdersPacket`, `DiceRequestList`, `TurnResolution`), which are exactly what replay feeds back;
- the raw reply text, kept as evidence.

The prompts themselves are kept only as hashes, so a journal proves *which* prompt produced a reply but cannot show it again.

**What is not deterministic, and why it does not break replay:**
- The models themselves, at temperatures of 0.15 (umpire) and 0.65 (commander). This is answered by recording their outputs.
- The wall clock. `audit.jsonl` stamps each line with the time it was written, outside the hash. The `play` command's own help says two runs are hash-identical but not byte-identical for this reason (`cli/play.py`, `--scenario-id`).
- Latency timing and retries with random backoff (`gateway/base.py`). These change cost and waiting, not state.
- A seed drawn at random when none is given (`config/defaulting.py`). It is then stored in the game's configuration.
- Fallbacks:
  - The scenario generator falling back to the deterministic one: the scenario is stored and hashed either way.
  - An unreachable commander producing "everyone holds": recorded as that turn's packet.
  - An unreachable umpire: no fallback. The turn is not advanced and is retried (`agents/umpire.py`; `turn_loop.py`, `play_turn`).

**Two limits:**
- **A journal reproduces only on the engine and era pack that wrote it.** An older live journal diverged at turn 4 after later engine fixes (`tuning_report_v1.md`, F3). This is the same promise FreeSail makes: replay only on the build that wrote the save (`freesail/core/replay.py`, docstring).
- **Every turn stores the whole state**, so the files grow. My 4-turn offline game wrote turn files of 41, 71, 99 and 123 KB.

---

## C. The two projects' "LLM connectivity ideals", side by side

| | FreeSail | Feldherr |
|---|---|---|
| What a model *is* | **An agent on the same channel as the player.** It holds a station (watcher, lookout, master, officer of the watch, captain, passenger, director), gives orders by the same words a player types, and is refused by the same grammar (`docs/DesignProposal.md` §7.1; `docs/agents/ConsentBrief.md`) | **A function the engine calls** for one structured answer per role per turn. It returns strict JSON validated against a schema, with up to three repairs (`docs/proposal_v1.0.md` Appendix A; `gateway/structured.py`) |
| Who decides outcomes | **Never the model.** Physics, the part graph, the crew and rules code decide. Even the director "acts through plausible causes": it can put a brig on the sea, not damage in a ship's log. A world order's effects reach the ship only through what she models (`freesail/world/orders.py`, the carrier rule; `DesignProposal.md` §7.6) | **The umpire model decides, inside a cage.** It rules the turn, bound by dice thrown before it sees them, tables it must cite, and four absolute guards in code. Elsewhere it has leeway by the owner's rule (`proposal_v1.0.md` §2.3 and §2.4) |
| How a model is seated | Through a **door outside the game process**: a tool protocol (MCP) for chat clients, a local model server runner, or an API door. The game never runs inside a door (decision 23, `DesignProposal.md`). Doors poll the running game; each seating has its own key so no other door can act under its name (`freesail/agents/remote.py`; `docs/agents/README.md`, package 37g) | **Inside the game process**, through a provider gateway. Each role is bound to a provider and a model in settings (`gateway/`; `docs/gates/stage_6_signoff.md`, "Settings ▸ Roles") |
| Consent and welfare | **Central.** Each exact model is asked its consent against a written brief before any seat; the brief's watched sections are pinned by digest and a change forces a re-ask. There is a literal opt-out token scanned before the game reads a reply, graduated stops judged on game state, standing by as an action, a journal of its own, no in-world text ever passed as an operator instruction, and transcripts not used for training (`docs/agents/ConsentBrief.md`; `docs/agents/README.md`, the seven commitments; `freesail/agents/consent.py`) | **None for models.** The word "consent" appears only for the plaintext-key fallback (`config/secrets.py`). The concern is the reverse direction: keeping the *player* from steering the umpire (`core/firewall/sanitize.py`; injection corpora in `tests/corpora/injection/`) |
| What a model may see | What the person at that station would: lookout fidelity, the log since its last sample, readings and the library. The director alone sees the truth (`DesignProposal.md` §7.1, §7.4) | The commander sees its projection only. This is enforced by the shape of the types, checks on construction, and a scanner over every outgoing prompt for the other side's ids, names and coordinates. The umpire sees everything (`core/firewall/__init__.py`) |
| Keeping a model from being the rules | The model only gives orders. The grammar refuses what the station may not do. The director's acts are "doubted, not refused", re-entered with a reason, while the player's brief's limits are hard refusals (decision 50; `docs/agents/Harness.md` §19) | Dice first, tables cited, a validated delta merge, an anti-cheat check on the commander, perception recomputed by code |
| Keys and providers | The OS credential store under the service `freesail`. Never in settings, saves or anything sent to a model. The door refuses to start if a key would land in the game's folder or in a logged argument (`Harness.md` §16). Also local models, and a chat client's subscription with no key at all (`DesignProposal.md` §7.2) | The OS credential store under the service `feldherr`. Environment variables as an operator's route. A redaction layer over every log; a network allowlist per provider, with TLS required off the local machine (`config/secrets.py`, `config/redaction.py`, `gateway/egress.py`). Several hosted providers, a local server, and a custom address |
| What is recorded | The save is the seed, the scenario and the inputs. Each station's acts are journaled as inputs and its transcript is kept, so "a saved game may be replayed from its record … with no model asked" (`ConsentBrief.md`, "What is not done"; `freesail/core/world.py`, `save`). A pickled checkpoint is written beside it for speed (`freesail/core/replay.py`) | The hash-chained per-turn record with the parsed outputs, raw replies, prompt hashes, dice, verdicts and the full state after each turn (`contracts/audit.py`) |
| Text shown to the player | **In-world only** in served documents and briefs: no milestone, package, model or vendor names (`tests/test_in_world.py`). The director is hidden during play and revealed on request | Neutral narration by an "umpire". Dice ids and rule citations appear in the journal. The umpire is a visible, named party |
| Who tests the truth | About nine thousand tests, run on the trunk in the cloud, with "known truths" pinned from period sources (`docs/TheGameAsBuilt.md`, "How it is kept true") | 1,885 tests passed offline here, but **the live run is the benchmark of record**: where the suite and a live run disagree, the live run is right (the working agreement, rule 1; `proposal_v1.0.md` §6.4) |

**Where they agree:**
- A model's output is an input to be recorded, and a deterministic engine rebuilds the world from the record.
- Keys go in the OS store and nowhere else.
- Text from the world is data, never instruction. FreeSail protects the model from in-world text; Feldherr protects the umpire from the player's text. These are two directions of one rule.
- Both prefer recording an irregularity to refusing it: FreeSail's director is "doubted, not refused", and Feldherr's umpire gets "leeway". The owner reached the same instinct in both projects independently.
- Replay is promised only on the build that wrote the save.

**Where they differ in kind:**
- **FreeSail's model is a participant; Feldherr's chief model is the referee.** FreeSail has no role that decides an outcome. Its nearest is the director, which is explicitly kept from deciding outcomes.
- FreeSail seats models from outside the process, by consent, per exact model. Feldherr calls models from inside the process, by configuration, with no consent step.
- FreeSail samples a model on a cadence or on events against a clock ticking every second. Feldherr asks once or twice a turn and waits: about two and a half minutes of waiting per live turn on its cheap base model (`tuning_report_v1.md` §5).

**Could one model sit in both by the same conventions?**
- **As Feldherr's enemy commander, nearly yes.** Its job, writing orders from its own side's limited picture, is a FreeSail station in all but name: a captain of another ship, at war.
- **As Feldherr's umpire, not without a change FreeSail has not made.** The consent brief tells a model what kinds of station exist and what authority they carry. None of them rules the fates of the player's people. Seating a model as a land umpire inside FreeSail would change the brief's opening and "What an instance would see and do", which by the re-ask rule puts the question again to every model with a yes on file (`docs/agents/README.md`, "The re-ask rule").
- The reverse borrowing is easy: Feldherr could adopt FreeSail's consent brief, opt-out token and in-world briefs with no change to its engine.

---

## D. What FreeSail would need of a land war, and what it has at the shore today

**What FreeSail has at the shore today** (no war on land: no landing party fights ashore, no battery is a fought position, no siege):
- **Ports as places.** 127 port files with tides, pilots, markets, yards, crew pools and stances (`docs/TheGameAsBuilt.md`; `freesail/world/ports.py`).
- **People ashore.** A person may `go ashore` by the boat at a port within reach. He is landed at the quay and may move among the port's places (quay, market, counting house, the pilots' office and others), and `come aboard` again (`freesail/world/movement.py`; `freesail/world/places.py`). Directors can make people ashore (`Harness.md` §19).
- **The boat's errands** (no hull made): letters and dispatches, water, provisions, prices and news, the yard, recruits, goods and money; a passenger landed or fetched; a kedge laid out; the pilot's cutter; watermen and lighters (`freesail/world/ports.py`, the errand words; `freesail/world/dealings.py`; `docs/primer/14-the-port.md`).
- **The boat as a vessel.** A ship's launch or cutter with its own file can be hoisted out, manned (a coxswain and one man to an oar), commanded and pulled by the oars. It tires its men, may be swamped, and comes alongside to be hoisted in (`freesail/world/boats.py`; `data/ships/boat-*.yaml`; `docs/primer/26-the-boat.md`). The boat files I read carry no gun.
- **The fight at close quarters, at sea.** Marines by nation (kit, volley rate, hit chance, the share sent into the tops), small arms served out, boarders by the bill. Boarding in one-minute rounds weighted by numbers, arms, temper and cover, with losses written to the muster (`docs/TechnicalSpec-M7.md` §11, §11a; `data/marines.yaml`; `freesail/combat/boarding.py`).
- **Prizes, prisoners and parole.** Prisoners are landed to the port's agent; there are cartels and prize courts (`TechnicalSpec-M7.md` §18; `docs/primer/27-the-prize.md`).
- **Grounding and the chart.** Depth, the coast as lines, marks and lights. Nothing of the land behind the coast: no relief, woods, roads or villages. Sight across land "by the tiles' heights" is planned as 78a (`freesail/world/chart.py`; `freesail/world/ground.py`; `DesignProposal.md` §11).
- **Batteries in words only.** Several port files describe their batteries in comments and marks (for example `data/ports/boulogne.yaml`, `data/ports/algiers.yaml`, `data/ports/agadir.yaml`). Decision 54 records that they are noted without being modelled.
- **No cutting-out.** I found no order for a cutting-out expedition by the boats. "Cut out" in the squadron code means a ship cut out of a convoy at sea (`freesail/world/squadrons.py`). The specification left boats as fighting vessels beyond cutting-out for later (`TechnicalSpec-M7.md` §32).

**What is planned:**
- **Shore batteries,** "a port's or a headland's guns as a thing of the world that fires on a ship within its reach" (decision 54). They are placed in "the world that moves" after milestone 8 (`DesignProposal.md` §11).
- **"The land carried as far as the sea's simulation needs, by a design package of its own"** (decision 79; "Still open", item 6).
- **This idea itself**, noted 30 November and "not booked, not launched" (`docs/dev/CarriedForward-M7.md` §5).

**What the period asks of a land war, against Feldherr's scale.** The historical framing below is general knowledge of the period, not drawn from either project's files.

| FreeSail's need | Size and duration | Feldherr's scale? |
|---|---|---|
| A cutting-out expedition: boats at night against a ship at anchor | 50 to 200 men in 4 to 8 boats, minutes of fighting on a deck | **No.** It is a fight on a deck, which FreeSail's boarding code already resolves. Cutting-out by boats is the missing order. |
| A landing party: seamen and marines with a boat gun, raiding a signal station, a magazine, or boats on a beach | Tens to a few hundred men, one to a few hours, within a mile or two of the beach | **Mostly no.** It would be one to three units on a grid of 500-metre squares with half-hour turns, against tables calibrated for 700-man battalions. A model umpire could rule it freely, but the tables would add little. |
| A shore battery engaged from the sea | A ship against fixed guns: range, elevation, a parapet | **No.** This is FreeSail's own gunnery, and decision 54 already places it there. |
| Storming a battery after landing (spiking the guns) | 100 to 400 men against a garrison of tens, an hour or two | **Borderline.** Possible at Feldherr's scale if the battery is an objective and the garrison a small unit. Coarse, but playable. |
| A siege supported from the sea, or army operations a squadron serves (landings, evacuations, the Peninsula's coast) | Brigades to armies, days to months | **Yes, at the bottom of this range,** a brigade or division for a day. But FreeSail's player would be a supporting sea officer, not the army's general. Feldherr's player *is* the general. |

**In plain terms:** Feldherr fits the part of the land war a sea captain least often commands in person. The part he does command is closer to FreeSail's own scale than to Feldherr's.

---

## E. Three depths of joining them

### Depth 1: shared conventions only

**What it is.** Neither engine enters the other. Each adopts what the other has proved, and the two write down one shared vocabulary for seating a model: role, door, brief, recorded output, replay.

**What would be built.**
- *Feldherr*, if the owner wanted:
  - FreeSail's consent brief and re-ask rule, adapted to its four roles;
  - a literal opt-out token scanned before the reply is parsed;
  - keeping the prompt text, or an option to, as FreeSail's `--exchanges` does (`Harness.md` §16). Feldherr keeps only prompt hashes.
- *FreeSail*, when its land design package comes:
  - Feldherr's three patterns for any model that would ever rule a fight: dice thrown before the model sees them; every chance change citing a die thrown for that subject; strength and life never changed on discretion;
  - its scanner of outgoing prompts for the other side's names and positions, which FreeSail's stations at war with the player could use (`core/firewall/leakscan.py`);
  - its sanitiser's careful rule of matching the *addressee* (the umpire, the rules) rather than the verb (`core/firewall/sanitize.py`).

**What it strains.** Nothing in either engine. On Feldherr's side, adding consent is a change to the frozen design, so it needs an amendment and the sponsor's word.

**Size.** Small: a note in each project and perhaps a package each, later.

**What a player gets.** Nothing visible at first. Later, two games that treat models the same way, and a FreeSail land design that starts from tested ideas.

### Depth 2: a hand-off at the shoreline

**What it is.**
1. When FreeSail lands a party, it writes a manifest.
2. A Feldherr game is built from it and played: by the player in Feldherr's own window or terminal, or by a model.
3. When the party re-embarks, Feldherr writes a result, and FreeSail reads it as **one recorded input**.

Each game stays whole and playable alone.

**What the manifest would have to hold, from what FreeSail has today:**

| Field | FreeSail source today | Gap |
|---|---|---|
| Who: each man by name, rating, station; the officer in command; the marines with their lieutenant and sergeant | The muster and people files; the marines' station; the boarders and small-arms men in the quarter bill (`freesail/crew/`; `data/people/`; `TechnicalSpec-M7.md` §11) | No order exists to land a *party*. Today a person goes ashore alone, at a port, to the quay (`world/movement.py`) |
| With what: muskets and bayonets, cutlasses and pikes, pistols, cartridges, boat guns, slow match, spikes | Marines' kit by nation, small arms served out, the ship's powder and shot (`data/marines.yaml`; `TechnicalSpec-M7.md` §11) | No boat gun on the boat files I read. No spikes or demolition stores |
| Which boats, their oars and crews | The boat files (`data/ships/boat-*.yaml`; `world/boats.py`) | The boat carries only her crew and a person who commands her. No party, no load of men |
| Where: the landing point, and the land behind it | True position, the coastline, depth, nearest port, charted features (`world/chart.py`) | **No land inland of the coast.** Feldherr needs a grid of terrain (wood, hill, road, town) at 500 m. FreeSail has none to give, so it would be invented per landing and differ on a second visit |
| When: date, hour, light, moon | The ship's clock; sun and moon (`freesail/core/sun.py`, `moon.py`) | None |
| Weather and tide | Wind, systems, fog and visibility; tide heights by port (`data/tides/`) | Feldherr's six weather states can say rain or fog. **It has no notion of tide**, so the beach being usable only at certain hours cannot be expressed |
| What the ship can see and support: her guns' bearing and reach on the shore, the recall signal | Her position, her ordnance and its ranges; signals (`freesail/world/ordnance.py`, `signals.py`) | Feldherr has no sea and no ship. Support could only be faked, for example as a fixed battery on a water cell, which its movement rules would not let anything reach. That is my guess at a workaround, untested |
| The enemy ashore: a garrison, a battery's gunners, militia, cavalry patrols | **Nothing.** FreeSail models no troops ashore | The Feldherr side would have to be invented, by its generator or by hand |

**What the result would have to hold, from what Feldherr produces today:**

| Field | Feldherr source today | Gap |
|---|---|---|
| Who came back | Each unit's final strength and status (`contracts/units.py`) | Feldherr counts heads; FreeSail names men. FreeSail would have to choose *which* men fell, with its own seeded draw, and split killed from wounded from missing by its own rule, as its boarding code does ("killed three in ten", `TechnicalSpec-M7.md` §11a). Feldherr records strength lost, not how it was lost |
| What was done | Objectives held at the end; the umpire's narration and log | Feldherr's objectives are *held*, not *destroyed*. "Guns spiked", "signal station burnt" and "boats on the beach burnt" have no field. The umpire could write them in narration, but nothing machine-readable records them |
| Prisoners brought off | Enemy units with status *captured* | A count, not people. FreeSail's prisoner system wants persons (`TechnicalSpec-M7.md` §18) |
| How long | Turns played times the turn length | None |
| Stores spent, boats lost | Ammunition state in four steps | Coarse. Nothing about boats |
| The officer's report | Narration per side; "reports by rider" written in a subordinate's voice (`reports_by_rider.md`) | The umpire's narration names the umpire and is "neutral". FreeSail's served text must be in-world (`tests/test_in_world.py`). The report would have to be re-voiced as the lieutenant's letter |
| Provenance | Scenario hash, final record hash, era pack hash | None. Store these with the input |

**How FreeSail's determinism and replay survive.** This is the part that works.
- The manifest is a pure function of FreeSail's state at the landing tick, so a replay writes the same manifest without needing to store it, though its hash could be kept.
- The result enters the save as an input at the re-embark tick, beside Feldherr's hashes, as a seated model's acts and the director's world orders already do (`freesail/core/world.py`, `save`: "inputs", "agents", "world_orders"; `freesail/world/orders.py`, "journaled at its tick … saved and replayed").
- A FreeSail replay reads the input and never calls Feldherr, much as it never calls a model.
- FreeSail's "carrier rule" fits too. The result should reach the ship through what she models: the boats returning with fewer men, the wounded handed up, the lieutenant's report as a letter. It should not be written straight into the muster.

**What it breaks or strains:**
- *FreeSail's clock.* Seconds against half-hours. The simplest form plays the whole shore game at the moment of landing and delivers the result at the landing tick plus the shore game's hours plus the pull back. But the sea goes on meanwhile. If the ship is chased off, wrecked or taken while the party is ashore, the result is already written and cannot know it. That needs a FreeSail rule for a party stranded or left behind. Interleaving the two clocks turn by turn removes the problem but is most of the way to depth 3.
- *FreeSail's pillar of "behaviour from parts and physics, not scripted outcomes"* (`DesignProposal.md` §1). A model-umpired result, even dice-bound, is the nearest thing to a scripted outcome the game would contain. That is the owner's judgement, not a technical one.
- *The consent brief.* If a model leads the party, that is a new station (re-ask). If a model umpires the fates of named men of the player's ship, that is a new kind of authority (re-ask).
- *FreeSail's test gates.* The result applier and the stranded-party rule need known truths. The shore game itself is outside FreeSail's suite.
- *Feldherr's frozen proposal and gates.* A coastal pack is data, but a beach, sea cells, embarking and re-embarking, seamen as a unit type, and a "destroyed" kind of objective are contract changes. Each is an amendment, and G9's own rule is that adding an era must change no engine line (the working agreement, Layout). Feldherr's nations would need British, Spanish and Portuguese.

**Size (my guess):**
- FreeSail side: a milestone. It needs a landing order for a party, boats that carry men, the manifest writer, a new input kind, the applier, the stranded-party rule, the re-voiced report, consent revisions, and, before all of it, **the land itself**, from the design package.
- Feldherr side: a package of data (a coastal pack with seamen, marines, boat guns and the right nations), plus a package of contract amendments behind a gate, plus an importer from the manifest and an exporter of the result.

**What a player would get.**
- From FreeSail, a "land the party" order.
- A second program opens on a map of squares he has never seen before.
- He plays a short Kriegsspiel, or watches a model play it.
- An hour or two later on the ship's clock, his boats come back with fewer men and a letter.

It would work, but the seam would show: two interfaces, two kinds of map, and a land that is reinvented each time.

### Depth 3: Feldherr's engine as FreeSail's land layer, in one world and one clock

**What it is.** The Feldherr engine runs inside FreeSail's world. Units ashore and ships at sea share one clock and one map, and a ship can fire on a column marching along the coast road.

**What would be built:**
- In FreeSail: a land map registered to its chart; a scheduler that steps Feldherr's turns inside FreeSail's seconds; a mapping between named men and strength counts both ways; a model umpire inside the world whose rulings are journaled as inputs on the land's turn boundaries; perception joined across both (what the masthead sees of the troops, and what the troops see of the ship); in-world narration.
- In Feldherr: abandoning several frozen premises. It is a two-sided solitaire desktop application with one grid, one side for the player, and turns in which the umpire sees the whole board at once. It would have to become a library inside another game's clock, with a sea, and with more than two nations.

**What it breaks:**
- FreeSail's second-by-second clock, with land changes arriving in half-hour lumps.
- Its "model never decides outcomes" principle, now inside the world rather than at a seam.
- Its in-world rule.
- Its suite's speed: every land turn either calls a model or uses an offline umpire.
- Feldherr's frozen design, its gates, its "live run is the benchmark" process, and its privacy (see F).

**Size.** Several milestones on each side. This is a guess, but not a close one.

**What a player would get.** The most ambitious version: a frigate supporting a landing, seeing the fight and firing into it. It is also the version most likely to produce neither a good sea game nor a good land game for a long time.

---

## F. Practical frictions

- **Python.** Both need 3.11 or newer (`FreeSail/pyproject.toml`; `feldherr/pyproject.toml`). Feldherr's CI runs 3.11 and 3.12 (`feldherr/.github/workflows/`). Feldherr ran here on 3.11.
- **Dependencies.** Feldherr's are deliberately tiny: pydantic, httpx and keyring (`feldherr/requirements.txt`); it installed in seconds. FreeSail's are pyyaml, numpy and prompt_toolkit, plus extras for the server (fastapi, uvicorn) and the doors (the tool-protocol SDK, httpx, keyring, a provider SDK) (`FreeSail/pyproject.toml`). There is no conflict in the shared ones (httpx and keyring have the same floors). Pydantic would be a new dependency for FreeSail, which uses dataclasses and YAML. In depth 2 the two run as separate programs and share nothing.
- **Interfaces.** Feldherr's window is Tkinter, signed at G6 (`feldherr/gui/`). Tkinter was missing from this environment's Python, so 11 of Feldherr's test files could not be collected here. That is a reminder that a standard-library GUI is not always installed. FreeSail is served to a browser and a console (`FreeSail/README.md`). A player in depth 2 would move between a browser tab and a desktop window. Feldherr's proposal defers a web interface to after its v1 (`proposal_v1.0.md` §9).
- **Licences.** FreeSail declares MIT (`FreeSail/pyproject.toml`). Feldherr declares "Proprietary" (`feldherr/pyproject.toml`). Any Feldherr code copied into FreeSail's public repository would be published under FreeSail's licence. Depths 1 and 2 avoid that; depth 3 does not, unless Feldherr stays a separate private package that FreeSail's public code cannot ship.
- **Public and private.** FreeSail's own note says this study "stays out of this public repository unless the owner says otherwise" (`docs/dev/CarriedForward-M7.md` §5), so it is written outside both. A manifest format or a result format, if ever agreed, could be published in FreeSail without revealing Feldherr's internals.
- **Ways of working.**
  - Feldherr: stages behind human gates, a frozen proposal with numbered amendments, goldens re-based only as a gate action, and "a live run is the benchmark" (the working agreement).
  - FreeSail: packages on a trunk, a decisions log, known truths from period sources, and a large fast suite run on every tree (`DesignProposal.md` §11–12; `TheGameAsBuilt.md`).
  - A joint change would need both processes' approval in sequence. Feldherr is dormant since its G7 conditions; its Stage 8 would have to be resumed or deliberately set aside first.
- **Keys.** Both use the OS credential store under their own service names and never write keys to files. A model used in both would need its key stored twice, or a shared helper, which neither has.
- **Cost and waiting.** A live Feldherr turn waits about two and a half minutes on its umpire with a cheap hosted model, at about half a cent (`tuning_report_v1.md` §5). A 12-turn landing is half an hour of waiting. FreeSail already slows its clock to 1x while a model's sample is open (decision 39), so the two could coexist in depth 2, but the player would feel it.

---

## G. Verdict

**Is there something worth taking forward? Yes, but not the join, and not now.**

**Why not the join:**
1. **The scale is wrong for most of what FreeSail needs.** Landing parties, cutting-out and raids are tens to hundreds of men over an hour or two near a beach. That is FreeSail's own scale and close to its existing boarding and small-arms code. Feldherr's tables are calibrated for 700-man battalions on 500-metre squares in half-hour turns.
2. **The world is wrong.** Feldherr's only pack is Germany in 1813 with the wrong nations, and has no coast, tide, boats or seamen. Adding them touches its frozen contracts.
3. **FreeSail has nothing ashore to hand over.** There is no land behind the coastline, no garrison, and no battery except in words. A hand-off would invent the land afresh at every landing.
4. **The two treat models differently in kind.** FreeSail keeps models from deciding outcomes; Feldherr's central model decides them, inside a cage. Bringing a model referee into FreeSail is a design and consent decision for the owner before it is any kind of technical one.

**Why it is not empty:**
1. The plumbing already agrees. Both record a model's output as an input and rebuild the world from the record. I ran Feldherr's version and it held. So the question in the carried-forward note ("whether a model's ruling can enter this game as a recorded input, so that a save still replays") has a plain answer: **yes, by the same seam FreeSail already uses for its director**.
2. Feldherr has worked through the problem FreeSail will face if it ever lets a model rule a fight: dice before the model, citations, guards that never bend, and leeway everywhere else. That thinking is worth carrying into FreeSail's land design package as a reference, whether or not any code is shared.
3. FreeSail has worked through what Feldherr skipped: consent, opt-out, welfare, in-world text, and doors outside the process.

**The smallest first experiment: a "paper landing", in one short package, outside both repositories.** It would be done in a private scratch folder and offline by default.
1. **Pick one real moment in FreeSail.** For example, a frigate at anchor off a port whose file describes its battery. Write the manifest *by hand* from that save's state, field by field as in section E, marking each field "FreeSail has this" or "FreeSail would have to invent this".
2. **Express it in Feldherr's existing contracts, unchanged.** Use a scratch copy of the 1813 pack with data-only additions: a seamen template, a marines template, a boat-gun weapon, and British as a nation if the loader allows it. List every place a frozen contract refuses: the beach, the sea, unit types, tide, a "destroy" objective.
3. **Play it offline** with the scripted enemy and the table umpire. Then, only if the owner wants and names a budget, play it once live through Feldherr's own gateway under its existing rules.
4. **Write the result** and try to deliver it in a scratch FreeSail game through the existing world-order channel: the boats, a message, people. That channel is already journaled and replayed. List what cannot be said, beginning with "these named men did not come back".
5. **Load the scratch FreeSail save** and confirm it replays to the same log without Feldherr present.

**What it would prove:**
- whether the two data models can meet at all without amendments, and exactly where they cannot;
- whether the result, once in FreeSail, replays;
- roughly how big depth 2 really is.

It touches neither repository. My guess is that step 2 is where most of the findings will be.

**What should not be attempted:**
- **Depth 3, in any form.**
- **Copying Feldherr code into FreeSail's public repository.**
- **A model ruling the fates of named FreeSail men** before the owner has decided that a model may decide outcomes, and the consent brief says so.
- **Building any hand-off before FreeSail's own land design package and shore batteries exist.** Those decide what "ashore" means, and the hand-off should follow them.
- **Holding up Feldherr's Stage 8** on account of this.

**If the paper landing is not wanted, what is worth keeping anyway:**
- One paragraph in FreeSail's land design package, when it is written: "a model that rules a fight ashore, if ever, follows Feldherr's dice-first rule and its four guards".
- One note in Feldherr: "seat models by FreeSail's consent brief and opt-out".

That is the honest residue if the larger idea is dropped, and it costs almost nothing.

---

## What I read, sampled, ran, and did not look at

**Read whole:**
- Feldherr: `README.md`, the working agreement, `docs/proposal_v1.0.md`, all seven files in `docs/design_notes/`, `docs/gates/stage_7_signoff.md`, `docs/gates/stage_8_plan.md`, `feldherr/core/replay.py`, `pyproject.toml`, `requirements*.txt`, and the pack files `manifest.json`, `messengers.json`, `weather_effects.json`, `casualty_bands.json`, `morale_rules.json`.
- FreeSail: `README.md`, `docs/agents/ConsentBrief.md` (the brief's text and its header), `docs/TheGameAsBuilt.md`, and `docs/dev/CarriedForward-M7.md` §5, §8, §9.

**Sampled:**
- Feldherr:
  - Documents: `docs/amendments.md` (headings, and the entries the notes cite); `docs/tuning_report_v1.md` (§1–3, F3, §5–7); `docs/gates/stage_6_signoff.md` (opening).
  - Engine and contracts: `core/turn_loop.py` (its phase list and most of `play_turn`); `contracts/` (`audit.py`, `gateway.py`, `units.py`, `state.py`, `common.py` and `scenario.py`, in part); the openings of `core/rng.py`, `core/firewall/__init__.py`, `core/firewall/sanitize.py`, `gateway/egress.py` and `config/secrets.py`; the resume path of `session.py`; the argument lists of `cli/selftest.py` and `cli/play.py`.
  - Pack and tests: the first entries of the pack's movement, visibility, fire and unit tables; `tests/conftest.py` (opening); part of `tests/review_stage7/test_frozen_prompts.py`.
- FreeSail:
  - `docs/DesignProposal.md`: §0–1, §3.1–3.2, §5, §7, §11, decisions 23, 39, 42–44, 47, 50–54, 78–79, and "Still open".
  - Agent documents: `docs/agents/Harness.md` §16 and §19; `docs/agents/README.md` (the practice and the seven commitments).
  - Code: the docstrings of `freesail/core/replay.py`, `world/boats.py`, `world/dealings.py`, `world/movement.py`, `world/chart.py`, `world/ground.py`, `world/orders.py`, `agents/journal.py`, `agents/seat.py` and `agents/remote.py`; `core/world.py` (`submit` and `save`).
  - Spec, data and primer: `docs/TechnicalSpec-M7.md` §11, §11a, §18, §32; `data/marines.yaml` (opening); one boat file; `docs/primer/26-the-boat.md` (opening) and the headings of chapters 14, 25 and 27; `tests/test_in_world.py` (opening); `pyproject.toml`.

**Ran.** All of it was Feldherr, offline, in a virtual environment at `…/feldherr-study/venv` and against a copy of the repository at `…/feldherr-study/copy`. The network was routed to a dead local proxy, the credential store was set to a backend that holds nothing, and HOME pointed at a scratch folder. No provider was called and no key was looked for. The Feldherr checkout's `git status` was clean afterwards.
- Installing `requirements-dev.txt`: it succeeded quickly.
- The test suite, excluding the 11 files that import the window or mention it (`test_blind_envelope`, `test_dornbusch_findings`, the seven `test_gui_*`, `test_headquarters`, `test_umpire_adjudicates_the_end`): **1,885 passed, 4 skipped, 7 expected failures, in 80 seconds.** The run's exit status was a failure only because of the project's own guard against more than three skipped tests. Two of the four skips are "no OS keyring backend on this host", which is a fact of this container. One of the expected failures is a stage 7 review test noting that the umpire's brief promises a die-binding stricter than the engine's shape. G7 records the hole closed by A-098; I did not trace whether the remaining difference matters.
- `feldherr new --brief "…" --seed 42 --generator heuristic --dry-run`: it produced "The Town", a Prussian brigade of seven formations, 12 turns of 30 minutes, and wrote nothing.
- `feldherr selftest --game-determinism`: 12 turns, every record hash identical across two runs.
- `feldherr play --offline --auto --turns 4 --seed 42 --root <scratch>`: it played, and wrote a journal.
- A scratch script (`…/feldherr-study/scripts/reproduce_journal.py`) that loads that journal and calls Feldherr's own `reproduce`: **4 turns, faithful, no divergence.**

Logs are in `…/feldherr-study/` (`pytest-run2.txt`, `run-new-dryrun.txt`, `run-selftest-gamedet.txt`, `run-play-offline.txt`).

**Did not look at, or did not run:**
- Feldherr:
  - Gate documents: the stage 0–5 sign-offs and review guides, `live_test_protocol.md`, the anti-cheat analysis, the rubric spot-check.
  - Prompts, deliberately not studied in detail: `docs/prompts_frozen_candidate_v1.md` and `agents/prompts.py`.
  - Engine internals: the umpire and commander agents, the offline umpire, the delta engine, the GUI, the sweep code.
  - Other files: the archived live-run logs, `run1.txt` and `run2.txt`, `scripts/`.
  - Not run: the GUI (no Tkinter here), the sweep, ruff, and any live call.
- FreeSail:
  - Code: the bodies of `agents/harness.py` and `agents/director.py`, the `crew/` package, `world/captive.py`, `world/people.py`.
  - Documents: the other technical specifications and design studies (`Design-OneWorld.md`, `Design-Prizes.md` and others), the rest of the primer, the playtests and the gates.
  - **I ran nothing of FreeSail.** It is a working trunk others are using, and the study needed only its documents and code.

---

## The owner's ruling, and what is carried forward (30 November 2026)

Added by the lead at the owner's word. The study above is as its reader wrote it; this section is what was decided on it.

**The ruling.** The owner, having read the study: "For now, let's call it addressed, and say we'll take the first depth of cross-implementation, if any, of taking the few good items forward to re-integrate when the land simulation of FreeSail is built properly." Of a fuller join: the clocks of the two engines would be the largest break, Feldherr not being built at FreeSail's discrete, fine clock, "and it is not worth compromising FreeSail in any way to bring Feldherr in directly."

So: **only the least deep of the three paths, depth 1, the shared conventions.** No hand-off at the shoreline is built, the two engines are not joined, and the paper landing of section G is not asked for. Nothing of Feldherr's code enters this repository.

**What is carried forward, to be considered when FreeSail's own war on land is designed** (the points the study names, and any others that come up between now and then):

1. **Dice before the model.** If a model ever rules a fight ashore, the dice for it are thrown by the code before the model is asked anything, and the model is given them; it does not throw its own.
2. **Every change by chance cites its die.** A ruling that changes something by chance names the die thrown for that very subject, and the code checks the citation.
3. **Strength and life are never changed on discretion.** Men lost, men killed and a unit's strength move only by the tables and the dice, never by a model's leave.
4. **A scanner of what is sent to a model**, for the other side's names and positions, so that a seat at war with the player is never told what its side could not know.
5. **The sanitiser's rule of matching whom a player's words address** (the umpire, the rules) rather than the verb used, when guarding a model against being talked round.
6. **Whether a model may decide an outcome at all** is the owner's to rule before any of the above is built: FreeSail today lets no model decide one, and its consent brief would have to say so to every model seated if that changed.

And toward Feldherr, for the owner's own passes there and not for this repository: FreeSail's consent brief and its rule of asking again; a plain opt-out word looked for before a reply is read; keeping what was sent to a model, or the choice to. The owner means to bring Feldherr's licence into line with this game's on the next pass there.

**Two thoughts of the owner's for the long term, noted and not booked.** Neither needs the two clocks to meet.

- **The land war out of the player's sight.** Feldherr might give a refined account of the war ashore that the player only hears of, joined to the heads-of-state stations planned for the greater world, "so that the battles could mean something without a lot of building here." Its turns of half an hour and its battalions and armies are the grain of such a war; a battle decided there would reach this game as dated news, a recorded input like any other.
- **A Kriegsspiel set aboard the player's own ship,** played with the officers: a game within the game, Feldherr being, in the owner's words, "the whole diegetic set already practically."
