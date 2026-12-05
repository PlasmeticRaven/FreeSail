# Package 134: the anchor's cable (carried faults 40, 48 and 52)

You are the builder of one package of FreeSail, a text-first simulation of the age of sail (Python 3.11, the package `freesail`). The lead of the project wrote this brief and gates your work; the owner of the project decides what is the owner's. Read `docs/dev/CarriedForward-M7.md` section 4 (faults 38, 40, 48 and 52 whole) and section 8 (the owner's measure), `freesail/physics/anchor.py` whole, and `tools/fault38_proof.py` with the part of `docs/design/Report-Package90-Engine.md` that describes it.

Your branch is `claude/pkg-134`, made from the trunk `claude/dreamy-darwin-d77nty` as it stands when you begin. New truths are numbered **7-830 to 7-839**; use no other number. Your report is `docs/design/Report-Package134.md`.

## What this is

A ship at a single anchor in a tideway does not ride as a ship rides.

- **Fault 40.** The cable pulls only once it is straight beyond its scope, and has no weight in the water (`cable_forces`). So she runs across her swinging circle on a slack cable, fetches up at its end at a knot and more, and is spun through a whole circle about every twenty minutes. At each snub her anchor comes home along the cable until the pull equals what it holds, and is never judged dragging (a frigate 112 m in twenty-five snubs through a tide). At a take-up of a ship lying at anchor the helm goes on steering to the waking's course, the rudder hunting hard over each way.
- **Fault 52.** In a windward tide she ranges about for hours and the log says it once, at the turn, and then nothing: a player reading it believes she lay still. Nobody tends her. And at Lisbon the port's own directions say that a single anchor drags in the ebb and every ship moors with two: a part of what was measured there is the port's truth.
- **Fault 48.** A ship that takes the ground getting under way from her anchor is told "Under way on the starboard tack ... full and by" while aground.

## The owner's measure, which is yours

The owner, on 4 December 2026, of the rules by which the game's ships are handled: "What we should seek, as far as rules-based captain behavior goes, is "good enough", perfection or all edge cases not necessarily needing to be covered, at least not painstakingly. The ships don't need to sail themselves, and the orders don't need to automatically perform the perfect sailing maneuver for every situation, the way they are utilized must be corrected if anything."

Read for this package: she is to ride to her anchor well enough that a seaman would know the sight (she lies to wind and tide, swings at the turn, snubs seldom, drags where she ought and is told so). She need not be tended by an officer of the watch through every weather tide. Where an order already serves a ship (a second anchor at Lisbon, more cable veered), look first to what the player is told. Do not chase every port and every hull to perfection: mend the equation's fault, measure what it moved, list what is left.

## Your scope, and it does not grow

1. **The cable's pull** (fault 40): `freesail/physics/anchor.py`. **This is a physics equation, and it is shut without the owner's word. You change no line under `freesail/physics/` until the lead has brought your step 0 to the owner and written back.**
2. **The anchor coming home** (fault 40): when a snub brings it home it is either holding or dragging, by one rule, and the log's account agrees with what the anchor did.
3. **The helm at a take-up of a ship at anchor** (fault 40): left amidships, as the coming-to-anchor leaves it.
4. **What the log says of a ship ranging in a weather tide** (fault 52): after your mend of the cable, measure how she rides on the ebb against the wind. If she still ranges, the deck says so in a seaman's words, seldom (not every snub), and names what serves her if an order does. You build no officer who tends her.
5. **"Under way" said of a ship aground** (fault 48): the line is true, or is not said.

Not yours: mooring with two anchors as a new evolution; a port's data (if you find a port's figure wrong, report it); the game's captains; anything a lateen hull does differently; `freesail/physics/` outside `anchor.py`; any ship file.

## The steps

**Step 0, a ground report in ONE message, before anything under `freesail/physics/` is touched.**
- Each fault reproduced on the trunk: the exact ship, place, wind, tide and orders, the lines of the log as they came, your figures (way over the ground, circles turned, metres the anchor came home, cable load at a snub).
- **The equation you propose for the cable, written out, with its source** (author, year, page or section; a hemp cable's weight in water and its stretch from a period or an engineering source; a figure with no source is marked JUDGEMENT with its ground), what it replaces, and what you chose not to model and why. Say what it costs each tick.
- The rule you propose for an anchor that comes home, with a seaman's source for when an anchor is said to drag.
- What you expect to move: your best count of pinned tests, and which recorded days and shipped scenarios lie at anchor.

**While you wait for the lead's word, build fault 48 and the helm at a take-up,** which touch no physics. The lead's answer comes as one message; it may narrow what you proposed.

**Step 1, the build, reported as ONE hash.** Each new truth fails with its mend taken out: show it by a changed copy for each, in a table in your report.

## The gate is every ship that lies to an anchor

- **`tools/fault38_proof.py` over every ship file and its ports, the trunk beside your hash,** the two tables in your report: metres each anchor came home, whether she was judged dragging, her way over the ground, circles turned. Extend the tool if it does not measure one of these, and commit it.
- **Through a tide and a turn:** at least Carrick Road (a cutter, a frigate, a three-decker) through thirteen hours in 10 kn from the south-west, and the road of Belém at Lisbon through an ebb at single anchor and with the small bower let go as well. At Lisbon a single anchor may still drag on the ebb: that is the port's truth; say what yours does and why.
- **A gale at anchor:** a ship with a good scope in a rising wind drags when the pull passes what the anchor holds, and not before, and is told. Old beside new.
- **Everything that moves, old beside new, with the reason,** in `docs/dev/TuningNotes.md` under "Package 134". Every moved pin is passed by a reader other than you, told to check that nothing was weakened. Truths pin states, counts and bands, not digests of worlds.
- **Proof that nothing else moves:** a ship that never lets go an anchor sails as on the trunk, line for line (`tools/handling_proof.py`'s `orders` suite on both trees reads the same).
- **Declare first, in your report, every difference in what a player or a model's seat is served.** An undeclared one holds the hash.
- **Early, before your rule is final: run the fast tier whole and the slow tier whole once as a discovery pass,** and tell the lead what moved. A change to how every anchored ship rides is read by every recorded day that anchors.
- **A section "what was measured on which tree"** in your report: for each table, the commit it was measured on and whether it was measured again on the hash you report.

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

Report to the lead by `create_trigger` (persistent_session_id `session_01DTAvj6mwzAZMm2fER1Bi3U`, initiation `human_request`, a short name, **your whole message as the trigger's own prompt**, beginning "From package 134:", and no `run_once_at`) and then `fire_trigger` on the id it returns, **with no `text`**. If `create_trigger` fails once with a passing error, try it again.

Each report is one message. **The lead gates the hash you have reported, never one you have merely pushed.** A few passes are fine where the work needs them; each is one gathered list from the lead. Your own estimates of time are not deadlines. Correct in your next message anything you told the lead that proved untrue.

## The rules that hold whatever else (not for bargaining)

- No model identifier (no model's or maker's name or version) in any file you write or change: code, tests, data, documents, commit bodies. The one exception is your own commit attribution lines. Do not set a commit's author by hand.
- Never skip, disable, quarantine or weaken a test. A pin is re-measured only where it moved, old beside new, with the reason in `docs/dev/TuningNotes.md`, and is passed by someone other than the one who moved it.
- **Under `freesail/physics/` you change `anchor.py` alone, and only after the lead's word on step 0.** Ship files only through `tools/gen_ships.py`, and none is changed here.
- API keys never in the repository, a save or a log. You seat and question no real model.
- Push only to your own branch. Never push to the trunk or another session's branch, never force-push, never rebase a pushed branch. Do not open a pull request. You start, re-run or cancel no workflow on any branch but your own.
- If something outside this scope blocks you, or the scope proves larger than it reads, stop and report it: do not rule on it yourself.
