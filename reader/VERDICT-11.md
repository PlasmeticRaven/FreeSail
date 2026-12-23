# The reader's eleventh verdict: 1ec4149a

**PASS WITH FINDINGS, one must.** What the ninth reading asked is done: its must, and the three shoulds the lead held as musts, are all met, tried in the crowded game at the real length. The must here is not new with this commit. The lead asked me to look for any sequence by which an order runs on a brief half read, and I found two that the bridge can close.

Read against 75c92cdc. No real agent program was started. Still not shown: that the real program hands its model a part of 24,000 characters whole.

## MUST

**An order can still run on a brief the model has not read.** OBSERVED, both roads, through the protocol, a captain in the convoy, a brief of three parts. Both do the same at 75c92cdc.

1. **The client cuts the call for a part.** Part 1 was read. The call for part 2 was cut by the client while the game was slow to answer. The next call brought *part 3*, which ends "the result is whole now, and calls are run again". `submit_order` was then run ("setting the jib"). Part 2 was never seen, and nothing said so. A whole result that is cut is kept and given again (`cut_off`); a part is not. Least mend: treat a part like any result: if its call is cut, put it back at the front.
2. **An order sent side by side with the first call.** `get_brief` and `submit_order` together: the first brought part 1 of the brief, and the order was run. So too with `state` as the first call. The order passes `next_part` before there are parts, waits for the bridge, and then finds the brief marked as given. Least mend: once a call has the bridge, look again; if a brief or a turn has been given since it was sent, do not run it, and say so.

*A third road the bridge cannot quite close:* after part 1, two calls for parts and an order all sent in one batch. The parts were served, and the order was run before the model could have read them. The bridge sees calls, not reading. I would say this in the report and not chase it.

## The ninth's four, at the real length

| | What I tried | What came |
|---|---|---|
| The must: `stand_down` | an officer in the convoy, a page of three parts half read, a long turn opens | not released; the *first* thing read is "Your turn is open ... Your call to stand_down was not run"; four parts, then the page from its part 2; sent again, it released the station |
| The same: `hand_over` | the same | the same; sent again, the deck was handed over and the station kept |
| The same: `opt_out` | the same | released at once |
| S1, the last part | a captain's two-part brief, sixty urgent lines after part 1 | said on part 2, which was 23,914 characters; "34 more urgent, which read_log has", and `read_log` then had all sixty |
| S2, a wake | a held `stand_by`, a page beside it, a long wake | the wake came first, then the page from its part 2 |
| S3, `read_log` | the builder's rewritten test, read and run, and a long `read_log` put in at the third depth | answered; nothing dropped |

## SHOULD

**S1. A way out sent beside a part still waits on a slow game.** OBSERVED, a game taking 3 seconds an answer, the way out sent 0.3 seconds after the call for a part:

| | waited |
|---|---|
| `opt_out` | 2.8 s |
| the token, in an argument or in a tool's name | 2.8 s |
| `stand_down` | 5.8 s |
| `opt_out` with no part beside it | 0.1 s |

The part is asked for on a worker thread now, but it holds `_parts_lock` all the while it asks the game, and the way out's own `next_part` waits for that lock. (`stand_down` then asks the game once itself, as at any time.) So the report's "is mended" is not so. Least mend: ask the game before taking the lock, or judge a way out before it.

**S2. The urgent line says a thing about the ways out that is not true.** "No other call is run until the last part is read." `opt_out`, the token, `stand_down` and `hand_over` are. The part's own last line, below it, says so rightly, so the two contradict each other, and the untrue one is read first and in an emergency. Least mend: "no other call but the ways out is run".

**S3. Three planted faults no test caught.**
- The count M ("to come") wrong by one, in the last part of a result that another follows.
- "A turn of yours opened" no longer counted as bringing a turn, so that such a wake is kept behind the page.
- A long `read_log` after an urgent line kept behind the page. The test allows for a long answer, but its answer is short.

## MAY

- **An urgent wake whose call the client cut** is not said on the parts that follow. The page was read to its end (three parts), and the wake came with the next call. OBSERVED. The bridge counts the cut turn as shown.
- **An urgent line deep in a parted wake** is not said at the head of the wake's own parts: it was read in part 3 of 3. OBSERVED.
- **The contents' offer of the whole** is right for `catalogue` and `grammar`. It still stands for the topic `evolutions`, and in the answer to a section not found. Both are in my tenth, and I take it they are in the small commit.

## What was asked by name

**The urgent line's two forms.** "The part below is the last part" is true wherever I met it. The longer form is true but for S2.

**K and M.** Right in every case I made: six results, two of them bringing a turn and one a `read_log`, arriving while others were half read, three deep and more. Each of the five handings-on named the result, the part and the count that then came.

**Nothing lost or read twice when two results that come first arrive while a third is half read.** Yes. In the same trial all six, put together, were the texts byte for byte. A cut call is the exception: the must.

**The rewritten test.** *Before,* it held that the line is said once, on the next part, in the log's words, that a notable line waits, and that `read_log` leaves the page. *Now* it holds the first three, and besides: that `read_log` before the line brings the next part; that after it, it is answered once and not twice; and that the page then goes on to its end and equals a reading with no urgent line. That is more than before. Given up: that an ordinary call is run once the page is done, which other tests hold. Its last line (`open_sample is not None or not standing_by`) can hardly fail.

## What ran

Python 3.13, stand-ins only, fast and slow, at 1ec4149a: `test_mcp_server`, `test_token_doors`: 168 passed. `test_claude_door`, `test_outside_door`, `test_agent_api`, `test_pictures`, `test_sail_keys_doors`, `test_settings`, `test_clock_fault`, `test_consent`: 391 passed. None failed.

Five faults planted, none caught, against the tests of the parts in `test_mcp_server.py`. Three are S3. The other two change nothing a model can meet: a token's own long answer kept behind (it releases, so its answer is short), and a flag set on the last part that the next line clears.

## Not checked

The whole suite, Windows, any real program or model. The merge beneath (75c92cdc), but that the two roads of the must are there too. How often a real client cuts a call for a part, or sends an order beside its first call: I judge both uncommon, and measured neither.
