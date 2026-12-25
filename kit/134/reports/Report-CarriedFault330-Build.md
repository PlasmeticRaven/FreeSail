# A danger reaches as far as its own size (carried faults 330 and 354): the build

By package 134's builder, on the trunk of 25 December 2026 (c1c9e62d). The owner's ruling: "Certainly, the rock should only represent it's own size if known, and tending towards a more conservative size if unsure." The design and the measures behind it are in `Report-CarriedFault330.md`; the audit of how a ship works foul water is `Report-CarriedFault330-FoulWater.md`. Both are on `claude/pkg-134-design`.

## In brief

- **A keel strikes a charted danger within the danger's own size,** with a margin where the size was only judged. It was a cable about the mark, whatever the size.
- **The owner's cutter goes by.** She gives the Blackstone White's half cable and is not lost, once the chart gives the rock its size.
- **Until the chart's pass gives sizes by source, 56 of the 272 dangers reach less than they did, and none reaches more.**
- **What is said of a rock is now true.** Nobody tells a ship that she will strike a rock she will clear.
- **A pole on a rock is seen no farther than the rock** (fault 354). No beacon on the chart stands on one today, so nothing moves by it.
- **What moves in the days and truths sailed:** @@MOVES

## 1. How far a danger reaches

One figure for each danger, worked out from the chart's file and not from the tide in hand.

| The file says | The keel strikes within |
|---|---|
| a size, by a source or by the pilotage that passes the rock (`extent_by: source`) | the size |
| a size judged by eye (`extent_by: judged`, or nothing), of a rock that shows at low water of springs | the size and a quarter more |
| the same, of a rock that never shows | the size and half a cable more |
| no size | a cable |

- **Never more than today.** A judged reach stops at a cable, unless the size itself is more.
- **"Shows"** is read from the file: the rock stands above low water of springs, dries, or is awash there. A file that does not say is taken not to show.
- **A file with any other word for `extent_by`, or with the word and no size, is refused** when the chart is read, and the message names the feature.
- **Banks and shoals** were never struck by this rule, and are not now. Their ground is the grid's.

**The two figures are written once,** on the danger itself: `strikes_within`, which only the keel and the words of striking read, and `berth`, the size and a cable at the least, which is what a careful man gives it. The planner, the captains' danger ahead, the pilot's warnings, the lookout's call and the anchor's berth all keep the `berth`, so no course and no warning moves.

**The keel is measured to its line,** from bow to stern. It was measured to three points, some 25 m apart in a 74, and a small rock could lie between two of them.

**The list of dangers near her** is made once a minute. It now holds those she could reach within the minute at sixteen knots. Before, a rock of 15 m could be sailed over at 8 knots between two looks.

## 2. The dangers and the ports' ways

| Dangers | Number |
|---|---|
| Reach less than they did | 56 (from 185 m down to between 38 and 173, the middle one 125) |
| The same: no size on file, or a size of a cable or near it and over | 216 |
| Reach more | 0 |

No file has `extent_by` yet, so every size is taken as judged. More will shrink as the chart's pass names its sources.

**The eight ports whose own way lay inside a danger's reach,** at low water, for a ship of 5.5 m:

| Port | The danger | Off the way | Reach, old | Reach, new | |
|---|---|---|---|---|---|
| Valletta | the reef off Ricasoli | 162 m | 185 | 132 | **now clear** |
| Port Mahon | the reef off St Philip's Point | 173 m | 185 | 185 | strikes. It never shows, so it takes half a cable more |
| Oporto | the Filgueira | 118 m | 185 | 125 | strikes, by 7 m |
| Falmouth | the Black Rock | 87 m | 185 | 125 | strikes, until the chart moves the way |
| Plymouth | the Knap | 128 m | 185 | 185 | strikes: it has no size |
| Le Havre | L'Éclat | 424 m | 500 | 500 | as it was |
| Djidjelli | the reef | 374 m | 500 | 500 | as it was |
| Santander | the sand bank | 411 m | 500 | 500 | as it was |

**One differs from my first report.** It had Port Mahon clear by 48 m, from before the ruling on rocks that never show. A size by source for that reef would clear it. These seven are held by name in a test, which fails when the chart mends one, so that the list is kept true.

## 3. What each man says of a rock

The Black Rock given a size of 50 m by source, a cutter at 4 knots leaving it to larboard:

| She passes | | Before | Now |
|---|---|---|---|
| **at half a cable** | the master | "the line crosses the Black Rock" | "the line passes the Black Rock within a quarter of a cable" |
| | what lies ahead | "the Black Rock on her track" | "the Black Rock within half a cable of her track to larboard" |
| | the lookout, far | "right ahead, seven cables: she is standing into danger" | "right ahead, eight cables: she will pass close by it" |
| | the lookout, near | "three cables! She will be on it in three minutes." | "four cables! She will pass close by it." |
| | *she* | *strikes* | *goes by* |
| **at a quarter of a cable, and at its edge** | the master, the lookout, what lies ahead | as above | the same words as before |
| | *she* | *strikes* | *strikes* |

- **The pilot's words do not change.** He says where the rock lies from her head, which hand to leave it on and where the deeper water is. That is true at any distance, and he never says that she will strike.
- **The master measures from the edge of the rock,** and the standing words for what lies ahead from its mark. So the first says a quarter of a cable and the second half a cable, of the same passing. Each is as it was.
- **The lookout calls at the same minute as before, and says a cable more.** The distance he gives is now to where she would strike, and it was to a cable from the mark.

**The invariant,** as you narrowed it: the game's own words never put a keel on the ground. A test sails by every berth that a danger's own directions give in so many words, four on the chart, and none strikes but the Blackstone. That one waits for its size and is held by name.

## 4. A ship saved on a rock's old circle

A save taken up at its checkpoint goes on from where she lay. A ship aground on ground that this build no longer lays there would float at the next second with nothing said. The loader now says one line when it takes her up.

## 5. The pole on the rock (fault 354)

**The ruling left me to say which is truer:** seen as far as a danger is, or by what a thin pole could be seen at. **As the danger is, three miles.** A pole a foot thick is a hair to the eye at that distance, and at a point beyond it. Its height would have it seen at twelve, which is true of a tower and not of a spar. The three miles are judgement.

- **It holds for a beacon within a danger's berth.** A beacon on an isle or on the shore is seen as before.
- **It is still seen at high water,** when the rock under it is covered. That is what it is for.
- **Today it changes nothing.** The chart has three beacons: St Martin's daymark, the Brehon and the Wooden Tower on la Coubre. The nearest danger to each lies 3,748, 1,276 and 12,192 m off. No pinned day sights one.

## 6. Found on the way

1. **Eight dangers are wider than the search for them.** The Minquiers (12 km), the Ecrehou, the Pont de Sains, the Violet Bank, the Roches Douvres, the Paternosters, the Trois Grunes and the Dirouilles have sizes of 2,500 to 12,000 m, and the search stops at 2,000 m from the mark. So the outer parts of them have never struck a ship, before or now. I left it: to strike a ship everywhere in twelve kilometres would be as false as this. They want their own rocks, which is the chart's work.
2. **Beside a rock with no size she is still lost a cable off.** 65 dangers have none.

## 7. The tests

`tests/test_rock_reach.py`, eleven of them, in 31 cases:

- the reach by what the file says, and the files refused;
- the owner's cutter past the Blackstone;
- a rock of 15 m at 8 knots, never sailed over between two looks;
- a rock between her bow and her middle;
- the words, at half a cable, at a quarter and at the rock's edge;
- the berths the directions give, and the ports' own ways;
- a ship taken up from a save;
- the pole on the rock.

Each part of the code was taken away in turn, and each time a test failed.

## 8. The checks

@@CHECKS

**Not run:** @@NOTRUN The observer's command for the 49 days, old beside new, with every hull that passes over a danger's own ground at any water:

    cd <tree>; python <kit>/134/scripts/e330.py OUT.json SCENARIO 24
