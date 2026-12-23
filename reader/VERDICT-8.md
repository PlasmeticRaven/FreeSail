PASS WITH FINDINGS: 7b9e1395, more ships drawn in the new view. No must, three shoulds, four mays.

Read at 7b9e1395 beside its parent e09eddae; Linux, Python 3.13, 4 cores. "In sight" below means ships really in the lookout's sight, some or all of them awake at full detail. No model was seated. OBSERVED unless I say INFERRED.

## The findings

1. **SHOULD: give the model's picture a bound of its own.** The picture does not follow the player's setting. It follows the scenario's cap, plus two. With a cap of 12 and twelve ships in sight it takes 1.85 s here, past the owner's 1.5 s, where the parent took 0.90. The player cannot bring it down: `freesail/ui/painter.py` (189 and 200) passes no number. The simplest cure is to keep the picture at four, as it was; more than four is the owner's to choose, on the times below.
2. **SHOULD: a test that the page draws more than four.** I put the page's own four back in `client/scene.js`, and all 7 tests of `test_ship_gl_ships.py` passed. That four is what the owner took out.
3. **SHOULD: a test that the setting reaches what is served.** With the driver told to pass over the setting altogether, everything I ran still passed. See part 5.
4. **MAY:** say in the harbour's words that the number is for the player's view, and not for a picture given to a model.
5. **MAY:** the empty box says "all at full detail". It is a count and no choice of ships: the nearest that many are drawn, awake or asleep. "As many as at full detail" would be true.
6. **MAY:** at night with twelve ships near, the shader's 16 lamps and 48 glows may run out, and the farther ships' lights go undrawn. INFERRED from `client/shipgl.js`; it was 16 with four ships too.
7. **MAY:** measure the picture with ships in sight in the budget's test. It has none today.

## 1. The view does not move the game: PASS

I ran the same seed with the page served every third tick, and with nothing served. I compared every ship's place at every tick, whether she was awake, our own heading and heel, and the digest of each log.

| Ships in sight | Awake | The setting | Against nothing served |
|---|---|---|---|
| 4 | 3 | empty, 9 | the same |
| 6 | 4 | empty, 0, 3 | the same |
| 12 | 12 | empty, 3 | the same |

- 75 ticks each. With the ships asleep, 100 to 120 ticks, and every one of empty, 0, 3 and more than there are: the same.
- `most_at_full_detail` only reads. Its sum, the cap and two more, is what `switch` allows, and none under a cap of nought. `stationed: always` lifts the distance and not the cap, so the sum holds there too (by reading).

## 2. What is served, and to whom: PASS, but for finding 1

- Fourteen ships from 0.6 to 11.8 miles: all served, nearest first, each key her own.
- No field beyond the exact tables the tests hold (`SERVED`, `DRAWN`), in any of the fourteen or their drawings. No id in what is served. No name, since the lookout had made out none.
- A ship out of the lookout's sight is not served: the list is still cut from the lookout's own, and each ship goes through the same code as the first four did.
- **The model's picture:** that it does not follow the player's setting is right, I think. What a model sees should not hang on a knob for the speed of the player's screen. That it has no bound of its own is not.

## 3. The setting: PASS

- A file from before the setting reads as it stood. The gate's build (a945f8c2) also reads a new file with the setting in it, and passes it over, so going back is safe.
- Refused in words: a number under nought, a part number, words, true, a list, infinity.
- **Under four:** the words say "Empty: as many as the game may sail man by man at once, and never fewer than four". The floor is said of the empty box only, and the code does that: 0, 2 and 3 are taken as said.
- In the browser the harbour keeps a 7, gives it to the driver at once, and shows it again.

## 4. The cost, on a software renderer

**These are the figures of SwiftShader on four cores, and not of the owner's card.** They compare old with new; they do not tell the owner's times.

The model's picture, the median of the first three, in the page:

| In sight, and the cap | Old, 4 drawn | New |
|---|---|---|
| none | | 0.66 s |
| 6, cap 4 | 0.88 s | 1.17 s, 6 drawn |
| 9, cap 7 | | 1.38 s, 9 drawn |
| 12, cap 12 | 0.90 s | **1.85 s**, 12 drawn |

- **Does the budget's test pass with six in sight? Yes,** at the usual cap and at 4. With twelve in sight it passes at the usual cap, where five are drawn. At a cap of 12 it **fails**: 1.85, 2.03 and 1.93 s.
- **The painter's browser may be a software renderer on the owner's machine too.** It is started headless with nothing said of the graphics (`painter.py`, 393 to 405), so I cannot tell whether it uses the card there. If it does not, these times are nearer the owner's than they look.
- A quiet machine of the cloud may be slower than this one, so six is not far inside.

The live page:

| In sight, and the cap | | A frame | A frame after a new snapshot |
|---|---|---|---|
| 6, cap 4 | old, 4 drawn | 67 ms | not measured rightly |
| 6, cap 4 | new, 6 drawn | 72 ms | not measured rightly |
| 12, cap 12 | old, 4 drawn | 65 ms | 116 ms |
| 12, cap 12 | new, 12 drawn | 91 ms | 231 ms |

- **Carried fault 256 with twelve: no worse here.** At sixty times both stayed within about a game minute of the game over 18 s, and neither grew.
- With the page's own processor slowed five times, the old was up to 59 ticks behind and the new up to 79. 18 s is too short to say whether that grows.
- But each new snapshot costs the page twice what it did, so a slow machine will reach fault 256's edge sooner with twelve. INFERRED. The setting is the player's way out of it.
- What the game pays agrees with the ships session's figures: 7 to 9 ms and 243 to 329 KB a snapshot, against 5 ms and 190 KB. (Two of the old tree's readings came out at 43 and 53 ms. I did not look into why.)

## 5. The tests

- **What the two fours protected:** the page's cost, and the picture's. On the page the setting now does it, by the player's choice. For the picture nothing does (finding 1).
- **Nothing is weakened.** The old test of "the nearest four" now asks for the number by the cap, the floor, the setting, the order, and the drawing under the same limit.

| Planted | Result |
|---|---|
| the floor of four gone | caught |
| the snapshot passes over the number it is given | caught |
| the drawing's door back at four | caught |
| the two hulls over the cap left out | caught |
| **the page's own four put back** | **passed** |
| **the driver passes over the setting** | **passed** |
| **the drawing's route passes over the setting** | **passed**: a ship past the world's own number would be served and never drawn |
| **no redraw as the setting is kept** | **passed** |

- The first four against `test_ships_in_sight` and `test_settings`; the fifth against `test_ship_gl_ships`; the last three against that, `test_server`, and the harbour's tests of the view's parts and of a new game.
- One browser test would close all four: six ships in sight, the setting at 6 and then 2, and the page asked how many it drew.
- **Run clean:** `test_ships_in_sight` and `test_settings` (93), `test_ship_gl_ships` (7), the harbour's test of the view's parts in the browser (1). All passed.

## Not checked

The whole suite, Windows, a real graphics card, the stage's merge (3d704e64), the scenario the owner played, and a real model's seat.

---

# The commit on top, b9b7f6f1: PASS WITH FINDINGS. No must, one should, no may.

Read at b9b7f6f1, one commit on 7b9e1395. The must and the two shoulds held over from above are met. OBSERVED unless I say otherwise.

**SHOULD: one of the new words is not true of the picture most games give.** The harbour now says "A picture given to a model has the nearest four, whatever is set here." That is so of the new picture (`--picture webgl`). The default is the plain one, and it draws no other ship at all: I had it painted with six ships in sight, and she stands alone in it. "A picture given to a model never has more than the nearest four" is true of both. Only the words need changing.

## 1. My four faults that passed: all four are caught now

| Planted | Result |
|---|---|
| the page's own four put back | caught |
| the driver passes over the setting | caught |
| the drawing's route passes over the setting | caught |
| no redraw as the setting is kept | caught |
| the picture's snapshot without its bound | caught |
| the picture's bound at six | caught |

The first four by the new browser test, the last two by the new picture's test. The new browser test waits up to a minute for each count, so it fails after a minute and not at once; that is fair.

## 2. The picture's time: back under the budget

Twelve ships in sight, all awake, a cap of 12. A software renderer's figures, not the owner's card's:

| | Drawn | The first three, median | All six |
|---|---|---|---|
| the parent, e09eddae | 4 | 0.95 s | 0.91 to 1.03 |
| 7b9e1395 | 12 | **2.07 s** | 1.96 to 2.20 |
| b9b7f6f1 | 4 | 0.92 s | 0.89 to 0.96 |

The budget's own test, with those twelve ships put into it, passes; at 7b9e1395 it failed.

## 3. The page the owner looks at still draws them all

Six in sight at a cap of 4: six drawn. Twelve at a cap of 12: twelve drawn. A frame took 77 and 93 to 97 ms, about as before.

## 4. The other changed words

The empty box, "as many as at full detail": true, as a count. There are never fewer than four, as the longer words beside it say.

## 5. The bound is on what the painter is handed

- With twelve in sight and the player's number at twelve, the page is served twelve. The painter is handed four ships and four drawings, for the ship's view and the chart's.
- **The fifth ship on is still in what the painter is handed, in one other way:** the lookout's own report of the strangers, which goes with every snapshot: her key, her bearing, the distance as he judges it, and what he has made out. That is older than both commits, and the chart draws from it. It is not her true place nor her drawing, and a model at a station has the same report from its own readings. A model gets the painted picture and not this data. I count it no fault.

## What I ran, and did not

- **Run clean:** `test_picture_gl` (14), and the harbour's two browser tests of the view's setting (2). All passed.
- **Not checked:** the whole suite, Windows, a real card, the stage's merge (7966d8b5), and a real model's seat.

---

# afb2d6a5, the harbour's words: PASS

One line, my should's own words. True of both pictures while the bound was four. The next commit replaces it.

# cd5c355e, the picture by the cap, twelve at most: FAIL, one must

The count does what the commit says, and the test holds it. The must is about the time limit, by the rule the lead gave: a model gets no picture where it got one before. OBSERVED unless I say otherwise.

## The must: a picture that takes over five seconds ends every later picture of the game

**The limit.** The tool waits `PAINT_WAIT_S`, five seconds, for a picture (`freesail/agents/pictures.py`, 100). Past it the painter calls its browser dead, and **every picture after is refused at once until the game's server is started again** (`Chromium.draw`, `freesail/ui/painter.py`, 351 to 376). The page has a gentler bound of its own at four seconds, meant to lose one picture and no more. It cannot act here: the new view is drawn in one piece, and the page's timer does not run until the piece is done.

**It is reached.** Fourteen ships in sight, a cap of 12, no graphics card, the player's own page open and drawing, the game at ten times. Six pictures asked for in turn:

| The machine | Four pictured | Twelve pictured |
|---|---|---|
| this one, 4 cores | all came, 1.3 to 1.9 s | all came, 2.9 to 4.0 s |
| held to 2 cores | all came, 1.8 to 2.8 s | all came, 2.9 to 4.4 s |
| held to 1 core | **all six came**, 3.6 to 5.8 s | **none of six, in both of two runs** |

The times are the whole call's, so a first one holds the browser's start as well. The words the model had: "The painter's browser stopped answering: a picture asked of it was not drawn in 5 seconds, and none is drawn now until the game's server is started again".

- To see that it is the time and nothing else, I cut the wait to 1.2 s on the quiet machine. The first picture was lost the same way, and the next two were refused in 0.2 s, with the browser sound.
- **How likely:** one core is a hard case, and four ships came near the limit there too. But with twelve, a picture that would have taken half the limit now takes most of it, and one slow picture is enough to end them all. The owner's own machine, at 1.3 s, is far from it.
- **The cure is not the count, which is the owner's.** Either of these would do: a longer wait for the new view's picture (thirty seconds, as the browser's start has), or a late picture that costs itself alone and not those after. A test with a slow page would hold it.
- No other limit is near: the doors' calls wait 150 s or more.
- The World's lock is held while a picture is drawn, so the game stands still for that time: 2 to 3 s here with twelve, 1 to 1.5 with four. That is older than this commit, and longer by it.

## 1. The count: right

Fourteen in sight. The player's number at two, at fourteen and empty changed nothing in the picture. The nearest were always the ones kept, with a drawing for each.

| The cap | 0 | none set | 3 | 8 | 10 | 12 | 40 |
|---|---|---|---|---|---|---|---|
| in the picture | 4 | 5 | 5 | 10 | 12 | 12 | 12 |

With three in sight, three at every cap.

## 2. For the owner: what the words ask, and what was built

The owner asked for "the amount of full-detail ships currently allowed, or 12, whichever is lower". Read strictly, that is the cap. What was built differs under a cap of twelve:

| The cap | The words read strictly | Built |
|---|---|---|
| 0 | none | 4 |
| 3, the usual | **3** | **5** |
| 8 | 8 | 10 |
| 12 and over | 12 | 12 |

- **The two over the cap:** the game does allow them, but only to ships a model holds. With no such ship about, three is the most there can be at full detail, and five is two more than that.
- **The floor of four** is the page's old number, kept.
- Either is a fair reading. It is the owner's to choose, and at the usual cap the picture has more ships than the words say and not fewer.

## 3. The harbour's sentence: SHOULD

"A picture given to a model goes by the empty box's number, whatever is set here, and never has more than twelve." True of the new view's picture. Of the plain one, the default, "goes by the empty box's number" is not true: it draws no other ship. "Never has more ships than the empty box would give, nor more than twelve, whatever is set here" is true of both.

## 4. The cost, on a software renderer and not the owner's card

The median of the first three, in the page, fourteen in sight:

| In the picture | 4 | 5 | 8 | 12 |
|---|---|---|---|---|
| seconds | 0.95 | 1.43 | 1.74 | 2.05 |

My machine was less steady than before: a first run gave 1.81 for five and 2.04 for eight. So here five is about at the owner's 1.5 s, and eight and twelve are past it. That is the owner's known cost.

## 5. The new test

| Planted | Result |
|---|---|
| the twelve taken away | caught |
| the cap passed over | caught |
| the floor of four gone | caught |
| the two over the cap gone | caught |
| the drawings kept at four | caught |
| the drawings taken from the farthest | caught |
| the whole order turned about, for page and picture both | passed here |

The last is no gap: `test_ships_in_sight` asks for the nearest first, and this test for the page's own order.

## 6. The picture's time with ships in sight: nothing holds it

**SHOULD.** The budget's test has no ship in sight, so it holds the ship and the coast alone. The owner has accepted that twelve take longer on the card, so the 1.5 s is not the measure for them. What would hold it: the same pace test again with twelve in sight, against a limit the owner or the lead names, measured on the same machine of the cloud.

## What I ran, and did not

- **Run clean:** `test_picture_gl` (14), all passed.
- **Not checked:** the whole suite, Windows, a real card, the branch with the trunk taken in, and a real model's seat. The one-core figures are this machine held to one core, and not a real small machine.

---

# 62770663, a late picture costs that picture alone: PASS WITH FINDINGS. No must as I wrote it, three shoulds, two mays.

Read alone against fcd250ba. OBSERVED unless I say otherwise.

**My must is met: one late picture no longer ends them all.** But the harder half of the lead's rule is not: held to one core, with twelve pictured, a model still gets no picture at all, where with four it got every one. **I told the lead that either cure would do, and that was wrong.** This one ends the lasting refusal; it does not bring the pictures back on such a machine. The longer wait does. I hold that as a should, because it took one core, no card, the player's page drawing and twelve ships to show it, and two cores were enough for every picture to come. If the lead's rule is to be kept to the letter, it is a must, and that is the lead's to say.

## The trial, as before

No graphics card, the player's page open, fourteen in sight, a cap of 12, ten times, a second between asks:

| Held to | Pictured | Came | Late | Refused at once |
|---|---|---|---|---|
| 1 core | 4 | **9 of 9**, 3.3 to 5.7 s | 0 | 0 |
| 1 core | 12 | **0 of 9** | 8 | 1 |
| 1 core, the wait at 30 s | 12 | **8 of 8**, 5.6 to 9.0 s | 0 | 0 |
| 2 cores | 4 | 9 of 9, 1.5 to 2.8 s | 0 | 0 |
| 2 cores | 12 | 6 of 6, 2.9 to 3.8 s | 0 | 0 |

- **Do pictures come again?** Yes, once the machine is quicker. Three were late on one core; I let the other cores go, and the next six all came, in 2.2 to 2.7 s.
- On one core each drawing takes 5.0 to 6.1 s in the page: just past the five seconds, every time.

## The findings

1. **SHOULD: a longer wait for the new view's picture.** Ten seconds would have brought all eight above (INFERRED from their times). Each late ask now holds the World's lock for its whole five seconds and gives nothing for it; the longer wait would cost about a second more and give the picture.
2. **SHOULD: say it, or end it, when the page never answers.** See 2 below.
3. **SHOULD: the new pace test is run nowhere in the cloud, and has almost none of the twelve in the frame.** See 5 below.
4. **MAY:** ask whether the painter is still held before reading the snapshot, the drawings and the coast. A picture refused "at once" took 0.4 s with the lock held, on one core.
5. **MAY:** with `slow` ticked, the fast tier leaves out only the budget by name, so the new pace test would run there beside the workers, and gate. By reading.

## By name

1. **What the model is told: true, and in plain words.** Late: "The picture was not drawn in 5 seconds; ask for it again in a little while". Refused: "The painter has not done with a picture that was asked before and came late; ask again in a little while". Both say to ask again. On the one-core machine that advice does not serve, for the reason above.
2. **Can it be held for ever? Yes, and nothing ends it but the server's restart.** With a page that never returns, every ask for the 41 s I watched was refused, in the same words. They tell the model to ask again, for ever, and nobody is told that a restart is needed: the old words said so, the new ones do not, and the server's window says nothing. Past some time, a minute say, either start the browser anew or say the old words, on the window too.
3. **Does "refused at once" lose pictures that came before?** Not that I could find. One of nine on one core was refused so, and before this commit it would have been refused too. The pictures are lost to the five seconds and not to this.
4. **What waits with the World's lock held:** the late picture's own five seconds, as before, and now again at each new ask on a slow machine, where before the later ones were refused at once. Nothing queues behind the held page.
5. **The pace test:**
    - It is left out of the budget's step, as said: `-m pace` on `test_picture_gl.py` takes one test only.
    - **It is run by no job of the cloud** (by reading). The shards leave pace tests out. The pace job installs `[dev,server]`, without Playwright, which is in `agents`, so there the whole file is skipped.
    - **It measures twelve handed over and not twelve in the frame.** I took each ship out in turn and compared the pictures: at 90 and 135 degrees none of the twelve changes the picture, and at 270 one does. All twelve are drawn, but outside the frame or too small to see.
    - Its twelve are all merchant brigs, a light case. With eight of such brigs plainly or faintly in the frame a picture took 1.05 s in the page; my mixed twelve, with frigates and seventy-fours, took 2.05 s.
    - It passed three times of three here.

## The tests

- The page never let go: caught. The next queued behind the held page: caught.
- The harbour's sentence is now true of both pictures.
- **Run clean:** `test_painter` (10), and the pace test.
- **Not checked:** the whole suite, Windows, a real card, a real small machine (mine was held to one core), the merge fcd250ba, and a real model's seat.

---

# 5b99833d and 2548043a, the ten seconds and the stopped painter: PASS WITH FINDINGS. No must, no should, three mays.

Read together against 62770663. Both of the lead's musts are met. OBSERVED unless I say otherwise.

## (a) The pictures come, and what the player pays

As before: no card, the player's page drawing, fourteen in sight (my own mixed twelve and two more), a cap of 12, ten times.

| Held to | Pictured | Came | A picture took | The page showed nothing new for | A button was answered in |
|---|---|---|---|---|---|
| 1 core | 12 | **9 of 9** (0 of 9 before) | 5.7 to 6.5 s, the first 9.3 | about 7 to 8 s | 5.1 to 5.9 s, the first 8.7 |
| 1 core | 4 | 9 of 9 | 3.4 to 4.5 s, the first 6.7 | about 3 to 8 s | 3.0 to 4.0 s, the first 6.2 |
| 2 cores | 12 | 2 of the 2 I read | 2.9 and 4.3 s | 3 to 4.6 s | 2.4 and 3.8 s |
| 4 cores | 12 | 9 of 9 | 2.1 to 2.3 s, the first 3.3 | 2.2 to 3.8 s | 1.6 to 1.8 s, the first 2.7 |
| 4 cores | 4 | 4 of 4 | 1.2 to 1.3 s, the first 1.8 | 1.3 to 2.2 s | 0.6 to 0.8 s, the first 1.2 |

- With no picture asked for, new snapshots came about 2 s apart at that speed, so the first 2 s of each stillness is the page's usual.
- **The page does not freeze.** Her frames went on: the longest was under a second on one core, and 0.4 s on four. What stands still is the game: no new snapshot, and a button waits until the picture is done.
- **Ten seconds is enough there.** The first, slowest drawing took 6.6 s in the page and the rest 5.1 to 5.7.
- **Is it worse for the player than no picture?** No, as I judge it. Five seconds were being spent on each late picture already, for nothing. The longer wait costs about a second more and gives the picture. The six seconds are the price of twelve ships on one core; on four it is two.
- The tool in two halves would take that cost off the player altogether. It is worth booking; nothing here needs it first.

## (b) The minute: PASS

A page held 78 s by one picture, in real time:

| When asked | What was said |
|---|---|
| the picture itself, at 10 s | "The picture was not drawn in 10 seconds (ask again in a little while)" |
| 15, 40 and 58 s | "The painter is still held by a picture asked before, which came late (ask again in a little while)" |
| 61, 65 and 72 s | "The painter's browser has stopped answering, and no picture is drawn until the game's server is started again" |
| 80 and 81 s | the picture |

The server's window had the last words once. All of it is true, but that "until the game's server is started again" is not when the page answers after all: a rare case, and a glad one.

## (c) The pace test: PASS

- **The frame:** I took each ship out in turn. Ten of the twelve change the picture, by 7 to 16,245 points; two change nothing that can be told, hidden behind nearer ones (INFERRED). That is a real twelve, where before it was one at best.
- **Its time here:** 2.5, 2.6 and 2.8 s, against its limit of five; 2.3 s in the page. It passed.
- **Under workers it is skipped, and says why:** "a pace test, measured with no workers beside it".

## (d) What the longer wait breaks: nothing found

- **The clock's guard is not tripped, and the clock does not stop.** I held the World's lock for 9.8 s as a door's call does, and for 9.6 s inside the clock's own tick. Both times the clock ran on after, at the same speed, with one clock thread and no fault. The guard answers to what raises and not to time (by reading). The ticks of those seconds are not made up: the game waits and does not hurry after.
- **Carried fault 249's second clock thread** needs the clock stopped and started within a long tick. Only the server's closing stops it (by reading), and it starts nothing after.
- **The doors' own limits:** a door waits 150 s for the game. No picture comes near.
- **MAY: the bridge's margin is used up.** A held call comes back at 50 s, since some clients cut a call at 60. If another station's picture holds the World at that moment, the call comes back up to ten seconds later, at the cut. The bridge is built to lose nothing by a cut, but the model must call again. INFERRED, from `_wait` in `mcp_server.py`; it takes a very slow picture at the wrong moment.

## Two small mays

- The pace test's words give "2.60 s against 2.05 alone, by the view's reader" for the time under workers. The 2.05 is mine. The 2.60 is not in any verdict of mine.
- The notes call the minute "ten times the longest a picture was seen to take on one core". The longest was 6.1 s then and 6.6 s now: "about ten times" is true.

## What I planted, ran and did not

| Planted | Result |
|---|---|
| the new view waits five as before | caught |
| the painter asked after the reading | caught |
| "stopped" never said | caught |
| "stopped" said on the window each time | caught |
| once stopped, stopped for good | caught |

- **Run clean:** `test_painter` (11), and the pace test.
- **Not checked:** the whole suite, Windows, a real card, a real small machine (mine was held to one core), a real model's seat, and the bridge's cut call by trying it.
- **The builder's corrected figure** (1.95 to 1.98 s in the page for a heavy twelve on the owner's machine) is near mine with no card, 1.9 to 2.3 s. So the card seems to save the painter little there. INFERRED; it may be that the painter's browser does not use it.
