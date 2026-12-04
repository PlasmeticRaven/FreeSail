# Package 133: the handling of today's ships (report)

The brief: `docs/dev/briefs/Brief-Package133.md`. **Section 0 states the rules as they now stand, and is to be read first;** section 1 is the ground report as it was written before anything was built; section 2 is the build. The ten faults are numbers 27, 29, 30, 31, 32, 34, 37, 39, 42 and 43 of `docs/dev/CarriedForward-M7.md`, section 4.

Every run here is on Python 3.11.18 (a virtual environment made from `/usr/bin/python3.11`; the container's default is 3.13). Unless said otherwise: the wind from the north and steady (no gusts, no variability), seed 7, the trunk at 6bb74e9 (section 1 was measured on the trunk at 70e95aa; the merged trunk's runs of the proof read run for run as the trunk's before the merge, 2.5). "Settled" means the truths' own helper (`close_hauled_on_starboard` of `tests/test_known_truths.py`: `set plain sail` and `brace sharp up on the starboard tack`, 400 s, then 600 s with `trim sails` every two minutes).

## 0. The rules as they now stand (to be read first)

Each rule of this package that decides what a ship does is stated here once, as it is built at the hash, after the lead's rulings of 2026-12-04 (those that give the rules their form at 18:05, 18:25 and 19:32 UTC; three more, at 21:29, 21:41 and 21:59, rule on old tests the built rules moved and change no rule) and the owner's word of that day: 27a across the wind, rule 2 and the eleventh stay; a rules captain is to be good enough, and is not to be perfected. The words of the gun deck, the hail, the land and the sheets are in 2.2 and are not rules of the helm. Nothing under `freesail/physics/` is changed and no ship file.

### 0.1 The order of work (C and W)

The runner tries waiting work in the order it was ordered (`Runner._turn_order`, `Runner.start`, `Runner.ahead`), but that:

1. **C. A manoeuvre she needs in order to answer her helm goes before the setting of sail that has not begun,** whoever ordered either: a box off, a wear (short round and boxhauling with it), a tack, heaving to. **With it goes its own bracing and no other:** a brace of her yards, not yet begun, that such a manoeuvre, ordered after it, is waiting on.
2. **W. The watch's own bracing for the course (27a, below), ordered as a square sail's setting ends, goes with that sail:** before the sail not begun. It is carried fault 27's mend as the lead first worded it: the hands that set a sail brace for what she steers as they set it.
3. **Every other brace-up or trim keeps its turn,** as on the trunk: the helm's own bracing up when she is kept full and by, the captain's `trim to the course`, the player's `brace sharp up`, `trim sails` and `square the yards`.
4. **None of these passes a sail's taking in or reefing ordered before it;** `lie a-try` is not moved; work begun is never dropped or held for any of it; and work that shares a part still waits for what was ordered before it on that part.
5. **A kept jib's take-in by the hands at its dire line goes before everything that has not begun** (31a).
6. **`heave to` waits for the sails she lies to under that are still going up, and belays at the order the setting, not begun, of sail she does not lie to under** (32).
7. **`lie a-try` belays at the order the setting, not begun, of sail she does not lie a-try under, and waits for the topsail it left to be set,** as `heave to` waits (the lead's rulings; the wait is the mend of a fault of the belay itself: the order was taken, belayed seven sails, and at its turn was refused for want of the one it had left waiting). Refused at the order, neither belays anything.
8. **A fore-and-after under a knot of headway who must pay off for her course has her head sails set first and her mainsail kept off her** (29c).
9. **A hull with a whole lateen is as on the trunk in every one of these.**

The first build gave every brace hands before sail not begun; by measure that cost ships under the game's own captain (the dispatch cutter out of Falmouth steady on her leg at 6,551 s for 4,260 and six times aback for three; a brig's `shorten sail` five minutes later in more wind, her jib and fore topmast staysail lost). C alone, the watch's bracing kept in its turn, left the merchant brig's main yard square for 55 minutes from rest and the brig, held for her sail with a yard unbraced, worn at 339 s with four of her sails' setting belayed. C with W has neither.

### 0.2 27a: the watch braces her yards for the course

As the setting of a square sail ends, the hands that set it brace her yards for the course steered and say so once (`scripts.brace_for_the_course`; "Sail is made and she is steered E (90°): the watch braces her yards for the course. ..."). Only getting under way: while no order has braced her yards since they stood square as rigged, or while she has under a knot of way with her head out of irons; only while the helm steers a compass course she can lie; not with a tack, a wear, a box off, a brace or a getting under way in hand or waiting; not lying to, at anchor or aground; never a hull with a whole lateen. A ship under way whose yards an order has braced is her captain's to trim, as on the trunk. The whole gate is in 2.2. When it acts she is marked as braced by her watch (`scripts.WATCH_BRACED`); the mark is let go when no sail of hers is making any longer.

### 0.3 Rule 2, with the tie: the helm does not take her across the wind's eye for a course while her sail is making

When a course is given to the helm (the player's `steer`, a course shaped, a captain's chase) that lies across the wind's eye from her head, the trunk's helm puts her about at once if she has two knots, or wears her. **Now she is not put about or worn for it while sail she has been ordered to set is still to be set or going up, IF her watch has braced her yards for a course in this making of sail (27a has acted) AND she has headway (0.5 m/s, (a) below).** She is kept full and by on the tack she is on, the course held for her, and told why: "..., and her sail is still making; she is kept full and by on the starboard tack until it is set and she has the way, then put about for it, or worn if she has not the way to stay." On the tick her last sail is set the course is judged again as she then lies and the manoeuvre given. If, held, her head comes to where the helm's own judgement no longer holds the course (it lies now by the stern, or on the tack she is on), it is given her then as that judgement has it.

**The tie.** The hold was made to make 27a safe: braced for her course a ship has the helm's two knots five minutes after `set plain sail`, was put about with her topsails still going up, and missed stays. It is tied to 27a: where the watch has not braced her in this making of sail, the helm is the trunk's. The mark is of the bracing having been done in this making of sail, whatever course she then steered; it is not a mark of the course now held.

**Its cost, plainly.** A ship whose yards the watch has not braced in this making of sail is not held, and has the trunk's helm with the trunk's faults: a ship whose captain braced her yards by an order before making sail; a vessel with no square sail yet set (a schooner with her fore topsail still going up, a cutter, a lugger); a ship making sail again long after she got under way. Truth 7-820 b's frigate, braced sharp up by order and then given `set plain sail`, is put about at five minutes with five sails making, hangs in stays, is boxed off and tacked at 932 s and is twice taken aback after: the trunk's helm, as it was.

**Why it is tied** (the table of 0.7): untied, the hold acted in the two gale trials where 27a never had (not one line of the watch's bracing in twenty hours at three seeds read). The frigate, filling away from lying to with her topsails going up, was held full and by under that sail in thirty knots, lost her way in a minute, and at her captain's next minute was worn by the trunk's helm with sternway on her ("Could not wear: she would not come round"). Over 27 seeds she took the ground on 20 days of the station gale for the trunk's 15, five days against none. Tied, both trials are the trunk's days.

**Not held, besides:** the player's own `tack ship` and `wear ship` (the player's orders, not the helm's judgement); a course that lies by the stern (worn for as on the trunk); a vessel of one mast for her square sail (a cutter does not wait for her square topsail to go about: the first action's cutter, held for it, fired no gun in her hour); a lugger and a hull with a whole lateen (neither has a yard for a watch to brace, so the tie holds them out before their own guards are reached; the guards are kept as second guards, 2.6).

**The release waits for a take-in** ((5)'s wait): a held course, and the wear held after a missed tack (0.4), are not given while a sail of hers is being taken in or reefed, or is to be. A take-in for her safety keeps first place; the trunk's own rule, that an all-hands manoeuvre belays a take-in, is not changed.

**The release waits for a wreck** (ruling 7): neither is given while a wreck is being cleared. A setting that failed with its spar is not sail made, and the helm calls no hands from a wreck. She is told once, when her sail is made and the course would have been given: "N by W (347°) is held for her still: the helm does not take her round for it while the wreck is clearing. She is kept full and by on the starboard tack until it is cleared, or until she is put about or worn by order." The cruising brig of package 126's fixture is held so for fifty-two minutes (told at 788 s; the wreck cleared and she put about at 3,891 s; tacked 4,085 s); the manoeuvre is her captain's to order throughout. A course the helm holds for want of way, as before the package, is given as it was.

### 0.4 The eleventh, with its tie: a missed tack of the helm's, on a ship the helm has held for her sail

When a tack that the helm ordered for a course misses stays, the trunk leaves her yards square as the missed tack squared them, steers her old head by compass, and lets the course go.

**Now, on a ship whose last held course was one the helm held for her sail (0.3),** at the line "she fell off on the ... tack" she is kept full and by on the tack she lies on (the helm's own old rules then brace her up for it, and box her off if she lies two minutes in irons going astern); the course is held for her and said ("She is kept full and by on the starboard tack; E by N (80°) is held for her still, and she is worn round for it when she has the way."); and when she has had headway a minute she is worn round for it. She is never put about a second time for it.

**How far it reaches.** It answers the tack the hold itself gave, and the helm's next tacks after it. **It is spent when a held course of another kind is given her:** her wear after the miss, or a course the helm held for want of way. It is not on again until the helm next holds a course for her sail.

**Not** if she had no headway when the tack was given ((a), 0.5); not a ship brought to while the tack was failing; not at anchor or aground; not a lugger nor a hull with a whole lateen. The player's own `tack ship` carries no course and is left as it was.

**Its cost, plainly.** A ship the helm has never held for her sail has the trunk's helm after a missed tack, with the trunk's faults: the sixty-four by the wind with her sail made, put about by the helm, misses stays and twenty-five minutes on makes 1.2 kn on her old tack with her course gone, as on the trunk (truth 7-821 b).

**Why it is tied.** Untied, the rule acted on the trunk's own missed tacks in the two gale trials and made other days of them (72 and 88 times aback at two seeds for the trunk's 8 and 29). In neither trial is a course ever held for her sail (the watch's bracing acts in none of them), so tied the helm there is the trunk's.

**A correction, told once.** The tie was first worded to the lead, and ruled at 18:05 UTC, as "the eleventh acts only for a tack given by the release of such a hold", and it was first built so, the mark carried in that tack's own orders. But the copies on which the tie had been measured (the 27 seeds, the passages, the scenarios, the hours) carried the mark on the ship: set when a course held for her sail was given, let go when the next held course of another kind was given. The words described a narrower rule than the one measured. The difference was found by the sixty-four's line: built as worded, her hour under the game's captain made 1.28 kn for the three knots `tests/test_indefatigable.py` asks, her captain's chase, put about outright with every sail set thirty minutes after the hold, missing stays and being left; that missed tack is the eleventh's own first case. The lead ruled for the rule as measured (19:32 UTC), and asked one proof that the built code and the measured copy are one rule: it is in 2.5.

### 0.5 (a): both helm rules are for a ship with headway

`navigation.HEADWAY_TO_HOLD_MS`, 0.5 m/s: JUDGEMENT, the helm's own least way to wear, taken of headway alone. With none she is drifting or going astern; to hold her full and by gathers nothing; the helm does for her as it did before the package. Without it the frigate of the station gale at its own seed was held with sternway on her and took the ground at 60,780 s.

### 0.6 The hulls and cases held out, in one table

| What | Out of | Why |
|---|---|---|
| A hull with a whole lateen | every rule of 0.1 to 0.4, and the failed tack's word (2.2) | the ships' engine's ground |
| A lugger | rule 2, the eleventh | she goes about and round by dipping her lugs, her captain's order; and she has no yard for a watch to brace |
| A vessel of one mast, for her square sail | rule 2 | she stays under her mainsail and head sails |
| The player's own `tack ship`, `wear ship` | rule 2, the eleventh | the player's orders |
| A course by the stern | rule 2 | worn for as on the trunk |
| A ship the watch has not braced in this making of sail | rule 2 | the tie |
| A ship the helm has never held for her sail, or whose last held course was of another kind | the eleventh | the tie |
| A ship with no headway | rule 2, the eleventh | (a) |
| A ship brought to while the tack fails; at anchor; aground | the eleventh | the order that has her; no course is steered |

### 0.7 Why the two helm rules are tied: both gale trials at 27 seeds

The two gale trials (`data/scenarios/trials/trial-station-gale.yaml` and `trial-station-lee-shore.yaml`: a frigate keeping her station off Ushant through a gale, twenty hours, left to the game's own captain) were run at seeds 1 to 27 on three trees: the trunk; the build with the hold untied and (a) (what the lead had taken before the seeds were run); and the build with the tie. The pinned trial is seed 7.

**The station gale** (each cell: the second she takes the ground or -, her least distance off the land in miles, stays missed, times taken aback)

| seed | the trunk | the hold untied (C+a) | the tie | |
|---|---|---|---|---|
| 1 | - / 2.30 / 4 / 45 | - / 2.30 / 4 / 41 | the trunk's day |  |
| 2 | 54526 / 0.00 / 5 / 39 | 49628 / 0.00 / 6 / 10 | the trunk's day |  |
| 3 | 10598 / 0.00 / 1 / 2 | 10598 / 0.00 / 1 / 2 | the trunk's day |  |
| 4 | 58187 / 0.05 / 7 / 64 | 59232 / 0.05 / 3 / 46 | the trunk's day |  |
| 5 | - / 0.55 / 13 / 64 | 57144 / 0.05 / 2 / 55 | the trunk's day | untied: aground where the trunk is not |
| 6 | 17554 / 0.00 / 6 / 42 | 17554 / 0.00 / 6 / 42 | the trunk's day |  |
| 7 | - / 0.50 / 4 / 48 | - / 0.50 / 4 / 46 | the trunk's day |  |
| 8 | 13248 / 0.00 / 1 / 12 | 13248 / 0.00 / 1 / 12 | the trunk's day |  |
| 9 | 7881 / 0.05 / 0 / 0 | 7881 / 0.05 / 0 / 0 | the trunk's day |  |
| 10 | - / 3.90 / 1 / 29 | 69238 / 0.05 / 1 / 79 | the trunk's day | untied: aground where the trunk is not |
| 11 | - / 3.75 / 9 / 20 | 66291 / 0.05 / 9 / 10 | the trunk's day | untied: aground where the trunk is not |
| 12 | - / 2.30 / 2 / 23 | - / 0.40 / 3 / 18 | the trunk's day |  |
| 13 | 16030 / 0.05 / 8 / 47 | 16030 / 0.05 / 7 / 39 | the trunk's day |  |
| 14 | 17021 / 0.00 / 2 / 22 | 17021 / 0.00 / 2 / 22 | the trunk's day |  |
| 15 | - / 0.85 / 1 / 18 | - / 0.85 / 1 / 18 | the trunk's day |  |
| 16 | - / 1.80 / 3 / 49 | - / 2.15 / 0 / 45 | the trunk's day |  |
| 17 | 7933 / 0.00 / 0 / 0 | 7933 / 0.00 / 0 / 0 | the trunk's day |  |
| 18 | 7908 / 0.05 / 0 / 0 | 7908 / 0.05 / 0 / 0 | the trunk's day |  |
| 19 | - / 1.10 / 8 / 38 | 51181 / 0.00 / 6 / 29 | the trunk's day | untied: aground where the trunk is not |
| 20 | 7684 / 0.00 / 0 / 0 | 7684 / 0.00 / 0 / 0 | the trunk's day |  |
| 21 | 14084 / 0.00 / 5 / 34 | 14084 / 0.00 / 5 / 34 | the trunk's day |  |
| 22 | - / 2.25 / 2 / 16 | - / 2.25 / 1 / 16 | the trunk's day |  |
| 23 | - / 1.80 / 4 / 8 | 25734 / 0.05 / 0 / 22 | the trunk's day | untied: aground where the trunk is not |
| 24 | 14776 / 0.05 / 0 / 3 | 14776 / 0.05 / 0 / 3 | the trunk's day |  |
| 25 | 47703 / 0.00 / 2 / 14 | 47703 / 0.00 / 2 / 14 | 47703 / 0.00 / 2 / 14 | tied: differs after the grounding |
| 26 | 40459 / 0.00 / 0 / 8 | 40459 / 0.00 / 0 / 8 | the trunk's day |  |
| 27 | - / 1.05 / 4 / 49 | - / 1.05 / 3 / 48 | the trunk's day |  |

Days aground of 27: the trunk 15, untied 20, tied 15.

**The lee shore** (each cell: the second she takes the ground or -, her least distance off the land in miles, stays missed, times taken aback)

| seed | the trunk | the hold untied (C+a) | the tie | |
|---|---|---|---|---|
| 1 | - / 0.45 / 8 / 3 | 62858 / 0.05 / 7 / 0 | the trunk's day | untied: aground where the trunk is not |
| 2 | - / 0.70 / 4 / 22 | - / 2.20 / 2 / 14 | the trunk's day |  |
| 3 | - / 5.60 / 1 / 42 | - / 5.60 / 1 / 42 | the trunk's day |  |
| 4 | 61529 / 0.05 / 1 / 2 | 61529 / 0.05 / 1 / 2 | the trunk's day |  |
| 5 | - / 3.80 / 2 / 23 | - / 2.95 / 2 / 23 | the trunk's day |  |
| 6 | - / 2.50 / 1 / 9 | - / 2.50 / 1 / 9 | the trunk's day |  |
| 7 | - / 0.70 / 1 / 6 | - / 0.70 / 1 / 6 | the trunk's day |  |
| 8 | - / 4.45 / 0 / 1 | - / 4.45 / 0 / 1 | the trunk's day |  |
| 9 | 49480 / 0.05 / 4 / 11 | - / 0.05 / 2 / 40 | the trunk's day | untied: kept off where the trunk grounds |
| 10 | 56192 / 0.00 / 2 / 52 | - / 0.70 / 3 / 9 | the trunk's day | untied: kept off where the trunk grounds |
| 11 | - / 1.45 / 8 / 28 | 62834 / 0.10 / 8 / 5 | the trunk's day | untied: aground where the trunk is not |
| 12 | 45634 / 0.00 / 4 / 2 | 45634 / 0.00 / 4 / 2 | the trunk's day |  |
| 13 | 62102 / 0.05 / 0 / 1 | 62102 / 0.05 / 0 / 1 | the trunk's day |  |
| 14 | - / 5.55 / 1 / 34 | - / 5.55 / 1 / 34 | the trunk's day |  |
| 15 | - / 1.85 / 0 / 8 | - / 1.85 / 0 / 8 | the trunk's day |  |
| 16 | 62161 / 0.05 / 1 / 1 | 62896 / 0.05 / 1 / 1 | the trunk's day |  |
| 17 | - / 5.55 / 1 / 11 | - / 5.55 / 0 / 4 | the trunk's day |  |
| 18 | - / 0.50 / 2 / 42 | 35399 / 0.00 / 9 / 63 | the trunk's day | untied: aground where the trunk is not |
| 19 | - / 0.05 / 2 / 12 | - / 0.05 / 5 / 9 | the trunk's day |  |
| 20 | 62515 / 0.05 / 3 / 21 | 62101 / 0.10 / 4 / 19 | the trunk's day |  |
| 21 | 63305 / 0.05 / 3 / 9 | - / 3.80 / 0 / 18 | the trunk's day | untied: kept off where the trunk grounds |
| 22 | - / 4.20 / 0 / 9 | - / 4.20 / 0 / 9 | the trunk's day |  |
| 23 | - / 0.20 / 2 / 52 | - / 0.20 / 2 / 52 | the trunk's day |  |
| 24 | - / 2.95 / 1 / 8 | 60821 / 0.05 / 1 / 0 | the trunk's day | untied: aground where the trunk is not |
| 25 | - / 3.80 / 0 / 0 | - / 3.80 / 0 / 0 | the trunk's day |  |
| 26 | - / 3.25 / 0 / 27 | - / 3.25 / 0 / 27 | the trunk's day |  |
| 27 | 59558 / 0.05 / 2 / 3 | 59558 / 0.05 / 2 / 3 | the trunk's day |  |

Days aground of 27: the trunk 9, untied 10, tied 9.

**What the table shows.** Untied, the station gale ends aground on 20 days of 27 for the trunk's 15: on five days she is ashore where the trunk's is not (seeds 5, 10, 11, 19, 23), and on none the other way. On the lee shore, 10 for 9: four days against three, which proves nothing either way. (a) alone mends the pinned seed and no more. Tied, the lee shore is the trunk's day in every figure on all 27 seeds, and the station gale on 26; on the 27th (seed 25) she takes the ground at the same second and the day is two lines longer after it.

**Why, at the two seeds read line by line (23 and 10).** She fills away from lying to under her main topsail, her fore and mizzen topsails going up, and a minute on her captain shapes a course across the wind. The trunk's helm puts her about at once; she misses stays and falls off, and her topsails are set ten minutes after the order. Untied, she has headway, so she is held: kept full and by under that sail in thirty knots she has lost her way in 54 s; at his next minute her captain shapes the course again; she has no headway now, so by (a) the helm does as it did, and the trunk's helm wears a ship with sternway on her (0.9, item 20): fifteen minutes, all hands, her topsails' setting belayed, "Could not wear: she would not come round."

**What the table does not show.** That the trunk's captain handles a gale well: he puts this frigate ashore on 15 days of 27 in the station gale and on 9 on the lee shore. That is the captains' ground, and wider seeds are for the test suite's third step and the captains' own package.

**The tied column and the hash.** The tied column was measured on a copy carrying the tie; the code at the hash was then proved to be that rule (2.5): the five trials line for line, the twelve seed-days that ended otherwise than the trunk's untied (each the trunk's day at the hash), the five hours under a rules captain, and the thirty passages.

### 0.8 The named exceptions to "none worse under the game's captain", with their figures

Each was put to the lead and accepted by name (2026-12-04; (h) and (i) at 21:29 and 21:59 UTC, after the rules were built). The passages are package 126's cruise off the Lizard, an hour, and its gale abeam, three hours, for every ship, under the game's own captain; the trunk beside the build. By the counts of the gate (stays missed, lines of a ship taken aback, minutes pressed aback, guns fired, sails and spars lost) the thirty passages are **1 worse and 8 better**, and the fifty-four scenarios, each left to itself an hour, are **none worse and one better** (the exercise of the great guns: a stay missed on the trunk, none on the build).

**(a) Five hulls later on their course in the cruise.** The trunk wore each at about ten minutes, her sail still going up; held for her sail, she is put about when it is made and tacks.

| | the trunk | the build |
|---|---|---|
| the brig (the lead's exception C) | wore 556 s | tacked 1,317 s |
| the corvette | wore 613 s | tacked 1,331 s |
| the frigate | wore 577 s | tacked 1,328 s |
| the razee | wore 619 s | tacked 1,004 s |
| the hermaphrodite brig | wore 563 s | tacked 651 s |

**(b) The corvette is once taken aback in the cruise** (26 s pressed aback; never on the trunk): the one passage the counts mark worse.

**(c) The merchant brig lies a-try later in the gale:** 8,204 s for 7,731, with the same six times aback and 512 s pressed aback on both, nothing lost on either. (The bilander, later with her on the first build, is the trunk's to the second: 8,095 s.)

**(d) The station stranger's trial:** the frigate chases at 9,720 s for 9,360 and is on her station again at 19,140 for 18,060: the chase begun six minutes later and twelve minutes longer (9,420 s for 8,700), her station regained eighteen minutes later. In her first twenty minutes her captain's course at 300 s, across the wind's eye, is held for her sail (kept full and by until her mizzen topgallant is set, 959 s); put about, she hangs in stays (1,044 s), is boxed off and is tacked at 1,126 s, where the trunk wore her at once (worn 723 s). Never aback, no stay missed, never aground on either.

**(e) The trade stranger's trial** (a difference declared and accepted, the privateer's rules untouched): the schooner evades from 14,640 to 57,840 s for 14,580 to 34,200, and at the twentieth hour is beating for Falmouth, forty-nine miles from the town (forty-eight from the outer road), where the trunk's was on passage eleven miles off; never fired into, never taken, never aground on either. Its cause is carried fault 29's order of sail alone: with that one mend taken out her day is the trunk's.

**(f) Truth 7-779's seventy-four** (2.3's table): held, she is put about at 322 s and steadies on her course at 791 s where the trunk's steadied on S with her course astern; her captain orders the wreck cleared two minutes later for it, and her fore topsail is set again at 11,664 s for 11,124. The test's run is nine minutes longer for her, every comparison untouched.

**(g) The cruising brig held fifty-two minutes while her wreck is cleared** (0.3; the lead's ruling).

**(h) A schooner that loses her way while her sail is making** (under a player's orders: the truths' fixture, `tests/test_staying.py`; the lead's ruling of 21:29 UTC): her head sails are set 379 s sooner than the trunk's (fore staysail 321 s for 700, jib 346 for 725); her fore topsail is set 452 s later (1,037 s for 585; in 12 kn 966 s for 552), after her topgallant (954 s for 946), and all plain sail 91 s later (1,037 s for 946); with a player's `brace sharp up` and `trim sails` given through it, all her work is done at 1,369 s for 1,099 (a reader's measure). Lying 292.5 she is never aback where the trunk's was (603 s, with no way on to lose); lying 290 she is once taken aback with way on her, 56 s after her topsail is set (1,095 s; in 12 kn 1,120 s), where the trunk's was aback at 603 s with none. A `tack ship` or `heave to` given her before her sail is made waits for the work in hand (0.9, item 41). From rest with a course to pay off for (`set plain sail`, `steer 180`) her topgallant is set at 922 s and her topsail at 993 s, where the trunk's were 927 after 582. The topgallant before the topsail is not mended, by the lead's ruling, and is carried as a fault of its own (0.9, item 40).

**(i) The convoy's commodore in her second hour** (`data/scenarios/convoy-six.yaml` left to the game's captain three hours; outside the pinned gates, whose hour for a scenario is its first; the lead's ruling of 21:59 UTC). Her mark lies dead to windward and her captain shapes "steer NE" every half hour. On the build she is kept full and by on the larboard tack from 300 s, with no manoeuvre and never aback in her first hour, where the trunk wore her (301 to 678 s), tacked her back (1,567 s) and had her once aback (1,810 s). At 4,620 s the same course is judged across the wind's eye and the helm puts her about outright with 2.3 kn on her: the helm's two knots, on a ship that has made no sail since her first minutes, so that nothing of the package's holds her or recovers her. She misses stays (4,710 s), falls off (4,763 s) and is left as the trunk leaves a missed tack: aback at 4,772 s, lifting at 5,115 and 5,449 s, taken aback at 5,527 s, steady on SE by E at 5,531 s, until her captain's next course (6,420 s; full and by 6,561 s). Over the three hours, the build beside the trunk: stays missed 1 for 0, lines aback 2 for 1, lifting 3 for 1, nothing lost on either; under a knot of headway in 4 minutes of the 180 and astern in 3, for the trunk's 16 and 12; 69 miles to her mark by her captain's account at 10,020 s for 65, from 68. The privateer of truth 7-153, evading, is 7.05 miles from her at three hours for the trunk's 17.85, opening at every ten minutes and never closing (2.4). Carried already as the captains' (the lead: fault 51's first half and fault 55).

**The better, beside them.** The seventy-four, the sixty-four and the three-decker in the cruise missed stays on the trunk (368, 368 and 376 s) and tack on the build (678, 693 and 780 s). The two schooners in the cruise are pressed aback one minute for five; in the gale never, for two minutes and a half. The frigate in the gale is never aback for once (140 s). The brig in the gale lies a-try at 7,573 s for 8,034.

### 0.9 Found and not mended, each in a line

The orders that show each are in section 1 (items 1 to 17) and in 2.8 (the rest); the lead takes them into the carried faults at the merge. By the owner's measure none is mended here.

1. "Hove to" is said at up to 4.5 kn of headway (the corvette in 15 and 20 kn; the heave-to's own band).
2. "Hands to the after braces; heave to." is said when it is the head yards that are backed.
3. With the main topsail alone taken in, the main topgallant is laid to the mast and she fails to heave to in 30 kn.
4. The lifting line says "the wind 90° on the larboard bow ... trim for close hauled" of a wind abeam.
5. The land's refusal says "1 cables off" and "0 cables off".
6. Every nation's man-of-war answers the hail with the King's words; a voyage's place takes a small or a great letter by its first word.
7. Hove to, a fore-and-after's staysail drawn by order is backed again by the watch within a minute, with no line.
8. `check` does and says what `ease` does.
9. The cutter's mainsail is "the main sail" in a sheet's reply.
10. The bilander's tack waits behind her settee's sheet although the runner has a rule to let it pass.
11. The sixty-four can be said to lie a-try with her head five degrees from the wind and her staysails aback.
12. A boat's coming to her grapnel and her weighing are a ship's in their words.
13. A schooner at rest with the wind abeam, given a close-hauled course to windward of her head, rounds up under her gaff sails and goes astern.
14. A ship kept full and by with her yards braced sharp up by the helm lies seven and a half points from the wind in 12 kn.
15. The box off is begun long after its cause is gone (the merchant brig from rest: "box her off!" at 355 s, begun at 1,039 s).
16. `run out the starboard battery` is refused.
17. A far ship put on the sea with no intent has no captain until one is given.
18. **A ship with no head sail set and way on her will not heave to, and this package brings a ship from rest under her topsails alone to that state:** on the trunk, her yards never braced, she had half a knot at the order and hove to; braced for her course by her watch she has three knots, and is refused (a reader's finding, loud: a player who gives `set topsails` and then `heave to` is worse off than on the trunk) (the brig under her two topsails, 2.97 kn: "Could not heave to: she would not lie to", ten minutes on, 124 degrees off at 1.4 kn). Cause: the helm is put a-lee at the order, before her backed topsail has taken her way off, and with nothing forward to hold her head she comes through. The orders that serve her: `back the main topsail` with the helm as she goes, then `heave to` when her way is off. Measured and not built, by the lead's ruling (carried fault 59): with the helm kept until her way is under the script's own figure she is hove to at 210 s and hove to no longer at 620 s; and it moved no line of the five trials, the 30 passages, the 54 scenarios, or the 108 tests that heave to.
19. The helm judges two knots, three for a held course, way enough to stay, whatever the ship and the wind (the sixty-four in 10 kn misses stays from 2.8 kn on both trees).
20. **The trunk's helm wears a ship that has sternway on her:** its test of the way to wear is her speed through the water, not her headway (the station gale at seeds 23 and 10 with the hold untied: fifteen minutes, all hands, "Could not wear: she would not come round."). The lead's, for the captains' work with the gale's seeds.
21. The game's captain does not set again the sail he took in to pay her off (the sixty-four's hour: her mizzen course).
22. The game's captain, engaging, takes her round by the stern by helm orders in steps and nothing is done to her sheets or her yards.
23. A course all but dead opposite her head can be judged across the eye, held, and ten seconds on judged by the stern.
24. `square the yards` given to yards that already stand square as rigged is not an order that has braced them: the watch still braces them for the course.
25. Work begun short-handed does not take up the hands that come free later (the brig's jib set by three hands of six in ten minutes).
26. The watch's line for the course says "Braced N yards for the course steered" while some of those braces still wait for hands.
27. 37a's clause reads oddly beside yards that are on deck ("... the upper yards braced in from sharp up, level by level, as for a breeze; the topgallant and royal yards are on deck.").
28. A kept jib that comes to its dire line while `lie a-try` is already handing sail stands until the handing ends, and can blow out meanwhile.
29. Under her topsails alone, braced sharp up by the wind in 15 kn, a ship of three masts gathers sternway.
30. A sail the hands are hoisting when she is brought to is finished after she lies to.
31. `trim sails` by the standing order after a tack takes the dispatch cutter aback (both trees).
32. **The tie leaves a ship her watch has not braced to the trunk's helm** (0.3): the frigate braced sharp up by order and then making sail is put about at five minutes with five sails making, hangs in stays, and is twice taken aback after.
33. **The cruising brig is held fifty-two minutes on her old tack while her main topmast's wreck is cleared** (0.3): the lead's ruling, said with its figure; she is told, and the manoeuvre is her captain's to order.
34. **On a hull with a whole lateen a failed tack's line names the tack she was put about from,** as before; on the polacre probe that is the tack she lies on two minutes later, though as the line is said she is still paying off with the wind nine degrees from dead astern on the other side.
35. **A lugger's own hold-outs from the two helm rules can no longer be reached** (2.6): the tie holds her out first. Kept as second guards.
36. A plain `trim sails` given while a small watch is making sail is done when her sail is made: the merchant brig's, two minutes into `set plain sail`, at 3,765 s (the trunk's turn, and truth 7-820's pin of it; the first build did it at 512 s and by measure that cost the game's captains).
37. The gate's counts do not see a line parted (the bilander's main topmast staysail sheet, 2.9, item 9: her row of counts read the same with the sheet parted and the sail in ribbons). The lead's to carry.
38. A trim queued behind sail not begun is answered "Braced eight yards to the wind, ..." at the order, though its braces wait their turn (the merchant brig of item 36, fifty-eight minutes): 27c's words cover a wait for hands, not a wait for its turn. The trunk's, the same there (a reader's finding).
39. In the control world of truth 7-779 (the seventy-four with her fore topmast gone and the captain's spar work taken out, which is no game anyone plays), the hold has her on the other tack at the hour, her `wear at the hour` fails after fifteen minutes ("Could not wear: she would not come round", no head sail set) and she lies with a knot of sternway for the last hour, where the trunk's wore; the test's "no less way" then compares 3.90 kn with -0.94 (a reader's finding).
40. **A schooner that loses her way while her sail is making has her fore topgallant set before her fore topsail** (954 s and 1,037 s; the trunk 946 after 585): carried fault 29's order of sail gives her head sails the hands first, and no rule keeps a topgallant for its topsail (a reader's finding; the build's). From rest with a course to pay off for she shows it too (922 s and 993 s; the trunk 927 after 582); with no course given her sail is the trunk's to the second. Not mended, by the lead's ruling; carried as a fault of its own.
41. A `tack ship` or `heave to` given to that schooner with her sail still making waits for a brace in hand, and the `heave to` then behind the sheet trims of the player's last `trim sails` (hove to more than four minutes after the order; the trunk's rules of the turn).
42. The trade stranger's schooner evades for exactly twelve hours on the build: perhaps a limit of the captains' rules (a reader's observation, not traced).
43. (Withdrawn: not the game's. `tests/test_reckoning.py`'s boards set the account right without bringing it up first, and it read 1.4 miles out on the same tick; the game's own orders that set it bring it up. A reader's finding; the fixture is mended, 2.4.)
44. A sail put on the sea a mile off on a moonlit night is not sighted in two hours by a frigate hove to (a probe; not traced).
45. Three runs of the merchant brig under a player's orders are worse by a count of lines aback (2.5).
46. **The helm puts the convoy's commodore about outright at 2.3 kn in her second hour, she misses stays, and nothing of the package's holds or recovers her** (0.8, i): the helm's two knots (item 19) on a ship that has made no sail since her first minutes; the tie leaves her as the trunk leaves a missed tack. The captains', carried already.

### 0.10 Declared first: what a player or a model's seat is served differently

Every difference is in a line of the log, a reply to an order, or what the ship does at an order; a seat is served the same lines as the player. The list is the builder's own, made before any reader's.

**What she does**

1. **Her yards are braced for the course by the watch as her square sails are set** (27a; 0.2), with a line of its own, the bracing going with the sail just set (W). It ends the "Her sails lifting ... the yards are not trimmed for this course" and the "Taken aback" that followed `set plain sail` and a course alone.
2. **From rest, a helm order for a course nearer the wind than she will lie is kept full and by on the nearer tack** (27); before, she was steered into the wind's eye.
3. **A waiting box off, wear, tack or heave-to, with the brace it waits on, is given hands before the setting of sail that has not begun** (C; 0.1). A `tack ship` given five minutes after `brace sharp up` while sail is making is answered 294 s on, where the trunk answered 3,109 s on. Any other brace or trim keeps its turn, as on the trunk.
4. **A course whose tack or wear is refused at its turn is held for her again** (29b) and given when she has the way; before, it was let go.
5. **A fore-and-after from rest who must pay off for her course has her head sails set first and her mainsail kept off her** (29c), said once. The same where she loses her way while her sail is making: the truths' schooner has her fore staysail and jib set 379 s sooner than the trunk's, and has her fore topsail 452 s later (1,037 s for 585), after her topgallant (954 s), and all plain sail 91 s later; from rest with a course to pay off for, her topgallant is set at 922 s and her topsail at 993 s where the trunk's were 927 after 582 (0.8, h; 0.9, items 40 and 41).
6. **Heaving to** (32): it waits for the sails she lies to under that are still going up (the frigate given `heave to` two minutes after `set plain sail` is hove to at 653 s, where the trunk refused the order, "No sail is set on the mainsail to lay aback", and she stood on); it belays the setting, not begun, of sail she does not lie to under, and says so; with the fore topsail backed alone her driver is kept; and with the fore topsail alone to back and nothing set abaft it is refused in words.
7. **`lie a-try` belays the setting, not begun, of sail she does not lie a-try under, and given before her topsail is set waits for it,** where it was taken and then refused.
8. **The helm does not put her about or wear her for a course across the wind's eye while her ordered sail is still making, where her watch has braced her yards in this making of sail and she has headway** (0.3): she is kept full and by, told why, and put about when her sail is made. Under the game's own captain this makes ships later on their course than the trunk, which put them about or wore them at five minutes: the named exceptions of 0.8.
9. **A held course is not given while a sail is being taken in or reefed, nor while a wreck is being cleared;** for the wreck she is told once (0.3): a line a player's log gains.
10. **After a held course's tack misses stays she is kept full and by on her tack, her course held and said, and worn round for it when she has the way** (0.4).
11. **A kept jib at its dire line is taken in before work that has not begun** (31a).
12. **A boat with one standing lug is got under way from her grapnel under her lug** (34).
13. **`ease` and `check` of a sheet said without a side act on the sheet that holds the sail** (42a).

**Words alone**

14. A brace or a trim of which nothing has begun says so (27c).
15. `trim sails` given to yards standing sharp up says what it does to the upper yards (37a).
16. The kept jib's strain line no longer advises an order already given, and its take-in by the hands ends without a second line (31b, 31c).
17. Of 39, the four built: `fire the quarterdeck` and `fire the forecastle`; `run out` or `run in` a deck's guns alone refused in the gun deck's words; a far man-of-war with no captain answers the hail by her nation and kind; the first tick's `trim sails` is taken.
18. The land's refusal names the nearest water's point by the compass point's name (43).
19. **A failed tack's line names the tack she lies on** ("Squared the yards; she fell off on the starboard tack, to try again or to wear."), where it named the tack she was put about from; the same on both where she has fallen back, as she nearly always has. Not on a hull with a whole lateen.
20. Fault 30 changes no line a player is served.

**What follows in play from the above, with no rule of its own**

21. A ship that stands on faster is warned sooner and farther off: the pilot's "the Black Rock five cables ahead" is "seven cables", and by the lead "three cables" is "four" (`tests/test_ports.py`).
22. The shipped scenarios left to their captains differ in the lines listed by scenario in 2.5; by the counts of the gate none of the fifty-four is worse in its first hour.
23. The two strangers' trials (0.8): the station's frigate chases six minutes later and twelve minutes longer, and is on her station again eighteen minutes later; the trade's schooner evades twelve hours for five and a half and is beating for Falmouth at the twentieth hour, forty-nine miles off, where the trunk's was on passage eleven miles off. Never fired into, never taken, never aground.
24. Truth 7-153's privateer, 7.05 miles from the escort at three hours for 17.85, opening at every ten minutes (2.4); and the convoy's commodore in her second hour, put about outright by the helm, missing stays and left (0.8, i).
25. Three runs of the merchant brig under a player's orders are worse by a count of lines aback (2.5).
26. A captain below in a ship that lies quietly hove to is not sent for: truth 7-378's fixture, whose calls on the trunk were all for a ship standing on with her yards square, is called by his own tripwire now (2.4).

## 1. The ground report (step 0)

The faults were reproduced and traced by the builder (34, 39, 43) and by five investigators working apart from one another in scratch copies, each of whom changed nothing in the repository (27 and 29; 30; 32 and 37; 42; 31). Where a mend was tried, it was tried in a copy of the game and is not yet built.

**In short.** None of the ten has its cause in a physics equation. Three share one cause (the second half of 27, the mechanism of 29, and 31's queued tack: the runner gives hands to waiting work in the order it was ordered, so the braces wait behind every sail of `set plain sail`, and the helm's box off, wear and tack and the player's tack wait behind the braces). Two are not what their entries say: 37 is not about the moment of the trim (the tack ends braced sharp up, and `trim sails` braces the upper yards in, at any moment, by package 37p's design), and 30's time that does not grow is the hands' time at the braces, not the ship's swing. One entry's figure has no source in the repository (30: "five to ten minutes" for a first-rate).

### 27. From rest, `set plain sail` and a course alone leave her yards unbraced

**Reproduced.** The merchant brig at rest, wind north 12 kn, `set plain sail` then `steer NNN`, both at the first tick; after 1,200 s:

| Lying | Course | Her head after | Off the course | Way | Helm |
|---|---|---|---|---|---|
| 000 | 090 | 106 | 16° | 1.38 kn | the course |
| 000 | 070 | 097 | 27° | 1.04 kn | the course |
| 045 | 060 | 108 | 48° | 1.88 kn | the course |
| 000 | 045 | 112 | 67° | 0.23 kn astern | the course |
| 045 | 270 | 104 | 166° | 1.41 kn | full and by (see 29) |
| 315 | 045, 090, 135 | 256 | 121° to 166° | 1.41 kn | full and by (see 29) |

Courses 135, 180 and 225 are reached at 3.4 to 3.5 kn. The log, from 000 for 090: 0 "Helm ordered: steer E (90°)."; 614 "Her sails lifting, the wind 90° on the larboard bow: the yards are not trimmed for this course; trim for close hauled, or keep her away."; 638 "Taken aback: the sails pressed against the masts and she lost her way."; 672 "Steady on E (90°)."; and at 1,200 s every yard still square. The entry's own figures (34° to 62° off at 1 to 1.7 kn) were not met exactly by any of twenty-four pairs of heading and course tried, steady or in gusts; the nearest is 045 for 060. They were probably taken on the tartane's scratch tree.

Other ships, the same orders (000 for 090; 045 for 060): the frigate 18° off at 1.81 kn, 46° off at 1.91 kn; the 74 18° at 1.32, 28° at 1.18; the corvette 16° at 1.94, 16° at 1.42; the brig on her course at 2.6 kn, 9° off going astern at 1.08 kn; the cutter and the topsail schooner on their course, or within 11°. With all hands called first the merchant brig is 2° off at 1.91 kn and 36° off at 0.56 kn.

**The player's cure does not reach the merchant brig.** `trim sails` given a second after the two orders is answered "Braced eight yards to the wind, 0° on the starboard bow." and then, yard by yard, "Not hands enough on deck to brace the fore topsail yard; the watch is setting the foresail": the yards stay square until the last sail of plain sail is set, about 3,100 s on. At 3,600 s she is 29° off going astern at 1.6 kn. On the frigate the same `trim sails` braces to the wind on her head as she lies (dead ahead), which for a course of 090 is the wrong tack: 41° off.

**Cause** (none of it physics), two things:
1. Nothing braces the yards for a course steered by compass. They are square at the start (`ship/parts.py`, `brace_angle = 0.0`); setting a square sail has no step at the braces (`data/evolutions/set_square.yaml`: loose, sheet home, hoist, haul aboard); `steer` moves the helm alone (`orders/navigation.py`, `steer_degrees`); the one brace the watch makes of itself is `scripts._brace_up_for_the_helm`, reached only when she is kept full and by (`keep_full_and_by`); and `trim sails` trims to the wind she has at that moment (`verbs._trim`), not to the course. The books of the shipped passages cure it themselves with a standing order ("trim to the course": at steady on the course then trim sails), which never fires here because she is never steady on the course.
2. With a small watch the braces wait for hands behind every sail of `set plain sail` (`Runner._start_waiting`, `evolutions/runner.py`: waiting work is begun in the order it was ordered). This is the cause shared with 29 and 31.

**What a seaman would have done.** The braces are tended as the topsails are hoisted, the yards braced for the cast and the course, and she is trimmed and stood on before the rest of the sail is made: Luce, *Text-Book of Seamanship*, 1884, ch. XXII, "To get under way and stand out on a wind" (Case 1, plate 109), pp. 381 to 382 ("Tend the braces! ... Hoist away the topsails!", the after yards braced up for the tack she is to cast on and the head yards abox, then the head yards braced round, "trim the yards and stand out to sea, making sail as required"); and p. 392 (Case 16) for a ship to go off before the wind, her yards squared. Darcy Lever, *The Young Sea Officer's Sheet Anchor* (the repository's printing of 1827; first printed 1808), "Casting", p. 110 by that printing's index, has the same: the fore topsail aback, the main and mizen sharp up, the head yards braced about and filled when she has fallen off, "sail may be set according to circumstances". (Pages read from the repository's OCR texts by their running heads; the 1808 printing's page is not known to me.)

**Proposed.**
- **(27a) Getting under way from rest, the watch braces the yards for the course given as each square sail is set.** Only when she has under a knot of way and the helm is steering a course (not kept full and by, where the helm's own brace already acts), no tack, wear, box off, heave to, fill away, getting under way or brace in hand, not hove to, not aground. The yards go where `trim for the wind ...` would put them for that course's wind, by the hands that set the sail, so it does not wait for hands. Measured in a copy (set at once there; to be built as a step of the setting), 1,200 s on, old beside new: the merchant brig 000 for 090 16° off at 1.38 kn, now 1° off at 3.26 kn; the frigate 18° at 1.81, now on her course at 6.02; the 74 18°, now on her course at 3.57; the corvette 16°, now on her course at 6.18. A course inside six points (045 for 060) is still not laid by a square-rigger, and two are worse for being braced sharp up toward it: the corvette 16° off at 1.42 kn ahead becomes 16° off going astern at 0.96 kn, the brig 9° off astern at 1.08 becomes 23° off astern at 1.51. To be declared, or cured by 29's proposal (a course too near the wind kept full and by, as getting under way already does: `GetUnderWayScript._steer_out`).
- **Why the gate of a knot:** without it the same rule braces the whole rig again each time a sail is set on a ship already under way on a compass course (the frigate at 4 kn: the yards moved at 320, 448 and 552 s between the player's own trims; her state at the end the same). With the gate a ship under way is as she was.
- **(27b) The helm's own work goes before sail not yet begun** (below, under 29: one mend for 27's second cause, 29 and 31's tack).
- Not proposed: `steer` trimming when she is steady on her course. She is never steady on it here, and it would speak twice where the books' standing order speaks now (twelve shipped passages).

**What would move.** No lateen hull (square yards only, and the rule is held off a hull with a whole lateen). **Shipped scenarios: this fault is in them, and the mend is meant to change them.** Thirty of the shipped scenarios and trials give `set plain sail` among their first orders, fourteen with a course beside it; six begin at rest (the three gate-5b passages with `steer N`; `agincourt-sound`, `azores` and `madeira` with `shape a course`), and the rest begin with five or six knots of way and no sail, which is spent before the topsails draw. Of the fifty-four scenarios and trials, each run an hour on the trunk as it begins, seventeen log her sails lifting or taken aback in that hour, eleven of them by the very line above ("the yards are not trimmed for this course", seventeen times in all; `lesson-falmouth` six of them, two of the captain's trials one each). Each of those logs changes under 27a, and so do the pins of the recorded passages that begin so; I cannot count them before the build's proof has run every scenario trunk beside hash, and will list every line. The gate above ("under a knot of way") is my first form of "getting under way"; the form I will build and measure is: while no order has braced her yards since they stood square, or she has under a knot of way. Other pins: the truths' helpers give `brace sharp up` in the same breath as `set plain sail`, which the gate leaves alone; by a grep 98 lines of the tests give `set plain sail` in about thirty files, and those that steer a course with it and read her before a trim will move (my guess: ten to twenty tests besides the recorded passages).

### 29. A course given dead before the wind in a shifting wind can be lost

**As written, not reproduced on a committed square-rigger; its mechanism is.** The entry's orders (lying 292, the wind from 003, the default gusts of 0.3 and 0.3, `set plain sail`, `steer south`) bring every committed square-rigger and the cutter to south: the merchant brig in 317 to 347 s over six gusty seeds, the brig 204 to 212, the frigate 351 to 392, the 74 594 to 835, the corvette 344 to 369, the cutter 328 to 412. The course is held at the first tick ("she has no way on her; she is kept full and by on the starboard tack until she has, then gybed for it") and given at 24 to 34 s by the helm. No committed ship was refused "She has no way on her to wear" in any run. (The entry was the tartane's, on a scratch tree: her wear also waits behind her lateens' work.)

Two things of the entry do show on the trunk:

1. **The two schooners never reach south in two gusty seeds of six** (the entry's own count; seeds 2 and 6, ending 324° and 317° at 0.7 kn; in steady wind every seed reaches it at 1,028 s). By another road: the helm is given south at 24 s, the foresail and the mainsail are set at 196 and 310 s with no head sail yet, she rounds up under them with no way ("Her sails aback; she had no way on to lose." at 337), and the helm cannot bear her away; the staysail and the jib come at 660 and 683 s, too late. Given her head sails first (`set the jib`, `set the fore staysail`, then the same two orders) she is south in 154 to 161 s on all six seeds.
2. **The course lost while a wear waits:** the merchant brig lying 045, `set plain sail`, `steer 270`. 0 "... W (270°) lies across the wind's eye from her head, and she has no way on her; she is kept full and by on the larboard tack until she has, then put about for it."; 337 "Braced up for the larboard tack, the after yards two degrees sharper." (said; the yards did not move: "Not hands enough on deck to brace the main yard; the watch is setting the mainsail"); 345 "Her sails aback; she had no way on to lose."; 355 "Two minutes in irons, going astern, and she will not pay off: box her off!" and "'Box off' will follow 'brace the fore yard', which the hands are still at."; 391 "She has way on her now: W (270°) lies across the wind from her head, by the stern; she is worn round for it. 'Wear ship' will follow 'brace the fore yard', which the hands are still at."; 1,450 "Steady, full and by, the wind 90° on the larboard bow." The braces begin at 3,176 s, when the spanker is set; she is boxed off at 3,517 and has worn at 3,931. At 1,200 s she lies 104°, 166° from her course, at 1.4 kn. With larger watches the same orders wear at 763 s (the frigate), 924 (the 74), 860 (the corvette), 984 (the brig).

**Cause.** `orders/navigation.py`: `judge_course` holds a course across the wind for want of way and keeps her full and by; `keep_course_pending` gives it when she has way and a square sail set, and forgets it at that moment (`extra.pop(COURSE_PENDING)`), before the wear or the tack has begun. The wear then waits in the runner behind the braces (which wait behind the sails: 27's second cause); if its turn finds her without way it fails (`data/evolutions/wear.yaml`: half a knot) and nothing holds the course again, the helm left full and by. South from 292 with the wind at 003 is read as a wear because it lies 3° past dead astern (`_crosses`).

**What a seaman would have done.** Kept the order: a course given is steered when she can be brought to it, and a wear that cannot be made for want of way is made when she has it. For the schooner, head sail first and the after sail kept off her till she has paid off: Luce 1884 ch. XXII as above (the spanker set after she has fallen off, p. 382; its boom guyed to the side she casts to, p. 383), and the game's own getting under way of a fore-and-after, which holds the main sheet eased till she has cast (`GetUnderWayScript`, Luce 1884 ch. XXXIV, "Sloops").

**Proposed.**
- **(29a, with 27b and 31d: one mend) The helm's own work (its brace, box off, wear, tack) is given hands before sail-setting that has not begun.** Measured in a copy on the merchant brig, 045 for 270 and 315 for 090: she has worn at 1,447 s where the trunk takes 3,931; at 1,500 s she is 2° off her course at 2.68 kn where the trunk's is 166° off at 1.41 kn. It still waits for the one sail the watch is setting. (Getting under way already belays sail work: `get_under_way.yaml`.)
- **(29b) A course held for a wear or a tack stays held until the manoeuvre has begun,** and if the manoeuvre is refused at its turn she is judged for the course again when she has way. No refusal came in my runs on committed ships, so this is unmeasured there; it is the entry's own failure.
- **(29c) From rest, with the helm steering a course, a fore-and-after's plain sail sets her head sails before her after sail.** Not built or measured as a rule; by the player's hand it cures the schooners' two seeds. It changes the order in which every fore-and-after's plain sail goes up from rest, so I put it to the lead apart from the others.
- Tried and not proposed: a box off while the helm steers a course (six seeds of six then never reach south); waiting for a knot before the gybe (five of six never); a course within a point past dead astern read as the helm's alone (harmless, and little gained on today's ships).

**What would move.** Pins: `tests/test_ships.py` alone reads `helm.course_given` and the held course (five tests, ten lines); 29b moves one line of one (`"course_pending" not in w.ship.extra` at the moment the wear is ordered). 29a changes the order of work on any ship given a course across the wind, or a tack, while plain sail is being set by a small watch (see 31d for the count). No shipped passage gives a course across the wind from rest.

### 30. A tack's time does not grow with a ship's size as it should

**Reproduced as measured; no physics equation is at fault; and the figure it is measured against has no source for a first-rate.** Nothing is proposed in physics and nothing was changed.

The tack's seconds from the order, settled, from 290, 292.5 and 295 (every cell equal to package 125's table of 28 November):

| Ship | Length, tons | 12 kn | 15 kn | 20 kn |
|---|---|---|---|---|
| frigate-36 | 41.8 m, 1,270 | 311 174 327 | 343 447 370 | 223 232 272 |
| corvette-20 | 34.5 m, 470 | 312 319 331 | 208 313 341 | 228 229 232 |
| razee-44 | 48.8 m, 1,925 | 336 358 390 | 434 427 484 | 375 362 358 |
| sixty-four | 48.8 m, 2,170 | 210 223 243 | 244 251 266 | 279 304 311 |
| seventy-four | 51.2 m, 2,600 | 208 220 237 | 237 243 258 | 288 312 296 |
| brig | 26.8 m, 413 | 401 385 378 | 440 454 455 | 319, missed, missed |

**The three-decker's file is on no branch of this repository** (her generator is a stub that writes nothing), and the probe of `tests/rig_fixtures.py` is the 74's hull with a third deck: it tacks as the 74 does, to the second. So her own 258 to 293 s could not be measured. On scratch files (the 74's rig on her design's hull and rudder: 61.26 m, 4,440 tons) she goes about in 478, 527 and 534 s in 15 kn; the 74 lengthened alone in 265 and 263 s (and misses once); the 74 made 4,440 tons alone in 183 to 189 s, quicker than the 74.

**Where a tack's time goes** (15 kn, from 290, 292.5, 295): the swing from "helm's a-lee" to head to wind is 67 to 77 s for the frigate, 94 to 111 for the 74, 41 to 45 for the brig, 152 to 166 for the scratch three-decker; the after yards' swing is 55 to 58 s and the head yards' 57 to 59 s on every one of them; the rest, to "tacked", is 177 to 279 s for the frigate and 55 to 69 for the 74.

- **The swing does grow with her length.** Through the first four points it takes 2.4 to 3.3 times her length over her way at "helm's a-lee" on every square-rigger (the frigate 2.44 to 2.55, the brig 2.56 to 2.65, the 64 and the 74 2.70 to 2.76, the razee 2.67 to 2.74, the corvette 3.1). The swing is her rudder against the water's damping (`physics/hull.py`: `rudder_forces`, `yaw_damping`), and her inertia is spent in 7 to 15 s of a swing of 70 to 170. So in the model a ship turns as her length over her way, and **her weight alone does not slow her: a heavier ship carries her way through stays** (`surge_mass`) and pays off the sooner. Both are defensible; if the owner wants displacement itself to slow the swing, that is a change to the hull's yaw equations (`yaw_inertia`: the weight times a quarter of her length squared, half as much again for the water; no source given there; `yaw_damping`: "Principles of Naval Architecture, the controllability chapter", its size fitted to the frigate), and I stop there.
- **What does not grow is the hands' time at the braces:** `brace_s` of `data/evolutions/tack.yaml`, 45 s for each of the two swings on every square-rigger whatever her yards (times the weather's factor: 104 to 128 s of every tack). More hands are never quicker (`crew/hands.py`). A ship's file may give its own (`timing: tack: brace_s:`); none does, and it touches neither her helm nor her rudder, so "no setting of her file that holds her helm reaches it" is true only of the settings her builder tried.
- **The ships of the line tack quicker than the frigate** because the frigate comes out of stays with too little way and gripes (TuningNotes, truth 10), not because of size.

**The source.** "Five to ten minutes" is truth 10's band for a *frigate* (`docs/TechnicalSpec-M0-M2.md`, with no source there), since given to Luce in the tests and the notes ("Luce's p. 417 ... five to ten minutes", `docs/dev/M7-WorkPackages.md`). The repository's text of Luce 1884 p. 417 gives the moment to haul the after yards and no time; I found no time for a tack in either of the repository's texts of Luce. The nearest is one occasion, not a rule: Luce 1866 (the printing of 1877, about p. 407), a merchant ship "of about six hundred tons" that slipped and "in less than ten minutes she was tacked". The three-decker's own design says of her time in stays "judgement: no source ... was found". A first-rate's five to ten minutes wants a source in hand before a band is set on it.

**What a seaman would say.** That a first-rate's yards take longer to swing than a frigate's is plain; by how much I have no source.

**Proposed (the lead's and the owner's to rule; nothing built):**
- **(30a) Nothing changed,** the finding recorded: the model's tack grows with length, the three-decker's builder may give her file her own `brace_s`, and the band wants a source.
- **(30b) The braces' time grows with the yards:** `brace_s` times the main yard's length over the frigate's (24.3 m), never under one. JUDGEMENT, no source for the law. The frigate and everything smaller are unmoved; the 64 and the razee (27.5 m) 51 s, the 74 (29.5 m) 55 s, the three-decker about 63 s. Measured on the 74 by a scratch file at 55 s: 12 kn 217, 221, 287 (208, 220, 237); 15 kn 299, 299, 347 (237, 243, 258); 20 kn 312, 329, 350 (288, 312, 296). Pins that move: truth 7-761's bands for the 74 (four winds), the 64 and the razee, 7-762's for the same three shortened, and `tests/test_bellerophon.py`'s "she stays quickly" (the 74 under the frigate's least, 343 s: 347 from 295 breaks it): by my count some twenty-five bands in three tests. No shipped scenario sails the 74, the 64 or the razee, and no `.orders` file tacks.

I recommend 30a now, and 30b only with a source for the law.

### 32. `heave to` given before the main topsail is set

**Reproduced, and wider than written.** The state comes of itself only on ships whose watch sets the fore topsail first: the corvette (fore topsail set at 360 to 463 s, main at 690 to 895) and the merchant brig (1,249 to 1,604 and 1,785 to 2,301 s, her jibs and spanker still to come). The frigate and the brig set the main first and the 74 both together.

- The corvette, `set plain sail` then `heave to` at 600 s, from 292.5, 270 and 240: in 30 kn she fails three times of three ("Could not heave to: she would not lie to on the starboard tack, the wind on the starboard bow; the fore topsail left aback and the helm amidships." at 1,200 s; she ends 133° off at 6.4 kn). In 15 and 20 kn she is logged "Hove to ... fore topsail to the mast" lying 64° off with 2.9 and 3.9 kn of way, where settled she lies at 1.2 to 1.9.
- The merchant brig, 30 s after her fore topsail is set, in 15, 20 and 30 kn: fails six times of six, ending 126° to 128° off at 2.2 to 4.3 kn. Her fore topsail is the only sail she has set.
- By order (`take in the main topsail`, `take in the main topgallant`, ten minutes, `heave to`), 15 and 30 kn: the corvette, the frigate and the 74 heave to on the fore topsail, 73° to 84° off at 1.0 to 2.3 kn; the brig fails in both and ends before the wind, 177° off.
- Settled, in 30 kn, all of them heave to on the main topsail, 59° to 63° off.

The corvette's log, 30 kn: 600 "Order: heave to."; 601 "Hauled up the courses; brailed up the spanker."; 601 "Braced the fore topsail aback; braced up the other yards; hauled aft the head sheets; helm a-lee."; 618 "Set the mizzen topsail."; 728 "Set the fore topgallant." and "Fore topgallant yard bending like a whip ..."; 915 "Set the main topsail."; 959 "Set the main topgallant."; 1,029 "Set the mizzen topgallant."; 1,200 the failure. She lay 77° off at about 2 kn five minutes after the order, and was then driven ahead at 5.5 kn by the sails that went on being set.

**Cause** (the order's script, not physics), two things:
1. `HeaveToScript` backs the main's yards if a sail stands on them, else the mast with the most (`scripts.yards_to_back_set`: package 37k's rule, by Luce's "to heave to with the fore topsail to the mast"); a main topsail *being set* does not yet stand, so it is passed over. It then braces every other yard full, hauls up the courses and brails the spanker unless the backed yards are the aftermost, and never asks whether any sail is full abaft a backed fore topsail. With none (both brigs) she pays off before the wind. `tests/test_lying_to.py` pins the words of that case ("Braced the fore topsail aback" on the brig) and not whether she lies to; on the trunk she does not.
2. The setting of plain sail goes on after the order: the topgallants are set over a ship heaving to, the fore topgallant on the backed yards; she forereaches above the 4.5 kn at which the order gives up, and the failure puts the helm amidships with the fore topsail still aback, which is what pays her off.

**What a seaman would have done.** With the fore topsail to the mast he keeps the after sail full and the spanker set, and has no topgallant set over it: Luce 1884, ch. XXVI, pp. 440 to 441 ("you may brace aback the head yards, and keep the after ones full. The after sails will keep her by the wind, while the head sails will deaden her headway"; "To heave to with the fore topsail to the mast": the courses hauled up, the main and mizzen topsails braced up, the helm down, the jib sheet flat aft, "ease the spanker sheet"; with much headway "settle down the topgallant sails and royals, or clew them up"); Lever (1827 printing), "Heaving to", p. 94 by its index: the courses brailed up, the topgallant sails lowered, the helm a-lee, one of the topsails laid aback; Steel, *Elements and Practice of Rigging and Seamanship*, 1794, vol. 2, "To fill, when lying-to with the fore topsail to the mast" (the mizen is set and the after topsails drawing). With the main topsail going up he would wait the minute for it; with one topsail set and nothing abaft it he would not try to lie to under it.

**Proposed** (each held off a fore-and-after and a lateen hull):
- **(32a) The main topsail first.** If nothing stands on the yards she would back and the watch is setting (or is about to set) a topsail on them, the order says so ("The main topsail first; she will heave to with it to the mast.") and heaves to when it is set. Measured in a copy: the corvette's nine cases all heave to with the main topsail to the mast, 60° off at 1.2, 1.5 and 1.9 kn, 196 to 529 s after the order (three failures and six forereaching at 2.9 to 3.9 kn before).
- **(32b) With the fore topsail to the mast and no square sail standing abaft it, the spanker is kept set, its sheet eased,** not brailed up. Measured: the brig by order then heaves to on the fore topsail 65.5° off, at 2.1 kn in 15 kn and 4.1 kn in 30 (she failed in both).
- **(32c) Heaving to belays the light sail still being set** (topgallants and above, and what plain sail has not begun), saying so; the player sets it again when he fills. Not yet measured: it is the half of the cause that 32a leaves when the main topsail is already set and the topgallants are not.
- **(32d) Where she has one topsail set and no after sail to set against it, and none going up, the order is refused in words:** "She has no after sail set to lie to with the fore topsail to the mast." This is the merchant brig's case: under 32a and 32b together she still fails four times of six, having no jib and no spanker yet.

**What would move.** Pins: `tests/test_lying_to.py`'s brig (words only, expected to hold), and whatever reads "brailed up the spanker" of a ship with the fore backed (36 places name the spanker's brailing, in `test_bilander.py`, `test_rig_words.py`, `test_settee.py`; I expect two or three to be this case). `test_lying_to.py`, `test_settee.py` and `test_schooner_mast.py` pass on the copy with 32a and 32b. Scenarios: seven passages' orders heave to (the frigate's four, the merchant brig's `morocco`, the schooner's two), each given to a ship long under sail with her main topsail set, so I expect no line to change; `morocco` is the one to watch.

### 37. One `trim sails` given while a ship gathers way after a tack

**Reproduced in its figures; the cause is not the one written.** One `trim sails` after the tack, against none, her speed 900 s on:

| Ship | Wind | None | One trim (at "tacked", or 30 s to 600 s after) |
|---|---|---|---|
| brig | 10, 15, 25 kn | 3.51, 5.21, 8.14 kn | 0.21 to 0.26, 0.31 to 0.34, 0.41 kn slower |
| frigate | 10, 15, 25 kn | 3.64, 5.42, 8.62 kn | 0.24 to 0.27, 0.35 to 0.37, 0.47 to 0.49 kn slower |
| topsail schooner | 10, 15, 25 kn | | 0.20 and 0.25 kn faster; the same |

**The loss is the same whenever the trim is given** (at the moment she is tacked, ten minutes on with her way full, fifteen minutes on), her head 67.5° off in every case; "given ten to fifteen minutes after the tack the same trim costs nothing" does not hold for the brig or the frigate. **And no tack is needed:** settled by the truths' trims, then `brace sharp up`, then `trim sails`, the brig goes 4.89, 5.34, 4.87 kn in 15 kn and the frigate 5.08, 5.50, 5.06.

**Cause.** There are two trims by the wind, by package 37p's design (`evolutions/trim.py`, citing Luce 1884, ch. XXIV, "To Trim Yards", p. 418): `brace sharp up` has every yard at its limit, the upper yards then the sharper (Luce's light breeze, the brig's fore yards 60, 62, 64 and 66 degrees); `trim sails` has each level two degrees in from the one below (Luce's stiff breeze: 60, 58, 56, 54). A tack ends at the first (`TackScript`: the after yards to their limits at "mainsail haul", the head yards to `sharp_up_targets`). In the model the square sails draw more with the upper yards sharper, so the period's trim costs the brig and the frigate a quarter to half a knot by the wind at any moment. The note in `trim.py` says as much of the model: its flat sails have not the curvature that is Luce's reason, "so the step does no more in the model than give the helmsman his mark". The moment of the trim, the wind drawing ahead and the sheets do not enter: the yards come out the same whatever the wind's angle when it is given.

**What a seaman would have done.** By Luce's page both trims are the period's: the upper yards braced in for a breeze, and over the lower in light airs and smooth water. I found no source on trimming while she gathers way after stays.

**Proposed: this is a choice between two of the game's own designs, and the lead's or the owner's.**
- **(37a) Nothing changed in what a ship does;** the entry corrected, and the words made to say what was done: `trim sails` given to a ship whose yards stand sharp up says that the upper yards are braced in ("... the upper yards braced in by the level, as for a breeze"), so that a player sees the two trims are two.
- **(37b) A tack ends at the period's trim,** as `trim sails` leaves her. Measured in a copy: the one trim then costs nothing (the brig 4.84 kn untrimmed, 4.87 trimmed), and every square-rigger left alone after a tack is as slow as `trim sails` makes her: the brig 5.21 becomes 4.84 kn, the frigate 5.42 becomes 5.05, her tack 468 s for 447. It moves the tack tables of truths 10, 7-761 and 7-762 and whatever reads a ship after a tack.
- **(37c) `trim sails` on a wind braces each yard to its limit,** as `brace sharp up` does. It undoes package 37p's trim for every ship (truth 12's mark, `tests/test_gale.py`, and 233 `trim sails` in 49 test files): not recommended.

I recommend 37a. Fault 36 is untouched by any of them: in all eighteen runs `tack ship` was taken from the period's trim.

### 42. `ease` and `check` on a sheet pick the lee sheet where the weather one holds the sail

**Reproduced.** The cutter close-hauled on the larboard tack in 15 kn (`set plain sail`, `brace sharp up on the larboard tack`, trimmed, twenty minutes), then `heave to`: 1,201 "Hauled flat aft the mainsail sheet; the foresail sheet to windward; braced the topsail aback; helm a-lee."; 1,327 "Hove to on the larboard tack, topsail to the mast, helm a-lee." Her fore staysail is then aback on its larboard (weather) sheet, belayed and hard in, the starboard sheet let go. Then:

| Order | The trunk's answer |
|---|---|
| `ease the foresail sheet`, `check the foresail sheet`, `ease the fore staysail sheet` | "Order not carried out (...): The starboard fore staysail sheet is already eased right off." Nothing moves. |
| `ease the larboard fore staysail sheet` | "Eased the larboard fore staysail sheet; the fore staysail now 47° off the centreline; aback." |
| `haul aft the foresail sheet` | "Hauled the starboard fore staysail sheet flat aft; the fore staysail now 15° off the centreline." (the sail drawn, as "draw jib" means) |

**Where a sail is held by its weather sheet on today's ships** (read every tick through heaving to, filling, tacking, boxing off, wearing and lying a-try, both tacks): hove to, for as long as she lies so, the fore staysail of the cutter, the smack, both schooners and the hermaphrodite brig, and the lugger's jib; never the brig's, the frigate's, the corvette's or the ships of the line's, whose head sheets stay to leeward. In stays every ship's head sails for 2 to 47 s; wearing, 7 to 23 s; boxing off, the cutter and the smack about 25 s. The boats have no pair of sheets. A square sail's sheet said without a side is asked about ("Which main sheet: the starboard, the larboard ...") and a spanker has one sheet: neither is reached. Over 552 orders given in those states, every `ease` or `check` of a weather-held sail said without a side picks the slack lee sheet.

**Cause.** `orders/verbs.py`, `_pick_sheets` (its one caller `_line_action`): a pair named without a side takes `trim.working_sheet(ship, sail, None)`, the lee sheet always. Beside it stands the ships' engine's branch, the belayed sheet where one only is belayed and `scripts.cast_holds` (true only while a lateen's cast is in hand, so never on today's ships). The engine's first form of it (c36e0002, in this repository's history) had no such limit and was the general rule.

**What a seaman would have meant.** The sheet in use: hove to, a fore-and-after's staysail is held by its weather sheet and worked by it. Luce 1884, ch. XXXIV, "To heave to" ("haul the staysail sheet to windward"); Luce 1866, ch. XXVI, as the primer's chapter 5 quotes it (she is regulated hove to "by easing off, or hauling aft, the spanker and jib sheets"); Lever (1827 printing) names the sheet of a head sail aback "the weather sheet". None of them says in so many words what "ease the staysail sheet" means with the sail a-weather: that the slack lee sheet cannot be eased, and so the order is the weather sheet's, is my judgement on them.

**Proposed (42a).** For `ease` and `check`, of a pair named without a side: the sheet that holds the sail (the one belayed where one only is, and reading as the working sheet); with both or neither belayed, the lee sheet as now. `haul aft` is left as it is (it hauls the lee sheet and draws the sail; taken into the rule it would refuse "already hard in" hove to: tried, and wrong). A hull with a whole lateen is held out, so the lateen's cast and every lateen hull are as on the trunk. Measured in a copy, from the same checkpoints, old beside new: of the 552 orders 138 change, every one an `ease` or `check` of a weather-held sail: 112 that were refused now ease the holding sheet (the cutter's answer word for word what `ease the larboard fore staysail sheet` gives today; she stays aback and hove to), and 26, in stays where the holding sheet is itself let right off, are refused still and name that sheet. In ordinary sailing (all nineteen files; close-hauled on each tack, reaching, running; 840 orders of `ease`, `check`, `haul aft` and `trim`) nothing differs in a reply, a line, a sheet, her head or her way.

**What would move.** One pin: `tests/test_lateen_whole.py`, `test_a_sheet_eased_on_a_ship_her_cast_does_not_hold_is_picked_as_before`, which holds the cutter to the trunk's refusal (the ships' engine's own guard that today's ships had not moved: it must move with this, old beside new, and its reader should be the ships' session's if the lead wishes). Eleven test files that give sheet orders pass on the copy otherwise. No script, standing order or captain of the game gives the order (they trim by `trim the sheets`, another road); a seated model that says `ease` or `check` gets the new choice, as a player does. No scenario's orders name a sheet to ease.

### 31. Three small lines of a kept jib and `lie a-try`, and the runner's queued tack

**All four reproduced** (package 125's reader's own harness is not in this checkout; the case was rebuilt from the world of `tests/test_captains.py`'s kept-jib tests: a player's ship at 48.5 N 7.5 W, the wind north with the default gusts and rising 12 kn in the hour, settled close-hauled, `shorten sail` answered "The jib is left on her").

The razee in 28 kn, seed 11, `lie a-try` and `box her off` given 60 and 65 s after `shorten sail`:

| Tick | Line |
|---|---|
| 906 | 'Lie a-try' will follow 'take in the fore topgallant', which the hands are still at. |
| 1,017 | Jib stretched drum-tight; it will not stand much more: take in the jib. (the dire line) |
| 1,018 | 'Take in the jib' will follow 'lie a-try', which the hands are still at. **(a)** |
| 1,018 | The jib is to be taken in before it goes: she will gripe without it. |
| 1,586 | Jib straining at the bolt-ropes: take in the jib. **(b)** |
| 1,617 | Took in the foresail, the fore topsail, the mainsail, the mizzen topsail, the jib and the spanker. |
| 1,690 | Lying a-try under the main topsail and the staysails, helm a-lee. Belayed boxing off: she is hove to. |
| 1,690 | The jib is in the gear; there is nothing to take in. **(c)** |

The jib stands 600 s past its dire line (673 s to the last line: the entry's "some twelve minutes"), at up to 1.66 of its rating, and is not lost. `box her off` has no part in it: without it the log is the same less the box's two lines. The brig in 35 kn, seed 7, shows (b) and (c) the same with `lie a-try` already begun (186 s past the dire line). The frigate's kept jib in 25 kn never reaches its dire line.

**(d)** `set plain sail`, `brace sharp up on the starboard tack`, then `tack ship`, 12 kn: the merchant brig at 300 s is answered "'Tack ship' will follow 'brace the fore yard', which the hands are still at."; her six hands set the sails one by one, the fore yard is braced at 3,176 s, and the tack has not begun 2,400 s after the order. Under the truths' settle the same (no "helm's a-lee" in 2,400 s; she lies 70° off at 1.3 kn); the bilander's begins 2,378 s after the order, behind "trim the mainsail" (her settee's sheet). The brig waits 321 to 501 s behind braces in hand. Settled with her sail set, every one tacks at once.

**Cause.**
- (a) `LieATryScript` holds every sail it will hand, the jib among them, from the moment it is ordered (`evolutions/scripts.py`, `holds`), and hands them all together at the end of its hand phase. The hands' own take-in (`orders/storm.py`, `see_kept_jibs_through`) asks only whether work is on the jib by name (`_work_on`), finds none, is ordered, and waits behind `lie a-try`.
- (b) The advice is put on by the strain's own warning, **in `freesail/physics/strain.py`** (`_warn`: a kept jib's line ends ": take in the jib."), which reads the mark that she is kept and not whether a take-in is given. Physics is not changed: the mend is where the line is logged (`World.tick`).
- (c) "The jib is in the gear; there is nothing to take in." is the take-in's own precondition (`data/evolutions/take_in_jibheaded.yaml`), said by `Runner._done_already` when the queued take-in's turn comes.
- (d) **It is not the sails that keep the tack back** (truth 19 holds: a tack belays sail being set). It is the braces of its own yards, ordered earlier (`brace sharp up`, `trim sails`) and still waiting for hands behind the sails; work waits behind anything earlier that holds a part of its (`Runner.start`, `_start_waiting`), waiting or begun. **This is 27's second cause and 29's, seen from the tack.**

**Proposed.**
- **(31a) The hands' take-in of a kept jib at its dire line goes before work that has not begun,** and where work already begun is handing it, no second take-in is ordered and the line says "Taking in the jib before it goes: she will gripe without it." Measured in a copy on the razee: the jib is down 74 s after its dire line (600 s before), "Man the jib downhaul." at 1,018 and "Hauled down the jib." at 1,092; `lie a-try` then hands the rest and she lies a-try at 1,684 (1,690). On the brig, `lie a-try` already begun, the jib still stands its 186 s (the script hands everything at the end of its phase): to haul the jib down first inside `lie a-try` would change every `lie a-try` with a jib, and I do not propose it.
- **(31b) The strain's line of a kept jib does not advise an order already given:** where hands are on it, "...: the hands are taking it in."; where the take-in waits, "...: it is to be taken in." Rewritten where it is logged; when it is raised is untouched, and the physics' own note is as it was (truth 7-767 reads that and passes).
- **(31c) The hands' own take-in, finding the jib already in the gear, ends without a line.** With 31a it no longer arises in either case; a guard for the hands' take-in alone (the captain's own `take in the jib` of a sail in the gear is answered as before).
- **(31d) is larger than words, and is 29a.** A rule tried for it alone (a tack, wear or box off supersedes braces of its own yards that are still waiting) turns the merchant brig's endless wait into a tack in 326 s when given a minute into `set plain sail`, but elsewhere into a tack tried at once with no way and the yards square: refused "not way enough to stay", or missed (the brig given at 60 s tacked in 855 s on the trunk and misses stays at 96 s under it). I do not propose that rule. Under 29a the braces are given hands before sail not yet begun, so the yards are braced, she gathers way and the tack follows; I will measure 31d's cases under 29a in the build and say what is left (the bilander's wait behind her settee's sheet is another thing, found and not followed).

**What would move.** 31a to 31c act only with a kept jib (`shorten sail` close-hauled in 25 kn and more) on a ship whose captain does not command (31b's words also under a captain once his take-in is in hand). On the copy the four fast kept-jib tests of `tests/test_captains.py`, truths 7-767 and 19, and the fast tests of `test_held_work`, `test_words_and_waits`, `test_staying`, `test_mends_126`, `test_settee`, `test_bilander` and `test_evolutions` pass; ": take in the jib." is pinned in three places, none with a take-in in hand, so I expect no pin to move (the slow hour of the kept jib is not yet run). Sixteen `.orders` files give `shorten sail`; a log changes only where a kept jib's strain line comes while its take-in is given.

### 34. A boat got under way from her grapnel is told "haul aft the main sheet"

**Reproduced on all five boats, and wider than written.** Each of the five boats has one sail, a standing lug: no jib and no mainsail on a boom. Brought up to her grapnel in Carrick Road (the wind south-west 8 kn) and got under way, each is told "The cable is up and down. Man the jib halliards!", "Let go the downhauls, hoist away the jib, its sheet to windward! Helm a-lee for the stern-board.", "She has paid off; right the helm, draw the jib, haul aft the main sheet." and "Under way on the starboard tack, under the jib; the grapnel catted and fished; full and by.", and at the end **no sail is set**: she is under way under nothing.

**Cause.** `GetUnderWayScript` (`evolutions/scripts.py`) knows a lugger by her dipping lugs; a boat's standing lug is neither that nor a jib, so she takes the fore-and-after's road and its words, and that road sets only a jib and a boom mainsail.

**Built (words):** "haul aft the main sheet" is said only where a mainsail is set on a boom, on every rig (till now a lateen hull's mend alone). The five boats now read "She has paid off; right the helm, draw the jib." One pin moved, old beside new: the launch's line in `tests/test_rig_words.py`.

**Put to the lead, not built:** the jib she has not is still named in four lines, and she is left with no sail. The true mend is in what she does: a boat with a standing lug and no head sail is cast under her lug (hoisted at the aweigh, its sheet eased till she has paid off, then hauled aft) and the lines say so. That changes what the five boats do when got under way from a grapnel (a boat's own errand ashore and back among them), so it is one of "what a ship does" and I wait for the lead's word on it. With it the pinned launch lines of `tests/test_rig_words.py` move again.

### 39. Words of the gun deck, the hail and the first tick

Each reproduced on the trunk; four built, one waits.

- **`fire the quarterdeck`, `fire the forecastle`** (the 74, the 64, the razee, the frigate: at quarters, a mark engaged): refused "Fire what? ... 'the quarterdeck' names no gun of hers." Cause: the deck's words (`orders/gunnery.py`, `_DECK_NAMED`) want "guns" after a quarterdeck or a forecastle, since said bare they are places of the ship (a person is put "on the quarterdeck" by the same reader, and `tests/test_bellerophon.py` pins that they name no gun). **Built:** after the word `fire`, and there alone, the place is its guns: "The starboard quarterdeck guns to fire each as soon as it is ready, seven guns." A ship with no gun there is refused as before. No pin moved. Truth 7-811.
- **A far man-of-war hailed answers "in ballast":** a ship of the line put on the sea by the world's order and given no intent has no captain yet; hailed, "The Mars of Guernsey, from Guernsey, cruising off The lizard, in ballast." Cause: `world/hail.py`, `answer_by_table` reads her captain's role and, finding none, answers as a merchantman; her flags are read by her description in the same case (`flags.vessel_flies`). **Built:** the hail does as the flags do: "His Majesty's ship Mars. And what ship is that?", "No cargo: she is a King's ship." **Declared with it:** such a ship asked to heave to now answers as a King's ship ("A King's ship heaves to for nobody: stand on.") where she answered "Aye aye: heaving to." A ship with a captain answers as she did. Truth 7-812.
- **`trim sails` at a game's first tick** is refused "There is no wind to trim to." in any wind: the deck has no reading of the wind until her first step (`dyn.apparent_wind_speed` is zero). **Built:** the World reads the wind for an order that wants it and gives the order again (`World._first_reading_of_the_wind`, by `physics.hull.apparent_wind`, read and not changed); a flat calm is refused in the same words. Only an order that was refused is changed. Truth 7-813.
- **`run out the lower deck guns`, `run out the main deck guns`:** refused "There is no such part as the lower deck guns in this ship; did you mean the lower yards? ('rig out' was understood.)". Cause: the bare `run out` is a running bowsprit's and a boom's; the gun deck's order is the whole phrase `run out the guns`, and the battery has one intention for every deck (`combat/guns.py`, `run_out_wanted`). **Built (words):** refused as the gun deck would refuse it, naming the order that is taken: "Her guns are run out together at the one word, every deck's: say 'run out the guns'." Truth 7-814.
- **`shut the lower ports` is no order of the game; and a deck's guns run in by themselves.** These can only be mended by a new order: a deck's ports are shut today by the sea alone (`combat/ports.py`, within a foot of the sill), and to shut them or run a deck's guns in by the word wants an intention kept by deck in the battery, its lines, its place in the guns' reading and in a saved game. **I wait for the lead's word.** What it would take: a set of decks ordered shut beside the set the sea has shut (the guns behind them run in and silent, their loading going on, as the sea's rule has it); `shut the lower ports` and `open the lower ports` (and `run in` and `run out` of a deck's guns as the same); a line once for a deck and side; the reading's words. I judge it a day's work with its truths, and it belongs with the gunnery's evolutions (package 77) as much as here.
- Noted and not mine, as the brief says: the 74 and the three-decker carrying away a topgallant yard on a reach in 30 kn.

### 43. The land's refusal names the nearest water's point wrongly

**Reproduced:** `ship: a cutter "Salt Cat" of Britain at 50 09.75 N 5 01.25 W, bound for Plymouth` is refused "... the nearest water she floats in is W of it, 3 cables off ..." where the water lies W by S; at 50 06.25 N 5 06 W "SE" for SE by E. **Cause:** `world/orders.py`, `_on_the_land` took the first word of the point's name. **Built:** the point is said whole. Truth 7-810 (the point typed from the chart, and the chart read on that point at that distance). No pin moved: the two tests that read the line read its other words.

### Found on the way, and not mended

Each with the orders that show it (the wind north and steady, seed 7, unless said). The lead takes them into the carried faults at the merge. The list goes on in 2.8, and stands whole, a line each, in 0.9.

1. **"Hove to" is said at up to 4.5 kn of headway.** The corvette, `set plain sail`, ten minutes, `heave to`, in 15 and 20 kn on the trunk: "Hove to on the starboard tack, fore topsail to the mast" with 2.9 and 3.9 kn of way on her (`heave_to.yaml`, `way_most_kn`). The lead's, carried; the bands are left.
2. **"Hands to the after braces; heave to." is said when it is the head yards that are backed.** Any heave-to with the fore topsail to the mast (the brig, `take in the main topsail`, `take in the main topgallant`, `heave to`).
3. **With the main topsail alone taken in, the main topgallant is laid to the mast and she fails to heave to in 30 kn** (the corvette, the frigate, the brig: settled, `take in the main topsail`, ten minutes, `heave to`; 140 to 176 degrees off at the end). In 15 kn she heaves to.
4. **The lifting line says "the wind 90° on the larboard bow ... trim for close hauled" of a wind abeam.** On the trunk: the merchant brig at rest lying 000, `set plain sail`, `steer 090`, at 614 s.
5. **The land's refusal says "1 cables off" and "0 cables off".** `ship: a cutter "Salt Cat" of Britain at 50 09 N 5 01 W, bound for Plymouth` in the western Channel's region ("1 cables off"); at 50 08 N 5 04.5 W ("0 cables off").
6. **Every nation's man-of-war answers the hail with the King's words, and a voyage's place is said with a small or a great letter by its first word.** `ship: a ship of the line "Redoutable" of France at ..., bound for Brest`, then `hail the Redoutable: what cargo?`: "No cargo: she is a King's ship." (`data/captains/hail.yaml`, one row for every nation). A merchantman "cruising off the Lizard" answers "... cruising off The lizard ...".
7. **Hove to, a fore-and-after's staysail drawn by order is backed again by the watch within a minute, with no line.** The cutter hove to on the larboard tack (15 kn), `haul aft the foresail sheet`: "Hauled the starboard fore staysail sheet flat aft; ... 15° off the centreline."; sixty seconds on the larboard sheet is hard in again and the starboard let go, and the log has nothing of it.
8. **`check` does and says what `ease` does:** `check the foresail sheet` on the cutter is answered "Eased the larboard fore staysail sheet; ...", the same amount.
9. **The cutter's mainsail is "the main sail" in a sheet's reply:** `ease the mainsail sheet` on the cutter under plain sail, "Eased the main sail sheet".
10. **The bilander's tack waits behind her settee's sheet although the runner has a rule to let it pass** (`Runner._settees_only`): the bilander settled as the truths settle her, 12 kn, `tack ship`: "'Tack ship' will follow 'trim the mainsail'", "helm's a-lee" 2,378 s after the order.
11. **The sixty-four can be said to lie a-try with her head five degrees from the wind and her staysails aback:** in 15 kn, settled on the larboard tack, `heave to`, `fill away`, `tack ship`, `box her off`, `wear ship`, `lie a-try` in turn (fifteen minutes each): "Lying a-try under the main topsail and the staysails, helm a-lee."
12. **A boat's coming to her grapnel and her weighing are a ship's in their words:** any of the five boats in Carrick Road, `set the lug`, `come to an anchor`, `get under way`: "Let go the topsail sheets; clew up; haul down the jib.", "All hands up anchor! Pass the messenger, ship the bars; ...", "pawl the capstan. Hook the cat.", "the grapnel catted and fished". (The lines of her sail are mended by this package; these are the anchor's, package 134's ground.)
13. **A schooner at rest with the wind abeam, given a close-hauled course to windward of her head, rounds up under her gaff sails and goes astern:** the topsail schooner lying 090, `set plain sail`, `steer 060`: at 1,500 s her head is 037 and she makes 0.99 kn astern, her fore staysail set only at 1,400 s. (She comes up, so the lead's ruling leaves her sail order as it was; it is the same disease as 29's, the other way.)
14. **A ship kept full and by with her yards braced sharp up by the helm lies seven and a half points from the wind in 12 kn:** the frigate at rest lying 045, `set plain sail`, `steer 060`: kept full and by on the larboard tack, her head 085 at 6.1 kn, where full and by under the period's trim she is known to lie six points off. The helmsman's mark with the upper yards the sharper; the same root as 37.
15. **The box off is begun long after the cause is gone:** the merchant brig at rest lying 045, `set plain sail`, `steer 270`: "Two minutes in irons ... box her off!" at 355 s; the box off begins at 1,039 s, when she has long had way, and is carried through ("Boxed her off; ...") before the wear.
16. **`run out the starboard battery` is refused,** where `run out the battery` is the gun deck's order (the side said is not taken): the 74 at quarters.
17. **A far ship put on the sea with no intent has no captain until one is given** (the cause under 39's hail): `ship: a ship of the line "Mars" of Britain at 49 30.2 N 5 30 W, cruising off the Lizard` puts her there with her goal in words and no captain to sail it; `ship "Mars": intent ...` gives her one.

## 2. The build

Built on the lead's rulings of 2026-12-04 on the ground report (all of 27, 29, 32, 34, 37a, 42a, 31, and of 39 the four built; 30 in its words only; 43), on the owner's word of that day for the eleventh fault, and on the lead's eighteen answers of that day: those of 18:05, 18:25 and 19:32 UTC give the rules their final form (section 0); those of 21:29, 21:41 and 21:59 rule on five of the trunk's tests that the built rules moved and that were found late (2.4; 2.9, items 11 and 16), and change no rule. Truths 7-810 to 7-829 are in `tests/test_handling_133.py`, 48 test functions, 79 cases tests; three numbers carry more than one rule by the lead's agreement (7-820 b the helm's hold, 7-821 b the eleventh and the failed tack's line, 7-825 b `lie a-try`).

### 2.2 The rules as built, fault by fault

**27a, the watch braces her yards for the course.** As the setting of a square sail ends (`scripts.brace_for_the_course`, called from `Runner._complete`), her yards are braced where `trim sails` would put them for the course steered and the wind as it will come on that course, by the hands that set the sail, the braces before the next sail (0.1, item 2); "Sail is made and she is steered E (90°): the watch braces her yards for the course. Braced eight yards for the course steered, the wind to come, ..." (kind `helm.brace_for_course`). The gate, all of it:
- the helm steers a compass course (not kept full and by, where the helm's own bracing up acts; not hove to, lying a-try, at anchor or aground);
- **the course is one she can lie** (not nearer the wind than her close-hauled angle, a degree allowed). Steered in the wind's eye she is not braced "for" it; she is as on the trunk. (The first build had no such guard: a fixture's frigate steered north in a north wind was braced for a wind right ahead and taken aback every six minutes for the hour. Found by a re-measurer on `tests/test_replay.py`; mended.)
- **either her braces have not been worked since her yards stood square as rigged, or she has under a knot of way and her head is far enough from the wind to fill.** "Worked" is a mark on the ship (`yards_worked` in her `extra`), set by the runner when a brace begins (an order's, the helm's, the watch's own) or a scripted manoeuvre that holds a yard begins (a tack, a wear, a box off, heaving to, lying a-try, getting under way, filling away). This is the gate of the ground report ("under a knot of way") widened by its first half, as told to the lead and accepted on 2026-12-04, and narrowed by its last clause: a ship lying in irons with yards a manoeuvre has placed is left to them. (The first build braced the sixty-four's yards for her course seven seconds after a missed tack had squared them to pay her off; she lay in irons four minutes where she had paid off in one. Found by a re-measurer on `tests/test_indefatigable.py`; mended.)
- no tack, wear, box off, brace or getting under way is in hand or waiting; a lower yard stands more than a point from the course's trim; and she has no whole lateen.

One thing the mark does not see: `square the yards` given while they stand square as rigged moves nothing and begins no brace, so it does not count as an order that braced them, and the watch braces them for the course at the next square sail set.

**27, a course she cannot lie, from rest.** A helm order (`steer`, the points orders) for a course nearer the wind than she will lie, given with under a knot of way, is kept full and by on the nearer tack in the words the helm already had for a course shaped too near the wind ("... lies too near the wind to be laid; she is kept full and by on the larboard tack"). Under way a helm order is the helm's, as it was (steered as given). Not on a hull with a whole lateen (`navigation._judge_course`).

**27c, a brace that only waits says so.** A brace or trim order whose braces have not begun for want of hands is answered "To be braced up for the larboard tack, ...; the braces wait for hands: the watch is setting the foresail." ("The yards to be squared; ...", "Eight yards to be braced to the wind, ...; the braces wait for hands: ..."), and "Braced ..." is said when they are braced, as it was (`verbs.braces_only_wait`).

**29a (with 27b and 31d), the turn order:** 0.1, items 1 to 4.

**29b, a course whose manoeuvre is refused at its turn is held.** A tack or a wear the helm ordered for a course, refused when its turn came (not way enough to stay, not way enough to wear), leaves the course held for her: "W (270°) is held for her still: she is brought to it when she has the way." (kind `helm.course_held`), and the helm judges it again as it does a course given with no way on.

**29c, a fore-and-after's plain sail in the order the course wants:** 0.1, item 8; and a `set` of several sails given in that state is itself begun head sails first (`scripts.sail_order_to_pay_off`). A vessel with dipping lugs and a hull with a whole lateen are left out. Coming up to a course (the course nearer the wind than her head) is as it was.

**30.** Nothing a ship does is changed and no band is moved. The finding stands as in section 1: a tack's time is governed by the yards' fixed 45 s swing and by her way, and no source in the repository gives a first-rate's time. The words corrected are listed under 2.4.

**32, heaving to.** (a) 0.1, item 6, the wait. (b) With the fore topsail backed alone and no square sail standing on a mast abaft it, her driver is kept, its sheet eased, as it is where the backed yards are her aftermost (Luce 1884, ch. XXVI, p. 441). (c) 0.1, item 6, the belay; a sail being hoisted at the order is left to finish and, forward of the backed yards, is clewed up as she is brought to, as it always was. (d) With the yards of her foremost mast alone to lay aback, nothing standing abaft them and no driver set, the order is refused, naming what would serve: "She has no after sail set to lie to with the fore topsail to the mast: set the main topsail or the spanker first." A ship of three masts with her main topsail alone to back is hove to under it as she always was.

**34.** A boat whose one sail is a standing lug gets under way from her grapnel under her lug, the lines saying what is done ("Stopper the cable. Stations for making sail! Cast off the gaskets of the lug; the halliard manned.", "The cable is up and down. Man the lug halliard!", "Hoist away the lug, its sheet eased off! Helm a-lee for the stern-board.", "She has paid off; right the helm, haul aft the lug sheet.", "Under way on the starboard tack, under the lug; ..."). The phrase "haul aft the main sheet" is no longer said by any rig that has no boom mainsail set.

**37a.** `trim sails` given to yards standing sharp up (after `brace sharp up`, after a tack) says what it does to the upper yards: "the upper yards braced in from sharp up, level by level, as for a breeze". The entry as carried is corrected in section 1: the six points are two trims of package 37p, not a loss.

**42a.** `ease` and `check` of a sail's sheet, where two sheets are rove and one is let go, act on the sheet that holds the sail (`verbs._holding_sheet`); `haul aft` is left alone, and a hull with a whole lateen picks as the engine has it.

**31.** (a) The kept jib's take in: 0.1, item 5. (b) The strain line of a kept jib no longer advises an order already given (": take in the jib." becomes ": the hands are taking it in." or ": it is to be taken in."). (c) The hands' own take in, the jib found in its gear when its turn comes, ends without the line "The jib is in the gear; there is nothing to take in." (d) is 29a.

**39 (the four built).** `fire the quarterdeck` and `fire the forecastle` are read as those places' guns; `run out` or `run in` a deck's guns alone is refused in words that say how the order is given ("Her guns are run out together at the one word, every deck's: say 'run out the guns'."); a far man-of-war with no captain answers the hail as a man-of-war and not as a merchant; `trim sails` at the first tick, before the wind has been read, takes a first reading and is carried out. `shut the lower ports` and a deck's guns run in alone are not built (carried).

**43.** The land's refusal names the nearest water's point by the compass point's name.

**`lie a-try`** (the lead's rulings of 2026-12-04). It belays at the order the setting, not begun, of sail she does not lie a-try under (every sail but the topsail she lies under, her lying-to staysails and her storm canvas), and says so: "Belayed setting the fore topmast staysail and the jib: she is to lie a-try, and it is not wanted to lie a-try under." And given before the topsail she lies under is set, it waits for that topsail's setting, as `heave to` waits (`LieATryScript.awaits_setting`, `Runner._in_the_way`): only the setting of a topsail not yet set is in its way, not that sail's reefing nor a second setting of it once set. Refused at the order, it belays nothing.

**The helm's two rules:** 0.3 to 0.5; the eleventh's own case, 2.3.

**A failed tack's line** (a reader's finding and the lead's ruling) names the tack she lies on as the line is said, where it named the tack she was put about from: the commodore's brig of the convoy's scenario, come through the wind with sternway and fallen off with the wind 35 degrees on her starboard bow, was told "she fell off on the larboard tack". Not on a hull with a whole lateen (0.9, item 34).

### 2.3 The eleventh fault: what the helm does after a tack of its own ordering misses stays

Added to the package by the owner's word of 2026-12-04, through the lead ("The recovery is approved and added to package 133."), and tied the same day, by the lead's ruling on the gale trials' seeds, to the hold it answers (0.4). It was found because the package's own mends moved a missed tack to where a test that is right could see it (the sixty-four's scenario under the game's captain, which asserts that she makes more than three knots at the hour).

**The rule's own case, the trunk beside the build.** The sixty-four in ten knots, the wind north, lying west with three knots on her: `set plain sail`, and at five minutes `steer 080`, across the wind's eye.

| | the trunk | the build |
|---|---|---|
| 205 s | | "Sail is made and she is steered W (270°): the watch braces her yards for the course. ..." |
| 300 s, the order | "... she is put about for it. All hands about ship.", her sail still going up | "..., and her sail is still making; she is kept full and by on the starboard tack until it is set and she has the way, then put about for it, or worn if she has not the way to stay." |
| the tack | "Ready about" 301 s | her last sail set 307 s; "She has way on her now: ... she is put about for it." 321 s |
| missed stays | 368 s | 449 s |
| fell off | 419 s: "Squared the yards; she fell off on the starboard tack, to try again or to wear." Her old head steered by compass, her yards square, her course let go. | 501 s: the same line; then "She is kept full and by on the starboard tack; E by N (80°) is held for her still, and she is worn round for it when she has the way.", and the helm's own "brace up for the helm" |
| aback | 428 s | 510 s, once |
| after | lifting at 747 and 1,325 s; "Steady on W (269°)" 860 s | the wear given 853 s; "Wore ship; braced for the course ordered on the larboard tack, heading E by N (80°)." 1,298 s |
| 1,500 s | head 249, 1.42 kn, on her old tack, her course gone | head 080, 4.07 kn, on her course |

In ten knots the sixty-four does not stay from three knots on either tree; that is the helm's two knots, the lead's to carry (0.9, item 19). What the rule mends is what follows the miss.

**A ship never held for her sail is left to the trunk** (the tie). The sixty-four settled by the wind with every sail set, 2.77 kn, `steer 070`: put about at the order on both trees, missed stays 103 s on, fallen off 155 s on; on both, nothing held and nothing said of a wear, aback at 164 and 668 s, 1.16 kn on her old tack twenty-five minutes on. With the hold's mark on her (set by hand in truth 7-821 b, as a hold's release sets it; by her own day in her scenario, below) the same miss is answered: the wear given 508 s on, "Wore ship" 979 s on, on ENE with three knots and a half at twenty minutes.

**The mend** (`navigation.course_tack_missed`, called by the runner as the tack ends; `keep_course_pending`; the mark `HELD_FOR_SAIL_LAST` on the ship, and `COURSE_NO_HEADWAY` in the tack's own orders). After Luce 1884, ch. XXIV, on a ship that misses stays: box her off, fill on the old tack, gather way, wear.

**The sixty-four's hour in her scenario** (`tests/test_indefatigable.py`, the test untouched, its `> 3.0` line as it was): on the trunk she is put about at 301 s with her sail still going up, misses stays at 387 s, and stands south on the starboard tack, away from her course, for the hour; 3.47 kn at the hour, in stays. On the build: her watch braces her yards at 205 s; her captain's course, W by N and too near the wind to be laid, is held at 300 s while her sail is making and given at 307 s ("she is put about and kept full and by on the larboard tack"); she tacks (647 s). At 2,100 s her captain gives chase with every sail set: "SSW (202°) lies across the wind's eye from her head; she is put about for it", a tack the helm gives outright; she misses stays (2,201 s) and falls off (2,253 s). No held course of another kind has been given her since the hold, so the miss is answered: "She is kept full and by on the larboard tack; SSW (202°) is held for her still, and she is worn round for it when she has the way."; aback once (2,262 s); the wear given at 2,576 s; "Wore ship; braced for the course ordered on the starboard tack, heading SSW (202°)." at 3,029 s; and at the hour 4.49 kn on SSW, her chase's course. Built with the eleventh for the hold's own tack alone she made 1.28 kn there (0.4).

**Why the three stand together** (27a across the wind, rule 2, the eleventh). Truth 7-779's seventy-four, cruising, her fore topmast carried away at ten minutes (2.4):

| | the trunk | 27a alone (both helm rules out) | the build |
|---|---|---|---|
| put about for her captain's course | 301 s, no way on her; twice aback; steady on S at 745 s, her course astern | 368 s; aback at 511, 850, 1,580 and 1,880 s; steady on S by W at 1,779 s | held; 322 s; hangs, boxed off, steady on her course at 791 s |
| the wreck cleared | 3,601 s | 6,112 s | 3,766 s |
| her third hour | 4.09 kn mean, least 2.28, once aback | going astern: -1.13 kn mean; three times aback; her topmast not yet shifted | 3.90 kn mean, least 2.03, never aback |
| her fore topsail set again | 11,124 s | not in the three hours | 11,664 s |

Braced for her course by her watch, she has the helm's two knots sooner and is put about sooner with her sail still going up; without the hold that is worse than the trunk, and with it she is on her course at 791 s where the trunk's was not at all. The price is the nine minutes of the named exception (0.8).

### 2.4 What moved: every old test that differs from the trunk's text, by its cause

Old beside new. Every row was measured by the builder on the built code (some first by a re-measuring subagent on the first build, told to re-pin or to report a suspected fault and to widen nothing) and then **read on the final tree by a reader other than the builder** (five readers, A to E, each a subagent told to run the old test on the trunk and the new on the build, to measure every stated figure again, and to say PASSED or NOT PASSED and whether anything was weakened). Where a reader did not pass a row at first, what was mended is said, and the reader read it again. **No band is widened:** each keeps its width about the new measure or is narrower. **One-sided bounds moved the easy way: one, truth 7-153's distance, moved twice, each time by the lead's word.** (The reckoning's boards, for which the lead gave a word too, needed none in the end: below.) The package's own truths (`tests/test_handling_133.py`, 48 test functions, 79 cases tests) were read whole by reader A: 18 of the truths were new or re-aimed for the rules' final form; 17 passed at first, the eighteenth (the helm's next tack after a hold) had dropped six assertions of the earlier test and was passed at the third reading with all of them back.

**Re-measured: the same orders, the same situation; a figure, a line or a second moved**

| Test | Old | New | Cause | Read by |
|---|---|---|---|---|
| `tests/test_hands.py`, `_set_once` (the fore topsail set from furled and from the gear) | 333 and 247 s, counted to the runner idle | 333 and 247 s, counted to the sail set; then the runner idle at once, or 56 s after the first square sail's set and that one only (pinned) | 27a: the watch braces her yards after the set, 56 s that is no part of the setting | E |
| `tests/test_held_work.py`, the post's leaving | the exact list | one line more: (304, "Only four hands to the fore yard; there are no more on deck.") | 27a, on the tick the foresail is set | E |
| `tests/test_ports.py`, the pilot's warning by name | "five cables ahead", warned 720 s, struck 1,201 s at three knots (481 s to act) | "seven cables ahead", warned 420 s, struck 841 s at five and a half (421 s; the bound, 300 s, unmoved) | 27a: she stands on faster | E |
| `tests/test_ports.py`, by the lead in thick weather | "three cables ahead", 960 s | "four cables ahead", 600 s | the same | E |
| Truth 7-153, the scenario as shipped | judged 3,240 s; No. 8 up 3,371 s | 3,180 s; 3,311 s | 27a: the commodore, braced for her course, is kept full and by where the trunk wore her | D |
| The passage in thick weather (`GATE_5B_THICK_*`) | landfall 53,880; tacked 54,115 heading S by E (170°); 475 lines; digest 9bb89611336bcc3c | 52,800; 53,029 heading S (176°); 474 lines; digest 631bf1138e0f502e; its bands unmoved (the error 7.93 miles for 8.07 in 4 to 9; the ellipse 5.83 for 5.74 in 2 to 6) | 27a in her first hour (braced at 385 s where the trunk's yards stood square until 8,309 s) | D |
| `tests/test_captain_trials.py`, the station gale | digest 71a65daa6511cb52 | e33d489c0666e887; 1,749 lines on both, the same tick and kind on every line; ten lines' words differ, all `sail.trimmed` (seven gain 37a's clause, three say their braces wait their turn) | 37a and 27c, words alone | E |
| the trade in thick weather | digest 87ddf99e007efcde | 254ad5d9aa78d1ce; 429 lines on both, one line's words (451 s: "Two yards to be braced ...; the braces wait for hands ...") | 27c, words alone | E |
| the station stranger (named exception d) | chasing 9,360, keeping station 18,060; 796 lines; digest 0e39292a7c3de4ff | 9,720 and 19,140; 818 lines; 44c4e7636c10355d | 27a at 218 s, then the hold (0.8, d) | E (the comment's "eighteen minutes longer" was wrong, twelve; mended and read again) |
| the trade stranger (named exception e) | evading 14,580, on passage 34,200, beating 36,720, on passage 66,000; 1,617 lines; digest 7aafdf0eda574cd7; `cap.state == "on passage"` | evading 14,640, on passage 57,840, beating 59,940; 1,336 lines; b7f431f01cc7c4dc; `"beating"`; every other assertion untouched | 29c (0.8, e) | E |

**Words alone in a docstring or a comment (carried fault 30; no pin):** truth 10 and truth 19 (`tests/test_known_truths.py`), truth 7-664 (`tests/test_diana.py`), the brig's tack (`tests/test_staying.py`), the catalogue comment of `data/evolutions/tack.yaml` and a line of `docs/primer/05-going-about.md`: "five to ten minutes" is truth 10's own band for a frigate, JUDGEMENT, and no time of Luce's. Read by C and D: no assertion moved.

**Re-aimed, listed apart: the old orders no longer make the situation the test is about, and the smallest change of orders or seconds makes it again**

| Test | Its purpose, in a line | Old orders | New | Why the old no longer serve | Read by |
|---|---|---|---|---|---|
| `tests/test_lateen_whole.py`, the brig's box test (the lead's ruling) | a box given while a heave-to is failing waits, begins the second it fails, and boxes her off | the heave-to given with her sail still making; the wind four points onto her bow | her sail all set first (+300 s), six points; the heave-to fails at +600 s, the box begins that second (asserted), boxed off +708 s (the trunk's 709) | 32: the heave-to now waits for her sail and she lies to (931 s) | C (and by a changed copy of the reader's own: with the box behind a failed coming-to dropped, it fails) |
| `tests/test_lateen_whole.py`, a box behind a `lie a-try` that fails its own check (the lead's word; the fixture alone) | the box behind a failed coming-to is still carried out | the merchant brig ten minutes into `set plain sail`, her main topsail ordered and waiting; failed 114 s on | `set the foresail` alone and five minutes; failed 57 s on, boxed 170 s on; both assertions as they were | the old fixture was the fault now mended (0.1, item 7): a `lie a-try` whose topsail has been ordered waits for it | C (the same changed copy fails it) |
| `tests/test_lateen_whole.py`, the guard of the sheet picked (renamed) | `ease` of a sheet said without a side, outside a cast | the lee sheet's state, at the order | the holding sheet eased, 3 s on, the staysail's sheets' states asserted; the tartane probe's answer as it was | 42a; and 27a's braces, which the heave-to waits two seconds for | C |
| `tests/test_lying_to.py`, a brig under her topsails that falls off; `tests/test_reckoning.py`, the doubt grows hove to | a heave-to that fails by falling off is said so; the doubt of her place grows while she lies | `set topsails`, then `heave to` | `square the yards` at 354 s first (aback 399, hove to 1,140, forced round 1,316, fallen off 1,602; the old 369, 1,132, 1,302, 1,587; in the reckoning's world aback 399 and hove to 1,106 for 376 and 1,103) | braced for her course she has three knots and will not heave to under her topsails alone (0.9, item 18) | C (a comment's 353 s was 359 in the reckoning's world; mended and read again) |
| `tests/test_rig_words.py`, a boat at her grapnel | she is got under way | two exact lines of a jib and a main sheet | the lug's two lines, no line of a jib or a main sheet, "under the lug", and the lug set at the end | 34, the fault's own mend | C |
| `tests/test_neufchatel.py`, her hour under the rules captain (the lead's ruling) | she sails her scenario under the game's captain | speed at the hour 6.22 ± 0.5 | 5.43 ± 0.5; put about once and stays ("Tacked" in 697 to 757, measured 727; no missed stays, no line of aback); and made good to windward over the trunk's 0.6 kn, computed by the test (1.49; the trunk's 0.26) | she is tacked and braced sharp up where the trunk wore her and lay freer | E (two figures of the docstring, 84 and 70 degrees, were 85 and 71; mended and read again) |
| `tests/test_director.py`, the director's acts reach no station | the director's words stay out of the captain's samples | an hour (6 samplings) | two hours, to eight bells (12) | the captain's one sample in the hour was for her sails lifting, which 27a ends; listed slow (13 s for 8) | E |
| Truth 7-761, the fleet under plain sail (165 cases in 55 cells; **the table `FLEET_PLAIN` is the trunk's text whole**) | every ship goes about under plain sail in her band | the tack given a fixed thousand seconds after `set plain sail` and `brace sharp up` | for the two schooners in 12 and 15 kn alone (twelve cases, `FLEET_PLAIN_SAIL_MADE_FIRST`), given when nothing of hers is in hand (`_idle_125`, bounded 1,800 s, asserted reached): 167 to 171 s and 142 s, inside the trunk's bands (130 to 210; 110 to 180), as before the package (168 to 171; 142). Every other case has the trunk's settle and passes at the trunk's pins | 29c: her fore topsail is set at 1,039 s for 585 in 15 kn and 966 for 552 in 12; at a thousand seconds the settle's braces and trims are in hand and the tack waits for them (259 to 293 s and 225 to 236 s). The first build's re-aim ran the whole table on and measured four rows again; a reader showed that with the trunk's settle only these twelve cases fall outside the trunk's pins, and the table was put back | D (the pins passed at the first reading and the words did not; the reader's measure made the re-aim this narrow; passed at the second) |
| Truth 7-153, the privateer evades the escort (a one-sided bound, moved twice, each time by the lead's word) | once she evades she stands away and never closes | `d_at_3h >= 15.0` (17.85 on the trunk) | `>= 5.9` (7.05; sixteen in the hundred under its measure, as the trunk's bound was), and her distance at each ten minutes after the hour not less than the last (1.80, 2.08, 2.64, 3.45, 4.02, 4.47, 4.97, 5.49, 5.89, 6.17, 6.46, 6.75, 7.05; the trunk 1.99, 2.69, 3.77, 3.82, 4.86 ... 17.85). **Three deep:** the trunk 17.85 (bound 15.0); stage one 9.47 (bound 8.0, the lead's first word): 27a, the commodore kept full and by where the trunk wore her, the tracks of two captains; the final rules 7.05 (bound 5.9, the lead's second word): the eleventh tied, the commodore's missed tack at 4,710 s left as the trunk leaves one (0.8, i). The 9.47 was measured on stage one, before the rules' final form, and the test was not run again until a reader ran it (2.9, item 16) | the tracks of two captains; the captains' ground, booked by the lead | D, with the lead's check, by the test's own two assertions applied to altered series: it fails if she closes by a hundredth of a mile in any ten minutes, and if she stops opening before the last forty minutes (a series exactly flat from 2 h 20 min passes, the comparison being `>=`: the reader's note) |
| Truth 7-777 none and f | an order waiting for hands has them before the wreck | the fixture at 600 s | at 420 s, where her captain's own trim's braces wait for hands | held by the helm, she steadies at 362 s and nothing waits at 600 s | B |
| Truth 7-777 e | spar work in heavy weather waits unless she lies to | the clearing in hand 120 s after its order | 200 s (in hand at 188 s, when her main topgallant's setting fails with its mast); and no tack or wear under it, asserted | the helm holds her course while her sail is making, so the order finds the hands at that sail | B (an added `keep her full and by` in its last block was not needed: removed, the block is the trunk's text, read again) |
| Truth 7-777 g | the wreck cleared that took her head sails, a head sail is set | the 74's topmast gone at 600 s | at 900 s, under command (asserted) | at 600 s she is in stays, not under command | B |
| Truth 7-779, the seventy-four (named exception f; the lead's ruling) | her spar shifted, she makes no less way and is no more often aback | three hours | 189 minutes for 180, for her alone; every comparison untouched | her fore topsail is set at 11,664 s for 11,124 (0.8, f) | B (checked that nothing else moved; three figures of the docstring were a second out, mended, read again) |
| `tests/test_staying.py`, the schooner's tack truth; the cutter quicker than the schooner; the fore-and-after's heave to, the schooner's case | she is through the wind within a minute and tacked within three; the cutter is the quicker; she heaves to with her staysail sheet to windward | the fixture's settle 600 ticks (the order at 1,000 s) | 1,000 ticks for the schooner (the order at 1,400 s); every assertion untouched; the cutter's own fixture as it was | 29c with C: her head sails are set before her fore topsail, which is set at 1,037 s for 585; at 1,000 s the order waited for work in hand (through the wind 121 s after the order, 37 s after "Ready about"; the heave to begun 258 s after it). With her sail made: 40 s through, 144 s tacked, hove to at 140 s, on both trees | E (not passed at first: the docstrings' causes were incomplete and the cutter's comparison still used the short settle; mended, passed at the third reading) |
| `tests/test_knowledge.py`, truth 7-378, a passage with a captain below | a captain below is reported to or called, comes on deck, drafts a book; the game replays by both roads | the fake captain's first stand-by until "a glass" | until "speed over 3 knots": the deck's own doing later in the run (she is going astern at two knots when he stands by, 181 s; "Mr Pearce sends down to the captain: speed over 3 knots." at 347 s, as her sail draws); on deck at the next glass (2,147 s); every assertion untouched | 32: the fixture's `heave to`, refused on the trunk, is taken; she lies hove to (653 s), and the trunk's calls were all for her standing on with her yards square (lifting 426 and 687 s, aback 475 s). The brig X is not in sight on either tree | E, with the lead's check: on a copy in which the officer never sends down, the test fails on the report-or-call assertion; with a speed she never reaches it fails at its first (a first re-aim, until "speed under 20 knots", holds at once: not passed, the call could not fail to come) |

**A fixture's gap mended, the bound as it was** (`tests/test_reckoning.py::test_each_board_is_laid_down_by_itself`, `error < 0.6 * mean`). On the build the test read 2.99 miles against 4.97 at its seed (0.6015) where the trunk read 2.51 against 4.85 (0.52), and the lead's word was given for 0.65 on three conditions (21:29 UTC), the third that its reader show by a changed copy that the test still fails when the boards are not laid down each by itself. Reader D showed it (two copies: one fails on the working at the turn, the other, which keeps the track's count, fails on the bound with a ratio of 1.00), and found what made the bound move at all: the test set the account right by `nav.reckoning.set_position` without bringing it up first, so that on that same tick it already read out by her run since the last working (1.38 miles on the trunk, 1.66 on the build, where the watch has braced her yards at 787 s and she makes 4.98 kn on her first board for 4.71); from her first turn to the end the error grew the same on both, 1.08 miles. The game's own orders that set the account bring it up first. With the one line `nav.bring_up()` before it the account is right at the start (0.00 miles) and the test reads 1.30 against 3.78 (0.35) on the build and 1.11 against 3.69 (0.30) on the trunk: the fixture is mended so, and **the bound stands at the trunk's 0.6, unmoved**. Ten seeds with the fixture as it was (7, 1 to 6, 8 to 10), the ratio: the trunk 0.41 to 0.55, the build 0.49 to 0.64. Read by D, who found it.

**Back at the trunk's text** (moved on the first build by a rule since narrowed or by a fault of the builder's since mended; each passes as the trunk wrote it): `tests/test_bilander.py` (her helm close-hauled before she heaves to; a wear then a take in), `tests/test_rig_words.py`'s cutter lying to her sheets, `tests/test_captains.py` (`KEPT_JIB_HOURS`, `KEPT_JIB_DIRE`), truths 7-621, 7-764, 7-769, 7-778 and 7-779 b, the whole of truth 7-761's table (`FLEET_PLAIN`), truths 7-777 c and d, `tests/test_gale.py`, `tests/test_practice_orders.py`, `tests/test_strain.py`, and the two tréou tests of `tests/test_yard_level.py` (the trunk's side taken at the merge: the ships' engine marks that probe a whole lateen). `tests/test_replay.py`'s stations' acts and `tests/test_indefatigable.py`'s sixty-four were never edited and pass as written. None of the tests that still differ passes with the trunk's text on the built code (tried, each).

**The slow marks** (`tests/conftest.py`, `SLOW_TESTS`): eleven of the package's truths and the director's test, each with its measure beside it.

### 2.5 The measures: the trunk beside the hash

**The tool.** `tools/handling_proof.py` (`run SUITE --root TREE --out DIR`, `diff A B`, `counts A B`) sails a suite on a tree and writes each run's whole log; it reads the game through the game's own doors and changes nothing. Seven suites, 594 runs a tree: `orders` (420: nine kinds of order on fifteen ships in three winds, and `lie a-try` on five), `gusts` (48), `braced` (5), `boats` (5), `words` (32), `scenarios` (54: every file under `data/scenarios/`, each left to itself an hour) and `passages` (30: package 126's cruise, an hour, and its gale, three hours, for every ship under the game's own captain). The trunk is 6bb74e9, merged; its 594 runs read run for run as the trunk's before the merge (70e95aa), so section 1's measures stand. The tables are in `docs/design/tables-133/`, made from the hash's code (no line of `freesail/` differs between 2eeeb32, where they were run, and the hash).

**The counts of the gate** (stays missed, lines of a ship taken aback, minutes pressed aback, guns fired, sails and spars lost):

| | runs | differ in some line | worse | better |
|---|---|---|---|---|
| the shipped scenarios, an hour each | 54 | 31 | **0** | 1 (exercising the great guns: a stay missed on the trunk, none on the build) |
| the passages under the game's captain | 30 | 16 | **1** (the corvette's cruise: once aback, 26 s; named exception b) | 8 |

What each passage did, the trunk beside the build, is `passages-what-she-did.txt`; the exceptions are 0.8. Of the 31 scenarios that differ, 13 differ only by 27c's words (a brace that waits says so), 9 by 27a (the watch's bracing and what follows it), 6 by 37a's clause with or without 27c, 1 by 27a and 27c, and 2 by 27a, the hold and 37a (`scenarios-summary.txt`; every differing line is in `scenarios-every-differing-line.txt`).

**A player's orders** (`orders-summary.txt`, by kind of run, 45 runs a kind):

| kind | differ in the measures | what moved |
|---|---|---|
| from rest, head to wind, `steer 060` | 45 | runs with a ship taken aback 7 for the trunk's 25, with her sails lifting 0 for 39; steady on her course in 42 runs for 13; astern at the end 5 for 12; median way at the end +4.68 kn for +1.55 |
| from rest, `steer 090` from 045 | 35 | aback 4 for 13; lifting 24 for 43; steady 45 for 39; astern at the end 0 for 7; +4.59 kn for +2.42 |
| from rest, `steer 180` from 293 | 4 | lifting 7 for 9; astern at the end 0 for 2 |
| `heave to` given early | 16 | a heave-to failed 0 for 1; hove to in 39 runs for 38; astern at the end 3 for 6 |
| hove to, the sheets | 14 | astern at the end 3 for 6 |
| courses under way | 5 | aback 21 for 23; astern at the end 1 for 3 |
| a tack, then `trim sails` | 10 | aback 31 runs for 33 (49 lines for 48); lifting lines 57 for 53; stays missed 7 and 7 |
| wearing | 10 | astern at the end 0 for 5 |
| the sheets under way | 4 | none of the measures |
| `lie a-try` | 1 of 15 | none of the measures |

**Three runs of a player's orders are worse by a count, all the merchant brig's** (a watch of six), declared here: from rest head to wind in 8 kn, `steer 060`: once aback where she never was, and ends with +0.6 kn of headway where the trunk's ended going astern at 1.31; a tack then `trim sails` in 15 kn: four lines of aback for two, ending at +0.91 kn for +0.05; the same in 8 kn: two for one, ending going astern at 0.87 kn where the trunk's had +0.18. No sail or spar is lost in any run of the suite on either tree.

`gusts` (48 runs) and `braced` (5: yards an order has braced, way on her, `steer 225`) are line for line the trunk's. `boats` (5) differ by fault 34's lines, and `words` (32) by the words of 39, 42 and 43 (`boats-diff.txt`, `words-diff.txt`).

**The five trials of the captains** (`tests/test_captain_trials.py`, twenty hours each), the trunk beside the build:

| trial | the trunk | the build |
|---|---|---|
| the station gale | 1,749 lines; missed stays 4, aback 48, tacked 3, wore 5; never aground | the same tick and kind on every line; ten lines' words (37a, 27c) |
| the lee shore | digest f1aeef300c25038e | the trunk's day, line for line |
| the station stranger | chasing 9,360 to 18,060 | 9,720 to 19,140 (0.8, d) |
| the trade stranger | evading 14,580 to 34,200; on passage eleven miles off at the end | evading 14,640 to 57,840; beating, forty-nine miles from the town (0.8, e) |
| the trade in thick weather | 429 lines | the same but one line's words (27c) |

Both gale trials at 27 seeds, the trunk, the hold untied and the hold tied: 0.7.

**The proof that the built code is the measured copy** (the lead's order of 19:32 UTC, 2026-12-04, after the eleventh's tie was found built narrower than measured; "the copy" is the changed copy of the game on which the tie and W had been measured, the hold's mark on the ship). All four clean on 2eeeb32, whose `freesail/` is the hash's:

1. The five trials, line for line against the copy's: 0 lines differ in each.
2. Twelve seed-days of the gale trials (the station gale at seeds 5, 10, 11, 19, 23; the lee shore at 1, 9, 10, 11, 18, 21, 24), the ones the untied rules had moved: each is the trunk's day.
3. The five hours of a ship under the rules captain (`tests/test_bellerophon.py`, `tests/test_indefatigable.py`, `tests/test_neufchatel.py`, `tests/test_bilander.py`, `-k no_fit_named`): 5 passed, the sixty-four's line of three knots among them (4.49 kn).
4. The 30 passages: every summary the copy's, 1 worse and 8 better against the trunk; one passage (the bilander's gale) differs from the copy's in one line's words, the wait of her `lie a-try` said at its taking (2.9, item 9).

**The tiers.** Both tiers are run whole on the reported hash, alone on the machine, on Python 3.11 (`python3 -m pytest -n 4 -q -p no:cacheprovider`, and the same with `--slow -m "not pace"`, in shards by `FREESAIL_SHARD`), after this report is committed: their counts and times cannot be written into the tree they are run on, and are in the builder's message that reports the hash. Lint is clean on the hash (`ruff check .`, `ruff format --check .`).

Before them, on the hash's code: a first pass over the files the package touches and the slow tier's files (1,078 and 862 tests) found four of the trunk's tests moved by the built rules, and reader D a fifth (2.9, items 11 and 16); each has since been ruled by the lead, re-aimed or re-measured, and read (2.4). The slow tier's first shard of eight was then run on the same code and was clean. The tiers on the hash are the first whole run of both on the rules' final form.

The cloud's check run on the branch is red by a cause from outside that the lead has named (nudge 155: `opentelemetry-api` 1.46.0, published on 2026-12-04, breaks a fresh install's page-serving tests; the builder's machine has 1.45.0 and is sound). It is not run again and not mended here.

### 2.6 The changed copies: each truth fails with its mend taken out

For each mend, a copy of the game with that mend alone taken out (one edit, named below), and the package's truths run against the copy (`tests/test_handling_133.py`, the selection of that truth). KILLED: a truth fails. The table was run whole on the hash's code.

| Copy | The mend taken out | Result | The truth that fails (the first) |
|---|---|---|---|
| 7-810 | the land's point said by the heading's first word again | KILLED | `test_truth_7_810_a_place_on_the_land_is_refused_with_the_waters_point_whole` |
| 7-811 | a bare quarterdeck or forecastle not read as its guns | KILLED | `test_truth_7_811_fire_the_quarterdeck_is_its_guns` |
| 7-812 | a far vessel with no captain given no role of her own | KILLED | `test_truth_7_812_a_far_man_of_war_hailed_does_not_answer_in_ballast` |
| 7-813 | no first reading of the wind taken | KILLED | `test_truth_7_813_trim_sails_is_taken_at_a_games_first_tick` |
| 7-814 | a deck's guns run out not refused in the gun deck's words | KILLED | `test_truth_7_814_a_decks_guns_run_out_are_refused_in_the_gun_decks_words` |
| 7-815 | the kept jib's take in not given ahead of work not begun | KILLED | `test_truth_7_815_a_kept_jibs_take_in_does_not_wait_behind_lie_a_try` |
| 7-816 | the kept jib's strain line left advising the order | KILLED | `test_truth_7_816_a_kept_jibs_strain_line_does_not_advise_an_order_given` |
| 7-817 | the hands' own take in, the jib in its gear, told as a refusal again | KILLED | `test_truth_7_817_a_jib_in_the_gear_is_not_said_to_have_nothing_to_take_in` |
| 7-818 a | the watch does not brace for the course | KILLED | `test_truth_7_818_from_rest_her_yards_are_braced_for_the_course_as_sail_is_made` |
| 7-818 b | from rest a helm order too near the wind steered as given | KILLED | `test_truth_7_818_from_rest_a_course_she_cannot_lie_is_kept_full_and_by` |
| 7-818 c | the watch braces yards an order has braced, under way | KILLED | `test_truth_7_818_a_ship_under_way_with_her_yards_braced_by_order_is_left_to_her_captain` |
| 7-819 | a brace that only waits said as done | KILLED | `test_truth_7_819_a_trim_that_waits_for_hands_says_so_and_braced_is_said_when_braced` |
| 7-820 b (wreck) | a course held for sail given while a wreck is being cleared | KILLED | `test_truth_7_820_b_a_course_held_for_her_sail_is_not_given_while_a_wreck_is_cleared` |
| 7-820 b (2) | a vessel of one mast held for her square topsail | KILLED | `test_truth_7_820_b_a_vessel_of_one_mast_is_not_held_for_her_square_topsail` |
| 7-821 b (3) | the helm's order at the fall off given to a ship brought to meanwhile | KILLED | `test_truth_7_821_b_a_ship_brought_to_while_the_helms_tack_fails_is_left_to_that_order` |
| 7-821 | a wear refused at its turn does not leave the course held | KILLED | `test_truth_7_821_a_wear_refused_at_its_turn_leaves_the_course_held_and_she_is_brought_to_it` |
| 7-821 b | nothing done after the helm's tack misses stays | KILLED | `test_truth_7_821_b_a_held_courses_tack_that_misses_leaves_her_by_the_wind_and_worn_for_it` and 1 more |
| 7-822 | no order of sail to pay off | KILLED | `test_truth_7_822_a_course_to_leeward_given_first_keeps_the_mainsail_off_her_till_she_pays_off` and 1 more |
| 7-824 | the driver brailed up with the fore topsail backed alone | KILLED | `test_truth_7_824_with_the_fore_topsail_to_the_mast_and_nothing_abaft_the_spanker_is_kept` |
| 7-825 | heave to stops no sail | KILLED | `test_truth_7_825_heaving_to_stops_the_sail_not_yet_begun_that_she_does_not_lie_to_under` |
| 7-825 b (1) | lie a-try stops no sail | KILLED | `test_truth_7_825_b_lie_a_try_given_before_its_topsail_is_set_waits_for_it_and_she_lies_a_try` and 1 more |
| 7-825 b (2) | sail belayed for a lie a-try that is then refused | KILLED | `test_truth_7_825_b_a_lie_a_try_refused_belays_nothing` |
| 7-826 | the fore topsail alone to back and nothing abaft not refused | KILLED | `test_truth_7_826_one_topsail_forward_and_no_after_sail_is_refused_naming_what_serves` |
| 7-827 | trim sails silent on the upper yards braced in | KILLED | `test_truth_7_827_trim_sails_from_sharp_up_says_the_upper_yards_are_braced_in` |
| 7-828 | ease and check pick the lee sheet again | KILLED | `test_truth_7_828_a_sheet_eased_hove_to_is_the_weather_sheet_that_holds_the_sail` |
| 7-829 | a boat's lug not known for her one sail | KILLED | `test_truth_7_829_a_boat_at_her_grapnel_gets_under_way_under_her_lug_and_ends_under_sail` |
| 7-820 | no manoeuvre and no bracing moved before sail not begun | KILLED | `test_truth_7_820_a_tack_given_while_sail_is_made_is_answered_in_ten_minutes` and 1 more |
| 7-820 (its bracing) | a manoeuvre moved before sail not begun, the brace it waits on not | KILLED | `test_truth_7_820_a_tack_given_while_sail_is_made_is_answered_in_ten_minutes` and 1 more |
| 7-820 (every brace) | every brace before sail not begun, as the first build had it | KILLED | `test_truth_7_820_a_trim_given_while_sail_is_making_keeps_its_turn_behind_the_sail_not_begun` |
| 7-818 (W) | the watch's bracing for the course keeps its turn behind sail not begun | KILLED | `test_truth_7_818_from_rest_her_yards_are_braced_for_the_course_as_sail_is_made` and 1 more |
| 7-821 b (word) | the failed tack's line names the tack she was put about from | KILLED | `test_truth_7_821_b_a_failed_tacks_line_names_the_tack_she_lies_on` |
| 7-820 b | the helm puts her about with her sail still making | KILLED | `test_truth_7_820_b_a_course_held_for_her_sail_is_not_given_while_a_wreck_is_cleared` and 3 more |
| 7-820 b (the tie) | a course held for her sail where no watch has braced her | KILLED | `test_truth_7_820_b_a_ship_whose_yards_an_order_braced_is_not_held_and_has_the_helm_as_it_was` and 1 more |
| 7-820 b (a) | a ship with no headway held for her sail | KILLED | `test_truth_7_820_b_a_ship_with_no_headway_is_not_held_for_her_sail` |
| 7-820 b (the take-in) | a held course given while a sail is being taken in | KILLED | `test_truth_7_820_b_a_held_course_is_not_given_while_a_sail_is_being_taken_in` |
| 7-820 b (the wreck's line) | the wait for a wreck's clearing not said | KILLED | `test_truth_7_820_b_a_course_held_for_her_sail_is_not_given_while_a_wreck_is_cleared` |
| 7-821 b (the tie) | a missed tack of the helm's answered on a ship never held for her sail | KILLED | `test_truth_7_821_b_a_tack_the_helm_gives_outright_that_misses_stays_is_left_as_it_was` |
| 7-821 b (the hold's mark) | a hold's release leaves no mark on her | KILLED | `test_truth_7_821_b_a_held_courses_tack_that_misses_leaves_her_by_the_wind_and_worn_for_it` |
| 7-821 b (spent) | the hold's mark kept when a held course of another kind is given | KILLED | `test_truth_7_821_b_a_held_courses_tack_that_misses_leaves_her_by_the_wind_and_worn_for_it` and 1 more |
| 7-821 b (a) | a tack given with no headway answered by a held wear | KILLED | `test_truth_7_821_b_a_held_courses_tack_given_with_no_headway_is_left_as_it_was_if_it_misses` |
| 7-823 | heave to does not wait for the sails she lies to under | KILLED | `test_truth_7_823_heave_to_waits_for_the_main_topsail_going_up_and_lays_it_to_the_mast` |
| 7-825 b (the wait) | lie a-try does not wait for the topsail it left to be set | KILLED | `test_truth_7_825_b_lie_a_try_given_before_its_topsail_is_set_waits_for_it_and_she_lies_a_try` and 1 more |
| 7-820 b (3) | a lugger held for her sail (her hold-out and the tie both out) | KILLED | `test_truth_7_820_b_and_7_821_b_a_lugger_is_neither_held_for_her_sail_nor_worn_after_a_miss` |
| 7-820 b (3, alone) | a lugger's hold-out alone out: the tie holds her out still | **left alive** |  |
| 7-821 b (2) | a lugger worn by the helm after her tack misses stays (her hold-out and both ties out) | KILLED | `test_truth_7_820_b_and_7_821_b_a_lugger_is_neither_held_for_her_sail_nor_worn_after_a_miss` |
| 7-821 b (2, alone) | a lugger's hold-out from the eleventh alone out: the tie holds her out still | **left alive** |  |

46 copies; 44 killed; 2 left alive, both a lugger's second guards (below).

**The two left alive, and why they are kept.** A lugger is held out of rule 2 (`scripts.sail_still_making`) and out of the eleventh (`navigation.course_tack_missed`) by a guard of her own in each. Since the tie, neither guard can be reached on any ship of today: a lugger has no yard, her watch braces nothing, so the helm never holds a course for her sail, and the eleventh, which asks that hold's mark, never acts on her. Each guard taken out alone changes nothing; each taken out with the tie beside it fails the lugger's truth (the two copies above marked "and the tie"). They are kept as second guards, for a file that one day gives a lugger a yard. The same is true of the whole lateen's guards in the two helm rules, and of the vessel of one mast where her one square sail is all that is making; the vessel of one mast's guard is still reached where she has a second square sail going up after her watch has braced her (the cutter with her topgallant ordered: truth 7-820 b), and its copy is killed.

**Proved by a test of another file.** The helm's next tack after a hold (0.4) has its pin in `tests/test_indefatigable.py`, the sixty-four's hour and her line of three knots, untouched: built with the mark on the hold's own tack alone she made 1.28 kn there. In the package's own file the same state is made by hand (truth 7-821 b, "after a hold for her sail the helm's next tack that misses is answered too").


### 2.7 What was measured on which tree

Asked by the lead (21:59 UTC, 2026-12-04), since four lists the builder sent were short: for each figure of this report's tables, the commit or copy it was measured on, and whether it was measured again on the reported hash. "The hash's code" means `freesail/` and `data/` as they are at the reported hash: no line of either changed after 2eeeb32 (`git diff 2eeeb32 <the reported hash> -- freesail data` is empty); what changed after it is tests, comments, this report, the notes and the tables. The trees named: **the trunk before the merge**, 70e95aa; **the merged trunk**, 6bb74e9 (55 commits on; in `freesail/` the ships' engine's lateen parts of `evolutions/scripts.py`, and `crew/quarters.py`, `orders/gunnery.py`, `world/ships.py`); **the first build**, 814b85c; **stage one**, 8ae9557 (the order of work narrowed, C; the hold untied); **the copy**, a changed copy of the game on which the tie and W were measured before they were built; **2eeeb32**, the hash's code.

| Figures | Measured on | Again on the hash's code? |
|---|---|---|
| Section 1, the ground report, every figure | the trunk before the merge | no: it is the record of what was found before anything was built. The merged trunk's 594 runs of the proof read run for run as that trunk's |
| 0.1, the first build's costs (the dispatch cutter 6,551 s for 4,260; the brig's `shorten sail`); C alone (the merchant brig's yard square 55 minutes; the brig worn at 339 s) | the first build; stage one; each against the trunk before the merge | no: they are why those forms were given up. What stands in their place is pinned by truths 7-818 and 7-820 on the hash |
| 0.3, 0.4, 2.3: the rules' own cases (the brig and the frigate held; the cruising brig's wreck; the sixty-four in ten knots; the ordered-braced frigate; the outright tack left as it was) | the hash's code: each is a truth of `tests/test_handling_133.py`, and its trunk column was measured by reader A on the merged trunk | yes: the truths run in both tiers on the hash |
| 2.3, the sixty-four's hour in her scenario (4.49 kn; the times of her day) | 9014d3e, where the eleventh was built as measured; her line of three knots passed again on 2eeeb32 (the five hours) | the test, yes (both tiers); the times of her day, not read again after 9014d3e, whose helm code is the hash's but for `lie a-try`'s wait |
| 2.3, truth 7-779's seventy-four in three columns | the trunk and the build: reader B, on the merged trunk and on 2eeeb32's code; "27a alone, both helm rules out": a changed copy of the build at stage one | the first and third columns, yes (reader B; the test in the slow tier); the middle column, no |
| 0.7, both gale trials at 27 seeds: the trunk; the hold untied; the tie | the trunk before the merge; a changed copy of stage one with (a); the copy | twelve of the 54 seed-days (the ones the untied rules had moved) on 2eeeb32: each the trunk's day. The other 42 seed-days of the tie stand on the copy. The trunk's 27 were not run again on the merged trunk; its two trials at their own seed are pinned by its own digests, unchanged across the merge |
| 0.8 and 2.5, the five trials at their own seeds | the trunk before the merge (its digests are the merged trunk's, `tests/test_captain_trials.py` untouched by the merge); the build on 2eeeb32, line for line the copy's | yes: `tests/test_captain_trials.py` whole, in the slow tier on the hash |
| 0.8 and 2.5, the 30 passages and the 54 scenarios; the suites of a player's orders (`docs/design/tables-133/`) | the merged trunk beside 2eeeb32 | they ARE the hash's code; not run a second time |
| 0.8 (h), the schooner that loses her way; 0.9, items 40 and 41; the run from rest | the merged trunk beside 2eeeb32's code (the builder's probes; readers D and E, each by their own runs) | the three staying tests and truth 7-761's twelve cases, yes (both tiers) |
| 0.8 (i), the convoy's commodore in her second hour; truth 7-153's 7.05 miles | the merged trunk beside 2eeeb32's code (reader D, and the builder's own runs); "untied, 9.47": a changed copy of 2eeeb32 with the eleventh's tie out, and stage one | the test, yes (slow tier). **The 9.47 first given the lead was stage one's, measured before the rules' final form, and was not measured again until a reader did** (2.9, item 16) |
| 2.4, every row of what moved | read on the tree as it stood at the reading, code 2eeeb32, old test on the merged trunk and new on the build, by the reader named; the trials' rows from the kept logs of the trunk before the merge and of 2eeeb32 | every row is a test of one of the tiers on the hash |
| 2.4, the reckoning's figures (the ten seeds are with the fixture as it was); truth 7-378's times; truth 7-761's twelve cases | the merged trunk beside the code of 2eeeb32 | the three tests, yes |
| 2.6, the changed copies | copies of the hash's code, each with one mend out, run against the truths as they are at the hash | yes: the table was run whole on the hash's code and the hash's truths (46 copies) |
| 2.5, the lead's four checks | 2eeeb32 against the copy, the trunk before the merge (the seed-days) and the merged trunk (the passages) | they are the hash's code |
| 2.8, the orders that show each thing found | items 18 to 31: the first build or stage one, against the trunk before the merge, as each was found; items 32 to 45: the code of 2eeeb32 | not run again as a list. Items 18, 24, 32, 33, 36 and 40 are pinned or shown by tests on the hash; the rest stand as found |
| Both tiers | the reported hash, alone on the machine | run after this report is committed; their counts and times are in the message that reports the hash |

### 2.8 Found in building, and not mended: the orders that show each

Numbered as in 0.9 (items 1 to 17 are in section 1); the wind steady and seed 7 unless said. None is mended here: each is either the trunk's own and outside the eleven, or the lead's to carry.

18. **A ship with no head sail set and way on her will not heave to** (the trunk too; carried fault 59): the brig lying 300, the wind 225 at 12 kn, `set topsails`, ten minutes (2.97 kn), `heave to`: "Could not heave to: she would not lie to on the larboard tack, ..." at 600 s, lying 124 degrees off at 1.4 kn, her helm left amidships. The helm is put a-lee at the order, before her backed topsail has taken her way off, and with nothing forward she comes through. The orders that serve her: `back the main topsail` with the helm as she goes, then `heave to` when her way is off. Measured on a copy, and not built by the lead's ruling: the helm kept until her way is under the script's own `way_off_kn`, only with no head sail set at the order: her way off at 191 s, "Hove to on the larboard tack, main topsail to the mast, helm a-lee." at 210 s, and "hove to no longer" at 620 s (under two topsails she has no sheet to regulate by); no line of the five trials, the thirty passages or the fifty-four scenarios moved, and the 108 tests that heave to ran the same with it and without (107 pass, one an expected failure). (The two tests that reached this state by the trunk's unbraced yards are re-aimed with `square the yards`, 2.4.)
19. **The helm judges two knots, three for a held course, way enough to stay, whatever the ship and the wind** (the lead's to carry). The sixty-four settled by the wind in 10 kn with 2.77 kn on her, `steer 070`: put about at once, "Missed stays" 103 s on (both trees; the build then recovers her, 2.3). The cruising 74 of package 126's fixture on the build: held till her sail is made, put about at 322 s with 3.7 kn, "Her way is gone; she hangs in stays" 437 s, boxed off by the tack's own rule, tacked 678 s.
20. **The trunk's helm wears a ship that has sternway on her.** Its test of the way to wear is her speed through the water (`navigation.WEAR_FOR_IT_MIN_MS`), drift and sternway with it. The station gale at seeds 23 and 10 with the hold untied (0.7): held full and by under a main topsail in thirty knots she loses her way, and at her captain's next minute is worn with sternway on: fifteen minutes, all hands, "Could not wear: she would not come round." With the tie she is not held there and the day is the trunk's. The lead's to carry, for the captains' work with the gale's seeds.
21. **The game's captain does not set again the sail he took in to pay her off** (the lead's to carry): the sixty-four's hour (`tests/test_indefatigable.py`), her mizzen course taken in at 780 s "aback with no way on: to pay her off" and never set in the hour.
22. **The game's captain, engaging, takes her round by the stern by helm orders in steps and nothing is done to her sheets or her yards.** Seen on the cutter of the first action when the helm's hold had kept her on the starboard tack (the hold is not for a vessel of one mast, 0.3, which takes her out of it): "steering 134 (to keep the enemy on the engaged beam)", then 102, 68, 46, each a turn of under the helm's own four points across the wake; her topsail and jib aback at 865 s, "Taken aback" 978 s. No line of the deck's and no order of his follows the wind across her stern.
23. **A course all but dead opposite her head can be judged across the eye, held, and ten seconds on judged by the stern.** The same cutter, her head 177°, the wind west, the course 355°: across the eye by 2° at the order; held full and by she bore away 3° in her first ten seconds before luffing, and the course, then by the stern by 1°, was given her as a gybe by the helm. The hold is let go when the course no longer crosses the eye, which is right when her head has truly fallen off and wrong for a yaw; no ship of the shipped scenarios is left in it since the narrowing, and it is not mended.
24. **`square the yards` given to yards that already stand square as rigged is not an order that has braced them:** no brace begins, so the watch still braces her yards for the course as her sail is set (2.2, 27a). A captain who wants them left square has no order for it.
25. **Work begun short-handed does not take up the hands that come free later.** The brig of the kept-jib hours (`tests/test_captains.py`, 30 kn, seed 11) on the build: her jib's setting begun with three hands of six at 283 s and ended at 913 s, the other three free long before (150 s on the trunk, where it began full-handed). The trunk's rule.
26. **The watch's line for the course says "Braced N yards for the course steered" while some of those braces still wait for hands** (the trunk's convention for a trim that has begun in part; 27c's words cover only a trim of which nothing has begun).
27. **37a's clause reads oddly beside yards that are on deck:** the station gale's trial at 40,061 s, "... the upper yards braced in from sharp up, level by level, as for a breeze; the topgallant and royal yards are on deck."
28. **A kept jib that comes to its dire line while `lie a-try` is already handing sail stands until the handing ends, and can blow out meanwhile:** the brig, 33 kn, seed 11, `shorten sail`, `lie a-try` 3,000 s after: the jib blown out at 3,301 s, the hands' own take in waiting behind work begun (the trunk's timing the same; 31a moves it only before work not begun).
29. **Under her topsails alone, braced sharp up by the wind in 15 kn, a ship of three masts gathers sternway:** the frigate, the 74 and the corvette, `set topsails`, `brace sharp up`, fifteen minutes: 0.8 to 1.4 kn astern. (It spoiled the first showing made for the lead of yards an order has braced; 2.9.)
30. **A sail the hands are hoisting when she is brought to is finished after she lies to:** the frigate's topgallants in hand at `lie a-try`, set after "Lying a-try". Work begun is never dropped (0.1, item 4); for `heave to` the choice was measured on the first build and for `lie a-try` it follows the same rule unmeasured.
31. **`trim sails` by the standing order after a tack takes the dispatch cutter aback** (`data/scenarios/dispatches-falmouth.yaml` left to its captain; both trees, three times in the hour on the trunk and once on the build).
32. **The tie leaves a ship her watch has not braced to the trunk's helm.** The frigate with five knots, `brace sharp up on the starboard tack`, a minute, `set plain sail`, five minutes, `steer 080`: "she is put about for it" with five sails making; she hangs in stays, is boxed off and tacked at 932 s, and is taken aback at 1,046 and 1,390 s (truth 7-820 b pins the order's answer and not what follows). So too a schooner or a cutter with no square sail yet set, and a ship never held for her sail after a missed tack (0.4).
33. **The cruising brig is held fifty-two minutes on her old tack while her main topmast's wreck is cleared** (package 126's fixture; `clear away the wreck of the main topmast` at ten minutes): told at 788 s, cleared and put about at 3,891 s, tacked 4,085 s. The lead's ruling; the manoeuvre is her captain's to order.
34. **On a hull with a whole lateen a failed tack's line names the tack she was put about from,** as before the package. The polacre probe of `tests/test_lateen_whole.py`, her foresail taken in, `tack ship`: as "she fell off on the starboard tack" is said (56 s after "Missed stays") her head is 171 with the wind north, nine degrees from dead astern and for that moment on her larboard side; two minutes on she lies on the starboard tack, as the line says.
35. **A lugger's own hold-outs from the two helm rules can no longer be reached** (2.6): with the tie, a hull with no yard is never held, and so never answered after a miss. Kept as second guards.
36. **A plain `trim sails` given while a small watch is making sail is done when her sail is made** (the trunk's turn, kept by the lead's ruling): the merchant brig with five knots, `brace sharp up on the starboard tack`, two minutes, `set plain sail`, two minutes, `trim sails`: "Braced eight yards to the wind; ..." at 3,765 s, after her spanker (3,493 s). The first build did it at 512 s.
37. **The gate's counts do not see a line parted.** The bilander of the gale passage, with `lie a-try`'s wait as first built too wide (2.9, item 9): her main topmast staysail's sheet parted at 8,947 s and the sail went to ribbons, where the trunk's held; her row of counts read the same on both. It was the summary of what she did, and her way at the end, that showed it. The lead's to carry.
38. **A trim queued behind sail not begun says "Braced" at the order.** The merchant brig of item 36: `trim sails` at 240 s is answered "Braced eight yards to the wind, 82° on the starboard bow.", and her yards are braced at 3,765 s. 27c's words ("...; the braces wait for hands: the watch is setting ...") are said where a trim waits for hands, not where it waits its turn behind sail not begun. The trunk's, line for line the same there (a reader's finding).
39. **The control world of truth 7-779's seventy-four fails her wear at the hour.** With her fore topmast gone at ten minutes and the captain's spar work patched out (the test's control, the captain before package 126; no game anyone plays): on the trunk she wore to NNW at 7,951 s and made 2.48 kn through the third hour; on the build the hold has her on the other tack, her `wear at the hour` (7,501 s) ends at 8,401 s "Could not wear: she would not come round" with no head sail set, and she lies with a knot of sternway to the end. With her spar's work, as the game plays her, she makes 3.90 kn (2.3). The test's comparison of her way with the control's is then 3.90 against -0.94 (a reader's finding).
40. **A schooner that loses her way while her sail is making has her fore topgallant set before her fore topsail** (a reader's finding; the build's, by carried fault 29's order of sail). The topsail schooner of the truths' fixture: four knots given her with no sail set, the wind 15 kn six points on her starboard bow, `set plain sail`, `brace sharp up on the starboard tack`, `trim sails` every two minutes from 400 s. She loses her way and rounds up as her foresail and mainsail go up; her head sails then have the hands first (fore staysail set 321 s for the trunk's 700, jib 346 for 725, and she is never aback where the trunk's was at 603 s); her fore topsail is sent aloft at 321 s with six hands and her topgallant at 329 s with seven, and the topgallant is sheeted home first: 954 s, the topsail 1,037 s (the trunk: topsail 585 s, topgallant 946 s). All plain sail is 91 s later than the trunk's, and at 1,000 s she makes 6.58 kn for 6.89. The runner has no rule on either tree that a topgallant waits for its topsail; the trunk's order of hands kept them apart. **A schooner making plain sail from rest shows it too, where a course is given that she must pay off for:** lying 292.5 with the wind north at 15 kn, `set plain sail` and `steer 180`: topgallant 922 s, topsail 993 s (the trunk 927 after 582); with no course given her sail goes up as on the trunk to the second (582, 926). The orders that serve her: `set the fore topsail` first, or the topgallant by its own order after. Not mended, by the lead's ruling: a rule that a sail above waits for the sail below would move the making of sail on every square-rigged ship, and is a package's own measure; the lead carries it as a fault of its own.
41. **A `tack ship` or `heave to` given to her then waits for the work in hand** (the trunk's rules of the turn): at 1,000 s the tack waits 84 s for a brace of the fore topgallant yard, and `heave to` waits for that brace and then, from 84 s to 258 s, behind the four sheet trims of the player's last `trim sails`, which keep their turn; she is hove to more than four minutes after the order (the trunk, her sail made by then: 162 s). With her sail made (1,400 s) both are the trunk's: through the wind 40 s, tacked 144 s, hove to 140 s.
42. **The trade stranger's schooner evades for exactly twelve hours on the build** (14,640 to 57,840 s; a reader's observation): the round figure may be a limit of the captains' rules and not the chase's end. Not traced; the lead's, with the captains' work.
43. **The account set right by `Reckoning.set_position` reads out by her run since the last working, on the same tick** (`tests/test_reckoning.py`'s boards: 1.38 miles on the trunk, 1.66 on the build, at the tick it is set): the navigation's run-on since its last working is not cleared by it. Whether the captain's own order to set the reckoning does the same was not tried. The lead's.
44. **A sail put on the sea a mile off on a moonlit night is not sighted in two hours** by a frigate lying hove to (a probe made for truth 7-378: `ship: a merchant brig "Y" of Britain at 49 31 N 5 30 W, bound for Falmouth` beside the frigate at 49 30 N 5 30 W at ten at night; no line of the lookout's). Not traced; the lead's.
45. **Three runs of the merchant brig under a player's orders are worse by a count** (2.5): once aback from rest head to wind in 8 kn where she never was, and two lines and one line more of aback after a tack and `trim sails` in 15 and 8 kn. Her watch of six; not traced further.
46. **The helm puts the convoy's commodore about outright at 2.3 kn in her second hour, and nothing of the package's holds or recovers her.** `data/scenarios/convoy-six.yaml`, seed 7, left to the game's captain: 0.8 (i) has her day beside the trunk's. Its cause is the helm's two knots (item 19) on a ship that has made no sail since her first minutes: no course is held for her sail, so the tie leaves her missed tack as the trunk leaves one. With the eleventh untied, as stage one had it, the miss was answered (kept full and by at 4,763 s), she was put about again at 6,421 s, missed again at 6,507 s and was answered again; her miles to go at 10,020 s were 69 either way. The captains', carried already.

### 2.9 Corrections to what the builder told the lead on the way

1. **The first showing of yards an order has braced was weak.** It set topsails alone and steered 270: three of the five ships were gathering sternway, and that course's trim is all but sharp up, so the rule had little to act on. Redone with way on her and `steer 225`: five of five line for line the trunk's (2.5).
2. **Truth 7-761's table has 165 cases in 55 cells,** not 153 as first written to the lead.
3. **The Neufchatel's way made good to windward** is the test's own measure, from her state and the true wind; it was first quoted as if the log's.
4. **Rule 2 as first reported held every vessel for any sail still making.** It is narrowed for a vessel of one mast, found by the scenario proof's counts after that report.
5. **The message of 14:15 UTC under-reported what the narrowed order of work (C) did to truth 7-818's merchant brig.** The test stopped at its first failing line and only her speed was told; her main yard stood square for 55 minutes. Told at 18:04; W mends it.
6. **The list of what failed on stage one (8ae9557) was short by one test.** `tests/test_lateen_whole.py` had not been run whole there, and the polacre's failed tack, told "on the larboard tack" by the new word while still paying off, was not seen. Told at 18:24; the word is not carried to a hull with a whole lateen, and that file is run whole on the hash.
7. **The tie of the eleventh was worded to the lead more narrowly than it had been measured** (0.4): "only for a tack given by the release of such a hold", where the measured copies kept the hold's mark on the ship until a held course of another kind was given. Built as worded, the sixty-four's hour failed her line of three knots (1.28 kn). Told at 19:31; the lead ruled for the rule as measured, and the proof that the built code is that rule is in 2.5.
8. **"Truth 7-779's seventy-four ... with rule 2 out it would be the trunk's" was a guess, struck before sending and then measured:** with both helm rules out and 27a kept she is far worse than either (2.3).
9. **`lie a-try`'s wait was first built too wide.** It held her topsail as a part, so the order waited behind that sail's reefing as well as its setting; the bilander of the gale passage began to lie a-try 973 s later than the trunk, lay a-try 144 s later (8,239 s for 8,095), and parted her main topmast staysail's sheet at 8,947 s where the trunk's held. Found by the lead's four checks (the passages against the measured copy), told at 20:12, and mended: the order waits for the setting of a topsail not yet set and for nothing else of that sail. Her passage is then the trunk's in every line but the words of the order's wait at its taking.
10. **The station stranger's frigate was told as chasing "eighteen minutes longer".** Twelve (9,420 s for 8,700); eighteen is how much later she is on her station again. And the cause was told as the watch's bracing alone: the hold and her hanging in stays in her first twenty minutes are part of it (0.8, d). A reader's findings.
11. **Four of the trunk's tests failed on the built code after its four checks had been reported clean,** found by the first whole pass of the slow tier's files on it: the schooner's tack truth and her case of the fore-and-after's heave to (fast tier; not run on stage one), truth 7-378 (fast tier), and the reckoning's boards (slow tier; failing since the first build, whose slow tier was never run whole). Told at 21:28 and 21:41 UTC; three are re-aimed and read (2.4), the fourth's one-sided bound is the lead's.
12. **The schooner's fixture was first told the lead as figures, without saying that her topgallant is set before her topsail.** A reader's finding (0.9, item 40); told at 21:41.
13. **The first re-aim of truth 7-378 could not fail** (the stand-by until "speed under 20 knots" holds at once): a reader's finding; re-aimed on her gathering way (2.4).
14. **Truth 7-761's fixture was re-aimed more widely than it needed, and its cause was told wrongly for one row.** The whole table was run on till nothing was in hand and four rows measured again, on the builder's account that sail was still going up at a thousand seconds in those rows on the trunk as here; a reader showed that in the cutter's 20 kn only braces and trims were in hand, and that with the trunk's settle only twelve cases (the schooners in 12 and 15 kn) fall outside the trunk's pins on the build. The table is the trunk's text again and those twelve alone are run on.
15. **"She is not taken aback where the trunk's was", of the schooner that loses her way, holds lying 292.5 and not lying 290:** there she is once taken aback with way on her (1,095 s), the trunk's at 603 s with none (0.8, h). A reader's measure.
16. **Truth 7-153's privateer was given the lead as 9.47 miles off at three hours, and on the rules' final form she is 7.05.** The 9.47 was measured on stage one and was true there; the eleventh's tie moved it, the slow test was not run again, and it failed on the built code (7.05 against the bound of 8.0) until reader D ran it. Told at 21:58 UTC; the bound is 5.9 by the lead's second word, and the commodore's second hour is named exception (i).
17. **The reckoning's boards were put to the lead as a bound to move (0.65 for 0.6), and the bound did not need to move.** The builder had seen that the account read 1.4 miles out on the tick it was set right, tried heaving the log first, and told the lead it did not clear it; the reader found the cause (the test never brought the account up) and the one line that mends it. The bound is the trunk's.
