# The reader's fifteenth verdict: the outside door's tip (28991482..0454875c)

Read and run on the stage 46c802d3. OBSERVED unless I say READ or INFERRED. No real agent program and no desktop client was started.

| | verdict | musts |
|---|---|---|
| c2c787e2, the bridge given in order of arrival | **PASS WITH FINDINGS** | **two** |
| 09a9ae87, the twelfth's shoulds | PASS WITH FINDINGS | none, one should |
| 8646a895, folds, and the instructions' sentence | PASS | none |
| c87779c1, a name that resolves to the director | PASS WITH FINDINGS | none, one should |
| a6f8d5a7, the valve | PASS | none |
| efb13d6a, the library's folder | PASS | none |
| c3af4e1e, the fourteenth's shoulds | PASS WITH FINDINGS | none, one should |

(0454875c is the report alone: read.)

**My twelfth's must is met:** an order sent before a `stand_by` in one batch is run first. **But its mend brings back a fault the builder had mended: a way out sent beside a part waits for a slow game again.**

## c2c787e2

### MUST

**M1. A way out sent beside a part waits again.** The game slow to answer, the way out sent 0.3 seconds after the call for a part, through the protocol:

| the game's answer takes | | at 47dc0cea | here |
|---|---|---|---|
| 3 s | `opt_out` | 0.2 s | **2.8 s** |
| 3 s | the token, in an argument or in a tool's name | 0.1 s | **2.8 s** |
| 3 s | `stand_down` | 0.1 s | **5.8 s** |
| 9 s | `opt_out` | not tried | **5.1 s**, when the valve opens |

A call takes its number before its part is asked for, and gives it up only when the part is answered. `_my_turn` makes every later call wait for that number, a way out among them. The manual still says a way out "waits for nothing the part is waiting for", which is now untrue. This is the lead's own case, a way out kept behind another call.

The test for it (`test_a_way_out_beside_a_part_does_not_wait_for_a_slow_game`) passes because it calls the bridge by `serve`, which asks for the part before it takes a number. The server's road takes the number first. Least mend: a way out does not wait at the gate; and that test through the server.

**M2. The two plants nobody caught are faults a model could meet, and want their test.** The code is right. What it guards against is real:
- On Python 3.11 and 3.12 a plain lock, let go with others waiting, was taken by a later comer 200 times in 200. On 3.13, never. The game runs on 3.11.
- With either of the two lines taken out, I made the bridge carry out two orders in the wrong order: "steer west" before "steer north", sent the other way round. With both in, they were in order.

It can be forced, without luck: give the bridge a lock of the test's own that is free for a moment before it wakes anyone, and send the later order in that moment. With the code as it is: north, west. With either line out: west, north. A lock that wakes its newest waiter first catches the first plant as well.

No call was lost or answered twice in either.

### SHOULD

**S1. One failure in a read beside a held call stops the bridge for good.** I made the game's client fail once, with an error that is not its own kind, in a `readings` sent beside a held `stand_by`. The `stand_by` ended; the next order was never answered (I waited 12 seconds), and would not have been: the read's number stays at the head of the line, and the valve is not for the line. The client turns the errors it knows into words, so this needs one it does not know: I do not say it is likely. Before this commit such a failure harmed only its own call. Least mend: leave the line in a `finally`.

## 09a9ae87

**The refusal as sent too soon,** when cut, is no longer headed "it was run". **The failed call** has its test.

**SHOULD. One refusal is still headed so.** Where a turn had opened, a cut order is handed on as: "The result of your call to submit_order, cut off after 0 seconds; **it was run** == Your turn is open: ... Your call to submit_order **was not run**: this turn opened after your last result". The check looks only at how the result *opens*, and this one opens with the turn. The report says these older results are covered ("a turn first"); this is that one. Least mend: look for the words in the first lines, or have the call say whether it was run.

## 8646a895

**Folds.** In one batch, `readings` brought "Breakers on the larboard bow!", and the order beside it was not run and was told why; sent again, it ran. The builder's tests, which I read and ran, hold the question, and that an ordinary fold refuses nothing. Three acting calls in one batch, with nothing to read between, were all run, in order.

**Is the sentence true of what the bridge does?** Yes, in each part. An order beside the first call, an `answer` beside the first call of a consent conversation, and an order beside an urgent fold were refused. "It may be run before you have read them" is the third road, still so. 1,843 and 1,807 bytes.

**MAY.** It lists the calls that act and leaves out `hand_over`, which is run whatever has been given. A captain's `hand_over` keeps the seat and changes who has the deck.

## c87779c1

The watch, the bridge's command line and the pane all take the desk's name. "Mr Fox" is judged as the director; a ship's list there is refused. Since one name serves all three, I see no way left for a name to be judged as one station and seated at another through this door (READ).

**SHOULD. The stations' table loses sight of a door started for the officer.** The page's row is `officer`; the door's name is now "officer of the watch", and the page asks for the same word. With a door of each name in the state the page is given, the officer's row said:
- `officer` (as before): "a door is asking (Claude Code through MCP)", and its button off;
- `officer of the watch` (as now): "**the game's own**", and "start its door" **on**.

So from the start until the model is seated or asked, the row offers a second door; pressing it is refused by the desk (READ). Least mend: the page compares as `seatsAt` does, by the beginning of the name.

**MAY.** The first door's bridge is still started by the name as typed: "Mr Fox" there has a ship's tools and the director's brief (READ). The builder says it is left.

## a6f8d5a7

**Does its test fail with the valve wrong?** *Opened at once:* yes, two tests. *Never told, or told every time:* yes. *Never opened:* the test hangs and does not fail (READ, as the builder says). *Opened late, at 20 seconds:* it passes, only slower. That the owner is told once is held.

**MAY.** A limit on that test's own time would turn a hang into a failure.

## efb13d6a, the door's side

**Does any test of the door need the library to find a profile?** No: `test_api_door`, `test_agents`, `test_token_doors` and the doors' files all passed with it. **Was anything opened?** With a decoy in the library's folder and a watch on it, none, through 818 tests. **The inner run** is given a folder of its own and does not keep it (the test, run).

## c3af4e1e

**In a browser,** the button pressed in each case:

| | shown | after writing |
|---|---|---|
| the variable set | not the client's own file, and where that is | the same, and "Starting the client again will not bring these stations in" |
| a place in Settings | the same | the same |
| neither | as before | "Quit the desktop client fully and start it again" |
| the variable naming the client's own file | as before | the same as neither |
| `%APPDATA%` not filled in | "would read as below" | refused, in the plain words; nothing made |

The old untruth is gone: no player with the variable set is told to restart.

**SHOULD. For a place in Settings it may now say too much.** The game knows where the client keeps its file *by default*. It does not know where this player's client keeps it. The setting is there for a client whose file is elsewhere, and that player, who has it right, is now told that "the client does not read it" and that starting again "will not bring these stations in", and is advised to write where their client does not look. So there is a case where a player is *not* told to restart where it would serve. How common it is I do not know (INFERRED). Least mend: for a place in Settings, "This is not where the desktop client keeps its file unless you have moved it (...). If it is your client's file, quit the client fully and start it again." For the variable the words can stand.

**MAY.** The question before writing still says "into the desktop client's file", whatever the file is.

## c. The shortcut's place

**No test I ran wrote or opened a shortcut in a person's own place.** I watched a decoy's applications folder, desktop and others through the same 818 tests: nothing. By reading, one test sends the shortcut's `write` at all: truth 7-609, from another device, and it is refused before anything is written. The other two only show it. So the builder's reading holds. Its one weakness: if that guard ever broke, the test that finds it out would write a real shortcut on the machine it ran on. I would leave it, as ruled.

## What ran

Python 3.13, stand-ins only, fast and slow, on the stage:
- `test_mcp_server`, `test_token_doors`, `test_api_door`, `test_agents`: 318 passed, one expected failure.
- `test_claude_door`, `test_outside_door`, `test_settings`, `test_agent_api`, `test_pictures`, `test_sail_keys_doors`, `test_clock_fault`, `test_consent`, `test_consent_promises`, `test_harbour`, truth 7-609: 500 passed.

Planted: eight. Caught, five: the valve opened at once, telling nobody, telling every time; the name as typed given to the watch; the check of an unfilled name taken out. Not caught: the two of M2, and the valve at 20 seconds. Each against the tests of its own subject.

The lock was tried by a small script of its own on 3.11, 3.12 and 3.13; the bridge itself on 3.13 alone.

## Not checked

The whole suite; Windows; any real program, model or desktop client. The shared file's side of efb13d6a. The bridge on Python 3.11.
