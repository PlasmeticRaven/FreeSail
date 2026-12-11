# Package 136: friend and foe, and the fight's small words (the owner's notes 13, 14, 22 and 25 of 10 December)

You are the builder of one package of FreeSail, a text-first simulation of the age of sail (Python 3.11, the package `freesail`). The lead of the project wrote this brief and gates your work; the owner of the project decides what is the owner's. Read `docs/playtests/2026-12-10-owner-notes-and-saves/README.md` (the owner's notes) and, in `TRIAGE.md` beside it, notes 13, 14, 22 and 25 and section 2's items 1 and 6: the evidence with its ticks and lines, and the code as a reader read it. Read `docs/dev/CarriedForward-M7.md` section 4 for what is already carried of the captains (faults 19, 55, 57, 64, 65, 78).

Your branch is `claude/pkg-136`, made from the trunk `claude/dreamy-darwin-d77nty` as it stands when you begin. New truths are numbered **7-880 to 7-899**; use no other number. Your report is `docs/design/Report-Package136.md`.

## What this is

In the owner's play, ships of one nation and one squadron fought each other, and the player's own consorts fought the player.

- **The private signal's verdict is final after five minutes, and nobody is told the clock runs** (note 13; `freesail/world/signalling.py`, `_judge_challenges`; `freesail/world/signals.py`, `answer_wait_s`). A challenge is judged once. A man-of-war under the captain's own colours who has not answered in time is "a man of war under false colours, an enemy"; a right reply seen later changes nothing; nor does her being of his own company (his own state line says "in company with" her), her signals read and answered, or her hail. A rules captain's own reply is queued behind all-hands work ("'Make the signal' will follow 'heave to'"), so consorts fail each other. The player's log says only that the signal is made: not that an answer is due, nor by when. In one save the frigate and the brig-sloop each judged the player's razee an enemy at the seventh minute, answered her signals all morning while "engaging" her, and at four and a half hours opened fire and killed one of her officers; in another the same two fought each other and one took the other as a prize.
- **After colours are struck the musketry goes on** (note 14; `freesail/combat/action.py`, `strike` and `_watch_struck`: the battery is held, the marines and small arms are not; `_watch_changed_hands` does hold them).
- **`engage` by name is its own older matcher** (note 22; `freesail/orders/gunnery.py`, `_mark`): "engage a ship of the line" took a struck corvette (a frigate's word "ship" is inside it); "engage a sixty-four" in every spelling was refused in words that list "a sixty-four" as in sight; "on the larboard bow" was read as a side; a struck ship can be taken as the mark. The one resolver the game has for a sail named by words (`freesail/world/lookout.py`, `sail_named`) serves the glass, the hail and the bearing, and not `engage`.
- **Nothing clears `fire on the up roll` or `fire on the down roll`** (note 25; `freesail/orders/gunnery.py`, `_roll`), and two of its synonyms in `data/vocabulary.yaml` ("uproll", "downroll") are refused.

## The standard to build to (put to the owner by the lead on 10 December; the owner approves this brief)

**The principle: a rules-based captain never fires first on a ship that shows his own nation's colours. Doubt makes him wary; only a hostile act makes him fight.**

1. A consort makes the private signal and the answer comes late: she holds her fire and keeps the question open. **A right reply seen at any time clears the ship.**
2. Two ships of one squadron or company: neither judges the other by the private signal alone.
3. A captain challenged while his hands are at other work: **the reply goes up at once.** It does not wait behind an evolution.
4. A challenge made to the player's ship: **her log says that an answer is due, and what a man-of-war makes of silence.**
5. A man-of-war under his own colours who never answers: **he is wary of her** (he clears for action, keeps his distance or closes to hail) and **he fires only if she fires, shows an enemy's colours, or will not answer a hail either.**
6. A ship that has struck: nobody fires on her, guns or small arms, and `engage` never takes her.

The owner, on 4 December 2026, of the rules by which the game's ships are handled: "What we should seek, as far as rules-based captain behavior goes, is "good enough", perfection or all edge cases not necessarily needing to be covered, at least not painstakingly. The ships don't need to sail themselves, and the orders don't need to automatically perform the perfect sailing maneuver for every situation, the way they are utilized must be corrected if anything." Read for this package: mend the rule that makes friends fight; do not build a new art of recognition.

## Your scope, and it does not grow

1. The private signal's judgement, by the standard above: a verdict that a right reply reopens and clears; never "an enemy" from silence alone under his own colours; never against a ship of his own company or squadron on the signal alone; the reply not queued; the player told.
2. A strike holds the small arms, both ways round.
3. `engage` through `sail_named`, with its side words kept, the hyphen and the spoken forms of a rate ("sixty four", "sixty-four", "a ship of the line"), never a struck ship; a refusal that does not list what it refuses.
4. An order that clears the roll (`fire level`, `fire as they bear on any roll`, or what the vocabulary's own pattern suggests: say which and why), and the two synonyms.

Not yours: convoys, a line, following a leader, when to fight or flee (the captains' later pass, with the owner); who may haul down the colours and re-hoisting (a later package, the owner's ruling given); the lookout's line for a fight between two other ships (a later package); what a model's station is woken by; the viewer; a merchant set up with a cruiser's errand (fault 78: report what you see of it).

## The steps

**Step 0, a ground report in ONE message.** Each of the four reproduced on the trunk by scenes of your own (rules captains only, no station held; the owner's scenario "Small Convoy Encounter" is not in the repository: build the like from `data/scenarios/`, three ships of one nation in company and one stranger): the orders, the ticks, the lines as they came. For the private signal: every place its verdict is read (who becomes whose enemy by it, and what is served of it to a station: `signal.private_judged` is served), your proposed rule in ten lines against the six of the standard, **what a seaman of the time did on a private signal unanswered, and on what source** (author, year, page), and your count of the pinned days it would move (the convoy's truths 7-152 and 7-153, the trials, the first action, every recorded passage with a challenge in it). Then build 2, 3 and 4 without waiting; **wait for the lead's word on the private signal's rule**, which comes as one message.

**Step 1, the build, reported as ONE hash.** Each new truth fails with its mend taken out: show it by a changed copy for each, in a table in your report.

## The gate is every day with a challenge or a strike in it

- **Everything that moves, old beside new, with the reason,** in `docs/dev/TuningNotes.md` under "Package 136". Every moved pin is passed by a reader other than you, told to check that nothing was weakened. Truths pin states, counts and bands, not digests of worlds.
- **The scenes of the standard, each a truth:** the six, with ships of one company, a late right reply, a captain at all-hands work when challenged, the player's log, the silent man-of-war (no shot from him in two hours unless she gives him cause), the struck ship.
- **Every shipped scenario with two or more ships, left to itself two hours, the trunk beside your hash:** no ship fires on a ship of her own nation's colours on your hash; list every scenario where one did on the trunk. Every line that differs, with its reason.
- **The five trials and the recorded days of the slow tier:** which moved, old beside new.
- **Declare first, in your report, every difference in what a player or a model's seat is served** (the new line on the log; a verdict line that can now be followed by a clearing line; `engage`'s answers). An undeclared one holds the hash.
- **Early, before your rule is final: both tiers whole once as a discovery pass,** and tell the lead what moved.
- **A section "what was measured on which tree"** in your report.

## How the tests are written

- A test does not check a rule with the function that chose the answer: it reads the ship's state or the log by itself.
- No test asserts on the wall clock, sleeps to wait for something, or loops without a bound.
- A band has its source or its measure beside it (old beside new where it moved), and is no wider than the measure needs.
- The slow mark is given in `tests/conftest.py`'s lists, never by a decorator in a test file.

## How you work

- **Python 3.11 for every run you report** (say which interpreter you used). Lint: `python3 -m ruff check .` and `python3 -m ruff format --check .`. The fast tier: `python3 -m pytest -n 4 -q -p no:cacheprovider`. The slow tier adds `--slow -m "not pace"`.
- **Before you report your hash, both tiers have passed WHOLE on that hash,** counts and times in your report. Run long tiers in shards (`FREESAIL_SHARD=i/n` in the environment) as tracked background tasks, never as `cmd &`, never with a limit they cannot meet. Commit your tables as you go.
- Some tests are known to fail now and then by the clock and are another package's to mend: truth 7-284; truth 7-441; in `tests/test_mcp_server.py` "a say that waits in vain", "a held call sends progress" and "a continued stand-by shows since when"; `tests/test_replay.py`'s fingerprint timed under half a second. If one fails in a whole run, run it alone five times and say what you saw; do not mend it. Any other failure is yours to explain.
- **Merge the trunk in before you report** (`git fetch origin claude/dreamy-darwin-d77nty && git merge --no-edit FETCH_HEAD`; never a rebase). `docs/dev/TuningNotes.md` conflicts are resolved by keeping both sides' sections whole. A generated file is regenerated by its tool, never merged by hand.
- Any subagent you use to read or review your work runs on the tier the lead's launch message names. Say who read each moved pin.
- Do not edit `docs/dev/M7-WorkPackages.md`, `docs/dev/ShipsNudge.md`, `docs/dev/CarriedForward-M7.md`, `docs/DesignProposal.md`, or anything under `docs/agents/consent/` or `docs/agents/ConsentBrief.md`.
- Text the game serves is in the world's own words, as a seaman of 1800 would say or be told it. Period sources are cited by author, year and page; their text is not copied.
- In anything you write into the repository, use no gendered pronoun for the owner or for a reader. A ship is "she".

## How you report

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 136:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` fails once with a passing error, try it again.

Each report is one message. **The lead gates the hash you have reported, never one you have merely pushed.** A few passes are fine where the work needs them; each is one gathered list from the lead. Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change: code, tests, data, documents, commit bodies. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- Never skip, disable, quarantine or weaken a test. A pin is re-measured only where it moved, old beside new, with the reason in `docs/dev/TuningNotes.md`, and is passed by someone other than the one who moved it.
- **Nothing under `freesail/physics/` changes in this package.** Ship files only through `tools/gen_ships.py`, and none is changed here.
- API keys never in the repository, a save or a log. You seat and question no real model: a held station in a test is the scripted fake's. The owner's saved games are not handed to builders: what this brief quotes of them is all you have of them, and you reproduce by scenes of your own.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
