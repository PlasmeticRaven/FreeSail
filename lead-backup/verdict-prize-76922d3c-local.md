PASS WITH FINDINGS (no must open; 4 should; 8 may). The prize, carried fault 221, at 76922d3c5 (code be842a78d), read by the code.

TRIED = run by me; READ = by reading only. "Old" = tried on the old stage (be8aa737a); the code it ran is unchanged on the new tip for a prize nobody holds. No tree was copied or changed; plants were made in memory at import. At most 2 processes of mine at a time.

## Of the old tip, and closed
- Truth 7-1105 sailed one seed six times. CLOSED (READ: seed in the call, and `assert w.seed == seed`). I was caught by the same dead line: my first "seed 53" was seed 7. Thrown away and run again.
- A held prize let go, and a held ship parted by order losing her book. CLOSED for a model (TRIED); one door left open for the player's hand (S2).
- The two leagues held by no test (plant: 11 of 11 fast tests still passed). CLOSED by the new tests: the same plant now fails 2.

## SHOULD
S1. **`join` puts the prize back without her mark, and the rule never sees her again.** `Squadron.join` (squadrons.py:270) adds to `prizes` only with `as_prize`; the world order `squadron "...": join <ship>` (orders.py, "join ") does not pass it, though `is_prize` still says yes. TRIED: let go or detached, then joined: a member, `in company`, not in `prizes`; brought within six miles of her port, she is not let go. She is then carried fault 235's consort. Older line, but the mend now hangs on that mark. Least mend: the order passes `as_prize=is_prize(vessel)`.
S2. **Parted while the PLAYER's hand is on her: not told, and sent back to sea.** `leave_company` (captains.py:2996) returns at once unless the state is `in company`, but `player_hand` has already set it to None. TRIED: "sound the well" aboard her, then `detach`: nothing said aboard; `carry on` then gives the plan 49 52 N 5 06 W; 50 00 N 4 57 W; outer road; Carrick Road, that is the whole track, ten miles astern, and past the road. The report ("this holds for any ship of a set", section 10) and `held` (which counts the player's hand) say otherwise. By reading, the same for a world order given over the captain's head (`over_head_until`). The trunk is no better.
S3. **What is said of a prize under the player's hand is not so.** The primer (27) and the line "If we keep our station we go where Amazon goes" say she keeps her station. TRIED: the hand strikes the `in company` book and the station with it; she held her last course (315) while the Amazon steered 150 to 167, and was 5.8 miles from her in 45 minutes. True for a model's prize only. Words, in both places and in `_tell_whoever_holds_her`'s account.
S4. **The land close is read by her account alone, and the account can be miles out.** TRIED, old, wind S 26 knots, one seed: her own book's 'the offing' fired at 115 min and 'land ahead, two miles' at 119; she was let go at 125, when a fix moved the account three miles, and was then a mile off Lowland Point. Her tack waited behind reefing for want of hands and she struck at 137. A sight or a book order she already has came ten minutes before the rule. Not worse than the trunk, but the report should not leave "the land close" as if it were the land. At least say it; better, let the sighted distance count too.

## MAY
M1. **Onshore, the anchor does not always save her, and the report and primer do not say so.** TRIED, old, one seed each, begun seven miles off:

| Wind | This branch | Trunk |
|---|---|---|
| SSW 36 kn | anchor ordered in the road, drove in, aground at 64 min | aground at 92 min |
| S 26 kn | anchored 0.16 mile from the road, brought up 0.46 off with 43 fathoms; on the Black Rock at 72 min | aground at 63 min |
| S 22 kn (seed 11) | at anchor, 0.11 mile, lies clear | not run |
| SSW 4 kn | at anchor at 280 min | not run |
| N by W 14 kn | beats; two miles off and still working up at 470 min, not aground | not run |

  The rock's reach (330) has a part in the second. She has no rule to stand off or wait for weather in the road.
M2. **"Gone in" is a circle about the anchorage as wide as its outer road, whichever way the leader lies** (`_within`, squadrons.py:1592), for every port, the enemy's too. TRIED over 127 ports: Setubal 10.7 miles, Lisbon 9.6, St Malo 9.4, Brest 8.1, Vigo 7.1, Falmouth 1.8. A captor on the inshore station off Brest, or passing St Malo, "is gone in to" it, and the prize is let go with those words. Mostly the land has let her go already.
M3. **A prize taken inside three miles of any land is let go within the minute** (READ), and a captor lying at anchor lets go any prize at once. It follows from the rule; the primer could say it where possession is taken.
M4. The two urgent lines are once for her whole life in the set: `told land`/`told gone` (squadrons.py:1256 on) are never cleared, by standing off, `leave` or `join`. TRIED: off to sea and in again, not told again. A second landfall next day is silent.
M5. Easy sail is ordered once and never made again if the wind falls or she is set back (READ; TRIED at 4 knots she fetched). By `carry on` it is ordered again, which is harmless.
M6. Four parts no test holds. TRIED, whole fast file passes with each out: the leader AT AN ANCHOR (only "within a port" is tried); the stand-in clause of `held`; the course shaped when she is about. For this last, slow seed 9001, the seed it was written for, also passes without it: either the case is gone or the test does not see it. Fourth (READ): the new bearings line in prize-master.yaml.
M7. The leader's anchoring is read from the truth, seen or not (READ): a captor out of sight who anchors lets her go, and she says so.
M8. Falmouth's two-league figure decides little: with it out, slow truth 7-1105 at seed 7 still passes (TRIED), the land letting her go.

## The questions
1. **The three conditions** (`_own_way_in`, once a minute, before the straggler's work; only a member marked a prize, at full detail, `in company`, not held). In order: (a) bound for a port, and its outer road within 6.0 miles by her ACCOUNT; (b) else the chart's nearest shore from her ACCOUNT under `offing_nm` (3, her book; same port needed); (c) else her leader at an anchor or `_within` a port, by the TRUTH. All figures are owned as judgements; the 3 is the book's own from before; none is a source or a measurement. **Flapping: no.** `leave` takes her out of members and prizes, and nothing but an order puts her back (S1, where she then stays for good).
2. **Who else: the same to the line.** TRIED, trunk's code against the old stage, 3 hours, every ship's place each 5 minutes at full precision and every log's digest: `convoy-six`, `convoy`, `squadron` (two consorts in company at full detail), `blockade` (a station, a gale), `first-action` (a chase, an action, possession). 5 of 5 identical. The new tip adds only code a held captain reaches (READ).
3. **water.py: nothing of the water changed.** The +20 is in `_founder` alone: the name and key of a loss (`prize.lost`, `squadron.lost`, else `action.enemy_sunk`). No pilot, lead or planner asks it.
4. **Easy sail:** three plain orders of the captain's, `take in the topgallants/courses/staysails`, once, a league off by account. Elsewhere the engine has no such state: the signal book's "easy sail" is `shorten sail` (reefs). The words differ in meaning; harmless. Gale, light wind, foul wind: M1. Failing to fetch: she beats, or is shaped for the road again hourly; she does not stand off or anchor short. A road she passes wide is never "passed".
5. **conftest: six names put on the slow list,** and nothing for any other test.
6. **The tests:** no digest pinned; states, exact words and bands. Plants on the old tip that failed as they should: land close, leader gone in, within a port, lead not put off, no order to anchor, captain not told, easy sail. On the new: two leagues, `held`, told every minute. Those that did not: M6.
7. **Figures, on the new tip:** seed 53: prize anchors 17:06, Amazon strikes 19:06, as given. Seed 3: Amazon lets go 17:38 and is clear at 19:18; prize 17:38. `prize-home` six hours: prize's log 1,118 on the trunk, 1,187 on the old stage; Amazon's 531 on both. All exact.
8. **The seed:** no other such case (READ). The parametrised cases left differ by the order given or by what she is brought to, from one checkpoint, and claim no seeds. `tests/test_far_action.py:31` is dead as named.
9. **"Is held"** = he has an intent AND (a model at the CAPTAIN's station with the deck, OR he stands aside for the player). TRIED: a model as officer of the watch, with the deck: not held, let go: right. The captain's station paused: not held, his judgements stand in: right. A player's order a minute before, however small ("sound the well"): held, with no time limit, until `carry on`. An order over the captain's head by world order: not `held`, yet not let go (no state) and not told; ends with its glass. The gaps are S2 and S3.
10. **Parting with nobody holding.** TRIED, trunk against the new stage, 2 hours after the order: far ships by `detach`, `dissolve` and release from orders: identical to the line. Consorts at FULL detail by `detach` and `dissolve`: NOT the same, and by design: on the trunk they stay `in company` for ever, now they sail by their own intent (on passage, looking into strangers). That is the mend, said in section 5. The flag signal itself is READ (the same `leave`).
11. **The two lines:** once each, in her own log only; the player's log had nothing (TRIED), unless the player is the one aboard her.

## Checks
Old tip, fast file: 11 passed. New tip: 16 passed (6 slow deselected). Slow, with plants: seed 7 and seed 9001, passed (M6, M8). My 8 probes ran.

## Not checked
The six slow seeds unplanted, the 34 seeds, the 49 scenarios, `captive` past its start, saves and old checkpoints, other test files, lint, the push check. The weather runs are one seed each with a steady wind and both ships kept at full detail.
