Trunk read `fbbe21ea5a2438075f4071c2526c80c30815eabb`<br>
Windows 11 Home build 26300, CPython 3.12.0 and 3.11.16, command-line client 0.180.0-alpha.5.1<br>
26 December 2026, 22:38:26 UTC · the outside reviewer

# Report 10 · One long watch without minute-by-minute client turns

**Should · Try direct calls for the command-line station.** In three authorised synthetic trials the same installed client handled an event wait in two different ways. The stock launch returned control to the seat while the game was still waiting. A server-specific setting let it wait for the event directly. The 135-second watch crossed two minute marks with no interim turn. No change to the station's invitation, consent, freedom to leave or game timeouts was required.

## What was measured

In the owner's session, a station described checking the same open background call. Three other seats invoked `stand_down` and closed normally. A clean exit says nothing conclusive about motive. No game log, personal data or private correspondence is included.

The controlled trials used an isolated local standard-stream server with no game or save. I held the model, medium effort, account, CLI, read-only sandbox, restricted feature set, server name and 14,430-second timeout fixed for the 88-second pair. Both had the same single-tool invitation to wait quietly once. Only the treatment of the game tools changed. The longer trial also changed the invitation and menu. Times below are client event times from process start. The server separately timed each call.

| Trial | Selected client events, seconds | Server result |
|---|---|---|
| Stock, one synthetic tool | 3.81 execution started, 3.83 stand_by started, 34.83 execution returned, 91.83 stand_by and wait completed | One 88.001 s call. The seat reported 30,000 and 60,000 ms requests and one pending return. |
| Direct, same tool | 3.51 stand_by started, 91.51 completed | One 88.001 s call. No cell pending, no wait duration requested. |
| Direct, 19 station tool names with game schemas and synthetic brief | 2.50 get_brief, 3.86–3.91 a separate short execution before waiting, 4.81 stand_by started, 139.81 completed | One 135.001 s watch. No execution or wait event during the watch. |

The 60 seconds in the first trial was a requested cell wait. I have not shown that a client hard limit exists, or that the client would always choose 60. There was one game call in each trial. Counting server requests alone would miss the difference. Progress notifications at `freesail/agents/mcp_server.py:218–223` and the bridge ceiling at 202–217 serve different purposes. Increasing either timeout cannot prevent an earlier cell yield.

## Small trial change

The launcher is the one file returned by `git grep -l 'mcp_servers.freesail.tool_timeout_sec' -- freesail/agents`. In `seat_command`, beside line 207, add this entry in the existing per-launch overrides.

~~~python
"mcp_servers.freesail.omit_tools_from": _as_toml(["code_mode"]),
~~~

In `tests/test_outside_door.py:318` add `"omit_tools_from": ["code_mode"]` to SERVER. Keep the other values and the existing assertions for both routes. This excludes the game tools from nested execution while leaving direct calls and deferred discovery available. It leaves the rest of the client alone. The launch ignores the user's general configuration at line 63. Both files in the owner's playtest matched the trunk blobs before these two edits. The local launcher is loaded into the running harbour process, so the next full harbour launch is the test point.

**Offline reproduction, no seat or allowance.** From the game root under the game interpreter, before and after the trial, run the following. The stock command has no omission (`None`). The measured lines below are from the changed build.

~~~powershell
@'
from pathlib import Path
from importlib import import_module
import tomllib
root = Path.cwd()
file, = (p for p in (root/"freesail/agents").glob("*.py")
         if "mcp_servers.freesail.tool_timeout_sec" in p.read_text(encoding="utf-8"))
mod = import_module("freesail.agents." + file.stem)
for owner in (True, False):
    kind = {"harbour_mcp": "stub"} if owner else {"number": 1, "game_key": "stub"}
    a = mod.seat_command("stub", root, "fake", "officer", "", "stub", **kind)
    cfg = tomllib.loads("\n".join(a[i+1] for i,x in enumerate(a) if x=="-c"))
    srv = cfg["mcp_servers"]["freesail"]
    print(owner, srv.get("omit_tools_from"), srv["tool_timeout_sec"],
          next(x for x in srv["args"] if x.startswith("--wait=")))
'@ | python -B -
True ['code_mode'] 14430 --wait=14400
False ['code_mode'] 14430 --wait=14400
~~~

**For an authorised client comparison only.** Replace the server in an isolated launch with a synthetic tool called `stand_by` that waits 88 seconds and returns a signal word. Keep the ordinary seat restrictions. Use the client's JSON event output. Ask once for a quiet wait until the signal. Compare the time of the first execution return to the actual server reply with and without the one entry. Distinguish a short discovery call before standing by from any pending return during it. A stub cannot establish how the installed client routes a call.

## Checks and limits

~~~text
python -B -m pytest -p no:cacheprovider -o "addopts=" -q -rs tests/test_outside_door.py -k "truth_7_980 or truth_7_981 or seats_a_model" --tb=line
4 passed, 59 deselected in 10.94s
~~~

The first environment lacked the Windows stub launcher supplied by the installer package. These four tests passed in the game's 3.12.0 environment. The separate 3.11.16 selection included the same four plus bridge checks.

~~~text
python -B -m pytest -p no:cacheprovider -o "addopts=" -q tests/test_outside_door.py tests/test_mcp_server.py -k "truth_7_980 or truth_7_981 or seats_a_model or held_call or held_calls or hand_over_sent or stand_by or way_out_beside" --tb=line
29 passed, 4 skipped, 160 deselected in 186.90s
~~~

**Must preserve withdrawal.** Direct waiting changes the opportunity to act. While a direct tool is blocking, the station may have no model turn in which to decide to read, interrupt its watch or leave early. The bridge's separate withdrawal path remains in place, but passing bridge tests does not show that this client can initiate a second call while blocked. An explicit departure must remain immediately available at each decision and the player must still be able to release the seat. In a real trial, pause, send a word, check the correct person wakes, then try an urgent event and an external release during a held call. If the owner wants a discretionary check during a long quiet spell, offer a chosen time in the watch itself.

I did not test a full four-hour wait, live interruption, actual game play after a harbour restart, clients other than the tested build, or the full test suite. This removes an observed source of extra decisions in the tested client. It does not establish that all departures were unwanted or that an officer will stay.
