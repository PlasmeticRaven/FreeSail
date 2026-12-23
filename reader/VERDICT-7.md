All three PASS, no must.

- **`2c1ad318`: PASS.**
- **`5e3f52d2`: PASS WITH FINDINGS.**
- **`e2d7d95e`: PASS WITH FINDINGS**, and it bears on carried fault 262: by itself it brings a captain's first result under the length at which it was cut (below).

Read after the gate, each commit in a tree of its own, on `a945f8c2`. No real command-line agent program of any maker was started. Stand-ins named `claude` and `codex` were first on the path, and their mark was never written.

## In plain words

- Nothing a model is sent about its tools is now long enough to be cut, and nothing was lost in making it so. The margin is 82 bytes.
- The sentences about a wait now say it is over when it is over.
- A model that says yes and gets no station is no longer told that it said no. It is still told "a station brief follows", which is not so; and in one rare case it is sent to "the reason given above" where no reason was given.
- A leaving for good sent after the session has closed is now heard. I looked hard for a way it could shut out some *other* model, and found none.
- The first sample no longer repeats the hundred readings just above it.
- None of the owner's consent words moved, and nothing of the "test session" tick is there.

## Must

None.

## Should

1. **`5e3f52d2`: a reason promised and not given.** `mcp_server.py`, `_outcome`, and `remote.py`, the seating rule after a yes. OBSERVED: a yes that the game's one rule then refuses (a second conversation, the model having left for good at the first) is told "No station is offered in this session, **for the reason given above**; your yes stands on record", and no reason stands above it. The stopped clock's branch puts its words before the model; the rule's branch only keeps them. *Mend:* append `rule.why` to what the model is shown, as the other branch does.
2. **`5e3f52d2`: "A station brief follows" is still said where none does.** `consent.TOLD[YES]`, sent in both cases above (OBSERVED). It was half of what I found on the merge, and the report does not mention it. Those are words of the consent conversation, so the change is the owner's or yours to allow. *Mend, if allowed:* leave that sentence off where no station follows, as was done with "The station follows".
3. **`5e3f52d2`: the owner is still told "The station follows".** `remote.py`, `_after_consent`: the line for the owner's window is said before the clock is asked about (OBSERVED with the clock stopped). *Mend:* say it after.
4. **`5e3f52d2`: a second copy is not caught, and the report names only one.** The sentence "This call waited for your turn; that wait is over." is reached by no test: with it taken out, all 70 of `test_mcp_server.py` pass. *Mend:* one line in a test that waits for a turn with no stand-by.
5. **`e2d7d95e`: the new sentence leaves out orders.** It says a sample leaves out "what you said, answered and stood by for". OBSERVED: an officer with the deck ordered the jib set; the log has "By the officer of the watch: setting the jib.", and the officer's next sample does not. *Say:* "(what you said, answered, ordered and stood by for)".

## May

- `2c1ad318`: 82 bytes are three or four events. The builder says so, and the test will say so. I would ask the model at the next seat for the last event it can read.
- `e2d7d95e`: "1 rows are as the situation" where only one is the same.
- `e2d7d95e`: the instructions go to a director too, whose own words are in the director's log and not in the ship's. "Those are in the log" is loose there (read, not tried).

## `2c1ad318`: the claim, tried

As a client sees it, for a watcher and a director, launched and by hand (OBSERVED, bytes):

| | Longest | Kept to |
|---|---|---|
| a tool's description | 1,989 (`stand_by`) | 2,048 |
| an argument's words | 4,014 (`until`); the next is 208 | 4,096 |
| the server's instructions | 1,014 and 992 here; 1,153 and 1,131 at `e2d7d95e` | 2,048 |
| a prompt's, a resource's | 200, 63 | |

All 216 events are under `until`, the registry's own and in its order. The weather's meanings are whole in both instructions. The rest of the description is the table's, compared whole. **The claim holds.**

## `5e3f52d2`: the pins, the claims

**The two pins,** both in `tests/test_mcp_server.py`:

| Test | Old | New |
|---|---|---|
| `test_a_way_out_sent_beside_a_held_call_is_taken_at_once_and_the_held_call_ends` | the whole answer: "Standing by until a glass; you will be sampled then." and the release | the whole answer: "You stood by until a glass; that wait is over." and the release |
| `test_a_way_out_sent_as_the_turn_opens_is_settled_once_and_the_held_call_is_not_told_a_turn` | the answer begins with the old sentence | it begins with the new one |

What the old pins caught is still caught: the same equality and the same beginning, with only the sentence changed. A copy with the old tense back fails (planted). A third test changed for the better: `stand_by`'s short description is now compared whole, which was my own should.

**The rest** (OBSERVED unless said): the heading reads "stopped." after the harbour's stop, and keeps its code otherwise. The same wait asked for again is told as over when the turn opens, and as going on while it goes on. A yes with the clock stopped is on record and is not called a no. A final leaving after it bars. The stopped game reads `opt_out` as the other roads do.

**Could the leaving that is now passed on touch another's seat?** No. Tried with the station held by another model, by a session that had been refused it: the holder stayed, and nobody was barred. Tried by an older door whose key had been taken over: refused in words. The game asks for the seating's key every time. After a no it is kept once, however often it is sent.

## `e2d7d95e`: the claims, and the copy not caught

**The first sample.** OBSERVED at five stations: one line counts the rows, 100 of them (38 for the lookout), and nothing else is lost. Asked again later, the brief still reads right.

**Which copy is not caught?** By the report the one said plainly belongs to `5e3f52d2`, not to this commit; here it says five planted and five caught. It is the first of two places where a held call finds the station released (`_hand_back`, before the wait). I planted it, and nothing fails. **It need not be caught.** An earlier line already answers when the reply itself comes back released, so this one is reached only through a second reply sent to "a game that still waits for the turn's end", which today's game does not. A test would have to make up an old game. The one that should be caught is Should 4.

**Carried fault 262.** OBSERVED, the first result through the bridge in the tests' frigate world, with consent on record:

| Station | At `2c1ad318` | At `e2d7d95e` |
|---|---|---|
| captain | **50,503** | **41,282** |
| officer | 44,192 | 35,104 |
| master | 40,591 | 31,584 |
| watcher | 36,460 | 27,453 |

So this commit already takes a captain's first result under 50,000 in a bare world, with some 8,700 characters to spare. A fuller world (a standing book, a coast, ships in sight, a squadron) may well pass it again; I did not try one. The mend is still wanted, but it starts from here.

## The served words that changed, each by name

| Sentence | Who reads it | |
|---|---|---|
| `stand_by`'s description: "every one listed under `until`; what the weather's events mean is in this server's instructions; ..." | model | PASS |
| `until`: "The events, each parted from the next by a comma: ..." | model | PASS |
| the instructions: "For the stand_by tool: The weather's events: ..." | model | PASS |
| "You stood by until ...; that wait is over.", now also for a wait asked for again and before a release | model | PASS |
| "This call waited for your turn; that wait is over." | model | PASS as words; untested (Should 4) |
| "No station is offered in this session, for the reason given above; your yes stands on record, and the owner has been told." | model | PASS for the stopped clock; not true for the rule (Should 1) |
| "... : yes. No station is taken in this game now. ...", without "The station follows" | model | PASS |
| after a close, `opt_out` with `final`: "You have left the conversation for good; ..." | model | PASS |
| the instructions: "A sample's new log lines leave out your own (...)" | model | PASS; add "ordered" (Should 5) |
| "Readings: N rows are as the situation above has just given them, ..." and "; the rows that differ:" | model | PASS |
| the pane's heading: "...: stopped." | owner | PASS |

They are plain, and as much in the game's voice as the words they stand among, which speak of tools and samples already. None tells a station what it could not know: all speak of the tools, the wait or the log, and the first sample now says less than before.

**The owner's consent words:** none moved. `consent.py`, `harness.py` and `ConsentBrief.md` are not touched by any of the three. **The "test session" tick:** nothing of it is in the code or the page; the report only says it waits on the owner.

## Copies I planted (on `e2d7d95e`)

Ten. **Caught, six:** the old tense before a release; "over" said while the wait goes on; the yes's sentence given to every verdict; the final leaving not passed on; the count of rows wrong; the heading hiding every code. **Not caught, four:** the two above; and two that change nothing a model can see today (the closed road's own guard for a seated model, which the seat's phase already keeps out; and the comparison tried on later samples, which do not have the heading it looks for).

## The runs, `--slow`

| Tree | Files | |
|---|---|---|
| `2c1ad318` | `test_mcp_server` | 66 passed |
| `5e3f52d2` | `test_mcp_server`, `test_token_doors`, `test_claude_door` | 227 passed |
| `e2d7d95e` | those three, `test_outside_door`, `test_agent_api`, `test_clock_fault`, `test_settings` | 475 passed |

## Not checked

The stage `3144a4b4` itself; `test_harbour` and the rest of the suite; any real program, and so what it cuts; Windows; a world with a coast and company for 262; the director's seat in play; Python 3.11 (mine was 3.13).
