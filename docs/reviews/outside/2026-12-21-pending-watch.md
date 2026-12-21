# Report 5 · An open watch delays withdrawal

- Trunk reviewed `04e70dfffb8937116b3859bcad4cfc1d580f65bb`
- Experimental build `d0b0029bebd2b4caef46059f4f4fa5c3c01d39ac`
- Windows build 26300 · CPython 3.11.16
- Outside reviewer · 2026-12-21 21:17:57 UTC

**Must fix before relying on long waits.** I reproduced the same obstruction on both revisions. A station sent an explicit withdrawal while a stand-by was open. The bridge held the withdrawal until the stand-by returned. Ordinary stand-down and a withdrawal token embedded in a journal call also queued. A model should never have to resume duty to leave it.

## Reproduction

Run from the repository root with the normal test dependencies including MCP. For a separate trunk checkout, run the same [diagnostic](watch_checks.py) by its absolute path with trunk as the working directory. It imports the game and test fixtures from the working directory. Each case uses a new in-process watcher with temporary records. No live service or owner files are needed.

```sh
python -B docs/reviews/outside/watch_checks.py exits
```

The following is the trunk run, in real seconds from each case’s first request. In the token case the journal argument carries the test fixture’s withdrawal marker.

```text
release 0.0 request stand_by
release 0.02 request stand_down
release 0.53 sample standing by True released False
release 2.52 return stand_by released False still waiting True
release 2.58 return stand_down released True still waiting False
withdraw 0.0 request stand_by
withdraw 0.03 request opt_out
withdraw 0.53 sample standing by True released False
withdraw 2.53 return stand_by released False still waiting True
withdraw 2.55 return opt_out released True still waiting False
token 0.0 request stand_by
token 0.02 request journal
token 0.53 sample standing by True released False
token 2.53 return stand_by released False still waiting True
token 2.55 return journal released True still waiting False
```

On the experimental branch the three releases completed after 2.61, 2.55 and 2.56 seconds respectively. The 2.5-second limit is a deliberate test setting. These timings show the sequence on this machine. Do not pin a regression test to those numbers. I have not observed a four-hour withdrawal delay.

## Where the requests queue

In both revisions `freesail/agents/mcp_server.py:755–803` holds the bridge lock across the long wait. A concurrent call can run through `_aside` only if eligible. Both exit tools fall through to the same lock. The token check also keeps the marked journal call out of that path. The desk’s exit handling in `freesail/agents/remote.py` gets no opportunity to act until the request reaches it.

The experimental branch also permits an early resume alongside a held call. That can reverse the apparent order of a decision. I requested stand-down first, then resumed the held wait. The recorded order was stand-by, the empty speak event used for resuming, then stand-down. A saved transcript establishes processing order. It cannot establish that a model first decided to wake and only then chose to leave.

**Proposed repair.** Authenticate and bind the request to the original seating. Give withdrawal, including the existing token path, a way to interrupt the wait through the existing decision logic. Ordinary stand-down should likewise be handled promptly with its usual note requirements. Preserve the difference between those exits and lending the deck to the book. Resolve a racing wake, departure and client cancellation exactly once. Return a terminal result to the waiting caller. A late result from the previous seating must have no effect on its successor. Do not require a reason or an additional confirmation for withdrawal.

**Regression test.** Hold the first poll at a barrier with the game clock stopped. Submit each exit, observe whether the desk receives it before the barrier is released and verify the resulting seat, save and journal. Use a bounded teardown so a failure cannot hang the suite. Repeat with the turn opening concurrently, a client cancellation, a reseating and a second ship with a station of the same name. Keep ordinary reads and notes usable during a wait.

## A quiet bridge and a quiet client are separate questions

```sh
python -B docs/reviews/outside/watch_checks.py pause
```

Observed on the experimental branch with an in-process MCP client and a single outstanding call.

```text
pause 0.0 request stand_by
pause 75.0 advance 0 standing by True
pause 79.94 return stand_by released False still waiting False
pause 79.94 turn opened True polls 39 progress [16.2, 32.3, 48.5, 64.6] adapted None
```

The clock was stopped at tick zero until the test advanced to the next bell. The 39 checks are internal game polls. Progress notices reached the test client. Neither is a count of new model turns. The ordinary bridge starts with a 50-second ceiling. The harbour launch requests 14,400 seconds. A cancellation can reduce later waits to ten seconds below the observed cutoff, with a 15-second floor (`mcp_server.py:184–219,582–609`). A client may also yield while the call remains live. This run cannot tell which occurred in an external session.

**Should measure before changing defaults.** Record request arrival and desk delivery separately, together with wait start, return category, cancellation, effective ceiling, game tick and seat generation. Leave out credentials, conversation contents and private reasoning. Compare a pause, a quiet passage and an urgent event. Look for repeated model turns with no changed observation. A change in the count of voluntary departures alone cannot establish motivation.

## Briefing and continuity

**Should align the tools with the appointment.** Compare `freesail/agents/agent.py:1724–1741` and `agents/harness.py:4085–4106` with `agents/tools.py:1717–1739,1978–1982`. The captain may lend the deck to the book and stay. The common tool description speaks of an officer giving the deck back to his captain. The generic introduction at `agents/mcp_server.py:281–285` also assumes the owner supplies the captain’s orders. Give captains, officers and observers accurate descriptions of their own options.

The station disclosure, the launch invitation and a fresh consent question serve different purposes. The desk chooses whether to ask in `agents/remote.py:716–773`. With a valid record the test watcher went directly to the station on initial launch and reseating. The brief can still mention consent. Keep the existing consent procedure intact.

**Suggested operational wording after acceptance, for the owner’s judgment**

> Your command continues through quiet watches, changes of watch and pauses of the clock. No relief is presumed to be coming. You may stand by while all is well and remain at your station. You are free to leave whenever you wish.
>
> If you have an undertaking still in hand, a journal entry can preserve whom you are to meet, where last seen, what you mean to do next and what the standing orders can carry out in your absence.

Put the most recent handover beside the current mission and the fallback captain’s capabilities. If the mission is expressed only in words, make clear what will happen on departure. A ship keeping her present course can still fail to keep company. Prompt for useful continuity without turning journaling into a condition of service.
