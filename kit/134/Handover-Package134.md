# Hand-over: package 134

By package 134's builder, 25 and 26 December 2026, for the session that takes the work on. It holds the state of each branch, how to work here, and the traps met. The rulings up to 03:13 of that day are in `Rulings-Package134.md`: read that first. What the lead ruled after it is in section 7 here, and holds where the two differ.

## In brief

- **This page is on `claude/pkg-134-kit`,** beside the scripts, the patches and the draft reports (`kit/134/README.md`). The rulings page it leans on is on `claude/pkg-134-design`.
- **Nothing is merged by this package.** You push to its own branches, name a hash to the lead, and the lead stages it.
- **Start with** `docs/dev/MilestonePlan.md` and `docs/gates/README.md` on the trunk, then the lead's last message, then section 2 here. As this is written (26 December, 13:40) stage 6 is being cut for a play copy, and **404 (b99d9011) is all of ours that goes in. The guard was named for it and taken out at 13:32:** both its readers say not yet. It is first next week, with 492. Nothing more is named till then.

## 1. The branches

All begin `claude/pkg-134`. "Named" means reported to the lead as ready.

| Branch | Tip | What it holds | State |
|---|---|---|---|
| `-waking` | 0d43046d | 315 and 341: ships asleep and awake, names that no longer stop the game. Joined there with the chart session's mend | Named and taken into the lead's stages |
| `-prize` | 70e94d2b | 221 and 372: a prize goes home by herself, her court sits and her captor is paid | All of it is in `-anchor`. Push nothing more here |
| `-inport` | b6114b25 | 170's guards: no plan is sailed across the land, and a ship near her port finds her way in. 282 with it, which has since gone into `-anchor` | Pushed, not named. Its gate has an end still to run, and its report a last paragraph to write |
| `-anchor` | 854cb795 | **The one hash:** 315, 341, 282, the prize (221, 372), 313, "gone in", over the trunk's 7e5ae56e, with the ships session's 29c4e423. Named 25 December, 22:19, as bac12d8e, and cut into the third stage. Whole run 334 went red there by four known truths, all by 313, so the third stage goes on without it. Mended above in one commit: the frigate's book from the Downs to Spithead, and the merchant passage's pins measured again | Named 26 December, 06:11, and taken in bac12d8e's place, 06:14, for the fifth stage. Its push check (51906126305) is green: 13,577 passed, 144 skipped, one expected failure |
| `-company395` | b99d9011, and its report above it | 395: a far ship out of her set is not lost from the sea. 404 above it: a convoy is let go when her commodore is done with the sea. Joined with the one hash, and package 128's test of the retaking has its scene laid anew | Named 26 December, and passed by the view's reader at 11:48 with no must. Its three re-laid tests want the officer's reader. For stage 6 |
| `-road374` | c4dd333e4, and its report above it | 374: a captain asks before he orders his anchor, with the chart's three marks. In six commits: the guard, 413 (a heave-to goes before the lead), the way-off rule, the must of 23:27 (he knows the ground by chart and lead), refused short of the road he stands on for it, and the first part of 147 (he calls off a cast of his own that has no hands). Laid on the one above and on the chart session's 52b30ddd. Its code is beb32bf4a; above that it is joined with the chart session's a5a8b6ee (the lead's order, 12:41), the chart's manifest written anew by the tool's own `write_manifest` (`scripts/manifest_anew.py`), and has four tests more | Named 26 December, 12:33, as beb32bf4a, for stage 6, and the joined tip after it. **Taken out of the stage at 13:32: two readers, NOT YET.** What it wants is item 1 of section 2. The merchant brig for Lipari, wind 94°, is said plainly and was accepted by the lead: her cure is 482 |
| (patches on the kit) | | 147, the wider mend: any order to tack or to wear goes ahead of a cast of the lead. 482 above it: an evolution takes its hands from the setting of a sail. One hash of the two | Built, not named |
| (patches on the kit) | | Three hashes in a row on the guard's tip: `w492`, `w491_send_the_prize`, `w453_the_chase` (`w374_four_tests` is in the tip already) | Built, not named. Section 2 says what each wants |
| `-reach` | bb1a8c82 | 330 and 354: a danger reaches as far as its own size | Pushed. Not named. Two readers |
| `-track` | de87fd5f; the work is ahead of it, as a patch | 344 and 349, part (i): the ways out of port. Laid on the guard | The work is `patches/part1_0695a345_on_beb32bf4.patch` on the kit. Its gate has not been run on that tip, **and it has a must of its own: with it the Didon takes the ground off Bertheaume** |
| `-design` | (its own page) | The rulings and the design pages | Documents only |
| `-wait` | a patch | 312: a captain waits in the outer road for the tide | Built. Not sailed old beside new, no report |
| `-run` | a patch | 316 and 364: the noon of a ship asleep | Built, tests pass. The count of days is wanted |
| `-lead` | a patch | 360: the book's lead begins where the captain's casts stop | Built. Waits for the reach |
| `-pilot` | a patch | The pilot's nearer berth, and 347's words | Built on the reach. No report |
| `-kit` | (this page's branch) | This page, the observers, the trials, the patches, the draft reports | Never to be merged |
| `claude/pkg-134` | f65419d2 | The cable (40) | Goes to another builder |

The branches stand on one another: 404 on `-anchor`, the guard on 404, part (i) on the guard; and `-pilot` stands on `-reach`. If a must changes the lower one, merge it up; never rebase a pushed branch.

## 2. What is left, piece by piece

**Two orders from the lead stand over this list.** `docs/dev/MilestonePlan.md` on the trunk says which work is under the gate now open; the lead alone alters it. And: "a fault you meet beside your work that is the same on the trunk and is not on that list is told to me in one line and NOT built; I give it a number and a gate." (25 December, 08:22). "Two readers" and the like are the lead's words too.

### The order in force, 26 December, 12:26

The owner changed the order of work that morning: the standard cases (`docs/dev/StandardCases.md` on the trunk) come before every other carried fault. Rule 10 of `docs/gates/README.md` says how a fault is weighed, and how it is mended: where one job is done by two roads, one is made of the two, the report says which behaviour stayed, and a test plays the case. No new general model, and no module written again that works. Player B's report and scripts of the cases are `reader/STANDARD-CASES-B.md` and `reader/play/` on `claude/reader-standard-cases-b`. "If a fault breaks a standard case" it is ours before anything below it.

1. **The guard (374), first next week with 492.** Two readers said not yet on 26 December. What each found:
   - *The play reader, a fault of the rule.* Santa Cruz de la Palma by night, the wind on to the shore at 12 knots, 70 to 110 degrees, the topsail schooner left to her captain. Of thirteen starts three to five miles off, **five ships that lie safe on the trunk take the ground on the guard**, each at two knots, stern first, at her anchor. The plainest, four miles due east of the road at 20:00 with the wind east: hove to at 20:58, the anchor let go at 21:02 in 48 fathoms with 240 fathoms of cable, aground aft at 21:09. The trunk lets go at 21:01 in 31 fathoms with 155 and never touches, nor does 404. He asks whether there is ground, and not whether there is **water astern for the cable he will veer**. That question is the piece of work.
   - *For it, by the same reader:* of 24 other starts at La Palma the trunk goes ashore in 21, many at four to six and a half knots, and the guard in far fewer, mostly at two or less; at Port Orotava the trunk in four of six and the guard in none.
   - *Player B* (`reader/READING-beb32bf4a.md` at e6509cd6 on `claude/reader-standard-cases-b`): no fault in the rule. Three pinned days are red by one line's words, and on c4dd333e4 `test_road_too_deep`, "at the anchorage itself", case `ground-under-her-in-time`: the chart moved La Palma's road 440 m, so he heaves to first where the test asks that he need not. **The scene is to be laid again from the road's new place, and the assertion is not to be loosened.** An edge: the mark that a cast is his own outlives the cast, so another's deep-sea cast later, still waiting for hands, is called off as his.
   - *The pins.* Four days move, player B's three and the schooner's passage of gate 5b (413). They are measured on c4dd333e4 with their reasons in `patches/w374_pins_on_c4dd333e4_not_named.patch`, **not to be used as they stand**: the ships session's piece and the lookouts' heights move the same days, so measure again on the trunk as it then is. Another than the mover passes them.
   - *Before it is named again:* the two files that pin a captain's day, `tests/test_captain_trials.py` and `tests/test_known_truths.py`, their digest tests with `--slow` on the very hash; the slow tests of `test_road_too_deep.py`, `test_captains.py` and `test_ports.py` there too; the 42 captains beside the chart session's a5a8b6ee; the play reader's thirteen starts and its 24.
2. **492, first of the standard cases** (case 13: our own ship taken). A captor whose prize is astern shortened sail every twenty minutes for ever, and never reached Brest. With the patch the Didon keeps plain sail and comes to Brest's outer road at the 35th hour, and there **takes the ground at 48.3305 N, 4.7125 W**: the trunk's own captain strikes on the same spot when he is begun off Ushant. The cause is known: the last two marks before the road are two miles apart and each counts as reached at two miles, so both are struck off at once, and the straight line to the road crosses a shoal that dries (`scripts/bert.py`; section 3 of 492's report). A mark that is struck off early must leave a line with water on it to the next. That is in `captains.py`: ask first. Her whole passage of 48 hours is the test, and the lead's second test is case 12: the Amazon still goes to three reefs in the first hour, for her prize is slow. Eight shipped days have a set and are to be laid old beside new. One of the convoy and squadron truths was red and is not read yet.
3. **491's order** (case 12: a prize brought home): `send the prize to Falmouth`, which lets her go as she is let go off a port. Built. Wanted: what the court pays in the end, and its tests on the last code.
4. **453** (case 10: a chase): the helm keeps after her till an order gives it up. Built; `orders/chase.py` is new. Wanted: the naval cruise's test, old beside new, passed by a reader; the pins that move; its report's table taken again from one tree.
5. **Case 9, `shape a course for`** by the planner's legs, where the straight line crosses the land. Not begun. `World.submit` knows who gives an order and `navigation.execute` does not; the rules' captains give straight courses across the land in seven shipped days (`captive` most of all), so decide first whether theirs change.
6. **489** (he never sets a head sail again after a fight): in `captains.py`, only when the lead says that file is free. The ships session and the chart session go before.
7. **Part (i), 344 with 349:** the way out of a port. First its must (the Didon off Bertheaume), then its gate, then the thirteen ports. Two readers.
8. **147 with 482,** one hash. The merchant brig for Lipari is its test. The pinned days that move go to the lead first, old beside new. Two readers.
9. **483:** a far ship chases her own prize and puts out for her (`business.tick`, `_bound_away`).
10. **A line to change when next there:** `let go the anchor`, refused for want of hands, names `come to an anchor`.

### After gate 8b, or when the lead calls for it

11. **370, a hash of its own, two readers, a whole run.** Any ship, awake or asleep, bound in or out: a plan laid afresh begins with the first mark still before her.
   - *The lead's one rule:* where her way is known it is kept, from the captain to the sleeping ship and back; where it is not known, the plan begins with the first mark still before her. Each half built once.
   - *Half is built.* `Planner.joining_the_track` (asked for a prize let go, and for the way out where a file gives a figure) is the rule where her way is not known. The far body of a ship let go is handed her captain's marks once, at the falling asleep, if he is steering by them (`Captain.marks_he_steers_by`) and the line to the next is clear of the land. 370 widens both to every ship. Do not lay a second rule beside them.
   - *My sketch.* In `legs_for`, join the approach where she is nearer than its first mark. On going to sleep, hand over `marks_he_steers_by()` for every ship, with the same question of the land. Awake, a captain back from a chase, or whose station a model has given up, takes up his old marks wherever she has got to: the same rule cures him. On waking, find the sleeper's next mark among the captain's new legs by its place.
   - *The lead's measure, all five:* at anchor in the outer road with a trader bound in, four winds and three ports of different shapes, woken at four miles; put to sleep inside the track and woken, twice over; the brig at sea who had passed her first mark; a ship who has passed no mark lays the track as today; a trunk save with a ship half-way up a track. And the count of days, old beside new, one line each.
   - *Try here too:* a ship that wakes or sleeps in the channel of a port with a figure (part (i)'s reader asked).
12. **The reach** (330, 354): bb1a8c82 is green, and its nine days are in. Left to do: lay it on the trunk as it then stands, and name it. Two readers. It moves the gale trial's pin, f124558b58d8c6d5 to 42250baab0efbaf0, by one new field and by no line of the log; the pin is ours to move. If its hash moves, tell the chart session.
13. **316 with 364,** by the seven shipped days that have a ship asleep at noon.
14. **360,** a commit of its own above the reach. It changes nine ports.
15. **The guards** (170's near-port part): the end of their gate, their report's last paragraph, then named, two readers.
16. **The design note** `Design-ComeToHerAnchor.md` (357, 359, 367, 371, and 374 beside them) goes to the lead for the owner. Two commits after the ruling, and none before. Beside it, not in it: a frigate told to blockade Gibraltar or Tarifa was 12 and 21 miles off her station after eight hours (the chart's reader). The Strait's stream is enough to do it. Whether a captain on a station stems it is ours to ask.
17. **312:** four days for Brest old beside new, its slow truth, its report. Two readers. It changes the same three places as 374's guard: lay it above that.
18. **317,** one line, with the 49 days old and new. Then the course rounded to a whole point, which moves the weighing at 75 ports.
19. **The pilot's berth with 347's words:** one reader, and one who plays it. The leave for 347 is for the pilot's words alone.
20. **The rest as it stood:** the mays under 240, 221 and 341; 350 and 351 when they are placed. Last, the errand (163, 177) and 183.

**Not to be begun:** 287 (b), the steps of the passage-finding page, 170's search, 373, 378, 379, and anything from the audit of foul water ("NOTHING OF IT IS BUILT until the owner has spoken"). Nor 235 (a consort who is no prize, aground after her leader anchors), 405, 407, 412 and 435, which are for later; nor 414 to 418, which are placed elsewhere; nor 436, which is judged with the design note. Not ours: 381, the ships session's; 394, 396 and 398; the cable (40) with 150, 153, 158 and 182, another builder's.

## 3. How a captain works, in the code

What took longest to learn. Files are under `freesail/`.

- **Two captains.** `Captain` with its `Planner` (`world/captains.py`) works a ship in full detail and judges once a minute. `FarCaptain` works one asleep, in far detail, along her plan. A mend in one does not reach the other.
- **The depth under her is read once a minute,** and the order to anchor is refused by the same reading. A captain who asks oftener learns nothing more.
- **An order to anchor takes four to six minutes** to be carried out: the light sails, the topsails, then her way. All that time she stands on.
- **A ship sleeps and wakes.** `demote` and `_to_full` in `world/crews.py`. What is not carried over there is lost: her boards, her run since noon, her reefs. In a day with no player only four shipped scenarios have a waking: `convoy-six`, `dispatches-falmouth`, `encounter` and `squadron`.
- **His book is text.** The standing orders in `data/captains/*.yaml` are filled in from the port and given to the same parser as a player's. A changed word in a book changes the log, and so the digest of every day that loads it.
- **Two depths that read alike.** In a standing order, "the depth of water" is the chart's, at low water, where she is by account. "The depth" is the last cast of the lead. "At a sounding" is true only on a cast that finds bottom.
- **Two places of one name.** The captain's distance to an anchorage is to the chart's feature of that name, not to the port file's position. At St Malo's staged step they lie 483 m apart.
- **A name with a comma in it** is never read in a standing order. Cartagena, Oristano and Palma have one.
- **A port's three tracks,** `in`, `to_sea` and `from_sea`, are walked by the legs' kinds. A road counts as reached at 1.5 miles, an anchorage at half a mile. An `out` leg must never be shaped for once she is past it.

## 4. Running and checking

**The lead's three rules of 25 December, 09:40, while the cloud's runners are all busy:**

1. A push that is not a naming carries `[skip ci]` in its commit message, and **the commit that is named carries none** (13:19; the report above it may).
2. A check of ours that runs or waits on a tip we have moved past is stopped, by `gh api -X POST repos/PlasmeticRaven/FreeSail/actions/runs/<id>/cancel`, and read till it has ended.
3. No whole run of our own, but for what rule 9 of `docs/gates/README.md` allows since 26 December: below.

**Rules 8 and 9 of `docs/gates/README.md` on the trunk stand over everything in this section.** Rule 8 says what a reader is asked: whether the hash does what it says, and whether it makes worse anything that worked on the trunk. What a reader finds is a MUST, FOR LATER or NOT UNDER READING, and there is one round. Rule 9 is what a builder runs before a naming. Where the known truths with their slow tests are a matter of hours for you, say so in the naming and the piece rides its stage's whole run: "do not spend a night on what the cloud does in half an hour" (26 December, 06:14). Here they take two hours for one tree.

**Before any naming, the tests that read the whole tree are run by name,** never by `-k`: `guards.sh` and `guards.txt` on the kit branch are the lead's list. They catch what the changed files' own tests do not: a test not on the slow list, a name that must be in a register, a wind given without its unit.

**A piece that changes what a station is told, when it is woken, or what its order does,** also runs `tests/test_trials_144.py` with `--slow` before it is named (the lead, 13:54). The second combined stage went red for want of it.

- **Tests:** `python -m pytest <files> -q -n 2` from the root of the worktree; `--slow` for the slow ones. Not `-p no:xdist`, which breaks the settings: use `-n 0` for one process.
- **Lint:** `python -m ruff check .` and `python -m ruff format --check .`
- **Old beside new:** two worktrees, one observer, every field compared but the wall time. The observers and their use are in the README of `claude/pkg-134-kit`.
- **Each part taken out.** For every mend, take out each part in turn and see a test fail. It has found an untested part in most of them.
- **The push check** runs the fast tier in three shards on Linux. A push of documents alone starts no check and cancels none. A push of code cancels the branch's earlier check.
- **A whole run:** the command is in the rulings page, section 1, and `-f "inputs[windows_fast]=false"` leaves Windows out. Two dispatches on one branch cancel each other.
- **GitHub** answers `gh api` only. `--paginate` can stop after one page and say nothing: ask for `per_page=100&page=N`.
- **Read `date -u` before writing a time.** The clocks in the early notes ran some minutes fast.

## 5. Traps met

1. **Geometry was wrong where a ship sailed.** Falmouth's mark in the eastern channel looked clear by the line and put her on Trefusis in a north wind. Sail it before saying that it works.
2. **"She is not aground" is not "it is mended".** Crude looks ahead kept ships off the land, and 83 that used to arrive then did not. Count arrivals with strandings.
3. **One seed says little.** The prize looked mended at nine seeds and failed at others. Take new seeds that nobody has sailed.
4. **Two good branches can fail together.** 341's mend took away what one of the guards' tests stood on. Run the merge's tests, not each side's.
5. **A pin that moves is a finding first.** Look for why before writing the new figure. The guard was wrong once where the truth was right (truth 7b_106).
6. **A local branch name may be old.** In this package's first machine the local `claude/pkg-134-prize` was behind its remote. Use the hash.
7. **Two masters.** A captain with a leg in hand wears back for it while the pilot steers on. Any change of plan must say what becomes of the leg in hand.
8. **Names by substring.** Ports, dangers and ships are found by words. "Falmouth" is a port, a chart feature and a part of others.
9. **A waiter that greps for its own command line never ends,** and a machine can be taken away with everything not pushed. Push half-done work to the kit branch the same day.
10. **A test may not sail what it says.** Truth 7-1105 named six seeds and sailed one: it set the seed where nothing reads it. Assert in the test that the world has the seed.
11. **A run that was stopped looks like a run that passed.** pytest with `-q` prints dots and no count. Look for `[100%]` or the last line before writing that it is green.
12. **A model hears only an urgent line while it stands by.** A notable one waits for its next bell. What must be acted on within the hour has to be urgent.
13. **A plan-maker is shared.** `_plan_of_legs` serves every far ship. I set an anchor in it for a prize, and every ship would have stopped in the road. Before changing a function, ask who else calls it; no test told me.
14. **The list of dangers does not hold the shoals.** A line can be clear of the land and of every named danger and still cross 1.4 m (Toulon, by the Great Tower). Ask the water as well.
15. **The repository is public.** Nothing of any person or machine in a file, a commit or a script.
16. **An order given is not a thing done.** A captain's state was set to "at anchor" when he gave the order, and stood while the forecastle refused it thirty times. Ask what the ship is doing, not what she was told.
17. **A sleeping captain remembers too much.** What he was told awake stays with him asleep, and he goes by it at the next plan. The marks of a passage, his reason for leaving a set, the port he was weighed from: say for each when it is struck out.
18. **An empty plan is a ship gone.** A far ship with no plan, no station and no hull to follow is taken for one whose voyage is over, and is struck from the sea at her next move: within the minute far off, within a second near the player. Whatever takes a leg away must lay another in its place.
19. **A pin on the slow list is not seen by the push check.** The gale trial's pin moved with the reach while its check was green. Run the slow tests of every file that reads what you changed.
20. **A test may claim a thing and not see it.** One breakage of twenty-five lived because the test never came to the case its own words named. That is what taking each part out is for.
21. **A worktree moved under a run spoils it.** Freeze a copy for a long run and work in another.
22. **A low priority counts for nothing between two shells here.** Each shell's programs share the cores as a group, so a run begun with `nice -n 19` in its own shell takes as much as the gate beside it. Stop the side run (`kill -STOP`) and take it up after. Never stop a pytest worker: each test has its time limit by the clock.
23. **A script begun with `&` or `nohup` ignores Ctrl-C, and hands that on.** `test_harbour.py` sends one to a door and waits for it to close, so it fails in such a run and passes alone. Start a gate that holds it in the foreground, or through `timeout`, which sets the signal right again.
24. **A breakage may be hidden by the ship chosen.** "A ship awake is let be" passed with the rule taken out, because the ship tried had no brain and another rule covered her. Try each rule on a ship that no other rule touches.
25. **One fault by its cause, not case by case.** The marks of a sleeping ship were mended for one road, then for two more, and a reader found a fourth. The question that ended it was asked of every state the code has and every hand she can be in, in a table, with a test for each "no".
26. **"None of the shipped days" needs a list, not a grep.** I wrote that five of the 49 days begin with a set, from the words in their files. It was three, and nine more in which the trade draws a convoy or a blockade when the day begins. Build the world and ask it.
27. **Try the row before writing it in the table.** The last line of 404's table, a ship held and asleep, was written from the code. Tried, it was a ship lying to for ever.
28. **A test's scene changed must be shown to catch what the old one caught.** 404 changed what two tests of package 75 stood on. The first new scene passed, and passed as well with package 75's mend taken out: the ship was retaken a minute too soon for it to matter. Take the old mend out under the old scene and under the new.
29. **A right mend may uncover another's fault.** 282 set right where a woken ship believes herself to be, and a test of the ships session's failed: her captain now knew that he had arrived, and marked a voyage ended that was not his to end. Find the line that does the wrong thing, not the line that changed.
30. **A rule wider than the ruling goes in a commit of its own.** The guard at La Palma grew a second rule, the ship's way taken off before she anchors, in the hour in which the lead ruled that this was another piece of work. It came out whole for that reason, and went in whole when the lead let it in.
31. **Compare run for run, not by the count.** The guard was better off La Palma by every count, and still made two runs of twelve worse. The lead's measure is the worst run, not the sum.
32. **A join is another tree: ask what each side was standing on.** I proposed to join 282 with the prize and forgot that 282 had already failed a test of 381's on the lead's stage, for want of the ships session's second half. The gate found it, an hour after the lead had ruled on it. Before proposing a join, read back what each side was last said to need.
33. **Two mends in one place can merge and say nothing.** 374's guard and the ships session's mend of 381 change neighbouring lines of `Captain._leg_reached`, and git joins them without a word. Look for the other session's lines in the functions you changed, and run both sets of tests on the join.
34. **A pass counts for the tree it ran on and for no other.** The guard's tests passed at 16:39 with one of its three pieces not yet under them, and the piece went in at 16:42. One of them was red with it, and nobody knew for five hours. After the last piece goes in, run the piece's own tests again before anything longer.
35. **A captain never reads the world's truth.** He knows the water by the chart at his own account, by the lead his people heave, by a hail, and by the answer to an order that he has given. The guard asked the forecastle for the true depth every minute with no order given, and read the sounding at a mark by the forbidden road. `test_nothing_in_captains_reads_the_worlds_truth_by_any_road` holds a list of the words that may not stand in `world/captains.py`. Make it longer when you find a new road; never make it shorter.
36. **Before any push, run the whole test file of every module you changed,** and not only the tests that you wrote. Those two faults went to the readers because I had not: the lead's own run found them.
37. **Honest knowledge can be wrong, so sail it wrong.** With the true depth taken from him, a captain is as good as his account, and the Strait's stream sets that a mile out in an hour. Two forms of the mend that passed every test put a ship ashore on the roads. Set the account wrong on purpose, on each side, by night and in fog, and see what tells him.
38. **A day of 24 hours does not reach the end of a passage.** 313 was named on the shipped days sailed for a day or less, with the slow known truths "not run". Two of them part from the trunk after 21 and 32 hours, and the lead's whole run went red by four tests, a frigate ashore among them. Run the whole of `tests/test_known_truths.py` with `--slow` before a naming; it is a rule now (section 7).
39. **When a small change loses a ship, ask what she was hanging by.** Thirty seconds put the frigate for Spithead ashore, because her book turned her only within half a mile of one mark and shaped the course for it once. Sail the old book at other seeds before blaming the change, and mend the book.
40. **A figure belongs to the run it came from.** I told the lead how near the frigate went by a mark, 0.57 of a mile, from a trial that was thrown away. The book as it stood gave 0.70, on the other side of the mark, and by then the lead and the chart session had both reasoned from the first. Write beside each figure the tree, the book and the seed, and take it again on what is named before it goes to anyone.
41. **The pace truths are run by themselves.** `-m "not pace"` with four workers, then `-m pace -n 0` on a quiet machine, as the workflows do. Here four of them are red even so, and three of those on the trunk: say both figures, measured in turn, and not "red for want of quiet". A red in the pace is still looked into: this one led to a line that musters a ship's people at the first order.

42. **A list of tests drawn up by file names misses the scene that has moved.** 404 changed what becomes of a ship whose leader is gone. I found two tests that stood on it in package 75's file, named eighteen files more by their titles, and left out the one that has the same scene in package 128's. The push check found it. Search the tests for the state that your change touches (here a captor struck from the sea, `.done = True`) and run every file that has it, with the slow ones.

43. **Order waits behind order, and a cast that has no hands holds all of them.** Each way of the deck that a captain takes (to anchor, to heave to, to fill away, to put about) waited in turn behind a cast of the lead that was never begun, and each was found by a ship lost. When one order is let go first, ask it of every other that he gives.
44. **The log of a day shows the player's ship.** The comparer of the shipped days reads her log and the ships in full detail. A mend for far ships moves them and it says "the same". `far404.py` writes every ship down, asleep or awake.
45. **The last leg by itself is not the passage.** The Didon, begun off Ushant, anchored at Brest and landed her captive, and I took the case for mended. Sailed from the taking, as a player has it, she struck there. Play the case from its beginning before saying that it works.
46. **A probe that is older than the code stops where the code is new.** `day8c.py` wrapped a function of the guard's that had since been given an argument, and died in just those days in which the guard does something. The five days that came out were the five in which it does next to nothing. Read the run's errors, and not only the results that are there.

## 6. Reporting

The lead is told by message, and reads one of a page or less. Lead with the hash and the word REPORTED when naming. Say what was not run. Check every figure in the message against the file it came from before sending: a wrong one has had to be taken back twice.

## 7. The lead's rulings since 03:13 on 25 December

By fault. A quotation is the lead's own words; the rest is my summary of a longer message, in the order of its hour (UTC).

| Fault or work | The ruling | When |
|---|---|---|
| Push checks | **The owner: "Whole run stands in".** A green whole run of the lead's stage that holds the hash stands in for a push check cancelled by a later push of ours, or still queued. A check that has ended is still read, and a red one is never stood in for. Our own gate before a naming is unchanged. With each naming: the files the hash touches, and the tests that are its own | 06:51 |
| 364, noon asleep | Named with 316 when its seven days are in | 03:19 |
| 363, St Malo's two marks | The chart session's. The second guard, that a captain measures to the mark in his own plan, goes into 359's work | 03:19 |
| The chart session | We may write to each other directly about shared work: a hash to sail on, a figure, a table, who mends a thing. Each tells the lead in the next message what was settled. Naming, staging, ruling and launching stay with the lead | 03:19 |
| 367, a covered rock near the coast | No mend before a count. It goes to the owner with the audit | 04:05 |
| 221, the prize | A prize whose captain's station is held is told, and not let go by rule. A prize let go keeps the marks her captain had still to pass. She lies at her anchor till her court has sat. No pinned day may move | 03:15, 04:40, 04:49 |
| 372, the prize's court | In the prize's hash, a commit of its own with its test | 05:16 |
| 370, a plan laid afresh | "at each change of detail she keeps the marks she had still to pass, and lays no plan afresh". Its own hash, two readers, a whole run, and the count of days. Whoever passes them is not the builder | 04:40, 05:16 |
| 344 with 349, part (i) | "NO FIGURE GOES INTO ANY PORT's FILE UNTIL IT IS MENDED." A figure for each mark, the track's own as the default. It falls only on marks of the channel. Too small or useless is refused by name. The berth is not a mark of the way to sea. The truth that lays each port's way at its figure is the chart session's | 04:58, 05:13, 05:33, 05:37 |
| 371, the tide over the road | In the design note. The file's figure is the datum's, and the rule adds the tide. Nothing built | 05:13, 05:27 |
| 373, `Ports.find` drops "the" | Build nothing yet | 05:27 |
| 374, a road too deep for his cable | Yes: a hash of its own between 313 and part (i), two readers, a whole run. The measure: "NO STATE 'AT ANCHOR' WHERE NOTHING HOLDS THE GROUND". Count the days that move, and say in how many a captain is "at anchor" by his state while his ship is under way. The chart's two marks (Gibraltar, Tarifa) go in with it, and the list `ROADS_THAT_WAIT_FOR_374` comes out of truths 7-1117 and 7-1121. The word `offing` for such a mark was not had | 06:33, 06:38, 07:17 |
| "Gone in" (221) | The game's own word for a ship in port, at a port not hostile to her, or at an anchor anywhere. Its own commit above 313 | 07:17 |
| 221's lists | A set's list that drops her at once when she has left: a reader is asked, and nothing is built on it | 07:17 |
| 372's older save | The lead leans to one line in the log, told once: the court's sitting was lost in an older save. Not to be built until it is ruled | 07:17 |
| 344, the outer road that is the berth | At those 55 ports there is no outer road, and the marks within three miles are the channel's. The naming lists the thirteen ports where it matters, with what changes at each | 07:17 |
| 221, the once-only rule | A captain's marks serve the sleeping ship once, at the falling asleep. Leaving company strikes them, whatever his state | 08:30 |
| 372, the days of the court | A day past with no sentence and no job left is set again. A salvage come in asleep, and the reserved fourth, are waited for. A ship retaken is a prize let go no more | 08:22, 08:52 |
| 395, a far ship who leaves her set | Its own commit and its own hash, after the prize. "a test that sails her on after each of the three roads". The report says what she then does. One reader | 08:48 |
| 395, the set | Two found beside it: **404**, a convoy whose far commodore is done with the sea sails on for ever; **405**, two ships released in one minute and only the first let go (`Squadron._released`). Both are ruled at 12:23, below | 11:26 |
| 221, the marks at the falling asleep | "THE MARKS ARE HANDED TO THE FAR BODY ONLY WHEN THE CAPTAIN WAS STEERING BY THEM AT THE MOMENT OF FALLING ASLEEP." Asked for by its cause after three readings had each found another road. The table of every state is in Report-CarriedFault221.md, section 18 | 11:31 |
| 313, the cast let be | "a stand-by for a sounding ENDS, too, when a cast of the lead is dropped for an anchor, with that line for its reason; and the line is made notable". So for every wait whose event the anchor takes away. In Report-CarriedFault313.md, section 7 | 12:01 |
| 221, the captor who passes | Under way outside the road she is "close off" the port; "gone in" is said of one at an anchor or within the road. The rule that lets the prize go is not changed | 12:01 |
| 221, the line that joins the track | Asked for land from end to end; under two miles nothing of it was asked. What is built goes a step past the lead's least mend, and Report-CarriedFault221.md, section 20, says why | 12:17 |
| The "bearings" order against "the station" | Fifteen conflict lines in a prize's own log, noise only. It waits | 12:17 |
| 404, the convoy whose commodore is done with the sea | "THEY ARE LET GO WHEN THEIR COMMODORE IS DONE WITH THE SEA, and by 395's rule each then makes for the place she is bound to." One commit above 395, the same reader | 12:23 |
| 405, two released in one minute | For later | 12:23 |
| The trunk | The first combined stage is merged, 26809f6c. Our next join is over it. e377c46f does not join the second stage clean (`agents/harness.py`, with the ships session's lines): when that stage is merged the lead asks us for the join over the trunk, and nothing is to be done before | 13:19, 13:54 |
| 315 and 341 on the third stage | A test of 381's failed there. The cause is in the captain's code and not in the join: one who stands in for a held captain marks the voyage ended (`Captain._leg_reached`, `Captain._in_port`). With the ships session. "BUILD NOTHING OF IT", and 282's two lines stand | 13:54 |
| 395, a ship with a goal alone | She takes the board that points nearer when she is let go. In 404's commit | 13:29 |
| 404 and two tests of package 75 | The scene changed and the assertions left; two readers look at it | 13:54 |
| 407, a division under a far ship with a goal alone | Stands on away from the convoy. For later, not built | 13:29 |
| 374's third mark | Ceuta's goes in with the guard as well. "THE GUARD MUST ASK THE WATER WHERE THE CAPTAIN IS, NOT AT THE MARK." The pinned trial that moves is passed by a reader, old beside new in the report | 07:38, 08:06 |
| 374's tip | The three marks are laid on the chart session's 52b30ddd, with a line at the head of its report `Report-Package147-OuterRoads.md`. None of the three states a ground: no pilot read names them | 10:29, the chart session |
| The prize, e377c46f | Passes both its readers, with no must and no should. Two lines for later, the trunk's, not built: a trader come in to Falmouth asleep and woken in port is "on passage" again for two marks she had passed; ships asleep still touch dry land for some minutes when beating or running from an enemy | 14:32 |
| 374, the shape of the guard | "it should hold by what the captain finds ..., at every port", and not by a list. It asks at the anchorage itself as well, and Santa Cruz de la Palma is in its test | 15:24 |
| 374, what it is not | "HOW A CAPTAIN COMES TO AN ANCHOR" is the design note's (357, 359, 367, 371): "do not widen 374's guard to cure it". The measure for it when its turn comes is the chart session's `kit/f352`, on `claude/charts-kit`: 16 of 42 ashore is the figure to beat. The rule that takes her way off first was kept out then, and let in at 16:39 | 16:04 |
| No ship worse off | "A mend in this gate makes no ship worse off than the trunk has her." So the one run at La Palma which the guard made worse was a must on the guard. Filling away once the pilot is aboard is part of the guard | 16:15 |
| 374, the way-off rule | "COMES IN AS THE MUST's MEND", by the least of it: its first part alone if that cures both runs and leaves none worse than the trunk, else both parts. The first alone left a third run worse, so both are in. A commit of its own above the guard | 16:39 |
| 413, a heave-to that waits for the lead | Ruled in, narrowly: `heave_to` is one more name where the casts are let be. "NOT a tack and NOT a wear". It rests on the owner's word on 313, and "it is undone if the owner says otherwise" | 16:39 |
| 394, and the words of the head money (396) | Not ours | 08:48, 08:52 |
| What is found beside the work | Told in one line and not built, unless it is on the plan's list or grave. "Grave" is a ship, a save or a purse lost, or the conduct of a model's consent | 08:22 |
| 359, the pilot's word | "A CAPTAIN LETS GO BY HIS OWN SOUNDINGS AND NOT BY THE PILOT'S WORD" (Ivica): in the design note | 07:17 |
| The trunk | **The second combined stage is merged, the trunk's code at 7e5ae56e.** The prize is joined with it by us, in a merge commit above e377c46f that carries no `[skip ci]`, and each conflict told. Both readers read the conflict's lines alone, once. It rides the stage after the third | 17:55 |
| 404's readers | The view's reader has not read it. It and the officer's reader (for the two changed tests of package 75) read it when it is named, over the new trunk | 17:55 |
| The one hash | 0d43046d (315, 341, 282) was never on the trunk; the trunk holds the outer roads alone (18:02). So: "THE ONE HASH = your join of e377c46f with the trunk 7e5ae56e, with 0d43046d merged above it", in 0d43046d's place in the third stage. The prize's two readers read the join's two conflicts and nothing else | 18:02, 18:11 |
| The one hash, and 381 | 282 on a trunk with the first half of 381 alone makes two tests red. Not named so: "a name that is red by itself can be merged by a mistake of mine". With the lead's leave the ships session's one hash, 29c4e423, is merged above ours by its hash, with no conflict. "In the ships session's lines you settle nothing by yourself" | 19:16, 19:31 |
| Truth 7-999, every class of the game | It came with that merge: a new class goes on the list of `tools/checkpoint_names.py` if it can be in a checkpoint, or is left off by name with its reason. "Run that test file first" (`tests/test_checkpoint_rulings.py`); where unsure, package 138's builder is asked by way of the lead | 19:31 |
| 404 above the one hash | Its own name and its own gate. It rides the third stage if it is named and read by then, else the one after, and holds nothing up. Its situations file is accepted in two pieces, 96 of 98 and the two long passages by themselves, and the naming says so | 18:07, 18:11 |
| 374's guard | "BOTH PARTS COME IN": the way-off rule whole. A fair wind by night goes in the report "as the nearest thing to a question", belongs to the design note, and is not held against the hash | 18:07 |
| 413, its cost | The cast of the deep-sea lead that is lost was put to the owner, whose word is: "Yes, a heave to can go ahead of a sounding lead." It stands as built and rides with the guard | 18:07, 21:10 |
| 428, La Goletta by her whole name | Closes with 341, whose test asks it of every port. The cause was the article and not the comma. Nothing built | 21:10 |
| The guard and 404 | Pushed with `[skip ci]` when tried, and named after the third stage is merged. "Do NOT merge the new trunk into them unasked": the lead tries that merge first | 21:10 |
| A gate's fast tier | The named commit's own push check is that tier, for one machine here takes over three hours for it. It is read by the log of each of its three jobs and not by the run's label: the counts added up against what is collected, no failure line, the skips by kind. "Any test red, missing or newly skipped: the naming stops and you say which" | 21:14 |
| 418, the mark of Aix | Moved 1,150 m further in, it put seven of twelve captains ashore: the order to anchor waits until the mark is under 1.8 miles off, which then falls on the flat. One more case for the design note, and not ours to mend now | 17:55 |
| The third stage | Cut at 22:23: on the trunk, the ships session's 29c4e423, our bac12d8e, package 138's 7deb8803 and 352's e4c975a3. "Nothing of yours is to be merged, moved or pushed for it." The guard and 404 are named after it is merged | 22:28 |
| 374's mended test, off Gibraltar | A mended test, so it goes to the guard's two readers with the old assertion beside the new and the reason. It is in section 5 of the guard's report | 22:28 |
| 374, the must | "NOT YET, ONE MUST." The guard read the true depth. "A rules' captain knows the water by the chart he carries and by the lead his people heave, never by the world's truth"; "if a player would have to heave the lead, so must he". "THE TEST's LIST IS NOT MADE SHORTER." The whole of `tests/test_captains.py` before any push of the guard, then the 25 runs at the roads again, old beside new. Mended in 803fc6a7. The guard is named only after the mend is read | 23:27 |
| Every naming | "A piece that changes how a ship is sailed by the rules (captains, brains, business, ports, the planner, squadrons) runs `tests/test_known_truths.py` with `--slow` before it is named, and says its count in the naming" | 26 December, 00:31 |
| 313, a must on bac12d8e | Four known truths red in whole run 334. "THE FRIGATE AGROUND IS NOT A PIN TO MOVE": the cause is mended. The merchant passage's pins measured again, old beside new, and passed by another. Then the whole of the known truths with `--slow`, the gate days and the shipped days on the mended tip; one commit above bac12d8e. It rides the stage after the third, with 404 and the guard | 26 December, 00:31 |
| 313's must, the book | The frigate's book may be mended: "GO ON". Truth 7-279's words and limits stay. The report names the eight seeds, old book beside new, and by a search what else sails the book | 26 December, 01:06 |
| 313's must, the bound | "THE NEW STANDING ORDER MUST HOLD ONLY SHORT OF THE MARK." "DO NOT WIDEN THE HALF MILE." It is bounded: it wants her over three miles from Spithead, and the mark is 2.73 | 26 December, 01:27 |
| The merchant's pins | "The ships session passes them, not you" | 26 December, 01:06 |
| 374, the forecastle's refusal | "IT STANDS, AS EARNED. ONE CONDITION: he takes from the refusal ONLY WHAT ITS WORDS GIVE A PLAYER", and nothing of her true place passes with it, by any road. Read in the code and met; section 2a of the guard's report says how | 26 December, 01:06 |
| 441, two runs worse in time in the Strait | The frigate for Tarifa and the schooner for Ceuta, with the guard in. For later, not built | 26 December, 01:06 |
| The guard's three Strait tests | Mended tests, so both readers of the guard read them: the ships session and one cloud reader. Section 5 of its report says what each caught before and catches now | 26 December, 01:06 |
| The third stage | Cut again without our piece. Ours goes in the stage after. "YOU NEED NOT MERGE THE TRUNK IN TO NAME: name on what your line stands on now." The lead makes the trial merge, and asks for a join only if one is wanted | 26 December, 01:06 |
| 147, a turn that waits for the lead | The owner, asked whether an order to tack or to wear should go ahead of a cast of the lead: "As proposed." The captain's own line (he calls off his own waiting cast when he puts her about, and when he fills away) stands in the guard's line of commits. The rule for every such order is "a small hash of its own AFTER your three". "The wait behind the bracing of the yards is a second matter and is not settled by it." | 26 December, 08:17 |
| The 42 captains | "no ship of the 42 worse off than the trunk has her; sail all 42 on the final code with the trunk's own 42 beside them" | 26 December, 08:17 |
| 404's naming | A push check still queued is stood in for by the stage's whole run: name it and say so. Say too, of the twelve days with a set, whether any ship far off lies elsewhere under 854cb795 than on the trunk | 26 December, 08:17 |
| 435, a prize beating home with the wind nearly ahead | She gains nothing. With passage-finding for far ships. Not built | 22:28 |
| 436, aground by night before any order to anchor | A schooner with a fair wind at Messina and at Santa Cruz de Tenerife, the same on the trunk. With the design note, where it is written down. Not built | 22:28 |
| A prize whose captain is held and stood in for | Sailed with the guard's line, as asked: her court sits and pays all the same, and she is marked arrived when her captain has her back. Section 9 of the guard's report. Nothing built | 22:28 |
| 313's must, taken | "854cb795 IS TAKEN AS NAMED, in bac12d8e's place", for the fifth stage. The Fortitude and the Polly are "the same loss by the same fault (370) on both trees; not held against this hash". The pace goes to the ships session as 450 | 26 December, 06:14 |
| 404 and the guard | "name each when its own gate has ended". The known truths ride the stage's whole run where they are a matter of hours here, and the naming says so | 26 December, 06:14 |
| The milestone's plan and the readers' rule | Adopted by the owner. Rules 8 and 9 of `docs/gates/README.md` are what a reading is for and what a builder runs before a naming | 26 December, 06:14 |
| The faults | `docs/dev/FaultIndex.md` on the trunk has a row for each carried fault. "If a row of yours is wrong, say so in a line" | 26 December, 06:14 |
| The Lipari brig | The guard is named with her said plainly. "NO CURE INSIDE THE GUARD." 482 is built "IN THE SAME SMALL HASH AS 147's WIDER MEND", with her as its test. 483 is ours, after it | 26 December, 09:15 |
| The order of work | The owner's: the standard cases first. A fault breaks a standard case, or loses something in ordinary play, or is an edge. A must is narrower than before. Mends are "focused condensation", and a test that holds code in a wrong shape is named, what it protects is kept, and another passes the change. "tell me before you change" `captains.py`, `brains.py` or `crews.py` | 26 December, 10:41 |
| Rule 11 | A merge waits for Linux alone. Windows holds nothing | 26 December, 11:12 |
| 492, 491, 453, case 9, 489 | "each a SMALL HASH OF ITS OWN with a test that plays player B's road for its case". For 492: "Tell me whether the Didon reaches Brest with it mended; that is the test." | 26 December, 11:12 |
| Two tests that hold a shape | The gate days' count of lines, and the digest of a whole log in the known truths: one question to the owner. "nothing is changed till the owner answers" | 26 December, 11:12 |
| Stage 6 and the play copy | Cut at 14:45 from what is named and read by 14:30. No push check waited for, no whole run of a piece's own. 491, 453, case 9, 489, part (i), 147 with 482, and 483 are "next week; do not start them before the copy is cut" | 26 December, 12:26 |

**The order in force** is that of section 2. It is the lead's of 26 December, 11:12, as the message of 12:26 left it.
