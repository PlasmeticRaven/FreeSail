# The reader's probes

Scripts I wrote to try a builder's work, as they stood. They are rough: each was written for one reading, against one stage, and may not run on a later one. They change nothing of the game. What they write is a save, a picture or a list in a scratch folder.

**To run one.** Copy this folder to `/tmp/probes` (some scripts name each other there), go to the root of a worktree of the stage, and:

    PYTHONPATH=/tmp/probes/p15:. python /tmp/probes/p15/far.py 9km 13km

Many take a scratch folder as their first argument. Read a script before you run it. The first lines say what it takes.

| Folder | The reading | Most likely to be of use again |
|---|---|---|
| `p1-6` | verdicts 1 to 6, the view | |
| `p7`, `p8` | verdicts 7 and 8: opening the page, the pace | `p8/fleet.py`, ships put round her |
| `p9` | verdicts 9 and 9b | |
| `p10` | verdict 10: St Malo, the audit's check (k) | `edge.py`, the best way by water; `pairs3.py`, a ship made from port to port |
| `p11` | verdicts 11 and 12 | |
| `p13` | verdicts 13 and 13b: a leaving for good in a save | `b.py`, saves of saves by both roads; `f.py`, a load run on; `t.py`, a leaving that fails at each place |
| `p14` | verdict 14: St Malo again | `seeds.py`, a region peopled under many seeds; `prom.py`, a merchantman met near; `ret.py`, is a far ship ever on the land |
| `p15` | verdicts 15 and 15b: the views from her deck | `lib.py`, a picture drawn from a request; `meas.py`, where a ship should be in it; `foc.py`, a picture with her and without her; `dn.py` and `cmp.py`, two stages compared |
| `p16` | verdict 16: Dartmouth | `base.py`, a world in a line; `watch.py`, one captain's sail with the pilot's words; `near.py`, a ship met near; `far.py`, far ships and the land |
| `p17` | verdict 17: who is in the picture | `edge.py`, what is said against what is drawn; `more.py many`, twelve ships and the time; `beh.py`, a ship behind a ship (each wants `p15` on its path) |
| `p18` | verdict 18: a load to an earlier moment, and a fault in a leaving | `hour.py`, a game of every kind of act loaded early and run on an hour, held to the same game left alone; `ck.py`, by checkpoint and across builds; `doors.py`, every door asked; `note.py` and `lasting.py`, a leaving whose writing fails |
| `p19` | verdict 19: who is in the picture, once more | `blind.py`, shuffled pictures near the line and their key; `sets.py` and `sets2.py`, one drawing for several ships held to one each; `sweep.py`, a shorter wait for a slower machine; `land3.py`, a ship behind the land |
| `p20` | verdict 20: which ship the player is in | `scn2.py` and `load2.py`, a game with the player gone into other ships, loaded three ways and held to the play second by second; `gov.py`, `nat.py` and `next.py`, a replay that has the player elsewhere, and the save after it; `old.py`, a save of the trunk's; `desk.py`, every door's leavings with a failing note |
| `p21` | verdict 21: the officer told that the hands are too few | `already.py`, what the answer says against what the manning left; `drift.py`, `burst.py` and `lend.py`, the answer against the log, at quarters and with a wreck in hand; `mark.py`, the station let go; `roads.py`, three roads and two builds; `days.py`, a shipped day's every log |
| `p22` | verdict 22: the mark of the officer who gave the order | `scenes.py`, the station let go, taken back, paused, each by three roads; `consort.py` and `visit.py`, another ship; `cross.py`, a save of one build on the other |
| `p23` | verdict 23: where the save has the player, and where the body is | `watchgo.py` and `watchlost.py`, going aboard a ship already followed; `count.py`, saves three deep with officers at work; `gov.py`, `nat.py`, `next.py`, the scenes of verdict 20 again; `cross.py`, a save of one build on another |
| `p24` | verdict 24: the body's move written down | `obs1.py` and `obs.py`, an observed game that follows a ship, loaded by both roads; `launch.py`, the player down into the launch; `some.py`, scenarios of your choosing, another ship followed; `neverboat.py`, orders from a launch the replay never had; `watchgo.py`, `watchlost.py`, `gov.py`, `count.py`, the scenes of verdict 23 again |
| `p25` | verdict 25: a far ship out of her set | `roads.py`, two sets and every road out of one, hour by hour, saved and loaded three ways; `awake.py`, the same at full detail, to hold two trees together; `port.py`, let go off a port; `day.py`, a shipped day with each leaving marked; `board.py` and `tack.py`, on which board she stands; `hove.py`, let go while hove to |
| `p26` | verdict 26: the hands that come wake nobody | `standing.py`, an officer standing by, of each kind; `flight.py`, a slow model's call on its way; `older.py`, a save of another build by each road (made by `p22/cross.py`); `p22/scenes.py` again |
| `p27` | verdict 27: its two shoulds | `both.py`, two rules asked of the same lines over random orders; `flight2.py`, an order of several parts |
| `p28` | verdict 28: who is in the picture, read from the drawing itself | `pages.py`, the same requests drawn by two trees' pages; `many.py`, many pictures of every kind and what is said of each; `lose.py`, the page's WebGL lost at each moment |
| `p29` | verdict 29: the view's join of the seven | `shade.py`, her spars' shadows while her boat tows; `exact.py`, three pages held to one that works out each pixel's depth; `looks.py`, the ships the seven change, one tree at a time; `aboard.py`, a game asked for its snapshots and never asked; `twelve.py`, the twelve ships timed; `phase.py`, a hold moved through one drawing's length (each wants `p28` on its path) |
| `p30` | verdict 30: who is in the picture by what an eye finds | `blind.py`, fresh pictures of every kind the page tells apart, with a key; `pairs.py`, two ships who touch, some with one taken out, twelve to a sheet; `words.py`, every line of the words, of one ship and of several; `cluster.py`, twelve ships and shorter and shorter waits; `p28/lose.py` and `p29/phase.py` again |
| `p31` | verdict 33: what the harbour's forms give a game, and its save | `choices.py`, every start by the form and the settings, and each road of a load; `busy.py`, the convoy of six the same; `silent.py`, a save opened under other settings and what the loader says; `maker.py` and `start.py`, the forms in a browser; `clock.py`, the fastest clock with four such ships |
| `p35` | verdict 35: the option joined with the trunk | `roads.py`, nine games with a stand-in captain far off, by every road of a load; `make.py` and `opened.py`, saves of older builds opened by two trees; `main.py`, the harbour's own command under a settings file; `p31/silent.py` again |
| `p37` | verdict 37: the view from where a person stands | `told.py`, the words of every sail and mark from the four places; `shots.py`, the pictures, and those 17d7f044 also draws; `nogl.py`, a browser with no WebGL2; `who.py`, an officer who goes to another ship, and the captain aloft and below |
| `p39` | verdict 38: a convoy whose leader is gone in | `play.py`, the player as commodore takes the convoy in to Falmouth; `day.py` and `last.py`, the shipped days with a convoy, a save made and opened; `rev.py`, a leader who is not gone in; `replayed.py`, a set let go, saved, and loaded by every road |
| `p40` | verdict 39: what the load says of a prize's old captain | `make.py`, games played and saved by an older build; `openit.py` and `who.py`, what is said and who has her as each is opened; `same2.py`, a prize with her old captain confined aboard, saved and opened, beside the game never saved |
| `p41` | verdict 40: the lookouts' heights | `two.py`, every ship file by each road that gives the height; `sight.py`, a sail raised from four ships; `old.py`, an older save opened as a player opens it |
| `p42` | verdict 39, added: the taken ship's marks | `ways.py`, her old captain's model silent, paused, let go, seated again; `back.py` and `after.py`, the ship retaken; `p40/later.py`, saved an hour and two after |
| `p43` | verdict 41: the new view as the default | `opens.py`, what the page opens in by each settings file, with WebGL and with none; `clock.py`, the game's clock beside a real page on few cores; `model.py`, how long a model's picture holds the game; `near.py`, who is close aboard at a scenario's start |
| `p44` | verdicts 42 and 43 | `boat.py`: down into the launch on the page, both views, the page opened again there, the lug set; `back.py`: down and back aboard, from off her and from the deck; `home.py`, a captain seated again at home by this build, saved and loaded |
| `p46` | verdict 45: the drawn roll beside the engine's | `roll.py`, five ships in eleven seas, both trees; `scan.py`, wind seas from 0.6 to 3 m and the words for each; `page.py`, the page at anchor, in no sea and in a swell |
| `p47` | the note on the roll's period | `period.py`, the drawn period and size of swings, four ships, four seas, both trees; `lull.py`, groups and lulls; `live.py`, the page at 1x, 10x and 60x by the wall's clock |
| `p48` | verdict 46: the browser probe | `late.py` with `late.yaml` and `one.yaml`, a plan of one line played by either probe |
| `p49` | verdict 47: the roll at her own pace, and fault 333 | `bar.py`, pace and size, four ships, thirteen seas; `views.py`, each view at 1x in the calm; `heave.py`, her rise and fall; `rolls.py`, the guns' named roll; `hers.py`, another ship's smoke, flash and lanterns; `same.py`, two pages, a save, and 1x to 60x; `model.py`, the model's picture beside the page |
| `p52` | verdict 48: a consort's boat lost | `who.py`, who was in her and where each is after, with and without a named person |
| `p53` | verdict 49: an `unseat` replayed by the acts | `play.py`, twenty-two small games, a station stood down by each road; `check.py`, each replayed by both roads and opened; `open.py`, opened with no checkpoint; `key.py`, an input of a kind not known |
| `p54` | verdict 50: the answers by night | `night.py`, the exchange at each distance with a third ship by; `served.py`, what the page's snapshot holds; `day.py`, a day's answer saved and replayed by either build; `more.py`, our own answer, guns alone, the picture's share, a save in the middle; `door.py`, the officer's |
| `p55` | verdict 51: the same, and the director's own tool | `play3.py`, twelve games more, the order given by the tool; `twice.py`, a game rebuilt by its acts, saved again and replayed; `p53/check.py` reads both |
| `p56` | verdict 52: a wear queued for a course | `worse.py`, the must; `kin.py`, twelve ways of ordering behind the anchor; `sweep.py`, pairs of courses; `rest.py`, what is left half done, near the wind, a standing order, saves |
| `p57` | verdict 53: a hull for every boat | `theboat.py`, which boat "the boat" is in 21 ships, each by name, the tow; `table.py`, `rule.py`, the files and the rule; `saves.py`, `astern.py`, the trunk's saves opened; `page.py`, each kind at the page; `words.py`, her names, and one already astern |

**Left out:** what planted a fault in a tree, what set a made-up key or a person's settings, and what stopped or loaded the machine's processes.
