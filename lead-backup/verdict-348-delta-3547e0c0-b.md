PASS

My must on 8580bc94 is closed. No musts, no new shoulds.

## 1. THE MUST: CLOSED

`library` calls are answered beside one another, so holding the first alone left the three-call case racing. Now every library call of the batch waits at the game until all have had their try.

The first check's folder was gone, so I wrote the delay script again: the same `anyio.sleep` at the top of `part_for`, for one library call. Three cases each run (the mended test with 2 and 3 calls, and the new test):

| Delay | Result |
|---|---|
| third call, 8 s | 3 passed |
| third call, 0.5 s | 3 passed |
| second call, 8 s | 3 passed |
| first call, 8 s (not tried by me before) | 3 passed |
| third call, 8 s, with 8580bc94's test | [3] FAILS, as before |

## 2. UNDER LOAD

30 of 30 repeats passed, 3 cases each. Two repeats ran at a time beside four busy loops of mine, on four cores, with other work on the machine: load average 7.7 to 11.1, 17 to 83 s a repeat.

## 3. NOTHING GIVEN UP

Against the trunk's test (be8fab3c), every old assertion is still made. The two on how many results began and were kept only gained a message. The only other lines changed are the end of the docstring and the call itself, now inside a `try` that lets the held calls go and raises again.

Three plants in the game still fail both [2] and [3]: a second long result written over the first; one not kept; the last part not saying that another is still to read.

## 4. THE GAME

`freesail/agents/mcp_server.py` is not changed by these commits, nor by the stage against the trunk. The stage's only change under `freesail/` is `api/sail_keys.py` (carried fault 355). What a model is served by the bridge is as it was.

## ALREADY KNOWN

The first reader's should, on section 63 of the report: its "old beside new" paragraph does still say the first call is held and the others stand in line. But two paragraphs added below it correct that by name. A pointer in the old paragraph would be enough; a may.

## NOT CHECKED

Windows; the rest of the file and the suite; the release when a call fails in the client (the first reader's; I read it only).
