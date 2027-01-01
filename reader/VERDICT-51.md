# VERDICT-51: 119e6d63 (`claude/pkg-148-outside-door`): the successor of 9c6ef321 (carried fault 564), and the director's own tool (576)

**PASS on 119e6d63bb0767aa8e474bb49827e6559b9f30a1. No must.** Read 1 January 2027, Python 3.11.18, Linux, beside the trunk at be0302cb0. Thirty-four small games, played and saved on the trunk, each replayed on both trees by both roads and opened by its checkpoint. No model and no program was started.

## 1. My must is righted (TRIED)
A seat nobody has filled, unseated, and the station taken by hand in the same second: by the seat's own model, by another model, and by nobody. Each agrees with the play by the acts.

## 2. Nothing my first read found right is now wrong (TRIED)
The twenty-two games of VERDICT-49 again: by the acts every one that agreed on the trunk agrees here, and the six that parted there agree here too. By the transcript each does as it does on the trunk. Opened by the checkpoint all agree.

## 3. The director's own tool (TRIED, twelve games more)

| By the acts | Trunk | 119e6d63 |
|---|---|---|
| unseats the officer | parts | agrees |
| and the station is taken again by hand in the same second | parts | agrees |
| and seats another model, or the same one, in the same turn | parts | agrees |
| after trying the order dry | parts | agrees |
| a seat nobody has filled, then taken by hand by either model | agrees | agrees |
| refused, the owner's officer keeping the station | agrees | agrees |
| two seats on another ship; one there and a station of the same name with us | agrees | agrees |
| **unseats the officer twice in one turn** | parts | **parts** |
| the owner unseats twice in a second and holds the seat again | parts | agrees |

The one left is an edge: the second, refused order is answered in the replay with a sentence more ("the station held there was seated by the owner ..."), because a station's release is an act given at the end of that second. It is the trunk's, and no worse here.

A game rebuilt by its acts keeps them in their own order, so that saved again and replayed again it still agrees (seven tried).

## 4. The test that asserts one road only is honest (TRIED ON THE TRUNK)
The seat's own model taken by hand in the same second, replayed by the TRANSCRIPT, parts on the trunk exactly as here: the order stands the new officer down. It is not this mend's, and the test's own comment says so.

## 5. Plants (TRIED), seven, against the six tests

| Fault | Red |
|---|---|
| every held seat named again (my must) | 2 |
| the input's road out | 2 |
| the tool's road out | 1 |
| what was given early given a second time | 1 |
| the release itself given early | 2 |
| whoever holds the station, whatever the model | **0** |
| a station already released counted as held | **0** |

**The last two (edge):** two parts of the new condition are held by no test. I could not reach either by play: a seat is refused where another model has the station, and a seat goes with its model as it leaves. They do no harm, and are what `give_up` asks.

## 6. Files on 119e6d63 (TRIED, slow in, two workers)
The new file: 6 passed. Thirteen files of the seats, the doors, the director, the replay, the saves and the boats: 642 passed, none failed, in 53 minutes. `tests/test_known_truths.py -k "replay or unseat or stand"`: stopped by me after fifteen minutes with the first few passed, to give the machine to the next reading; it is run again after it.

**Not checked:** an `unseat` written in a scenario, which the builder says is not mended; Windows; the whole suite; the rest of the branch.

Probes: `reader/probes/p53/`, `reader/probes/p55/`.
