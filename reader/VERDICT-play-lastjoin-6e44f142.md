# NOT YET: the ships session's last join, 6e44f142a. One must, in 682. 680 passes.

Read by play on Python 3.11.18, before the hash was named, beside 587809b65 (a trunk without 682), cd3b74682 and my early word on 891eb7bc5.

## The must

**With one boat lost, a ship that has struck cannot be taken, though five boats are on the booms.** `take possession of the Ariel` is refused, "The boat is lost; nothing crosses to her without one", while `the boat` says "the barge at the booms". `take the prisoners aboard` the same. The trunk refuses too, but it is the fault that 682 says it mends. `freesail/orders/prize.py:215`, `_boat_ready`. The whole of it in `EARLY-last-join-6e44f142.md`.

## 1. 680's delta, 891eb7bc5..6a27b6ae1: both musts closed

| the enemy drawn off, and back under a captain by the rules who is securing | our first gun | rounds, ours and hers | the end |
|---|---|---|---|
| back after 1 minute | 60 s | 91 and 53 | she strikes at 460 s |
| back after 4 minutes | 140 s | 92 and 66 | we strike at 580 s |
| the same at cd3b74682 | 140 s | 92 and 66 | we strike at 580 s |
| the same at 891eb7bc5 | never | 0 and 55 | we strike at 400 s |
| back after 12 minutes | 160 s | 57 and 57 | we strike at 420 s |

- By hand: beaten to quarters again one minute and five minutes after the order, the work is left off and said, and the corvette strikes both times. After one minute the hands are at their guns still, and the order says so.
- Under sail, 200 seconds into the work: `tack`, `wear`, `heave to`, `reef the topsails`, `furl the mainsail`, `let go the best bower` each begin within a second.
- Cleared, secured, cleared again in the middle, belayed and taken up again: each part is done once and said. A barge hoisted out by the clearing is hoisted in by the securing.
- The enemy is moved by hand in these fights; the gunnery is the game's.

## 2. 682: what holds

- **By name, the launch lost:** every other boat is sent, gone down into and hoisted out as before, and the launch alone is refused. The kedge is laid out by the barge, and the barge tows the ship. 28 orders, beside the trunk, which refused the five boats' errands.
- **Any boat:** the barge lost on an errand, and the launch is hers still (the trunk then said that the launch was lost). The launch swamped with the captain in her, the barge stove by a shot as she tows: each is the one lost.
- **The same order again** does not lose the next boat from the booms.
- **The yard:** all six lost, demanded and built, each once, £150 paid; one built while another boat is out.
- **Clearing for action** hoists out the barge in the launch's stead, and names the launch as lost.
- **Saves:** a game with a boat lost, with one building, and with a boat asked for and refused, saved on the trunk: each opens by checkpoint and by replay, finds that it was the launch, and the others are hers. By replay the order that the trunk refused is now carried out, and the report says that the replay parted. This hash's own saves: both roads to the same log.

## 3. The eighteen moved tests, by the table

I read each old beside new. **All eighteen pass: what each protected is kept,** that a lost boat is used by nobody.

| tests | what was protected, and where it is held now |
|---|---|
| `test_boat_in_a_sea` (1) | the lost boat is the one named: held, and the jolly boat now proved hers |
| `test_boat_towed`, stove as she tows | nobody uses her: held by `boats_she_has`. The kedge and `go to the boat` are asked there no more; the kedge is asked in the next but one |
| the same, clearing (2) | the words name the boat lost, and never hoist her out: held |
| the same, the kedge | the refusal and its words: held, with none left |
| the same, what is served | she is served as lost: held, with the punt beside her |
| the same, cut adrift at home | in tow no longer, and no drag: held |
| the same, the two orders | the refusal's words: held, with none left |
| `test_boat_director`, `test_boat_hull` (2) | lost till the yard replaces her: held in a ship of one boat; of six, by `test_each_boat` |
| `test_company_moved`, `test_visitor_ashore` (2) | no boat, no crossing: held, with every boat lost |
| truths 7-615, 7-616, 7-624 (3) | nothing paid and no goods lost with no boat to go: held, with both lost |
| `test_the_boat_is_one` (2) | the long-boat, and not the jolly boat, is the one lost: held, by her id as well |
| `test_director` (1) | the order runs on the first hull: held |

No test, old or new, takes a prize with a boat lost: the must wants one.

**Run here:** the nine files that bear on it but the director's and the truths', and from those two the four moved tests: none failed.

## Shoulds and edges (they hold nothing)

1. Every boat lost, `the boat` still gives one a place: in the merchant brig, both lost, "the jolly boat lost ...; the long-boat at the booms"; in the frigate "the launch towing astern on her painter". Every order for her is rightly refused. `the boats` lists them all as hers, and then as lost.
2. Another boat out and home, `the boat` no longer says that the launch is lost; `the boats` does.
3. A trunk save with the new boat already demanded, opened by its checkpoint: `demand a boat of the yard` takes a second £25 for the same launch. By replay it is refused, rightly.

## Not played

A captain by the rules taking a prize with a boat lost (mine went off after another ship); any real model (none was started); 679, passed already at cd3b74682.

Scripts: `reader/scripts/boatlost/l.py <scene>`, `reader/scripts/leaving/sfa.py back|mid|sail|both`.
