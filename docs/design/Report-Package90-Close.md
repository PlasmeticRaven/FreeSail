# Report: package 90, closed (the Spanish and Mediterranean ships)

*By the ships session, 2 January 2027. All that the package set out to build is on the trunk; the one
reading of the whole is what closes it. The plan is `docs/design/Plan-Package90.md`, the owner's answers are
Part F of `Decisions-Package90-2026-11.md`, and each ship's builder has a report beside this one.*

## 1. What it set out to do, and what there is

The owner's answers of 18 November 2026, and the card released the day after, asked for five ships of Spain and the Mediterranean, each a
true ship of her type, and for what the game had to learn so that they could be sailed.

| Ship | Her files | On the trunk |
|---|---|---|
| the *Diana*, a corvette | `corvette-20.yaml` | 27 November 2026 |
| the *Purísima Concepción*, of 112 guns | `three-decker.yaml` | 4 December |
| the tartanes *Saint-Pierre* and *San Pedro* | `tartane.yaml`, `coastguard-tartane.yaml` | 10 December |
| the polacres *San Antonio* and *Angel de la Guarda* | `polacre.yaml`, `polacre-of-war.yaml` | 18 December |
| the xebecs *Liebre* and *Nuestra Señora del Carmen* | `xebec.yaml`, `merchant-xebec.yaml` | 22 December |

**What any ship has by it:** the whole lateen, shifted round its mast or left on the bad hand; a pole
mast's sails taken in together; a tiller's words and a wheel's; the boat in tow; three gun decks at
quarters; the trim on the bad hand, and the cast of a hull with no square sail; the lying-to of a
polacre; `shorten sail` answered with the order that serves; a hull laid up where she floats; and the
drawing of all of it. Its last two steps came in January: A7, a ship's own sweeps (the sixteenth
merge), and A8, a ship of lateens in a gale (91861ba66, the twenty-seventh merge, 2 January 2027).

## 2. What is no part of it

Some work is the same session's and is not this package's, and the closing does not wait for it: the
join of the three captains' lines (613, 617, 618, and the sailing off Lisbon), 663, the guns' piece B,
and the frigate's view and her rooms (package 135). The ships session's last join (679, 680, 682) is
of faults of every ship, and rides by itself.

## 3. Its truths, and where they stand

The plan would have them moved into `tests/test_known_truths.py` at the close. **They are left where
they are**, by the lead's word (nudge 1124). Each in the table runs today in the file named, under its
number; moving them would change no behaviour, and would ask one more run of the whole suite to show it.
The table is read off the tests themselves, number by number, and not off the plan's ranges.

| Numbers | What | File |
|---|---|---|
| 7-660 to 7-665 | the *Diana* | `tests/test_diana.py` |
| 7-670 to 7-672 | the whole lateen | `tests/test_known_truths.py` |
| 7-680 | the Spanish list's nation | `tests/test_probes_90.py` |
| 7-681, 7-683 to 7-685, 7-687 to 7-689, 7-695 | the tartanes | `tests/test_tartane.py` |
| 7-720, 7-722 to 7-725 | the polacres | `tests/test_polacre.py` |
| X1, X2, X4, X8 by letter; 7-1020 to 7-1022 | the xebecs | `tests/test_xebec.py` |
| 7-1194 to 7-1198 | the xebecs in a gale and before the wind (X6, X3), come with A8 | `tests/test_xebec.py` |
| 7-735 to 7-739 | the *Concepción* | `tests/test_concepcion.py` |
| 7-741 to 7-745 | `shorten sail` with canvas standing | `tests/test_shorten_sail_refusal.py` |
| 7-1188 to 7-1191 | the sweeps (the xebec's X5) | `tests/test_known_truths.py` |
| 7-1192, 7-1193 | a far ship in a light air and in a calm, come with the sweeps | `tests/test_known_truths.py` |

**Three are not written, and are left** (section 5): 7-682 and 7-721, that the tartane and the polacre
lie a point nearer the wind than a square-rigger, and 7-686, the tartane in a gale. They waited on A8,
which is in.
**Numbers given and not used**, free again if the lead will have them: 7-666 to 7-669, 7-673 to 7-679,
7-690 to 7-694, 7-696 to 7-699, 7-726 to 7-734 (the xebec's went by letter), 7-740, 7-746 to 7-749.
**Of the xebec's nine, not written as truths:** X7, her labour, held in part; X9, that nothing else
moves, which was a check at her merge.

## 4. The papers

- **The player's guide:** chapter 28 had the *Diana*, the tartanes and the *Concepción*, and NOT the
  xebecs or the polacres. Both are written now, each figure from her file or from her own sailing that
  day. Chapter 9 has the gale and chapter 26 the sweeps and the boat in tow.
- **The specification:** `TechnicalSpec-M7.md` §27 names the package's ships and what came with them.
- **The tuning notes** and **the slow list** (`tests/conftest.py`): kept by each builder as it went, and
  not gathered again here.
- **The pictures' README:** the plan gives its rows to the owner's word; none is added.

## 5. What is left, each by its number

**Three truths to write:** 7-682, 7-686 and 7-721, as section 3 says.

**Of these ships:** 695 (begun close to the wind with no course given, the polacres, the tartane and the
*Diana* go astern for an hour or more; found by the closing's reader), 61 (three things of a lateen's probe), 71 (the tartane lies to one gale in three),
118 (her note misstates her wale), 218 (told a useless order when she goes astern), 233 (the scudding
xebec warned without end), 362 (a refused xebec's `wear ship`; built, stopped, not merged).

**Of the engine, met by way of them:** 22, 106, 108, 110, 113, 230, 382, 387; and 219, whose measure
goes to the owner first.

**Shoulds with no number, from the last two steps' readers and builders.** *In a gale:* with one
lateen left, shifting it leaves her under none for a quarter of an hour; once in the trials two were
in hand together; the trader on a course 70 degrees off goes astern before any of it begins; a squall
that finds the xebec at her sweeps waits for `in sweeps`; nothing offers the tartane her bouffette.
*At the sweeps:* a captain's ship that got out fewer than she has is not filled up after; the braces
wait over and over in a light air; a far ship at her sweeps goes straight to windward in three knots
of wind; a small ship with half her sweeps manned calls nobody from below for the rest.

**With the owner, for after:** the sweeps and the oars seen to move (V-g101); every ship drawn to the
frigate's standard, these eight among them (V-g99, `Plan-Package135-EveryShip.md`); furled sails; more
places to stand on deck; six new ships.

## 6. What the next package might do otherwise

The owner, on the last days of this one (V-g103): "I think all the work is 99% probably already done,
it's just the 16,000+ tests we've stacked up that probably aren't necessary for actually testing this
particular work that are holding it up. That, and readers who do tend to always find some kind of
issue that sends everything through another testing loop."

What the record of those days shows. The same tests were run three times over for one piece of work:
by its builder, by GitHub on the hash, and by the lead's stage. And a reader's finding began all three
again. The readings themselves were worth having: on the last day alone one found that a ship putting
herself to rights after an action could not fire if the enemy came back. It was the running again that
cost the time. **Agreed with the lead for this package's last pieces (nudge 1124), and proposed for the
ships that follow:**

1. A builder runs the tests of what changed, slow ones in, and names the hash on them.
2. The whole suite runs once, on the stage, for all that rides together.
3. After a must, the files the mend touches are run again, and not the suite.
4. A must is a ship or a save lost, a crash, an ordinary order that cannot be carried out, or a thing
   worse than the trunk on an ordinary road. All else is numbered and holds nothing.
