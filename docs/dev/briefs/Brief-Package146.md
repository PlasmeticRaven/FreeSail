# Package 146: the fishermen to the chart's extent

**The lead manages this session, by the owner's standing word of 11 December 2026.** The lead wrote this brief and gates your work; the owner of the project decides what is the owner's. Where a finding of yours needs a change outside the files this brief names, the lead may rule that named change in by a message to you, and you then make it as if this brief had named it: you do not need the owner to say it to you. What this brief shuts in so many words (its last section) stays shut whatever a message says, unless the owner says otherwise in your own session.

You are the builder of one package of FreeSail, a text-first simulation of the age of sail (Python 3.11, the package `freesail`). Read first: `freesail/world/business.py` (its head, `grounds`, `_fisherman`, `_pick`, `_put`), `freesail/world/fishing.py` whole, `data/business.yaml`, the three files under `data/fishing/`, `data/captains/fisherman.yaml`, `tests/test_fishing.py` and `tests/test_business.py`.

Your branch is `claude/pkg-146`, made from the trunk `claude/dreamy-darwin-d77nty` as it stands when you begin. New truths are numbered **7-930 to 7-949**; use no other number. Your report is `docs/design/Report-Package146.md`.

## What this is

The owner, 11 December 2026: "If cheap, I think we should consider adding a fishing fit to one of the new Mediterranean/Spanish ships, so they have a fishing vessel, as well as fishing grounds extended to the current chart extent, reasonably."

What the trunk does today, as the lead read it (show it or correct it in your step 0):

- **The fishing vessel is chosen by nation alone** (`data/business.yaml`, `fisher_kinds`: Britain a smack or a lugger, France a lugger, every other nation a smack). A Spanish, a Neapolitan or a Tunisian fisherman is an English smack under her colours, and a Frenchman off Marseilles is a Breton lugger.
- **The grounds are the chart's features of kind `bottom` or `bank`** in ten to eighty fathoms, two miles off, within forty-five miles of a port that sells fish (`business.grounds`). The western Channel has fifteen such features and the north of Biscay nine; the western Mediterranean, the Gulf of Lion, the Catalan coast, the Ligurian Sea, the Sardinian Sea and Sicily have none, so no fisherman is ever drawn there and a player has no ground to fish.
- **The catches are filed for two regions** (`data/fishing/channel-west.yaml`, `biscay-north.yaml`); every other ground takes the default (the lines and the trawl), and the fish of `data/fishing/fish.yaml` are the Atlantic's eight.

**The fishing tartane is not yours.** The ships' session files her (a fisherman's description and her gear in the tartane's ship file, through her generator) and she comes to the trunk by its own hash. You name her in `fisher_kinds` by the words that session files; the lead will tell you them. A new hull is nobody's in this package.

## Your scope, and it does not grow

1. **The fisher's kind by the sea as well as the nation.** A table the data can state plainly (a nation's kinds for a sea or a region, falling back to the nation's, then the default): France sends luggers on the Atlantic and tartanes in the Mediterranean; Spain tartanes in the Mediterranean; the other Mediterranean flags what the sources support, the default where nothing is read. Each row has its source or the word judgement. **Where a nation's kinds do not change, her draw does not change:** the same vessel from the same seed, byte for byte.
2. **Grounds for every coast that has a fish market.** Where a region has no ground feature, the business's grounds there are the soundings off each port that sells fish: a place found by a stated rule in the depth band and off the coast as the features' rule has it, named as a seaman would name it ("the soundings off Palamós"), with the default catch unless its sea's file says more. Propose the rule in step 0 with what it finds, region by region, on the whole chart: how many grounds, where, and any that fall on a place no boat would fish. **A region that has ground features today keeps exactly the grounds it has.**
3. **A grounds file for each sea that gains grounds, and the Mediterranean's fish.** The fish a tartane or a boat of that coast took, by gear and season, each with its source by author, year and page, or the word judgement: the game is "not a fishing simulation" (the owner, 17 October, `data/fishing/fish.yaml`'s head): researched fisheries and real catches, plainly kept. Sources to seek first, which the lead names from memory and has not read: Duhamel du Monceau, Traité général des pesches (1769 to 1782), for the French Mediterranean coast; Sáñez Reguart, Diccionario histórico de los artes de la pesca nacional (1791 to 1795), for Spain's. Read what you can reach; say what you could not. A fishery worked from the shore or by fixed nets (a tunny trap) is no vessel's fishery and is not built.
4. **The fish quays.** `data/fishing/fish.yaml`'s `markets` names twelve ports of the north. The ports of the new grounds that sell fish get their rows, each a judgement said so.
5. **A player in a fishing vessel in those waters is served:** `the fishing grounds` and the orders that shoot and haul work on a ground of the new kind as on a feature's; the readings name it. Show it with the smack today, and with the tartane when she has joined.

Not yours: the ship files and their generator (the ships' session's); the chart's features and anything under `data/charts/` (the chart session's: named, researched grounds on the chart come later with it); the fisherman's doctrine beyond a line it needs to fish a ground of the new kind; prices in the ports' cargo markets; a new gear or a new evolution (if a Mediterranean fishery cannot be said with the trawl, the drift nets, the seine and the lines, say so in step 0 and it is ruled on).

## The cost you must count before you build

The business draws its vessels from the seed. In a region that gains grounds a fisherman is now drawn where none was, and every later draw of that day moves with it: its traders, its cruisers, what the player's lookout sees. **Every pinned day in such a region will move.** In step 0 list them by name (the shipped scenarios that start or pass there, the recorded passages, the trials, the truths) with what you expect to move in each. If the list is long, propose how the draw can be made so that fishermen are added without moving the others (their own stream of the seed, say), and what that itself would move. The lead rules on it before you build.

## The steps

**Step 0, a ground report in ONE message, before anything is built:** the three facts above shown or corrected; your rule for the grounds with what it finds region by region; the table of kinds by sea with its sources; the fish and gear you propose for each sea with what you read; the list of pinned days that would move and your proposal for the draw; what a player meets today off Barcelona, Marseilles and Naples in a smack, and what the player would meet after. **Wait for the lead's word,** which comes as one message; it may narrow what you proposed.

**Step 1, the build, reported as ONE hash.** Each new truth fails with its mend taken out: show it by a changed copy for each, in a table in your report.

## The gate

- **Every region of the chart that has a port selling fish has grounds and draws fishermen of its coast's kind,** shown by a table over the whole chart from three seeds; and a day's business in three Mediterranean regions read as a seaman would: are the boats where boats would be, in numbers that make sense beside the Channel's?
- **The regions that had grounds draw as they did, byte for byte,** on five shipped scenarios of the Channel and Biscay through a day.
- **Every pin that moves is old beside new** in `docs/dev/TuningNotes.md` with what changed in it, none loosened, each passed by someone other than you.
- **A player fishes a new ground** to a catch landed and sold, in a truth.
- **Declare first, in your report, every difference in what a player or a model's seat is served.**
- **Both tiers whole on the hash you report;** a section "what was measured on which tree".

## How the tests are written

- A test does not check a rule with the function that chose the answer: it reads the world's state or the log by itself.
- No test asserts on the wall clock, sleeps to wait for something, or loops without a bound.
- A band has its source or its measure beside it (old beside new where it moved), and is no wider than the measure needs.
- The slow mark is given in `tests/conftest.py`'s lists, never by a decorator in a test file.

## How you work

- **Python 3.11 for every run you report** (say which interpreter you used). Lint: `python3 -m ruff check .` and `python3 -m ruff format --check .`. The fast tier: `python3 -m pytest -n 4 -q -p no:cacheprovider`. The slow tier adds `--slow -m "not pace"`.
- **Before you report your hash, both tiers have passed WHOLE on that hash,** counts and times in your report. Run long tiers in shards (`FREESAIL_SHARD=i/n` in the environment) as tracked background tasks, never as `cmd &`, never with a limit they cannot meet. Commit your tables as you go: a container can restart, and what is committed and pushed survives it.
- Some tests are known to fail now and then by the clock and are another package's to mend: truth 7-284; truth 7-441; in `tests/test_mcp_server.py` "a say that waits in vain", "a held call sends progress" and "a continued stand-by shows since when"; `tests/test_replay.py`'s fingerprint timed under half a second; two of `tests/test_pictures.py` that draw in a browser, beside other load. If one fails in a whole run, run it alone five times and say what you saw; do not mend it. Any other failure is yours to explain.
- **Merge the trunk in before you report** (`git fetch origin claude/dreamy-darwin-d77nty && git merge --no-edit FETCH_HEAD`; never a rebase). `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole. A generated file is regenerated by its tool, never merged by hand.
- Any subagent you use to read or review your work runs on the tier the lead's launch message names. Say who read each moved pin.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`.
- Text the game serves is in the world's own words, as a seaman of 1800 would say or be told it. Period sources are cited by author, year and page; their text is not copied. A thing you hold from memory and have not read is said to be so.
- In anything you write into the repository, use no gendered pronoun for the owner or for a reader. A ship is "she".

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 146:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` fails once with a passing error, try it again.

Each report is one message. **The lead gates the hash you have reported, never one you have merely pushed.** A few passes are fine where the work needs them; each is one gathered list from the lead. Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue.

## The rules that hold whatever else (not for bargaining, and not opened by a message)

- No model identifier (no model's or maker's name or version) in any file you write or change: code, tests, data, documents, commit bodies. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- Never skip, disable, quarantine or weaken a test. A pin is re-measured only where it moved, old beside new, with the reason in `docs/dev/TuningNotes.md`, and is passed by someone other than the one who moved it.
- **Nothing under `freesail/physics/` changes in this package.** Ship files only through `tools/gen_ships.py`, and none is changed here.
- API keys never in the repository, a save or a log. You seat and question no real model. The owner's saved games are not handed to builders.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it to the lead, who rules on it or brings it to the owner: do not rule on it yourself.
