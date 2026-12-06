# Report: package 90, the tartane (her builder, 20 November 2026)

**In short.** `tools/ships/lateen.py` is filled and committed alone first. Her module then writes
her two files: `data/ships/tartane.yaml`, the trader *Saint-Pierre* (ten hands, unarmed), and
`data/ships/coastguard-tartane.yaml`, the guarda-costa *San Pedro* (thirty-four, Chapman's eight
long 4-pounders and four swivels). Both are one hull in two roles. Her main stands **upright**,
by the owner's rule: it measured the better sailing of the two rakes. Her `displacement_kg` is
**142,200 kg**, her drawn body outside the plank at H. Of her nine truths, **two hold on the tree
as it stands and are written** (7-681 and 7-688). Seven wait on engine steps not yet merged. No
other ship file moved: the eighteen are byte for byte.

**The tests.** The final fast tier on my head (b33adfd), compared test by test with the base on
f6f26f8a: **no test of the base changed its outcome**. Of the 152 new tests, 136 pass and **16
fail**. All 16 are `tests/test_view_geometry.py`'s cases on her two files:
- 14 want the viewer's drawing of a whole lateen (V1);
- 2 want the viewer's rule for a level spar, which roots her beak at the rail.

That file was the viewer's, and §9 lists its 44 cases as they stood on ecf6180, unedited under
the stop rule. The coordinating session then widened it to me for her rows (the lead's nudge 32,
item 1). §10 has her rows, her named rows with their reasons, and the 16 that remain. The slow
tier of her files passes: 117 tests, among them four anchorage cases §9's run had left out
(§10).

**The lead's nudge 38 (§12).** The trader now takes the `french` list of names, and the
guarda-costa keeps the `spanish` one. Truth **7-695**, her watch by night, is written. Her
larboard watch's three call all hands for heaving to and filling away, and her starboard
watch's four, exactly half, do not. The fast tier whole on 8998c08 changed no test of the base:
four tests are new, one renamed pin is gone, and the same 16 viewer cases fail.

**The lead's nudge 41 (§13).** Her bill is mended to her design: four at the forecastle and three
in the afterguard, so each watch has three able seamen, and the boy goes to the starboard. Her
words now say so. Truth 7-695's counts hold, four and three. The fast tier whole on 3a5c96b
changed no test of the base, and one test is new. Her wear from 292.5 degrees no longer comes
round on the new bill: the knife's edge of §3, recorded.

**The owner's note on her topsail, and the lead's nudge 42, point 5 (§14).** Her file already
carries decision 9: the tréou is set flying, on deck with its yard in plain sail and at her
start, swayed up when set and sent down when taken in, as measured. The askew foot is the
viewer's: `squareCut` takes the tréou's yard on deck as the yard below. Its mend is one
condition in `client/projection.js`, V2's, not mine; nothing in the tree moved.

**The lead's nudge 88: her topsail's foot and her lateen yard (§15).** The foot's mended
arithmetic gives her topsail 0.03 m over her lateen yard, and by her file's cut it is none: the
topsail is cut down to the hounds, where the lateen yard is slung. The pole's head (Forfait's 26
pieds) and the lateen's hoist (Forfait p. 121, as read) stand. The topsail's depth is mine, the
cutter's rule with no source behind it, and it does not stand. §15.3 gives the re-cut for the
lead to rule, owed with her hash.

**The lead's nudge 89 (§16).** Ruled for her hash: her topsail re-cut 3 pieds clear, with the foot
0.9 of its own yard. On the tréou's yard, no source sets the tréou and the great lateen together on
one mast. Because the engine keeps a taken-in lateen's yard aloft, I propose the great lateen taken
in for the tréou and the tréou's yard hoisted 1 pied below the slings. The preview's finding is
reproduced: from rest she cannot be got under way on five of the eight points, her topsail set
aback with its yard square. Her proof runs on the trunk that holds the engine's steps. §16.4
corrects a wrong claim of §15.

**The lead's nudge 90 (§17).** Ruled for her hash:
- the tréou and the great lateen do not stand together, and `all sail` keeps the great lateen
  without the tréou;
- the tréou's yard goes 1 pied below the slings;
- her plain sail is set jib first;
- her proof from rest uses the primer's orders, in gusts and steady both.

Answered now:
- the settee's `yard_lowered` cannot serve her as it stands;
- her file can say her plain sail's order;
- the preview's difference on the mizen is the helm's: in gusts, a course dead before the wind lay
  past her stern and was dropped after a wear that failed for want of way.

By the primer's orders, on today's tree, she gets under way from rest on all eight points.

**For a player: from rest, order her trim.** Give `set plain sail` and her course. Once her sails
are up, give the trim for her point: `trim for close hauled`, `for the wind abeam`, `for the wind
large` or `to run`, or `trim sails` once she has way. Without it her topsail may stand aback with its
yard square, and she gathers sternway. Today's ships want the same (§16.3, §17.4).

**The engine's steps merged (§18).** I merged `…/pkg-90` at 8a27d9b1 and built the parts of her
owed list that do not wait on the served step:
- her keys: `dipping` on her three lateens, `helm: tiller`, and her boat `towed`;
- her topsail re-cut 3 pieds clear of the slings, 58 m², and her tréou's yard 1 pied under them,
  her tréou 77 m². Her plain sail is 197.6 m², -8.5% of Forfait's: a departure, inside the band;
- `plain sail` set jib first, and `all sail` without the tréou;
- nudge 44's towing items 1 and 3 in the engine, and nudge 43's pin, with her case.

Truth 7-695 now reaches the night by the game's own orders, and holds. Its "and under way" is
measured, not asserted: she meets it in one road of four. The fast tier on the merge failed 28
cases, all on her files. On my head 3 fail:
- her beak's 2, the viewer's rule for a level spar, as §10 said;
- the primer's tiller case, stopped: the primer is not mine.

Two things are for others' rows or the lead:
- truth 7-695 takes 12.5 s, over the fast tier's 5 s, and wants a row in `tests/conftest.py`,
  which is not mine;
- my merge's message writes the package's branch in full, which I took for a fault. The lead
  reads a branch's name as naming no model, so it is withdrawn (§19.3).

The tréou's order, her proof from rest, her waiting truths and her hash wait on the served step and
a second merge.

**The lead's nudge 104 (§19).** I edited the primer's clause of tiller hulls to name the two
tartanes, with its case now holding eight hulls. Truth 7-695 joins the slow tier, with its reason.
On "and under way" the measure answers that **it is the evolution, not her balance**:
- moving her balance gets her under way in two roads of four, or none;
- casting her head, her mizen brailed as she fills, gets her under way in three of four;
- the fourth, with the wind fallen to 6 kn, wants her jib hauled to windward too.

Her helm has moved with the re-cut, to 2.29 and 1.82 degrees of weather helm, inside the house's
spread, so her `clr_x_m` stands. §18's fault in the merge's message is withdrawn by the lead's
reading. On my head 2 fail, her beak's, which go to the viewer. The viewer's mend for them is
checked on a scratch copy (§20): her row moves with that merge. My hash waits on the served step,
the engine's fill-away for whole-lateen hulls, and the viewer's V3 and V4.

**The lead's nudge 105 (§21).** The reader's 8.34 m over 8.31 is her old cut. Her file as it
stands puts her topsail's foot 3 pieds over the great lateen's slings by her module's cut, 1.03 m
by her file's rounding. The clearance and the tréou's 1 pied are now pinned in her truths.

**The engine's served step, merged (§22).** `041d0f6` merges `…/pkg-90` at 202e3e57, with no
file in conflict. Her rows now stand in the served step's two guards, which hold both ways. On her
committed files, `set the treou` takes her great lateen in first, and she never stands under both.
Truths 7-683, 7-684 and 7-685 are written. 7-687 waits on the engine's data and 7-689 on the
lead's band. `trim sails` on the bad hand takes her aback, which is the engine's to judge. On my
head 2 fail, her beak's. My hash still waits on the engine's successor and the viewer's V3 and V4.

**The lead's nudge 108 (§23).** In her lines the tréou is now named "the treou", as the order
is typed; the accent is left to the primer. 7-683's times are pinned a sixth either way, declared
JUDGEMENT, with the guarda-costa's three roads beside the trader's. The shifting is most of each
time for the trader: 84% of her tack and 91% of her wear. 7-689 is pinned a tenth either way, and
her design's T-9 is corrected to it. No yard stood at twice its rating for ten minutes. Each was
there only for its first seconds aback. Held aback, her great yard stands at 1.11, under the 1.5
at which the model lets a part carry away at all.

**The viewer's V3 and V4, merged (§24).** `496e8f5` merges `…/pkg-90` at 0f0fdf31, with one
conflict, in the view tests, both sides kept. Her `LEVEL_ROOT_M` row is now (2.85, 3.67, 2.85),
and her beak's four cases pass. The viewer's guard that no committed file tows a boat now holds
both ways, and her boat is drawn astern on her painter. On my head none fails: 9,868 tests, 9,859
passed. Truth 7-800 passed in both runs. One harbour test failed in the base, and passes alone and
on the head; it is not mine. By nudge 113, 7-687 waits on a small engine hash after 06b65dd5. My
hash waits on those two engine hashes.

**The lead's nudges 115 to 117 (§25).** Kept full and by, `tack ship` takes her in every wind
from 8 to 35 kn, on both tacks and both hands. §23.4's refusal in 22 kn is corrected: she lay on
the scenario's compass course with her sheets hauled flat by a trim made while she was luffed,
and the check reads her trim, for her file carries no close-hauled angle. With the check lifted
in a scratch copy she stays from there in 687 s, against 681 s luffed a point first.
`put her about` wears her in 25 kn by A1c's rule, though she can stay there. The lead sorts the
refusal as a fault of today's ships, not owed before my file. Her section in the primer's
chapter 28 is written.

**The lead's nudges 119 to 130 (§26).** `b6c7dac` merges `…/pkg-90` at eeef8a52. Nothing of
hers moves against my measures, and her four roads by night now match the engine's table. T-9's
tack in 22 kn is written: kept full and by, no part comes to its rating. 7-685 is pinned in five
winds: in truth 12's band to 20 kn, and in a band of her own, declared, in 25 and 30. By night in
a fresh breeze, the guarda-costa is sometimes said to be hove to while she lies off it, silent.
That is the engine's to say, and I have not built it. The slow tests over every ship file, run
whole, found the range's audit over two ceilings with her files. Her era note is mended at the
cause. **`u-ships`, a count of every ship file, needs its ceiling raised from 19 to 21 in a file
not in my row, so it is the lead's to rule before her hash.** Nudge 130's two lines of the
*Diana*'s wait for her to reach `…/pkg-90`.

**The lead's nudge 132 (§27).** `tools/range/audit-known.yaml` is opened to me for the `u-ships`
line alone, and it is set: 19 to 21 for her two files, with the reason's count carried on. The
range's audit passes whole. The guarda-costa's heave-to by night is the engine's item 3, and my
file waits for it. My hash waits on the engine's successor to c36e0002, the heave-to fix in it,
and the *Diana*'s two lines of nudge 130.

**The lead's nudge 134 (§28).** `f876103` merges `…/pkg-90` at cb5ac42b, the *Diana* on the
trunk, with no conflict and nothing that reaches her files. Nudge 130's two lines of the
*Diana*'s are corrected: her 12-knot beat reproduces on the reader's road, by the timing of the
tacks, and `keep her full and by` is the way out. On my head none fails: 9,927 tests, 9,918
passed. T-9's clause stands by the owner's word. My hash waits on the engine's successor to
c36e0002, with the heave-to; the *Concepción* joins before it, and then `u-ships` is mine to set
to 22.

**The lead's nudge 136 (§29).** `5179e5d` merges `…/pkg-90` at 34a2569a, with package 129 from the
trunk and no conflict. On my head none fails: 9,934 tests, 9,925 passed, and package 129's seven
new tests among them. Her slow tier and the harbour's pass. One of her tréou pins moves under the
engine's successor, by the engine's report. I re-pin it when I meet the successor.

**The lead's nudge 141 (§30).** `212874a` merges `…/pkg-90` at 90934a0c, with the engine's
b830cb46. Three of its new guards are ranged over the nineteen, for her two set a whole lateen. Her
tréou case is re-pinned, and truth 7-687 is written. On my head none fails: 10,202 tests, 10,193
passed. After a failed heave-to, the way it names serves her, and a cast that gives up leaves her
under way. **But in ten runs, in 35 kn and once in 30, she is said hove to no longer with her
topsail still to the mast, and no order she is told serves her: the engine's to mend before her
file joins.**

**The lead's nudges 142 and 144 (§31).** The ten runs are the engine's item 5; I run them on her
two files against the engine's hash of five, and say the count. `047f694` merges `…/pkg-90` at
23706757, with fault 38's mend and no conflict. Four of its tests are tables of today's files, and
her rows join them. On my head none fails: 10,245 tests, 10,236 passed, and fault 38's 43 among
them. Her slow tier passes, 160.

**The lead's nudges 146 and 147 (§32).** `e0af8c4` merges `…/pkg-90` at c876139e, with the
engine's list of five. **The ten runs: 10 of 10,** each told `fill away`, which serves. **Item 1 on
my road:** 14 heave-tos fail with the topsail left aback, each told `wear ship`, which serves each
and braces it full; item 1's own line is said in none of 576 runs. **But from a broad reach, 112
degrees off, she is left where no order she is told serves her:** told `wear ship`, which gives up
in 82 of 102 and is refused in 2, `fill away` refused, while `box her off`, named nowhere, serves
every case tried. **The engine's to mend before her file joins.** On my head one clock test fails
under load and passes alone; none else.

**The lead's nudge 150 (§33).** `2bbc038` merges `…/pkg-90` at a9e75eef, with the *Purísima
Concepción*: 22 ship files. Nine files conflict, each a count or a list both ships meet, and a
tenth meets them by meaning; each now carries both, old beside new. `u-ships` is at 22, and
`tests/test_laid_afloat.py` holds both ships' rows. Package 133's mark holds out her two files and
no other. On my head none fails: 10,370 tests, 10,361 passed. Her slow tier passes, 161, the one
more the three-decker's case.

**The lead's nudge 153 (§34).** `f597eaa` merges `…/pkg-90` at b66ec807, with the engine's four
and the fifth. Her two stems join `JOINED` after the three-decker's, and the truth's cases are the
same 31 before and after, none lost. On her road against the four, 720 runs at five angles off
the wind, she is hove to from the beam and abaft it in 432 of 432; each heave-to that fails, or
that she is told she is hove to no longer, is served by the order named, 84 of 84; the ten are
10 of 10. Today's twenty are unmoved, 69 cases line for line. On my head the fast tier passes
whole: 10,382 tests, 10,373 passed. Over every hull with `--slow`, 5,280 tests, 5,270 passed; the
two that failed are truth 51's pace floor, a clock test that fails alone on the package's branch
too, with no file of hers. *(Corrected in §35.6: two tests failed at truth 51's floor, the day
under systems and 7-159's convoy of six. Alone, 7-159 failed on the package's branch both
times, and the day under systems passed all four times on both trees, as §34.5 has it.)* Her
hash is the commit that adds §34.

**The lead's nudges 159 to 163 (§35).** 3422812 was held on a list of seven. The engine did
items 1 to 5, item 3 settled as its own, in 34989a29; I did items 6 and 7 and §34.3's correction.
`527fc3c` grounds three figures of her generator and makes her design's "all sail" what her file
has. §34.3's claim that her road reached no untrue line was itself untrue, and is corrected in
place, with the head of §34's pace sentence. `2c3788d` merges `…/pkg-90` at e0846949, and
`21a0ef9` at 80e6d8fa, with package 133 and the engine's part. On her road at 02:00, 12:00 and
14:00, 1,080 runs on that merge, no line names a tack she does not lie on (5 before), and every
heave-to that fails, or that she is told she has left, is served by the order named, 143 of 143.
Today's twenty and her own orders were read on that tree: the twenty the same in all 69 cases with
her files and without. Over every hull, `--slow -m every_hull`, 1,517 passed; the fast tier
whole on 3707ebf, 10,472 passed and none failed. Put to the owner in plain words: the trader's
wear saying "Steady" every twenty seconds while her lateens are shifted, and item 6's refusal
clause; carried fault 76 is reached once. Her hash is the commit that adds §35, b00323a. The
owner's answers, given while the gate was closed, head §35: the clause added by the engine, the
wear's words mended by the engine later, and no test of the sixteen for now. The owner's preview
of b00323a found one `trim sails` on the bad hand taking her aback. §35.13 diagnoses it, with
nothing changed: the engine's, her lateens' sheets hauled on the weather side, a case its mend of
nudge 108 did not reach. My pick is to mend it before she joins.

**The branch.** `…/pkg-90-tartane`, cut from f6f26f8a (`git log -1` checked). Until §18 I merged
nothing from `…/pkg-90`, so each section's base and final run were on the same tree. `f0d785d`
merges it at 8a27d9b1, and §18's base is that merge. `041d0f6` merges it at 202e3e57, and
§22's base is that merge. `496e8f5` merges it at 0f0fdf31, and §24's base is that merge.
`b6c7dac` merges it at eeef8a52, and §26's base is that merge. `f876103` merges it at
cb5ac42b, and §28's run is on that merge. `5179e5d` merges it at 34a2569a, and §29's run is on
that merge. `212874a` merges it at 90934a0c, and §30's run is on that merge. `047f694` merges it
at 23706757, and §31's run is on that merge. `e0af8c4` merges it at c876139e, and §32's run is on
that merge. `2bbc038` merges it at a9e75eef, and §33's run is on that merge. `f597eaa` merges it
at b66ec807, and §34's run is on that merge. `2c3788d` merges it at e0846949, and `21a0ef9` at
80e6d8fa, and §35's runs are on that merge. Nothing was rebased or forced.

## 1. The commits

| Step | Commit | Files |
|---|---|---|
| 1, `lateen.py` alone | `bfec7fa3307162bc7fc23845b60cb6784ca903c9` | `tools/ships/lateen.py`; `tests/test_tartane.py` (its eight tests); `tests/test_probes_90.py` (the stub's pin restated); `docs/dev/TuningNotes.md` ("Package 90, the tartane", step 1) |
| 2 to 4, her module and her files, and two mends found by the tests | `0dbd4fc933df9b37adac5fb8b8dbe2ab318d6dfa`; mends `b4e814c7e9bc99d285d6b57c7644f3fd820877b5` and `ecf61800db82ce5cc3bb3de31b61a3b69e185b5d` (§8, §9) | `tools/ships/tartane.py`; `data/ships/tartane.yaml` and `data/ships/coastguard-tartane.yaml` (generated); `data/people/tartane.yaml` and `data/people/coastguard-tartane.yaml`; `freesail/world/ships.py` (her two `DESCRIPTIONS` rows and her words); `freesail/world/captains.py` (the coastguard's `SIZE_RANK` row); `tests/test_tartane.py`; the moved pins (§8); `docs/dev/TuningNotes.md` (step 2 and the mends) |
| her rows in the viewer's tables, and her storm jib's corners (§10) | `b33adfd69facb88dfc007b9e4cf37e61b32b0119` | `tests/test_view_geometry.py` (widened to me, §10); `tools/ships/tartane.py`; her two ship files (generated); `docs/dev/TuningNotes.md` |
| the lead's nudge 38: her names, and truth 7-695 (§12) | `07aed62807521f61749c169e4df57b3fec6f7c73`; `8998c087f23f4cd2cf3b5e195c17962ec746684f` | `tools/ships/tartane.py`; `data/ships/tartane.yaml` (generated); `data/people/tartane.yaml` (its header); `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| the lead's nudge 41: her bill mended to her design (§13) | `3a5c96bbf952358403bdef2dea57f1327ae688e1` | `tools/ships/tartane.py`; `data/ships/tartane.yaml` (generated); `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at 8a27d9b1 (§18) | `f0d785d189cdf753b9efba5d5299d1d761bdc26d` | the conflicts' files (§18) |
| her keys, her re-cut and her groups, the towing items, the pins (§18) | `0eb14fec1fa3470e25f1a4df80694d96fbf643fc` | `tools/ships/tartane.py`; her two ship files (generated); `tests/test_tartane.py`; the pins (§18.3); `freesail/world/movement.py`; `freesail/evolutions/action_scripts.py`; `docs/design/Design-Ship-Tartane.md`; `docs/dev/TuningNotes.md` |
| her topsail's sheets on the rail, and the counts that grow by her files (§18.3) | `1908b66bdafd5ba8e47731e941ceb9b64bef179e` | `tests/test_view_geometry.py`; `tests/test_diana.py`; `tests/test_the_ship_herself.py`; `docs/dev/TuningNotes.md` |
| the primer's tiller clause, its case, and 7-695's slow row (§19) | `a7c177bfdddbb8079426a3dc5ac61f8a95eda362` | `docs/primer/02-the-wind-and-the-points-of-sail.md` (widened to me, the lead's nudge 104); `tests/test_helm_kind.py`; `tests/conftest.py` (widened to me, the same); `docs/dev/TuningNotes.md` |
| her topsail's clearance pinned (§21) | `524a3be92f7430268ad21bc7d8e1bc5193fb1638` | `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at 202e3e57 (§22) | `041d0f637b4b20b5ef0648b16219758c0d37d082` | none in conflict |
| her rows in the served step's guards, her tréou's order, four of her truths (§22) | `c228bda917ad8e69a1a37945cf1d74a5f0b0ac20` | `tests/test_yard_level.py`; `tests/test_boat_towed.py`; `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| the lead's nudge 108, items 1, 2 and 4: her tréou's name, 7-683's bands, 7-689 pinned (§23) | `946c3cfaae1325c3a19a6f37525b4cde38cdb419` | `tools/ships/tartane.py`; her two ship files (generated); `tests/test_tartane.py`; `docs/design/Design-Ship-Tartane.md`; `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at 0f0fdf31 (§24) | `496e8f5754ed39616a1d7da16ce2e4c0de8b84d6` | one conflict, `tests/test_view_geometry.py` |
| her beak's root, and her boat in the tow guard (§24) | `8c83da63d0f3c198583cfb23d2dc9e998ce84f22` | `tests/test_view_geometry.py`; `docs/dev/TuningNotes.md` |
| her section in the primer's chapter 28 (§25) | `2dda766799340333bd7445daf059fa5ddb79bf59` | `docs/primer/28-the-ships.md` (widened to me, the lead's nudge 115) |
| the merge of `…/pkg-90` at eeef8a52 (§26) | `b6c7dac11c8c60ec132f24905eba99bd2b405e18` | one conflict, `docs/dev/TuningNotes.md` |
| T-9's tack in 22 kn, 7-689 in 22 kn kept full, 7-684's record (§26) | `43583d8678e2985e4410bfb4a5aa32ed78aeaf04`; `9a86e17cb2655a6b557e75b51f501166c2e1a2e2` | `tests/test_tartane.py`; `docs/design/Design-Ship-Tartane.md`; `docs/dev/TuningNotes.md` |
| 7-685 in bands, and the cast guard over the files with no whole lateen (§26) | `b6cc06c5b848007deb98ffcc5d1e27943b01f255` | `tests/test_tartane.py`; `tests/test_lateen_whole.py`; `docs/design/Design-Ship-Tartane.md`; `docs/dev/TuningNotes.md` |
| the guarda-costa's era note true on every day of the range (§26.11) | `fd759e2082cfef792214cb1904e5d7e9107e47be` | `tools/ships/tartane.py`; `data/ships/coastguard-tartane.yaml` (generated); `docs/design/Design-Ship-Tartane.md`; `docs/dev/TuningNotes.md` |
| the `u-ships` line, 19 to 21 (§27) | `36ab9871d659a98a2c6fdad1327810f2f4602b7a` | `tools/range/audit-known.yaml` (that line alone, opened to me by the lead's nudge 132); `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at cb5ac42b (§28) | `f876103d76f50faedc1a98f38b4a741327479b6d` | none in conflict |
| the *Diana*'s two lines of nudge 130 (§28) | `1bf4ba338008ce901f99eb8bf274dc07fa80e785` | `docs/dev/TuningNotes.md`; `docs/design/Design-Ship-Diana.md` (both her lines, opened to me by nudge 130) |
| the merge of `…/pkg-90` at 34a2569a (§29) | `5179e5d5105db9ec45cab4475fa66921be09b2cd` | none in conflict |
| the merge of `…/pkg-90` at 90934a0c (§30) | `212874a22b7229e5c440e85e5115bf74691682e4` | three guards of `tests/test_lateen_whole.py`, by meaning |
| her tréou case re-pinned (§30) | `0126148a87acb592b9fbb242f8c62c8f01a824ae` | `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| truth 7-687, the bad hand on the successor, and nudge 141's item 2 (§30) | `1a9127660e8efb26f509b09eadd22405ef832030`; `4fd1347e76c64263463d73139f565db0b8ef7c47` | `tests/test_tartane.py`; `docs/design/Design-Ship-Tartane.md`; `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at 23706757 (§31) | `047f69478ec53ed375e94df977c039a42f919ec9` | none in conflict |
| her rows in fault 38's tables (§31) | `5728e9efa0d44dab976f39182872ee38ecfe6079` | `tests/test_laid_afloat.py`; `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at c876139e (§32) | `e0af8c4c270c0ba3d38d1b25026efb5bba747573` | one by meaning: `tests/test_lateen_whole.py` |
| the ten runs and item 1 on her files, in the notes (§32) | `82da308c7f96151e230ccf38d952edab34503a83` | `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at a9e75eef (§33) | `2bbc038d8fa430e40db56d9396b3b580e2ffe0bd` | nine in conflict, each a count or list of both ships; one by meaning, `tests/test_probes_90.py` |
| the pins the merge moved, in the notes (§33) | `8a9b01443ee7e8b5d9f1e70142c4612c73dd3084` | `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at b66ec807, her stems in `JOINED` (§34) | `f597eaaa33225abf08576906933865e793596dbf` | one by meaning: `tests/test_laid_afloat.py` |
| her `JOINED`, her road against the four and today's twenty, in the notes (§34) | `dc8675309ce11d61188c16af5b32bb7b36f8721c` | `docs/dev/TuningNotes.md` |
| the lead's nudge 159, items 6 and 7: three figures of her generator grounded, her design's all sail (§35.2, §35.3) | `527fc3caa50d766f82323868cb2393d4adf9d81e`; the notes `4f4464316b621b4da27c8ceb16793052d1528d00` | `tools/ships/tartane.py`; `data/ships/coastguard-tartane.yaml` (generated); `docs/design/Design-Ship-Tartane.md`; `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at e0846949, her renamed tests in the every-hull list (§35.4) | `2c3788d6b9751c018e8381097a1e00626ae08a8b` | one in conflict, `tests/conftest.py`, and its `EVERY_HULL_TESTS` by meaning; `docs/dev/TuningNotes.md` |
| the merge of `…/pkg-90` at 80e6d8fa, package 133 and the engine's part of the seven (§35.4) | `21a0ef9583f0f483983bbe1bf269b103c9b38bee` | none in conflict |
| her road at three hours, her own orders and today's twenty on it, in the notes (§35) | `3707ebf9e57b76c8155a4cb698d3026444ce28c8` | `docs/dev/TuningNotes.md` |
| this report | `e743467`, and §10 in the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

**Step 1's commit carries the owner's name as its author.** I set it by hand for that one commit.
Every later commit is under the session's own default identity, as the other cloud builders'
are. No commit message names a model or its maker, and none has an attribution trailer.

**Files beside my row, each within the card.** My §7.1 row names `tests/test_tartane.py`, my two
ship files and their people files, my row of `MODULE_FILES` and my `DESCRIPTIONS` rows and words.
These are beside it:
- the stage-0 pins of the two stubs I filled, in `tests/test_probes_90.py` ("the tests of these",
  the card's "May change": the tests of `lateen.py` and the five modules);
- the pins that count ship files or their rows: those the plan's §10.4 names for each hull, in
  `tests/test_schooner_mast.py`, `tests/test_lee_ports.py`, `tests/test_known_truths.py` (truth
  7-190) and `tests/test_subtypes.py`; and those the fast tier found beside them, in
  `tests/test_schooner_mast.py` (the gale's list), `tests/test_profiles.py` (the pair check),
  `tests/test_known_truths.py` (truths 7-700 and 7-701) and `tests/test_neufchatel.py` (the
  rows' roles);
- one `SIZE_RANK` row in `freesail/world/captains.py`, for the coastguard's description key. The
  cutter's sub-types each have one, and the card names "the rows of `world/ships.py` and
  `world/captains.py`".

If the coordinating session reads the row more narrowly, those are the edits to look at.

## 2. The basics (the plan's §8.0 form)

### 2.1 Her particulars against their sources

| Clause | Filed | Source and band |
|---|---|---|
| Length, breadth | 20.38 m on Forfait's length (her factors' base); `beam_m` 6.60 | Forfait 1788 Table II, the *Humble*, 62¾ by 20⅓ pieds (read on the page image). 20⅓ pieds is 6.604 m at the tree's `PIED_DU_ROI_M` (0.3248); her design's 6.61 is at 0.32484. A centimetre, within her check |
| Waterline, draught | 18.47 m; 2.38 m mean on H | Pages §4.1, §4.2 (measured; the lead's rulings 1 and 4) |
| Displacement | **142,200 kg** | her drawn body outside the plank at H (the lead's nudge 30): Chapman's body to H with its keel, 135.2 t moulded (Pages §4.3, ±6%), plus a plank of 2½ pouces, 7.0 t; **2 to 3 pouces give 140.8 to 143.6 t** (JUDGEMENT). Her profile's own drawing, with the plank, gives 143 t (+1%) |
| KM, GM | `gm_m` 0.8 | KM 3.15 m on H (Pages §4.3), so KG is 2.35 m; GM is JUDGEMENT (her design) |
| Lateral area, hull speed | 40.9 m²; 10.4 kn | Pages §5.6; the files' rule on 18.47 m |
| `deck_height_m` | 0.54 | Pages §5.2; the lead's ruling 2 |
| `clr_x_m` | +2.0 | tuned for her helm, the house's way (§3) |
| Masts | the main 59 pieds at x +3.87 on the deck, upright; the mizen 30 pieds at x -4.44, raked 10 degrees aft | Forfait Table II and his places from the middle of the perpendiculars (x +0.49: Pages §6.4); heels on a keelson of 0.25 m (JUDGEMENT); the mizen's rake JUDGEMENT (Forfait p. 128; the lead's ruling 7) |
| Yards | great lateen 75 pieds (24.36 m), topsail 32 (10.39), tréou 41 (13.32), mizen lateen 47 (15.27), éperon 10½ (3.41) | Forfait Table II; the éperon by the lead's ruling 3. Each within a centimetre (truth 7-681) |
| Sail | plain sail 216 m²: the great lateen 79, the topsail 77, the jib 34, the mizen lateen 26; the tréou 81 (flying); in the sail room, the bouffette 53 and the storm jib 23 | Forfait's *Humble*, 236.1 m² with a topgallant; less his topgallant's 20 m² (JUDGEMENT), 216.0: **+0.0%**, inside her design's ±15% |
| Centre of effort | (2.55, 8.53) m | Forfait's (1.60, 8.19): reported, not tuned to (her design's §4.5) |

### 2.2 Her drawn depth and displacement beside the filed

- Drawn to the keel's lower edge, 2.07 m at the greatest section (x -0.23), against the file's
  2.38 m. The form's drawing measures the depth at the midship frame, where the plate's keel
  sits under the base line. The 2.38 m is the mean to the keel's lower edge on H (Pages §4.2).
  Recorded, not moved.
- Drawn displacement 143 t against the filed 142 t (+1%).

### 2.3 What was taken as judgement

- **The cut of her two lateens.** I took her design's reading of Forfait p. 121 literally (the
  clew on the deck at the foot of the mast, the car tacked at the stem), and the yard's angle
  follows from it: 34.4 degrees upright. The mizen lateen is cut alike, "semblable" (Forfait
  pp. 124-125), at the great yard's angle. Of four readings, this one alone meets Forfait's
  total (§6, question 1).
- The tack a 0.3 m luff under the throat, so that the sail is written with four corners for the
  drawing.
- Her main's hounds are the sling, the halyard's block at the foot of the ton (Tar §2.1's
  reading).
- The topsail yard 3 pieds under the masthead.
- The topsail by the cutter's rule, its foot 0.9 of the tréou's yard; the tréou from its yard at
  the hounds to the bulwark's top at the mast.
- The jib by Fincham's rule for the cutter's foresail, on her stay from the hounds to the
  berthelot's end.
- The bouffette two-thirds of the great lateen, cut alike about its throat.
- The outrigger the lugger's 0.364 of the length, two-thirds outboard; its end is no part.
- The plank, 2½ pouces (2 to 3); the keelson, 0.25 m; the rabbet's half-siding by the house's
  share; the fourth port's half-breadth read between fore 6 and fore 9 (±0.09 m: Pages §5.7), so
  its gap of +0.08 m is reported and not held.
- Rope sizes, canvas numbers (the lateens No. 2 and 3, the bouffette No. 1), and the brace
  limits (the cutter's).
- The rudder: the cutter's blade by her length and draught, 1.3 m², its span 2.3 m.
- Her company: ten (8 to 12) and thirty-four, the stations, the shares by rating, the stores,
  the one boat of 4.5 m (a yawl by the house's kinds), the hold, and two hand pumps.
- The coastguard's four swivels, two a side aft on the rail; her shot the hired cutter's.
- Her names, Saint-Pierre and San Pedro. Both people files are on the `spanish` list by the
  brief's word; her design's §6.4 had `french` for the trader by default.
- The bulwark kept on the trader as on the war tartane (her design left it to me).

## 3. Her polar beside the cutter's, her helm, and her tack, wear and heave-to

All at seed 7, 15 kn from the north, no gusts. All hands called, plain sail set and braced
sharp up, then trimmed every two minutes (the known truths' `settle`, 1,800 s and 1,200 s).
Her figures are upright at `clr_x_m` +2.0, as filed.

| | Her | The cutter |
|---|---|---|
| Polar at 40, 50, 60, 70, 90, 120, 150, 180 degrees (kn) | 1.29, 2.72, 3.84, 4.89, 5.77, 5.61, 5.11, 4.69 | 1.96, 4.36, 5.89, 6.59, 7.23, 6.79, 5.68, 5.40 |
| Closest (the polar's first angle of a knot); beat | 40; 60 | 40; 60 |
| Best way made good to windward (polar) | 1.92 kn | 2.95 kn |
| Sailed 67.5 and 90 degrees off: knots; helm (weather +) | 4.65, 5.80; +0.25, +0.79 | 6.11, 7.17; +2.18, +5.74 |
| `tack ship` from 290, 292.5, 295 degrees: s; m to windward in 15 min | 165, 393, 394; 621, 126, 50 | 107, 106, 106; 898, 897, 896 |
| `wear ship` from the same | 585, 734, 486; -21, -149, 63 | 458 each; 642 each |
| `heave to` from 292.5: off and knots at +300 and +600 s | 49.9 and 48.8 degrees; 0.80 and 0.82 | 47.3; 2.04 |

**She is slower than the cutter** at every angle but her closest. She carries 216 m² of plain
sail on 142 t, where the cutter's file carries more on 106 t. Forfait's sail is what it is, and
no source gives a tartane's speed. Recorded, not tuned (the lateen row is A8's to tune: her
design's §15 risk 4).

**Her tack, wear and heave-to as they stand, part by part** (her file as filed, from 292.5
degrees):
- `tack ship`:
  - +1 s "Ready about. Helm's a-lee; ease off the head sheets." and "All hands about ship.";
  - +36 "Let go and haul. Draw jib; trim aft the head sheets.";
  - +393 "Tacked; braced up on the larboard tack, heading NE (43°)": she comes out of stays at
    43 degrees off and 0.74 kn.

  Nothing is said or done of either lateen, which has no side until A1a.
- `wear ship`:
  - +1 "Stand by to wear ship. Up helm; brace in the after yards.";
  - +49 "Wind aft. Squared the head yards; shifted over the sheets; hauled out and braced up.";
  - +401 "Steady on ENE (68°)", with leeway up to 58 degrees between;
  - +734 "Wore ship; braced sharp up on the larboard tack".

  "Brace in the after yards" is said of a ship with none. That is the fault A2 mended at its
  cause on the package's branch (00382c4), after my base; I did not merge it.
- `heave to`:
  - +1 "Hauled up the courses." (her topsail, a course on her pole main until A5), "The jib sheet
    to windward; helm a-lee.", "Hands to the after braces; heave to." (A2's words again);
  - +145 "Hove to on the starboard tack, under her fore-and-aft canvas". She then lay 49 to 50
    degrees off at 0.8 kn, inside truth 12's band.

  This is not yet her heave-to: her topsail is hauled up as a course, not laid aback (A5).

**The knife's edge.** Her tack and her wear vary widely by heading and by a quarter metre of
`clr_x_m`. At `clr_x_m` 0.0 she tacked from 292.5 in 298 s, gaining 488 m; at +2.0, in 393 s,
gaining 126 m. The going-about truth for the frigate says the same of the model. A1a to A1d
change her going about wholly, so these are a record of the tree as it stands, not her handling.
(The lead's nudge 41 mended her bill: §13.2 gives the figures that moved, her wear from 292.5
among them.)

## 4. Her main's rake, by the owner's rule

**Upright, as measured.** The owner's rule of 2026-11-20: "Use the rake which provides the
better sailing characteristic, upright, or slightly forward raked." The rake is one figure in her
module, `MAIN_RAKE_DEG`. Both ways were measured on the same harness, the yard re-cut each way
(39.3 degrees at 3 forward, 34.4 upright, its car tacked at the stem from the mast's line):

| | 3 degrees forward | Upright |
|---|---|---|
| Polar in 15 kn | 1.29, 2.66, 3.78, 4.84, 5.71, 5.56, 5.08, 4.66 | 1.29, 2.72, 3.84, 4.89, 5.77, 5.61, 5.11, 4.69 |
| Best way to windward | 1.89 kn | **1.92 kn** |
| Helm at `clr_x_m` 0.0, close-hauled and abeam | -11.71, -6.34 | **-9.71, -5.05** |
| At a matched helm (+2.25 forward, +2.0 upright): close-hauled, abeam | 4.58, 5.72 kn | **4.65, 5.80 kn** |
| `tack ship`, three headings: mean s, mean m | 252, 416 | 317, 266 |
| `wear ship`, three headings | 647, -102 | **602, -36** |
| `heave to` | 50.3 then 49.4 degrees, 0.8 kn | 49.9 then 48.8 degrees, 0.8 kn |

Every measure that does not turn on one heading favours upright, and Chapman draws it so (Pl.
LXII No. 16, Pages §7). Her tack and her wear split between the two by heading, and each rake has
one heading that goes badly. So neither is the better on going about, and the speed and the helm
decide. This is the owner's rule applied; her design's 3 degrees forward was its provisional pick.

## 5. Her truths: written, and waiting

**Written in `tests/test_tartane.py`, each a state that holds on the tree as it stands:**
- **7-681 (T-1)**, her particulars hold their sources: her length, breadth, masts, yards and
  places Forfait's within rounding; her lines Chapman's at her factors; her drawn displacement
  within Pages §4.3's band.
- **7-688 (T-8)**, before the wind the tréou set adds way, and the great lateen is taken in for
  it. Dead before 15 kn: 4.69 kn under plain sail, 4.35 with the great lateen in, and 4.86 with
  the tréou set flying.
- **7-695** (the lead's nudge 38, question 4), her watch by night. A watch of hers too few on
  deck calls all hands to heave to and fill away, by order and by a standing order, and is
  piped down (§12.2). Its counts held when her bill was mended at the lead's nudge 41 (§13.2).

**Waiting, each left drafted in her design's §13:**

| Truth | Waits on | Why |
|---|---|---|
| 7-682 (T-2), a point nearer the wind than a square-rigger | **A8** (the lateen row tuned), and **A1a** (her lateen's bad hand on one tack) | Measured from the same settle, she lies 60 degrees off making 1.91 kn to windward. The merchant brig holds 63.75 making 1.89, and comes up and stalls at 60. That is a third of a point and 0.02 kn, not "about a point". By the polar she is closest at 40 against the brig's 50, but makes less to windward (1.92 kn against 2.13). Not written: it would stand on a 1% margin |
| 7-683 (T-3), her tack and wear with her yards shifted or left | **A1a, A1b, A1c**, re-measured after **A1d** | the yard's change, the practice, `put her about` over 22 kn |
| 7-684 (T-4), the bad hand and `shift the mainsail` | **A1a** | the side, `against_the_mast`, `change_lateen` |
| 7-685 (T-5), hove to within truth 12's band | **A5, A6** | today she heaves to with her topsail hauled up as a course (inside truth 12's band, 49 to 50 degrees and 0.8 kn); her design reads T-5 after A5, her topsail a topsail |
| 7-686 (T-6), the gale: the great lateen in before 30 kn, lying to under the mizen and the storm jib | **A8**, with A1a's lateen evolutions | the gale's reduction of a whole lateen and the bouffette |
| 7-687 (T-7), a watch calls all hands for her great sail | **A1a** | `set_lateen` wants ten hands and has no `too_few` today |
| 7-689 (T-9), taken aback and on the bad hand | **A1d**, with **A1c**'s wear over 22 kn | the strain aback |

**Keys her files will take when the steps merge:**
- `dipping: true` on her two lateens (A1a);
- `helm: tiller` (A3);
- her boat `towed: true` (A4).

Each is a stage-0 guard's today ("no committed file carries it": `tests/test_probes_90.py`), so
her files carry none of them yet.

## 6. Her open questions

1. **For the lead: the cut of her lateens.** Her design reads Forfait p. 121 as putting the clew
   on the deck at the foot of the mast, with the yard peaked as she carries it and the car tacked
   at the stem. I took it literally, which sets the yard's angle (34.4 degrees). Her plain sail is
   then Forfait's to a tenth of a per cent, but the great lateen is 79 m² and the mizen 26 m²,
   both under her design's own bands (100 to 140 and 30 to 45 m², JUDGEMENT). The other three
   readings fail Forfait's total:
   - the great lateen's clew at the mizen's foot, 272.0 m² (+25.9%);
   - Chapman's 55 degrees with the clew at the main's foot, 181.4 m² (-16.0%);
   - Chapman's 55 degrees with the clew at the mizen's foot, 262.5 m² (+21.5%).

   Is the reading right, or does p. 121 read otherwise on its page? I cannot read it: the note is
   OCR.

   **Answered by the page (77ead1d0).** The coordinating session read Forfait p. 121 on its page
   image, IA leaf n166 (`pages-tartane.md` §1.3 at 77ead1d0 on `…/pkg-90`). The page puts the
   clew on the deck at the mast's foot with the yard fully peaked (figs. 35 to 38), and the car
   tacked at the stem (fig. 35). The design's reading, taken literally, is therefore the page's,
   and the cut stands as filed. The *Humble*'s own ends in Table II lie under the page's general
   band, and her row stands. Leaf n179 gives her surface as 2,237½ square pieds, 236.1 m² at the
   pied du roi, Forfait's total as §2 has it. Nothing of hers changes.
2. **The mizen's clew at its own mast's foot**, its sheet led to the outrigger 10 m aft. That is
   the rule taken alike; the watercolour shows the clew out at the outrigger (for the eye only).
   With its clew at the outrigger's end at the taffrail's height the mizen would be 55.5 m².
3. **T-2** may not stand after A8 either: she makes less to windward than the merchant brig by
   the polar. A8's tuning of the lateen row is where it is settled.
4. **Her watch by night.** I took out the bilander's (C2) six for heaving to and filling away
   (her commit b4e814c): it was unmeasured for her, and a pin holds that section to the bilander.
   Whether a watch of hers begins a heave-to by night is to be measured when asked.
5. **The tréou's yard.** It is set flying (its sail sent down when taken in), and the engine keeps
   the yard aloft as a crossed yard for classing either way. A5's predicate must read her topsail
   the same with the tréou's yard up or not (her design's §5.1a); today the yard is always there.
6. **Her names**: the `spanish` list for the Provençal trader, by the brief's word, where her
   design's §6.4 had `french` by default. The list makes her read as Spain's with no nation given.
7. **Her slow tests**: `tests/conftest.py` sets the tier and is not mine. None of her tests
   needs a `SLOW_TESTS` entry: the longest, truth 7-688, takes 2.5 s (§9).
10. **For the viewer (the stop rule): the 44 cases of `tests/test_view_geometry.py` on her
    files.** (The file has since been widened to me for her rows, and 16 cases remain: §10.) That file is the viewer's (the plan's §7.1), and I have not edited it. None is a
    fault of her files that is mine to mend. Each wants either her row in one of its measured
    tables, or the viewer's reading of a whole lateen with its cut, which no file carried before
    (V1: her design's §10). The cases are listed in §9. Her files are sound to the generator, the
    form's check and `check_viewer_guns`; the viewer draws her today without a NaN in the hull
    cases that pass.
8. **The fisherman** waits on a Gulf of Lion fishing-grounds file, by the card. No gear or
   description of hers is written.
9. **Words outside her files**, for A2: her wear's and heave-to's "after yards" and "after
   braces" (§3). They are mended on the package's branch, which I have not merged.

**Questions 2 to 10 were ruled at the lead's nudge 38**, in the note at the end of
`docs/dev/M7-WorkPackages.md` on the trunk at 8a78bd2a. Two were mine to build, and §12 has
them: question 4, her watch by night (truth 7-695), and question 6, the trader's names from
the `french` list. Question 7's longest test is now truth 7-695, at 12.4 s (§12.2). The rest
are settled or noted there, and nothing of them is mine to change.

**The lead answered §12 at nudge 41**, in the same note on the trunk at bb66331a. Point 3 was
mine, her complement's words against her bill, and §13 has it. Point 1 leaves the starboard's
four as the engine has it. Point 2, 7-695's "and under way", is owed when A5 and her files are
both on `…/pkg-90`.

**Owed together, when A1a and A5 and her files are on `…/pkg-90`** (nothing built now):
- truth 7-695's "and under way" clause (the lead's nudge 41, point 2);
- the lead's nudge 43 (trunk d6159090), pinned with her case. On a rig of whole lateens the
  heave-to's check asks whether she has a yard to bring her to, by what she carries, not by what
  is set. With her topsail furled, `heave to` is refused in the words "No head sail is set to haul
  to windward, nor a topsail to lay aback."; with it set, she heaves to.

**Owed with her hash when A4 and her files are on `…/pkg-90`** (the lead's nudge 44, trunk
dd09a54a, read whole; nothing built now). Hers is the first file that tows:
1. `freesail/world/movement.py`, `_in_the_boat_at_the_side`: a person in a towed boat while she
   is hauled alongside is "in the boat at the side", as one in a boat hoisting out is. The one
   line, `boat.phase not in dealings.OUT_PHASES`, with a proof.
2. `freesail/combat/hits.py`, "stove on the booms by a shot": said of a towed boat, it is words
   only. She is stove where she tows, with no change to what is hit or how often. This comes after
   A3 is on the trunk, and A3 is merged there now (2e7b8ce2; the lead's nudge 45), so it is clear
   to build with her hash.
3. The clearing for action (`freesail/evolutions/action_scripts.py`): no clearing time for boats
   already astern, and the line does not say they were got out. A ship with a boat on the booms
   keeps today's time and words, to the digest.
4. Her file's known list: no order veers a towed boat long or hoists her in on passage (her
   design's §11, "hoisted in, or veered long, in a blow"), with her drag past her hull speed.
   Listed for the ship and her people's milestone.

Items 1 to 3 are engine files outside my §7.1 row, so I will build them on the lead's nudge 44
alone. **Item 4's place, answered by the lead's nudge 45** (trunk 6038f23a, read whole). No ship
file carries a known list, so it goes in two places:
- her ship file's note on her boat, written through `tools/ships/tartane.py` and the generator.
  It says that no order veers the boat long or hoists her in on passage, and gives her drag past
  her hull speed;
- one line in her design's open list (`docs/design/Design-Ship-Tartane.md`) pointing at that note.

Both are owed with her hash, beside the other towing items. Also noted there, and not mine: a
towed boat with no file of her own puts no drag on the ship, and the generator may refuse `towed`
on such a boat when her files come.

**Owed with her hash, as the lead rules** (nudges 88, 89 and 90):
- her topsail cut 3 pieds clear of the lateen yard's slings, the foot 0.9 of its own yard, declared
  as judgement, the head and the hoist as sourced (§16.1);
- the tréou and the great lateen not set together. Her groups say so: `all sail` keeps the great
  lateen and not the tréou, which is set by its own order. The engine's order that takes the one in
  for the other is the engine's builder's, before her file (§16.2; nudge 90, 1);
- the tréou's yard 1 pied below the slings, judgement, declared, 6.46 m deep; truth 7-688 measured
  again (nudge 90, 2);
- her `plain sail` group in the order jib, topsail, great lateen, mizen, judgement, declared
  (§17.2; nudge 90, 3(a));
- her proof from rest by the eight points, by the primer's orders, in the default gusts and in
  steady wind. From each point she takes her course (a close-hauled one as near as she lies), wears,
  and tacks where she has the way (§17.4; nudge 90, 3(b)).

## 7. The pictures

I took none: a cloud session has no browser. The coordinating session takes them by the plan's
§8.0: 800 × 600 and 960 × 720; abeam to leeward, on the quarter, ahead and astern, furled and
under plain sail; her own states; beside the cutter at one scale and her hull alone beside the
cutter's with her rung letters; heeled 10 degrees from windward. **For the eye on them:**
- the great lateen's car stands at the stem head (x 10.38, 4.10 m above her water), its peak
  high over the stern at (-9.13, 17.74);
- its clew is at the main's foot, so the sail is a long narrow triangle under the yard;
- the beak is level to its eye, the berthelot at 10½ pieds;
- the waist bulwark, the sharp stern and the wale awash amidships;
- the coastguard's four ports a side;
- the viewer draws her whole lateens by `lugCut` as standing lugs on the lee side until V1.

## 8. Each moved pin

Each is in `docs/dev/TuningNotes.md`, "Package 90, the tartane", old beside new.
- **Step 1:** `tests/test_probes_90.py::test_the_lateens_cut_is_a_docstring_alone_until_the_tartanes_builder_fills_it`,
  restated for the filled cut (`..._filled_by_the_tartanes_builder_has_no_build_and_no_modules_row`).
- **Step 2:**
  - `tests/test_profile.py`'s `MODULE_FILES`, her row;
  - `tests/test_probes_90.py`'s stub test, her module built (`BUILT_MODULES`);
  - `tests/test_schooner_mast.py`'s eighteen files, now twenty (renamed);
  - its gale's list of fore-and-afters, with her two;
  - truth 7-190's rows (her row: 14.53 degrees, one port) and its count of armed files, ten;
  - `tests/test_subtypes.py`'s `TABLE`, her two rows;
  - `tests/test_profiles.py`'s `SAME_HULL_BY_INTENT`, her pair by the owner's Part E answer.
- **Found by the fast tier whole on b4e814c** (commit ecf6180):
  - truth 7-700's files, now the eighteen of `_MUSTERED_BEFORE_119` and her two, mustered by
    package 119's rule alone and held to its purpose (4 and 3; 15 and 14);
  - truth 7-701 reading exactly the eighteen it names;
  - `tests/test_neufchatel.py`'s `ROLE_BY_INTENT` and own roles, her two rows (a merchant; the
    revenue's).

  The schooner's-mast gale list, the pair check, 7-700, 7-701 and the *Neufchatel*'s row test
  are not named by the plan's §10.4. Each is a list of the files or the rows, moved because the
  files grew.

**Two mends of my own files, found by the same run** (ecf6180, at their cause):
- her traced frames' heads put on her rail (Pages §5.1: the frames cut at the profile's rail;
  the plate's rounding left them up to 2 cm off, and aft 7's cut at the lower rail beside the
  bulwark's end);
- her breadth's rail half-breadth taken from the traced frame's head, the one measure.

Her design's **"lateens" group comes out of her file** until A1b. Truth 7-625 holds the
standing book's sail families (`freesail/standing/book.py`, not mine) to the files' one-word
groups, "a new one is added on purpose", and the group serves A1b's orders alone.

**Her own `hands:` taken out** (b4e814c): see §6, question 4.

## 9. Each test set, and the base comparison

All from the repository's root:

```
python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup"
```

**The base, the fast tier whole on f6f26f8a**, in a clean worktree. It ran in six chunks, each
with its own `--junitxml`, so that none passed the container's two-hour limit for a background
run: `tests/test_known_truths.py` in three parts by test function, and the other 182 files in
three. **8,471 passed, 8 skipped and 1 xfailed: 8,480 tests, none failed.** A first base run
whole was stopped at the limit, a third of the way through.

**The final, the fast tier whole on ecf6180**, the same six chunks with `tests/test_tartane.py`
added to the last. **8,644 tests: 8,591 passed, 9 skipped and xfailed (the base's own), and 44
failed.** Compared test by test (the two junit sets, by node id):
- **no test of the base changed its outcome**;
- **2 tests are the base's only**, each a pin renamed and restated (§8):
  `test_probes_90::test_the_lateens_cut_is_a_docstring_alone_until_the_tartanes_builder_fills_it`
  and `test_schooner_mast::test_the_guard_reads_eighteen_files_...`;
- **166 tests are new**: her own 23 in `tests/test_tartane.py` (the lateen cut's eight, her
  files' thirteen, truths 7-681 and 7-688) and 143 file-parametrised cases of the suite on her
  two files. 122 of the 166 pass; the 44 that fail are all `tests/test_view_geometry.py`'s on
  her files (below);
- **no new test takes 5 s or more** (the slow tier's threshold): the longest, truth 7-688, takes
  2.5 s, so `tests/conftest.py`'s `SLOW_TESTS` wants no entry of hers.

**The run before it, on b4e814c**, failed 53. The 44 below, and five tests of the base:
- truths 7-625, 7-700 and 7-701 and the *Neufchatel*'s row test, each mended or moved in
  ecf6180 (§8);
- truth 7-284, the pace of the tide's blend: 0.0101 s against 1.25 × 0.0077. It is a timing
  measure, failed under the chunk's load, passes alone twice and passed in the run on ecf6180,
  and reads nothing of hers.

**The slow tier of her files**: `--slow tests/test_tartane.py tests/test_probes_90.py`, 113
passed in 5.9 s. Neither file has a test in the slow tier. (This run left out the four
anchorage cases on her ship files in `tests/test_take_up_at_anchor.py`. §10 runs them.)

**The targeted runs on the way** (no junit kept for the comparison):
- the file-iterating files on 0dbd4fc: 1,562 passed and the base's xfail; 2 failed, both mended
  in b4e814c (the pair check; her `hands:`);
- each moved pin's file after its move.

**At each step's end** (the plan's §7.3):
- `python tools/gen_ships.py <scratch>` and a `cmp` of the eighteen committed files, byte for
  byte at every step, her two the only files that changed;
- `load_ship` on both her files;
- `python tools/check_viewer_guns.py` on both, clean (the trader no armament; the coastguard's
  12 guns, 8 in ports and 4 on the rail);
- ruff clean, no Python line over 100, LF only (`git diff | tr -cd '\r' | wc -c` is 0).

**The viewer's 44 cases on her files, as they stood on ecf6180** (`tests/test_view_geometry.py`,
the viewer's file: not edited then, under the stop rule; §10 has them after it was widened to
me). Two of each, except where four:
- **her row in a table of measured figures, or her file in a list of the files without a part**:
  - her round stern with no transom, no lights and no galleries, as the lugger's:
    `test_every_file_draws_a_closed_hull_with_no_nan` (`RIGHTLY_WITHOUT`'s gallery), `test_the_transom_runs_from_the_knuckle_to_the_taffrail`,
    `test_the_transom_stands_at_the_taffrail_and_transom_hb_m_its_foot_rounded_up`,
    `test_the_stern_lights_are_seen_only_from_abaft_the_transom`,
    `test_each_gallery_and_band_of_lights_lies_at_its_place`,
    `test_the_stern_seen_from_abaft_is_painted_after_the_rest_of_the_hull`;
  - her éperon, level and under her rail at the stem, with no jib boom:
    `test_the_bowsprit_stands_from_the_stem_head_its_length_up_to_its_ends_height` (`BOWSPRIT_DRAWN`),
    `test_a_level_bowsprit_is_rooted_at_the_rail_at_the_stem_beside_its_sheets_height` (`LEVEL_ROOT_M`),
    `test_on_a_hull_drawn_from_her_profile_the_yards_hang_from_the_bowsprit_as_it_stands` (the head chain's `jib_boom`);
  - her side's bands: `test_each_tier_of_ports_cut_in_the_side_is_drawn_as_a_band` (`TIERS_IN_THE_SIDE`), `test_a_band_follows_the_drawn_side_between_its_two_heights` (`CHORD_OFF_THE_SIDE_M`);
  - no boom: `test_every_boom_on_a_drawn_hull_is_topped_up_to_clear_her_taffrail` and
    `test_every_other_gaff_sail_keeps_the_foot_and_the_bundle_it_was_drawn_with` (`NO_BOOM`);
  - her lines on the rail: `test_the_lines_come_down_on_the_rail_as_the_game_serves_her`
    (`LINES_ON_THE_RAIL`'s and its kin's rows by file);
- **the viewer's drawing of a whole lateen with its cut**, which no committed file carried
  before (V1; her design's §10):
  - her great lateen's one sheet, its lead from the clew at the main's foot:
    `test_each_line_that_comes_down_ends_on_her_drawn_rail` (four),
    `test_a_stay_to_the_stem_lands_on_the_stem_head_and_its_sails_foot_stands_over_the_rail` (four),
    `test_with_no_profile_the_lines_come_down_as_before` (four);
  - the fixed frame across states, her great lateen's peak high over the stern:
    `test_the_frame_is_unmoved_across_states_and_no_figure_lacks_a_number` (`OVER_THE_FRAME`) and
    `test_the_head_and_the_galleries_stay_inside_the_fixed_frame_across_states`.


## 10. The viewer's cases, after the widening (the coordinating session's message; the lead's nudge 32, item 1)

`tests/test_view_geometry.py` was widened to me for her rows, "as every hull's builder must at
her file". Commit b33adfd. Of the 44 cases that failed on her files:
- **16 now pass**;
- **12 are no longer run on her files**, because her named rows (below) say she rightly has
  none of the part they test: her transom, her galleries and lights, her stern's layer, and the
  yards under a jib-boom;
- **16 remain**, each the viewer's.

Two cases that passed before are also no longer run on her: those of
`test_the_stern_stays_under_a_rig_figure_abaft_and_nearer`. They follow from the stern row by
the file's own derivation. `STERN_LAYERED` takes a file with a transom or lights, and she has
neither, as the lugger has neither.

**(a) Her rows**, each measured by the file's own probes on her files:

| Table | Her row |
|---|---|
| `BOWSPRIT_DRAWN` | (0.902, 0.0), each file |
| `LEVEL_ROOT_M` | (3.67, 3.67, 2.85): the root drawn at her bow rail at the stem, the stem head by the rule, and her plate's beak level at 2.85 m (Pages §5.4) |
| `TIERS_IN_THE_SIDE` | the trader none; the guarda-costa `{"upper"}` |
| `CHORD_OFF_THE_SIDE_M` | 0.032, each file |
| `LINES_ON_THE_RAIL` | the jib's two sheets and the two lateens' one sheet each |
| `STEM_TACKED` | none: her jib and storm jib are cut from her file's corners, as the 64's are |

**(b) The parts she has none of, as named rows with their reasons:**
- `SHARP_STERNED`, her two files: Chapman's plate draws a sharp stern, the planking closing on a
  raked post, with no transom, counter, gallery or light (Pages §5.5). Her files join
  `RIGHTLY_WITHOUT`'s gallery, light and transom rows, and the transom's case keeps them out as
  it keeps the lugger and the bilander. The trader alone joins its band row: she files no ports.
- `NO_BOOM`: her two files (no part of hers is on a boom).
- The yards under the bowsprit: her two files kept out beside the cutter, the lugger and the
  smack. Her éperon carries the berthelot and no jib-boom (her design's §4.3).

**The throwaway check.** I made a copy of her file under a name no row names
(`data/ships/zz-forgetful.yaml`, never committed, and deleted after the run). Its run was
`tests/test_view_geometry.py -k forgetful`: **22 failed and 31 passed**. Those 22 are the same 22 cases
each of her files failed before her rows, the stern's, the boom's and the jib-boom's among them.
Nothing passes for a hull that merely leaves a part out, and nothing was invented for her.

**Found and mended in her own file:** her storm jib had no corners. The viewer therefore cut it
on her jib's stay, which it lands on her stem head, and its tack stood 0.53 m off her side. It now
files its corners, two-thirds of the jib cut alike about the jib's tack at the berthelot's end
(Steel 1794 p. 190). This mend passes the four cases of
`test_a_stay_to_the_stem_lands_on_the_stem_head_and_its_sails_foot_stands_over_the_rail`, which
§9 had put under V1. They were mine, not the viewer's. Nothing else of her files moved, and the
eighteen are byte for byte.

**(c) The 16 that remain, and why** (exactly these; none edited, none loosened):

| Case (each on both her files) | Cases | Why |
|---|---|---|
| `test_each_line_that_comes_down_ends_on_her_drawn_rail` (both tacks) | 4 | the whole lateen's sheet: drawn as a standing lug's, a metre abaft the clew, where the case's rule for a lateen is two. **V1** |
| `test_with_no_profile_the_lines_come_down_as_before` (both tacks) | 4 | the same sheet, with no profile. **V1** |
| `test_the_lines_come_down_on_the_rail_as_the_game_serves_her` | 2 | the same sheet, as served. **V1** |
| `test_the_frame_is_unmoved_across_states_and_no_figure_lacks_a_number` | 2 | dressed, her great yard's penne stands 0.15 m over the fixed frame. The lugger's lugs, drawn by the same cut, are `OVER_THE_FRAME`; how the frame holds a whole lateen's yard is **V1**'s |
| `test_the_head_and_the_galleries_stay_inside_the_fixed_frame_across_states` | 2 | furled, the viewer lays her yard and sail on deck as a lowered lug's, so her bounds move from furled to set. A whole lateen's yard stays aloft furled (her design's §5.4 item 7). **V1** |
| `test_a_level_bowsprit_is_rooted_at_the_rail_at_the_stem_beside_its_sheets_height` | 2 | her beak runs level **under** her bow rail: the plate's 2.85 m against the rule's root, 3.67 m at the rail, 0.82 m over the case's 0.15. **Not V1**: the viewer's rule for a level spar, which roots every one at the rail at the stem. Her row records the figures; I did not touch the rule |

Two figures of the drawing beside them, for the viewer's eye:
- the stay her jib sets on is drawn to her stem head, while her jib is drawn from its corners,
  its tack 3.41 m farther out at the berthelot's end;
- her topsail's sheets are drawn to the tréou's yard's arms in plain sail, where her design has
  no yard crossed under the topsail until the tréou is set (decision 9).

**The tests, on b33adfd** (the same six chunks and command as §9's):
- **The fast tier whole: 8,630 tests. 8,605 passed, 9 skipped and xfailed (the base's own),
  and 16 failed.** Compared test by test with the base on f6f26f8a:
  - **no test of the base changed its outcome**;
  - the same 2 tests are the base's only (§9);
  - 152 tests are new, and the 16 that fail are exactly the 16 of (c);
  - no new test takes 5 s or more.
- **Against the run on ecf6180:**
  - 16 cases went from failed to passed;
  - 14 left her parametrisation: the 12 above, and the 2 stern-layer cases that passed;
  - nothing else changed.
- **The slow tier of her files:** `--slow tests/test_tartane.py tests/test_probes_90.py` and
  `test_take_up_at_anchor.py`'s `test_a_ship_taken_up_asleep_at_her_anchor_is_laid_at_it_on_every_hull`
  on her two files, **117 passed**. **A correction to §9:** its slow-tier run left out those
  four anchorage cases. They are the only slow cases on her ship files, found by collecting
  `--slow -m slow` (587 tests) and searching the node ids. The other 113 are §9's.
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty files byte for byte as committed;
  - since f6f26f8a, only her two ship files have changed;
  - `load_ship` and `check_viewer_guns` are clean on both her files;
  - ruff is clean, LF only, and no Python line is over 100 characters.

## 11. The lead's nudge 35: authorship and the Harbour

**Authorship.** Step 1's commit, bfec7fa, keeps the author I set by hand (§1). It was not
rewritten and nothing was forced. No later commit sets its author, and none will.

**The Harbour.** My tests do not patch a loader or count loads, and none builds a Harbour:
- `tests/test_tartane.py` runs the generator in a subprocess and imports her module by path;
- its `load_ship` calls only read her two files;
- my other edits to tests are rows in tables and lists.

**The harbour and browser tests on a tree with her files.** None failed in any run:
- the fast tier's 43 (`tests/test_harbour.py` and `tests/test_browser_probe.py`) passed in the
  base and in each of my runs: on b4e814c, on ecf6180 and on b33adfd, and in the targeted run
  of the file-iterating files;
- the slow tier's 18 harbour, browser and Harbour-truth cases, collected by name from
  `--slow -m slow`, were run on 675fd50 and then on the base f6f26f8a in a scratch worktree.
  **18 passed on each.**

## 12. The lead's nudge 38: her watch by night and her names

The lead ruled questions 2 to 10 at nudge 38, in the note at the end of
`docs/dev/M7-WorkPackages.md` on the trunk at 8a78bd2a, which I read whole. Two were for me to
build: question 4, her watch by night, and question 6, her names. The rest are settled or noted
there, and nothing of them is mine to change. I merged nothing; the tree is mine as it was.

| What | Commit | Files |
|---|---|---|
| Question 6, her names | `07aed62807521f61749c169e4df57b3fec6f7c73` | `tools/ships/tartane.py`; `data/ships/tartane.yaml` (generated); `data/people/tartane.yaml` (its header); `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| Question 4, truth 7-695 | `8998c087f23f4cd2cf3b5e195c17962ec746684f` | `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

Each commit's author is as the cloud gives it, and neither has a trailer.

### 12.1 Question 6: the trader's names from the `french` list

The trader *Saint-Pierre* now takes the `french` list, her design's default (§6.4), and the
guarda-costa *San Pedro* keeps the `spanish`. Her module gives each role its list, and the
generator (`python tools/gen_ships.py`) wrote the files. `data/ships/tartane.yaml` moves in two
lines, its names line and that line's note. The other nineteen files are byte for byte (`cmp`),
the guarda-costa's among them.

**Passing on 07aed62:** truth 7-680, the names' guard (`test_every_names_list_has_its_nation`)
and her own tests, 27 passed together. A new case holds the ruling's purpose. With no nation
given, the trader reads as France's and the guarda-costa as Spain's, and every sailor's names
come from their file's list.

**Two things found, recorded, and not mine to change:**
- The muster writes every list's given names with an English muster book's short forms
  (`freesail/crew/muster.py`, `GIVEN_ABBREVIATIONS`). So the `french` list's Charles becomes
  "Chas.": her first muster at seed 7 has a Chas. Lecoq. The lugger's French list meets the same.
  My case compares names as the muster writes them, through its own `abbreviate`.
- The `french` list's names are of Brittany and Normandy (Kerjean, Kervella, Gosselin): the
  lugger's list, not Provence's.

### 12.2 Question 4: her watch by night, truth 7-695

**The number.** 7-681 to 7-689 are T-1 to T-9's, each written or waiting, so none is free. The
truth takes **7-695 from the spare** (the plan's table on `…/pkg-90`: 7-695 to 7-699). No
branch of package 90 and not the trunk uses it.

**Measured** as truth 7-704 measures the merchant brig: the trader off the Lizard at 02:00, seed
7, a westerly of 14 kn. Her bill draws four able seamen to the starboard watch, and two and the
boy to the larboard. Her design's §6.1 gives "watches of three seamen (four with the boy)", so
the counts on deck are its counts. Heaving to and filling away want twelve by their files,
clamped to the eight her company can give: the seven of the watches and the cook. A watch under
half of that calls all hands (`too_few: all hands`, package 119).

| Her `hands:` | The starboard's four | The larboard's three |
|---|---|---|
| none, as filed | begins each itself, short, 4 of 8, and no one is called: hove to in 103 s (104 by the standing order), filled away in 181 (182) | **all hands called** once for each: hove to in 76 s (77) and piped down; filled away in 181 (182), the watch below up at 90, and piped down |
| the bilander's six (0dbd4fc; taken out at b4e814c), measured on this tree | begins each itself, short, and no one is called: hove to in 82 s (83), filled away in 181 (182) | begins each itself, short, and no one is called: hove to in 112 s (113), filled away in 181 (182) |

Nothing waits and nothing fails either way. **The six are not put back:** they would have no one
call all hands, which the truth asks for. **Her own is none,** the file's twelve under package
119, as she stood. The pin in `tests/test_mends_75.py` that holds the section to the bilander is
untouched, since nothing of hers needs it moved.

**Truth 7-695** holds both watches as measured, on 8998c08:
- the larboard's three: by order and by a standing order (to lie to over ten knots, then to fill
  away under eight, the wind falling to six), all hands are called once for each, she is hove to
  and filled away, and the hands are piped down with the larboard watch on deck;
- the starboard's four: half of eight, so not too few. The watch begins each itself, short, four
  of eight, and nobody is called or piped down.

It takes 12.4 s, over the slow tier's threshold of 5 s, as 7-703 (15.8 s) and 7-704 (15.7 s)
do. `tests/conftest.py`'s `SLOW_TESTS` is not mine, so it runs in the fast tier beside them.

**For the lead: the starboard's four.** The ruling has all hands called for "a watch of hers". On
her larboard watch they are; on her starboard they are not, because four is half her clamped
eight and the engine calls all hands only under half (`hands.too_few_on_deck`). No figure a ship
file gives can change it, because her company's clamp holds the want at eight. Whether a watch
at exactly half should call all hands for a manoeuvre is the engine's rule, not hers.

**Recorded, not asserted: filled away, she is not under way.** By the player's order, the wind
at 14 kn, she lies 20 to 45 degrees off the wind after "Filled away ... steering SSW (202°)".
She wanders between 226 and 250 degrees at 0.8 to 1.3 kn for the thirty minutes traced. By the
standing order, the wind fallen to six, she makes 0.38 kn at 900 s. The merchant brig in the same
world steadies on 202.5 at 4.17 kn within 300 s.
- **The cause:** her heave-to hauls up her topsail as a course ("Hauled up the courses.", read on
  this tree), and filling away does not set it again. Left under her two lateens and her jib,
  she cannot bear away. The same happens with all hands up first, and with `steer 202` given
  again.
- **With `set the main topsail`** after filling away, she steadies on 202 to 203 degrees at
  3.77 kn by 800 s after the order.

It is the engine's reading of her topsail, which A5 changes, so her truth asserts no speed.
7-704's last clause ("and under way") waits on A5 for her.

**One more found:** my complement words say "six able seamen in two watches of three". The bill
draws four able seamen to the starboard and two with the boy to the larboard. At seed 7 it deals
each station's hands alternately from the starboard: her forecastle's three, and her
afterguard's four with the boy among them. The counts on deck are her design's either way, and
the truth reads them, so I have not moved her stations. Recorded for the lead. (The lead's
nudge 41 had it mended, and §13 has the mend. The watches are the muster's rule 3, not the
seed's: every seed deals them so.)

### 12.3 What moved, old beside new

- **Her trader's file**, `data/ships/tartane.yaml`: `names: spanish` becomes `names: french`, with
  its note. Nothing else of the twenty files moved.
- **The names pin** in `tests/test_tartane.py`:
  `test_her_companies_ten_and_thirty_four_with_spanish_names` becomes
  `test_her_companies_ten_and_thirty_four_the_trader_french_the_guarda_costa_spanish`. Old
  (71dd278): both `spanish`. New: `("french", "spanish")`.
- **New:** `test_each_of_her_files_reads_as_its_lists_nation_with_no_nation_given` (two cases),
  and truth 7-695.
- **Her people file's header** names the `french` list.
- **TuningNotes**, her section: the nudge 38 measurements above. I also corrected a count of mine
  there: the great lateen's sheet accounts for 10 of the viewer's 16 remaining cases, not 12.

### 12.4 The tests, on 8998c08

- **The fast tier whole** ran in the same six chunks as §9 and §10. I compared it test by test
  with the run on b33adfd, the base on the same tree: between b33adfd and 71dd278 only this
  report changed, and I merged nothing.
  - **8,633 tests: 8,608 passed, 16 failed, 9 skipped and xfailed.** On b33adfd: 8,630 tests,
    8,605 passed, the same 16 failed and the same 9 skipped and xfailed.
  - **No test of the base changed its outcome.** The only differences:
    - the old names pin is gone (it passed on b33adfd);
    - four tests are new, all passing: the renamed pin, the two nation cases and truth 7-695.
  - **The 16 that fail are §10's 16 viewer cases**, the same node ids in both runs.
- **The harbour and browser tests (nudge 35):** none failed.
  - The fast tier's 43 passed in both runs.
  - The slow tier's 18, the list §11 ran, passed on 8998c08.
- **The slow tier of her files:**
  - `--slow tests/test_tartane.py tests/test_probes_90.py`: **116 passed**, §9's 113 and the
    three new tests;
  - her four anchorage cases (§10) passed, so **120 in all**.
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty files byte for byte as committed;
  - ruff is clean;
  - every file is LF only;
  - no added Python line is over 100 characters;
  - no added line names a model or its maker.

**A correction to §6.** Its answer to question 1, as committed at 71dd278, wrote the package's
branch in full. It now reads `…/pkg-90`, as §1 writes it, so that no line names a model's maker.

## 13. The lead's nudge 41: her bill mended to her design

The lead answered §12 at nudge 41, in the note at the end of `docs/dev/M7-WorkPackages.md` on the
trunk at bb66331a, which I read whole. One point was mine to build, point 3: her complement's
words must say what her bill draws, for a player reads the muster.
- **Point 1**, the starboard's four: it stays as the engine has it, one rule for every ship.
- **Point 2**, filled away and not under way: it is owed later. When A5 and her files are together
  on `…/pkg-90`, truth 7-695 takes 7-704's "and under way" clause, measured, and this report gives
  the figure.
- **Recorded by the lead, not mine:** the muster's short forms on French names, and the Breton
  and Norman `french` list.

The note also asks for the trunk to be merged before the next hash. That merge is the coordinating
session's, into `…/pkg-90`, and my brief lets me merge only that branch; its message says I need
not have it for this. I merged nothing, so the tree is mine as it was.

| What | Commit | Files |
|---|---|---|
| Point 3, her bill mended to her design | `3a5c96bbf952358403bdef2dea57f1327ae688e1` | `tools/ships/tartane.py`; `data/ships/tartane.yaml` (generated); `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

Its author is as the cloud gives it, and it has no trailer.

### 13.1 Which, and why: the bill mended to her design

- **The design is what is meant.** Her design's §6.1 says it twice: six seamen, "able ..., three
  a watch", and "her watches of three seamen (four with the boy) and an officer". My complement's
  words said the same. The bill did not, because of my stations.
- **The cause was my stations, not the words.** The design gives no split of her seamen and the
  boy between the forecastle and the afterguard; three and four were my judgement. The muster
  watches each station's hands alternately, and the odd hands of odd stations go by turns, the
  first to the starboard (`freesail/crew/muster.py`, rule 3). So the forecastle's three went
  starboard, larboard, starboard. The afterguard's four, the boy last, went starboard, larboard,
  starboard, larboard. The starboard had four able seamen and the larboard two with the boy.
- **The mend: her stations four and three.** The forecastle's four go two a watch. The
  afterguard's two able seamen go one a watch, and its odd hand, the boy, goes to the starboard.
  Each watch has three able seamen, and the starboard has the boy as well.
- **Why four forward and not two:** two at the forecastle and five aft would give the same
  watches, by number. Her forecastle's words carry the most gear: the jib, the anchors, and the
  great lateen's car and both ourses, the car tacked at the stem. The afterguard keeps the
  sheets, the mizen and the helm. That is JUDGEMENT.
- **The words** now name the boy's watch: "six able seamen in two watches of three, a boy in the
  starboard watch, and a cook". The afterguard's line says how the muster watches them.
- **The generator** wrote the file. `data/ships/tartane.yaml` moves in its complement's note and
  its two stations with their notes. The other nineteen files are byte for byte (`cmp`), the
  guarda-costa's among them.

### 13.2 What moved, old beside new

**Her bill** (old on 8998c08). Each number keeps its name and its skills, which the muster draws
in the books' order. Only s006 to s009 change station or watch.

| | Old: forecastle 3, afterguard 4 | New: forecastle 4, afterguard 3 |
|---|---|---|
| The starboard watch | s003, s005 (forecastle), s006, s008 (afterguard): four able | s003, s005 (forecastle), s007 (afterguard), able, and s009, the boy |
| The larboard watch | s004 (forecastle), s007 (afterguard), able, and s009, the boy | s004, s006 (forecastle), s008 (afterguard): three able |
| Her complement's words | "six able seamen in two watches of three, a boy and a cook" | "six able seamen in two watches of three, a boy in the starboard watch, and a cook" |

**Truth 7-695: its counts held.** The starboard has four on deck and the larboard three, as
before, so its assertions stand unchanged. Only its docstring is restated, for the watches'
new make-up. Its figures (the standing order's in brackets):

| | Old | New |
|---|---|---|
| The starboard's four, short, no call: hove to; filled away | 103 s (104); 181 (182) | 110 s (111); 181 (182) |
| The larboard's three, all hands called: hove to; filled away, all hands up | 76 s (77); 181 (182), up at 90 (91) | the same |
| With the bilander's six, no call on either: the starboard hove to; the larboard | 82 s (83); 112 (113) | 87 s (88); 103 (104) |

The calls do not move. The larboard calls all hands for each and is piped down, and the
starboard calls no one. With the six neither does, so the six stay out. The starboard heaves to
7 s slower, the boy in place of an able seaman.

**A new test:** `test_her_trader_is_watched_three_able_seamen_a_side_the_boy_to_the_starboard`.
It holds her stations at four and three, three able seamen a watch, the boy in the afterguard
and the starboard watch, and her file's words saying so.

**Her other figures**, in §3's harness, each old one measured again on 8998c08 (they are §3's as
reported):
- her polar, truth 7-688's 4.69, 4.35 and 4.86 kn, and her speeds 67.5 and 90 degrees off (4.65
  and 5.80 kn): unchanged. Her helm 67.5 degrees off moves from +0.25 to +0.27 degrees;
- `heave to` from 292.5: hove to in 145 s, now 144; 49.9 degrees off at 0.80 kn at +300 s, now
  49.8 at 0.79; 48.8 at 0.82 at +600 s, now 48.5 at 0.80;
- `tack ship` from 290, 292.5 and 295: 165, 393 and 394 s, now 156, 393 and 394. To windward in
  fifteen minutes: 621, 126 and 50 m, now 625, 130 and 32;
- `wear ship` from the same: 585, 734 and 486 s, now 571, **not worn**, and 482. To windward:
  -21, -149 and 63 m, now -7, -591 and 68;
- the topsail set again after filling away, the larboard by night: 3.57 kn at 600 s, now 3.63;
  3.77 at 800 s, unchanged.

**For the lead: her wear from 292.5 degrees.** On the new bill she no longer comes round from
292.5. "Could not wear: she would not come round." comes at 901 s, and she is left 43 degrees off
at 0.7 kn, her helm hunting. Traced, the two wears run alike to a tenth of a degree for 180 s and
part after 500 s. The bill tips her over §3's knife's edge, as the headings between show:

| From | 291.25 | 292 | 292.5 | 293 | 293.75 |
|---|---|---|---|---|---|
| Old | 640 s | 647 | 734 | 715 | not worn (901) |
| New | 598 s | 643 | not worn (901) | not worn (901) | 474 |

Each bill has a heading in that quarter point from which she will not wear. A1a to A1d change her
going about wholly, so this is recorded, not tuned. No test reads her wear: T-3 waits on them.

### 13.3 The tests, on 3a5c96b

- **The fast tier whole** ran in the same six chunks as §12.4. I compared it test by test with
  §12.4's run on 8998c08, the base on the same tree: between 8998c08 and bdd2227 only this
  report changed, and I merged nothing.
  - **8,634 tests: 8,609 passed, 16 failed, 9 skipped and xfailed.** On 8998c08: 8,633 tests,
    8,608 passed, the same 16 failed and the same 9 skipped and xfailed.
  - **No test of the base changed its outcome.** The only difference is the new test of §13.2,
    which passes. Truth 7-695 passes with its counts held, and truth 7-700, each ship file's two
    watches and each station's share equal or one apart, passes on her new stations.
  - **The 16 that fail are §10's 16 viewer cases**, the same node ids in both runs.
- **The harbour and browser tests (nudge 35):** none failed.
  - The fast tier's 43 (`tests/test_harbour.py` and `tests/test_browser_probe.py`) passed in
    both runs.
  - The slow tier's 18, the list §11 ran, passed on 3a5c96b.
- **The slow tier of her files:**
  - `--slow tests/test_tartane.py tests/test_probes_90.py`: **117 passed**, §12.4's 116 and the
    new test;
  - her four anchorage cases (§10) passed, so **121 in all**.
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty files byte for byte as committed;
  - ruff is clean;
  - every file is LF only;
  - no added Python line is over 100 characters;
  - no added line names a model or its maker.

## 14. The owner's note on her topsail, and the lead's nudge 42, point 5

The owner looked at her on b9ebd761 and saw her topsail's loose foot trimmed to the wind,
askew of its yard. The lead's nudge 42, point 5, in the note at the end of
`docs/dev/M7-WorkPackages.md` on the trunk at 11c7e67e, which I read whole: her design's
decision 9 is the answer at the cause. In plain sail the tréou's yard is on deck with its sail,
sent down as the game already sends a yard down, and goes aloft when the tréou is set. Do that
in her file's plain sail and her start, if the engine's sent-down yard serves her set flying. If
it does not, say what it lacks before building anything in the engine. The check for her final
version is her loose foot square with its own yard.

**In short: her file already does it, the engine serves it, and the askew foot is the viewer's.**
Nothing in the tree is changed for this. The mend is one condition in `client/projection.js`,
which is not mine, so I stopped there under the stop rule.

### 14.1 Her file and the engine: decision 9 as built

Her tréou has been `flying: true` since step 2 (0dbd4fc), and it is in neither her plain sail
nor her start. The engine's sail set flying (package 57, the lug topsails and the royals of
1794) is decision 9's way:
- furled, it is on deck with its yard ("sent down");
- `set` sways the yard up from the deck with the sail bent (`data/evolutions/set_flying.yaml`);
- `take in` sends it down whole.

Measured at seed 7, 12 kn, all hands, by the game's own orders:

| Her state | The tréou | Its yard |
|---|---|---|
| her start | furled, sent down | on deck |
| plain sail, by the wind and before it | furled, sent down | on deck |
| `set the treou` | "Swayed up the square sail's yard from the deck with the sail bent." at +85 s; "Set the square sail, flying." at +129 s | aloft at the main's hounds, 8.85 m above her water |
| `take in the treou` | "Took in the square sail; sent down on deck with its yard." at +86 s | on deck |

**The cutter's way does not serve her.** That is the yard's own `sent_down`, as the topgallant
yards are sent down:
- no ship file can start a spar sent down (`SparSpec` has no such key);
- the send-down and the sway-up go by a class of mast (`topgallant_mast`). Hers is a pole main
  of class `mast`, so the class would take every yard on both her masts;
- `set` refuses a sail whose yard is sent down, so the tréou would want a sway-up first. That is
  not set flying.

### 14.2 Where the foot goes askew: the viewer's `squareCut`

`squareCut` hangs a square sail's clews at the arms of the yard below it, by the file's heights.
It skips that yard only when the spar's own state is `sent_down`. A flying yard on deck is served
`sound`, because its sail says it is down. The viewer reads that (`yardOnDeck`) and draws the yard
on deck, fore and aft, 1.44 m above her water and 1.65 m to starboard (`sent_down_flying`).
`squareCut` still takes it as the yard below. So her topsail's clews go to its arms, fore and aft,
raised to the hoist's height.

Her topsail's foot, measured with `buildSkeleton` from the game's snapshot, against her topsail
yard in plan:

| Her state | On the tree | On a scratch copy, the one condition added |
|---|---|---|
| her start; plain sail before the wind; the tréou taken in | **90 degrees askew**: the foot fore and aft from x -2.12 to 9.86 m, 8.85 m above her water, under a yard square at x 4.20 | square with its yard: 9.35 m broad, its clews 8.09 m above her water |
| plain sail by the wind (her topsail yard braced 64 degrees) | **26 degrees askew**: the foot still fore and aft | square with its yard |
| the tréou set | square: the clews at the tréou's yard's arms, 8.85 m | the same |

**What it lacks:** one condition in `squareCut`. A yard on deck with its flying sail
(`B.flyingDown`) should be read as no yard below. Her topsail then hangs from its own yard, 0.9
of it broad and as deep as its area over that breadth, as every square sail with no yard below
does. I measured that on a scratch copy of `client/projection.js` and did not commit it. It is
V2's: "a loose-footed topsail along its own yard wherever the yard below carries no sail".

**Only her two files are touched.** In every ship file, the one square sail over a flying yard
is her topsail, over the tréou's yard, in `tartane.yaml` and `coastguard-tartane.yaml`. The
royals and the lug topsails have no square sail over them, so no other ship's drawing moves.

### 14.3 Found, recorded, not mine

- **The engine braces a flying yard on deck with the rest.** Her tréou's yard was at 58 degrees
  by the wind, and the frigate's main royal yard at 59. The snapshot serves it `sound` and braced,
  as the owner's preview showed (42.2 degrees there). The viewer draws it on deck either way.
- **The trim's words count it.** "Braced two yards to the wind" after the tréou is taken in counts
  the yard on deck. Both are package 57's reading of a yard sent down with its sail, every ship's.

### 14.4 What moved

Nothing. No file of the tree changed for this section, so the §13 figures all stand:
- truth 7-695's counts;
- her figures;
- the twenty ship files, byte for byte from the generator.

13.3's fast tier whole on 3a5c96b is this tree's, since b9ebd76 changed only this report, so I
ran no new tier. When V2's condition is on `…/pkg-90`, her final version's check is a view
case: her topsail's foot square with its own yard at her start, in plain sail, and with the
tréou set and taken in. I will write it then, in the viewer's file as widened to me for her rows
(§10).

## 15. The lead's nudge 88: her topsail's foot and her lateen yard

The lead's nudge 88, point 4, in the note at the end of `docs/dev/M7-WorkPackages.md` on the
trunk at dc7a1f7c, which I read whole. `ship/graph._square_foot_m` overstates a square sail's
foot by twice her deck's height, and the engine mends it in the served step. Mended, her
topsail's foot clears her lateen yard by 0.03 m, not 1.11 m, "no clearance at all by a seaman's
eye". The lead asks whether her ruled figures stand with that clearance, or what her source
gives for the topsail's depth, the pole's head and the lateen yard's hoist. Nothing is built
now. This is the answer, and the mend it asks for is owed with her hash.

**In short: the head and the hoist are her source's, and they stand. The topsail's depth is
mine, with no source behind it, and it does not stand.** Cut to the hounds, its foot comes down
to where the lateen yard is slung.

### 15.1 The clearance as her file cuts it: none

Her module's figures, unrounded, above her water:
- the main's hounds at 8.848 m and her head at 17.293 m;
- the topsail yard at 16.319 m, 3 pieds under the head;
- the topsail cut from its yard down to the hounds, 7.470 m deep;
- the lateen yard slung at the hounds, 8.848 m.

So the foot and the slings are at one height, 0.00 m apart by the cut. The 0.03 m is the file's
rounding: the topsail's centre, 12.584 m, is written 12.6, and the foot doubles that (2 × 0.016).
The doubled deck height comes from the datums: the file's yard heights are above her deck datum
(0.54 m), and the sails' centres are above her water.

**For the engine's step.** A5 classes her topsail as a topsail, not a course, because its foot
stands above the lateen yard (`foot > lat.height_m`). With the arithmetic mended, that holds by
the rounding alone. On the unrounded figures the two are equal, and she would read as a course.
The re-cut in §15.3 takes her off that edge. *(Corrected in §16.4: this is wrong. Her topsail is a
topsail by the tréou's yard below it, and the foot check does not decide it.)*

### 15.2 What her source gives

| Figure | Her file | Her source |
|---|---|---|
| The pole's head | 8.45 m from the hounds to the head: the hounds 8.00 m and the head 16.44 m above her deck at the mast | Forfait 1788 Table II, the *Humble*: the main 59 pieds, its head (*ton*) 26 pieds (8.45 m). Chapman's sheer, measured: the hounds 7.7 to 8.0 m and the head 16.2 to 16.4 m above the deck (Pages §6.4). **Stands** |
| The lateen yard's hoist | at the hounds, the foot of the head | Forfait p. 121: hoisted until its halyard block touches the one aloft, the halyard through the calcet's sheave. Read as the hounds, below the 26-pied head (Tar §2.1, JUDGEMENT on the reading). **Stands as read** |
| The topsail's depth | 7.47 m, from its yard to the hounds | **None.** Forfait gives its yard (32 pieds) and the whole sail with a topgallant (2,237½ square pieds), not the topsail apart. The depth is mine: the cutter's topsail rule (Steel 1794 p. 125), for a topsail sheeted to the square-sail yard below it. I cut it so before decision 9's revision took the tréou's yard down in plain sail, and did not cut it again after. **Does not stand** |

The foot's breadth comes from the same rule: 0.9 of the tréou's yard (11.99 m), a foot spread on
that yard. For a loose foot no source gives it either. V2 draws it 9.35 m, 0.9 of its own yard.

### 15.3 The mend, for the lead to rule (JUDGEMENT)

Cut her loose foot clear above the lateen yard's slings. The table gives her plain sail against
Forfait's 216.0 m² (his whole sail less the topgallant's 20):

| Clearance above the slings | Depth | Foot 0.9 of the tréou's yard: the topsail; her plain sail | Foot 0.9 of its own yard: the topsail; her plain sail |
|---|---|---|---|
| none, as filed | 7.47 m | 76.6 m²; 216.1 m² (+0.0%) | 66.8; 206.3 (-4.5%) |
| 1 pied (0.32 m) | 7.15 m | 73.3; 212.8 (-1.5%) | 63.9; 203.4 (-5.8%) |
| 3 pieds (0.97 m), her topsail yard's own place under the head | 6.50 m | 66.6; 206.1 (-4.6%) | 58.1; 197.6 (-8.5%) |

Every one is inside the ±15% band.

**My pick: 3 pieds, with the foot 0.9 of its own yard.**
- The cut then matches the drawing. V2 takes a loose sail's depth as its area over that foot.
  Its clews then stand 1.26 m above the slings; as filed they hang 0.76 m below them (8.09 m
  above her water, §14.2).
- It keeps her topsail off A5's edge by a margin a seaman would see. *(Corrected in §16.4: there
  is no such edge.)*

It is built with her hash, through `tools/ships/tartane.py` and the generator:
- her topsail's area, centre and note, and her plain sail's check;
- old beside new in `docs/dev/TuningNotes.md`;
- her figures measured again. She sails on her topsail, so her polar and truth 7-688 may move.

### 15.4 Found by the same question: the tréou's yard at the lateen's slings

The tréou's yard is hoisted to the hounds, the cutter's square-sail yard's place, where the lateen
yard is slung. Both are at 8.31 m above her deck datum, 0.00 m apart on the mast. In plain sail
the tréou's yard lies on deck (§14), so nothing meets. Whenever the tréou is set, the two yards
stand at one height on the mast. Its hoist rests on the same reading of Forfait p. 121 and on
the cutter's precedent. Recorded for the lead with the depth.

## 16. The lead's nudge 89: the rulings for her hash, and the preview's finding

The lead's nudge 89, in the note at the end of `docs/dev/M7-WorkPackages.md` on the trunk at
e1cbd452, which I read whole. Three items are for her hash, built when the engine's passes are in.
Nothing is built now. This section answers what is asked of the report, and corrects §15 (§16.4).

### 16.1 Her topsail: 3 pieds clear, the foot 0.9 of its own yard (ruled)

The lead ruled my pick (§15.3). The lead's reasons, to stand beside mine:
- the depth had no source, and was set to meet Forfait's area to the tenth, which proves nothing
  of the cut;
- a loose foot lying at the very height of the slings cannot set;
- the foot by its own yard is the cut of a sail flown when the tréou's yard is not crossed, which
  is most of her days;
- 8.5% under Forfait's 216.0 m² is inside the band. It is said as a departure, with the 1-pied row
  beside it as the cut not taken.

With her hash it is declared as JUDGEMENT in her file's notes, with the head and the hoist as
sourced (Forfait, Table II and p. 121). Her polar and truth 7-688 are measured again where they
move, old beside new.

### 16.2 The tréou's yard and the lateen's slings: what the sources give

**What each source gives:**
- **Forfait p. 121** (read in `docs/references/forfait/`): the great yard is hoisted until its
  halyard block touches the return block at the masthead, or the sheave in the mast itself. A
  lateen's yard, lowered on deck with its sail, leaves only a very short mast standing. The page
  says nothing of the tréou.
- **Lescallier p. 401:** a tartane may go with the wind aft, or with too strong a wind, by rigging
  a square sail called the tréou. He does not say whether the lateen stays.
- **Lescallier p. 395, the galley:** with the wind aft and strong enough, the tréou is rigged on
  the fore mast, another mast than the main's lateen.
- **Forfait p. 124:** the tartanes sent into the Ocean take away the great lateen and set a square
  sail of the same area in its place.

**So no source sets both on her one mast.** They point to the lead's second branch: the great
lateen is taken in for the tréou, as her truth 7-688 already does it.

**The engine keeps a taken-in lateen's yard aloft.** It takes a lateen in by brailing the sail up
to its yard (`data/evolutions/take_in_lateen.yaml`: the yard is not lowered). So, taken in, her
great yard still stands at the slings, at the tréou's yard's height. Lowering it on deck, as p. 121
has a lateen's yard lowered, is engine work that no step has.

**My proposal, both halves, for the lead to rule:**
1. **Her file and her orders say the great lateen is taken in for the tréou.** Her `all sail`
   group holds both today, and would lose the great lateen. The tréou's note says so. Whether `set
   the treou` refuses with the great lateen set, or takes it in first, is the engine's order and
   its words, not mine.
2. **The tréou's yard hoists 1 pied (0.32 m) below the slings, its parrel's room** (JUDGEMENT: the
   two yards' half-diameters, 0.13 and 0.12 m, and the parrel's trucks). Then the two yards never
   stand at one height, as the engine keeps them. The tréou becomes 6.46 m deep instead of 6.78,
   about 77.4 m² instead of 81.3, and truth 7-688's 4.86 kn with it set is measured again.

A5 reads them so on the trunk's code. The tréou's yard is her lowest yard on the main, level 0, her
course (nudge 39's ruling 1), whether it hangs at the slings or below them.

### 16.3 The preview's finding, measured on this tree

**Reproduced.** Her file at 3c584e0f is this tree's. The start is seed 7, wind N at 12 kn, from rest
heading 292:
- **`set plain sail`:** the watch's hands set the sails in turn: the great lateen at 131 s, the
  topsail at 576, the mizen at 707 and the jib at 815. The great lateen luffs her to 59 degrees off.
  Her topsail, its yard square, is taken aback at 592 s.
- **`steer south`:** with her helm hard over she lies between 293 and 305 degrees, making
  **sternway** of 0.5 to 1.3 kn (the preview's half a knot), her helm reversed for it.
- **`wear ship`:** "Stand by to wear ship. Up helm; brace in the after yards.", and at 900 s
  "Could not wear: she would not come round." Her topsail stays aback throughout. The wear braces
  the after yards, and she has none.
- **One difference:** here, `take in the mizen` let her pay off: she was steady on S 433 s after
  the order, at 3.2 kn. In the preview it did not. The harness's wind is steady, and the preview game's may not have
  been (JUDGEMENT on the cause, not measured).

**The cause is her topsail, set aback with its yard square.** Each order tried after `steer south`:

| Order | What she did |
|---|---|
| `brace sharp up on the starboard tack` | filled her topsail; she bore away to S within 120 s, 2.85 kn |
| `trim sails` | the same; 3.25 kn |
| easing the great lateen's sheet alone, 45.6 to 53.0 degrees | did not free her |
| `square the yards` | changed nothing; her yards were square already |

The merchant brig, from the same start with the same orders, has her yards square too. She falls
off while making sail (241 degrees at 360 s), bears away to S in 240 s, and wears.

**From rest by the eight points, today's tree** (the lead's proof's form; the course is the start
heading where that is 67.5 degrees or more off the wind, else 67.5 off on her side):

| From rest | Course | Taken in 20 minutes | Then `wear ship` | Then `tack ship` |
|---|---|---|---|---|
| 000 | 068 | no: topsail aback, sternway 1.4 kn | could not wear | refused: not way enough to stay |
| 045 | 068 | no: aback, sternway 1.5 kn | could not wear | refused: not way enough |
| 090 | 090 | no: aback, sternway 0.5 kn | could not wear | refused: not way enough |
| 135 | 135 | yes, 4.05 kn | wore in 269 s | missed stays |
| 180 | 180 | yes, 3.78 kn | wore in 224 s | refused: "She is not close-hauled; bring her by the wind before going about." |
| 225 | 225 | yes, 4.05 kn | wore in 269 s | missed stays |
| 270 | 270 | no: aback, sternway 0.5 kn | could not wear | refused: not way enough |
| 315 | 292 | no: aback, sternway 1.5 kn | could not wear | refused: not way enough |

On today's tree, plain sail and a course cannot get her under way from rest on five of the eight
points. On the three abaft the beam she takes her course and wears. Her tack wants her by the wind
with way on, which those five starts never give her.

**A lever in her file** (tried on a scratch copy, not committed). Her `plain sail` group set in the
order jib, topsail, great lateen, mizen, as a seaman casts her head with the headsail and the square
sail before the lateens (JUDGEMENT):
- from 090 and 270 she takes her course at 2.79 kn, and wears in 315 s;
- from 000 she falls off at 1.3 kn, not aback, and wears in 357 s;
- from 045 and 315, close-hauled courses, the topsail still sets aback.

**The rest is the engine's.** No ship braces a square yard for a close-hauled course from rest on
`set plain sail` and a course alone. The merchant brig from 000, 045 and 315 is 34 to 62 degrees off
her course after 20 minutes at 1 to 1.7 kn, though she keeps headway and wears. So her proof runs
on the trunk that holds the engine's steps (A1a to A1d, A5, A6), as the lead rules, with her hash
and with the lever above for the lead to rule. I will say there what remains.

### 16.4 A correction to §15

§15.1 says A5 classes her topsail as a topsail because its foot stands above the lateen yard, so
that with the arithmetic mended it holds by rounding alone. §15.3 gives "off A5's edge" as a reason
for my pick. **Both are wrong.**

I probed it on the trunk at e1cbd452, in a scratch worktree with her file copied in, nothing
committed:
- **Her topsail is level 1 because her tréou's yard is crossed below it on the same mast** in her
  file. With the lateen yard raised over the topsail's foot, it stays level 1.
- **The foot check is reached only by a yard of level 0.** That is her tréou's yard, which stays 0,
  a course, since the lateen yard is not below it.

So neither of her yards' levels turns on the foot's arithmetic. The re-cut stands on the lead's
reasons and on the drawing's.

## 17. The lead's nudge 90: what it asks of the report now

The lead's nudge 90, in the note at the end of `docs/dev/M7-WorkPackages.md` on the trunk at
c054c307, which I read whole. Everything it rules is for her hash, and is in §6's owed list. Nothing
is built now. It asks three things of the report now, answered in §17.1 to §17.3. §17.4 gives a
first run of the corrected proof on today's tree.

### 17.1 The settee's `yard_lowered`: it cannot serve her as it stands

- **It is a settee's flag alone.** The schema allows `settee` only on a dipping lug with four
  corners, never set flying (`freesail/ship/schema.py`, `_settee`). Her great lateen is a whole
  lateen.
- **The engine sets it only in a manoeuvre's dip** (`SetteeChange.lower`,
  `freesail/evolutions/scripts.py`). It clears it at the hoist, when she heaves to, and when a
  settee is set. No take-in sets it: a settee taken in is clewed up aloft, its yard standing.
- **Only the snapshot and the drawing read it.** `freesail/api/queries.py` serves it while it is
  true, and `client/projection.js` draws a settee's yard on deck then. No windage, strain or refusal
  reads it.

So it could become her flag, a sail's runtime key served only while true, if two things changed:
- the engine let a whole lateen carry it, and her take-in for the tréou set it;
- what a yard on deck needs beyond the drawing were read from it (no windage on the yard; the
  tréou's yard free at the slings).

That is engine work, for the lead's wanted seamanship.

### 17.2 Her plain sail's order: her file can say it

`set plain sail` sets her sails in the order her `plain sail` group lists them, the watch taking
them in turn. Measured from rest at 292, seed 7:

| Her `plain sail` group | Set, in order |
|---|---|
| as committed: great lateen, topsail, mizen, jib | the great lateen at 132 s, the topsail at 583, the mizen at 715, the jib at 814 |
| jib, topsail, great lateen, mizen (a scratch copy) | the jib at 99 s, the topsail at 550, the great lateen at 682, the mizen at 814 |

So it is her module's list, written by the generator. No engine help is needed.

### 17.3 The mizen in the preview: gusts against steady, measured

The start is the preview's: from rest at 292, wind N at 12 kn. `set plain sail` is given at 0 s,
`steer south` at 600 s and `take in the mizen` at 1500 s. In steady wind every seed runs alike:
aback with sternway of 0.7 kn, then within 5 degrees of S at over 2 kn 398 s after the mizen's
order (the helm's "Steady on S" comes at 433 s, §16.3). In the game's default
gusts (`gustiness` and `variability` 0.3):

| Seed | At the mizen's order | Then |
|---|---|---|
| 7 | under way at 4.1 kn, on 274 | not on S 1500 s later |
| 8 | aback, sternway 1.1 kn | on S at +326 s |
| 9 | under way at 4.1 kn, on 082 | not on S 1500 s later |
| 10 | on S already | on S |
| 11 | sternway 1.4 kn | on S at +881 s |
| 12 | aback, sternway 1.2 kn | on S at +431 s |

**The difference is the helm's reading of the course.**
- **In steady wind** from 0, S is dead astern, and the helm bears her away to it ("Helm ordered:
  steer S (180°).").
- **In gusts,** at seed 7 the wind stands about 3 degrees east of north when the order is given. S then
  lies just past her stern, on her other side. The helm reads it as a course "across the wind from
  her head, by the stern": she is braced up and "kept full and by", and a wear is ordered for it.
- **The wear fails for want of way** at 881 s ("She has no way on her to wear: 0.5 kn through the
  water"). Her helm then stays "Steady, full and by", and S is not steered again. So the mizen's
  order changes nothing, because her course is no longer S.

That is the preview's case, at seed 7 as the owner's game was. It is the engine's helm, and it
reaches any ship given a course dead before the wind in a shifting wind. Recorded for the lead.

### 17.4 The corrected proof: a first run on today's tree

This is not her hash's proof: it runs on today's tree, before the re-cut, the tréou's yard and the
engine's tréou order. The orders are as the primer teaches (chapters 4 and 7):
- from rest, `set plain sail` and `steer <course>`;
- at 900 s, with her sails up, the trim for the course's point: `trim for close hauled`, `for the
  wind abeam`, `for the wind large` or `to run`;
- then `wear ship`, or `tack ship`.

The course is the start heading where that is 67.5 degrees or more off the wind, else 67.5 off on
her side. Each case is run in steady wind and in the default gusts:

| | Her file as committed | Her plain sail reordered (a scratch copy) |
|---|---|---|
| Takes her course from rest | on all eight points in both winds, 3.07 to 4.36 kn | on all eight in both, 3.08 to 4.64 kn |
| Wears from it | from all but one; in gusts from 045, close-hauled, "Could not wear: she would not come round." | from all eight in both, in 225 to 602 s |
| Tacks from it | not run | from the five courses by the wind or abeam, in 104 to 173 s; from the three abaft the beam, refused: "She is not close-hauled; bring her by the wind before going about." |

**What it shows:**
- By the primer's orders she gets under way from rest on every point. What left her aback in the
  preview was its two orders without the trim (§16.3), and that is the carried list's (nudge 90,
  3(c)).
- The one wear that fails, her file as committed in gusts close-hauled from 045, is the knife's edge
  of §3 and §13.2. It is measured again with her hash.
- In her hash's proof she lies as near as she will on her close-hauled courses, by her polar, not at
  67.5. From the three courses abaft the beam she is brought by the wind before she tacks, as the
  refusal tells a player.

**The lead's nudge 91** (trunk 9c6a5c3e, read whole): this run is the shape her hash's proof should
have. The helm's lost course (§17.3) is carried as the engine's fault 29, beside 27, and her hash
does not wait on it. `yard_lowered` for a whole lateen is carried as wanted seamanship. The line for
a player, that from rest she wants her trim ordered, stands in "In short" above.

## 18. The engine's steps merged: her keys, her re-cut and her groups (the owed list's first part)

The coordinating session's news of nudge 100: the engine's lateen hulls' list (its third and
fourth passes) is on the trunk at d8031973 and on `…/pkg-90` at 8a27d9b1, and I may begin her owed
list. I merged `…/pkg-90` at 8a27d9b1 into her branch, and built every part that does not wait on
the served step. The tréou's order, and her proof from rest, wait on it. The lead's nudges 43, 44,
45 and 88 to 90 are the rulings built here, each read whole on the trunk.

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at 8a27d9b1 | `f0d785d` | the conflicts' seven files (below) |
| her keys, her re-cut and her groups, the towing items, the pins | `0eb14fe` | `tools/ships/tartane.py`; her two ship files (generated); `tests/test_tartane.py`; the pins (§18.3); `freesail/world/movement.py` and `freesail/evolutions/action_scripts.py` (nudge 44's points 1 and 3); `docs/design/Design-Ship-Tartane.md` (one line, nudge 45); `docs/dev/TuningNotes.md` |
| her topsail's sheets on the rail, and the counts that grow by her files (§18.3) | `1908b66` | `tests/test_view_geometry.py` (her rows, widened to me, §10); `tests/test_diana.py`; `tests/test_the_ship_herself.py`; `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

Each commit's author is as the cloud gives it, and none has a trailer. A first attempt to commit
and push the merge in one command was refused by this session's permission check. I then
committed it, and pushed it alone, to my branch.

**Withdrawn by the lead's nudge 104, item 7 (§19.3): a branch's name names no model.** As written:
**A fault of mine, found by my own check at this step's end:** the merge's message writes the
package's branch in full, where this report writes `…/pkg-90`, so that its first word names a
model. The owner's rule is that no commit message does. It is pushed, and mending it would mean
rewriting my branch's history, which the brief forbids, so it stands, and I record it here. My
other commits' messages and every line added since the merge are clean. Every later merge's
message will write the branch as `…/pkg-90`.

**The merge.** The Diana's file had joined on `…/pkg-90`, so the conflicts were rows both sides
added and counts both moved:
- the Diana's beside hers in `freesail/world/ships.py`'s descriptions, the lee ports
  (`tests/test_lee_ports.py`), the roles (`tests/test_neufchatel.py`) and the viewer's tables
  (`tests/test_view_geometry.py`);
- the muster truths 7-700 and 7-701 (`tests/test_known_truths.py`): her two files joined the
  Diana's in the table of files made after package 119, with their watches, 4 and 3, 15 and 14;
- twenty-one ship files (`tests/test_schooner_mast.py`'s guard, renamed from "twenty" to
  "twenty-one") and eleven armed (truth 7-190);
- `docs/dev/TuningNotes.md` keeps both sides' sections, hers last.

### 18.1 Her keys

Through her module and the generator, the other nineteen files byte for byte:
- **`dipping: true`** on her great lateen, her mizen and her bouffette (A1a): each set to leeward
  and shifted round its mast by itself.
- **`helm: tiller`** (A3). Its note cites Chapman 1768 Pl. LXII No. 16's short spar from the rudder
  head, read as a tiller (Pages §7; JUDGEMENT on the reading).
- **Her boat `towed: true`**, on the house's 16-ft yawl's file (A4), as A4's probe was measured.
  The generator's boats take no `towed` key, so her module sets it on her one boat. Her boat's note
  says what the lead's nudge 45 (a) asks: no order veers her long or hoists her in on passage, and
  she drags as the yawl does. One line in her design's open list points at it.

### 18.2 Her re-cut and her groups, as ruled

| What | Old | New |
|---|---|---|
| her topsail | 77 m² (76.6), 7.47 m deep: its foot 0.9 of the tréou's yard, cut to the hounds | 58 m² (58.1), 6.50 m deep: its foot 0.9 of its own yard, 9.35 m, 3 pieds clear of the slings (nudge 89) |
| her tréou's yard | at the hounds, 8.85 m above her water | 1 pied under the slings, 8.52 m (nudge 90) |
| her tréou | 81 m² (81.3), 6.78 m deep | 77 m² (77.4), 6.46 m deep |
| her plain sail | 216.1 m², +0.0% of Forfait's 216.0 | 197.6 m², -8.5%: a departure, inside the band |
| `plain sail` | great lateen, topsail, mizen, jib | jib, topsail, great lateen, mizen (nudge 90, 3(a)) |
| `all sail` | plain sail and the tréou | plain sail; the tréou is set by its own order (nudge 90, 1) |

Each is declared as JUDGEMENT in her file's notes, the head and the hoist as sourced (Forfait,
Table II and p. 121). Her design's "lateens" group stays out: the standing book has no "lateens"
family (truth 7-625), and A1b did not add one.

### 18.3 The pins her files move

Each is a table over every committed file, held both ways, that took her rows. Old beside new is
in TuningNotes:
- `tests/test_probes_90.py`, `KEY_CARRIERS`: `towed` and `dipping` from none to her two files,
  `helm` from six files to eight;
- `tests/test_helm_kind.py`: the tiller files six to eight; the case renamed
  `test_the_tiller_files_steer_by_a_tiller_...` (old `test_six_files_...`); its sources take hers;
- `tests/test_yard_level.py`: her two rows, 103 yards to 107; her topsail 0 to 1, as the smack's;
- `tests/test_pole_mast.py`: `test_the_smacks_main_and_the_tartanes_are_the_committed_poles` (old
  `..._the_one_committed_pole`);
- `tests/test_boat_towed.py`: `test_a_committed_file_is_given_her_boats_drag_only_where_it_tows_her`
  (old `test_no_committed_file_tows_a_boat_...`). The kedge case's filed probe was written as
  `tartane`, so it bound her committed people file by that stem, a fault the merge brought. It is
  now written as `tartane-on-deck`;
- `tests/test_lateen_whole.py`: the committed files with a whole lateen named, hers, by a new guard
  both ways. The three guards of "a ship with no whole lateen" range over the rest, and the sheet
  guard holds her three whole lateens keeping their side;
- `tests/test_tartane.py`: her lateens dipping, her plain sail 216 to 197 m², her topsail 77 to 58,
  her groups.

**Moved after the fast tier on 0eb14fe** (`1908b66`), each measured on her two files and both
tacks:
- `tests/test_view_geometry.py`, `LINES_ON_THE_RAIL`, her row: her topsail's two sheets join it.
  In plain sail her tréou is furled on deck with its yard. Since V2's mend (`!B.flyingDown`) a
  flying yard on deck is no yard below, so her topsail sheets to her rail, as decision 9 has it.
  With her tréou set the sheets end at its yard's arms, as before. Old: to the tréou's yard's
  arms in plain sail too, the figure §10 gave the viewer's eye;
- the same file's pole list (`test_the_yards_drawn_on_a_pole_are_those_the_engine_hands_from_the_yard_below`):
  the smack's alone, now her two files' and the smack's;
- `tests/test_diana.py`'s doubled-article guard, 19 committed files to 21, and
  `tests/test_the_ship_herself.py`'s class words, 14 ships to 16. Hers read "a Provençal tartane
  under a great lateen and a square topsail" and "a Spanish guarda-costa tartane, the same hull as
  the trader".

**§10's 16 viewer cases, with V1 and V2 merged and her keys:** 14 pass, the four lines on the
rail, the four with no profile, the two as served, the two frames and the two head-and-galleries
cases. The 2 that remain are
`test_a_level_bowsprit_is_rooted_at_the_rail_at_the_stem_beside_its_sheets_height` on her two
files. Her beak still lies level under her bow rail, 2.85 m against the rule's root of 3.67 m at
the rail, 0.82 m over the case's 0.15. It is the viewer's rule for a level spar, not V1, as §10
said. Her row records the figures, and I did not touch the rule.

### 18.4 Truth 7-695: its road mended, and "and under way" measured

**The cause.** With A5 her topsail is a topsail, and its yard's brace matters. The truth's old road
set her plain sail by hand on 215, 55 degrees off the wind and nearer than she lies. Her topsail
yard stood square, she was taken aback in 10 s and made sternway, and her heave-to failed: "Could
not heave to: she would not lie to on the starboard tack, the wind on the starboard beam; the
topsail left aback and the helm amidships."

**The new road** uses the game's own orders:
- on SSW, 202, 68 degrees off: `call all hands`, `set plain sail` and `steer 202`;
- `trim sails` at 600 s, and `pipe down` at 900 s, leaving her watch on deck;
- then each road's order.

What the truth asserts holds: the calls, the pipe down, hove to and filled away, nothing waiting or
failing. Two timings change sides of the watch below's coming up:
- the larboard's three heave to at 139 s (140), after the watch below is up at 90 (old 76 s,
  before);
- they fill away at 63 s (55), before the watch below is up (old 181 s, after).

The starboard's four, called by no one, heave to in 110 s (111) and fill away in 91 s (79).

**Nudge 41's point 2, "and under way", measured and not asserted.** At 900 s after filling away
(7-704's clause: over 3 kn by order, over 1.5 kn by the standing order with the wind fallen to 6):

| Her watch | By order | By the standing order |
|---|---|---|
| the starboard | 41.8 degrees off, 0.65 kn of sternway | 67.5 degrees off, 1.72 kn |
| the larboard | 40.2 degrees off, 1.04 kn of sternway | 38.5 degrees off, 0.40 kn of sternway |

She meets it in one road of four. Her topsail is filled now (A5), and she luffs: at low way her
helm does not bear her away against her lateens. `trim sails` 120 s after filling away gets the
larboard by order under way (3.39 kn), and not the other two. **For the lead:** it is the same
family as the preview's, a lateen hull's helm at low way.

### 18.5 The towing items (the lead's nudge 44)

| Point | Where | What it does | Its proof (`tests/test_tartane.py`) |
|---|---|---|---|
| 1 | `world/movement.py`, `_in_the_boat_at_the_side` | `boat.phase not in OUT_PHASES` | off Groix her captain, in her boat hauled alongside, belays her and is on deck again; with the old line, "You are in the boat; you must be aboard and on deck to give an order of the deck." |
| 2 | `combat/hits.py` | built in the lateen hulls' list: "stove by a shot as she tows astern" | — |
| 3 | `evolutions/action_scripts.py`, `_boats_all_astern` | with every boat towing, none on the booms, the boats' share of clearing for action takes no time | clear at 282 s and at quarters at 387, against 351 and 456 for her file with the boat on deck, as before; no other committed file tows |
| 4 | her boat's note; her design's open list | no order veers her long or hoists her in on passage | §18.1 |

### 18.6 Nudge 43, pinned with her case

- **Furled, refused.** With her great lateen and mizen set and her topsail and jib furled, `heave
  to` is refused: "Could not heave to: No head sail is set to haul to windward, nor a topsail to
  lay aback."
- **Under plain sail, hove to.** By the wind in 15 kn, with her topsail to the mast, she lies 60
  degrees off at 0.84 kn after fifteen minutes, inside truth 12's band (on the re-cut topsail; at
  77 m² she fell off to 90 degrees with sternway).
- **Measured, not asserted:** with her topsail and lateens set and her jib furled she does not lie
  to, falling off to the quarter with 1.1 kn of sternway. The lead's "with her topsail set, she
  heaves to" holds under plain sail, not without the jib.

### 18.7 Stopped: the primer's tiller hulls

`tests/test_helm_kind.py::test_the_primer_says_of_a_tiller_what_the_game_does` holds the tiller
files to the six hulls the primer names. Chapter 2,
`docs/primer/02-the-wind-and-the-points-of-sail.md`, says "the cutter, the lugger, the smack, the
two schooners and the hermaphrodite brig".
- **It fails** with her tiller, as it should, until that clause names the tartane, and the case's
  set is then eight.
- **The primer is not in my row**, so I have not edited it. The clause and the case's set are the
  primer's keeper's, or mine if the row is widened.

### 18.8 Found, for the lead

- **Her fill-away by night is not under way** (§18.4).
- **Her heave-to under her topsail without the jib does not lie to** (§18.6).
- **The belay's words for a towed boat** say "the helm and the yards left as they stand at hoist
  out". Her boat is hauled alongside, not hoisted out. The words are the belay's, not hers.
- **The tréou's yard braced on deck** with the rest, and the trim counting it (§14.3), are carried
  for the words pass, as the lead has them.
- **Truth 7-695 is over the fast tier's threshold.** It took 12.5 s in the fast tier on 0eb14fe,
  the new road sailing 1,200 s before the night's heave-to (2.0 s on the base, where it failed
  early). It already took 7.7 to 8.0 s on 8998c08 and 3a5c96b, and §12.4 and §13.3 did not say
  so. The suite's rule (`SLOW_THRESHOLD_S`, 5 s) puts it in `SLOW_TESTS` in `tests/conftest.py`,
  and that file is not in my row, so I have not edited it. It needs the one node id added there.

### 18.9 What the owed list keeps, for her hash after the served step

- the tréou's order and its proof: `set the treou` with the great lateen set takes it in first, and
  `set the mainsail` the tréou (the engine's builder's, before her file); truth 7-688 measured again
  then, the tréou's area now 77 m²;
- her proof from rest by the eight points, in gusts and steady, by the primer's orders, with her
  wear and her tack (§17.4's shape);
- her waiting truths (§5: 7-682 to 7-687 and 7-689), each read again against the steps now merged
  and written where it holds;
- the primer's clause (§18.7), if the row is widened.

### 18.10 The tests, on 0eb14fe and 1908b66

- **The base: the fast tier whole on the merge, f0d785d**, in the same six chunks as §13.3.
  **9,516 tests: 9,479 passed, 28 failed, 9 skipped and xfailed.** The 28 are all on her two
  files. They are the engine's and the viewer's new tables and guards, which her file did not yet
  answer, and one probe:
  - `tests/test_view_geometry.py`, 17: §10's 16, and the pole list;
  - `tests/test_yard_level.py`, 5, and `tests/test_pole_mast.py`, 2;
  - one each: `tests/test_diana.py`'s and `tests/test_the_ship_herself.py`'s counts, truth 7-695,
    and `tests/test_boat_towed.py`'s kedge case, whose probe bound her people file (§18.3).
- **The fast tier whole on 0eb14fe**, the same chunks, compared test by test with the base:
  - **9,516 tests: 9,495 passed, 12 failed, 9 skipped and xfailed.**
  - 69 node ids left and 69 are new, all of the new passing. They are the renamed pins and her
    files' rows in them (the towed, tiller and pole guards, 21 cases each, the old names' and the
    new), her two files leaving the three no-whole-lateen guards (6) for the new guard that names
    them (1), the two helm-mended cases her tiller adds, and her three new proofs.
  - **15 went from failed to passed:** the kedge case, truth 7-695, 8 viewer cases (the two
    frames, the two head-and-galleries cases, the four with no profile) and the 5 yard-level
    cases.
  - **1 went from passed to failed:** the primer's tiller case (§18.7), as it should until the
    primer names her.
  - The 12 that failed: the primer's case, the two counts, and 9 viewer cases (the four lines on
    the rail and the two as served, by her topsail's sheets; her beak's 2; the pole list).
  - No new test takes 5 s or more. The slowest is her heave-to, at 3.8 s. Truth 7-695, not new,
    took 12.5 s (§18.8).
- **On 1908b66, the three files it moves, whole** (`tests/test_view_geometry.py`,
  `tests/test_diana.py` and `tests/test_the_ship_herself.py`): **1,364 tests, 1,362 passed and 2
  failed.** Against the same files on 0eb14fe, 9 went from failed to passed and nothing else
  changed. The 2 are her beak's (§18.3). Only those three files and TuningNotes changed between
  0eb14fe and 1908b66, so by the two runs the fast tier on 1908b66 is 9,504 passed, 3 failed (her
  beak's 2 and the primer's case), and 9 skipped and xfailed. I did not run the whole tier again.
- **The harbour and browser tests:** the fast tier's 48 passed on the base and on 0eb14fe. The
  slow tier's 18, the list §11 ran, passed on 1908b66.
- **The slow tier of her files, on 1908b66:** `--slow tests/test_tartane.py tests/test_probes_90.py`,
  **122 passed**, and her four anchorage cases passed, so **126 in all**.
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - every file is LF only;
  - no Python line is over 100 characters;
  - no added line names a model or its maker. The merge's message writes the package's branch,
    which the lead reads as naming none (§19.3).

## 19. The lead's nudge 104: the rulings on §18, and her fill-away measured

The coordinating session's message gives the lead's rulings on §18 (trunk d4652eb3, nudge 104).
What each asks, and what I did:

| Item | The ruling | Done |
|---|---|---|
| 1 | the primer's clause of tiller hulls is mine, words alone, declared, with her file | edited now (§19.1) |
| 2 | truth 7-695's row in `tests/conftest.py` is mine, declared with its reason | added now (§19.1) |
| 3 | her beak and the level-spar rule go to the viewer, with V3 and V4; her data is not bent | nothing of mine moves |
| 4 | "and under way" is the engine's: `fill away`, and getting under way from rest, casting her head as her rig allows, for whole-lateen hulls alone, proven on her; unless it is her file's balance, said with the measure | measured: it is the evolution, not her balance (§19.2) |
| 5 | the belay's words for a towed boat go with the same engine hash | nothing of mine moves |
| 6 | her jib furled, she does not lie to under topsail and lateens: recorded as measured; her truth says plain sail | nothing moves |
| 7 | a branch's name in a merge message does not name a model | §18's correction is withdrawn (§19.3) |

The order the lead gives: the served step; the engine's fill-away for lateen hulls and the tow's
words; the viewer's V3 and V4 with her beak; then her hash, on `…/pkg-90` merged again. My hash
waits for all three.

| What | Commit | Files |
|---|---|---|
| the primer's clause, its case, and 7-695's row | `a7c177b` | `docs/primer/02-the-wind-and-the-points-of-sail.md`; `tests/test_helm_kind.py`; `tests/conftest.py`; `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

### 19.1 The primer's clause and 7-695's row

- **Chapter 2's conning clause** now reads "(to the tiller, in the same words, in the cutter, the
  lugger, the smack, the two schooners, the hermaphrodite brig and the two tartanes)". The old
  clause ended "... the two schooners and the hermaphrodite brig)".
- **Its case**, `tests/test_helm_kind.py::test_the_primer_says_of_a_tiller_what_the_game_does`:
  the clause's hulls and `TILLER_FILES` go from six to eight. The case also took the conning words
  on the frigate and the cutter, the same words for each order. It now takes them on the
  tartane too, and each order's words are the same on all three. It passes. "In the same words"
  is therefore run on her, not only read.
- **The chapter's size:** no pin holds chapter 2's. The library's contents measure every
  chapter's size from the text served (`tests/test_agents.py`), and only chapter 3's is written as
  a figure, so nothing moved.
- **Truth 7-695 is in `SLOW_TESTS`.** Its row gives the reason: the road, the game's own orders
  since the engine's steps, sails her 1,200 s before the night's heave-to. It took 17.7 and 17.9 s
  alone and 12.5 s on four loaded cores, against the threshold's 5. The fast tier is one test
  fewer and the slow tier one more: collected, `tests/test_tartane.py` gives 29 of its 30 to the
  fast tier and 7-695 to the slow.

### 19.2 "And under way": the evolution, not her balance

**Her helm has moved, and stays inside the house's.** Under plain sail in 15 kn, close-hauled and
abeam, her filed `clr_x_m` of 2.0 now carries 2.29 and 1.82 degrees of weather helm. When it was
set, before the re-cut and A5, it carried 0.25 and 0.79 (her helm's line in TuningNotes). The
re-cut topsail, less sail forward of her centre, moved her balance about half a metre aft, and
she now luffs close-hauled at 3.0 where she luffed at 2.5. The house's other hulls today:
- the cutter, +2.18 and +5.74;
- the lugger, -0.49 and +4.71;
- the bilander, -2.08 and -1.09.

Her figures lie inside that spread, so her `clr_x_m` stands.

**The four roads of truth 7-695, three ways**, 900 s after filling away. The figures are degrees
off and knots of headway, against 7-704's 3 kn by order and 1.5 kn by the standing order with the
wind fallen to 6:

| Her file | Starboard by order | Starboard standing | Larboard by order | Larboard standing | Under way |
|---|---|---|---|---|---|
| as filed, 2.0 | 41.8, -0.65 | 67.5, +1.72 | 40.2, -1.04 | 38.5, -0.40 | 1 of 4 |
| `clr_x_m` 1.5, the house's old balance | 40.5, -1.04 | 29.9, -0.44 | 67.5, +3.63 | 67.5, +1.62 | 2 of 4 |
| `clr_x_m` 1.75 | 37.1, -1.08 | 35.4, -0.43 | 39.7, -1.06 | 37.3, -0.44 | 0 of 4 |
| as filed, her head cast | 67.5, +3.70 | 67.5, +1.57 | 67.5, +3.50 | 39.8, -0.12 | 3 of 4 |

The cast is a probe, set by hand, not an order: her mizen brailed as she fills, until she lies 75
degrees off or for 300 s, then set again and `trim sails` given.

**What it shows:**
- **Her balance is not the lever.** Half a metre gets her under way in two roads of four, and a
  quarter metre in none. The roads that do go are not the same as at 2.0.
- **Casting her head is.** With the mizen brailed she pays off and gathers way in three roads,
  and holds her course after it. In the starboard's road by order she lay 75 degrees off 99 s
  after filling. In the other two the mizen was set again at the 300 s limit, at 66 and 68 degrees
  off, making 1.5 and 3.2 kn.
- **The fourth wants the jib too.** In the larboard's standing order, with the wind fallen to 6
  kn, she came up to 21.5 degrees off with her mizen brailed. There the cast's other half, the jib
  hauled to windward, is wanted. That is the engine's builder's evolution, as the lead rules.

The measure's script and its four-road output are in my scratchpad, not the tree. The figures
are in TuningNotes under "The lead's nudge 104".

### 19.3 Withdrawn: §18's fault in the merge's message

The lead reads a git ref in a merge message as naming no model, and the trunk's own merges carry
them (item 7). §18's paragraph "A fault of mine" is withdrawn: no history is rewritten, and
`f0d785d` stands.

### 19.4 What the owed list keeps, for her hash

§18.9's list, with the lead's order:
- after the served step: the tréou's order and its proof, and truth 7-688 measured again;
- after the engine's fill-away for whole-lateen hulls: its proof on her, in the four roads by
  night (§19.2's table its base) and from rest on the eight points, in gusts and steady, by the
  primer's orders, with her wear and her tack. Truth 7-695's "and under way" is written then, if
  it holds;
- the tow's words, with the same engine hash: read again against her boat's note;
- after V3 and V4: her beak's two cases, read again (§20: her `LEVEL_ROOT_M` row to (2.85, 3.67,
  2.85) with the merge, declared);
- her waiting truths (7-682 to 7-687 and 7-689), each read again;
- then `…/pkg-90` merged again, the fast tier against its base, and her hash.

### 19.5 The tests, on a7c177b

- **The files that read chapter 2, the helm's and hers, whole, fast tier**
  (`tests/test_agents.py`, `test_grammar_book.py`, `test_harbour.py`, `test_helm_kind.py`,
  `test_in_world.py`, `test_knowledge.py`, `test_officer.py`, `test_primer.py`,
  `test_mcp_server.py`, `test_server.py` and `test_tartane.py`): **1,624 tests, 1,623 passed and
  1 xfailed, none failed.** Compared test by test with the same files on 0eb14fe (§18.10), two
  things differ:
  - the primer's tiller case went from failed to passed;
  - truth 7-695 left the fast tier, for the slow.
  The fast tier on a7c177b is therefore 1908b66's (§18.10), with the primer's case passing and
  7-695 gone to the slow tier: 9,504 passed, 2 failed (her beak's, the viewer's with V3 and V4),
  and 9 skipped and xfailed. That comes from these runs; I did not run the whole tier again.
- **The slow tier of her files:** `--slow tests/test_tartane.py tests/test_probes_90.py` and her
  four anchorage cases, **126 passed**, 7-695 among them. Collected, `tests/test_tartane.py`'s slow
  tier is 7-695 alone.
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - every file is LF only;
  - no Python line is over 100 characters;
  - no added line names a model or its maker.

## 20. The viewer's mend for her beak: her row, checked before the merge

The coordinating session's message: the viewer has mended the level-spar rule (`levelRoot`, on
`…/pkg-90-viewer` at c4395d65, its report 6991857d), going to the lead with V3 and V4. A level
spar on a hull with a head is now rooted on the head's top, where that stands under the rail at
the stem. Her bowsprit alone moves, 0.82 m down to her beak's top at 2.85 m, her jib's tack at its
end. My row, `LEVEL_ROOT_M` for her two files, is to read (2.85, 3.67, 2.85) where I filed (3.67,
3.67, 2.85), changed when I merge `…/pkg-90` with that hash in it, declared old beside new.

**Checked now, on a scratch copy of my head (82108a1), not merged.** I took the viewer's
`client/projection.js` and three-way merged their `tests/test_view_geometry.py` onto mine (no
conflict):

| The viewer's code, with | Her row as filed | Her row as the rule draws it |
|---|---|---|
| my view tests as they stand | 4 fail: her level case and `test_the_bowsprit_stands_from_the_stem_head_its_length_up_to_its_ends_height`, each file | 2 fail: her level case, each file |
| my view tests with theirs merged | 4 fail, the same | **all 1,351 pass**, her 100 among them |

So the message's figures hold. The row must also travel with the viewer's change to the level
case: on a hull with a head, it checks the root against the head's top in place of "the file's
end, under it". On my test file as it stands, her éperon's end, 0.54 + 2.31 = 2.85 m, stands at
the root and not under it. The change comes with the same merge, so my row moves then and not
now, and nothing in my tree moved for this section.

**Added to §19.4's list**, after V3 and V4: her `LEVEL_ROOT_M` row to (2.85, 3.67, 2.85), old beside
new in TuningNotes, and her beak's cases run, the level case and the bowsprit's on each file.

## 21. The lead's nudge 105: her topsail's clearance, which figures hold, pinned

The lead's question (trunk e7d68ab9): the served step's reader has her topsail's foot by
`_square_foot_m` at 8.34 m over her lateen's yard at 8.31 m, 3 cm clear, where the re-cut was
ruled 3 pieds. Is the 8.34 her old cut, or her file as it stands?

**It is her old cut.** Before 0eb14fe her topsail was cut down to the hounds, 77 m², its centre
filed 12.6. The served step's mended `_square_foot_m` (the centre brought from her water to her
deck) reads that file 2 × (12.6 - 0.54) - 15.78 = 8.34 m over her deck. It is the figure the
viewer's V2 notes give in TuningNotes, measured before the re-cut. Her file as it now stands:

| Figure | Her old cut (3a5c96b) | Her file now (since 0eb14fe) |
|---|---|---|
| her module, unrounded: the foot over the slings | 0.00 m | **0.9744 m, 3 pieds exactly**: the foot 9.8228 m above her water, the slings at the main's hounds 8.8484 |
| her file, by the served step's `_square_foot_m`, against the lateen yard's 8.31 m | 8.34 m: 0.03 m | **9.34 m: 1.03 m** (the centre written 13.1 for 13.0708, the foot doubling it) |
| her file, by `_square_foot_m` on my branch, before the served step | 9.42 m: 1.11 m | 10.42 m: 2.11 m (twice her deck's 0.54 too high) |
| her tréou's yard under the slings | 0.00 m | 0.33 m in her file; 1 pied exactly in her module |

**Pinned in her truths** (`524a3be`): `tests/test_tartane.py`,
`test_her_topsails_foot_stands_three_pieds_clear_of_the_great_lateens_slings`, on her two files.
- Her module's cut, run as the generator runs it: the foot 3 pieds over the slings, and the
  tréou's yard 1 pied under them, each to 1e-9 m.
- Her file, read in the served step's one datum: the foot 1.03 m over the slings (±0.005), never
  under 3 pieds by more than the rounding (2 × 0.05 m), and the tréou's yard 0.33 m under them.
- On her old cut's file it fails, with 0.03 m and 0.00 m.

Her test file passes whole, 31 in the fast tier, and her slow tier, 128 with her four anchorage
cases. Ruff is clean, and the files are LF only.

**Noted, the engine's next hash, before mine:** a belayed lateen taking-in let the tréou go up
beside it. The engine mends that, with a truth that she never stands under both. It joins §19.4's
list: her tréou's order and its proof are read again against it.

## 22. The engine's served step merged: her tréou's order, her rows, and four of her truths

The coordinating session's news of nudge 106: the engine's served step is on the trunk at
78964d85, and `…/pkg-90` is the trunk itself at 202e3e57. The lead reads §21 as closing the
topsail's question, and will look at the pin with my hash. I may merge now and build what the
served step unblocks. My hash still waits on the engine's successor (the fill-away's cast for
whole-lateen hulls, the tow's belay words, the tréou through a belay with its truth) and on the
viewer's V3 and V4 (her beak's `levelRoot`).

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at 202e3e57 | `041d0f6` | none in conflict |
| her rows in the served step's guards, her tréou's order, truth 7-688 measured again, truths 7-683 to 7-685 | `c228bda` | `tests/test_yard_level.py` and `tests/test_boat_towed.py` (her rows); `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

**The merge** brought the served step, package 125 and the viewer's three rules, 62 commits, with
no file in conflict. Her ship files are byte for byte through the generator.

### 22.1 Her rows in the served step's guards

Two of its guards were written while no committed file towed a boat or carried a whole lateen.
On her files they failed, four cases. Each now holds both ways, renamed, old beside new in
TuningNotes:

| Guard | Old | New |
|---|---|---|
| `tests/test_yard_level.py`, the sails that stand apart (`scripts.stands_apart`) | `..._and_no_sail_of_todays_files_does`: no committed file's sail, 23 ships with the four probes | `..._on_her_files_and_no_other_sail_does`: 25 ships; on her two files the great lateen and the tréou stand apart, each of the other, and so do her bouffette and the tréou (`APART_ON_FILE`) |
| `tests/test_boat_towed.py`, what is served of a towed boat | `test_no_committed_file_is_served_a_towed_boat_or_a_lateen_shifting` | `test_a_committed_file_is_served_a_towed_boat_only_where_it_tows_and_no_lateen_shifting`: her two files are served her boat in tow, on her graph and her snapshot (`SERVED_IN_TOW`); no file `shifting` at rest |

**Her bouffette apart from the tréou** is the rule read right. Her file bends the bouffette to
the great lateen's yard in the great sail's place in a blow (Lescallier pp. 394-395), so that
yard would stand in the tréou's canvas with either sail. Read by the served step's mended foot,
the tréou's foot is 2.14 m over her deck, under the great yard at 8.31 m, and her topsail's is
9.34, clear above it.

### 22.2 Her tréou's order, on her files

The served step proved its order on the tartane probe, built at her old cut. On her committed
files, by the wind at 292.5 in 15 kn, plain sail set 600 s (new,
`test_set_the_treou_takes_her_great_lateen_in_first_and_she_never_stands_under_both`):

| | `set the treou` | `set the mainsail` after it |
|---|---|---|
| the guarda-costa | the great lateen brailed up at 97 s, the tréou set flying at 266 | the tréou sent down at 113, the great lateen set at 161 |
| the trader | her great lateen still going up at 600 s, her watch setting plain sail in turn: its setting belayed at 1 s, the tréou set flying at 138 | the tréou sent down at 92, the great lateen set at 232 |

She never stands under both, and each line is pinned. The engine's lines call her tréou "the
square sail". That is her file's first plain alias, in her design's order (Tar-D §4.4: "square
sail", "the treou", "the tréou"), so "Set the square sail, flying." Putting "tréou" first would
make the lines say "the tréou". It is one line in her module, for the lead to choose.

**Truth 7-688** is measured again, its road unchanged. Dead before 15 kn: 4.33 kn under plain
sail, 4.03 with the great lateen in, 4.57 with the tréou set (old 4.69, 4.35 and 4.86, on the
old cut, the tréou 81 m²). `set the treou` straight from plain sail, which now takes the great
lateen in first, gives 4.58.

### 22.3 Her waiting truths, against the steps merged

| Truth | Measured (seed 7) | Now |
|---|---|---|
| 7-683 (T-3), tack and wear, her lateens shifted | by the wind on the starboard tack in 15 kn, the trader tacks in 601 s and wears in 547, the guarda-costa in 363 and 442; her lateens shifted to the new lee each time; `put her about` wears her in 25 kn (636 s) and tacks her in 15 | **written**: the roads and the sides. The times are recorded, not asserted: her design's band against the cutter's 106 and 458 s is the lead's to set, and her tack is three to six times the cutter's |
| 7-684 (T-4), the bad hand and `shift the mainsail` | after `tack ship and leave the lateens`, untrimmed on the bad hand, 3.96 kn at 67.5 off; `shift the mainsail` takes 564 s, then 4.19 kn: 5.5% less on the bad hand, her design's probe figure | **written** |
| 7-685 (T-5), hove to within truth 12's band | under plain sail in 15 kn: 1.14 kn at +300 s, then 60.0 to 60.1 degrees off at 1.15 kn on the trader's starboard tack, 59.6 at 1.16 on the guarda-costa's larboard; hove to, never aback | **written** |
| 7-687 (T-7), her watch calls all hands for her great sail | her watch sets it with five hands ("Only five hands to the mainsail; there are no more on deck.") and calls no one. `set_lateen` asks ten hands and has no `too_few` | **waits** on the engine's data: `too_few: all hands` on a whole lateen's set, as the settee's (ruling 1 of 2026-11-10), or the lead's word that she sets it short-handed |
| 7-689 (T-9), taken aback | the wind shifted 8 points through her bow under plain sail: her great yard at 0.40, 0.71, 1.34 and 2.00 of its rating in 15, 22, 28 and 35 kn, her main 0.14 to 0.67. Warned "working" at 28 and "bending like a whip ... she will carry it away" at 35; nothing carried away in 120 s | **waits** on the lead: 15 kn holds the design's "under 0.5", but 28 and 35 kn are a third and a half over its "about 1" and "about 1.4" (JUDGEMENT) |
| 7-682 (T-2), 7-686 (T-6) | not measured again | **wait** on A8, the lateen row tuned, after the xebec's merge |

Each written truth takes 2.8 to 3.7 s in the fast tier on c228bda, under the threshold (§22.6).

### 22.4 Found, for the lead and the engine

- **`trim sails` on the bad hand takes her aback.** Left on the bad hand and trimmed every two
  minutes, she was taken aback three times in fifteen minutes ("Taken aback: the sails pressed
  against the masts and she lost her way.") and came across the wind. Untrimmed she held her
  course there, at 3.96 kn. So the trim's sheeting of a whole lateen on the bad hand presses it
  on its mast. That is the engine's trim, not her file.
- **7-687 and 7-689** above: the engine's data for one, and the lead's band for the other.
- **Her tack's time:** 601 s for the trader. Both yards are passed round their masts by a small
  company, so it may be the period's way (her design: lateen hulls often wore), or a band for the
  lead to set.

### 22.5 What the owed list keeps, for her hash

- after the engine's successor: the fill-away's cast, proven on her in the four roads by night
  (§19.2's table its base) and from rest on the eight points, in gusts and steady, by the
  primer's orders, with her wear and her tack; the tow's words, read again against her boat's
  note; and the tréou through a belay, read again against §22.2's lines;
- after V3 and V4: her `LEVEL_ROOT_M` row to (2.85, 3.67, 2.85), declared, and her beak's cases
  run (§20);
- 7-687, 7-689 and their bands, as the lead and the engine rule; 7-682 and 7-686 after A8;
- then `…/pkg-90` merged again, the fast tier against its base, and her hash.

### 22.6 The tests, on c228bda

- **The base: the fast tier whole on the merge, 041d0f6**, in §13.3's six chunks, the truths'
  list taken again by collecting the fast tier (371 ids). **9,762 tests: 9,746 passed, 7 failed,
  9 skipped and xfailed.** Six are on her two files:
  - the served step's two guards (§22.1), two cases each;
  - her beak's two (§20), which wait on V3 and V4.

  The seventh is truth 7-284, a wall-clock truth (0.023 s against 1.25 × 0.012 s). It ran while
  my probes were running beside it, and it passed on the head.
- **The fast tier whole on c228bda**, the same chunks, compared test by test with the base:
  - **9,770 tests: 9,759 passed, 2 failed, 9 skipped and xfailed.**
  - 23 node ids left and 31 are new, all of the new passing. They are the two guards renamed (21
    cases and 2) and her eight new proofs: the tréou's order (2), 7-683 (3), 7-684 (1) and 7-685
    (2).
  - 1 went from failed to passed: truth 7-284. None went from passed to failed.
  - The 2 that failed are her beak's (§20).
  - No new test takes 5 s or more. The slowest is the stand-apart guard at 4.75 s, the same as
    its old name took on the base (4.1 and 4.75). Her truths take 2.8 to 3.7 s, and the tréou's
    order 1.4 and 1.6.
- **The harbour and browser tests:** the fast tier's 48 passed on the base and on c228bda.
  The slow tier's 18, the list §11 ran, passed on c228bda.
- **The slow tier of her files, on c228bda:** `--slow tests/test_tartane.py tests/test_probes_90.py`
  and her four anchorage cases: **136 passed**, which is §21's 128 and her eight new.
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - every file is LF only;
  - no line I added is over 100 characters;
  - no added line names a model or its maker. The merge's message writes the package's branch.

## 23. The lead's nudge 108: her tréou's name, 7-683's times in bands, 7-689 pinned

The coordinating session's message of nudge 108 (trunk 31a9fa3b) gives the lead's rulings on §22.
Items 1, 2 and 4 are built here. Items 3 (7-687's call of all hands) and 5 (`trim sails` on the
bad hand) go to the engine's successor, owed before my file. Package 130 is on the trunk, and
`…/pkg-90` is at the trunk again. It touches nothing of mine, and 946c3cf does not merge it. §24
merges it at 0f0fdf31 with the viewer's V3 and V4, as nudge 110 asks.

| What | Commit | Files |
|---|---|---|
| items 1, 2 and 4 | `946c3cfaae1325c3a19a6f37525b4cde38cdb419` | `tools/ships/tartane.py`; her two ship files (generated); `tests/test_tartane.py`; `docs/design/Design-Ship-Tartane.md` (§4.4, T-3, T-9); `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

### 23.1 Her tréou's name in the lines (item 1)

Her module's aliases for the tréou now run "treou", "the treou", "tréou", "the tréou", "square
sail", "the square sail". The engine names a part by its first alias that does not begin "the ",
so her lines read as the order is typed:

| Line | Old | New |
|---|---|---|
| set | "Set the square sail, flying." | "Set the treou, flying." |
| swayed up | "Hands to the square sail halyard; sway up the yard." | "Hands to the treou halyard; sway up the yard." |
| the great lateen in first | "... for the square sail does not stand with it on her mast; the square sail is set when it is in." | "... for the treou does not stand with it on her mast; the treou is set when it is in." |
| the way back | "The square sail taken in first, ..."; "Took in the square sail; sent down on deck with its yard." | "The treou taken in first, ..."; "Took in the treou; sent down on deck with its yard." |

- The seconds are the same as §22.2's.
- Through the generator, her two ship files move those two alias lines and nothing else. The
  other nineteen are byte for byte.
- Her design's §4.4 now lists the aliases in this order, old beside new.
- The strain model's and the physics' words for a sail read the same first alias, so their lines
  name the tréou the same way. Its yard has no alias and is named from its id.

**The primer.** It has no paragraph on her yet: `docs/primer/28-the-ships.md` names no tartane.
Its files other than 02's tiller clause are not in my row, so I have written nothing there. The
accent and "square sail" as what it is are for whoever writes her paragraph.

### 23.2 Truth 7-683: her times, the turn and the shifting (item 2)

The times are pinned a sixth either way about the measure, declared JUDGEMENT in the test and in
her design's T-3 row, old beside new. The guarda-costa's three roads now run beside the trader's.
Seed 7, by the wind on the starboard tack under plain sail, in seconds from the order:

| | Order | The turn | The shifting | After it | In all | Band |
|---|---|---|---|---|---|---|
| the trader | `tack ship`, 15 kn | 94 | 507: the great lateen 336, then the mizen 171 | 0 | 601 | 501 to 701 |
| the trader | `wear ship`, 15 kn | 50 | 497: 327, then 170 | 0 | 547 | 456 to 638 |
| the trader | `put her about`, 25 kn (worn) | 36 | 600: 391, then 209 | 0 | 636 | 530 to 742 |
| the guarda-costa | `tack ship`, 15 kn | 94 | 269, both yards together | 0 | 363 | 303 to 423 |
| the guarda-costa | `wear ship`, 15 kn | 50 | 262, together | 130 | 442 | 369 to 515 |
| the guarda-costa | `put her about`, 25 kn (worn) | 36 | 311, together | 176 | 523 | 436 to 610 |

- **The turn** runs to the shifting's start. In stays that is her head yards swung: her head is
  through the wind at 37 s, "Let go and haul" is at 38, and her topsail's yard is round by 94 s,
  when the engine begins the change. In wearing it is the wind aft, at 50 s, or 36 s in 25 kn.
- **The shifting** is most of each time for the trader: 84% of her tack and 91% of her wear. Her
  ten pass the yards one after the other, the great lateen first. The guarda-costa's thirty-four
  pass both at once, the mizen done first (at 169, 164 and 196 s from its start).
- **After it.** The trader is tacked or worn the moment her mizen is shifted, for she has come to
  her course while it was going round. The guarda-costa is quicker with her yards. In the wear in
  15 kn she lies at about 62 degrees off at 1.6 kn when they are done, then gathers way to 3.8 kn
  and steadies on ENE: 130 s after them in 15 kn, and 176 s in 25.

### 23.3 Truth 7-689: taken aback, pinned (item 4)

Written (`TAKEN_ABACK`). Seed 7, the trader under plain sail by the wind on the starboard tack,
the wind shifted 8 points through her bow at a stroke. The greatest load over the rating in 120
s comes in her first second aback, her way still on her:

| Wind | Great yard | Mainmast | The great yard's warnings | Aback | Carried away |
|---|---|---|---|---|---|
| 15 kn | 0.40 | 0.14 | none | at 10 s | nothing |
| 22 kn | 0.71 | 0.25 | none | at 19 s | nothing |
| 28 kn | 1.34 | 0.45 | "working ..., the mainsail aback against the mast" | at 10 s | nothing |
| 35 kn | 2.00 | 0.67 | "bending like a whip ..."; at 48 s, paid off, "working ..., the mainsail lying on the mast" | at 10 s | nothing |

- The yard and the mast are pinned a tenth either way. The warnings are pinned in turn, with one
  `ship.aback` and nothing carried away or blown out.
- At 35 kn the great yard is warned a second time, once she has paid off onto the bad hand.
  §22.3 did not show that line; it is what she does, and it is pinned.
- **Her design's T-9 is corrected to the measure, old beside new.** It now reads: taken aback
  eight points through her bow under plain sail, the great yard at 0.40, 0.71, 1.34 and 2.00 of
  its rating in 15, 22, 28 and 35 knots, warned "working" at 28 and "bending like a whip" at 35,
  nothing carried away in 120 s. The old words were "her great yard strains in a strong wind and
  may carry away in a stronger", and "under 0.5, about 1, about 1.4" for the yard, JUDGEMENT. The
  mainmast's figures are written beside the yard's.

**The measure with it, so that hers can be told from the strain model's.** In 35 kn, ten
minutes from the shift. The model's chance of carrying away is its own `failure_probability`
over each second's load:

| | Greatest load over rating | Seconds over 1.5 | Chance by 120 s | By 600 s | Carried away | Condition at 600 s |
|---|---|---|---|---|---|---|
| the tartane, left to herself (paid off by 60 s) | great yard 2.00, mizen yard 2.04 | 10, 11 | 0.7%, 0.8% | the same | nothing | 99.4, 98.8 |
| the tartane, held aback (the wind kept on her bow every second) | the same, then 1.11 and 1.10 for the ten minutes | 10, 11 | 0.7%, 0.8% | the same | nothing | 97.5, 97.6 |
| the brig, left to herself | topsail yards 1.18 (main) and 1.11 (fore); topgallant yards 2.78 | topgallant yards 189 (main), 156 (fore) | 6.8%, 6.1% | 17.2%, 10.7% | nothing | topgallant yards 89.2, 85.5 |
| the brig, held aback | topsail yards 1.11; topgallant yards 2.78, then 1.43 | 42, 43 | 5.6 to 5.7% | the same | nothing | 86.0, 81.0 |

- **No yard stood at twice its rating for ten minutes.** Each was at twice its rating for its
  first seconds aback, while her way was still on her. Held aback with her way off, the tartane's
  great yard stands at 1.11 for ten minutes. That is under 1.5, where the model lets a part carry
  away at all, so it only wears: 2.5 points of its condition.
- **By the model's own rule**, a yard held at 2.0 carries away within ten minutes with a chance of
  0.70 (0.21 within two minutes). A yard at twice its rating would stand ten minutes in about
  three runs of ten.
- **Hers against the brig's.** Her great yard's peak lasts as long as her way does, and its chance
  is under 1%. The brig's topsail yards never pass 1.5, but her topgallant yards reach 2.78. Left
  to herself she comes up into the wind again and again, so her chance of losing one grows to 17%
  in ten minutes. Under seed 7, nothing of either ship carried away.

### 23.4 Measured with it, T-9's other clauses

- **On the bad hand in 12 kn**, after `tack ship and leave the lateens` (tacked at 124 s), the
  board of 1,800 s: no part over 0.149 of its rating (the mizen yard). That is inside the design's
  fifth.
- **`tack ship` in 22 kn is refused** (corrected in §25.1: she lay on a compass course, her sheets
  flat, not full and by). By the wind on the starboard tack at 67.8 degrees off, it
  answers "She is not close-hauled; bring her by the wind before going about." That is
  `tack.yaml`'s check: her apparent wind within 10 degrees of `close_hauled_apparent_angle`. In 15
  kn it passes, and in 25 kn `put her about` wears her (7-683). So T-9's "her own tack in 22 knots
  strains nothing" cannot be measured by that road. It is the engine's and the lead's; I have not
  written that clause.

### 23.5 What the owed list keeps, for her hash

- after the engine's successor:
  - the fill-away's cast, proven on her as §22.5 has it;
  - the tow's words;
  - the tréou through a belay, read again against §23.1's lines;
  - 7-687's call of all hands, written as her truth;
  - `trim sails` on the bad hand, read again against 7-684;
- after V3 and V4: her `LEVEL_ROOT_M` row to (2.85, 3.67, 2.85), declared, and her beak's cases
  run;
- 7-682 and 7-686 after A8; T-9's tack in 22 knots, as the lead rules;
- then `…/pkg-90` merged again, the fast tier against its base, and her hash.

### 23.6 The tests, on 946c3cf

- **The fast tier whole on 946c3cf**, in §13.3's six chunks, compared test by test with c228bda's
  (§22.6), which is its base:
  - **9,777 tests: 9,766 passed, 2 failed, 9 skipped and xfailed.**
  - 7 are new, all passing: the guarda-costa's three roads in 7-683 and the four winds of 7-689.
  - No node id left. No test changed its outcome: the tréou's order, its pins moved, passes as
    before.
  - The 2 that failed are her beak's (§20), mended by the next merge (§24).
  - No new test takes 5 s or more: 7-683's six take 2.6 to 2.8 s, 7-689's four 2.1 to 2.3 s, and
    the tréou's order 1.2 s.
- **Her slow tier and the harbour's slow 18** were run on 8c83da6, which holds this commit's
  changes (§24.6).
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - every file is LF only;
  - no line I added is over 100 characters;
  - no added line names a model or its maker.

## 24. The viewer's V3 and V4 merged: her beak's root and the tow guard

The coordinating session's message of nudge 110: the viewer's V3 and V4 are on the trunk at
c8e09c27, and `…/pkg-90` is at 0f0fdf31. They bring:
- the boat in tow drawn astern;
- a lateen peaked while it is served `shifting`;
- V4's port words;
- the viewer's `levelRoot` for her beak.

I was to merge, set her `LEVEL_ROOT_M` row, and set any count in V3 and V4's new cases that wants
her files. My hash now waits only on the engine's successor: nudge 107's list, plus the all-hands
lateen set and the bad-hand trim.

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at 0f0fdf31 | `496e8f5754ed39616a1d7da16ce2e4c0de8b84d6` | one conflict, `tests/test_view_geometry.py` (§24.1) |
| her beak's root, and her boat in the tow guard | `8c83da63d0f3c198583cfb23d2dc9e998ce84f22` | `tests/test_view_geometry.py`; `docs/dev/TuningNotes.md` |
| §23 and this section | the commit that adds them | `docs/design/Report-Package90-Tartane.md` |

### 24.1 The merge

It brought 54 commits:
- V3 and V4 (`client/projection.js`, `client/shipview.js`, `client/style.css`, their tests);
- package 130, the game on a machine without Python (`tools/bundle.py`, `tests/test_downloads.py`,
  the workflows);
- the records.

Only `docs/dev/TuningNotes.md` and `tests/test_view_geometry.py` were touched on both sides.
TuningNotes merged clean. The view tests' one conflict was in the pole case:
- the viewer's side adds a deep-cut polacre probe and its docstring;
- mine keeps her two files' topsail yards on their poles.

I kept both. Her topsail's foot stands 1.03 m over her great lateen's slings by the deck's datum
(§21), so she is on a pole still, and the case passes on her files.

`tests/test_downloads.py` is new with the merge and in none of my chunk lists, so it was added to
the last chunk for the base and the head.

### 24.2 Her beak's root

`LEVEL_ROOT_M` for her two files now reads (2.85, 3.67, 2.85), old beside new in TuningNotes:
- old: (3.67, 3.67, 2.85), the root at her rail at the stem, 0.82 m over her sheet's height;
- new: the viewer's `levelRoot` roots a level spar on a hull with a head on the head's top, where
  that stands under the rail at the stem, so her éperon is drawn at 2.85 m, its own end's height
  and its sheet's.

Her `BOWSPRIT_DRAWN` row is unchanged (0.902 m forward of B5.1's, level): the root moves down and
not along. Her beak's two cases on each file now pass, as §20 checked on a scratch copy.

### 24.3 Her boat in the tow guard

The viewer's guard `test_no_committed_file_tows_a_boat_so_none_is_drawn` was written while no
committed file towed a boat, and its words counted "today's nineteen files". Her two files tow
hers. So it now holds both ways, renamed
`test_a_committed_file_serves_a_towed_boat_only_where_it_tows_her`:
- her two files' graphs serve her boat (`TOWED_ON_FILE`: id "boat", "the boat", towed, 4.572 m),
  as `tests/test_boat_towed.py`'s `SERVED_IN_TOW` has it;
- the other nineteen serve none, so the drawing draws none for them, point for point as before.

**New:** `test_her_committed_files_boat_is_drawn_astern_on_her_painter`. On her two files as
committed, in a world with the probe's scenario, her boat in tow is drawn as the probe's is: her
stem head 12 m abaft her taffrail, her 4.572 m abaft that, on the water, in thirteen figures.

### 24.4 V3 and V4's other new cases, on her files

The merge's base run (§24.6) holds 89 tests that 946c3cf's run (§23.6) did not. On her two files
they read:
- `test_a_brace_leads_aft_to_the_next_mast_with_every_sail_set_royals_and_all` passes on both,
  with every sail she has set;
- `test_every_port_is_named_by_its_deck_as_the_log_names_it` passes on both: her ports say their
  deck as the log says it;
- `test_no_committed_file_tows_a_boat_so_none_is_drawn` failed on both, for her files tow her
  boat. It is the guard §24.3 turns both ways.

Two of her beak's cases moved with the merge. Both are mended by her row (§24.2):
- `test_the_bowsprit_stands_from_the_stem_head_its_length_up_to_its_ends_height` passed before
  the merge and failed after it, on both files;
- `test_a_level_bowsprit_is_rooted_at_the_rail_at_the_stem_beside_its_sheets_height` failed on
  both, as before it (§20).

V3 and V4's other new cases run on probes or on the other files, and all pass on the merge:
- the boat in tow's three;
- the lateen peaked while it is served `shifting`, and its two keys;
- V4's port words on the three-decker, the 74 and the 64;
- the level spar on a beak, over the rail and under it;
- the frigate's main course sagging by its depth, square and braced, on either tack;
- the pole case's deep-cut polacre.

### 24.5 For later, from the lead's reading

While a boat is away, the frame keeps empty water astern. It goes to the owner with the 28% at my
live look, before my hash. It is not owed now, and nothing of mine moved for it.

### 24.6 The tests

- **The base, the merge `496e8f5`,** in §13.3's six chunks, with `tests/test_downloads.py`
  added to the last:
  - **9,866 tests: 9,850 passed, 7 failed, 9 skipped and xfailed.**
  - Against 946c3cf's run (§23.6), 89 are new and none left.
  - 6 of the failures are on her files, as §24.4 has it: her beak's four and the tow guard's two.
  - 1 is not hers: `tests/test_harbour.py::test_a_door_that_dies_is_said_so_in_its_pane`. Its
    ended door's code came back None, where the local runner's 2 was looked for. It passed on
    946c3cf, passed alone on the merge in 11 s, and passes in the head's run below. Neither side
    of the merge touched `tests/test_harbour.py`. I report it and have not mended it.
- **The head, `8c83da6`,** in the same chunks, compared test by test with the base:
  - **9,868 tests: 9,859 passed, none failed, 9 skipped and xfailed.**
  - 21 node ids left: the guard's old name on each file. 23 came: its new name on each of the
    twenty-one files, and her painter's two. All pass.
  - Four tests moved from failed to passed: her beak's four, on her two files. The harbour's door
    also passes here.
  - No test that passed in the base fails in the head.
  - No new test takes 5 s or more: the guard takes 0.01 to 0.54 s, her painter 0.26 and 0.31 s.
- **Truth 7-800** (the lead's nudge 112) passed in both runs, in the last chunk beside 66 other
  files: 9.7 s on the base and 10.6 s on the head. The trunk's fault did not show in mine, so
  there is no failure of it to report.
- **The slow tier of her files, on 8c83da6:** `--slow tests/test_tartane.py tests/test_probes_90.py`
  and her four anchorage cases: **143 passed**, which is §22's 136 and §23's seven new.
- **The harbour's slow tier, on 8c83da6:** its 18, the list §11 ran, passed in 318 s.
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - every file is LF only;
  - no line I added is over 100 characters;
  - no added line, and none of my three commits' messages, names a model or its maker.

### 24.7 The lead's nudge 113

The coordinating session's message of nudge 113 says the engine's successor, 06b65dd5, is at the
lead's gate. It carries:
- my fill-away cast;
- the bad-hand trim;
- the tréou through a belay;
- the anchor's words.

**Truth 7-687.** The settee's rule as built does not reach her, for her watches are half or more
of the eight her company gives. The lead rules that a whole lateen's set is all hands' work where
the watch cannot man the whole party it asks, as a figure of its own. It comes in a small engine
hash after this one, and my file carries no number of its own for it. 7-687 waits until then, and
I have written nothing for it.

**Also in that small hash, owed before my file:** a towed boat whose errand is stood down is said
and served truly (`world/dealings.py`). Nothing of mine moved for it.

**What it asks me to keep building is on this branch already:**
- "the treou" first in her module, 7-683's bands with the turn and the shifting split, and
  7-689's bands with her design's sentence and the brig's and her 600 s measures, all in `946c3cf`
  (§23);
- `LEVEL_ROOT_M` on merging the viewer's V3 and V4, in `8c83da6` (§24.2).

### 24.8 What the owed list keeps, for her hash

My hash waits on two engine hashes: 06b65dd5 joining the trunk, and the small one after it.
- after 06b65dd5 is on the trunk and merged here:
  - the fill-away's cast, proven on her in the four roads by night and from rest on the eight
    points, in gusts and steady, with her wear and her tack;
  - the tréou through a belay, read again against §23.1's lines;
  - `trim sails` on the bad hand, read again against 7-684;
  - the anchor's words, read again on her two files;
- after the small engine hash (7-687's figure, and the towed boat's errand stood down):
  - 7-687 written as her truth;
  - her boat's errand stood down, read again against her boat's note and the tow's words;
- 7-682 and 7-686 after A8; T-9's tack in 22 knots, as the lead rules (§23.4);
- at my live look, with the owner: the frame's empty water astern while her boat is away, and
  the 28%;
- then `…/pkg-90` merged again, the fast tier against its base, and her hash.

## 25. The lead's nudges 115 to 117: `tack ship` by the wind, and her section in the primer

The coordinating session's message of nudge 115 (trunk 73c94d31): the lead has read §23 and §24
as asked, and my strain measure settles the lead's question, with nothing carried for it. Two
items:
- **Item 1.** `tack ship` refused in 22 kn, while she lay by the wind at 67.8° off (§23.4), is
  to be measured. The lead's principle: a ship kept full and by, by the order the primer
  teaches, must be taken for close-hauled by `tack ship` in every wind she can carry plain sail
  in.
- **Item 2.** The primer's paragraph on her is widened to me.

Nudge 116 (trunk e400d936) gives the owner's words to the lead: "intuitively, I would manually
steer her upwind a bit and then call tack, but that is a bit inefficient and requires forcing
through the refusal which not everyone might do. Perhaps the simpler solution, which might be
incorrect, would be to remove the refusal, but that does depend on whether she would make the
tack if the refusal were removed and the tack made regardless." So nudge 116 asks of item 1's
measure:
- (a) the tack with the check lifted, in a scratch copy;
- `tack ship to <course>`;
- `put her about` in 25 kn.

Nudge 117 then gives the engine's measure of the refusal on today's ships and the lead's
sorting of it (§25.4).

| What | Commit | Files |
|---|---|---|
| her section in the primer (item 2) | `2dda766799340333bd7445daf059fa5ddb79bf59` | `docs/primer/28-the-ships.md` (widened to me, the lead's nudge 115) |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

**In short:**
- **Kept full and by, `tack ship` takes her in every wind from 8 to 35 kn,** on both tacks and
  both hands. So the lead's principle holds for her.
- **§23.4's refusal is corrected.** She was not lying full and by there. She was on the
  scenario's compass course, six points off, with her sheets hauled flat by a trim made while she
  was luffed.
- **With the check lifted she stays from that state** in 687 s, against 681 s from full and by.
- **Her file carries no close-hauled angle;** the check reads her trim. The lead sorts the
  refusal as a fault of today's ships, not owed before my file (nudge 117).
- **`put her about` wears her in 25 kn by A1c's rule, not because she cannot stay:** ordered to
  tack there, she stays.

### 25.1 The cause: a compass course and flat sheets (§23.4 corrected)

**Old (§23.4):** "By the wind on the starboard tack at 67.8 degrees off, it answers 'She is not
close-hauled; bring her by the wind before going about.' ... So T-9's 'her own tack in 22 knots
strains nothing' cannot be measured by that road."

**New:** she was not lying full and by. The probe's start is the truths' own. Seed 7, from 5 kn
of way: `set plain sail` and `brace sharp up` on the scenario's course, six points off (292.5°),
held by compass. `trim sails` is ordered from 1,800 s, every 120 s. Two things made the refusal:
- **While her sail goes up untrimmed, in 22 kn she cannot hold that course.** From 720 s she
  swings between 23° and 74° off the wind at about a knot.
- **The settle's trims read the wind as it then lay:** 62°, 29°, 52°, 33° and 22° on her bow. At
  1,999 s she is aback with no way on. The last trim left her sheets 8° to 20° off the
  centreline. Her great lateen stood at 8°, where it trims to 28° in every other wind from 15 to
  25 kn, and the jib at 15°, where it is 24° to 25°.

**Her `close_hauled_apparent_angle` is no figure of her file.** It is the engine's `luff_angle`
(`physics/sails.py`) plus 5°. That is the area-weighted mean of her drawing sails' own luffs,
each read from its chord as trimmed, every substep. Trimmed for the wind she has, her mean luff
is 44.4° to 47.8° and the check's target 49.4° to 52.8°. With her sheets that flat, the mean
luff is 36.1° and the target 41.1°. Back on the course, her wind at 54.7° is 13.6° outside the
target, and the check allows 10°.

**The yaw while her sail goes up,** measured on the same settle without its trims, 600 to
1,800 s from the order:

| Wind | 15 kn | 18 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 28 | 30 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| her head off the wind, least to most | 64° to 70° | 57° to 68° | 40° to 68° | 49° to 68° | 35° to 74° | 27° to 79° | 35° to 82° | 42° to 87° | 42° to 85° | 26° to 86° | 36° to 86° |

- Her way in those swings runs from 0.6 kn to 5 kn.
- Today's brig does the same on that road: 40° to 69° in 22 and in 25 kn. So does the bilander:
  46° to 105°. The cutter holds within 8° and the lugger within 1°.
- So the swing belongs to the road, a compass course held while sail goes up with no trim, and
  not to her alone.
- Whether the trims then leave her sheets flat depends on the moment each is made. In 22 kn they
  did. In 23 kn only her mizen was left flat, at 17°. In the other winds none was.

### 25.2 What lying by the wind gives her (item 1's table)

The same start, then three states:
- her start, on the starboard tack and the good hand;
- worn (`wear ship`), the good hand;
- worn and left (`wear ship and leave the lateens`), the bad hand.

On each state, three roads in turn, each for 420 s, with the means of the last 120 s:
- **A course by the wind:** the course the helm is left on, six points off. That is the
  scenario's course, or a wear's, which ends by steering it (chapter 5); `steer` six points gives
  the same figures. In the engine the order `full and by` and the helm keeping her full are one
  mode (`HelmMode.FULL_AND_BY`), so this course is the helm's own keeping.
- **`keep her full`:** the primer's order (chapter 2).
- **Trimmed and kept full:** `keep her full`, with `trim sails` four times, two minutes apart.

The larboard start gives every figure the same to the tenth, mirrored. Each cell reads her
head's angle off the true wind, her apparent wind's, her way in knots and her leeway in degrees.
"Target" is `tack.yaml`'s on the course road (her mean luff and 5°); the check passes within 10°
of it.

| Wind | Her tack and hand | Target | A course six points off | `keep her full` | Trimmed and kept full |
|---|---|---|---|---|---|
| 8 kn | starboard, her start, the good hand | 50.8 | 67.5, 52.1, 2.16, 3.6 | 73.0, 55.0, 2.44, 3.1 | 83.5, 60.8, 2.90, 2.2 |
| 8 kn | larboard, worn, the good hand | 49.9 | 67.5, 51.3, 2.30, 3.6 | 74.3, 54.3, 2.73, 2.9 | 83.5, 60.8, 2.90, 2.2 |
| 8 kn | larboard, worn and left, the bad hand | 49.4 | 67.5, 52.2, 2.14, 3.8 | 70.5, 53.6, 2.34, 3.4 | the bad-hand trim (§25.3) |
| 15 kn | starboard, her start, the good hand | 51.1 | 67.5, 52.3, 3.99, 3.7 | 73.1, 55.3, 4.52, 3.2 | 82.4, 60.8, 5.20, 2.4 |
| 15 kn | larboard, worn, the good hand | 50.0 | 67.5, 51.4, 4.25, 3.7 | 73.7, 54.4, 4.95, 3.1 | 82.0, 60.5, 5.19, 2.4 |
| 15 kn | larboard, worn and left, the bad hand | 49.5 | 67.5, 52.3, 3.96, 3.9 | 70.3, 53.6, 4.30, 3.5 | the bad-hand trim (§25.3) |
| 22 kn | starboard, her start, the good hand | 41.1 | 67.5, 54.7, 4.69, 6.3: **refused** | 54.8, 44.8, 4.01, 8.0 | 77.0, 58.5, 6.68, 3.0 |
| 22 kn | larboard, worn, the good hand | 52.8 | 67.5, 52.8, 5.61, 4.1 | 75.9, 57.1, 6.84, 3.2 | 80.2, 60.6, 6.95, 2.8 |
| 22 kn | larboard, worn and left, the bad hand | 52.0 | 67.5, 53.4, 5.32, 4.2 | 72.8, 56.2, 6.11, 3.6 | the bad-hand trim (§25.3) |
| 25 kn | starboard, her start, the good hand | 51.3 | 67.5, 52.9, 6.30, 4.1 | 71.6, 55.5, 6.81, 3.7 | 78.5, 60.0, 7.46, 3.1 |
| 25 kn | larboard, worn, the good hand | 50.4 | 67.5, 52.3, 6.62, 4.1 | 71.7, 54.6, 7.23, 3.8 | 78.3, 59.9, 7.42, 3.1 |
| 25 kn | larboard, worn and left, the bad hand | 49.8 | 67.5, 53.0, 6.25, 4.2 | 69.2, 53.9, 6.51, 4.1 | the bad-hand trim (§25.3) |

- **The check passes in every cell but one,** every second of the 120: 22 kn, her start, on the
  course (§25.1).
- **The scan, wind by wind from 8 to 35 kn,** on her start and on her worn and left. Kept full,
  the check passes every second in all 28 winds, on the good hand and the bad. On the course it
  passes in all but 22 kn at her start. `tack ship` was ordered at the end of each start's run and
  taken in every wind.
- **The wind at which `tack ship` first refuses her:**
  - kept full and by: none, from 8 to 35 kn;
  - on the six-point course after the settle: 22 kn alone, from the settle's flat sheets.
- **Kept full, she lies 70° to 74° off the true wind at 54° to 56° apparent** (68° to 73° on the
  bad hand). The exception is 22 kn at her start: there, with the settle's flat sheets, she lies
  up to 54.8°.
- **Trimmed again and kept full, she lies 75° to 84° off, at 58° to 61° apparent,** and the
  target is 54° to 56°. The trim eases her sheets for the wind she then has, and the helm keeps
  her 8° outside the luff they give. The engine's helm and trim do this, not her file. I report it
  beside the primer's frigate, which "before the mark ... lay 76° from the wind" (chapter 2).

### 25.3 Found with it: `trim sails` on the bad hand

On the bad hand, the trimmed road takes her aback and round. Over the 28 winds from 8 to 35 kn:
- in 23 she ends on the other tack, her lateens on its good hand, and in 1 with them mixed
  (miscounted: corrected in §26.6, 21 on the other tack and 2 back on her own);
- `tack ship`, ordered at that road's end, is refused in 4 (25, 27, 30 and 33 kn), where she lay
  aback or across the wind.

This is §22's finding and 7-684's measure ("trimmed every two minutes on the bad hand ... she is
taken aback three times in fifteen minutes"). It is the bad-hand trim, which 06b65dd5 carries
(nudge 113). Nothing of mine moved, and the table's bad-hand rows give the roads that do not
trim.

### 25.4 Hers, the check's, or today's

- **Not her file's.** Her file carries no close-hauled angle. The check reads her luff from her
  trim. Trimmed for the wind, that puts her target at 49° to 53°, and on every road she lies
  within ten degrees of it.
- **The check, for a ship kept full and by: it takes her in every wind she carries plain sail
  in.** It refuses a ship steered by compass whose sheets were trimmed for a wind further
  forward, for it reads her trim and not her heading against how she lies. Whether that is a
  fault is the lead's and the engine's to judge. Read so, any ship whose luff the check reads from
  sails trimmed flat would be refused the same way.
- **Today's ships.** The engine is asked about today's nineteen. Beside that, I ran two of today's
  on the same start and roads in 22 and 25 kn:
  - the bilander passes on every road, and `tack ship` takes her;
  - the brig ends the settle 41° off the wind at 1.2 to 1.4 kn on every road. `tack ship` refuses
    her by the tack's other clause, "She has not way enough on her to stay". That is reported for
    the engine, not mended.
- **The lead's sorting (nudge 117).** The engine's measure found that, steered by a course some
  68° off, the check also refuses the cutter, the lugger, the hermaphrodite brig and both
  schooners. With it lifted, every refused start tacked and none missed stays. The lead sorts it
  as a fault of today's ships, not mine and not owed before my file, and puts the choice of mend
  to the owner, for every ship. My figures above agree: the check reads her sheets, not her head.
  My runs of the cutter and the lugger measured only their swing while sail goes up (§25.1), not
  the check.
- **T-9's clause stays unwritten** until the owner's choice is built.

### 25.5 The owner's question: the tack with the check lifted (nudge 116, (a))

The scratch copy: a worktree at 217033e, never committed and removed after. The close-hauled
clause was taken out of `data/evolutions/tack.yaml` line 37, and the way clause kept. In 22 kn,
from §25.1's state:

| How she lay when ordered | The tree as committed | Lifted | Her head through the wind | Most sternway | Tacked | Greatest load over rating |
|---|---|---|---|---|---|---|
| on the course, her sheets flat (67.5° off, 54.7° apparent, 4.7 kn) | refused | stays | 35 s | 1.39 kn | 687 s | 0.48, the mizen yard |
| kept full for 7 minutes (54.8°, 44.8°, 4.0 kn) | taken | the same | 28 s | 1.09 kn | 681 s | 0.49, the mizen yard |
| luffed a point by hand (`come up`, then 60 s), the check then passing | taken | the same | 29 s | 1.16 kn | 681 s | 0.49, the mizen yard |
| trimmed and kept full (74.4°, 56.8°, 6.4 kn) | taken | the same | 27 s | 0.07 kn | 680 s | 0.72, the great yard |

- **She stays from every road,** and from the one the check refuses as well, once it is lifted.
- **From the course with her sheets flat** she is 6 s later through the wind than luffed a point
  first, with 0.2 kn more sternway, and tacked 6 s later.
- **The owner's "steer her upwind a bit and then call tack"** is one point here, 61 s of
  steering, and the tack then runs as it does from full and by.
- **No part passes 0.72 of its rating, and no strain line is said.** For the base, in 15 kn from
  full and by: through at 35 s with no sternway, tacked in 601 s (7-683's), the greatest load
  0.34.

### 25.6 `tack ship to <course>`, and `put her about`

**`tack ship to <course>`.** The engine has no such form. `tack ship to ENE` answers
"'tack ship' was understood, but a heading belongs with 'steer'." The tack with a course is
`steer` on a course of the other tack (chapter 2's table: "nearer the wind than six points, on
the other tack: put about or worn for that tack"). Its tack carries `course_deg`, which the
check's second half lets through. In 22 kn, from §25.1's state, `steer ENE` runs so:
- 0 s: "ENE (68°) lies across the wind's eye from her head; she is put about for it. All hands
  about ship."
- 1 s: "Luff up and brace up: she is brought by the wind to go about."
- 67 s: "Ready about ...".
- 99 s: her head through the wind, with 1.70 kn of sternway at most.
- 750 s: "Tacked; braced up on the larboard tack, heading ENE (68°), the course ordered."
- The greatest load is 0.48, the mizen yard.

So the course's road is the owner's own way, built: it brings her by the wind first, then tacks.

**`put her about` in 22 kn,** from the same state, is refused in the same words: "She is not
close-hauled; bring her by the wind before going about." At 22.0 kn the mean wind is not over
`LATEEN_TACK_KN`, so the choice is the tack, and the tack's check refuses it. It is the same
refusal by another road.

**`put her about` in 25 kn wears her, rightly, by A1c's rule. It is neither the refusal nor a
ship that cannot stay.**
- **The wear:** "Put about: wearing, the wind 25 knots: a lateen is not put in stays in a strong
  wind." Worn in 636 s, the time 7-683 pins; the wear has no close-hauled check.
- **She can stay there.** `tack ship` is obeyed with A1c's warning: "The wind 25 knots: a
  lateen is not put in stays in a strong wind; she is put in stays as ordered." From the course,
  kept full and trimmed alike, she stays: her head through at 25 s, 0.08 to 0.44 kn of sternway,
  tacked at 720 to 722 s. The great yard reaches 0.91 of its rating as her head goes through, and
  no strain line is said.
- **So the wear is the lead's ruling A1c,** of 2026-11-18, on Forfait 1788 p. 119: taken aback,
  her lateens cost the masts or the yards. `steer ENE` in 25 kn wears her by the same rule.

### 25.7 Her section in the primer (item 2)

`2dda766` writes her into `docs/primer/28-the-ships.md`, as the Diana's builder wrote hers, and
nothing in any other chapter:
- her two rows in the list;
- her name in the chapter's opening sentence;
- her section, "The tartanes", with a console line.

It covers, each figure her measure on this tree:
- **What she is:** Forfait's *Humble* on Chapman's plate, her rig, her ten and the
  guarda-costa's thirty-four and guns, and the tops' words.
- **Her lateens:**
  - shifted round their masts in going about, the trader's ten one after the other and the
    guarda-costa's thirty-four together;
  - her tack in about ten minutes in 15 kn and her wear in nine, the guarda-costa's tack in six
    (7-683);
  - worn over 22 kn, with the warning's line.
- **The bad hand:**
  - 3.96 kn against 4.19 by the wind in 15 kn, and `shift the mainsail` in some nine minutes
    (7-684);
  - the seaman's choice: on a short board, stand on upon the bad hand, and the next tack, left,
    puts the lateens on the good hand again without a shift. Measured: tacked twice leaving them,
    both lateens are on the good hand;
  - `leave the lateens in stays` and `shift the lateens in going about`, with her practice's
    line.
- **The tréou**, with its accent, "a square sail set flying in a blow" (Falconer 1780, TREOU):
  - set in the mainsail's stead, with its line;
  - 4.6 kn under it before 15 kn against 4.3 under plain sail (7-688);
  - `set the tréou` with the accent checked at the prompt.
- **Her boat:**
  - towed astern on its painter, and its reading;
  - its words when towed too fast;
  - `go to the boat` refused with way on, in its words, and veered astern again.

Each order and line was checked at the prompt on this tree, and the primer's tests and the tests
that read it pass (§25.10). No `orders` fence was added: her file is not among
`tests/test_primer.py`'s ships, which is not in my row. Her section's order blocks are plain, as
chapter 26's are.

**A correction to `2dda766`'s message:** it names "her truths 7-683, 7-684 and 7-686" where the
tréou's is 7-688. 7-686 waits on A8. The message stands, for nothing is rebased or forced; this is
its correction.

### 25.8 The lead's nudge 118: truth 7-800's mend on the trunk

Package 130's mend of truth 7-800 is on the trunk at 8b15d672: the truth's game now runs in a
fresh process. `…/pkg-90` is at 106308c5, carrying it. I have not merged it now. The merge for my
hash comes after the two engine hashes (§24.8), and the mend comes with it. Truth 7-800 passed in
both of my whole fast tiers on 496e8f5 and 8c83da6 (§24.6), and in this section's (§25.10).

The one red on the repository's push check, `tests/test_mends_126.py::test_truth_7_778...`, is
package 126's, on the newer Linux and on Windows. In my container both its cases passed in each of
my whole fast tiers since §22 (on c228bda, 946c3cf, 496e8f5 and 8c83da6), and in §25.10's.

### 25.9 What the owed list keeps, for her hash

As §24.8, with one line changed: T-9's tack in 22 knots waits on the owner's choice of mend for
the check, for every ship (nudge 117), and its clause stays unwritten until that is built. It is
not owed before my file.

### 25.10 The tests

- **The head, `2dda766`,** in §13.3's six chunks, with `tests/test_downloads.py` in the last,
  compared test by test with 8c83da6's run (§24.6):
  - **9,868 tests: 9,859 passed, none failed, 9 skipped and xfailed,** as on 8c83da6.
  - 5 node ids left and 5 came: chapter 28's five `orders` blocks, each two lines lower for her
    two rows in its table (lines 42, 50, 62, 71 and 83 now 44, 52, 64, 73 and 85). All pass.
  - Her section's three blocks, a line of the log, a plain block of orders and a console line,
    are not `orders` blocks, so no test runs them.
  - No test that passed on 8c83da6 fails here.
- **Before the commit,** the primer's readers alone:
  - `tests/test_primer.py`, `tests/test_tartane.py` and `tests/test_helm_kind.py`: 1,202 passed;
  - the agents', downloads', grammar book's, in-world, whole-lateen, parity, knowledge and
    server tests: 575 passed, 1 xfailed.
- **Truth 7-800** passed in the last chunk in 10.7 s (10.6 s on 8c83da6). **Truth 7-778's two
  cases** passed: 59.6 s and 0.41 s (52.1 s and 0.39 s on 8c83da6). Nudge 118's red on the push
  check did not show in mine.
- **No ship file and no Python file changed** in 2dda766, so the generator's `cmp` and ruff
  stand as §24.6 left them.
- **Every file is LF only.** The primer is written a paragraph to a line, and my lines keep its
  form. No line I added, and neither commit's message, names a model or its maker.


## 26. The lead's nudges 119 to 130: the package's branch merged at eeef8a52, her proofs on it, T-9's tack, 7-685 in bands, her heave-to in a fresh breeze, and the slow tests over every ship file

**Nudge 119.** 06b65dd5 is on the trunk at 0fb6af8c, and `…/pkg-90` carries it at eeef8a52. It
brings five things:
- the fill-away's cast for a whole-lateen hull;
- the tréou and the great lateen never standing together, even through a belay;
- a lateen hull's words true from her anchor;
- `trim sails` on the bad hand never sheeting a whole lateen onto its mast;
- the tow's belay words.

The nudge asks me to merge it and run my proofs on it: her four roads by night, her proof from
rest on the eight points, and the tréou's lines against §22.2's. It asks to be told if anything
of hers moves against my measures.

**Nudge 121** (trunk c76c387e): the lead has read §25.
- **Item 1.** T-9's clause is written now, by her own road: kept full and by in 22 kn, then
  `tack ship`. What her own tack strains is measured and pinned. It does not wait on the owner's
  choice.
- **Item 2.** The fault of today's ships stands as the lead carried it, and is narrower for my
  measure. Nothing is asked of me.
- **Item 3.** The settle road's swing in 22 kn is every ship's. If a truth of mine settles by
  that road in 22 kn and so pins a state no seaman's order puts her in, it is re-settled by
  `keep her full`, old beside new.
- **Item 4.** Her bad hand was aback in 23 of 28 winds on the trimmed road, but that was measured
  on the old engine. It is to be re-run on eeef8a52, and again on the engine's small hash when it
  lands. My hash reports the figures on the tree she joins.

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at eeef8a52 | `b6c7dac11c8c60ec132f24905eba99bd2b405e18` | `docs/dev/TuningNotes.md`, the one conflict |
| T-9's tack in 22 kn, and 7-689 in 22 kn settled kept full (nudge 121, items 1 and 3) | `43583d8678e2985e4410bfb4a5aa32ed78aeaf04` | `tests/test_tartane.py`; `docs/design/Design-Ship-Tartane.md` (T-9); `docs/dev/TuningNotes.md` |
| 7-684's record of the trim on the bad hand | `9a86e17cb2655a6b557e75b51f501166c2e1a2e2` | `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| 7-685 in bands, and the cast's guard over the files with no whole lateen (nudge 123; found by the base tier) | `b6cc06c5b848007deb98ffcc5d1e27943b01f255` | `tests/test_tartane.py`; `tests/test_lateen_whole.py` (her rows, as in §18.3); `docs/design/Design-Ship-Tartane.md` (T-5); `docs/dev/TuningNotes.md` |
| the guarda-costa's era note true on every day of the range (nudge 124's run, the range's audit) | `fd759e2082cfef792214cb1904e5d7e9107e47be` | `tools/ships/tartane.py`; `data/ships/coastguard-tartane.yaml` (by the generator); `docs/design/Design-Ship-Tartane.md`; `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

**Nudge 123** (trunk 867ffaa4): the engine's small hash c36e0002 is at the lead's gate, and my
hash still waits for it to join. Two items are mine:
- **Item 1.** The engine's survey on c36e000 found whole-lateen hulls that will not lie to in a
  fresh breeze. On her files that was by night alone, short-handed: the trader in 25 kn and the
  guarda-costa in 30. What is owed before her file is only that this is never silent and never a
  trap. I am to measure on her files:
  - (a) the lines the player is given when `heave to` does not hold by night, and whether the
    failure and the way out are said;
  - (b) whether she holds by night once all hands are called first;
  - (c) whether `shorten sail`, or her great lateen taken in first, makes her lie to.

  If the order is accepted and she runs off with no word, that is a fault owed before her file,
  the engine's to build; I report it and do not build it. If the failure is said and the way out
  is true and at hand, it is seamanship, and her primer section says it.
- **Item 2.** Truth 7-685 by day is pinned where it holds, 10 to 20 kn, inside truth 12's band.
  In 25 and 30 kn she lies steady at 59 degrees off and never aback, but at 1.85 and 2.19 kn,
  over the band's 1.6. Those are pinned as measured, in a band of her own, declared, and said in
  her design.

**Nudge 124:** the *Concepción* failed at the gate on a slow test that runs over every hull, in a
file not hers. Every slow test that runs over every ship file or every hull is to be run with
`--slow` on my hash, whole, and the files run listed with their counts (§26.11).

**Nudge 130:** an item added to my hash, to be done only once the *Diana*'s c7456bfb is on the
trunk and I am told `…/pkg-90` carries it. It is to correct two lines of hers that come with
her, in `docs/dev/TuningNotes.md` and `docs/design/Design-Ship-Diana.md` §4.3. Both say the
reader's 12-knot beat is not reproduced, and both are now untrue. They are to say that it
reproduces on the reader's road, by the timing of the tacks, and that `keep her full and by` is
the way out. **Received; nothing done for it yet, as the nudge says.** `…/pkg-90` was c77b7cf5 at
the nudge, and I have not merged it.

**In short:**
- **Nothing of hers moves against my measures.** Every figure that moved, moved where the
  engine's mend says it should. Her four roads by night match the engine's own table to the
  hundredth. Her proof from rest on the eight points, the tréou's lines and 7-689 on the course
  are unmoved.
- **Her four roads by night:** 900 s after filling away she is now under way in all four. On her
  course in three, she makes 4.06, 1.72 and 3.67 kn; in the fourth, 59.9 degrees off, 1.22 kn.
  Before the merge she was under way in one road of four.
- **The tréou through a belay:** in 16 roads on her two files she never stands under both. On
  2dda766 she did in 12, for 489 to 584 s.
- **From her anchor and at a belay of her boat,** her words are now true of what she carries.
- **T-9's tack is written** (item 1). Kept full and by in 22 kn, `tack ship` tacks her in 685 s,
  and no part comes to its rating. The three greatest loads are her great yard's 0.73 for a
  second at the wind's eye, her topsail's cloth 0.55 and her mizen yard's 0.52. Each is pinned.
- **7-689 in 22 kn is settled kept full** (item 3). There alone, the compass course left her
  sheets flat. Its figures are now 0.96 and 0.33, old 0.71 and 0.25. Its other three winds stand.
- **7-685 by day is pinned on both files in five winds** (nudge 123, item 2). In 10, 15 and 20
  kn she is within truth 12's band. In 25 and 30 kn she is in her own band: steady at 60 degrees
  off, never aback, at 1.87 and 2.18 kn (the trader) and 1.83 and 2.21 (the guarda-costa).
- **By night in a fresh breeze** (nudge 123, item 1), on her branch:
  - **the trader** heaves to and holds in 20 to 35 kn, on either watch;
  - **the guarda-costa's failure is sometimes said and sometimes not.** In 3 of 8 roads, "Hove
    to" is said and she then lies abaft the beam at more than a knot of sternway, with nothing
    more said for an hour. Where the failure is said, ten minutes on, it names no way out.
  - **The cause is her sheets.** Her one trim, made while she swung with her sail going up, left
    them flat. The way out is `trim sails` before heaving to, and it holds her in 11 of 12 roads.
    The game never says it.
  - **So, by the lead's rule, it is the engine's fault, owed before her file.** I report it and do
    not build it. Of six hulls on the same road, none of today's lies off it while said to be hove
    to.
- **Nudge 124's whole slow run found the range's audit over two ceilings with her files,**
  in a tier none of my runs held (§26.11).
  - The guarda-costa's era note named years yet to come on the range's early days. It is mended
    at the cause and now says what holds on every day: `x-words:ship-words` is at its ceiling.
  - `u-ships` counts every ship file, so her two make it 21 against 19. Its ceiling is in
    `tools/range/audit-known.yaml`, which is not in my row, so I report it and have not edited
    it. **It is owed before her hash joins, and it is the lead's to rule.**
  - The run's other four failures are pace tests. Three of them fail as much on a tree without
    her files, for the container is under the floor today; the fourth passes alone.
- **The base tier found the engine's new cast guard failing on her two files.** It held that no
  committed file sets a whole lateen. It now ranges over the files with none, as its neighbours do.
- **Her bad hand, trimmed** (item 4), now holds her on her tack and on the bad hand in all 28
  winds, and `tack ship` takes her in every one. On the old engine her lateens left the bad
  hand in 24 of the 28, and 22 ended on the other tack (§25.3, corrected in §26.6).

### 26.1 The merge

- **I merged eeef8a52 into a scratch worktree first**, then into her branch. In each case the
  one conflict was `docs/dev/TuningNotes.md`, where both sides had appended a section at the end.
  I kept both, mine first, so no line of either side is lost.
- **The tree checks.** The merge's tree is the scratch merge's in every file but the report,
  and the report differs only by §25.
- **What it brings** (15 files): the engine's report, the lead's work packages and notes, and
  `freesail/evolutions/runner.py`, `scripts.py` and `orders/verbs.py`. It also brings their tests
  in `tests/test_boat_towed.py`, `tests/test_downloads.py`, `tests/test_lateen_whole.py` and
  `tests/test_yard_level.py`. No file of hers is in it.

### 26.2 Her proofs on the merge (nudge 119)

Each proof was run on 2dda766 (before) and on the merge, the same script on each tree.

**Her four roads by night** (truth 7-695's, §19.2's table): all hands, plain sail, `steer 202`,
`trim sails`, pipe down, heave to or the standing order, then fill away. Each cell is degrees
off and knots of headway, 900 s after filling away. 7-704's figures are 3 kn by order, and
1.5 kn by the standing order with the wind fallen to 6:

| | Starboard by order | Starboard standing | Larboard by order | Larboard standing | Under way |
|---|---|---|---|---|---|
| 2dda766, as §19.2's "as filed" | 41.8, -0.65 | 67.5, +1.72 | 40.2, -1.04 | 38.5, -0.40 | 1 of 4 |
| the merge | **67.5, +4.06** | 67.5, +1.72 | **67.5, +3.67** | **59.9, +1.22** | 4 of 4 by headway; 3 of 4 over 7-704's figures |
| the engine's report on its hash | 67.5, 4.06 | 67.5, 1.72 | 67.5, 3.67 | 59.9, 1.22 | the same |
| the merge, with §19.2's hand cast on top | 67.5, +3.70 | 67.5, +1.57 | 67.5, +3.50 | 56.2, +0.32 | 3 of 4 |

- **In three roads the game casts her itself:** "She comes up to the wind with no way on her;
  cast her head: the jib sheet to windward and ...", then "She has cast; draw the jib.". In the
  starboard's standing order she fills away by herself, and is never cast.
- **Every sail is set at 900 s,** on both trees.
- **The fourth road** is in 6 kn: 7.5 degrees nearer the wind than her course, at 1.22 kn. The
  engine says it, and does not mend it: the helm does not bear her the last 7.5 degrees there.
  It is under 7-704's 1.5 kn, which is the house's figure for that road. 7-695 asserts her calls
  for hands, not her way, and passes.
- **My hand cast,** §19.2's probe set on top of the game's, makes her slower in every road: 3.70
  against 4.06 kn, 1.57 against 1.72, 3.50 against 3.67, 0.32 against 1.22. The game's cast is
  enough, and my probe is not wanted beside it.
- **7-695's docstring recorded,** not asserted, that filled away she lies 20 to 45 degrees off
  at about a knot, her topsail left in the gear. That was untrue on 2dda766 as well: every sail
  was set there. It is written again to the merge's figures, with the old beside them (43583d8).

**Her proof from rest on the eight points** (§17.4's form: wind N 12 kn, seed 7, `set plain
sail` and `steer <course>`, the primer's trim at 900 s, then `wear ship` or `tack ship`; steady
wind and the default gusts): 32 runs, line for line the same on 2dda766 and the merge.

| | §17.4 (her file as committed then, before the re-cut) | 2dda766 and the merge |
|---|---|---|
| Takes her course from rest | on all eight points in both winds, 3.07 to 4.36 kn | on all eight in both, 2.59 to 4.37 kn |
| Wears from it | from all but one; in gusts from 045, "Could not wear" | from all eight in both, 227 to 546 s |
| Tacks from it | not run | from the five by the wind or abeam in both, 577 to 598 s; from the three abaft the beam, refused: "She is not close-hauled; bring her by the wind before going about." |

- Her tack now takes 577 to 598 s, where §17.4's scratch copy took 104 to 173. The difference
  is her lateens shifted round their masts (7-683's times, §23.2).
- The refusal from abaft the beam is the check's, as §17.4 had it.

**The tréou's lines** (§22.2's road: by the wind at 292.5 in 15 kn, plain sail 600 s): the same
on both trees, to the second, and in §23.1's words.
- The guarda-costa: the great lateen brailed up at 97 s, the tréou set flying at 266; then the
  tréou sent down at 113, the great lateen set at 161.
- The trader: her great lateen's setting belayed at 1 s, the tréou set at 138; then the tréou
  sent down at 92, the great lateen set at 232.

### 26.3 The engine's other mends, read on her files

**The tréou through a belay** (the engine's truth, run on her two committed files): plain sail
for 1,800 s, then `set the treou`, and 20 s on the taking-in of the mainsail belayed; and the
other way round. Each way takes four forms: `belay the …`, `belay taking in the …`, `belay take
in the …`, and the countermanding set. The figure is the seconds she stands under both of the
next 600:

| | 2dda766 | The merge |
|---|---|---|
| the trader, `set the treou`, the three belays | 509 s each | 0 |
| the trader, `set the mainsail` after it, the three belays | 576 s each | 0 |
| the guarda-costa, the same | 489 s and 584 s | 0 |
| the countermanding set, either way, both files | 0: the order refused ("The main lateen is already set."), and the brails gone on | 0: the taking-in belayed |

On the merge the lines are in her words: "Belayed taking in the mainsail; the mainsail left
set.", then "Belayed setting the treou: the mainsail stands, and the treou does not stand with it
on her mast.". The other way round, they read the same with the tréou and the mainsail changed
over.

**From her anchor** (Carrick Road, `get under way`, both files): the same seconds on both trees.
The words are now true of what she carries:
- "Let fall! Sheet home! Hoist away the topsail. Man the bars; heave round!" (old: "..., the main
  boom steadied over to larboard. ...");
- "She has paid off; right the helm, draw the jib, brace round the topsail yard." (old: "..., haul
  aft the main sheet, ...").

**Her boat's errand belayed** (the Rade of Brest, as Falmouth is hostile to her; `send the boat
ashore`, belayed 5 s on):
- **The belay's words** now read "Belayed sending the boat; the helm and the yards left as they
  stand, the boat veered astern again on her painter.". The old words ended "at hoist out", of a
  boat she never hoists out. Her boat is in tow 120 s on, on both trees and both files.
- **Not yet true:** 55 s after the belay her dealings still say "... she is at the booms. Send her
  again when you please.". That is the towed boat's errand stood down, in the engine's small
  hash. It waits there, as §24.8 has it.

**`trim sails` on the bad hand** is §26.6, with nudge 121's item 4.

### 26.4 T-9's tack in 22 knots (nudge 121, item 1)

**The road.** Seed 7, by the wind on the starboard tack under plain sail. The settle's orders are
the truths' own, with `keep her full` given among them, so that she is kept full while her sail
goes up (§26.5). Then `tack ship`, measured from the order to 120 s after "Tacked". The measure
takes every part's load over its rating, each tick: spars, lines and sails.

**What she does.** She lies 83.4 to 83.6 degrees off at 7.07 to 7.09 kn over the settle's last
two minutes. The check passes, and she is tacked in 685 s, with nothing warned, aback or carried
away. The three greatest loads:
- her great yard, 0.73 at 29 s, for a second as her head passes through the wind's eye, before
  "Let go and haul" (at 30 s);
- her topsail's cloth, 0.55 at 31 s;
- her mizen yard, 0.52 at 177 s, as its lateen is shifted.

**Pinned** (new, `test_truth_7_689_her_own_tack_in_22_knots_kept_full_and_by_strains_no_part_to_its_rating`,
with `OWN_TACK_22`):
- she is tacked, and nothing refuses or fails;
- no part reaches its rating;
- the three greatest are those three, each a tenth either way about the measure;
- nothing is warned, and nothing carries away.

It runs in 3.3 s, in the fast tier.

**Old:** the design's JUDGEMENT "her own tack in 22 knots strains nothing", unwritten while the
check refused her on the course (§23.4, corrected in §25.1). Her design's T-9 row now carries the
measure, old beside new.

**The same road in other winds** (TuningNotes): in 15, 20, 21, 23 and 25 kn she is tacked in 603
to 733 s, and no part reaches its rating. The topsail's cloth and the mizen yard rise smoothly
with the wind. The great yard's second at the wind's eye comes in 20, 22 and 23 kn, not in 21 or
25: where that second falls depends on her way and the tick. That is why its pin is a tenth and
no tighter, and why the topsail and the mizen yard are pinned beside it. The plan's A1d row has
"under 22 kn in stays the yards at 0.55 to 0.60 of their ratings" (JUDGEMENT). Her mizen yard is
under it, and her great yard over it for that one second.

**Kept full after the compass settle instead** (§25.2's road, her sheets still flat from it),
she lies 54.8 off at 4.01 kn and is tacked in 681 s: the topsail 0.50, the mizen yard 0.49, and
the great yard under them. That start is not a seaman's (item 3), so it is not the truth's.

### 26.5 Truth 7-689 in 22 knots, settled kept full (nudge 121, item 3)

Of her truths, only 7-689 and 7-683 settle in winds over 20 kn: 7-689 in 15, 22, 28 and 35 kn,
and 7-683's `put her about` in 25. I measured the settle's end in each of 7-689's winds by both
roads:

| Wind | On the course: off, knots, the great lateen's chord, the check | Kept full: the same | 7-689's great yard and mainmast, course / kept full |
|---|---|---|---|
| 15 kn | 67.5, 3.99, 28.0°, passes | 86.6, 5.37, 39.3°, passes | 0.403, 0.136 / 0.484, 0.161 |
| **22 kn** | **69.6, 3.80, 8.0°, fails** | **83.4, 7.07, 39.0°, passes** | **0.710, 0.248** / **0.963, 0.326** |
| 28 kn | 67.5, 6.87, 28.3°, passes | 81.4, 8.15, 38.7°, passes | 1.338, 0.451 / 1.476, 0.496 |
| 35 kn | 67.5, 7.98, 29.1°, passes | 77.2, 8.99, 36.2°, passes | 2.004, 0.675 / 2.122, 0.719 |

- **Only in 22 kn does the course road pin such a state** (§25.1). The settle's trims, made
  while she swung with her sail going up, left her sheets flat: the great lateen at 8°, the
  mizen at 20.5°, the jib at 15°. She was off her course at 3.8 kn, and the check failed. No
  seaman's order puts her there.
- **In 15, 28 and 35 kn** the same road leaves her on her course, trimmed to 28° to 29°, with
  the check passing. Those cases stand as they were.
- **7-683's 25 kn** leaves her trimmed too (§25.1), and stands.
- **The 22-kn case is re-settled kept full** (`TAKEN_ABACK_KEPT_FULL`). Its pins are now 0.96
  and 0.33 of their ratings, aback at 10 s, nothing warned. Old: 0.71 and 0.25, aback at 19 s.
  Its docstring, her design's T-9 row and the notes give both. With the old road back, the case
  fails: 0.71 is outside its new band.
- **The cases kept full in 15, 28 and 35 kn** are measured for the comparison and not pinned.
  Kept full she lies 77 to 87 degrees off, for her trims read the wind as she lies and the helm
  keeps her outside the luff they give (§25.2). So the four winds are not all on one road, and I
  say so in the truth's comment. Putting all four on `keep her full` would move three pins the
  lead has not asked to move. That is the lead's word.

### 26.6 Her bad hand, trimmed, on the merge (nudge 121, item 4)

§25.3's scan was run again on the merge: the same 72 runs, by the same script.

| | 2dda766's engine (§25.3) | The merge |
|---|---|---|
| The trimmed road on the bad hand, 28 winds from 8 to 35 kn: where she ends | her lateens on the good hand in 23: on the other tack in 21, back on her own in 2; on the other tack with them mixed in 1; on her tack and the bad hand in 4 | **on her tack and the bad hand in all 28**, 72.7 to 78.1 degrees off, 2.46 to 8.10 kn |
| `tack ship` after it | refused in 25, 27, 30 and 33 kn | **taken in all 28** |
| Every other road and branch of the 72 | | **unmoved**, to the tenth |

**§25.3 corrected.** Old: "in 23 she ends on the other tack, her lateens on its good hand, and
in 1 with them mixed". New, read from the same runs: in 23 her lateens end on the good hand, 21
of them on the other tack and 2 back on her own; in 1 she is on the other tack with them mixed.

**Her bad hand kept full and trimmed**, from the scan, each cell degrees off and knots:

| Wind | `keep her full` | Trimmed and kept full |
|---|---|---|
| 8 kn | 70.5, 2.34 | 78.1, 2.46 |
| 15 kn | 70.3, 4.30 | 76.7, 4.40 |
| 22 kn | 72.8, 6.11 | 76.8, 6.19 |
| 25 kn | 69.2, 6.51 | 75.2, 6.65 |
| 35 kn | 68.0, 7.98 | 72.7, 8.10 |

**7-684's road** (15 kn, `tack ship and leave the lateens`, 900 s, then `trim sails` every two
minutes for fifteen minutes):
- on the merge she is never aback, and holds her course at 67.5 off, 3.57 kn, against 3.96
  untrimmed;
- on 2dda766 she was aback four times, at 104, 355, 593 and 700 s, and came across the wind at
  1.33 kn.

The trims brace her topsail yard in from 64° to 56°. That is the engine's bad-hand yard trim,
said in its report and coming in the small hash. 7-684's docstring recorded "taken aback three
times". It is written again to the merge's figures, with the old beside them (9a86e17). These
figures are on eeef8a52. When the small hash lands they are run again, and my hash reports them
on the tree she joins.

### 26.7 Her heave-to in a fresh breeze, by night (nudge 123, item 1)

Measured on her branch (9a86e17, the engine at eeef8a52). The engine's survey ran on c36e000,
which is not on it.

**The road** is 7-695's, made fresh:
- the trader of `tests/test_hands.py` at 02:00, the wind westerly at the figure from the start;
- plain sail set by all hands on SSW 202, 68 degrees off, `trim sails` once at 600 s, then piped
  down to the watch;
- then `heave to`, run for 900 s.

Each road's lie is the mean of its last five minutes. The tables are in TuningNotes, under the
lead's nudge 123.

**The trader** heaves to and holds in 20, 25, 30 and 35 kn on both watches, 71 to 76 degrees off
at 0.3 to 1.0 kn of headway, and is never aback.
- Her starboard watch's four begin it short ("Only four hands to heave to; there are no more on
  deck."). Her larboard watch's three call all hands ("All hands! (to heave to)").
- In 25 and 30 kn she holds the same way with all hands called first, with `shorten sail` first,
  and by day at 14:00.
- The survey's trader in 25 kn is not reproduced on her branch.

**The guarda-costa** (her watch is not short; no line says so), the order given as she is:

| Wind | Starboard watch | Larboard watch |
|---|---|---|
| 20 kn | "Hove to" at 93 s; then 101 degrees off at 1.22 kn of sternway, nothing more said | the same, at 90 s |
| 25 kn | holds, 70 off, 1.1 kn | holds, 66 off, 1.2 kn |
| 30 kn | at 600 s, "Could not heave to: ..."; then aback | "Hove to" at 158 s; then 90 off at 1.3 kn of sternway, nothing more said |
| 35 kn | at 600 s, "Could not heave to: ..."; then aback | the same |

**(a) The lines.** Either of two:
- **The failure said:** ten minutes after the order, "Could not heave to: she would not lie to on
  the starboard tack, the wind on the starboard quarter, abaft the beam; the topsail left aback
  and the helm amidships.", then "Her sails aback; she had no way on to lose.". It names no way
  out.
- **Silent:** "Hove to on the starboard tack, topsail to the mast, helm a-lee." at 90 to 158 s, and
  then she pays off past the beam. In 20 kn on the starboard watch I watched for an hour. She lay
  95 to 107 degrees off at 0.9 to 1.45 kn of sternway for 3,600 s, with nothing more said, and
  the game kept her hove to (`kept_s` 3,508).

**(b) All hands called first** changes nothing on the guarda-costa. The lines are the same: in 20
kn hove to and then off the beam, silent; in 30 and 35 kn the failure said. In 30 kn on the
larboard watch the silent lie becomes the failure said. The trader needs nothing.

**(c) `shorten sail` first** (all hands reef her topsail, in 547 s): no help. In 20 kn she is
again silent off the beam, and in 30 kn on the larboard watch she is "Hove to" at 82 degrees with
no way. In 30 and 35 kn the failure is said. **Her great lateen taken in first** is worse. In
every road run she fails at 600 s, said, and is aback: the guarda-costa in 20 to 35 kn and the
trader in 25 and 30, on both watches.

**The cause is her sheets.** The one `trim sails` is given while she swings with her sail going
up on her compass course, 36 to 88 degrees off.
- It leaves the guarda-costa's great lateen at 9.8 degrees in 20 kn and 8.0 in 30, and her jib
  at 15. In 25 kn it leaves her trimmed, at 29.8, and there she holds.
- The trader's sheets come out trimmed in 20, 25 and 30 kn (her great lateen at 25.3 to 34.1).
- This is the road's swing, the family of 7-689's 22 knots (§26.5) and the lead's carried
  fault 27.

**The way out that works:**
- **`trim sails` again first,** 300 s before `heave to`: she holds in 11 of 12 roads (20, 30 and
  35 kn, both watches), 59 to 61 degrees off at 1.1 to 1.7 kn. The twelfth, 35 kn on the
  larboard watch, fails, said.
- **Sail made kept full,** `keep her full` in place of `steer 202`: she holds in all six of 20,
  30 and 35 kn, 69 to 70 degrees off at 0.9 to 1.1 kn.

**Today's ships on the same road** (starboard watch, 20, 25 and 30 kn):
- the brig, the cutter and the topsail schooner each heave to and lie 46 to 62 degrees off;
- the bilander's order waits behind her topgallants, still being set by her watch, and that is
  said ("'Heave to' will follow 'brace the fore yard', which the hands are still at.").

None of them lies off the wind while said to be hove to.

**By the lead's rule**, the silent road is a fault: the order is accepted, and she lies off the
wind making sternway with no word.
- **On this road it reaches her alone of the six hulls.** It is owed before her file, and is the
  engine's to build, small.
- **Her watch is not short**, so calling all hands is not the way out for her. Two mends would
  meet it:
  - the hove-to watch says so when she pays off past the beam;
  - the failure line names the way out it can see, her sails trimmed for the wind, then `heave to`
    again.
- **I report it and have not built it.** Her primer section is not written for it either: its
  way out is true and at hand, but not said. The sentence I would add, once the engine says it,
  is: "In a fresh breeze, trim her sails before you heave her to: a sheet hauled flat while she
  came up leaves her great lateen holding her head off, and she will not lie to."

### 26.8 Truth 7-685 by day, in bands (nudge 123, item 2)

7-685's road by the wind (seed 7, wind N, `brace sharp up`, the settle; `heave to`): her speed at
+300 s, then her head off the wind over the ten minutes after. The figures are re-measured on
her branch.

| Wind | The trader, starboard tack | The guarda-costa, larboard tack | Pinned |
|---|---|---|---|
| 10 kn | 0.79 kn, 59.7 to 60.0 degrees | 0.78, 59.9 to 60.2 | truth 12's band |
| 15 kn | 1.14, 60.0 to 60.1 | 1.15, 59.6 | truth 12's band |
| 20 kn | 1.51, 59.8 to 59.9 | 1.49, 60.0 | truth 12's band |
| 25 kn | 1.86, 60.0 to 60.1 | 1.82, 60.0 | her own: 1.87 and 1.83 |
| 30 kn | 2.18, 60.1 | 2.21, 60.4 to 60.5 | her own: 2.18 and 2.21 |

- **Her own band, declared** (`HOVE_TO_OWN_KN`, and her design's T-5): steady 45 to 65 degrees
  off, hove to and never aback, as truth 12's. Her speed at +300 s, and every second of the ten
  minutes after, is within a tenth either way of the measure. The measure is her greatest speed
  in those ten minutes.
- **Old:** 15 kn alone, within truth 12's band, and T-5's "or her own band, argued".
- **The lead's 1.85 and 2.19 kn** (the survey on c36e000) lie inside her bands.
- **On the other tack** each file gives the same to the hundredth, in 20 and 30 kn.
- **Not pinned:**
  - 12, 18 and 28 kn, all in line (in TuningNotes);
  - 22 kn, where the trader's compass settle leaves her sheets flat, as 7-689's did (§26.5), and
    she falls off to 95 to 125 degrees. The guarda-costa holds there at 1.63 kn.
- **The cases:** ten, each 4 to 9 s in the fast tier. Old: two.

### 26.9 Found by the base tier: the engine's cast guard on her files

`tests/test_lateen_whole.py::test_truth_filled_away_with_no_way_on_her_no_ship_without_a_whole_lateen_casts`
came with the merge.
- **The fault.** It ranges over every committed file, and its first assertion is that none sets
  a whole lateen. Her two files do, so it failed on them in the base tier (b6c7dac) and on
  nothing else.
- **The mend.** It now ranges over `NO_WHOLE_LATEEN`, as the file's other guards of a ship with no
  whole lateen do. That is the rule of her rows in this file since §18.3.
- **Her own cast** is §26.2's proof on her four roads by night, matching the engine's own table.
- **Now:** 19 cases, all passing; old 21, two failing.

### 26.10 What the owed list keeps, for her hash

From §24.8, done here:
- the fill-away's cast, proven on her in the four roads by night and from rest on the eight points;
- the tréou through a belay;
- `trim sails` on the bad hand;
- the anchor's words;
- T-9's tack in 22 knots;
- 7-685 by day in bands (nudge 123).

What it keeps:
- after the engine's small hash (7-687's figure, the towed boat's errand stood down, the doubled
  strain words, the bad-hand yard trim, the cast's ten-minute watch, and an order given during a
  cast obeyed):
  - 7-687 written as her truth;
  - her boat's errand stood down, read again: "she is at the booms" (§26.3);
  - the bad-hand scan and 7-684's road, run again (§26.6);
  - her heave-to in a fresh breeze, run again on the tree she joins (§26.7);
- the engine's word on the silent heave-to (§26.7), and her primer's sentence once it is said;
- on her hash, nudge 124's slow tests over every ship file, whole, again (§26.11);
- `u-ships`'s ceiling, 19 to 21 with its reason, the lead's to rule and to name whose edit it is
  (§26.11);
- nudge 130's two lines of the *Diana*'s, once c7456bfb is on the trunk and `…/pkg-90` carries
  it;
- 7-682 and 7-686 after A8;
- at my live look, with the owner: the frame's empty water astern while her boat is away, and
  the 28%;
- then `…/pkg-90` merged again, the fast tier against its base, and her hash.

### 26.11 Nudge 124: the slow tests over every ship file, whole, and what they found

**How the files were found.** A search of `tests/` for `data/ships` or `glob(` finds 154 files,
most of them naming one ship's file. The 40 that range over the folder or the catalogue are:
- those that glob the ship folder;
- those that read `freesail.world.ships.DESCRIPTIONS`;
- the lead's eight;
- three more found by reading the rest of the globs: `tests/test_downloads.py`,
  `tests/test_ship_particulars.py` and `tests/test_view_action.py`.

`tests/test_tartane.py` was run with them, for her own slow tier: 41 files, each whole, on
b6cc06c, by `python -m pytest -n 4 -p no:cacheprovider -o addopts="--dist loadgroup" --slow`.

**The result: 4,708 tests, 4,694 passed, 6 failed and 8 xfailed,** in 6,537 s on four workers.

| File | Tests | Of them slow | Passed | Skipped or xfailed | Failed | Seconds, its tests' sum |
|---|---:|---:|---:|---:|---:|---:|
| `tests/test_bellerophon.py` | 171 | 21 | 171 | 0 | 0 | 417 |
| `tests/test_bill_by_fit.py` | 42 | 0 | 42 | 0 | 0 | 10 |
| `tests/test_bill_marines_and_flag.py` | 58 | 0 | 58 | 0 | 0 | 11 |
| `tests/test_boat_towed.py` | 69 | 0 | 69 | 0 | 0 | 96 |
| `tests/test_canvas.py` | 36 | 3 | 36 | 0 | 0 | 61 |
| `tests/test_check_viewer_guns.py` | 24 | 0 | 24 | 0 | 0 | 8 |
| `tests/test_diana.py` | 62 | 0 | 62 | 0 | 0 | 213 |
| `tests/test_downloads.py` | 20 | 0 | 20 | 0 | 0 | 51 |
| `tests/test_driver.py` | 82 | 0 | 82 | 0 | 0 | 110 |
| `tests/test_gale.py` | 31 | 0 | 31 | 0 | 0 | 70 |
| `tests/test_helm_kind.py` | 48 | 0 | 48 | 0 | 0 | 35 |
| `tests/test_hull_form.py` | 104 | 0 | 104 | 0 | 0 | 9 |
| `tests/test_known_truths.py` | 909 | 286 | 897 | 8 | 4 | 19,468 |
| `tests/test_lateen_whole.py` | 328 | 0 | 328 | 0 | 0 | 313 |
| `tests/test_lying_to.py` | 40 | 6 | 40 | 0 | 0 | 323 |
| `tests/test_magazine.py` | 54 | 0 | 54 | 0 | 0 | 9 |
| `tests/test_mends_75.py` | 18 | 0 | 18 | 0 | 0 | 42 |
| `tests/test_neufchatel.py` | 59 | 1 | 59 | 0 | 0 | 73 |
| `tests/test_pole_mast.py` | 32 | 0 | 32 | 0 | 0 | 25 |
| `tests/test_probes_90.py` | 92 | 0 | 92 | 0 | 0 | 11 |
| `tests/test_profile.py` | 103 | 0 | 103 | 0 | 0 | 8 |
| `tests/test_profiles.py` | 43 | 0 | 43 | 0 | 0 | 18 |
| `tests/test_range_audit.py` | 56 | 11 | 54 | 0 | 2 | 1,791 |
| `tests/test_rig_geometry.py` | 51 | 3 | 51 | 0 | 0 | 37 |
| `tests/test_schooner_mast.py` | 80 | 0 | 80 | 0 | 0 | 20 |
| `tests/test_settee.py` | 75 | 0 | 75 | 0 | 0 | 92 |
| `tests/test_ship_loader.py` | 49 | 0 | 49 | 0 | 0 | 5 |
| `tests/test_ship_particulars.py` | 24 | 0 | 24 | 0 | 0 | 6 |
| `tests/test_ships.py` | 32 | 0 | 32 | 0 | 0 | 212 |
| `tests/test_ships_hierarchy.py` | 10 | 10 | 10 | 0 | 0 | 200 |
| `tests/test_stores.py` | 9 | 0 | 9 | 0 | 0 | 29 |
| `tests/test_strain.py` | 36 | 4 | 36 | 0 | 0 | 21 |
| `tests/test_subtypes.py` | 89 | 2 | 89 | 0 | 0 | 84 |
| `tests/test_take_up_at_anchor.py` | 44 | 32 | 44 | 0 | 0 | 362 |
| `tests/test_tartane.py` | 56 | 1 | 56 | 0 | 0 | 117 |
| `tests/test_the_ship_herself.py` | 19 | 0 | 19 | 0 | 0 | 68 |
| `tests/test_three_decks.py` | 32 | 0 | 32 | 0 | 0 | 31 |
| `tests/test_view_action.py` | 105 | 0 | 105 | 0 | 0 | 95 |
| `tests/test_view_geometry.py` | 1,381 | 0 | 1,381 | 0 | 0 | 1,384 |
| `tests/test_viewer_action.py` | 53 | 0 | 53 | 0 | 0 | 24 |
| `tests/test_yard_level.py` | 82 | 0 | 82 | 0 | 0 | 74 |
| **41 files** | **4,708** | **380** | **4,694** | **8** | **6** | **26,035** |

**Two functions among the slow tests range over hulls:**
- in `tests/test_take_up_at_anchor.py`, the anchor's every-hull case,
  `test_a_ship_taken_up_asleep_at_her_anchor_is_laid_at_it_on_every_hull`: 32 cases, 4 of
  them hers, all passed;
- truth 7-762, the fleet goes about shortened: 66 cases over a table of eleven of today's hulls,
  which does not hold hers. All passed.

**Two of the six failures are hers: the range's audit.**
- **The tests:** `tests/test_range_audit.py`'s `test_the_sampled_sweep_is_the_known_list` and
  `test_the_full_sweep_is_the_known_list_exactly`. With her files, each is over two ceilings of
  `tools/range/audit-known.yaml`:
  - `u-ships`, 21 against 19;
  - `x-words:ship-words`, 19 against 18.
- **Why no run of mine saw them.** Both sweeps are in the slow tier alone (their `tree` and
  `sampled` fixtures), and my slow runs were her own files' tier.
- **`x-words:ship-words` is mended at the cause** (fd759e2).
  - The guarda-costa's era note, served on every day of the range, named the navy's years (1802
    to April 1805) and the work's (2023). On a day before 1802 those are facts yet to come.
  - It now says "a vessel of the coastguard (Winfield et al., pp. 168-169)", true on every day.
    "The Treasury's" alone would be untrue from 1802 to April 1805. The years stand in her
    module's comment and in her design.
  - The trader's note names 1788 and 1768 alone, both before the range, and is not counted.
  - Only `data/ships/coastguard-tartane.yaml` moved, by the generator, two lines. The other twenty
    files are byte for byte. Its readings' class, the note's first clause, is unchanged.
  - Measured on fd759e2: 18, at its ceiling.
- **`u-ships` is not mine to move, and is owed before her hash joins.**
  - It counts every ship file. The list's own reason: "no change of data clears a count of every
    ship file" (the ship schema has no key for a year).
  - Its mend is the ceiling raised by two, `most: 19` to `most: 21`, with the reason's count
    carried on: "... the nineteenth; the tartane's two (package 90), the twentieth and
    twenty-first". That is as the *Diana*'s builder raised it by one for her file (4dec517).
  - **`tools/range/audit-known.yaml` is in neither my row nor the card's "May change", so by the
    stop rule I have not edited it.** It is the lead's to rule, and to name whose edit it is.
  - On fd759e2 both sweeps fail on that count alone. The file's whole run had 56 tests: 54 passed
    and the 2 sweeps failed, in 1,831 s. The sampled sweep alone failed the same way.

**Four of the six are pace tests, none of hers.**
- **The tests:** three of truth 51's floor of 500 ticks a second, which is half the build
  machine's measured 1,000: the gate's day under systems, the same with the region loaded, and
  7-159's convoy of six. The fourth is 7-284's tide blend, against a quarter more than the
  eleven gauges alone.
- **Alone, one at a time, with nothing else running, on fd759e2:** 7-284 passes, as it does in
  every fast tier. The three fail at 479, 401 and 387.
- **On the package's branch at eeef8a5,** which has no file of hers, the same three fail at 433,
  440 and 381, and truth 51's own floor at 488. On mine, minutes later, they fail at 461, 487, 375
  and 473.
- So the container runs under the floor today, with her files or without them. These are the
  timing tests package 128 is to take out of the ordinary tiers. I have not touched them.

### 26.12 The tests

- **The base, `b6c7dac` (the merge),** in §13.3's six chunks, compared test by test with
  2dda766's run (§25.10):
  - **9,920 tests: 9,909 passed, 2 failed, 9 skipped and xfailed.**
  - 52 node ids came with the merge and none left:
    - 35 in `tests/test_lateen_whole.py`;
    - 15 in `tests/test_yard_level.py`;
    - one in `tests/test_boat_towed.py`;
    - one in `tests/test_downloads.py`, 7-800's second case.
  - The two that failed are the engine's cast guard on her two files (§26.9). No test that passed
    on 2dda766 fails here.
- **The head, `b6cc06c`,** in the same six chunks, compared with the base:
  - **9,927 tests: 9,918 passed, none failed, 9 skipped and xfailed.**
  - 4 node ids left: the cast guard's two on her files, which it no longer ranges over (§26.9),
    and 7-685's two by tack alone.
  - 11 came, and all pass: 7-685's ten, by tack and wind (§26.8), and T-9's tack (§26.4).
  - No test that passed in the base fails in the head.
  - The new tests take 3.2 to 4.1 s each, T-9's tack 3.5 s.
- **Truth 7-800's two cases** passed in the last chunk: 23.6 s and 25.4 s (19.6 s and 21.0 s on
  the base).
- **Truth 7-778's two cases** passed: 60.9 s and 0.47 s (68.5 s and 0.72 s on the base).
- **Nudge 124's slow tests over every ship file, whole, on b6cc06c:** 41 files, 4,708 tests: 4,694
  passed, 6 failed and 8 xfailed. The files, their counts and the six are in §26.11.
- **Her slow tier, from the same run:** `tests/test_tartane.py` and `tests/test_probes_90.py`
  whole, and her four anchorage cases: **152 passed**. That is §24's 143, with 7-685's ten in
  place of its two and T-9's tack.
- **After fd759e2,** the era note's mend:
  - `tests/test_range_audit.py` whole with `--slow`: 54 passed, and the two sweeps failed on
    `u-ships` alone (§26.11);
  - the files that read her ship file: `tests/test_tartane.py`, `test_ships.py`,
    `test_the_ship_herself.py`, `test_ship_loader.py`, `test_profile.py`, `test_subtypes.py` and
    `test_lateen_whole.py`, 673 passed; `test_probes_90.py`, `test_neufchatel.py`,
    `test_helm_kind.py` and `test_downloads.py`, 218 passed.
- **The harbour's slow tier, on fd759e2:** its 18, the list §11 ran, passed in 347 s.
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed,
    on b6cc06c and again on fd759e2. Between them, only `data/ships/coastguard-tartane.yaml` moved;
  - ruff is clean;
  - every file I touched is LF only;
  - no line I added to a Python file is over 100 characters;
  - no added line, and none of this section's commits' messages, names a model or its maker.

## 27. The lead's nudge 132: the `u-ships` line, opened to me

**Nudge 132** (trunk 53746dce): the lead has read §26.
- **(A)** The guarda-costa's heave-to by night is item 3 of the engine's list: the engine's, not
  mine. My file waits for it, and I change nothing to work round it.
- **(B)** `tools/range/audit-known.yaml` is opened to me for the `u-ships` line alone.
  - Each ship's builder sets that line in her own hash, and whichever ship joins second sets the
    sum. The *Concepción* makes 20, and my two make 21 without her or 22 with her.
  - Its reason's count is to be carried on, as the *Diana*'s builder carried it (4dec517).
- **Mine to carry, each said old beside new:** the mend to her era note and the change to the
  cast guard.
- **My hash waits on three things:**
  - the engine's successor to c36e0002, which was sent back;
  - the heave-to fix in it;
  - the *Diana*'s two lines of nudge 130, once she is on the trunk.
- **Meanwhile:** no hash. I may set the `u-ships` line now, and re-run the bad hand (nudge 121,
  item 4) on the engine's successor when it lands.

| What | Commit | Files |
|---|---|---|
| the `u-ships` line, 19 to 21 (nudge 132, B) | `36ab9871d659a98a2c6fdad1327810f2f4602b7a` | `tools/range/audit-known.yaml` (that line alone, opened to me); `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

### 27.1 The line

- **Old:** `most: 19`, its reason ending "18 before the Diana's file (package 90), the
  nineteenth".
- **New:** `most: 21`, its reason ending "... the nineteenth; the tartane's two (package 90), the
  twentieth and twenty-first".
- **Nothing else in the file moved:** the diff is that one entry's two lines.
- **If the *Concepción* joins first,** her line makes it 20, and mine, joining second, sets 22.
  I will read it again on the tree my hash joins and say so here.

### 27.2 What is carried, old beside new

`docs/dev/TuningNotes.md`, under "Package 90, the tartane":
- **the era note** (nudge 124's subsection). Old: "the Treasury's coastguard (the navy's from 1802
  to April 1805: Winfield et al. 2023, pp. 168-169)". New: "a vessel of the coastguard (Winfield
  et al., pp. 168-169)". `x-words:ship-words` is old 19 and new 18, at its ceiling;
- **the cast guard** (nudge 123's subsection). Old: over every committed file, where her two
  failed its first assertion in the base tier on b6c7dac. New: over `NO_WHOLE_LATEEN`, as the
  file's other guards of a ship with no whole lateen range;
- **the `u-ships` line** (nudge 124's subsection, with this nudge's bullet): old 19, new 21.

Her design says the era note's change too (`docs/design/Design-Ship-Tartane.md`, the
coastguard's doctrine, 2026-11-29).

### 27.3 The heave-to by night

As §26.7 left it, and nothing changed for it. The guarda-costa's silent case is the engine's
item 3. Her primer sentence waits until the engine says the way out.

### 27.4 The tests

- **`tests/test_range_audit.py` whole with `--slow`, on 36ab987: 56 passed,** both sweeps among
  them, in 1,700 s on four workers. On fd759e2: 54 passed, and the two sweeps failed on
  `u-ships` alone (§26.11).
- **No ship file, test or Python file changed in this step,** so §26.12's other runs stand as they
  were.
- **The file's diff is that entry's two lines,** LF only. No added line, and neither of this
  section's commits' messages, names a model or its maker.

### 27.5 What the owed list keeps, for her hash

§26.10's, with these changes:
- `u-ships`'s ceiling is set (§27.1). On the tree her hash joins, it is read again and set to
  the sum if the *Concepción* is in first;
- the engine's successor to c36e0002 replaces "the engine's small hash" in every line of it. That
  covers 7-687, her boat's errand stood down, the bad-hand scan and 7-684's road, and her
  heave-to by night, run again on the successor when it lands;
- the heave-to fix in it is now named as one of the three things her hash waits on.

## 28. The lead's nudge 134: the package's branch merged at cb5ac42b, and the *Diana*'s two lines of nudge 130

**Nudge 134:** the *Diana* is on the trunk, merged at ae27a6d7, and `…/pkg-90` carries her at
cb5ac42b. I may now merge it and correct her two lines of nudge 130, as they were sent.
- **The owner's word on `tack ship`:** no change. Fault 36 is closed, and T-9's clause, written by
  the full-and-by road (§26.4), stands.
- **The trunk's push check is green** on Linux and Windows. A failure in a checks run of mine is a
  new one, and I am to say what it is.
- **My hash still waits** on the engine's successor to c36e0002, with the heave-to. The order of
  joining:
  1. fault 38's hash;
  2. the *Concepción*;
  3. the successor;
  4. her.
- **When the *Concepción* joins,** the `u-ships` sum is mine to set to 22.

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at cb5ac42b | `f876103d76f50faedc1a98f38b4a741327479b6d` | none in conflict |
| the *Diana*'s two lines of nudge 130 | `1bf4ba338008ce901f99eb8bf274dc07fa80e785` | `docs/dev/TuningNotes.md` (her line, in "The Diana: where she is the worse for her key"); `docs/design/Design-Ship-Diana.md` §4.3 (her line) |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

### 28.1 The merge

- **What it brings,** against eeef8a52, the last merge's base: 16 files.
  - The *Diana*'s slack in stays, as merged: `tools/ships/diana.py`, and `data/ships/corvette-20.yaml`
    with `slack_in_stays: true`.
  - Two comments, in `freesail/api/readings.py` and `freesail/evolutions/scripts.py`, that now
    name her as the one file that sets it.
  - Their tests, in `tests/test_diana.py`, `tests/test_known_truths.py`, `tests/test_mends_126.py`
    and `tests/test_ship_loader.py`; and the lead's documents.
  - No file of hers. No code that runs changes, and the one key that moves is the *Diana*'s, which
    her files do not set. So nothing in it reaches her, and her proofs of §26.2 stand as run.
- **No conflict.** `docs/dev/TuningNotes.md` and `docs/primer/28-the-ships.md` merged on their own.
  Her section and her two rows in chapter 28, and her notes, are as they were.
- **The generator** on the merged tree gave all twenty-one files byte for byte as committed, the
  *Diana*'s new file among them.

### 28.2 The *Diana*'s two lines (nudge 130)

Both came with her, and both said the reader's 12-knot beat, with `brace sharp up` alone after
each tack, was not reproduced. Both now say it reproduces on the reader's road, by the timing of
the tacks, and that `keep her full and by` is the way out. Each keeps its old words beside the
new.
- **`docs/dev/TuningNotes.md`, "The Diana: where she is the worse for her key":**
  - Old: "That B beat is not reproduced here. At nine seeds it makes as many tacks with the key
    as without. ... The reader's script was not to hand; the difference is for the lead."
  - New: the road, in the nudge's words.
    - **The scene:** her file; the wind from the north at 12 kn with the default gusts; seeds 7,
      11 and 23; from 292.5 at 4 kn.
    - **The settle:** `set plain sail` and the brace, then `trim sails` every 120 s.
    - **The beat:** two hours of 1,200-s legs, each tacked and braced.
  - The figures, over the three seeds:
    - the trunk, 10 tacks made and 3 missed;
    - with her key, 5 made, 6 missed and 3 refused;
    - with `keep her full and by` after each brace, 12 and 1 on the trunk and 11 and 1 with her
      key, at about 7.5% less ground;
    - on her builder's road, 15 and 3 on both.
  - Why: her slow tack ends her about 62 degrees off at about 2 kn, held on that compass
    heading. The wandering wind leaves her pinched, 54 to 57 degrees off at 1.5 to 2.5 kn twenty
    minutes on.
- **`docs/design/Design-Ship-Diana.md` §4.3:**
  - Old: "Not reproduced: ... Here, at nine seeds, it makes as many tacks with the key as
    without. That difference is for the lead."
  - New: reproduced on the reader's road, by the timing of the tacks, with the same why and
    figures, and `keep her full and by` the way out.
- **The figures are the reader's, as the nudge gives them;** I have not run the road myself, and
  each line says whose they are. Words alone: no pin moves.

### 28.3 The tests

- **The fast tier on 1bf4ba3,** in §13.3's six chunks, compared test by test with b6cc06c's
  (§26.12):
  - **9,927 tests: 9,918 passed, none failed, 9 skipped and xfailed,** the same node ids with the
    same outcomes.
  - The merge's test changes are in bodies only, and every one passes.
  - 1bf4ba3 adds words alone to the merge f876103, so this run is the merge's base and my head
    at once.
- **Truth 7-800's two cases** passed in the last chunk: 20.7 s and 22.0 s (23.6 s and 25.4 s on
  b6cc06c). **Truth 7-778's two cases** passed: 62.0 s and 0.48 s (60.9 s and 0.47 s).
- **Her slow tier on 1bf4ba3:** `tests/test_tartane.py` and `tests/test_probes_90.py` whole, and
  her four anchorage cases, **152 passed**, as on b6cc06c.
- **The range's audit whole with `--slow` on 1bf4ba3:** 56 passed, both sweeps among them, with
  `u-ships` at 21 (§27).
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - every file I touched is LF only;
  - I changed no Python file;
  - no added line, and neither of this section's commits' messages, names a model or its maker.

### 28.4 What the owed list keeps, for her hash

§27.5's, with these changes:
- nudge 130's two lines are done (§28.2);
- `u-ships`'s sum is set to 22 once the *Concepción* joins;
- the order of joining is fault 38's hash, the *Concepción*, the engine's successor, then her.

## 29. The lead's nudge 136: the package's branch merged at 34a2569a, package 129 with it

**Nudge 136** (trunk 9e1b4b2d): the trunk carries package 129, merged at af670a32.
- **What it is:** far traders weighing and sailing, the chart's tiles, a King's ship's signals,
  and the first action's checkpoint.
- **What it changes:** `freesail/world/brains.py`, `chart.py`, `signals.py`, `core/replay.py`,
  `ui/server.py`, `ui/console.py`, `tests/conftest.py`, three test files and the notes. No ship
  file and no evolution.
- **What it asks of me:** to merge the trunk in before the hash I report; `…/pkg-90` carries it
  at 34a2569a. A notes conflict is kept whole on both sides.
- **What moves:** one shipped scenario's far ships, *merchant-schooner-plymouth*'s. A test that
  reads its log would see it.
- **My order stands:** after fault 38, the *Concepción* and the successor with the heave-to.

I merged it now rather than at the hash, to find early anything of hers it moves. A far ship at
anchor now weighs by the weather and the hour, and her hull can be drawn as a far fisherman in
her home port.

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at 34a2569a | `5179e5d5105db9ec45cab4475fa66921be09b2cd` | none in conflict |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

### 29.1 The merge

- **What it brings,** against cb5ac42b: 18 files.
  - The six engine files named above.
  - `tools/checkpoint_holders.py`.
  - `tests/conftest.py`, with ten new slow rows.
  - `tests/test_checkpoint.py`, `tests/test_console.py`, `tests/test_harbour.py`, and the new
    `tests/test_weigh_signals_checkpoint.py`.
  - The lead's documents and the notes.
  - No file of hers.
- **No conflict.** `docs/dev/TuningNotes.md` and `tests/conftest.py` merged on their own. In
  `tests/conftest.py`, her 7-695 row (§19) stands where it was, beside package 129's ten.
- **The generator** on the merged tree gave all twenty-one files byte for byte as committed.
- **The chunks:** `tests/test_weigh_signals_checkpoint.py` is new, so I added it to the first
  files chunk. Every test file and every fast truth is in a chunk.

### 29.2 The tests

- **The fast tier on 5179e5d,** in §13.3's six chunks, compared test by test with 1bf4ba3's
  (§28.3):
  - **9,934 tests: 9,925 passed, none failed, 9 skipped and xfailed.**
  - 7 node ids came and none left, all package 129's, and all pass:
    - in `tests/test_weigh_signals_checkpoint.py`: truth 7-790's three, 7-792 and 7-795;
    - in `tests/test_console.py`: 7-798;
    - in `tests/test_harbour.py`: 7-794.
  - No test that passed on 1bf4ba3 fails here, hers among them.
- **Truth 7-800's two cases** passed in the last chunk: 20.5 s and 21.9 s (20.7 s and 22.0 s on
  1bf4ba3). **Truth 7-778's two cases** passed: 55.5 s and 0.41 s (62.0 s and 0.48 s).
- **Her slow tier on 5179e5d:** `tests/test_tartane.py` and `tests/test_probes_90.py` whole, and
  her four anchorage cases, **152 passed**, as before.
- **The harbour's slow tier on 5179e5d:** its 18, the list §11 ran, passed in 294 s. Package 129's
  new slow rows are not among them.
- **At this step's end:**
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - I changed no file but this report;
  - no added line, and neither of this section's commits' messages, names a model or its maker.
- **Noted for the successor, from the engine's report 0ce3ab69** (nothing done yet):
  - Under the successor in scratch, one of her pins moves:
    `test_set_the_treou_takes_her_great_lateen_in_first_and_she_never_stands_under_both[tartane.yaml]`.
  - The cause is c36e0002's whole party setting her great lateen sooner: by 600 s it is set, not
    still going up.
  - She still never stands under both.
  - I re-pin it, old beside new and measured myself, when I merge the successor.

### 29.3 What the owed list keeps, for her hash

§28.4's, unchanged. Package 129 is in her tree, and the next merge, for the engine's successor,
brings whatever comes after it.

## 30. The lead's nudge 141: the engine's b830cb46 merged, her tréou case re-pinned, truth 7-687, and never left where no order she is told serves her

**Nudge 141** (trunk 75945ffa): the engine's b830cb46 is on the trunk, merged at 8f415f97. It
brings:
- the all-lateen heave-to;
- the sheet pick;
- a cast's sail left aback, said;
- the whole party at a lateen's halyard.

`…/pkg-90` carries it at 90934a0c.
- **Now:** merge it, and re-pin her tréou case old beside new, for the whole party sets her
  great lateen sooner.
- **My hash still waits** for the engine's next hash, a list of four on the heave-to's way out.
  The reader found that `wear ship` does not serve a hull drifting astern near the wind, and probes
  left in irons with no order named.
- **Item 2, carried by my hash:** show, on her two files, by day and by night from 6 to 35 kn,
  after a failed heave-to and after a cast that gives up, that she is never left where no order
  she is told serves her. If a file of hers is so left, that state is the engine's to mend before
  she joins: report it, and do not build round it.
- **Before my hash:** the trunk merged in, and `u-ships` to 22 once the *Concepción* has joined.

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at 90934a0c | `212874a22b7229e5c440e85e5115bf74691682e4` | none in conflict by text; three guards of `tests/test_lateen_whole.py` by meaning (§30.1) |
| her tréou case re-pinned | `0126148a87acb592b9fbb242f8c62c8f01a824ae` | `tests/test_tartane.py`; `docs/dev/TuningNotes.md` |
| truth 7-687, the bad hand on the successor, and item 2 measured | `1a9127660e8efb26f509b09eadd22405ef832030` | `tests/test_tartane.py`; `docs/design/Design-Ship-Tartane.md` (T-7); `docs/dev/TuningNotes.md` |
| the forereaching runs' first way in the notes, 1.8 to 2.3 kn | `4fd1347e76c64263463d73139f565db0b8ef7c47` | `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

**In short:**
- **On her files the heave-to's failures are said, and the way each names serves her.**
  - Hove to and held in 120 of the 144 runs, she lies to, 59 to 83 degrees off, never abaft the
    beam, and `fill away` fills her in every one.
  - Where it fails, in 14, "'Wear ship' fills her on the other tack" is said, and `wear ship` does.
  - After `fill away` with sternway on her, she casts and fills in every run.
  - A cast that gives up, three times in 30 kn, names no order and needs none: she is steady on
    her course by herself about three minutes after it.
- **But in ten runs she is left where no order she is told serves her,** and that is the engine's
  to mend before her file joins.
  - The runs: in 35 kn, six of the trader's eight and three of the guarda-costa's; in 30 kn, one
    of the guarda-costa's.
  - She is said "hove to no longer" and told only that her helm keeps her full and by.
  - Her topsail is still to the mast, and she lies 60 to 68 degrees off at 1.5 kn.
  - `fill away` is refused ("She is not hove to.") and `full and by` changes nothing. `trim sails`
    and `brace sharp up`, which do serve, are not named.
  - I report it, and have built nothing round it.
- **Her tréou case** moves with the whole party, as the engine's report found; she never stands
  under both.
- **Truth 7-687 is written:** her trader's watch calls all hands for her great sail, and the
  guarda-costa's needs no one.
- **Her bad hand** on the successor holds her tack and the bad hand in every wind, and `tack ship`
  takes her. Every figure of the scan moved, by the sheet pick.

### 30.1 The merge

- **What it brings,** against 34a2569a: 14 files.
  - `freesail/evolutions/runner.py`, `scripts.py`, `freesail/orders/verbs.py`,
    `freesail/physics/strain.py` and `freesail/world/dealings.py`.
  - Their tests, in `tests/test_boat_towed.py`, `tests/test_lateen_whole.py` and
    `tests/test_yard_level.py`.
  - The lead's documents and the notes.
  - No file of hers.
- **No conflict by text.** The three test files, with my rows in them, merged on their own, and my
  rows stand. My change to the cast guard (§26.9) stands too.
- **One conflict by meaning,** which ruff found (F821).
  - Three of the engine's new guards in `tests/test_lateen_whole.py` range over `SHIP_FILES`,
    which my branch took out in §26.9, when its one user moved to `NO_WHOLE_LATEEN`. The three:
    - `test_no_committed_file_is_trimmed_as_a_lateen_hull_by_the_wind`;
    - `test_no_ship_of_today_carries_a_whole_lateen_so_none_is_all_lateen`;
    - `test_fill_away_is_refused_to_every_ship_of_today_not_hove_to_as_before`.
  - Each claims "today's nineteen", and none of them is true of her two files, which set a whole
    lateen.
  - I resolved it in the merge as §18.3's rule has it: each ranges over `NO_WHOLE_LATEEN`, its
    docstring saying so, old beside new. The merge's message says so.
- **On the merged tree,** before the re-pin:
  - `tests/test_lateen_whole.py`, `tests/test_boat_towed.py`, `tests/test_yard_level.py`,
    `tests/test_tartane.py` and `tests/test_probes_90.py`, with `--slow`: 886 passed and 1 failed,
    the tréou case nudge 141 names;
  - the generator gave all twenty-one files byte for byte.

### 30.2 Her tréou case re-pinned

`test_set_the_treou_takes_her_great_lateen_in_first_and_she_never_stands_under_both[tartane.yaml]`,
measured on her branch after the merge, on the test's own road (seed 7, 15 kn, by the wind at
292.5, `set plain sail` and 600 s).

| | Old (her watch alone) | New (the whole party, b830cb46) |
|---|---|---|
| Her great lateen at 600 s | still going up | set |
| `set the treou` | its setting countermanded at 1 s ("Belayed setting the mainsail; the mainsail left furled."), the tréou swayed up at once, set at 138 s | the mainsail brailed up first ("taken in first, for the treou does not stand with it"), in at 139 s; the tréou swayed up then, set at 277 s |
| `set the mainsail` after it: the tréou in, the mainsail set | 92 s, 232 s | 92 s, **149 s** |
| Seconds under both | 0 | 0 |

The guarda-costa's case is unmoved, and the trader's lines now run as hers do. The engine's report
0ce3ab69 gave the same figures, in scratch.

### 30.3 Truth 7-687 (T-7)

Her great lateen's set is all hands' work where the watch on deck cannot man its whole party: the
lead's nudges 108 and 113, built in b830cb46.
- **The road** is the engine's whole-party test's, on her two files: seed 7, the trader off the
  Lizard. All hands set plain sail, the mainsail is taken in, the hands are piped down, then `set
  the mainsail`.
- **It is run** for each watch, by night (02:00) and by day (14:00).

| File | Her watch on deck | Said | The mainsail set |
|---|---|---|---|
| the trader | 3 to 5 | "All hands! (to set the mainsail)", then "Piped down; the <watch> watch has the deck." | 56 to 60 s |
| the guarda-costa | 14 to 18 | nothing | 47 to 48 s |

- **Pinned** in `tests/test_tartane.py` (eight cases), with the times in a band five seconds
  either way (`GREAT_SAIL_SET_S`).
- **Her design's T-7** says it, measured.

### 30.4 Item 2: never left where no order she is told serves her

**The road** is nudge 123's, the engine's own for its words of the way out (seed 7, the trader
off the Lizard, the wind westerly):
- all hands set plain sail on her course 68 degrees off: 202 on the starboard tack, 338 on the
  larboard;
- `trim sails`, then piped down to her watch;
- `heave to`, 900 s.

It was run on both files: by night and by day, each watch, both tacks, and 6, 8, 10, 12, 15, 20,
25, 30 and 35 kn, 144 runs.
- **Where it fails, or she is hove to no longer,** the order its line names is given as typed,
  and 900 s more.
- **Where she holds,** `fill away` at 900 s.
- **The cast's road,** the same 144: hove to 600 s, sternway put on her as the engine's cast guard
  puts it, `fill away`, 900 s. Where the cast gives up, 900 s more with no order.
- **Served:** under way for the last 60 s, 45 to 120 degrees off, with headway of at least 1.5 kn
  or 80 per cent of her way before the heave-to, whichever is less. In 6 kn she makes 1.35 to 1.44
  kn.
- **The probe's first bar** was 1.5 kn flat. It marked her light-air runs unserved, at 1.4 kn and
  her own speed, and it stopped at "no longer" instead of reading her after it. Those 18 runs were
  run again with the bar above; no run it served moves.

| What her heave-to came to | Runs | What she is told | Served |
|---|---|---|---|
| hove to, held: 59 to 83 degrees off, 0.6 kn of sternway to 1.5 kn of way; never abaft the beam | 120 | nothing more; `fill away` given | **120**: 20 cast, 19 drew, and 1 gave up and was steady on her course by herself 197 s after it |
| failed at 600 s, 25 to 35 kn: "Could not heave to: ... 'Wear ship' fills her on the other tack, and she stands on" | 14 | `wear ship` | **14**: 66.1 to 67.5 degrees off at 5.2 to 7.3 kn |
| "She forereaches at two knots ...: hove to no longer. The helm keeps her full and by." | 10 | no order | **none** |

| The cast's road | Runs | Served |
|---|---|---|
| hove to at 600 s, and `fill away` with sternway on her | 121 | **121**: 83 cast. 2 gave up, "She will not cast; draw the jib and trim the mizen as she lies.", the trader in 30 kn by day with the larboard watch on deck; each was steady on her course by herself 192 and 196 s after it, at 7.0 and 6.9 kn |
| not hove to at 600 s | 23 | the runs of the first table that failed or forereach, read there |

**The old fault is gone on her files.** By night, on 2dda766's engine, the guarda-costa was said
hove to while she lay abaft the beam with sternway, silent for an hour (§26.7). Held here, every
run lies to.

**The ten forereaching runs: left, the engine's to mend.**
- **The runs:** in 35 kn, six of the trader's eight and three of the guarda-costa's eight; in 30
  kn, one of the guarda-costa's, by night with the larboard watch.
- **What is said:** she is hove to, then "She forereaches at two knots, the wind on the starboard
  bow: hove to no longer. The helm keeps her full and by." It names no order, as the engine
  intends for a forereaching hull.
- **How she lies:** 60 to 68 degrees off at 1.45 to 1.5 kn, steady for fifteen minutes and more.
  The line was said when she made 1.8 to 2.3 kn, and she slowed to 1.5 within three minutes
  after it.
  Her topsail and tréou yards are still where the heave-to braced them: `trim sails` there says
  "Braced two yards to the wind". She is hove to in all but name.
- **What each order does, in a fresh world from that line** (the trader in 35 kn, the guarda-costa
  in 35 and in 30):
  - nothing: she lies so, at 1.5 kn;
  - `fill away`: refused, "Order not carried out ('fill away'): She is not hove to.";
  - `full and by`: "Helm ordered: keep her full and by.", and nothing changes;
  - `trim sails`: braced and trimmed, 6.5 to 7.6 kn within three minutes;
  - `brace sharp up` (the trader): 6.0 kn.
- **So she is told no order that serves her,** and the one a seaman would reach for, `fill away`,
  is refused. By the nudge's rule that state is the engine's to mend before her file joins. I
  report it, and I have built nothing round it.
- **Its cause, as I read it, not built:** in 35 kn her way hove to is about the forereaching mark
  itself (`way_off_kn`, 1.5 kn). The heave-to calls her forereaching while her yards still lie
  as it braced them, and says the helm keeps her on.
- The list of four the lead names may already hold it: `wear ship` near the wind, and in irons
  with no order named. This one is neither. It is by the wind, with way on her, said to be
  sailing, and lying to.

### 30.5 Her bad hand on the successor (nudge 121, item 4; nudge 132)

The same 72 runs of §25.3's scan. Every run moved, by the successor's sheet pick, and nothing of
her structure did.
- **On the bad hand, trimmed** (32 runs: 28 winds from 8 to 35 kn, four of them on both tacks):
  she holds her tack and the bad hand in every one, and `tack ship` is taken in every one. She
  lies 63.9 to 69.1 degrees off at 2.28 to 7.58 kn. Old (§26.6): 72.7 to 78.1 at 2.46 to 8.10.
- **On her own tack and good hand,** with 22 kn left out:
  - the course's road is 6 to 12 per cent faster: 2.41 kn against 2.16 in 8 kn, 4.47 against
    3.99 in 15, and 8.48 against 7.98 in 35;
  - trimmed and full and by, she lies 67.0 to 70.0 degrees off at 4 to 12 per cent less way. Old:
    75.0 to 83.5 degrees off.
- **In 22 kn** the compass road no longer leaves her sheets flat.
  - `tack ship`'s check passes there, 67.5 degrees off at 6.24 kn. Old: it failed, at 4.69 kn,
    and kept full she luffed to 54.8 degrees at 4.01 (§25.1, the lead's carried fault 27).
  - Not a pin: 7-689's 22-kn case is settled kept full (§26.5) and stands.

### 30.6 Her boat's errand stood down

The road of §26.3: at anchor in the Rade of Brest, `send the boat ashore`, belayed 5 s on, on both
files.
- **The belay's words,** as in §26.3: "Belayed sending the boat; the helm and the yards left as
  they stand, the boat veered astern again on her painter."
- **Her boat** is in tow 120 s on.
- **Her dealings now say** "The boat was not sent away for the prices and what news there is: the
  work to send her was belayed or could not be carried out; she is veered astern on her painter
  again ...". Old (§26.3): "... she is at the booms. Send her again when you please."
- So the towed boat's errand, stood down, is said and served truly: b830cb46's
  `freesail/world/dealings.py`. Nothing of mine moved for it.

### 30.7 The tests

- **The fast tier on 1a91276,** in §13.3's six chunks, compared test by test with 5179e5d's
  (§29.2):
  - **10,202 tests: 10,193 passed, none failed, 9 skipped and xfailed.**
  - 4 node ids left, all the engine's, in `tests/test_lateen_whole.py`:
    - the whole-party test's two, renamed;
    - the polacre's two hung tacks, moved to other seeds and winds.
  - 272 came, and all pass:
    - 262 in `tests/test_lateen_whole.py` and 2 in `tests/test_yard_level.py`, the engine's, among
      them the three guards of §30.1 over the nineteen;
    - 8 in `tests/test_tartane.py`, truth 7-687's.
  - No test that passed on 5179e5d fails here.
- **Truth 7-800's two cases** passed in the last chunk: 15.4 s and 16.1 s (20.5 s and 21.9 s on
  5179e5d). **Truth 7-778's two cases** passed: 41.1 s and 0.29 s (55.5 s and 0.41 s).
- **Her slow tier on 1a91276:** `tests/test_tartane.py` and `tests/test_probes_90.py` whole, and her
  four anchorage cases, **160 passed**: §29's 152 and 7-687's eight.
- **The probes of §30.4 and §30.5** ran on the merged tree, the engine's code as merged in 212874a.
- **At this step's end, on 4fd1347** (1a91276 and a figure in the notes):
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - every file I touched is LF only;
  - no line I added to a Python file is over 100 characters;
  - no added line, and none of this section's commits' messages, names a model or its maker.

### 30.8 What the owed list keeps, for her hash

§29.3's, with these changes:
- **done here:**
  - the merge of the engine's successor;
  - her tréou case re-pinned;
  - 7-687 written;
  - the bad-hand scan on the successor;
  - her heave-to in a fresh breeze, by day and by night, run again (§30.4);
  - her boat's errand stood down, read again (§30.6);
- **the ten forereaching runs** (§30.4): the engine's to mend, before her file joins;
- **the engine's next hash,** the lead's list of four on the heave-to's way out: then merged, and
  §30.4's two roads run again on it;
- **her primer's sentence on the way out,** once the lead has ruled the words (the successor's,
  by how she lies: `wear ship`, `full and by`, `fill away`);
- `u-ships` to 22 once the *Concepción* has joined;
- 7-682 and 7-686 after A8;
- the live look, with the owner;
- the trunk merged in, the fast tier against its base, nudge 124's slow tests over every ship file
  whole, and then her hash.

## 31. The lead's nudges 142 and 144: the ten runs waiting, fault 38's mend merged, and her rows in its tables

**Nudge 142** (trunk 063c29e0): the lead has read §30.
- **The ten runs** I reported and built nothing round are "right, and it is the engine's". They
  are now item 5 of the engine's list, in the same hash as its four: `fill away` is taken from an
  all-lateen hull said hove to no longer with a sail still aback, and fills her, and the line says
  how she is left and names the order that serves.
- **Mine, before I report my hash:** run the same ten runs on her two files against the engine's
  hash, and say the count. They are the trader's six and the guarda-costa's three in 35 kn, and the
  guarda-costa's one in 30 kn.

**Nudge 144** (trunk 2e06c38f): fault 38's mend is on the trunk (727837bb). A hull laid up, or
taken up at her anchor, is laid where she floats. `…/pkg-90` carries it at 23706757.
- **The order:**
  1. the *Concepción* reports, once;
  2. the engine's list of five, when its tiers are done;
  3. her, with `u-ships` at 22 if the *Concepción* has joined, and the ten runs.
- **Nothing to do yet;** `…/pkg-90` is merged before my hash.

I merged it now, as at §29, to find early anything of hers it moves. It moved four of fault 38's
tests, which range over the hull catalogue.

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at 23706757 | `047f69478ec53ed375e94df977c039a42f919ec9` | none in conflict |
| her rows in fault 38's tables | `5728e9efa0d44dab976f39182872ee38ecfe6079` | `tests/test_laid_afloat.py` (her rows, as §18.3 has it); `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md`; `docs/dev/TuningNotes.md` (a word corrected, §31.4) |

### 31.1 The ten runs, ready

The ten runs' arguments are kept for the engine's hash: her file, the wind, her tack, the hour,
the watch, each as §30.4 ran it. When `…/pkg-90` carries the hash, I merge it and run them on
§30.4's road:
- I read the line said when she is no longer hove to;
- I give the order it names, as typed;
- I judge her by §30.4's bar.

The count goes in that section. `fill away` from that state is tried on its own as well, as §30.4
tried it.

### 31.2 The merge

- **What it brings,** against 90934a0c: 60 files.
  - Fault 38's mend: `freesail/ship/schema.py`, `freesail/world/business.py`, `command.py`,
    `orders.py`, `regimes.py` and `ships.py`, where a hull laid up in ordinary is laid at her berth
    by her draught.
  - Its test, the new `tests/test_laid_afloat.py`.
  - `tools/fault38_proof.py`, `tools/test_census.py`, and the lead's documents.
  - No file of hers.
- **No conflict.** `freesail/world/ships.py` and `docs/dev/TuningNotes.md` merged on their own. Her
  two `DESCRIPTIONS` rows stand as they were.
- **The checks:** ruff is clean, and the generator gave all twenty-one files byte for byte.
- **First on a scratch merge, not committed:**
  - her slow tier, `tests/test_take_up_at_anchor.py` whole and `tests/test_laid_afloat.py` whole,
    with `--slow`: 275 passed and 4 failed, all four in `tests/test_laid_afloat.py` (§31.3);
  - her four anchorage cases, and every hull taken up asleep at her anchor, passed.

### 31.3 Her rows in fault 38's tables

The four that failed are of the fast tier, and are tables of today's files that her two
`DESCRIPTIONS` rows join, as §18.3's rule has it:
- `test_the_truth_s_cases_are_the_rule_s`: "tuple.index(x): x not in tuple", her stems not being
  in `BY_DRAUGHT`;
- `test_the_berth_by_the_chart_alone_at_each_port_of_the_four_regions[lisbon]` and `[oporto]`: the
  rule moves her from the mark, 105 m and 561 m for the trader, and the table does not list her;
- `test_the_berth_counts_over_the_four_regions`: Lisbon's moved set lacks her two.

**Her figures** (`regimes.figures_of_file`, both files): draught 2.38 m, length 18.47 m, cable
438.9 m.
- Her draught is between the lugger's 2.1 and the cutter's 2.6. Her length is beyond the cutter's
  15.2, so she swings a wider circle.
- **Measured** by the rule (`regimes.laid_up_berth`) at the 23 ports: both files are moved at
  Lisbon and Oporto, and lie at the mark at the other 21.
- **Each berth passes the tests' own readings:** she touches at the mark, and the berth is within
  a mile, floats her a fathom at the lowest of the tide, and is anchorable.

**Her rows,** in the *Concepción*'s form, read where her files are:
- `BY_DRAUGHT`: "coastguard-tartane" and "tartane" after the lugger;
- Lisbon's and Oporto's moved sets: both;
- `TARTANE_COUNTS`: 42 at the mark, 4 moved and 0 refused, added to `BERTH_COUNTS` where her stems
  are, as `THREE_DECKER_COUNTS` is where the three-decker's is.
- On a tree without her files every row is idle, as the *Concepción*'s are.

**The truth's own cases are unmoved.** She is neither the least nor the greatest at a laying-up
port's mark, and she is moved at none of the five laying-up ports.

**With her rows,** `tests/test_laid_afloat.py` whole with `--slow`: 79 passed. The *Concepción*'s
builder meets the same tables. Whichever of us joins second carries both.

### 31.4 The tests

- **The fast tier on 5728e9e,** in §13.3's six chunks, compared test by test with 1a91276's
  (§30.7). `tests/test_laid_afloat.py` is added to the second chunk of files.
  - **10,245 tests: 10,236 passed, none failed, 9 skipped and xfailed.**
  - No node id left.
  - 43 came, all fault 38's, in `tests/test_laid_afloat.py`, and all pass. Among them are the four
    her rows serve (§31.3).
  - No test that passed on 1a91276 fails here.
- **Truth 7-800's two cases** passed in the last chunk: 13.6 s and 14.9 s (15.4 s and 16.1 s on
  1a91276). **Truth 7-778's two cases** passed: 45.2 s and 0.29 s (41.1 s and 0.29 s).
- **Her slow tier on 5728e9e:** `tests/test_tartane.py` and `tests/test_probes_90.py` whole, and her
  four anchorage cases, **160 passed**, as §30.7.
- **`tests/test_laid_afloat.py` whole with `--slow`,** on the tree committed as 5728e9e: 79 passed.
- **A word corrected.** 5728e9e's message, and its note as first pushed, call the four tests of
  §31.3 slow. They are of the fast tier: none is marked slow, and all four ran and passed in it
  here. The note says so in this section's commit; the message stands as pushed.
- **At this step's end, on 5728e9e:**
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - every file I touched is LF only;
  - no line I added to a Python file is over 100 characters;
  - no added line, and none of this section's commits' messages, names a model or its maker.

### 31.5 What the owed list keeps, for her hash

§30.8's, with these changes:
- **done here:** fault 38's mend merged, with her rows in its tables;
- **the ten runs of nudge 142,** against the engine's hash of five, with the count said (§31.1);
- **the order of joining:** the *Concepción*, the engine's list of five, then her;
- `u-ships` to 22 once the *Concepción* has joined;
- fault 38's tables read again when the *Concepción* has joined, for her rows and the
  three-decker's;
- the rest as §30.8.

## 32. The lead's nudges 146 and 147: the engine's list of five merged, her ten runs on it, and item 1 of its list of three on her files

**Nudge 146** (trunk 51857d2d): the engine's list of five is on the trunk (9a877dd4), on the
reader's PASS; `…/pkg-90` carries it at c876139e. My report cbe401c5 is read, and agreed:
whichever of my hash and the *Concepción*'s joins second carries both ships' rows in
`tests/test_laid_afloat.py`, the rows only.
- **Now:**
  1. merge `…/pkg-90` at c876139e;
  2. make the ten runs on the five, as §31.1 has them, and say the count;
  3. add item 1 of the engine's new list on her two files: in my road, by night and by day, 6 to
     35 kn, each watch, how often a heave-to of hers fails with the topsail left aback, what she
     is told, and whether the order named leaves her topsail to the mast. It tells the engine's
     builder whether her files reach it.
- **My hash is reported once,** on a trunk that holds the engine's three (item 1 the mend, items 2
  and 3 tests), `u-ships` at 21, or 22 if the *Concepción* has joined.
- **Two clock tests** (`tests/test_replay.py`'s fingerprint on Linux, `tests/test_mcp_server.py`'s
  continued stand-by on Windows): if either fails once in a whole run of mine, I run it alone and
  say so.

**In short:**
- **The ten: 10 of 10.** Each is told the topsail is still to the mast and that `fill away`
  braces it full; `fill away` is taken and serves each.
- **Item 1 on my road:** 14 heave-tos of 144 fail, every one with the topsail left aback, every
  one told `'Wear ship'`; `wear ship` serves all 14 and leaves her topsail to the mast in none.
  Item 1's own line (`'Full and by'`) is said in none of 576 runs.
- **Beyond my road, from a broad reach, her files are left where no order she is told serves
  her (§32.4).** From 112 degrees off, 102 heave-tos of 144 fail with the topsail left aback and
  are told `'Wear ship'`. In 82 the wear is given up, saying nothing she sets fills her; in 2 it is
  refused; `fill away` is refused in all 84. `box her off`, named nowhere, serves every one of 22
  tried. It was so before the five; today's cutter on the same road is served every time. **By
  nudge 141's rule it is the engine's to mend before her file joins.** Reported, not built round.

**Nudge 147** (trunk 42ed850e), for knowledge: package 133, the handling of today's ships, holds
a whole lateen out of each of its changes. When it joins, the five boats get under way from the
grapnel under their standing lug, and the runner gives bracing and a manoeuvre hands first, on
today's ships alone. None of her tests reads a boat from the grapnel: the word is in none of
`tests/test_tartane.py`, `tests/test_probes_90.py` and `tests/test_boat_towed.py`.

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at c876139e | `e0af8c4c270c0ba3d38d1b25026efb5bba747573` | one by meaning: `tests/test_lateen_whole.py` (§32.1) |
| the ten runs and item 1 on her files, in the notes | `82da308c7f96151e230ccf38d952edab34503a83` | `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

### 32.1 The merge

- **What it brings,** against 23706757: 7 files.
  - The engine's list of five, in `freesail/evolutions/scripts.py`.
  - Its tests, in `tests/test_lateen_whole.py`.
  - The engine's report and the lead's documents.
  - No file of hers.
- **No conflict by text. One by meaning:** the engine's new guard of a wear given up,
  `test_a_wear_given_up_by_a_ship_of_today_says_what_it_said`, ranges over `SHIP_FILES`. This
  branch took that line out when the cast guard moved to `NO_WHOLE_LATEEN` (§26.9).
  - **Measured:** `scripts.lateen_wear_given_up` adds nothing for any committed file, hers
    among them, since a hull as loaded has no whole lateen set.
  - So its claim holds over every committed file. The line is restored where `…/pkg-90` has it,
    and the guard ranges over every committed file, as written.
  - I first narrowed it to `NO_WHOLE_LATEEN`, as at §30.1, and took that back on the measure:
    it would have loosened a guard that holds over all twenty-one.
- **A slip, mended before the commit:** with the merge staged and uncommitted, I ran `git stash`
  by mistake; it took the merge and its state. I made the merge again from c876139e, put the one
  line back, and checked the tree identical to the stash (`git diff stash@{0}`: no line) before
  dropping it. Nothing else was touched.
- **The checks on the merge:** ruff is clean; the generator gave all twenty-one files byte for
  byte; the nine tests the merge adds to `tests/test_lateen_whole.py` pass with `--slow`.

### 32.2 The ten runs, on the five

§31.1's arguments, on §30.4's road and bar, on e0af8c4 (`way146.py`, the road and bar of §30.4's
`way141.py`, with item 1's readings added):

| Her file, wind, tack, hour, watch | Told | `fill away` | 900 s on |
|---|---|---|---|
| the trader, 35 kn: six runs (larboard by night with the starboard watch, by day with both; starboard by night with the starboard watch, by day with both) | "She forereaches at two knots, the wind on the [larboard or starboard] bow: hove to no longer, the topsail still to the mast. 'Fill away' braces it full and fills her. The helm keeps her full and by." | taken; filled away 127 to 166 s after it | close-hauled 67 to 68 degrees off at 8.2 to 8.4 kn, the topsail braced full |
| the guarda-costa, 35 kn: three runs (larboard by day with the starboard watch; starboard by night with the larboard watch, by day with the starboard) | the same | taken; filled away 65 to 67 s after it | close-hauled at 8.0 to 8.4 kn |
| the guarda-costa, 30 kn, larboard by night with the larboard watch | the same | taken; filled away at 64 s | close-hauled at 6.6 kn |

**The count: 10 of 10 served.** `fill away` is the order named, so it is the order tried on its
own as well (§31.1). After it `fill away` is refused, "She is not hove to.", as it should be.
The other 134 runs on the road have the same lines as on 212874a, heave-to and after, line for
line.

### 32.3 Item 1 on her road

| Her heave-to on the road (144 runs) | Runs | What she is told | The order named, 900 s on |
|---|---|---|---|
| held | 120 | nothing; `fill away` given | served 120 |
| failed at 600 s, 25 to 35 kn, both files, by night (4) and by day (10) | **14** | every one "Could not heave to: she would not lie to on the [larboard or starboard] tack, the wind on the [larboard or starboard] [bow, beam, or quarter, abaft the beam]; the topsail left aback and the helm amidships. 'Wear ship' fills her on the other tack, and she stands on." | `wear ship` served 14, 66.1 to 67.5 degrees off at 5.2 to 7.3 kn on the other tack; **her topsail to the mast in none** |
| hove to no longer | 10 | the ten's line (§32.2) | `fill away` served 10; none to the mast |

- **Every failure of hers says the topsail is left aback** (14 of 14), and is told `wear ship`.
- **Item 1's line** ("..., and she forereaches at N knots. 'Full and by' keeps her on her
  course.") is said in none of the 144, nor in the 432 of §32.4. On her road her files do not
  reach it.
- "Her topsail to the mast" is read as the engine reads it (`scripts._yards_aback_for`): a square
  sail set on a yard braced for the other tack than the one she is on.

### 32.4 Beyond her road: from a broad reach

The lead asked for my road, and on it the answer is §32.3. To see whether her files reach item 1
elsewhere, I ran the same road at three more angles off the wind, 56, 90 and 112 degrees, all the
rest as before: 432 runs.

| Angle off | Held | Failed with the topsail left aback, told 'Wear ship' | Hove to no longer | Served |
|---|---|---|---|---|
| 56 | 84 | 43 (15 to 35 kn) | 17, told `fill away` | 144; none to the mast |
| 90 | 144 | none | none | 120; the other 24 in 6 and 8 kn, close-hauled 67 to 71 degrees off at 1.15 to 1.47 kn, slower close-hauled than her way on the beam that sets the bar |
| 112 | 42 (6 to 10 kn, and 20) | **102** (8 to 35 kn) | none | **7 in 900 s**: 5 of the 102, 2 of the 42 |

- **From 112 degrees off, the 102:**
  - every one fails at 600 s; at 900 s, when `wear ship` is given, she lies 76 to 105 degrees off
    with 1.6 kn of sternway to 0.3 kn of way, the topsail aback in every one;
  - `wear ship` is refused in 2, in 8 kn ("She has no way on her to wear: 0.4 kn through the
    water.");
  - it serves 17 within 1,800 s (5 within 900 s);
  - in 82 (10 to 35 kn, by night and by day, both files) it is given up at its 900 s: "Could not
    wear: she would not come round, nor pay off; nothing she sets fills her in this wind, and she
    lies as she is."; none of them is served;
  - in those 84, `fill away` is refused: "Order not carried out ('fill away'): She is not hove
    to.";
  - 900 s on, her topsail is still to the mast in 71 of the 102.
- **Tried from the give-up** (22 of the 82: each file, 10 to 35 kn, by night and by day, the
  larboard tack; each order on its own copy of the world, `replay.trial_copy`, the copy run on
  with no order matching the world itself, tick for tick):

  | Order | Served |
  |---|---|
  | none, `fill away` (refused), `wear ship` again | 0 of 22; the topsail aback in 18 |
  | `box her off` | **22 of 22** |
  | `full and by` | 19 of 22 |
  | `trim sails`, `brace sharp up` | 0 by the bar: she pays off and runs before it at 2.8 to 2.9 kn |
  | `let draw the jib` | 0 |

  Where the wear is refused (the two in 8 kn): `trim sails` and `brace sharp up` serve; `full and
  by` and `box her off` make 1.45 kn at 88 degrees off; nothing else.
- **The 40 held from 112 degrees off and not served** (6 to 10 kn): `fill away` fills her and she
  gathers way, then lies 67 to 75 degrees off at 0.9 to 1.5 kn through 1,800 s, told "Her sails
  lifting, ...: keep her away, or she will be taken aback." Under way and slow; not judged further.
- **Before the five** (on cbe401c): her 288 runs at 90 and 112 degrees have the same lines, heave-to
  and after, line for line.
- **Today's cutter** on the same road at 68, 90 and 112 degrees, 216 runs: held hove to in every
  one, and `fill away` serves every one.

**So:** on her road her files do not reach item 1. From a broad reach (112 degrees off, 10 to
35 kn, by night and by day, both files) they reach item 1's fault on another road:
- she is told `wear ship`, which gives up and says nothing she sets fills her;
- `box her off`, named to her nowhere, serves every case tried, and `full and by` 19 of 22;
- `fill away` is refused.

**By nudge 141's rule she is left where no order she is told serves her: the engine's to mend
before her file joins.** I report it and build nothing round it.

### 32.5 The tests

- **The fast tier on e0af8c4,** in §13.3's six chunks, compared test by test with 5728e9e's
  (§31.4):
  - **10,254 tests: 10,244 passed, 1 failed, 9 skipped and xfailed.**
  - No node id left.
  - 9 came, the engine's, in `tests/test_lateen_whole.py`, and all pass: among them the guard of a
    wear given up, over every committed file (§32.1).
  - **The one that failed is a clock test:** truth 7-284 (`tests/test_known_truths.py`), which
    times the tide's blend against the eleven gauges alone and asks it within a quarter: 0.0113 s
    against 0.0082 s, on four workers. **Run alone, five times, it passed five times.** The merge
    touches nothing of the tide. As nudge 146 asks of a test that fails by the clock, I ran it
    alone and say so.
  - `tests/test_replay.py`'s fingerprint passed (0.09 s); the MCP server's tests passed.
  - No other test that passed on 5728e9e fails here.
- **Truth 7-800's two cases** passed in the last chunk: 14.4 s and 15.1 s (13.6 s and 14.9 s on
  5728e9e). **Truth 7-778's two cases** passed: 40.6 s and 0.35 s (45.2 s and 0.29 s).
- **Her slow tier on e0af8c4:** `tests/test_tartane.py` and `tests/test_probes_90.py` whole, and
  her four anchorage cases, **160 passed**, as §31.4.
- **The probes of §32.2 to §32.4** ran on e0af8c4, the engine's code as merged; §32.4's runs before
  the five on cbe401c.
- **At this step's end, on 82da308** (e0af8c4 and the notes):
  - `python tools/gen_ships.py <scratch>` gave all twenty-one files byte for byte as committed;
  - ruff is clean;
  - every file I touched is LF only;
  - no line I added to a Python file is over 100 characters;
  - no added line, and none of this section's commits' messages, names a model or its maker.
- **For the lead, found in those checks:** a comment of the engine's in
  `tests/test_lateen_whole.py` (line 5015 here, 4987 on the trunk at 51857d2d, from its 39b6b30)
  writes her branch's full name, with the maker's name in it, where the files write `…/pkg-90`.
  It is the engine's line and on the trunk; I have not touched it.

### 32.6 What the owed list keeps, for her hash

§31.5's, with these changes:
- **done here:** the merge of the engine's list of five; the ten runs, 10 of 10; item 1 on her
  road;
- **the state of §32.4,** from a broad reach: the engine's to mend before her file joins, by
  nudge 141's rule; I build nothing round it;
- **the engine's list of three** (nudge 146), then merged, and §32.2 to §32.4 run again on it;
- **the order of joining:** the *Concepción*, the engine's three, then her;
- `u-ships` at 21, or 22 if the *Concepción* has joined; both ships' rows in
  `tests/test_laid_afloat.py` with whichever joins second;
- the rest as §31.5.

## 33. The lead's nudge 150: the *Purísima Concepción* merged, both ships' rows and counts

**Nudge 150** (trunk f63046c0): the *Concepción* is on the trunk (9e116df9), so the trunk has 20
ships and my two make 22. `…/pkg-90` carries her at a9e75eef. Mine is the hash that carries both
ships' rows and counts:
- `u-ships` at 22;
- both ships' rows in `tests/test_laid_afloat.py`;
- the five files that met hers by meaning (`docs/primer/28-the-ships.md`, `tests/test_diana.py`,
  `tests/test_known_truths.py`, `tests/test_neufchatel.py`, `tests/test_schooner_mast.py`), each
  count or list carrying both, old beside new.

Package 133's mark is `has_whole_lateen`; her files carry `dipping` and are held out. Nothing else
changes: I report once, on a trunk that holds the engine's four.

**In short:**
- **`2bbc038` merges `…/pkg-90` at a9e75eef.** Nine files conflict by text, each a count or a
  list both ships meet, and each now carries both. A tenth met by meaning without a conflict
  (`tests/test_probes_90.py`'s filled modules), and is one list now.
- **`u-ships` is at 22** (old: 21 here, 20 on the package's branch). **`tests/test_laid_afloat.py`
  merged as it was:** both ships' rows were in it already.
- **The ship files** through `tools/gen_ships.py`: all 22 byte for byte.
- **Package 133's mark** holds out her two files and no other of the 22 (§33.2).
- **On the merge:** none fails, 10,370 tests and 10,361 passed. Her slow tier passes, 161 (old:
  160, the one more the three-decker's case).

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at a9e75eef | `2bbc038d8fa430e40db56d9396b3b580e2ffe0bd` | nine in conflict, each a count or list of both ships; one by meaning, `tests/test_probes_90.py` (§33.1) |
| the pins it moved, in the notes | `8a9b01443ee7e8b5d9f1e70142c4612c73dd3084` | `docs/dev/TuningNotes.md` |
| this section | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

### 33.1 The merge

- **What it brings,** against c876139e: 33 files.
  - Her ship file and people file (`data/ships/three-decker.yaml`, `data/people/three-decker.yaml`)
    and her module, `tools/ships/concepcion.py`.
  - Her code: `freesail/world/ships.py` (her `DESCRIPTIONS` row and her words),
    `freesail/crew/quarters.py` and `freesail/orders/gunnery.py`.
  - Her tests: `tests/test_concepcion.py`, and changes for her in eighteen other test files.
  - `tools/range/audit-known.yaml`, the primer's chapter 28, her report, the notes, and the lead's
    documents with package 133's brief.
- **Nine conflicts by text,** each resolved to carry both ships. The old values are this branch's
  at c5344e3 and the package's branch's at a9e75eef:

  | File | What | Old, here | Old, the package's branch | Now |
  |---|---|---|---|---|
  | `tools/range/audit-known.yaml` | `u-ships`, `most`, and its reason | 21 | 20 | 22, the reason naming both |
  | `tests/test_yard_level.py` | the committed files' yards | 107 | 117 | 121 |
  | `tests/test_yard_level.py` | the files read for sails standing apart | 25 | 24 | 26 |
  | `tests/test_the_ship_herself.py` | the files' class words | 16 | 15 | 17 |
  | `tests/test_schooner_mast.py` | the guard's files, and its name | 21, "twenty-one" | 20, "twenty" | 22, "twenty-two" |
  | `tests/test_diana.py` | the ship files | 21 | 20 | 22 |
  | `tests/test_known_truths.py` | truth 7-190's armed files | 11 | 11 | 12 |
  | `tests/test_known_truths.py` | truth 7-190's lee ports in words; the mustered table; truth 7-700 | hers | the *Concepción*'s | both |
  | `tests/test_neufchatel.py` | its table of files | the tartanes' rows | the three-decker's | both |
  | `tests/test_view_geometry.py` | figures, ports, the boomless hulls, the jib rows | hers | the *Concepción*'s | both |
  | `docs/primer/28-the-ships.md` | the table of files, and a section each | hers | the *Concepción*'s | both, the tartanes' section before hers |

- **One by meaning, with no conflict:** `tests/test_probes_90.py`. The stub test skipped the
  *Diana*'s and the *Concepción*'s modules (`FILLED`) and asserted the tartane's `build` apart
  (`BUILT_MODULES`), so two lists said one thing. Now one list, `FILLED = ("tartane", "diana",
  "concepcion")`, and each module in it is asserted to have a `build`. Nothing is loosened: the
  two that were skipped are now held to a `build` as well, and each has one.
- **Merged on its own, and read:**
  - `freesail/world/ships.py`: her two `DESCRIPTIONS` rows and words beside the three-decker's.
  - `tests/test_lee_ports.py`: `LOWEST_LEE_PORT`, twelve rows, the guarda-costa's and the
    *Concepción*'s among them.
  - `tests/test_profile.py`: `MODULE_FILES`, each module's files.
  - `tests/test_laid_afloat.py`: unchanged from this branch's. The three-decker's rows were laid
    where her file is (the engine's list of nudge 128), and mine were added in §31. 17 stems at 23
    ports make 391, which is 322 + 23 + 46.
- **Said wrong in 2bbc038's message:** "the lee-port truth's eleven rows". `LOWEST_LEE_PORT` has
  twelve; eleven was the count with either ship. The notes (8a9b014) correct it; the message
  stands.

### 33.2 Package 133's mark

`scripts.has_whole_lateen(ship)` asks whether any sail of hers is a whole lateen
(`scripts.is_whole_lateen`): of class `lateen`, carrying `dipping`, and not cut at the mast. Read
over the 22 files on 2bbc038:
- **her two files:** three each, her great lateen, her mizen lateen and her bouffette. So they
  are held out;
- **no other file.** The lugger's two lugs and the bilander's settee carry `dipping` but are of
  class `lug`. The mizen lateens of the 64, the 74 and the three-decker are cut at the mast, with
  no `dipping`.

### 33.3 The tests

- **The fast tier on 2bbc038,** in §13.3's six chunks, compared test by test with e0af8c4's
  (§32.5). `tests/test_concepcion.py` was added to the first files chunk: it is new, and the
  chunks list files by name. The truths' chunks needed nothing, being the same 371 as the
  fast tier's collection on this tree.
  - **10,370 tests: 10,361 passed, none failed, 9 skipped and xfailed.**
  - **122 came,** and all pass: the three-decker's case in each test that ranges over the ship
    files (58 of them in `tests/test_view_geometry.py`), `tests/test_concepcion.py`'s, her
    builder's tests in other files, and the primer's five order blocks of chapter 28 at their new
    lines.
  - **6 left:** those five blocks at their old lines, a line higher before the three-decker's row
    joined the chapter's table above them (the blocks of the 64, the 74, the razee, the
    *Neufchatel* and the bilander), and `tests/test_schooner_mast.py`'s guard under its old
    name, "twenty-one". Each is among those that came.
  - **Truth 7-284,** which failed on e0af8c4 by the clock under four workers (§32.5), passed in
    the whole run (0.42 s). `tests/test_replay.py`'s fingerprint passed (0.11 s), and the MCP
    server's 29 tests passed. Neither clock test of nudge 146 failed, so none was run alone.
  - No test that passed on e0af8c4 fails here.
- **Truth 7-800's two cases** passed: 18.2 s and 18.2 s (14.4 s and 15.1 s on e0af8c4). **Truth
  7-778's two cases** passed: 44.7 s and 0.64 s (40.6 s and 0.35 s).
- **Her slow tier on 2bbc038:** `tests/test_tartane.py` and `tests/test_probes_90.py` whole, and
  her four anchorage cases: **161 passed.** Old: 160 (§32.5). The one more is
  `tests/test_probes_90.py`'s guard over every ship file, at 22 cases (old: 21): the
  three-decker's.
- **The slow tests of the files the merge resolved,** on 2bbc038 with `--slow -m slow`:
  `tests/test_laid_afloat.py` (40, the berth searches with both ships' rows among them),
  `tests/test_range_audit.py` (11) and `tests/test_neufchatel.py` (1): **52 passed**. The other
  resolved files have no slow test.
- **Before the merge's commit,** the conflicted files and those merged on both sides were run on
  the working tree: 591 passed in nine files, and 1,623 in `tests/test_view_geometry.py`,
  `tests/test_lee_ports.py` and truths 7-190, 7-590 and 7-700.
- **At this step's end, on 8a9b014** (2bbc038 and the notes):
  - `python tools/gen_ships.py <scratch>` gave all twenty-two files byte for byte as committed;
  - ruff is clean;
  - every file I touched is LF only;
  - no line I added to a Python file is over 100 characters;
  - no line I added, and no message of this section's commits, names a model or its maker. The
    merge brings the lead's documents (`docs/dev/M7-WorkPackages.md`, package 133's brief),
    which name the tiers; they are the lead's, and I have not touched them.

### 33.4 What the owed list keeps, for her hash

§32.6's, with these changes:
- **done here:** the *Concepción*'s merge; `u-ships` at 22; both ships' rows in
  `tests/test_laid_afloat.py`; each count and list that meets both;
- **the engine's four** (nudge 148: the three of nudge 146, and item 4, the broad reach of
  §32.4), then merged, and my road run once more against them, the count said;
- **the order of joining:** the *Concepción* has joined; the engine's four, then her;
- the rest as §31.5.

## 34. The lead's nudge 153: the engine's four merged, her stems in `JOINED`, her road against the four, and her hash

**Nudge 153** (trunk de4f6d0c): the engine's b6a1e93a has joined the trunk at e3fa84f1, so I may
report, once, on a trunk that holds this merge. **The reader's word on my files:** hove to in 168
of 168 from the beam and abaft it, and every failure of theirs served by the order named.
**Before my hash:**
1. merge `…/pkg-90` at b66ec807 (the trunk at de4f6d0c);
2. add my files' stems to `tests/test_laid_afloat.py`'s `JOINED` in the order they join, after the
   three-decker, and show the truth's cases before and after my joining, none lost: the one
   claim the reader could not check without my files in the tree;
3. the gate's rule, unchanged: every slow test over every hull run before I report; the fast tier
   whole on the hash I report; today's twenty unmoved; `u-ships` at 22; both ships' rows and
   counts;
4. my road once more against the four, with the count said: the heave-to from 56, 90, 112 and 135
   degrees, and the ten runs.

The lead plays her on the staged tree, as a player would, while the reader reads. **The owner's
measure of today** narrows the lead's rule: owed before a lateen ship's file joins is every fault
that her own file reaches, a line untrue or a state no order serves; what only a probe reaches is
listed with its orders and carried for the builder of the ship it would be. Where an order fails
her and other orders serve, look first to what she is told.

**In short:**
- **`f597eaa` merges `…/pkg-90` at b66ec807,** with no conflict. Her stems join `JOINED` after the
  three-decker's: the trader, then the guarda-costa.
- **The truth's cases: the same 31 before and after her joining,** in the same order and in either
  order of her two files. She lies at the mark at each laying-up port, never the least nor the
  greatest, and takes no case.
- **Her road against the four, 720 runs:**
  - from 90, 112 and 135 degrees she is hove to in 432 of 432;
  - **every heave-to that fails, or that she is told she is hove to no longer, is served by the
    order named:** 57 failed, told `wear ship`; 27 hove to no longer, 17 told `wear ship` and the
    ten `fill away`;
  - **the ten: 10 of 10;**
  - 648 of 720 are served by the bar. The other 72 are in 6 and 8 kn: filled away and under way on
    her lie, close-hauled at 1.15 to 1.49 kn, the light-air bar of §32.
  - No wear is given up, no order is refused, and no topsail is left to the mast.
  - **From 112 degrees, all 144 are now held hove to;** before the four, 102 failed.
- **Today's twenty unmoved:** each of their files on one road and each of the 49 shipped scenarios
  for an hour, the same line for line on the package's branch, with no file of hers, and on this
  branch: 69 cases, 5,486 lines.
- **The gate's runs on dc86753** (f597eaa and the notes):
  - the fast tier whole: 10,382 tests, 10,373 passed, none failed;
  - the 44 files that range over every hull, each whole with `--slow`: 5,280 tests, 5,270
    passed, 2 failed and 8 xfailed. The two are truth 51's pace floor, a clock test: alone, the
    day under systems passes on both trees, and 7-159 fails on the package's branch too, with no
    file of hers (§34.5).
- **`u-ships` is at 22,** and both ships' rows and counts are as §33 left them.
- **Her hash is the commit that adds this section,** on dc86753; it adds this report alone (§34.8).

| What | Commit | Files |
|---|---|---|
| the merge of `…/pkg-90` at b66ec807 | `f597eaaa33225abf08576906933865e793596dbf` | one by meaning: `tests/test_laid_afloat.py`, `JOINED` (§34.1) |
| her stems in `JOINED`, her road, today's twenty, in the notes | `dc8675309ce11d61188c16af5b32bb7b36f8721c` | `docs/dev/TuningNotes.md` |
| this section, and her hash | the commit that adds it | `docs/design/Report-Package90-Tartane.md` |

### 34.1 The merge

- **What it brings,** against a9e75eef: 10 files.
  - The engine's list of four and the fifth, in `freesail/evolutions/scripts.py`.
  - Their tests, in `tests/test_lateen_whole.py`, `tests/test_yard_level.py` (the tartane probe
    marked `dipping`, as her files are) and `tests/test_laid_afloat.py` (`JOINED` and
    `KEPT_BY_NAME`).
  - The engine's report, the *Concepción*'s report corrected, and the lead's documents.
  - No file of hers.
- **No conflict by text. One by meaning:** `JOINED`, which her files join. Now `("three-decker",
  "tartane", "coastguard-tartane")`; old: the three-decker alone. Her two files join together, in
  one hash. I write the trader first and the guarda-costa second, as her module and her design
  name them; one hull of one draught, either order gives the same cases (§34.2).
- **Before its commit,** `tests/test_laid_afloat.py`, `tests/test_yard_level.py`,
  `tests/test_lateen_whole.py`, `tests/test_tartane.py` and `tests/test_probes_90.py` on the
  working tree: 898 passed.

### 34.2 The truth's cases, before and after her joining

By `_truth_cases` as the test file builds `TRUTH_CASES`:

| Tree and `JOINED` | Cases | Lost | Added |
|---|---:|---|---|
| the package's branch at b66ec807, no file of hers; the three-decker | 31 | — | — |
| f597eaa as committed: the three-decker, the trader, the guarda-costa | 31 | none | none |
| f597eaa: the three-decker, the guarda-costa, the trader | 31 | none | none |
| f597eaa: the three-decker alone | 31 | none | none |
| f597eaa, her two stems taken from `STEMS` | 31 | none | none |

- **The same 31 in the same order in each.**
- **At each of the five laying-up ports** (Brest, Cadiz, Ferrol, Lorient, Rochefort) she lies at the
  mark. The least there is the smack. The greatest is the three-decker at Brest, Cadiz and Ferrol,
  the corvette at Lorient and the frigate at Rochefort. She is neither, so she takes no case.
- `KEPT_BY_NAME`'s three cases of the seventy-four are among the 31.
- `test_the_truth_s_cases_are_the_rule_s` passes with her stems in `JOINED`. The truth itself, the
  31 through a tide, ran with `--slow` in §34.5.

### 34.3 Her road against the four

**The road** is §32's: seed 7, the trader off the Lizard, the wind westerly; all hands set plain
sail, `trim sails`, piped down; `heave to`, 900 s; the order her line names given as typed, or
`fill away` where she holds, and 900 s more. It ran at five angles off the wind: 56, 68 (her road),
90, 112 and 135 degrees. That is her two files, by night and by day, each watch, both tacks, 6 to
35 kn: 720 runs, on f597eaa.

**One change to the probe:** each order a line names is given as typed, with 900 s more, up to
three in turn. The four's give-up of a wear names a second order (`'Fill away'` or
`'Box her off'`); with no second order a run is judged at the first. **No run needed a second
order.**

**The same bar:** under way for the last 60 s, 45 to 120 degrees off, at 1.5 kn or 80 per cent of
her way before the heave-to, whichever is less, and no topsail braced aback.

| Angle off | Held hove to | Failed, told `wear ship` | Hove to no longer | Served by the bar | Before the four (§32) |
|---|---:|---:|---:|---:|---|
| 56 | 84 | 43, all served | 17, told `wear ship`, all served | 144 | the same, but the 17 told `fill away`; 144 served |
| 68 (her road) | 120 | 14, all served | **the ten**, told `fill away`, all served | 144 | the same, line for line |
| 90 | 144 | — | — | 120 | the same, line for line |
| 112 | **144** | — | — | 120 | 42 held, **102 failed** (82 wears given up, 2 refused); 7 served in 900 s |
| 135 | 144 | — | — | 120 | not run |

- **The count:**
  - from the beam and abaft it, hove to in **432 of 432**. The reader's 168 of 168 is of that
    kind;
  - every failure or hove-to-no-longer, **84 of 84**, served by the order named;
  - **the ten: 10 of 10;**
  - **648 of 720** served by the bar.
- **The 72 not served by the bar** (24 each at 90, 112 and 135 degrees): all in 6 and 8 kn, held
  hove to and filled away.
  - Each is under way, braced full and steering her lie, NNW or SSW, 67 to 71 degrees off at
    1.15 to 1.49 kn. No topsail is to the mast.
  - The bar asks 1.5 kn of them, for her way before the heave-to was 1.85 to 2.82 kn with the wind
    on the beam or abaft it. Close-hauled on her road in the same wind she made 1.13 to 2.03 kn,
    and 63 of the 72 make 80 per cent of that or more.
  - So they are the light-air bar of §32, not a fault. `fill away` serves her; resuming the course
    is the player's `steer`.
- **Her lines, read:**
  - no wear is given up, no order she is told is refused, and nothing is to the mast at the end;
  - each "Her sails lifting, the wind N° on the [side] bow" names the bow of the tack she is on
    (95 runs).
- **The 17 at 56 degrees hove to no longer** are now told "She has fallen off, the wind on the
  [side] beam (or quarter, abaft the beam), and the helm and the sheets will not bring her to:
  hove to no longer, the topsail still to the mast. 'Wear ship' fills her on the other tack, and
  she stands on. The helm keeps her full and by."
  - It is said in a minute where she lies 90 to 124 degrees off, with about a knot of sternway.
  - Every one is served by `wear ship`, filling at 67.5 degrees off at 4.2 to 6.3 kn.
  - Sixteen of the 17 are the guarda-costa's.
- **Line for line against §32,** heave-to and after: at 68 and 90 degrees all 288 the same; at 56,
  127 the same; at 112, all 144 differ, the four's coming to the wind.
- **One of the unchanged at 68 degrees** casts after filling away and gives the cast up: the
  trader in 30 kn, by day, the larboard watch. She is taken aback, cast, told "She will not cast;
  draw the jib and trim the mizen as she lies.", and is served at 900 s, 67.5 degrees off at
  6.9 kn. It was so in §32.
- **Fault 60,** the wear waiting on the helmsman's unbidden box-off, is the trunk's and carried.
  Today's ships reach it after a shift of nine or ten points. The lead says it comes on the
  guarda-costa's file only with the larboard watch on deck. My road has the larboard watch, and
  every `wear ship` in it serves within 900 s. I did not run a shift of the wind.

**By the owner's measure and the lead's rule as it now reads,** her own file reaches no line I
found untrue on this road and no state that no order serves. *(Corrected in §35.6: untrue.
The trader in 30 kn by day, the larboard tack and the larboard watch, was told twice that she
was on the larboard tack while she lay on the starboard. At 12:00, which this grid had not,
two more runs were told so, and one of them, the reader's case, was told no order and left
going astern. The engine's item 1 of nudge 159 mends all three, §35.5.)*

### 34.4 Today's twenty unmoved

**Her code outside her own files:**
- `freesail/evolutions/action_scripts.py`: clearing for action gives the boats' share no time
  where every boat she has tows astern;
- `freesail/world/movement.py`: a person in a towed boat hauled up alongside is in the boat at
  the side;
- `freesail/world/captains.py`: the guarda-costa's `SIZE_RANK` row;
- `freesail/world/ships.py`: her two `DESCRIPTIONS` rows and her words.

No file of today's tows a boat: `towed` is carried by her two files alone, by
`tests/test_probes_90.py`'s `KEY_CARRIERS`.

**Measured on two trees:** the package's branch at b66ec807, with no file of hers, and f597eaa.
Each case was run on both and its log compared line for line:
- **each of today's twenty files on one road:** the trader at seed 7 off the Lizard by day, the
  wind 14 kn westerly, her head 202 (68 degrees off, the starboard tack).
  - The orders: `call all hands`, `set plain sail` and `steer 202`; `trim sails` at 600 s;
    `pipe down` at 900 s; then `heave to`, `fill away`, `wear ship`, `tack ship`,
    `clear for action` and `shorten sail`, 900 s each.
  - Each of the fifteen hulls takes every order, except `tack ship` by the lugger and
    `shorten sail` by the smack. The five boats refuse the sail orders.
  - All alike on both trees.
- **each of the 49 shipped scenarios** at seed 7, for an hour.

**The same in all 69 cases, every line:** 2,876 lines on the road and 2,610 in the scenarios.

### 34.5 The gate's runs

**The fast tier on dc86753,** in §13.3's six chunks, compared test by test with 2bbc038's
(§33.3). The truths' chunks needed nothing, being the same 371 as the fast tier's collection on
this tree.
- **10,382 tests: 10,373 passed, none failed, 8 skipped and 1 xfailed.**
- **12 came,** all in `tests/test_lateen_whole.py`, the engine's tests of the four and the fifth,
  and all pass: the heave-to from a broad reach brought to the wind (two), the heave-to that fails
  aback with way on and fills on `fill away` (two), the wear given up naming `fill away` (two) or
  `box her off` (two), hove to no longer past the far point naming `wear ship` (two), no headway
  between five points and the far point naming `fill away`, and a ship of today hove to no longer
  past the beam, told as before.
- **None left,** and no test that passed on 2bbc038 fails here.
- **The clock tests of nudge 146:** `tests/test_replay.py`'s fingerprint passed (0.11 s), and the
  MCP server's 29 tests passed; truth 7-284 passed (0.47 s). None failed, so none was run alone.

**The slow tests over every hull, whole, on dc86753:**
- **The files:** §26.11's 41, and three since:
  - `tests/test_laid_afloat.py`: fault 38's berths, every hull at each port, and the truth through
    a tide;
  - `tests/test_company_moved.py`: every ship's company, her two among them;
  - `tests/test_concepcion.py`: the three-decker's tests, which read the catalogue.

  A search of `tests/` on this tree for a file that reads the catalogue or globs a folder finds
  six more, and each globs the scenarios, the evolutions or the regatta's courses, not the ships.
- **The command:** each file whole, by `python -m pytest -n 4 -p no:cacheprovider -o
  addopts="--dist loadgroup" --slow`, in one run.
- **The result: 5,280 tests, 5,270 passed, 2 failed and 8 xfailed,** in 6,851 s on four workers.
  Old (§26.11, 41 files on b6cc06c): 4,708 tests, 4,694 passed, 6 failed and 8 xfailed.
- **Test by test against §26.11's run:**
  - 577 came, and all pass:
    - 289 in `tests/test_lateen_whole.py`, the engine's since;
    - 189 in the three files above;
    - 88 of the three-decker's, the *Concepción*'s, in the files that range over the ships;
    - 8 of truth 7-687 on her two files (§30);
    - 3 of others' since, one in `tests/test_three_decks.py` and two in
      `tests/test_yard_level.py`;
  - 5 left, each renamed by its owner since: four of the engine's in
    `tests/test_lateen_whole.py`, and the schooner guard under its old name, "twenty-one"
    (§33.3);
  - no test that passed there fails here; the 8 xfailed are the same 8.

| File | Tests | Of them slow | Passed | Skipped or xfailed | Failed | Seconds |
|---|---:|---:|---:|---:|---:|---:|
| `tests/test_bellerophon.py` | 171 | 21 | 171 | 0 | 0 | 377 |
| `tests/test_bill_by_fit.py` | 45 | 0 | 45 | 0 | 0 | 13 |
| `tests/test_bill_marines_and_flag.py` | 59 | 0 | 59 | 0 | 0 | 10 |
| `tests/test_boat_towed.py` | 71 | 0 | 71 | 0 | 0 | 88 |
| `tests/test_canvas.py` | 36 | 3 | 36 | 0 | 0 | 53 |
| `tests/test_check_viewer_guns.py` | 25 | 0 | 25 | 0 | 0 | 7 |
| `tests/test_company_moved.py` | 79 | 1 | 79 | 0 | 0 | 245 |
| `tests/test_concepcion.py` | 24 | 2 | 24 | 0 | 0 | 138 |
| `tests/test_diana.py` | 62 | 0 | 62 | 0 | 0 | 179 |
| `tests/test_downloads.py` | 20 | 0 | 20 | 0 | 0 | 48 |
| `tests/test_driver.py` | 83 | 0 | 83 | 0 | 0 | 104 |
| `tests/test_gale.py` | 31 | 0 | 31 | 0 | 0 | 60 |
| `tests/test_helm_kind.py` | 49 | 0 | 49 | 0 | 0 | 28 |
| `tests/test_hull_form.py` | 105 | 0 | 105 | 0 | 0 | 9 |
| `tests/test_known_truths.py` | 910 | 286 | 900 | 8 | 2 | 16,868 |
| `tests/test_laid_afloat.py` | 86 | 43 | 86 | 0 | 0 | 4,056 |
| `tests/test_lateen_whole.py` | 613 | 0 | 613 | 0 | 0 | 531 |
| `tests/test_lying_to.py` | 40 | 6 | 40 | 0 | 0 | 291 |
| `tests/test_magazine.py` | 54 | 0 | 54 | 0 | 0 | 9 |
| `tests/test_mends_75.py` | 18 | 0 | 18 | 0 | 0 | 38 |
| `tests/test_neufchatel.py` | 59 | 1 | 59 | 0 | 0 | 67 |
| `tests/test_pole_mast.py` | 33 | 0 | 33 | 0 | 0 | 24 |
| `tests/test_probes_90.py` | 93 | 0 | 93 | 0 | 0 | 12 |
| `tests/test_profile.py` | 103 | 0 | 103 | 0 | 0 | 10 |
| `tests/test_profiles.py` | 43 | 0 | 43 | 0 | 0 | 22 |
| `tests/test_range_audit.py` | 56 | 11 | 56 | 0 | 0 | 1,296 |
| `tests/test_rig_geometry.py` | 51 | 3 | 51 | 0 | 0 | 37 |
| `tests/test_schooner_mast.py` | 82 | 0 | 82 | 0 | 0 | 22 |
| `tests/test_settee.py` | 75 | 0 | 75 | 0 | 0 | 100 |
| `tests/test_ship_loader.py` | 49 | 0 | 49 | 0 | 0 | 6 |
| `tests/test_ship_particulars.py` | 24 | 0 | 24 | 0 | 0 | 6 |
| `tests/test_ships.py` | 32 | 0 | 32 | 0 | 0 | 216 |
| `tests/test_ships_hierarchy.py` | 10 | 10 | 10 | 0 | 0 | 164 |
| `tests/test_stores.py` | 9 | 0 | 9 | 0 | 0 | 32 |
| `tests/test_strain.py` | 36 | 4 | 36 | 0 | 0 | 22 |
| `tests/test_subtypes.py` | 90 | 2 | 90 | 0 | 0 | 91 |
| `tests/test_take_up_at_anchor.py` | 46 | 34 | 46 | 0 | 0 | 396 |
| `tests/test_tartane.py` | 64 | 1 | 64 | 0 | 0 | 120 |
| `tests/test_the_ship_herself.py` | 19 | 0 | 19 | 0 | 0 | 59 |
| `tests/test_three_decks.py` | 34 | 0 | 34 | 0 | 0 | 25 |
| `tests/test_view_action.py` | 111 | 0 | 111 | 0 | 0 | 82 |
| `tests/test_view_geometry.py` | 1,439 | 0 | 1,439 | 0 | 0 | 1,251 |
| `tests/test_viewer_action.py` | 55 | 0 | 55 | 0 | 0 | 21 |
| `tests/test_yard_level.py` | 86 | 0 | 86 | 0 | 0 | 66 |
| **44 files** | **5,280** | **428** | **5,270** | **8** | **2** | **27,300** |

- **The slow functions that range over hulls,** all passed:
  - the anchor's every-hull case: 34 cases, 4 of them hers (old: 32);
  - truth 7-762, the fleet goes about shortened: 66 cases over its table of eleven of today's
    hulls, which does not hold hers;
  - the truth through a tide, the 31 cases of §34.2:
    `test_truth_a_hull_laid_up_or_taken_up_at_her_anchor_rides_afloat_through_a_tide`;
  - fault 38's berth searches: 23 cases of the berth by the chart at each port of the four
    regions, and 12 of no berth nearer than the rule's.
- **The range's audit,** both sweeps among them: 56 passed. `u-ships` is at 22, the count.
- **Her slow tier, from the same run:** `tests/test_tartane.py` and `tests/test_probes_90.py`
  whole, and her four anchorage cases: **161 passed** (old: 161, §33.3). `tests/test_tartane.py`
  has 64 tests and `tests/test_probes_90.py` 93.
- **The two that failed are truth 51's floor of 500 ticks a second:**
  - the tests: the day under systems, and 7-159's convoy of six at far detail. Under four
    workers 7-159 made 476 ticks a second;
  - they are pace tests of §26.11's kind, none of hers. 7-159 sails a brig-sloop, five merchant
    brigs, the player's frigate and a schooner; the day under systems is the gate's scenario, the
    same on the package's branch. No ship of hers sails in either;
  - **alone, one at a time, with nothing else running,** twice on dc86753 and twice on the
    package's branch at b66ec807, which has no file of hers:
    - the day under systems passed all four times;
    - 7-159 failed at 479 ticks a second and then passed on dc86753; on the package's branch it
      failed both times, at 486 and 453;
  - so the container runs at that floor's edge today, with her files or without them, as
    §26.11 found. I have not touched them;
  - the other two of §26.11's pace failures, the gate's day with the region loaded and 7-284's
    blend, passed in this run.
- **The eight xfailed** are §26.11's: truths 3, 11, 18, 24, 26, 28 and 31, and 7b-100.

### 34.6 What stays owed or carried, and whose

- **Her primer's sentence on the way out** (§30.8): to be written once the lead rules its words.
  No ruling has come, and nothing of it is in this hash.
- **7-682 and 7-686,** measured again after A8 (the lateen in a gale, the engine's step not yet
  built): carried with A8.
- **The live look:** the lead plays her on the staged tree, as a player would (nudge 153).
- **Carried by the lead,** not mine to build: fault 60 (the wear waiting on the helmsman's box-off,
  the trunk's) and fault 61 (the cast said done, then taken aback, a probe's alone).
- **The ten runs, item 1, the broad reach and the come-to:** done by the engine's four, and
  measured on her files here (§34.3).
- **`u-ships` at 22, both ships' rows and counts, and `JOINED`:** done (§33, §34.2).

### 34.7 At this step's end, on dc86753

- `python tools/gen_ships.py <scratch>` gave all twenty-two files byte for byte as committed.
- ruff is clean.
- Every file I touched is LF only.
- No line I added to a Python file is over 100 characters.
- No line I added, and no message of this section's commits, names a model or its maker. The
  merge brings the engine's report and the lead's `docs/dev/M7-WorkPackages.md`, which name a
  branch and the tiers; they are theirs, and I have not touched them.

### 34.8 Her hash

**Her hash is the commit that adds this section,** on dc86753 (f597eaa, the merge of
`…/pkg-90` at b66ec807, and the notes).
- It adds this report alone, and no test reads it, so the gate's runs on dc86753 are her hash's.
- Her files are §1's. Her two ship files join together, after the three-decker, as `JOINED` has
  them.
- Nothing was rebased or forced.

## 35. The lead's nudges 159 to 163: held on a list of seven, the engine's five and my two, package 133, and her hash

### Decided by the owner while the gate was closed

**2026-12-05.** The owner's answers to the three choices this section put in plain words, as the
coordinating session sent them and as recorded in the package's decisions, Part F, T-35a to T-35c
(`docs/design/Decisions-Package90-2026-11.md` on `…/pkg-90` at 71074562). The owner's words are
quoted as given.
- **T-35a, `set all sail` with her plain sail set (§35.3):** "Add the clause (Recommended)". The
  clause, "; the tréou is set by its own order, in the mainsail's place.", is the engine's to
  build, in its next small hash. Her hash does not wait for it.
- **T-35b, the trader's wear saying "Steady" every twenty seconds while her lateens are shifted
  (§35.9):** "Engine mends it later (Recommended)". "Steady" is to be said once, as for a course
  given, with a line when her lateens are shifted, and her wear's time unchanged. Carried until
  then; her hash does not wait for it.
- **T-35c, the engine's sixteen, her heave-to in a gale (§35.10):** "No test for now
  (Recommended)".

**Her hash stays b00323a.** This heading was added after it, in this report alone, at the
coordinating session's asking; nothing else is pushed with it.

**Held.** 3422812 was held on a list of seven (nudge 159). The coordinating session proposed a
split and nudge 160 agreed it: the engine takes items 1, 2, 4 and 5, in
`freesail/evolutions/scripts.py`; I take items 3, 6 and 7 and §34.3's correction, item 3 going to
the engine if its words prove to be the evolutions' own. They did, and item 3 was settled as the
engine's. Nudge 162 brought package 133 onto the trunk, and my one hash must hold it: the
package's branch merged once, when it held both package 133 and the engine's part, and both
tiers run whole on that tree. Nudge 163 closed the lead's gate until the week's usage turns over;
a choice not already ruled is put here in plain words for the owner.

### 35.1 Who did which

| Item | What | Whose | Where |
|---|---|---|---|
| 1 | `fill away` in 25 and 30 kn spins her, and the tack said is wrong | the engine's | 34989a29; its notes, item 1 |
| 2 | "Lying a-try" said while she sails on | the engine's | 34989a29; its report, "Nudge 160 read: item 2's line"; its notes, item 2 |
| 3 | a square-rigger's words to her: "the head braces", "the head yards" | **the engine's**, as settled | 34989a29; its report, "Item 3: the engine's words, taken as mine"; its notes, item 3 |
| 4 | a drift abaft the beam unsaid for up to 530 s | the engine's | 34989a29; its notes, item 4 |
| 5 | "forereaches at two knots" said at 1.52 kn | the engine's | 34989a29; its notes, item 5 |
| 6 | `set all sail` refused with nothing said of the tréou | mine, the design; the refusal's clause outside my row | §35.3 |
| 7 | three figures of her generator with no source and no JUDGEMENT | mine | §35.2 |
| — | §34.3's claim of no line untrue on her road | mine | §35.6 |

**Item 3 is the engine's.** I measured it on my side before saying so: the words are chosen in
`scripts.py` by the rig as built (`class_word`, `braces_manned`, `yards_told`, keyed on the count
of masts and the foremost mast with a braced yard). Her file names no brace and no head yard: her
one yard aloft is called a "head" yard by that rule. The engine's builder found the same from its
side, and its mend tells a hull with a whole lateen, whose braced yards stand on one mast, as a
one-masted vessel is told: "the braces", "the yards". Nothing in her files changes for it.

**Would I split it otherwise?** Only item 6's clause. The design is mine and is mended. The
refusal's clause belongs in the group's run (`freesail/orders/__init__.py`) or its list
(`freesail/orders/storm.py`), neither in my row, so under the stop rule it is reported and not
built (§35.3). It sits with the engine's `scripts.stands_apart`, so I would give it to the engine,
or to me with those files named.

### 35.2 Item 7: three figures grounded

In `tools/ships/tartane.py`, by 527fc3c; the table, old beside new, is in docs/dev/TuningNotes.md
("The lead's nudge 159, items 6 and 7").
- **Her gun's weight,** `GUN_CWT`: 12 cwt 1 qr, Adye 1804 p. 155, the 4-pounder of 6 ft, the
  nearest pattern in Adye's tables as her design's checklist asks (Tar-D §7, item 4). JUDGEMENT:
  an English iron gun stands for Chapman's French one, her own nation's not found. The check:
  Falconer 1780, CANNON, the table of 1753, 12 cwt 2 qr 13 lb. Old: 12½ cwt, the house's table,
  from memory.
- **Her guns' crew:** four to the pair, Falconer 1780, QUARTERS, "To a 4 ... 4"
  (`period.FALCONER_CREW[4]`). Old: "Falconer's crew for a 4-pounder", no year or page. The
  house's rule gave the same four, so no crew moves. Her complement's words said Falconer's three,
  which is a 3-pounder's; they now say his four, in a ship manned to fight both sides at once, a
  number that "may be occasionally reduced". Thirty-four stands, JUDGEMENT as before.
- **`DESIGN_WIND`,** `lateen` 45 kn and `treou` 22 kn: each JUDGEMENT with its ground, no period
  figure found for either. The lateen yards as the lugger's lug yards and the house's gaff, the
  great yard kept aloft in a blow with the bouffette bent to it (Lescallier pp. 394-395); the
  tréou's yard as the cutter's square-sail yard, a fair-wind sail set flying (Lescallier p. 401).
  Old: "a lateen as a lug (the lugger's)", said of both. No figure moves.
- **What moved:** `data/ships/coastguard-tartane.yaml` alone, by the generator: her eight guns'
  `weight_cwt` 12.5 → 12.25, the guns' note and the complement's words. The other twenty-one files
  are byte for byte. The trader carries no guns.
- **What reads the weight:** the gunnery's share of a light gun's cycle (`combat/guns.py`,
  `combat/far.py`), under its floor of 0.65 at both, so nothing moves; the chance a struck gun is
  dismounted (`combat/hits.py`), 0.160 → 0.163 for a 4-pound shot; the prize court's guns at £4 the
  hundredweight (`world/prize_court.py`), £408 → £400; the viewer's pattern, Adye's 6 ft as before.
- **Measured on 527fc3c:** the fast tests of the 44 files over every hull, with
  `tests/test_lee_ports.py` and `tests/test_check_viewer_guns.py`: 5,017 passed, none failed. No
  pin moved.

### 35.3 Item 6: her "all sail"

- **Her design** said "all sail" was her plain sail and the tréou (its table of sails, §4.3, and
  §4.4). Her file has left the tréou out since the lead's nudge 90: it does not stand with the
  great lateen on her main and is set by its own order in its place. The design now says so, old
  beside new (527fc3c).
- **Measured,** on a scratch copy of her file with the tréou put in the group:
  - `set all sail` reads the vocabulary's list (`set the plain sail` and the rest), not her group:
    its refusal with her plain sail set is word for word the same;
  - `set the all sail` reads her group: it took in her great lateen and set the tréou in its
    place, against her design's T-8 and nudge 90.

  So her group stays as it is.
- **The refusal's clause** ("the tréou is set by its own order, in the mainsail's place") is not
  built. It belongs in the group's run (`freesail/orders/__init__.py`) or its list
  (`freesail/orders/storm.py`), keyed on `scripts.stands_apart`. My row names neither: under the
  stop rule it is reported, and the refusal is today's composite words.
- **A choice for the owner, not yet ruled** (the lead's nudge 163). What a player sees, either
  way, with her plain sail set:
  - **As built:** `set all sail` is refused: "Could not make all sail: 'set the plain sail':
    Nothing done: the jib is already set; the main topsail is already set; the main lateen is
    already set; the mizzen lateen is already set." It is true, but it does not say that she has
    one more sail. `set the treou` is taken, and sets it in the great lateen's place.
  - **With the clause:** the same refusal, ending "; the tréou is set by its own order, in the
    mainsail's place."
  - **I would choose the clause,** built by the engine, or by me with
    `freesail/orders/__init__.py` or `freesail/orders/storm.py` named in my row. No sail she
    sets changes either way.

### 35.4 The merges

- `2c3788d` merges `…/pkg-90` at e0846949 (the cap on `opentelemetry-api`, package 128's step 2,
  the engine's four tests). One conflict, in `tests/conftest.py`: the step's lists are taken whole,
  her truth 7-695 kept at the end of `SLOW_TESTS`. One by meaning: six functions of
  `EVERY_HULL_TESTS` are named as they were before her files, and her branch has renamed them;
  the list now names them as her branch does, and adds one function of hers over every file.
  Old beside new in docs/dev/TuningNotes.md. Counted with `--slow --collect-only -m every_hull`:
  115 functions and 1,379 tests on e0846949, 116 and 1,517 on the merge; with the old names the
  merge would have marked 109 and 1,404.
- `21a0ef9` merges it at 80e6d8fa, which holds package 133 (014e6626) and the engine's part of
  the seven (34989a29, carried in by the engine's own merge 15cc43b7). No conflict. Against the
  scratch tree I measured on before it (2c3788d with 014e6626 merged and 34989a29's code and tests
  applied, never committed), every file of code, data and tests is the same; only the engine's
  report and the notes differ. The generator writes all 22 ship files byte for byte as committed.
  Lint is clean.
- `3707ebf` adds the notes of this section's measures (docs/dev/TuningNotes.md, "The merge of the
  package's branch at 80e6d8fa"). No pin of hers moves.

### 35.5 Her road at the reader's hours

**The road** is §34.3's, at the reader's hours as well as mine: 02:00, 12:00 and 14:00. Her two
files, 6 to 35 kn (nine winds), both tacks, each watch, from 56, 68, 90, 112 and 135 degrees off:
1,080 runs on each tree. The bar and the chain are §34.3's. One thing is new in the probe
(`way160b.py`, scratch): every line that says what tack she is on, or what side the wind is on, is
held against the side she lies on at that tick; and every line that says her way in knots against
her headway then.

**Two trees:** 2c3788d, her branch with the package's branch at e0846949, before the engine's
part; and 21a0ef9, the merge, read after it was committed. Every one of the 1,080 runs on the
merge is the same, line for line and figure for figure, as on the scratch trees I measured before
it: 34989a29 alone, and 34989a29 with package 133.

| | Before (2c3788d) | After (21a0ef9) |
|---|---:|---:|
| Hove to from the beam and abaft (90, 112, 135) | 648 of 648 | 648 of 648 |
| Failed or hove to no longer, served by the order named | 134 of 134 | 143 of 143 |
| Served by the bar | 983 of 1,080 | 984 of 1,080 |
| A line naming a tack or a side she does not lie on | 5, in 3 runs | **none** |
| Lying past the beam with sternway at a minute's mark, not told in 900 s | 8 | 1 |
| Her way said in knots, more than a quarter knot from her headway | 15 of 35 | 1 of 36 |

- **Item 1, the tack she lies on.** The three runs of §35.6 are now told the truth, and each order
  named serves:
  - the reader's case (the trader, 25 kn, 12:00, the larboard tack, the starboard watch), at
    115 s after `fill away`: "Braced full on the larboard tack; her head has come up in the wind,
    and she makes three knots of sternway. 'Box her off' pays her head off and fills her."; at
    181 s, "She gathers way, but she has come round through the wind onto the starboard tack, the
    wind on the starboard quarter, abaft the beam. 'Wear ship' fills her on the other tack, and
    she stands on." Left to her watch, she lies 129° off with sternway at 900 s, as before; given
    `box her off`, the first order named, she is close-hauled, 82° off at 6.6 kn, 900 s on;
  - the two in 30 kn (12:00 and 14:00): told she has come round onto the other tack, the wind on
    its quarter, and that `wear ship` fills her; served at 900 s as before.
- **Item 4, told abaft the beam.** From 56 degrees, 31 runs are now told they are hove to no
  longer, against 22, and each is served by the order named. The 8 found past the beam at a
  minute's mark and never told are 1: a swing to 101° at 120 s as her heave-to brought her to,
  then hove to at 82°.
- **Item 5, her way to the half knot.** Before, "two knots" was said at 1.50 to 1.69 kn. After,
  35 of 36 within a quarter knot; the 36th, "she makes two knots of sternway" with 1.64 kn by the
  line's tick, reads the way at the start of that second, 1.97 kn: she was losing a third of a knot
  a second.
- **Item 3, her words.** "Hands to the braces; heave to." and "Fill away; man the braces." in
  every run; no "head" brace or yard in any line.
- **Line for line,** with item 3's words set aside: 952 of 1,080 the same. The 128 that differ are
  all from 56 and 68 degrees, items 1 and 4. From the beam and abaft, every line is the same.
- **Not served by the bar,** 96 after (97 before, the reader's case the one more): all from the beam
  and abaft in 6 and 8 kn, held hove to and filled away, 67 to 71° off at 1.15 to 1.49 kn, none
  aback. The light-air bar of §32 and §34.3.
- **The before tree is §34's:** at 02:00 and 14:00 its 720 runs are §34.3's line for line, so
  item 7's gun weight moved nothing on her road.
- **Nothing refused,** no wear given up on either tree.

### 35.6 §34.3 and the head of §34, corrected

**§34.3 closed:** "her own file reaches no line I found untrue on this road and no state that no
order serves." **That was untrue,** as the reader found (nudge 159, item 1).
- **On my own 720 runs** (02:00 and 14:00), one run said a tack she did not lie on, twice: the
  trader in 30 kn by day, on the larboard tack, the larboard watch. It is the run §34.3 names as
  casting after filling away and giving the cast up. Filled away, she came up through the wind:
  - at 159 s, "Braced full on the larboard tack; steering NNW (338°); she has no headway on her
    yet.", the wind 52° on her starboard side, with 3.9 kn of sternway;
  - at 187 s, "She gathers headway; filled away on the larboard tack.", 148° off on the starboard
    tack.
- **Why I did not see it:** I read her lines for the tack her road had given her, not for the side
  the wind was on when each was said, and I counted the run served by where she lay at 900 s.
- **At 12:00,** which my grid had not, two more: the trader in 30 kn on the starboard tack, the
  larboard watch (said twice); and the reader's own case, the trader in 25 kn on the larboard
  tack, the starboard watch. Told she had "filled away on the larboard tack" while she lay on the
  starboard, and told no order, she was left at 900 s 129° off with sternway: a state no order
  she was told serves.
- **The probe now reads it** (`way160b.py`, scratch): each line that names a tack, or the side the
  wind is on, is held against the side she lies on at that tick, the wind within 10° of her head
  or her stern judged neither. Before the engine's part, on 2c3788d, over the three hours: 5 such
  lines in 3 runs, the three above, and no other.
- After the engine's part: §35.5.

**The head of §34 said** "the two that failed are truth 51's pace floor, a clock test that fails
alone on the package's branch too". Inexact: two tests failed at truth 51's floor, the day under
systems and 7-159's convoy of six. Alone, 7-159 failed on the package's branch both times, and the
day under systems passed all four times on both trees (§34.5 had it right). The head of §34 is
corrected in place, old beside new.

### 35.7 Today's twenty and her own orders, read on the tree that holds package 133

**Read on the merge itself,** 21a0ef9, which holds package 133 and the engine's part (nudge 162):

- **Today's twenty,** §34.4's 69 cases: each of the twenty's files on one road through the
  ordinary orders, and the 49 shipped scenarios for an hour. Run on the package's branch at
  80e6d8fa, with no file of hers, and on the merge: **the same in all 69, every line,** 2,761 on
  the road and 2,611 in the scenarios. Against the tree before package 133, 18 differ, package
  133's own, such as "Sail is made and she is steered SSW (202°): the watch braces her yards for
  the course."
- **Her own orders,** 36 cases: her two files at 02:00, 12:00 and 14:00, in 8, 15 and 25 kn, on
  two roads. One is §34.4's ordinary orders. The other is hers: `set all sail`, `set the treou`,
  `take in the treou`, `set the mainsail`, `lie a-try`, `shift the mainsail`, `reef the mainsail`,
  `tack ship and leave the lateens`, `wear ship`, `heave to` and `fill away`. On the merge, all
  36 are as on the scratch tree with package 133, 5,311 lines. Against the tree before package
  133, 30 are the same line for line. The other 6, the trader in 25 kn, differ in one line's
  words: her `trim sails` at 600 s is answered "Two yards to be braced to the wind, 67° on the
  starboard bow; the braces wait for hands: the hands are setting the mizen; ..." where it was
  "Braced two yards to the wind, ...". That is package 133's 27c, a brace that only waits says
  so, and it is true: the next line, "Bracing the yards: not hands enough for all at once; the
  hands take them in turn.", was there before, and every later line is the same.
- **Her road** (§35.5) is the same on the merge as without package 133. Its §0.6 holds a hull with
  a whole lateen out of its rules, and on her road it is so.

**Today's twenty unmoved by the engine's part:** the engine's proof, carried here. It is in its
report, `docs/design/Report-Package90-Engine.md`, as pushed at **456d5058** on `…/pkg-90-served`
(after the package's branch took 15cc43b7), the section "The tiers on 34989a29, and 15cc43b7: my
merge of package 133", under "15cc43b7", the point "Today's twenty, byte for byte". It ran
`014e6626` against `15cc43b7`, 120 scenes: each of the twenty in 8, 15 and 25 kn, by day and by
night, given `heave to` (900 s), `fill away` (600 s), `lie a-try` (900 s), `fill away` (600 s) and
`wear ship` (600 s). Her snapshot every 5 s, her graph every 60 s, and every reply and line were
compared. Package 133 moves 68 of them against e0846949, and the engine's part moves none on top
of it. Its earlier proof on `e0846949` against 34989a29, the same 120 scenes, byte for byte, is
in the section "34989a29 pushed, its tiers running; nudge 161's sixteen" (957bb71), and its notes
are in docs/dev/TuningNotes.md, "Package 90, the tartane's list of seven, the engine's items".

**My own check beside it,** the 69 cases on 2c3788d and on the scratch merge with 34989a29 alone:
the same in all 69, every line, 2,876 on the road and 2,610 in the scenarios. On 2c3788d they are
also §34.4's, line for line, so my items 6 and 7 moved none of them either.

### 35.8 The gate's runs

Both on 3707ebf, the merge and the notes, by `python -m pytest -n 4 -p no:cacheprovider -o
addopts="--dist loadgroup"`, one after the other, never two at once.
- **Over every hull, `--slow -m every_hull`: 1,517 tests, 1,517 passed,** none failed or skipped,
  in 364 s. "xdist groups: 2 whole on one worker, 0 split". The same 1,517 as on the scratch
  merge before it, each passing there and here, none gone and none come. The package's branch at
  e0846949 marks 1,379 on its twenty hulls; her two files' share and her renamed tests make the
  difference, as §35.4 counts.
- **The fast tier whole: 10,473 tests, 10,472 passed, 1 xfailed,** none failed and none
  skipped, in 3,868 s. "xdist groups: 73 whole on one worker, 0 split". The xfail is the trunk's
  own mark (decision 60).
- **Test by test against the scratch run** (the fast tier whole on 2c3788d with 34989a29 applied,
  10,406 tests, every one passing or skipped):
  - 69 came: 68 of package 133's, in `tests/test_handling_133.py`, and one of
    `tests/test_lateen_whole.py` that package 133 renamed
    (`test_a_sheet_eased_outside_a_cast_is_the_holding_sheet_today_and_the_lee_on_a_lateen_hull`);
    all pass;
  - 2 left: that test's old name, and `tests/test_director.py`'s
    `test_the_directors_words_and_acts_reach_no_station_and_no_play_log_and_the_effects_do`, which
    package 133 put in `SLOW_TESTS`;
  - 8 skipped in the scratch worktree, where the base commit f5be9110 they read could not be
    found, pass here;
  - none that passed there fails here.
- **The clock tests of nudge 146** passed in the whole run: `tests/test_replay.py`'s fingerprint
  (0.08 s), and `tests/test_mcp_server.py`'s stand-by tests; truth 7-284 passed (0.34 s). None
  failed, so none was run alone.
- **The rest of the slow tier and the pace tests** are not this gate's; the engine ran them on
  34989a29 (its report 456d5058), and the coordinating session will run pace on this hash on a free
  machine.

### 35.9 Found, not mended

- Four names in `SLOW_TESTS` are no function on the merge nor on `…/pkg-90` at e0846949, so they
  mark nothing (listed in docs/dev/TuningNotes.md). The trunk's, not mine.
- `tests/test_schooner_mast.py`'s guard over every file is not in `EVERY_HULL_TESTS` on
  `…/pkg-90` either; like truth 7-190, the step's choice, and I left it.
- **The carried faults her road reaches** (`docs/dev/CarriedForward-M7.md` §4, as the trunk has
  it at 3cd2363f). I held each of the 1,080 runs on each tree against them:
  - **Fault 76, reached once in 1,080, on every tree alike** (2c3788d, the scratch merge, and
    package 133's): the reader's case, left to her watch after `fill away`. She is told
    'Box her off' at 115 s and 'Wear ship' at 181 and 215 s. Given neither, her watch casts her
    at 307 s and gives the cast up at 426 s ("She will not cast; draw the jib and trim the mizen
    as she lies."). She is taken aback at 435 s, and that is said. From 556 s to 900 s nothing is
    said but the tide, while she goes astern at 0.1 to 1.5 kn, her head 95 to 129° off the wind,
    the topsail aback at the end. That is fault 76's last sentence: aback with sternway, no
    manoeuvre in hand, and not said again. Its cause is the engine's words and the helm's, not a
    figure of hers. The first order she was told serves her: given `box her off`, she is
    close-hauled at 82° and 6.6 kn 900 s on. No other run on her road ends a segment going astern
    for 240 s or more with nothing said. Where she does so hove to, she was told she is hove to,
    or told why not with the order that serves.
  - **Fault 70** (a wear that will not answer, unsaid): not reached. Every one of her 125 wears
    on the road is done, between 388 and 896 s; but see the next point for how near 900 s.
  - **Fault 71** (lying to in a gale one case in three): hers, carried. The engine's builder
    found it on her, and her design's A8, not built, is where it is mended.
  - **Faults 72 and 74:** not on her road. It gives no course too near the wind, and it runs on
    one system only.
- **Found on her road and on no list: the trader's wear, held while her lateens are shifted, says
  "Steady" every twenty seconds.** It is so on every tree, §34's too, and I missed it there.
  - What happens: on the trader (`data/ships/tartane.yaml`), every one of her 67 wears comes
    round and is steady on the new tack, close-hauled, 191 to 500 s after the order. She then
    stands on at 6 to 7 kn, but "Wore ship" comes only 620 to 896 s after the order. Meanwhile the
    helm says "Steady on SSW (202°)." (or NNW) every twenty seconds: 8 times in one wear, 17 to 36
    in the other 66. Nothing else is said, and no line says her lateens are being shifted.
  - The four longest, the trader in 35 kn at 02:00 with the larboard watch: I sailed them again
    past 900 s, their lines not cut at forty. They were done at 873, 887, 887 and 896 s, with 35
    or 36 "Steady" lines each. 896 s is four seconds inside the wear's give-up at 900 s
    (`wear_timeout_s`, `data/evolutions/wear.yaml`). A little slower, and she would be told
    "Could not wear" while standing on at 7 kn on the new tack.
  - The coastguard's 58 wears are done in 388 to 657 s, with 1 to 13 such lines.
  - The cause, as read and not traced: the wear's come-to ends when her whole lateens are
    shifted (`freesail/evolutions/scripts.py`, `LateenChange`). Where her party of hands does not
    serve every yard at once, it shifts them one after another, the main first. The trader's
    hands are few, the coastguard's many. Meanwhile the come-to sets her helm's "steady" afresh
    each tick when no course was given, so it is said again every twenty seconds. Its own comment
    says a course ordered has it said once.
  - Not mine to mend: both are in `scripts.py`, in no row of mine. Her ten hands are her
    design's complement (§13).
- **A choice for the owner, not yet ruled** (the lead's nudge 163). What a player sees, either
  way:
  - **Carried as it is:** after `wear ship` on the trader in 15 kn or more, the log reads
    "Steady on SSW (202°)." up to 36 times over five to twelve minutes, with no word of the
    lateens. Then "Wore ship". She is sailing well the whole time, and the player cannot tell
    why the wear is still in hand. In a harder case she would be told "Could not wear" though
    she has worn.
  - **Mended by the engine:** "Steady on SSW (202°)." said once, as for a course given, and a
    line when her lateens are shifted. Her wear's time is unchanged.
  - **I would choose the mend,** by the engine, and carry it until then. Her wear's time is left
    as the engine's rate for shifting a lateen makes it; only the words mislead.

### 35.10 The engine's offer: her file's case and its sixteen, not pinned

The engine offered me its 07:19 section's case on her file, and its sixteen, measured on my tip
4f44643 with its `scripts.py`, to pin if I want them. These are the reader's scene in 25 to 40 kn,
both watches, with `heave to` for `lie a-try`: she is laid to in 5 of 16 under whole plain sail,
5 of 16 reefed, 6 under `shorten sail`, and every run not laid to is served by the order its
failure names. **I have not pinned them.** They measure carried fault 71, and her design's A8, the
gale's reduction to the mizen and the storm jib, is where it is mended. A pin of five in sixteen
would hold the fault in place, and the engine's own truths of item 2 already hold the refusal's
words (`tests/test_lateen_whole.py`). A player sees nothing either way: a pin changes no line she
is told. If the owner would rather have the count held until A8, it is one test in
`tests/test_tartane.py`, and slow.

### 35.11 At this step's end, on 3707ebf

- `python tools/gen_ships.py <scratch>` gave all twenty-two files byte for byte as committed.
- ruff is clean.
- Every file I touched is LF only.
- No Python line was added in this step; in 527fc3c none is over 100 characters.
- No line I added, and no message of this section's commits, names a model or its maker. The
  merges bring the engine's report and notes, package 133's files and the lead's
  `docs/dev/M7-WorkPackages.md`, which name branches and the tiers; they are theirs, and I have not
  touched them.
- Nothing under `docs/agents/consent/`.

### 35.12 Her hash

**Her hash is the commit that adds this section,** on 3707ebf (21a0ef9, the merge of `…/pkg-90`
at 80e6d8fa, and the notes).
- **Who did which:** the engine did items 1 to 5, item 3 among them, in 34989a29; I did items 6
  and 7 (527fc3c, its notes in 4f44643) and §34.3's correction (§35.6).
- It adds this report alone, and no test reads it, so the gate's runs on 3707ebf are her hash's.
- Today's twenty and her own orders were read on the tree that holds package 133, the merge
  itself (§35.7).
- **Put to the owner, in plain words, with my choice:** item 6's refusal clause (§35.3); the
  trader's wear saying "Steady" every twenty seconds while her lateens are shifted (§35.9); the
  engine's sixteen, not pinned (§35.10).
- Her files are §1's. Nothing was rebased or forced.

### 35.13 The owner's preview of b00323a: one `trim sails` on the bad hand takes her aback

Relayed by the coordinator after the owner's live preview of my hash. The record is
`docs/playtests/2026-12-05-tartane-final-preview/README.md` on `…/pkg-90` at ed41491e. Diagnosed
only: no code, ship file or test is changed, and her hash stays b00323a.

The owner's run, reproduced exactly on the trader: seed 7, `--wind 0,12`, `--heading 180`, from
rest; `set plain sail`, 600 s; `steer 270`, 420 s; then `trim sails`. The figures below are from
that run, and from the same state at 1020 s given other orders (scratch probes, not committed).

**1. Why she spins: her lateens' sheets are hauled in on the weather side.**

- **How she came to the bad hand.** Her lateens were set to starboard, then the lee, the apparent
  wind 175° on the larboard quarter, and each sheet was held to that side (`held_side`
  "starboard"). At 600 s her head lay at 180.02°, a fiftieth of a degree past dead aft by the
  mean wind. So the turn to 270 was judged to cross neither the eye nor the wake
  (`freesail/orders/navigation.py:575`, `_crosses` at 440). It was given to the helm, not worn.
  The coastguard, on the same orders, lay at 179.57° and was worn, her lateens shifted.
- **What the line said.** At 615 s: "The wind has come across the stern to the starboard quarter:
  the mainsail and the mizen lie on their masts; shift the mainsail and the mizen when you will"
  (`watch_the_stern`, `navigation.py:1144`). That is words only. Nothing led the sheets over, so
  each stayed held to starboard, now the weather side.
- **Untrimmed, she was not aback.** At 1020 s both sheets were eased right off (hauled 0). A sheet
  eased right off is read to the deck's lee whatever side it is held to
  (`freesail/evolutions/trim.py:480–487`): its held side counts only once it is hauled. She held
  W at 1.76 kn, her lateens lifting at 85° (thrust −0.01 kN).
- **The trim's yard was not the cause.** `trim sails` braced the topsail yard first (five hands)
  to 46°. It drew from 1050 s (+1.0 to +1.2 kN), and she went 1.76 → 2.34 kn.
- **The trim's sheets were.** Each lateen's sheet is started with no side said
  (`freesail/orders/verbs.py:1633`) for the lee-side angle of the wind she has (line 1624,
  `trim.wanted_sheet_angle`). For a whole lateen, `TrimSheetScript.begin` keeps the side its sheet
  is held to (`freesail/evolutions/scripts.py:9437–9446`, the mend of nudge 108). The held side
  was starboard, so the first fathom hauled moves the read cloth from the lee to windward
  (`trim.py:480–481`).
  - The great lateen at 81.3° had a thrust of −0.47 kN at 1100 s, was backed at 1115 s, and was
    hauled on to 50.5°.
  - The mizen did the same from 1130 s and was backed by 1140 s.
  - "Taken aback" came at 1139 s. The helm went hard over (−35° by 1210 s) and could not hold
    her: 268° → 315°, her way gone (0.04 kn at 1215 s).

The cause is the sheets, not the topsail yard and not the helm. From the same state at 1020 s:

| Order | What she did |
|---|---|
| `brace the yards to the wind` (yards only, the same yard to 46.5°) | held W at 2.43 to 2.50 kn for five minutes, never aback |
| `shift the mainsail and the mizen` (about thirteen minutes with her company), then `trim sails` | held W at 3.8 to 4.4 kn over five minutes |
| `steer 090` instead (her lateens to leeward, the good hand), then `trim sails` | 3.95 kn on her course five minutes on |

The fault lies where two things meet:
- the wind is brought across the stern by the helm, and the sheets are left held to the old lee;
- the trim keeps that side.

Either alone is harmless. Together, the first fathom of a sheet carries the cloth across the
deck.

**2. The advice at 652 s (04:10): "Her sails lifting, the wind 86° on the starboard bow: the
yards are not trimmed for this course; trim for close hauled, or keep her away."**

- **True:**
  - her sails lifting;
  - the wind 86° on the bow;
  - the yards not trimmed (the topsail yard square);
  - "keep her away".
- **Not hers: "close hauled".** At 86° she is four degrees before the beam. The order's own line
  puts close hauled at 58°: "Braced two yards for close hauled, the wind to come, 58° on the
  starboard bow". The words are fixed in `freesail/physics/integrate.py:283–291`: any square
  yard with room to brace up, the wind forward of the beam, is told "close hauled" (package 45c).
- **Obeyed on the bad hand,** `trim for close hauled` takes her aback as `trim sails` does:
  - aback at 1140 s;
  - round through the wind;
  - her topsail and jib aback by 1271 s.
  
  `trim for the wind abeam` does the same.
- **On the good hand** the advice serves: 3.96 kn, as `trim sails` gives.

The advice does not spin her; the trim does. "Close hauled" at 86° names a point she is not on.
That line is the engine's, for every ship, under `freesail/physics/`, which nudge 163 keeps
closed. I would leave it.

**3. Whose it is.**

- **The engine's.** The cause is in `verbs.py`, `scripts.py`, `trim.py` and `navigation.py`. Her
  file gives only her whole lateens.
- **Her file reaches it.** The owner met it on the trader with the plainest orders. On the same
  orders the coastguard was worn instead. Her code is the same, but I have not run her into it.
- **By the measure's two parts, it is neither.** Each line said is true, save the point named at
  04:10. And it is not a state no order serves: `box her off` served her.
- **A ruling already owes it before her file.**
  - The lead's ruling of 28 November (nudge 108): "`trim sails` on the bad hand taking her aback
    is the engine's, owed before her file".
  - The ruling of 29 November (nudges 113 to 117): "`trim sails` on the bad hand must not leave a
    lateen hull slower than untrimmed".
  - Both are in `docs/dev/CarriedForward-M7.md` §7.
- **Why the mend at 0fb6af8c missed it.** Its truths reach the bad hand by `tack ship and leave
  the lateens`, whose sheets are led over to the new lee: `tests/test_lateen_whole.py`,
  `test_trimmed_on_the_bad_hand_a_whole_lateen_is_never_sheeted_onto_its_mast`, and T-4 in
  `tests/test_tartane.py`. They do not reach a bad hand come by the helm across the stern, whose
  sheets stay on the old lee.
- **It is not among faults 37 to 76.** Fault 37 is a trim made while she gathers way after a tack
  (mended by package 133). Fault 66 is a yard on deck braced.

**4. What I would do.**

- **Mended before she joins.** A player who runs her off and steers across the wind by the stern
  is told her lateens lie on their masts. `trim sails` then braces her yard and hauls her
  lateens' sheets on the lee side. She sails on, on the bad hand, slower than shifted (as T-4
  measures it), and is never taken aback by her own trim.
- **Carried to the engine, or left.** In her first hour, the same player is spun round by the
  trim, or by the advice. The way out is `box her off`, which the owner found, or not trimming
  at all, or shifting first.

**My pick: mend before she joins, in the engine's hash, into the new hash she now waits for.**
- The rulings of 28 and 29 November owe it before her file.
- The owner met it in a first preview.
- Her hash already waits until Thursday for the viewer's mend.

Where to mend is the engine's choice. I read two places at the cause:
- **(a)** When the wind comes across the stern by the helm, a whole lateen's sheet is led to the
  new lee: `watch_the_stern` already sees the moment. Eased or hauled, she is then read on one
  side.
- **(b)** `TrimSheetScript.begin` holds a whole lateen's sheet to the lee when no side is said and
  its held side is now the weather, as `set_sheet_angle` already does (`trim.py:563–566`). A
  sheet held to windward on purpose is a heave-to's, and `trim sails` declines while she lies to.

(a) is nearer the cause; (b) also guards any other way a held side is left to windward.

The truth wanted is the owner's run itself: never aback, and not slower than untrimmed.

**One more thing, the engine's (`navigation.py:575`).** The steer's judgement reads her head
against the mean wind, while her sails lie to the apparent wind, here 5° the other side of dead
aft. Within those few degrees, her two files were told apart by under half a degree of heading:
one worn, one left to the helm. I would put it with the mend, so the owner can say whether a
turn by the stern is judged by the wind her sails feel.

### 35.14 Before the merge of the engine's part: two of the viewer's tests fail on its branch

The coordinator asked me not to merge yet. I am preparing that merge in a scratch tree, with
nothing pushed but this note: `…/pkg-90` at 2a37b408 and `…/pkg-90-served` at 185fc58f, over my
tip.

- **The engine's branch fails two of the viewer's tests where Node is installed** (they are
  skipped where it is not). Run alone on `…/pkg-90-served` at 185fc58f, in
  `tests/test_view_geometry.py`:
  - `test_a_boat_towed_astern_is_drawn_on_her_painter_at_her_length_on_the_water` (line 8787);
  - `test_a_boat_away_from_her_painter_is_not_drawn_and_the_frame_holds_her_place` (line 8835).

  The snapshot's boats now carry `place` (`{'id': 'boat', 'in_tow': True, 'place': 'in_tow'}`),
  and the two tests' fixture `towing` still expects `{'id': 'boat', 'in_tow': True}` and
  `{'id': 'boat', 'in_tow': False}`. Every other test in `test_view_geometry.py`,
  `test_boat_towed.py`, `test_boat_drawing.py`, `test_map_view.py` and `test_view_action.py`
  passed there (1,450 and 121). The tests are the viewer's and the change the engine's: not
  mine to mend. My merge's tiers cannot be whole until they are.
- **The viewer's T-v5 guard fails on her two files once they are on the tree.**
  `test_no_square_sail_between_two_standing_yards_moved_with_the_topsail_over_the_treou` reads
  that no committed file has a square sail over a yard crossed only for flying sails. Her topsail
  over her tréou is that case, as its docstring says, but her files were not on the viewer's
  tree. It fails on the merge of `…/pkg-90` at 2a37b408 alone. In my merge I add her two rows to
  it (`OVER_A_FLYING_YARD`, both ways: her topsail on her two files, none on any other).
- **B-1 in my merge.** Her builder drops `towed` (her two files regenerated byte for byte), her
  boat's note says how she starts and the orders that veer and hoist her, and her rows and tests
  that read her boat in tow are moved, old beside new. The three conflicts (`action_scripts.py`,
  both helpers kept, as the engine did; `test_boat_towed.py` and `test_view_geometry.py`, the
  engine's guards kept with her rows) are resolved in scratch. The fast tier on that scratch tree
  is running.

### 35.15 The fast tier on the scratch merge: four more of the engine's, failing on b958fa91 alone

The whole fast tier on the scratch merge (`…/pkg-90` at 2a37b408, `…/pkg-90-served` at 185fc58f,
my tip and §35.14's resolutions): 10,569 passed, 6 failed, 1 xfailed, in 1 h 14 min. None of the
six is mine:
- two are §35.14's, passing on the engine's fixed head b958fa91;
- the other four fail on b958fa91 alone, without my branch, and none needs Node (77 run, 4
  failed).

The four:

1. **`tests/test_ships.py:564`,
   `test_a_chase_through_the_winds_wake_wears_her_and_does_not_leave_the_yards_braced`.**
   - `give chase`, the brig broad on her starboard quarter, is now steered by the helm: "Gave
     chase to a sail on the starboard quarter, bearing SE by S. Helm ordered: steer SSE (152°)."
   - The test wants "lies across the wind from her head, by the stern; she is worn round for it".
   - Not measured by me. T-w's judgement by the wind her sails feel, or T-w2's eight points, is
     where I would look.
2. **`tests/test_in_world.py:223`,
   `test_the_library_topics_are_in_world_on_a_kings_ship[catalogue]`.**
   - Line 195 of the catalogue reads `data/evolutions/clear_for_action.yaml`'s description.
   - That now holds "2026-12-05" ("the owner's B-3, B-4 and B-8 of 2026-12-05"), flagged "a date
     of the build".
3. **`tests/test_settee.py:259`,
   `test_only_the_settees_files_call_all_hands_where_the_watch_is_too_few`.**
   - `veer_boat_astern` and `hoist_in_boat` now call all hands where the watch is too few.
   - The guard's set does not name them.
4. **`tests/test_known_truths.py:21844`, truth 7-606 [the-list-holds-its-kin].**
   - Checkpoints hold `HoistInBoatScript`, `VeerBoatAsternScript` and `_BoatPlaceScript`.
   - The list does not admit them.

**Her own tests on that tree pass, with B-1 and the three conflicts resolved as §35.14 says.**
Her slow tier, `--slow -m every_hull` and her pace are next, on the scratch merge moved to
b958fa91.

### 35.16 Every hull and the slow tier on the scratch merge: my part clean, two more of the engine's

On the scratch merge moved to b958fa91 (§35.15's tree with the engine's fixed head merged over it,
no conflict). These are not the reported runs: those come on my one merge of `…/pkg-90`.

- **Every hull, `--slow -m every_hull`:** 1,451 tests, 1,450 passed. The one failure is §35.15's
  settee guard, the engine's.
- **The slow tier, `--slow -m "slow and not pace"`:** 753 tests, 742 passed, 9 xfailed (the
  trunk's own marks), 2 failed, in 1 h 53 min. Neither failure is on her files; both fail the same
  way on b958fa91 alone:
  - `tests/test_known_truths.py`, truth 7-499 (the frigate from Port Mahon to Tarragona's road by
    her short book): an urgent line at tick 5,033, at 5.3 kn, where the truth wants none (line
    17833 on b958fa91).
  - `tests/test_captain_trials.py:453`,
    `test_the_merchant_hauls_off_from_a_privateer_and_waits_in_the_road_for_a_wind`: her fourth
    step, "beating", comes at 60,240 s where the pin has 59,940.
- **None of her tests failed** in any tier of the scratch merge, with B-1 dropping her boat's
  `towed`.
- **What B-1 does to her way, measured once.** T-4's case (truth 7-684, seed 7, 15 kn, tacked
  leaving her lateens; the test asserts only the ratio):

  | Her boat | On the bad hand | Shifted |
  |---|---|---|
  | aboard, as filed now | 4.09 kn | 4.28 kn |
  | a copy starting her in tow | 4.03 kn | 4.22 kn |

  The tow's drag costs her 0.06 kn at about 4 kn. The figures in that test's docstring (3.96 and
  4.19 kn) were measured on an older tree. I will correct them, old beside new, in my merge.

### 35.17 The fast tier on the scratch merge at fb820b57: whole

On the scratch merge moved to the engine's head fb820b57 (its report at 19fce118) and to `…/pkg-90`
at 59e00713 (Part F's T-w3), both merged over §35.16's tree with no conflict. These are not the
reported runs: those come on my one merge of `…/pkg-90`.

- **The fast tier, with Node:** 10,578 passed, 1 xfailed (the base's), 73 groups whole, 0 split,
  in 1 h 08 min. §35.14's two view tests and §35.15's four now pass; none of the tier fails.
- **Her own files' tests** (`test_tartane.py`, `test_boat_towed.py`, `test_view_geometry.py`,
  `test_probes_90.py`, `test_lateen_whole.py`): 2,406 passed.
- **T-4's docstring, corrected in scratch for my merge, old beside new.** On the bad hand,
  untrimmed, 3.96 → 4.09 kn. Shifted, 4.19 → 4.28 kn, so the bad hand's loss is 5.5% → 4.4%. The
  great lateen is still shifted in 564 s. Trimmed every two minutes, 3.57 kn with her topsail yard
  braced in from 64° to 56° → 4.14 kn with the yard left at 64°. No assertion moves.
- **The engine's 210b8521, read:** the merchant's trial moves by T-w3 as ruled, and its three pins
  are in `tests/test_captain_trials.py`, which my part does not touch. I take whatever head is
  merged onto `…/pkg-90`.
- **Waiting:** I merge `…/pkg-90` once, when the engine's final head is in it. Then come the tiers,
  every hull and her pace on that one hash, and the owner's decisions of 2026-12-05 in my report.

## 36. Her one hash: the package's branch merged once with the engine's part, her boat aboard

The coordinating session merged the engine's part onto `…/pkg-90` at 83c6ac9c (the engine's head
7bb66414, its report 9060d366) and asked me to merge `…/pkg-90` once and make my one hash. **It
is 9135d066**, the merge, on 12ac547c (§35.17). This section is pushed after it, in a commit that
adds this report alone; no test reads it, so the runs on 9135d066 (§36.4) are the tip's too.

### Decided by the owner while the gate was closed

**2026-12-05,** and B-11 on 2026-12-06. The owner's answers, quoted as given, as Part F records
them (`docs/design/Decisions-Package90-2026-11.md` on `…/pkg-90`: at 83c6ac9c, and B-11 at
73695314), with what each asked in a few words. The first three are §35's, repeated here so that
the whole list is in one place. B-11's row is on `…/pkg-90` after my merge. It is docs only, and
I have not merged `…/pkg-90` a second time for it: my one merge stands.
- **T-35a** (`set all sail` with her plain sail set, §35.3): "Add the clause (Recommended)" (the
  engine's; in its part, so in this hash).
- **T-35b** (the trader's wear saying "Steady" every twenty seconds while her lateens are shifted,
  §35.9): "Engine mends it later (Recommended)" (the engine's; in its part, so in this hash).
- **T-35c** (the engine's sixteen, her heave-to in a gale, §35.10): "No test for now
  (Recommended)".
- **T-bt** (her boat, towed astern on passage by her design: an order to hoist it in or veer it, for
  every ship): "I think that it should definitely come, but it needn't hold up the hash. My idea was
  that the boat, when towed astern (as it is when cleared for action, or otherwise), would be shown
  in the viewer, and that the Tartane would be a good first usage of that as the painting reference
  showed it clearly. Logically, I think the boat should be able to be kept aboard somehow, no
  differently than any other ship keeping it's boat, and that hauling or hoisting it in shouldn't be
  too complex of an order." (an order to hoist or haul a towed boat aboard, and to veer it astern
  again, for every ship; the engine's, as its own small hash after her; her hash b00323a2 not
  waiting)
- **T-v4** (her hash b00323a seen live (a note, not a ruling)): "My main visual note is that the
  Tartane is solid, and I like that the lateens press against the mast visually when on the
  incorrect side. The lateens also pinch towards the mast at the center when on the correct tack,
  though, whereas they should fill to their normal shape when on the correct side of the mast."
  Then: "If I had to guess, it is something relating to how the sail is rendered to press against
  the mast on the wrong tack, as it appears correctly when on the wrong side, it just doesn't fill
  out fully as most of the sails do when on the correct side, visually." (its cause, read in the
  drawing: `lateenCut` draws a whole lateen the same on both hands, a flat cloth through its slings
  at the mast, moved only a mast's half-diameter to its yard's side; and `quadSail` bellies its
  leech along the cloth's normal, which sheeted off points to leeward and forward, so the leech bows
  in toward the mast; sent to the viewer, the bad hand's press kept)
- **T-v4a** (whether her hash waits for the viewer's mend of T-v4): "I think it can wait for it, as
  we have time to work until Thursday when the weekly reset occurs. Let's improve some things." (her
  hash b00323a2 waits: the viewer's hash goes onto claude/pkg-90, her branch takes it, and her one
  hash is reported again with both tiers whole and her pace run; the lead's gate expected back on
  Thursday 2026-12-10)
- **T-v4b** (her three whole lateens compared in the preview (a note, not a ruling)): "I compared
  the bouffette and the main lateen again, and the mizzen, and only the main seems to have this
  noticeable pinch on the correct tack. The mizzen appears correctly on both tacks. The bouffette
  appears correct on the correct tack, and still filled on the incorrect tack, rather than pressing
  against the mast." (its cause, read in the drawing and her file: `lateenCut` swings a whole lateen
  rigidly about the vertical through its slings; her great lateen's clew is on deck at the foot of
  her upright main (Forfait p. 121), directly under the slings, so it never moves while the peak
  swings to leeward, and the cloth converges on the mast on either hand; the mizen's clew is 0.85 m
  forward of its slings (its mast raked aft 10°) and the bouffette's 1.20 m, so both swing. The
  press on the bad hand that the owner likes comes from the same geometry on the great lateen and
  the mizen; the bouffette has none. Corrects T-v4's reading of the belly, sent to the viewer)
- **T-v5** (her topsail with the tréou set, sheeted to the tréou yard): "I like the idea of sheeting
  it to the treou yard, it may just need some adjustment of how the drawing changes. You can get a
  picture with the topsail currently set alone to see the difference, I think if the upper part of
  the sail did not become narrower, and the sheeting to the yard was a bit less extreme, it might be
  right." (sheeted to the tréou yard, kept; the head as cut, not narrowed; the clews brought in from
  the yard's arms; the viewer's, in the hash with T-v4's mend, which her hash waits for)
- **T-v6** (the viewer's hash a1f9330 (T-v4b and T-v5)): "Much better, and good to merge by me."
  (merged onto claude/pkg-90 with its judgements as built: the clew's hinge, the mizen's yard on its
  raked mast, the topsail's clews between her breadth and the tréou's arms; her hash takes it)
- **T-h** (which of her pending items go into her one hash): "For the boat order, I think that this
  deserves a look as I believe some of my rulings may have been the wrong ones. The boat needn't be
  towed astern as a default state, the view should re-scale when the boat is towed astern or
  away/aboard, and the hoisting aboard/veering astern can be built to be  generalized across ships.
  We can focus on the basic functionality first, allowing for some further refinement and expansion
  once the lead has their input. For now, the hoist in and veer/tow astern orders, and clearing for
  action towing the boats astern, visualized by the single boat for now for generality. I am
  available for design rulings and plan review for this as it is a larger feature." With "Engine's
  two small mends (Recommended)", "The boat order" and "The trim spin, if hers". (all three into her
  one hash. The boat, revisiting T-bt and her design's decision 11: not towed astern by default; the
  view rescaled when the boat is towed astern, away or aboard, revisiting the fixed frame of T-f for
  the boat; orders to hoist a towed boat aboard and to veer or tow it astern, general to every ship;
  clearing for action tows the boats astern, drawn as one boat for now. The basic function first,
  refined once the lead has given their input; a design and plan for the owner's rulings and review
  before it is built)
- **T-w** (a turn across the wind by the stern judged by the mean wind or by the wind her sails
  feel): "The wind her sails feel (Recommended)" (judged by the apparent wind, for every ship: such
  a turn is worn and a lateen ship's lateens shifted to the new lee; the engine's, with its mend of
  the bad hand's trim, owed before her file by the lead's rulings of 28 and 29 November)
- **T-w2** (T-w as built does not wear the owner's run: the eight-point rule kept or not): "Keep the
  eight-point rule (Recommended)" (a turn of more than eight points is worn, under her sails' wind;
  T-w's eight moved scenes of today's twenty declared in TuningNotes, no pin moved)
- **T-w3** (T-w as mended by the engine at 844dfb3b: the wake a turn by the stern crosses is the
  mean wind's, her sails' wind's only where her head lies between the two wakes): "Yes, the mended
  reading (Recommended)" (the owner's ruling, replacing T-w's literal reading)
- **T-sh** (a sheet order with no side said on the bad hand, hauled on the old lee): "Yes, in her
  hash (Recommended)" (the engine's, a small mend with its own truth, before the boat is built; into
  the tartane's one hash)
- **B-1** (every ship starts with her boat aboard; whether a file may still start her in tow):
  "Aboard; file may start in tow (Recommended)"
- **B-2** (a boat with no hull file of her own towed by a stand-in hull): "Stand-in hull
  (Recommended)"
- **B-3** (clearing for action hoisting the boat out within its boats share's own time): "Within its
  own time (Recommended)"
- **B-4** (the way a ship may have and still hoist the boat out to tow): "Up to her towing speed
  (Recommended)" (above it she is left griped on the booms and said so; clearing under sail usually
  tows her, her drag slowing a chase a little)
- **B-5** (`hoist in the boat` in a sea that would swamp a boat alongside): "Refused in such seas
  (Recommended)"
- **B-6** ("hoist out the boat" (fault 69) the same as `veer the boat astern`): "Same as veer astern
  (Recommended)"
- **B-7** (the ship view's rescale as the boat goes into or out of the tow): "A step (Recommended)"
  (the viewer's builder may refine it later)
- **B-8** (the boat hoisted out and towed with sternway): "No hoist out with sternway (Recommended)"
  (with sternway the boat stays griped on the booms and the game says why; clearing and `veer the
  boat astern` tow her once she has headway)
- **B-9** (the boat orders by the boat's own name): "Yes, her own name too (Recommended)" ("hoist
  out the launch", "hoist in the long boat", "veer the yawl astern", as the game's own lines name
  her)
- **B-10** (`cut the boat adrift` by the boat's name): "Mend it now (Recommended)" (the boat she
  names is the one cut adrift, one she does not carry refused; in the engine's part for the
  tartane's hash, its tiers run once on the head with it)
- **B-11** (2026-12-06; whether her one hash waits for the viewer's part of the boat, every ship's
  boat drawn astern while in tow and the view rescaled in a step (B-7), which T-h's words included,
  or that part follows as the viewer's own hash): "No, it can follow" (her hash goes with the
  engine's part alone; the viewer's boat list is its own hash after, not holding her)

### 36.1 Who did which

- **The engine's builder,** on `…/pkg-90-served` to 7bb66414: T-35a and T-35b; the bad hand's trim
  and T-w, then T-w mended at its cause (the owner's T-w3); T-sh; the boat, B-1 to B-10; the
  settee's pin and the checkpoint list the boat moved; the merchant's three trial pins. These
  include the eight failures I found on the scratch merges (§35.14 to §35.16). The coordinating
  session says three readers passed every pin.
- **The viewer's builder:** T-v4's mend and T-v5, on `…/pkg-90` since 2a37b408 (T-v6: the owner's
  "good to merge").
- **Mine, in 9135d066:**
  - the merge itself;
  - B-1 in her builder and her two files;
  - the three conflicts;
  - her tests and docs moved to her boat starting aboard;
  - `OVER_A_FLYING_YARD` in the viewer's T-v5 guard;
  - T-4's figures;
  - the notes section, "Package 90, the tartane's merge of the engine's part" in
    `docs/dev/TuningNotes.md`.

### 36.2 The merge

- **9135d066** merges `…/pkg-90` at 83c6ac9c into 12ac547c, a merge commit; nothing was rebased
  or forced. Git stopped on the three files I had resolved in scratch (§35.14):
  - `freesail/evolutions/action_scripts.py`: both helpers kept. The engine's boat helper hoists
    out a boat on the booms where her way and the sea allow (B-3, B-4). Mine,
    `_boats_all_astern` (nudge 44, point 3), gives the boats' share of clearing no time where
    every boat she has already tows astern. Its rule now reads a boat's `towed` as her place at
    run time (B-1).
  - `tests/test_boat_towed.py` and `tests/test_view_geometry.py`: the engine's guards kept, with
    her rows (§36.3).
- **B-1:** her builder (`tools/ships/tartane.py`) no longer sets her boat's `towed`, and her
  boat's note says she starts aboard. `python tools/gen_ships.py <scratch>` gave all twenty-two
  files byte for byte as committed, her two among them; neither says `towed`.
- **Checked against the scratch merge of §35.17:** the tree differs only in the engine's last
  four files (7bb66414 and 9060d366: its report, its notes, `tests/test_captain_trials.py` and
  `tests/test_lateen_whole.py`) and in this report. `tests/test_lateen_whole.py` differs from
  83c6ac9c only by my own lines, the same lines as on my branch before the merge.
- Her boat veered astern by her watch of six is in tow 549 s after `veer the boat astern`, at
  anchor off Groix as at sea.

### 36.3 The pins moved, declared for a reader

Each is old beside new in its docstring or comment and in the notes section of §36.1. None is
loosened or skipped. Most follow from the boat's build: B-1 starts every ship's boat aboard, where
her files towed hers from the start, and the engine's guards list each committed file with a
boat, so her rows join them. Two do not: the T-v5 guard's rows follow from her files joining the
viewer's guard, and T-4's figures from the engine's trim and her boat aboard.
- **`tests/test_tartane.py`:**
  - `test_clearing_for_action_gives_no_time_to_her_boat_towing_astern` (12 kn on 292, seed 7).
    - Old: her file towed her boat. Clear at 282 s ("The boat towing astern on her painter; the
      ship is c…") and at quarters at 387 s. A copy without `towed` was clear at 351 s ("The
      boat griped fast on the booms; the ship is clear") and at quarters at 456 s.
    - New: a copy with `towed: true` (which a file may still say, B-1) gives 282 and 387 s, with
      the same line. Her file as committed gives 351 s ("The boat left griped on the booms, the
      ship making s…") and 456 s. The times are as before. The booms' new words are the
      engine's, the owner's B-8 sternway line: started at 4 kn with no sail set, she makes
      0.64 kn sternway when her boats' share comes. (Mended at the reader's word on 9135d066,
      §36.7. Old words: "at 4 kn she has too much way to hoist her boat out (B-4)".)
  - `test_one_in_her_towed_boat_hauled_alongside_is_in_the_boat_at_the_side`. Old: her boat in
    tow from the start. New: `veer the boat astern` and 600 s first, asserting "the boat towing
    astern on her painter", then `go ashore` and the belay as before.
  - `test_truth_7_684_on_the_bad_hand_her_great_lateen_draws_less_and_shifting_it_mends_it`:
    its docstring's figures, as in §35.17. No assertion moves.
- **`tests/test_boat_towed.py`:**
  - `SERVED_IN_TOW` (her two files served her boat in tow, both ways) is removed. The engine's
    `test_no_committed_file_is_served_a_towed_boat_or_a_lateen_shifting` now holds for hers.
  - `test_a_committed_file_is_given_her_boats_drag_only_where_it_tows_her` is renamed
    `test_no_committed_file_tows_a_boat_so_no_ship_is_given_her_drag`. Old: her two files were
    given `boat_in_tow` and no other file was. New: no file's boat is towed, and none is given
    her drag, aboard, away or lost.
  - `TOWED_BY`: two rows added, `coastguard-tartane` and `tartane`, each towing her own yawl's
    file (`boat-yawl-16`, 5.4 kn). Old: no row of hers.
- **`tests/test_view_geometry.py`:**
  - `TOWED_ON_FILE` (her two files drawn in tow from the start) is removed. The engine's
    `test_no_committed_file_tows_a_boat_so_none_is_drawn` holds for hers.
  - `test_her_committed_files_boat_is_drawn_astern_on_her_painter` is renamed
    `test_her_boat_veered_astern_is_drawn_astern_on_her_painter`, for both her files. Old: drawn
    astern at the start. New: `veer the boat astern` and 600 s first, then her snapshot's boats
    `[{"id": "boat", "in_tow": true, "place": "in_tow"}]`, 13 figures, her stem at the taffrail
    less `TOWED_ASTERN_M`, 4.572 m long.
  - **`OVER_A_FLYING_YARD`, in the viewer's T-v5 guard**
    (`test_no_square_sail_between_two_standing_yards_moved_with_the_topsail_over_the_treou`).
    The coordinating session accepted these rows as mine to add in my merge.
    - Old: the guard read that no file's square sail stands over a flying yard. Once her two
      files joined it failed on both (§35.14).
    - New: `{TARTANE: {"main.topsail"}, COASTGUARD_TARTANE: {"main.topsail"}}`. Her topsail
      over the tréou's flying yard is asserted as such, exactly that set for each file and none
      for any other. It is left out of the squares the guard counts.
- **`tests/test_probes_90.py`:** `KEY_CARRIERS["towed"]`, a boat starting in tow. Old: her two
  files. New: none.
- **Docs:**
  - `docs/design/Design-Ship-Tartane.md`: decision 19's row and the bullet "Her boat in a blow"
    each gain a note that B-1 revisits them. The old words stand.
  - `docs/primer/28-the-ships.md`, her boat's paragraph: she starts griped on the booms; she is
    towed by `veer the boat astern` or by clearing for action, and hoisted in by
    `hoist in the boat`.

### 36.4 The runs on 9135d066

One tier at a time, in this container, with Node (v22). Nothing else was running.

| Run | Result | Groups | Time |
|---|---|---|---|
| The fast tier | 10,578 passed, 1 xfailed | 73 whole, 0 split | 1 h 04 min |
| The slow tier, `-m "slow and not pace"` | 744 passed, 9 xfailed | 35 whole, 0 split | 1 h 47 min |
| `--slow -m every_hull` | 1,451 passed | | 6 min 20 s |
| Pace, `--slow -m pace`, alone, last, on one process | 16 passed | | 6 min 39 s |
| The base's pace, 83c6ac9c, the same way, after | 16 passed | | 7 min 07 s |

- **Nothing failed.** The fast tier's xfail is the base's (`tests/test_agents.py`, decision 60).
  The slow tier's nine are the base's nine, as in the engine's three shards on fb820b57.
- **Her own tests are in each tier and pass.** Every hull is 1,451, as on the scratch merge
  (§35.16); its one failure there, the settee's guard, is the engine's and is mended.
- **Pace beside the base's.** Truth 51's floor (500 ticks a second) held in both pace runs on this
  machine this morning. For figures, as the engine gave them: the three floor tests that failed on
  the engine's machine last night, alone, the base and 9135d066 in turn, three rounds, the
  machine otherwise idle. The floor is raised in scratch so that each prints its figure: a plugin
  in my scratch directory sets the test module's `BUILD_MACHINE_FLOOR` after collection, and no
  file of either tree is changed.

  | ticks a second, rounds 1, 2, 3 (mean) | base 83c6ac9c | 9135d066 |
  |---|---|---|
  | the day under systems | 730, 731, 741 (734) | 728, 731, 722 (727) |
  | the gates' day, the region loaded | 711, 672, 655 (679) | 671, 676, 691 (679) |
  | 7-159, the convoy of six at far detail | 661, 664, 633 (653) | 636, 640, 689 (655) |

  - The means differ by −1.0%, 0.0% and +0.4%, inside the base's own spread from run to run
    (11, 56 and 31 ticks a second). Of the nine pairs, five are lower, one is equal and three
    are higher.
  - This machine ran far faster this morning than the engine's or the owner's did last night, so
    these figures say nothing of the owner's machine. The coordinating session will run her pace
    there.

### 36.5 At this step's end, on 9135d066

- `python tools/gen_ships.py <scratch>` gave all twenty-two files byte for byte as committed.
- ruff is clean; every file I touched is LF only, and no Python line I added is over 100
  characters.
- No line I added, and no message of this section's commits, names a model or its maker. The
  merge brings the engine's report and notes and the package's decisions, which are theirs; I
  have not touched them.
- Nothing under `docs/agents/consent/`. Nothing was rebased or forced.

### 36.6 Her one hash

**9135d066**, the merge of `…/pkg-90` at 83c6ac9c, with her boat aboard (B-1) and the pins of
§36.3. This section is pushed after it, in a commit that adds this report alone.
- **The tiers on it are whole:** the fast tier, the slow tier, every hull and pace, as in §36.4.
- **In it, besides mine:** the engine's part, and the viewer's T-v4 and T-v5. The viewer's part of
  the boat follows as its own hash, by the owner's B-11.
- **Carried, not hers to mend now:**
  - veering her boat long in a blow, not built (her design, "Her boat in a blow");
  - T-35c, no test for the engine's sixteen.

### 36.7 The reader's two on 9135d066, mended: her one hash is now b5d60d36

The reader read 9135d066. Every pin §36.3 declares passes on its assertions, and the resolution
in `action_scripts.py` is clean. The verdict was a narrow FAIL, for one weakening I had not
declared and one reason I had misworded. Both are mended in **b5d60d36**, which succeeds
9135d066 as her one hash. It changes test lists and words, and no code of the game.
- **1. The every-hull names the merge kept** (`tests/conftest.py`, `EVERY_HULL_TESTS`).
  - The fault: the merge kept her branch's three old names. No test bears them since the
    engine's guards replaced those tests, so the engine's three guards lost their `every_hull`
    mark:
    - `test_boat_towed.py::test_no_committed_file_tows_a_boat_so_no_ship_is_given_her_drag`;
    - `test_boat_towed.py::test_no_committed_file_is_served_a_towed_boat_or_a_lateen_shifting`;
    - `test_view_geometry.py::test_no_committed_file_tows_a_boat_so_none_is_drawn`.
    They ran in the fast tier on 9135d066, so nothing went unrun, but not under
    `--slow -m every_hull`. I ran every hull and saw it whole, and did not check its count
    against the engine's lists.
  - Mended: the engine's three names back, as on `…/pkg-90` at 83c6ac9c, and the dead three
    out.
  - **At its cause, a new check:** `tests/test_conftest_lists.py`, three tests.
    - Every list of node ids in conftest.py, found by what it holds (today `SLOW_TESTS`,
      `EVERY_HULL_TESTS` and `EVERY_SCENARIO_TESTS`), names only tests its file defines, read
      by the file's syntax tree. A test's parameters are read only in `SLOW_TESTS`, as conftest
      reads them.
    - Every fixture `DAY_FIXTURES` names is a fixture its file defines.
    - Run on 9135d066's lists, it fails, naming the three.
  - **Dead on the trunk's lists today:** four, on the trunk at 3465f79c and on `…/pkg-90` at
    83c6ac9c alike, all in `SLOW_TESTS` and none of my merge's. No function of these names is in
    their files now. They are declared in the test (`CARRIED_DEAD`), so that it holds today and
    fails on any name newly dead, and are not mended:
    - `test_orders_m4a.py::test_the_starter_file_loads_in_the_console_with_the_well_refused_and_the_rest_entered`;
    - `test_orders_m4a.py::test_the_starter_file_loads_in_the_console_with_the_well_held_and_the_rest_entered`;
    - `test_rollup.py::test_the_server_takes_speed_to_three_hundred_and_serves_the_store_by_ticks`;
    - `test_standing.py::test_the_well_is_held_in_the_book_and_never_fires`.

    Whatever those tests became now runs unmarked, in the fast tier, if it is still slow.
    `DAY_FIXTURES` has none dead. conftest.py's own note that a renamed test is not caught by
    the node ids now names the check.
- **2. The reason misworded**
  (`test_clearing_for_action_gives_no_time_to_her_boat_towing_astern`).
  - The line asserted, "The boat left griped on the booms, the ship making s…", is the owner's
    B-8 sternway line (`_CLEARING_TOW_WORDS["sternway"]`), not B-4's "too much way". Started
    at 4 kn with no sail set, she has lost her way by the time her boats' share comes, and makes
    0.64 kn sternway (measured).
  - Mended in its docstring, in §36.3 above and in my TuningNotes section. Each keeps the old
    words beside the new. No assertion moves.
- **The runs on b5d60d36**, one at a time, with Node:
  - `--slow -m every_hull`: **1,517 passed**, 2 groups whole, 0 split, 5 min 45 s. The three
    guards are back in it, each over the twenty-two files: 66 cases more than 1,451 on
    9135d066.
  - The new test and her own file with `--slow` (`tests/test_conftest_lists.py`,
    `tests/test_tartane.py`): **67 passed**, 33 s.
  - ruff is clean; every file touched is LF only; no Python line is over 100 characters.
  - The fast and slow tiers and pace of §36.4 on 9135d066 stand for the game's code, which
    b5d60d36 does not change: it changes test lists and the words of a docstring and the notes.
- **Her one hash is b5d60d36.** This section is pushed after it, in a commit that adds this
  report alone.

### 36.8 The reader's verdict on b5d60d36: PASS

As the coordinating session sent it:
- `EVERY_HULL_TESTS` is 83c6ac9c's list plus four names of her branch's own, and the three
  guards are defined at their lines.
- `tests/test_conftest_lists.py` would fail on 9135d066, naming the three, and passes on
  b5d60d36.
- `CARRIED_DEAD` is narrow, exact and two-way. Its four names match no function at 3465f79c,
  83c6ac9c or b5d60d36, so the exemption skips no test.
- `tests/test_tartane.py` moves its docstring only, naming B-8's sternway line.

**Her one hash is b5d60d36.** What remains is her pace on the owner's machine, which the
coordinating session runs when the machine is free. If it holds, she waits for the lead's gate as
she is.

**For the lead's list (carried by the coordinating session):** the trunk's four dead
`SLOW_TESTS` names (§36.7). The tests they once named seem to survive under new names, unmarked:
`test_orders_m4a.py:319` (`test_the_starter_file_loads_in_the_console_and_every_order_is_entered`)
and `test_rollup.py:239` (`test_the_server_takes_speed_to_a_thousand_and_serves_the_store_by_ticks`).

**Her pace on the owner's machine,** as the coordinating session sent it: on b5d60d36, `--slow -m
pace`, **16 of 16 passed**, in 144 s, the machine measured 1.1% busy over the 10 s before the run.
Last night that machine's floors failed on the base and on the engine's head alike; today it ran
well inside them.

**Her one hash b5d60d36 is complete:** every tier whole (§36.4, §36.7), every moved pin read (five
readers in all), and her pace clean on the owner's machine. She waits for the lead's gate,
expected on Thursday 2026-12-10, as she stands.
