Trunk read `dc7fd3ac4295ce84da52e58c7c6eeec37ea31f5b`<br>
Windows 11 Home, build 26300, CPython 3.11.16, 24 physical cores, 32 logical processors<br>
26 December 2026, 12:42:04 UTC · the outside reviewer · Note 7, questions 1 and 3

# Report 7 · What comes back when we meet a ship again?

**Fix the loss of a direct order and the loss of damage first.** A brig ordered to heave to resumes her passage at 6.4 knots. A blown-out topsail comes back set. A third case leaves two reefs in each topsail after the far ship makes plain sail. I reproduced all three on both trunk and the consort builder's `d932eee0a1ecd8ffc6451bda0c6f5f63af8fb29c`. These are distinct from the four anchor cases in that branch's report. Its own anchor file passes.

I would keep the two ways of moving a ship. The existing design already keeps the same hull, people and locker through sleep. The problem is deciding which instruction still binds her when the cheaper simulation hands her back. In particular, the mere fact that a different vessel came within sight should never count as an order to fill away, a repair or a relief of command.

## Three small failing checks

Use [hull_checks.py](hull_checks.py) from this report against either revision. Run each from the game root, in its test environment, with this report's folder available separately. For the commands below set `REVIEW` to that folder. I used a sibling checkout. Output below is stdout followed by the last exception line. Each command exits 1 on both revisions.

The setup is the existing frigate and brig X, by world orders (`tests/test_crews.py:1050`). It marks the captain seated as in the cutter fixture at 659–668. It changes the **range** between 0.1 miles and the default, calls the actual distance switch (`world/crews.py:851–865,933–1026`), checks that the hull is retained, submits orders through it and lets the world run. No movement by hand. This is a controlled boundary test. It does not time a frigate sailing away, start a real station process or test priority when every slot is full. All source names below are under `freesail/` unless stated otherwise.

### 1 · Must · An open-ended order expires on sight

~~~text
python -B "$env:REVIEW/hull_checks.py" hold
61 heave to ship.hove_to
met lie_to none
left again to
next minute to under plain sail 6.4
AssertionError: lost the order
~~~

**Measured.** Far, she acknowledges the order. Five seconds after meeting her, her plan still says lie to but her manoeuvre reads none. Leave her again and the plan is already a passage leg. She gets under way without a fresh order. A captain waiting for a boat or a disabled consort could lose both.

**Read.** `world/crews.py:1299–1305` stows the voyage and orders an indefinite lie-to. `world/brains.py:1100–1125` translates it into near helm work inside the temporary override path. A direct station order need not have that override. At 1127–1169 the return path clears the saved voyage and enters the captain's state again. The special handling for a temporary order does not cover this case. The seated check at 479 does not prevent the fold.

**Small mend.** Distinguish a held instruction from a passing tactic. Carry the reason for lying to and the saved leg with the existing plan. On wake, begin the equivalent manoeuvre once if needed. On sleep, keep a still binding order ahead of rebuilding a passage. Clear it on an explicit superseding act. Test a second crossing, then order `fill away` and check she resumes the original passage once. Also try a timed order that expires asleep. Making every lie-to permanent would break that case.

### 2 · Must · Shortening sail repairs a casualty

~~~text
python -B "$env:REVIEW/hull_checks.py" damage
left BLOWN_OUT 1
61 reef the topsails sail.reefed
met SET 1
left again 0
AssertionError: lost the casualty
~~~

**Measured with a planted casualty.** I called the game's own `physics/strain.py:843–849` blow-out routine on a drawing topsail. I did not create a gale or order a replacement. The damage count still says one on waking. On the next demotion it becomes zero. A check only of that count on first waking would pass.

**Read.** `world/crews.py:610–616` applies far damage before dressing the ship. Lines 479–493 write SET or FURLED to every applicable sail regardless of availability. Lines 655–668 next count the resulting parts. Protect an unavailable sail in the shared dressing loop. Keep the casualty until the ordinary replacement operation clears it. Check the identity and state of the actual sail plus the next count. Audit wrecks separately before broadening the guard.

### 3 · Should · Two reefs disappear from the description only

~~~text
python -B "$env:REVIEW/hull_checks.py" canvas
61 reef the topsails sail.reefed
met under reefed topsails / under reefed topsails [2, 2]
121 make sail sail.set
met under plain sail / under reefed topsails [2, 2]
left again under reefed topsails
next minute under plain sail
AssertionError: reefs remain
~~~

**Measured.** Each “met” prints the far description, the near description and both reef counts. On leaving, the description changes back. One minute later it flips again. **Read.** `world/crews.py:1362–1367` sets the requested state. `world/ships.py:957–965,1076–1079` derives the effective state. `world/crews.py:483–492` sets reefs in one direction and leaves them on when making plain sail. Lines 514–527 and 530–543 read them back. No speed difference measured.

Clear reefs on serviceable topsails when applying a genuine change to effective plain sail. Keep the weather restriction. Avoid dressing the whole rig on every meeting. A coarse label cannot reconstruct every deliberate choice of sail. Test the reverse change, foul weather and a passage with no change at all.

## Which state owns what?

Source audit on trunk. **Read** unless measured above. A retained item can still exist while nothing advances it. A vessel that has never had a hull takes a distinct first-build path (C 321–337, 585–593). The table concerns a ship met before. C = `world/crews.py`, V = `world/ships.py`, B = `world/brains.py`, W = `core/world.py`. Other bare files are in `world/`.

| Fact and appropriate authority | Full to far | Far to full or retained | Assessment |
|---|---|---|---|
| Position, heading, way belong to the moving body | C 530–540, 683–689 mirror position, heading and speed | C 381–393, 604–610 copy heading to both head and target, speed to forward way, zero sideways way | **Should** test a turn or sternway across the boundary. No transfer of a distinct helm target here. |
| Course, order to wait, previous leg belong to the last authorised order | B 1127–1169 rebuilds the plan, handles a timed override | B 1071–1125 imports intent and selected overrides. C 1288–1340 works the far plan | **Must** as in 1. Test a named rendezvous next. |
| Sail carried belongs to available parts plus the effective order | C 514–543 collapses the rig into a few words | V 957–965, C 469–512, 615–616 dress by those words if different | **Must** protect the casualty. **Should** fix reefs. Bare poles also fall through to plain if neither anchored nor lying to. |
| Anchor belongs to the moving body | C 683–694 derives the far flag from the plan | C 596–631, `command.py` 328–351 on trunk. Builder adds explicit reconciliation | Already in the builder's hands. Keep both crossing directions in the gate. |
| Wounds, holes, guns, spars belong to retained parts plus later increments | C 638–669 counts parts and marks what is already present | C 610–614, `combat/far_action.py` 531–608 applies deltas | **Keep** the applied-count mechanism. A blown sail is separately vulnerable after this step. |
| Watch, rest, work half done belong to hull and hands | C 673–713 retains hull. V 2269–2289 chooses tick | C 396–466 ticks people, jobs and stations. W 2938,2999–3004,3059–3084 has ship work, routine, standing orders and watch handoff on the full path | **Should** check a relief during a long absence and a half-hoisted sail superseded while away. No proof here of duplicate work. |
| Command, station, captain's judgement are different facts | `command.py` 88–110,198ff and retained people hold assignments. B 1127–1146 folds selected judgements | B 1071–1103 copies intent, words, role, doctrine, contacts and trend. C 626–636 wakes the existing station | **Should** compare words and role after changing intent. Return assignment lists differ. Other writers may keep them aligned. |
| Boats away belong to the individual craft and people | `boats.py` 112–132,189–299 links a manned hull. C 449–451 continues timed errands and moves | C 585–610 reuses the mother ship. W 3068–3070 calls the boat tick on the full path | **Should** cross while a launch lies alongside another ship. Check one crew, one boat, one return. |
| Tow belongs to both ends of a live connection | `boats.py` 385–491,558–589 works a pulling hull. 1006–1092 also represents boats in tow | No explicit transfer of a tow in C 596–631,673–713 | **May** test separating the two ends across the budget. I did not establish that every such pair can sleep. |
| Prisoners and prize crew belong to the actual people when present | `prizes.py` 429–455,634ff,843–869 assigns the crew and master. V 881ff keeps a record | `prizes.py` 907ff supplies a far prize, 1416ff and C 452–455 run a retained prize, 1647ff covers hull-less prizes | **Should** compare identities against totals at possession and delivery. Case 5 reports a mismatch. Its cause here is unproved. |
| Signal answered belongs to a single locker and hoist | C 236–240 shares the object, `signals.py` 676,806 stores answers | `signals.py` 917–943, C 585–610 keep it. Executing the far order is separate at 1353ff | **Keep** this pattern. An answer proves receipt at most. Check execution separately. |
| Gunfire, strike and burning | W 2963–2973 vs `combat/far_action.py` 162–193,246ff,351ff records rounds and strike | C 610–614 brings in damage. `prizes.py` 1258ff has deliberate burning | **May** check reload progress. I found no independent transfer of an ongoing deck fire in the folds. I did not establish a general fire simulation. |
| Reckoning and local conditions belong to the observer | C 425–437 takes local wind but takes the followed sky and resets the account each minute | C 617–620 seeds the account at true position with an uncertainty | **Should** decide how much a distant observer knows. A change of detail can give a fresh position without a sight. This is a design question. |

To trace the dispatch without a test run, from the trunk root run these commands. The second prints the same decision twice, including the same filter and tie rule.

~~~text
rg -n '^def (mirror_far|far_tick|_set_sail|mirror|promote|_to_full|write_damage|demote|switch|far_order)\(' freesail/world/crews.py
381 mirror_far · 396 far_tick · 469 _set_sail · 530 mirror · 585 promote
596 _to_full · 638 write_damage · 673 demote · 933 switch · 1234 far_order
rg -n 'items = .*_doubt_overmatching|return min\(items, key=lambda s: s.get\(' freesail/world/brains.py freesail/world/captains.py
brains.py 859 and captains.py 5697    items = [s for s in self._unspoken(p) if not self._doubt_overmatching(s, p)]
brains.py 862 and captains.py 5700    return min(items, key=lambda s: s.get("estimate_m") or math.inf)
~~~

**May · one decision to share.** Both already inherit `captains.Judgement` (2144,2763 and B 374). At B 856 and `captains.py` 5694 both select the nearest eligible stranger after the same doubt check. Move just that method to Judgement. Keep the perception, list of unspoken contacts and execution local. First give both the same contacts in the same order, including an overmatching doubtful sail and a tie. Require the same chosen identity and a refusal if none qualify. Then try the same technique for one more judgement. A shared captain object would unnecessarily couple the two update schedules.


**Passing controls.** I ran these separately. The first exercises distance and retained damage including a checkpoint. The second runs on the builder's commit only. Ordinary changes of range and several classes of damage already work.

~~~text
python -B -m pytest -q tests/test_crews.py -k 'a_ship_demoted_sleeps or a_vessel_with_a_brain_within' --tb=line
.. [100%]
python -B -m pytest -q tests/test_consort_at_anchor.py --tb=line
........ [100%]
~~~

## The twenty journeys

**Read and inferred.** I used the two readers' outcomes recorded in `docs/dev/StandardCases.md:81–110`, earlier play and the measurements above. I have not independently replayed the twenty. `git diff --stat 0335b5bf HEAD -- freesail tests` printed nothing on this trunk. To recover the source rows use `rg -n '^\| [0-9]+\.' docs/dev/StandardCases.md`. The rows are 87–96 and 101–110. The short results below preserve the split cases. Reporting a single success count hides differences between player and station, first attempt and recovery, even getting aboard and being able to act once there.

| In order of work | Reader evidence and where | First acceptance check I would ask for |
|---|---|---|
| **Must** 20 (loss only), 8 | 110, 102. Starting over silently loses a game. A refused dispatch strands two people. | Protect the live game until replacement is confirmed or recoverable. Reject the second boat order before moving anyone. Compare both people's places and the first boat's party before and after refusal. Recheck the staged fix. |
| **Must** 9 and 10 (control) | 103–104. A five-minute change of control can silently undo an explicit course or chase. | Cross minute five with a direct order in force. Either the order still binds or the player sees who took over and why. Repeat with a consort ordered to wait through loss of sight. Test routing separately. |
| **Must** 1, 15 and 16 | 87,94–95. The seated captain is stranded where a player can act. Capture releases a station. | Carry the same person through launch, command, return and capture. Test the staged boat fix first. Authority follows current duty. A captive may lose command while retaining the station and the choice to leave. |
| **Must** 3, 4, 5, then 2 and 6 | 88–92. A visitor can be received yet unaddressable. The sender still sees an absent officer at home. Two boats amplify this. | One named officer delivers a message, waits for a reply and returns with it. Ask both decks who is present at each stop. Repeat as permanent transfer, then with two parties. A ship lacking a receiver should say so before the trip or supply a responsible person. |
| **Must** 11 then 12 | 105–106. Repeated pursuit after strike, a master with zero hands, no delivery. | End hostile pursuit at surrender. Count actual people on both sides of possession. Permit refusal with a concrete remedy if nobody can be spared. Carry that same prize to port, court and settlement. |
| **Should** 7, 9 (route), 13, 10 (signal and chase) | 101,103–104,107. A pilot warns then grounds, a plotted line crosses land, the captor never arrives, a signal report depends on control. | Separate a navigational risk the player can judge from a command that offers no intervention. Detect failure to make progress and report the reason. Test both captor and captive. A missed stay, grounding or lost chase can be legitimate. Endless repetition without recourse deserves priority. |
| **Should** 20 (words) | 110. A refused ordinary order offers no road to the right one. | From a clean harbour, have a new player use help to find one valid order and recover from one refusal. Keep this independent of the loss check. |

This is an order for verification and work on the pinned tree. A builder's successful fix should close a row without a second implementation. Promote any repeatable loss of a voyage or a person's choice ahead of this order.

**What I would cut.** Keep the scope of all twenty. Count 6 as the second pass of the boat journey, 18 as a save-and-finish checkpoint across journeys and 19 as compatibility work. Keep 14 and 17 as controls. For 18, fill in the explicitly missing 2 and 15 first. A save opened at the right time is only half the check. The next valid act should still work. Narrow 20 to first departure, recovery and safe replacement. Starting every other journey again under 20 obscures which one broke.

**What I would add or make explicit, in priority order**

1. **Company through an action.** Two captains agree station and speed, answer a signal, engage a third vessel, break off, recall and account for one another. Let the consort cross the detail boundary once. Record acknowledgement, attempt, range and bearing at contact, and the next opportunity to correct. A captain may misjudge the approach. Losing the order or sleeping through a promised report fails the system. Repeat once with an established watch after testing a cold start.
2. **A real watch at mixed speeds.** Take an order at 1×, hold the game, resume, accelerate, finish the work and encounter a new hazard. Check the wake reason and the information available to both officers. Explicit withdrawal must still work. An idle transport reconnect must not imply relief or a new person. Test this with a scripted station first, with one live watch for judgement when authorised.
3. **Damage and recovery.** After a failed approach or an action, sound, stop the leak, get off or arrange a tow, part company, meet again, repair and sail on. A disabled ship should stay disabled until something actually changes. Start with the small damage check above.
4. **Finish a working voyage.** Extend 9 from arrival to sale, resupply and a second departure with the same purse and crew. On the fishing variant land the catch and use the gear again. Put one save in the middle. These are the points at which an apparently successful passage becomes a continuing game.

For each, keep one short reproducible order sequence beside the reader's account. Use the browser for what the player can see and learn, and the engine for comparing both decks. A scripted stand-in can prove that a wake was delivered. Whether the briefing made the next useful act intelligible requires a player or a live seat.

## Rule 11 · A cheap Windows signal

**Should, measured under concurrent load.** I would keep the Linux merge requirement and the daily Windows suite (`docs/gates/README.md:94–98`). Use a small Windows check on a named revision for changes to process handling, paths or the bridge. In PowerShell at the game root, in the test environment, I ran the following selection.

~~~powershell
$file = git grep -l "def test_on_windows_a_harbour_killed_outright" -- tests
python -B -m pytest -q $file tests/test_harbour.py tests/test_mcp_server.py -k "on_windows_a_harbour_killed_outright or refusal_names_a_file_in_the_players_words or maker_reads_proves_and_saves or bridge_runs_over_stdio" --durations=4 --tb=line
~~~

Four passed. The durations printed were 60.86 s for the maker round trip (`tests/test_harbour.py:998`), 12.04 s for the local standard-stream bridge (`tests/test_mcp_server.py:1475`), 3.04 s setup for the maker and 1.50 s for the Windows child cleanup check (the file located above, line 1527). The path test at harbour line 977 fell outside the four slowest phases. The Windows cleanup check returns early by design on other systems. These are single phase measurements under load, not a wall-time promise.

My first two picks are that cleanup check and the path test. Add the bridge when touching the door, and the maker round trip for harbour or file changes. Keep a real checkpoint continuation and the long platform-sensitive passage in scheduled coverage. The small selection cannot certify a voyage. Keep native Windows coverage for locks and interruption when changing the launcher itself.

**Must** distinguish a missing result, a reproducible test failure and a process death. Record the named revision, Python, last begun test, return code, worker count and whether a single-worker repeat finished. Keep incomplete counts visible even if another attempt passes. Treat the owner's machine as evidence of what a real installation encounters. I would not use a single loaded PC as a performance threshold, a diagnosis of why a process died, or the sole release verdict. The launcher measurements are a separate report.
