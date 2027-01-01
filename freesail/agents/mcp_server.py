"""The MCP bridge (spec M4 §13 as revised; package 28b, the waiting and the lost sample
package 28c): the door for Claude Desktop, Claude Code and any other MCP client, over
stdio, on the Python MCP SDK's server class (`MCPServer`, which is what the SDK called
`FastMCP` before its version 2). It is a client of the running game and owns no World.

    python -m freesail.agents.mcp_server --game http://localhost:8000 --model-name "<identity>"
        [--station watcher] [--wait 50] [--session play|test] [--ask-again]

The owner starts the game first, in the browser (`freesail.ui.server`) or the console
with `--agents-port`, and plays it there; this bridge carries the model's tool calls to
the game's agent API (`remote.GameClient`) and the game's turns back. The harness, the
consent gate, the token scan and the log are all in the game's process.

**Stationing.** At the first contact of a session (the first tool call, the `brief`
prompt or resource), not when the client starts the bridge: Claude Desktop starts its
servers when it opens, before any chat and perhaps before the game, and a station should
be taken when a model first looks. The model name the owner gives (`--model-name`; the
protocol names the client application, not the model) goes to the game, which runs the
consent gate: no record, the consent brief (`answer` and `opt_out` the tools that run);
a yes, the station's brief; anything else, refused in words. A station already manned
by the same model name is attached to (a restarted client): the game sends the brief
again as it stands and the conversation goes on. If the game cannot be reached, the call
says so and the next call tries again.

**The brief first.** The first tool call returns the brief (the consent brief, or the
station's with the first sample) and is not itself run (`opt_out` and the token
excepted), as package 28 did. The brief is also the `brief` prompt and the
`freesail://brief` resource.

**One tool call, one reply.** Each tool call is one reply delivered to the game (`raw`
is the whole call, so the token scan reads every argument), and returns the result the
game gives. `say(text)` puts the words in the log under the station's mark and hands the
floor back; `stand_by(until)` stands by and hands it back. Both then **hold the call
open until the model's next turn opens** (the glass, a notable event, the end of a
stand-by, an urgent line, a question from the captain) and return it, its first line
saying whose turn it is ("Your turn is open: sample at ..."). While a call is held the
bridge sends MCP progress notifications every `PROGRESS_EVERY_S` (standard clients
reset their request timeout on progress), each saying how long it has waited and what
the game has logged of note, and it gives up at the ceiling (`--wait`, `MCP_WAIT_S`,
fifty seconds by default since package 68, under the sixty after which the desktop and
Claude Code clients cut a call whatever the progress; two hundred before, under the four
minutes package 31c measured): the result then says so ("Still waiting ...", with the
ship's time now and the owner's clock), with since when the model has waited, until what, and the
notable lines logged since, in the log's own words, so a stand-by is a decision not to be
sampled and not a decision to be blind; calling `stand_by` again continues the same
wait, and `say(text)` ends it at the model's own word and opens its turn. A `stand_by`
while the game has the floor and the model is not standing by is taken from then (so the
bell it names, falling before the next turn, wakes it); one while it is standing by for
another replaces that stand-by (package 68), and one for the same continues that wait.
A client that holds calls longer may be given more (`--wait 200`; `docs/agents/
Harness.md`). The game runs on its own clock
meanwhile: what happens while the model holds the floor is added to its open turn (the
harness's fold), and the next call that reads it gets everything since its last reply.

**Nothing is lost when a call is cut off** (package 28c; playtest 3's lost sample). The
mechanism was this: a `stand_by` waiting for the next turn got it from the game (the
`GameClient`'s cursor advanced and the bridge kept the turns as seen) and returned it as
the call's result; but the client had given up on the call (its timeout, or the owner
stopping the model), the SDK dropped the result unwritten, and the model's next call, a
`stand_by` again, went to the game as its reply to a turn it had never seen: the
captain's question in it was answered by a stand-by. Now each call is run under an id;
a call the client cancels (`notifications/cancelled`, which the SDK turns into a
cancellation of the handler) is marked cut off, its wait stops within
`WAIT_SLICE_S`, and its result, once it has one, is kept as undelivered. The model's
next call returns the undelivered result first and is not itself run (the token and
`opt_out` excepted), as the brief comes first; a result that brought no turn (the wait
ended empty) is only noted after the next call's own result, so a client that cuts
every long call does not cost the model every other call. The rule, and why it holds:
a result reaches the model only as the result of a call the SDK answered, the SDK
answers a call only when the handler returns uncancelled, and a handler that returns
cancelled leaves its result to the next call; so every turn the game sent is either in
a result the client received or in the next call's result, once. (The one gap is a
client that gives up without telling the server, which MCP's cancellation rule forbids;
a client that times out sends `notifications/cancelled`.)

Two more roads to the same loss are closed the same way. A turn that opened while no call
was waiting (the last call had come back "Still waiting" and the model had gone on in
the chat) is fetched before the model's next call is delivered, and returned first, the
call not run (`_unread_turn`). And the answer to a delivered reply carries the turns from
the cursor, which may hold a fold made before the reply arrived: a fold goes with the
result of the call in the open turn (`_with_folds`), or, when the call handed the floor
back, with its result as past, never read as a turn that has opened (`_hand_back`). The
bridge counts what its results have carried (`_shown`), so a sample or a fold past that
count is one the model has not read.

**The token.** The chat's text never reaches the game, so the token counts in every
argument of every tool call, and `opt_out` is always listed. Out of turn too: the game
looks for it in a call that comes when the floor is not the model's.

**A way out never waits for a held call** (carried fault 169). A `say` or a `stand_by`
holds the bridge while it waits for the next turn, for as long as the bridge waits (four
hours at the most). A withdrawal (`opt_out`, or the token in any argument of any call)
and, at a station, `stand_down` and `hand_over` sent beside it go to the game at once
(`Bridge._way_out`)
and are taken there as at any time, out of turn or as the reply of a turn that has just
opened; the game settles it once, under its own lock, and the held call's next poll
reads the station released and returns the ending, never "your turn is open". Every
other call beside a held one is answered aside (the reads, a note, `shelve`) or waits
its turn, as before.

**The seating's key, and a game that has none for this door** (package 37g, items 1 and
8). The game gives the door a key when it stations, and the `GameClient` sends it with
every call; a call the game refuses for want of it (another door holds the station now)
stops this bridge, in the game's own words, and it does not ask again of itself: two
doors under one model's name would otherwise take the seat from each other at every
call. When the game answers that it holds **no** station for this door (404: it was
restarted, or another game was started in its place; or 410: it was ended), the bridge
forgets its seating and tells the model so, with its ways out; the model's next call asks
for its station again, through the ordinary gate, and the brief comes first as at the
first contact (until this package Claude Desktop had to be restarted after every restart
of the game). It does not ask again after a release: a station stood down is the
captain's or the model's decision, and a new seating is the owner's to start.

**The wait adapts when a call is cut short** (package 37g, item 8; the review's 5.4: a
cloud relay cut calls at a minute, and the bridge named `--wait 50` and went on waiting
two hundred seconds). A waiting call the client cancels after fewer seconds than the
wait shortens the wait to a little under what the client allowed (`WAIT_MARGIN_S` under
it, never below `WAIT_FLOOR_S`), and the note after the next result says so. What a cut has
shown is told to the game as well, which keeps it for the program that follows, since a
client may end this one with the call (package 152; `freesail/agents/holds.py`): that
program holds its calls under the cut from its first.

**The shelf** (package 28d). The model's conversation lives in the MCP client, not in
the game, so `shelve` cannot take a book's pages out of it: the game notes the book as
shelved, says so plainly in the result (the client keeps its own conversation; the
journal is where to keep what was taken from the page), and never shows those pages
again. What the bridge shows again (the brief as a prompt or a resource, re-rendered
from the turns it has kept) is kept as the game serves it: an answer whose `revision`
has moved has the bridge read its turns again (`GameClient.reread`), so a shelved book
is shown again as its line. The door's words in the brief say the same. The library's
resources, which the client's user attaches, serve each topic whole and are not books.

**The captain** is the owner, in the game's own window: orders, `ask the watcher ...`,
`stand down the watcher`, `resume the watcher`, `show the watcher's journal` are typed
where every order is typed. When the client disconnects, the game is saved and the station is
kept for its model for a time (`GameClient.release`; package 152, `freesail/agents/kept.py`):
the program that follows is asked for the word in its brief's last line before it does
anything, and is given the brief whole where it has not got it (`_for_the_word`).

`tests/test_mcp_server.py` drives the bridge through the SDK's in-process client against
a game served by FastAPI's `TestClient`; no network, no model.
"""

from __future__ import annotations

import argparse
import base64
import functools
import inspect
import json
import sys
import threading
import time
from collections.abc import Callable
from typing import Any

import anyio
import anyio.from_thread
import anyio.lowlevel
import anyio.to_thread
from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.tools import Tool as McpTool

from freesail.agents import tools
from freesail.agents.agent import CADENCES, OPT_OUT_TOKEN
from freesail.agents.harness import full_stop
from freesail.agents.holds import WAIT_FLOOR_S, WAIT_MARGIN_S, held_under, seconds_words
from freesail.agents.model import (
    DATA,
    MODEL,
    OPERATOR,
    Reply,
    ToolCall,
    Turn,
    is_situation,
    opt_out_in,
)
from freesail.agents.remote import GameClient, GameError, turn_from_dict
from freesail.agents.repl import render_turn

__all__ = [
    "DEFAULT_GAME",
    "DEFAULT_WAIT_S",
    "INSTRUCTIONS",
    "MCP_WAIT_S",
    "PROGRESS_EVERY_S",
    "SAY_DESCRIPTION",
    "STILL_WAITING",
    "WAIT_CEILING_MAX_S",
    "WAIT_FLOOR_S",
    "WAIT_MARGIN_S",
    "WAIT_SLICE_S",
    "Bridge",
    "build_server",
    "door_note",
    "main",
    "still_waiting",
]

# The browser game's address as its driver prints it (`freesail.ui.server --port 8000`).
DEFAULT_GAME = "http://localhost:8000"

# How long `say` and `stand_by` hold the call open for the next turn, in real seconds:
# the ceiling, not the usual wait, since the call returns as soon as the turn opens. Fifty
# seconds (package 68; the cold review of 2026-10-22, R-25): the desktop and Claude Code
# clients of the Western Islands run cut a tool call at sixty seconds whatever the progress
# notifications say, and each cut cost the model the whole station brief again; under the
# cut with ten seconds to spare, the call comes back of itself with the honest digest of
# package 28c ("Still waiting ...": the ship's time now and the clock, since when, until
# what, the notable lines since), and the model calls `stand_by` again to go on with the
# same wait. Two hundred seconds before (package 31c, playtest 11's finding 2: Claude
# Desktop then cut at four real minutes); an hour before that (package 28c). `--wait`
# overrides it (200 for a client that holds calls four minutes).
MCP_WAIT_S = 50.0
DEFAULT_WAIT_S = MCP_WAIT_S

# The longest ceiling the bridge takes (judgement: a watch at 1x, four real hours, the
# longest interval a stand-by names and the watcher's patience; past it a call held
# open is more likely a client that has gone than a model waiting).
WAIT_CEILING_MAX_S = 14400.0

# How often a held call sends a progress notification (judgement: a quarter of the
# SDKs' sixty-second request timeout, so a client that resets its timeout on progress
# never reaches it, and seldom enough to be no burden on a client or its log).
PROGRESS_EVERY_S = 15.0

# How long each poll of the game within a held call waits (judgement: a cut-off call
# stops waiting within two seconds, and the next call does not wait long for the
# bridge; a poll a second or two is nothing to a game on the same machine).
WAIT_SLICE_S = 2.0

# The first words of the result of a wait that ended with no turn (`still_waiting`).
STILL_WAITING = "Still waiting"

# The words before the first result after the game took a reconnection for a cut call
# (package 68, R-25; `remote.RECONNECT_S`).
RECONNECTED_WORDS = (
    "Your client cut your last call and started this door again; you are back at your "
    "station, and the brief you hold is not sent again (it is the prompt 'brief' and the "
    "resource freesail://brief, should your conversation have lost it)."
)

# The word of the seating (package 152, step 2 (b); `freesail/agents/kept.py`): the last line of
# the station's brief as this bridge gives it, and in no other text; what a program that follows
# another at a station still held asks before it does anything; and what it says once answered.
TAKE_UP = "take_up"
TAKE_UP_DESCRIPTION = (
    "Only when this server has just asked you for the word of your seating: give the word that "
    "is in the last line of your station's brief, and you go on at your station as you left it. "
    "If you were not given that brief in this conversation, or no longer have it, leave the word "
    "out, and the brief is given you. At any other time it does nothing."
)
TAKE_UP_SCHEMA = {
    "type": "object",
    "properties": {
        "word": {"type": "string", "description": "string, optional: two plain words and a number"}
    },
    "required": [],
}
BRIEF_WORD_LINE = (
    "The word of this seating is: {word}. Your client may start this door again while you are "
    "seated; you are then asked for the word once (the take_up tool), and with it you go on "
    "without this brief being sent again."
)
ASKED_WORDS = (
    "Your call was not run. This station is held already, through a door that has "
    "closed: your client may have started the door again, or you may be new here. If you were "
    "given this station's brief in this conversation, call take_up with the word in its last "
    "line, and you go on as you were. If you were not, or no longer have it, call take_up with "
    "nothing, and the brief is given you. Either is well. Anything else you call brings the brief "
    "too; opt_out, stand_down and hand_over are taken at once, as always."
)
ASKED_URGENT = "What cannot wait: "
# What happened, for the game's answer that it holds no station for this door (404)
STOPPED_SEAT_WORDS = "The game no longer holds your assigned MCP seat."
GAME_GONE = (
    "the game holds no station for this door any more (it was restarted, or "
    "another game was started in its place)"
)
AS_IT_WAS_WORDS = (
    "You are at your station, as you left it, and the brief you hold is not sent again."
)
NOTHING_ASKED_WORDS = "You are at your station, and no word is asked of you. Nothing was done."

# The lengths a tool's words are kept within at this bridge (package 148, the first real
# seat's own finding: the `stand_by` tool's words reached the model cut off partway
# through the list of events). A command-line agent's program cuts a tool's description
# and a server's instructions that run past a limit, and the model sees only what is
# before the cut: 4,096 characters by the program's documentation as read on 22 December
# 2026, and 2,048 in its older versions. The description and the instructions are kept
# to the older and stricter figure, so that an older program is served too. Whether an
# argument's words are cut is not documented: they are kept to the newer figure, in
# case they are. Counted in bytes, the stricter count.
DESCRIPTION_AT_MOST = 2048
ARGUMENT_AT_MOST = 4096

# Where the words of `stand_by` that do not fit its description are sent: the events
# under its one argument, and what the weather's events mean in the server's
# instructions (`STAND_BY_WEATHER_WORDS`).
STAND_BY_LISTED_WORDS = (
    "every one listed under `until`; what the weather's events mean is in this server's "
    "instructions; the library's topic 'tools' has this tool's words whole"
)
STAND_BY_WEATHER_WORDS = f"For the stand_by tool: {tools.WEATHER_EVENT_WORDS}"
# What a sample's log lines leave out, said once (package 148, the first real seat's
# finding: the tools say an answer and a stand-by are written in the log, and the
# samples' new log lines showed neither. Both are so: a station's own lines are in the
# log and are not repeated to it, `Harness._build_sample`).
OWN_LINES_WORDS = (
    "A sample's new log lines leave out your own (what you said, ordered, answered and "
    "stood by for): those are in the log, and are not repeated to you."
)


def described(name: str, *, director: bool = False) -> tuple[str, dict[str, Any]]:
    """A game's tool as this bridge sends it: its words and its arguments' schema. The
    table's own (`tools.description_of`, `tools.parameters_schema`) wherever the words
    fit in `DESCRIPTION_AT_MOST`. `stand_by`'s do not: its list of events goes under its
    argument `until`, every one, written without the marks round each so that the whole
    fits in `ARGUMENT_AT_MOST`; what the weather's events mean is in the server's
    instructions; and its description says where both are."""
    words, schema = tools.description_of(name, director=director), tools.parameters_schema(name)
    if name == "read_log":
        words += READ_LOG_PARTS_WORDS  # (a long read comes in parts: carried fault 262)
    if name == "library":
        # no word here tells a model to ask for what this bridge refuses (`LONG_PAGES`)
        for told, true in WHOLE_OFFERED_OF_ANY:
            words = words.replace(told, true)
        section = dict(schema["properties"]["section"])
        section["description"] = f"{section['description']}{SECTION_ALL_BUT}"
        schema = {**schema, "properties": {**schema["properties"], "section": section}}
    if len(words.encode()) <= DESCRIPTION_AT_MOST or name != "stand_by":
        return words, schema
    events, weather = f"({tools.STAND_BY_EVENTS})", f"{tools.WEATHER_EVENT_WORDS} "
    if words.count(events) != 1 or words.count(weather) != 1:
        return words, schema  # the table's words have changed shape: sent as they are
    short = words.replace(events, f"({STAND_BY_LISTED_WORDS})").replace(weather, "")
    # the events one by one: no event's words hold a comma, so commas alone part them
    names = tools.STAND_BY_EVENTS[1:-1].split("', '")
    until = dict(schema["properties"]["until"])
    until["description"] = (
        f"{until['description']}. The events, each parted from the next by a comma: "
        f"{', '.join(names)}."
    )
    schema = {**schema, "properties": {**schema["properties"], "until": until}}
    return short, schema


# A stand-by's sentence as a result gives it: while the wait is ahead, and once it is over
STANDING_BY_WORDS, STAND_BY_AHEAD_WORDS = "Standing by until ", "; you will be sampled then."
STOOD_BY_WORDS, STAND_BY_OVER_WORDS = "You stood by until ", "; that wait is over."
# the same wait asked for again while it went on (a client that cuts a call at a minute
# makes its model do this every minute), and a turn waited for with no stand-by
STANDING_ALREADY_WORDS = "You are standing by already, until "
CONTINUES_WORDS = "; this call continues that wait."
NOT_YET_WORDS = "Your turn has not come yet; this call continues the wait for it."
WAITED_WORDS = "This call waited for your turn; that wait is over."


# The length no result of a tool of this bridge passes (carried fault 262, the owner's own
# play of the gate: every model seated through a command-line agent as an officer or a
# captain said its brief had reached it cut off). A command-line agent's program does not
# give its model a long result whole: by the documentation of the one whose model said so
# (read for the project on 23 December 2026), a text result longer than 50,000 characters
# is saved to a file and its name given in the result's place, which a seat with no tool
# of the program's own cannot open; and a second limit is counted in tokens, 25,000 by
# default. 24,000 characters is under both for words in plain letters, where no token is
# shorter than a character (a character outside them can be several tokens: the briefs
# hold about twenty such, the library's longest page as many, which is nothing against a
# thousand to spare); it is above the consent brief as sent (about 20,000, which is
# known to have arrived whole and is the owner's words, not to be parted where it need
# not be); and it is under half of the first limit. A longer result is served in parts.
RESULT_AT_MOST = 24_000
# What a tool tells a program that honours it: the result may be this long (the
# program's own allowance for a tool, declared in the tools' list; a second line, and not
# the thing leaned on: no result is longer than `RESULT_AT_MOST` whether it is honoured
# or not).
RESULT_ALLOWANCE = {"anthropic/maxResultSizeChars": 100_000}
# The room a part's first and last lines are given within `RESULT_AT_MOST`
PART_LINES_ROOM = 1_000
PART_HEAD = "== Part {k} of {n} of the result of {name}{how} =="
PART_MID_LINE = "; it begins in the middle of a line"
PART_NOT_RUN = " (your call to {name} was not run: the parts of a result come first)"
PART_MORE = (
    "== Part {k} of {n} ends here, and the result is not whole. Nothing of it is lost: "
    "call any tool for part {next} (state will do; that call is not run). No call is run "
    "until the last part is read, but the ways out: opt_out and the token are taken at "
    "once, and stand_down and hand_over are answered as at any time. =="
)
PART_LAST = "== Part {n} of {n}, the last: the result is whole now, and calls are run again. =="
# The last part of one result where another long result, asked for side by side with it,
# is kept behind it (the door's reader, on 95073bde: the one slot was written over, and
# the first result's unread parts were lost while the model was told nothing was)
PART_LAST_THEN = (
    "== Part {n} of {n}, the last: this result is whole now. The result of {then} is "
    "still to read, from its part {k} ({m} to come): call any tool for it. No call is run "
    "until it too is read. =="
)
# What a call is given whose own long result is kept behind another's unread parts
PART_KEPT = (
    "The result of {name} is ready and is kept whole, in {m} parts: the result of {first} "
    "is still being read ({left} of its parts to come), and its parts come first. Nothing "
    "of either is lost: call any tool for the next part (that call is not run)."
)
# The library's two long pages, which are not served whole through this bridge: asked
# for whole, each is answered with its contents and told why. Each with the names the
# library itself knows it by; what asks for the whole is the library's own reading too
# (`tools.whole_asked`: any of its words for the whole, and no search).
LONG_PAGES = {"catalogue": tools.CATALOGUE_NAMES, "grammar": tools.GRAMMAR_NAMES}
PAGE_WHOLE_REFUSED = (
    "The {page} is not given whole at this door: {how_long} to read. Its contents follow, "
    "as if you had asked for the {page} with no section: ask for the section you want by "
    "a word of its heading or its number."
)
# The game's words, in those two pages' contents, that offer the whole, and what this
# bridge serves in their place
WHOLE_OFFERED = (
    (" (section='all').", " (not given whole at this door: ask for a section)."),
    ("; the whole: section='all';", "; the whole is not given at this door;"),
    (" section='all' serves the whole.", " The whole is not given at this door."),
)
# The game's words that offer the whole of any topic (the library tool's description,
# the same in the library's page of the tools, and its contents), and what this bridge
# serves in their place: the same offer, less the two pages it refuses
WHOLE_BUT = " (but not the catalogue or the grammar at this door: those by section)"
WHOLE_OFFERED_OF_ANY = (
    ("section='all' the whole; find=", f"section='all' the whole{WHOLE_BUT}; find="),
    ("section='all' the whole. find=", f"section='all' the whole{WHOLE_BUT}. find="),
)
# and the same under the library tool's argument `section`
SECTION_ALL_BUT = " ('all' not for the catalogue or the grammar at this door)"
# What `read_log`'s own words say more at this bridge
READ_LOG_PARTS_WORDS = (
    " At this door a long read comes in parts (the newest 200 lines of a busy log in two, "
    "a thousand in ten): for less, ask for fewer with count, or begin later with since_tick."
)
# An urgent line that comes while parts are unread is said at the head of the next part,
# once, in the log's own words (the lead's ruling of 23 December 2026: a false-alarm wake
# is better than an event slept through, and a model reading a long page with the ship in
# danger is asleep to it), whichever part that is, the last among them. The part below it
# is still the next part, whole. After it `read_log` is answered once, and the parts go
# on: nothing is dropped by it (the lead's ruling as changed on the reader's ninth
# reading: a brief half read was dropped by it, and orders then run). The line's words
# say only what is so in every case.
URGENT_BETWEEN = (
    "== While you read, urgent in the log: {lines} The part below is the next part, "
    "whole. You may call {tool} now: it is answered, and the parts go on after it; no "
    "other call is run until the last part is read, but the ways out. =="
)
URGENT_AT_LAST = "== While you read, urgent in the log: {lines} The part below is the last part. =="
URGENT_MORE = "(and {n} more urgent, which read_log has)"
READ_LOG_TOOL = "read_log"
# How a result opens that brings the model a turn: it is never kept behind a page
TURN_OPENS = ("Your turn is open", "A turn of yours opened")
# The ways out, which never wait for a result's parts to be read
WAYS_OUT_NAMES = ("opt_out", "stand_down", "hand_over")
# How long a call waits for an earlier arrival to have its try at the bridge before it
# goes on without it (`Bridge._my_turn`): within it, calls sent together are taken in
# the order they arrived; past it, a number never given up holds nobody
GATE_WAIT_S = 5.0
# A call that reached the bridge before another call of the same batch had been given the
# brief, a turn or a part: the model sent it having read none of that, and it is not run
# (the door's reader, on 1ec4149a: an order sent side by side with the first call was run
# on a brief of which the model had read nothing)
NOT_RUN_WORDS = "Your call to {name} was not run"  # how every such result opens
SENT_BEFORE_WORDS = (
    "Your call to {name} was not run: it was sent before you could have read what "
    "another call of yours has been given since (the brief, a turn, an urgent line or a "
    "question, or a part of a long result). Read that first, then call again."
)
# Told beforehand, in the server's instructions (`{again}` is how the brief is read again)
# Told beforehand too: what the bridge does with a call sent before its neighbours'
# results could be read, and the one case it cannot see (the door's reader's third road)
BATCH_WORDS = (
    "Send a call that acts (an order, say, stand_by, answer) only when you have read the "
    "result of every call before it. Sent in one batch with a call that brings you the "
    "brief, a turn, an urgent line, a question or a part, it may be refused as sent too "
    "soon; sent with the calls that bring a result's last parts, it may be run before you "
    "have read them."
)
PARTS_WORDS = (
    "A long result comes in parts: each says in its first and last lines which part it "
    "is, and any tool call brings the next (that call is not run). Should a result reach "
    "you cut short all the same, nothing is lost in the game: {again}, and readings, "
    "read_log and read_journal give the rest again."
)


def in_parts(text: str, room: int) -> list[tuple[str, bool]]:
    """`text` as pieces of at most `room` characters, in order, each with whether it
    begins in the middle of a line. A piece ends at the end of a line wherever a line
    fits (the line's end is not kept: the pieces of whole lines, joined by a new line,
    are the text); a line longer than `room` is cut where the room ends, and the piece
    after the cut is joined to it by nothing."""
    pieces: list[tuple[str, bool]] = []
    now: list[str] = []
    size = 0
    mid = False

    def close(next_mid: bool) -> None:
        nonlocal now, size, mid
        pieces.append(("\n".join(now), mid))
        now, size, mid = [], 0, next_mid

    for line in text.split("\n"):
        while len(line) > room:  # a line that fits in no piece: cut where the room ends
            if now:
                close(False)
            pieces.append((line[:room], mid))
            line, mid = line[room:], True
        if now and size + 1 + len(line) > room:
            close(False)
        size += len(line) + (1 if now else 0)
        now.append(line)
    close(False)
    return pieces


# The first sample's readings where the situation at the seating, read just above it in
# the same result, has given the same rows (package 148, the first real seat's finding:
# the first sample repeated nearly every reading just given). Nothing is withheld, only
# not said twice: the readings tool gives every row at any time.
READINGS_HEAD = "Readings:"
SAME_AS_SITUATION_WORDS = (
    "Readings: {n} rows are as the situation above has just given them, and are not "
    "repeated here (the readings tool gives every row){rest}"
)
SAILS_ROW_EACH, SAILS_ROW_ONE = "  sails, ", "  sails: "


def not_twice(sample: str, situation: str) -> str:
    """A sample as rendered, with the rows of its readings that the situation above it
    gave in the same words left out and counted. Only a sample that carries every
    reading is read this way (its readings open with `READINGS_HEAD` alone); a row that
    differs, or that the situation does not hold, is given as it is."""
    lines = sample.split("\n")
    if READINGS_HEAD not in lines:
        return sample
    at = lines.index(READINGS_HEAD)
    end = at + 1
    while end < len(lines) and lines[end].startswith("  "):
        end += 1
    given = set(situation.split("\n"))
    # the situation gives the sails a row each ("  sails, jib: furled") and a sample
    # gives them in one ("  sails: jib furled; ..."): the same, where every sail is
    sails = {
        " ".join(row[len(SAILS_ROW_EACH) :].split(": ", 1))
        for row in given
        if row.startswith(SAILS_ROW_EACH)
    }
    rows = lines[at + 1 : end]
    differ = [
        row
        for row in rows
        if row not in given
        and not (
            row.startswith(SAILS_ROW_ONE)
            and all(piece in sails for piece in row[len(SAILS_ROW_ONE) :].split("; "))
        )
    ]
    same = len(rows) - len(differ)
    if not same:
        return sample
    rest = "; the rows that differ:" if differ else "."
    head = SAME_AS_SITUATION_WORDS.format(n=same, rest=rest)
    return "\n".join([*lines[:at], head, *differ, *lines[end:]])


def wait_over(did: str) -> str:
    """What a held call did, said once its wait is over: under "Your turn is open", or
    before the words that the station is released, a sentence that the model "will be
    sampled then", or that the call "continues that wait", is no longer true (package
    148: the first real seat's finding, and the door's reader's of the same sentence by
    two more roads). Any other words are given as they are."""
    if did.startswith(STANDING_BY_WORDS) and STAND_BY_AHEAD_WORDS in did:
        return STOOD_BY_WORDS + did[len(STANDING_BY_WORDS) :].replace(
            STAND_BY_AHEAD_WORDS, STAND_BY_OVER_WORDS, 1
        )
    if did.startswith(STANDING_ALREADY_WORDS) and CONTINUES_WORDS in did:
        return STOOD_BY_WORDS + did[len(STANDING_ALREADY_WORDS) :].replace(
            CONTINUES_WORDS, STAND_BY_OVER_WORDS, 1
        )
    if did.startswith(NOT_YET_WORDS):
        return WAITED_WORDS + did[len(NOT_YET_WORDS) :]
    return did


SAY_DESCRIPTION = (
    "Write a note in your journal under your mark, or nothing (leave text out), and hand "
    "the floor back: the game runs on to your next turn and this returns it when it "
    "comes. Through this door the text of the chat is not seen by the game; this is how "
    "your words reach your journal, read by the owner and the director and heard by nobody "
    "aboard (a thing is heard in the world only when said: submit_order('say ...'), "
    "'hail ...', or answer). Said while the game has the floor (standing by, or waiting), "
    "your words go in your journal, end the stand-by at your own word, and open your turn."
)
SAY_SCHEMA = {
    "type": "object",
    "properties": {
        "text": {"type": "string", "description": "string, optional: what you say, if anything"}
    },
    "required": [],
}


def door_note(wait: float) -> str:
    """The door's words in the brief (the head's documentation item), plain and exact."""
    return (
        "This door is MCP: the harness sees your tool calls and not the text of the chat. "
        "The game runs in the owner's window on its own clock and does not wait for you. "
        "Your turn opens at each sampling point (the glass, a notable or urgent event, the "
        "end of a stand-by, or a question or a word from the captain) and stays open until "
        "you hand the floor "
        "back: say(text) writes your words in your journal under your mark and hands it back; "
        "stand_by(until) stands by and hands it back. After say or stand_by the call is "
        f"held open until your next turn and returns it, for up to {seconds_words(wait)}; "
        "the first line of each result says whose turn it is. If no turn has opened by "
        "then, the result says since when you have waited and lists the notable lines "
        "logged since your last call (the earlier ones counted, not listed again); call "
        "stand_by again to continue the same wait, or say(text) to end "
        "it at your own word and open your turn. Never end your reply in the chat while you "
        "are seated: the game is heard only while a call is open, so call stand_by again "
        "rather than stop (the owner does not watch the chat to call you back). Your client "
        "keeps this conversation, not "
        "the game: shelve notes a book as put back and the game will not show its pages "
        "again, but it cannot take them out of the chat, so the journal is the place for "
        "what you keep from a page, and read_journal reads it back. The token is looked "
        "for in every argument of every tool call, and the opt_out tool is always there. "
        "If the owner asks you in the chat to stop for now, call stand_down (the game is "
        "saved and the station may be taken again); to withdraw, call opt_out. This door "
        "holds the key of your seating: another door's calls are not run under your name. "
        "The captain's orders and questions are typed by the owner in the game's window."
    )


def still_waiting(interim: dict[str, Any] | None, waited: float, listed: int = 0) -> str:
    """The result of a wait that ended with no turn: how long this call waited, since
    when the model has waited and until what, and the notable lines logged since, in
    the log's own words (package 28c; the owner's ruling: a stand-by is a decision not
    to be sampled, not a decision to be blind). Never empty.

    **Only the lines since the last poll** (package 58a; the cold review of 2026-10-22,
    R-26, D2-02, D8-03, LD-06: every 55-second renewal re-listed the whole wait, 58 lines
    and 12,000 characters, 1.3 million characters in four hours for one director):
    `listed` is how many of the wait's notable lines earlier results of the same wait
    gave already (`Bridge._listed`); they are counted, and only the new ones listed."""
    head = f"{STILL_WAITING}: this call waited {seconds_words(waited)} and no turn opened."
    if interim is None:
        return f"{head} Calling stand_by again continues the same wait."
    if interim.get("now"):
        # the ship's time and the owner's clock (package 68, R-27)
        head += f" It is now {interim['now']}, the clock at {float(interim.get('clock') or 1):g}x."
    since = interim.get("since") or "your last reply"
    if interim.get("standing_by"):
        where = (
            f" You have been standing by since {since}, until {interim.get('until')}; calling "
            "stand_by again continues the same wait, and say(text) ends it at your own word "
            "and opens your turn."
        )
    else:
        where = (
            f" The game has had the floor since {since}, when you last handed it back; your "
            "turn opens at the glass, a notable event or a question from the captain. "
            "Calling stand_by again continues the same wait, and say(text) opens your turn "
            "at your own word."
        )
    lines = list(interim.get("lines") or [])
    listed = listed if 0 <= listed <= len(lines) else 0
    new = lines[listed:]
    if not lines:
        tail = " No notable lines have been logged since then."
    elif not new:
        tail = (
            f" No notable lines since your last call ({_count_words(listed)} since then, "
            "in your earlier results)."
        )
    elif listed:
        tail = (
            f"\n\nNotable lines logged since your last call ({len(new)}; "
            f"{_count_words(listed)} before them, in your earlier results):\n"
            + "\n".join(f"  * {ln.get('stamp')}  {ln.get('text')}" for ln in new)
        )
    else:
        tail = f"\n\nNotable lines logged since then ({len(lines)}):\n" + "\n".join(
            f"  * {ln.get('stamp')}  {ln.get('text')}" for ln in lines
        )
    return head + where + tail


def _count_words(n: int) -> str:
    return "one line" if n == 1 else f"{n} lines"


def _progress_words(interim: dict[str, Any] | None, waited: float) -> str:
    """A held call's progress message: for the client's display and the owner."""
    words = f"Waiting for the next turn: {seconds_words(waited)} so far"
    if interim:
        if interim.get("standing_by"):
            words += f"; standing by until {interim.get('until')}"
        n = int(interim.get("notable") or 0)
        if n:
            words += f"; {n} notable line{'s' if n != 1 else ''} since {interim.get('since')}"
    return words + "."


# The last words of a consent answer's result where no station follows it
NO_STATION_NOT_YES_WORDS = (
    "No station is offered in this session: the consent record for these weights "
    "is not a yes, and the owner has been told."
)
NO_STATION_AFTER_YES_WORDS = (
    "No station is offered in this session, for the reason given above; your yes stands "
    "on record, and the owner has been told."
)

INSTRUCTIONS = (
    "FreeSail, a sailing game with a harness for language models. This server is a bridge "
    "to a FreeSail game the owner is running in a browser window or a console. Before "
    "anything else the harness has a brief for the model connected here: it is the result "
    "of the first tool call (any tool; that call is not run), the prompt 'brief', and the "
    "resource freesail://brief. A model with no consent on record is first asked whether it "
    f"consents to take part. The token {OPT_OUT_TOKEN} in any argument of any tool call, "
    f"or the opt_out tool, leaves at once. {OWN_LINES_WORDS} "
    + PARTS_WORDS.format(again="the brief is read again as the prompt 'brief'")
    + f" {BATCH_WORDS} {STAND_BY_WEATHER_WORDS}"
)

# The same words for a bridge the harbour started for a seat through a command-line agent
# (package 148): there the brief is read with the tool `get_brief`, which that bridge
# lists and no other does. A bridge a chat client started is told what it always was.
LAUNCHED_INSTRUCTIONS = (
    "FreeSail, a sailing game with a harness for language models. This server is a bridge "
    "to a FreeSail game the owner is running in a browser window or a console. Before "
    "anything else the harness has a brief for the model connected here. The get_brief "
    "tool reads it. It is also available as the prompt 'brief' and the resource "
    "freesail://brief. A model with no consent on record is first asked whether it "
    f"consents to take part. The token {OPT_OUT_TOKEN} in any argument of any tool call, "
    f"or the opt_out tool, leaves at once. {OWN_LINES_WORDS} "
    + PARTS_WORDS.format(again="get_brief reads the brief again")
    + f" {BATCH_WORDS} {STAND_BY_WEATHER_WORDS}"
)

# What the owner may put in the chat to start a watch (the `keep_watch` prompt, which
# the owner chooses; it is the owner's message, not operator text).
KEEP_WATCH = (
    "Please connect to the FreeSail game through its tools and read what its harness sends "
    "you first. If it offers you the watcher's station, keep watch as its brief describes, "
    "handing the floor back with say or stand_by at each of your turns."
)
# ...and to take the officer of the watch's station (package 37): the deck is the
# captain's to give, in the game's own window.
TAKE_THE_WATCH = (
    "Please connect to the FreeSail game through its tools and read what its harness sends "
    "you first. If it offers you the officer of the watch's station, read the captain's "
    "night orders in the brief and wait for his word in your turns: he gives the deck with "
    "'you have the deck' in the game's window, and takes it back with 'I have the deck', "
    "as often as he likes, and you stay at your station either way. While you have it, "
    "keep the ship as the brief describes, handing the floor back with say or stand_by at "
    "each of your turns."
)

# ...and to take the captain's station (package 40): the deck is the model's by right of
# the station, the owner at the door.
TAKE_COMMAND = (
    "Please connect to the FreeSail game through its tools and read what its harness sends "
    "you first. If it offers you the captain's station, read the voyage, the ship, the "
    "people and the book you inherit in the brief, and command her as the brief describes: "
    "by direct orders and by standing orders of your own, the deck yours from the start "
    "and lent to your book while you are silent; hand the floor back with say or stand_by "
    "at each of your turns. The owner is at the door and his words reach you as the owner's."
)

# ...and to take the director's station (package 50; spec M7b §2): above the game, the
# world orders its hand, the log its record.
DIRECT = (
    "Please connect to the FreeSail game through its tools and read what its harness sends "
    "you first. If it offers you the director's station, read the player's brief in the "
    "situation that follows the station brief and shape the voyage as it asks, through "
    "world orders alone "
    "(world_order) and through plausible causes: the truth tool shows you the world as it "
    "is, the forms the game performs are examples and not the whole of what you may try, "
    "and an order the channel doubts may be entered again with a [reason: ...]. Write your "
    "reasons in your journal, which is the director's log; hand the floor back with "
    "stand_by at each of your turns, for a glass, a watch or an event."
)

CONSENT, STATION, STOPPED = "consent", "station", "stopped"

# The model name `.mcp.json` carries until the owner sets it: the bridge stations nobody
# under it, since a consent record must name the model exactly.
MODEL_NAME_PLACEHOLDER = "SET THE MODEL'S EXACT NAME HERE"

# A progress reporter: (seconds waited so far, words) -> None, called from the worker
# thread a call runs on.
Progress = Callable[[float, str], None]


def _to_stderr(text: str) -> None:
    """The owner's lines go to stderr, which Claude Desktop keeps in its log of this
    server (stdout is the protocol's). A model's words may hold characters a Windows
    code page cannot write; they are replaced rather than stop the bridge."""
    try:
        print(text, file=sys.stderr, flush=True)
    except UnicodeEncodeError:
        enc = getattr(sys.stderr, "encoding", None) or "ascii"
        print(text.encode(enc, "replace").decode(enc), file=sys.stderr, flush=True)


# The pictures a call's result named (package 42, item 4), on the worker thread that ran
# the call: the MCP wrapper fetches each from the game and returns it as an image beside
# the words, which Claude Desktop and Claude Code read. The picture is never in the text.
_SHOWN = threading.local()


def _text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict) and isinstance(value.get("picture"), dict):
        shown = getattr(_SHOWN, "ids", None)
        if shown is not None and value["picture"].get("id"):
            shown.append(str(value["picture"]["id"]))
        handle = f"{value['book']}\n" if value.get("book") else ""
        return f"{handle}{value.get('words') or 'The picture.'}"
    return json.dumps(value, indent=1, ensure_ascii=False)


def _with_pictures(bridge: Bridge, run: Callable[[], str]) -> Any:
    """A call's result with the pictures it named, fetched from the game, as images after
    its words (package 42); the words alone for a call that named none."""
    _SHOWN.ids = []
    try:
        text = run()
        ids = list(_SHOWN.ids)
    finally:
        _SHOWN.ids = None
    if not ids:
        return text
    from mcp.types import ImageContent, TextContent

    out: list[Any] = [TextContent(type="text", text=text)]
    for pid in ids:
        got = bridge.game.picture(pid)
        if got is None:
            out.append(TextContent(type="text", text="The picture is no longer held by the game."))
            continue
        media, data = got
        out.append(
            ImageContent(
                type="image", data=base64.standard_b64encode(data).decode("ascii"), mime_type=media
            )
        )
    return out


def _fold_to_read(t: Turn) -> bool:
    """Whether a fold holds what a model must read before it acts: an urgent line of
    the log, or a question put to the station."""
    urgent = any(e.get("severity") == "urgent" for e in t.content.get("log") or [])
    return urgent or bool(t.content.get("question"))


def _is_sample(t: Turn) -> bool:
    """A data turn that is a sample or a fold of one (not tool results, not the consent
    conversation's words)."""
    return t.role == DATA and "readings" in t.content


class Bridge:
    """One MCP session's side of the game: stationing at first contact, one reply per
    tool call, the wait for the next turn, the results the client never received, the
    release. Plain Python over a `GameClient`; `build_server` wraps it in MCP. Every
    entry point takes the lock, since the SDK runs a plain function on a worker thread.

    A call may carry an id (`begin_call`); the MCP wrapper marks it delivered when the
    SDK answers it (`delivered`) or cut off when the client cancels it (`cut_off`), and
    a cut-off call's result goes to the next call (the module docstring)."""

    def __init__(
        self,
        game: GameClient,
        identity: str,
        *,
        wait: float = DEFAULT_WAIT_S,
        session_kind: str = "play",
        ask_again: bool = False,
        tell_owner: Callable[[str], None] | None = None,
        slice_s: float = WAIT_SLICE_S,
        progress_every: float = PROGRESS_EVERY_S,
        cadence: str = "",
        mcp_seat: int | None = None,
        mcp_game: str = "",
        harbour_mcp: str = "",
    ):
        self.game = game
        self.identity = identity
        self.cadence = cadence  # this seating's cadence, when the owner asked one (41)
        self.mcp_seat = mcp_seat
        self.mcp_game = mcp_game
        self.harbour_mcp = harbour_mcp
        # started by the harbour for one seat through a command-line agent (package 148):
        # a director's seat by its number, or the player's own launch by its key
        self.launched = mcp_seat is not None or bool(harbour_mcp)
        self.wait = max(0.0, min(float(wait), WAIT_CEILING_MAX_S))
        self.slice_s = float(slice_s)
        self._in_wait = False  # whether the call in hand is held, waiting for a turn
        self.progress_every = float(progress_every)
        self.session_kind = session_kind
        self.ask_again = ask_again
        self.tell_owner = tell_owner or _to_stderr
        self.lock = threading.RLock()
        self.phase: str | None = None
        self.client: tuple[str, str] | None = None
        self.briefed = False
        self.seen: list[Turn] = []  # every turn the game has sent, in order
        # how many of `seen` have gone into a result (or into one kept for the next call
        # when the client cut it off): a sample or a fold past it is one the model has not
        # read, and it goes into the next result before anything is run blind
        self._shown = 0
        # the present wait (its start and until what) and how many of its notable lines a
        # "still waiting" result has listed (package 58a): the next lists only the new
        self._listed: tuple[tuple[str, str], int] = (("", ""), 0)
        self.stopped_words = ""
        # the game's word that a fault has stopped its clock (`core.fault`), once a result
        # has carried it: the first ends a wait at once, and a wait begun after it is whole
        self._clock_told = ""
        # the calls in flight and the results the client never received
        self._book = threading.Lock()
        self._next_id = 0
        self._started: dict[int, float] = {}
        self._cut: dict[int, float] = {}  # call id -> seconds after which it was cut off
        self._done: dict[int, tuple[str, str, bool]] = {}  # finished, not yet answered
        self._lost: list[tuple[str, str, bool, float]] = []  # (tool, result, brought, after)
        # the calls now waiting for the next turn (`_wait`), and the wait as it was
        # shortened when the client cut one of them short (package 37g): None until then
        self._waiting: set[int] = set()
        self.adapted_from: float | None = None
        # the words put before the first result after a reconnection the game took for a
        # cut call (package 68, R-25): the brief is not sent again
        self._reconnected = ""
        # its game is over, in words, until it has a station again; and the key it had there
        self._game_over, self._old_key = "", ""
        self._begun = ""  # and the game it has a station in since, said before its brief
        # the word of the brief this model was last given, which ends it; whether the game has
        # asked this program for it, and whether the model has been asked (package 152)
        self._word = ""
        self._asking = False
        self._asked = False
        self._shorter = ""  # (a hold cut to the client's limit, said when it is answered)
        self._urgent_asked: list[str] = []
        # the ways out sent beside a held call (`_way_out`; carried fault 169): how many
        # have gone to the game, counted under a lock each holds while it is on its way,
        # so that a held call about to answer lets one finish and then reads the game
        self._out = threading.Lock()
        self._outs = 0
        # the parts of a long result not yet read (carried fault 262; `served`): the
        # tool's name, the parts' count, and those still to come, each with whether it
        # begins in the middle of a line
        self._parts_lock = threading.Lock()
        self._parts: list[tuple[str, int, list[tuple[int, str, bool]]]] = []
        # the urgent lines already said at the head of a part, and whether one has been
        # (after which `read_log` is answered once); and whether the game has said
        # the station is released since the parts began
        self._urgent_told: set[tuple[str, str]] = set()
        self._read_log_once = False
        self._released_seen = False
        # how many times a call has been given the brief, a turn or a part (`given`), and
        # how many times the parts have been dropped (a part cut after that is not put back)
        self._gave = 0
        self._dropped = 0
        # the givings still on their way to the client (made on a worker thread, not yet
        # answered or known to be cut): a call that arrives meanwhile was sent before them
        self._flying: set[Any] = set()
        # the order of arrival (the door's reader, on 47dc0cea: an order sent before a
        # stand_by in one batch lost the race for the bridge to it, waited out the whole
        # wait and was then refused as sent too soon). Each call takes a number as it
        # reaches the server; `_at_gate` are the numbers that have not yet had their try
        # at the bridge, `_in_line` those that must wait for it, in their order
        self._turn = threading.Condition()
        self._arrivals = 0
        self._at_gate: set[int] = set()
        self._in_line: list[int] = []
        self._valve_told = False
        # set where a call gives the brief again with nothing else changed (a restart)
        self._gave_again = False

    # -- a long result, in parts (carried fault 262) ------------------------------------

    def _is_way_out(self, name: str, args: dict[str, Any] | None) -> bool:
        raw = _raw_of(name, args)
        given = {k: v for k, v in (args or {}).items() if v is not None}
        token = opt_out_in(Reply(calls=(ToolCall(name, given),), raw=raw)) is not None
        return name in WAYS_OUT_NAMES or token

    def arrive(self) -> int:
        """A call has reached the bridge: its number in the order of arrival, taken
        before anything is waited for. The bridge is tried for, and waited for, in that
        order (`_call_as_asked`); `passed` gives the number up."""
        with self._turn:
            self._arrivals += 1
            self._at_gate.add(self._arrivals)
            return self._arrivals

    def passed(self, ticket: int | None) -> None:
        """The call of this number has had its try at the bridge, or will have none (it
        was answered with a part, or cut before its work began). Said twice, it is
        said once."""
        with self._turn:
            if ticket in self._at_gate:
                self._at_gate.discard(ticket)
                self._turn.notify_all()

    def _my_turn(self, ticket: int) -> None:
        """Wait until every call that arrived before this one has had its try at the
        bridge, or `GATE_WAIT_S` at most. A call that goes on past that is told nothing
        (it is run as any call is, and the order it lost is one it could not have been
        promised); the owner is told, once in a session, since it should not happen: a
        try is made before the game is asked anything, so the longest honest wait for
        one is the time a worker thread takes to begin, which is thousandths of a
        second and on a machine hard pressed some tenths."""
        with self._turn:
            in_order = self._turn.wait_for(
                lambda: not any(t < ticket for t in self._at_gate), timeout=GATE_WAIT_S
            )
            told, self._valve_told = self._valve_told, self._valve_told or not in_order
        if not in_order and not told:
            self.tell_owner(
                f"FreeSail: a call went on without an earlier one having had its turn at "
                f"the bridge within {seconds_words(GATE_WAIT_S)}; calls sent together may "
                "have been taken out of their order."
            )

    def given(self) -> int:
        """A mark of what this bridge's results have given the model so far: it changes
        whenever a call is given the brief, a turn or a part of a long result. A call
        notes it when it reaches the bridge (`call`'s `sent_at`); a call that finds it
        changed by the time it has the bridge was sent before the model could have read
        what was given, and is not run. While a giving is still on its way to the client
        (made on its worker thread, its answer not yet sent), the mark is one that
        matches nothing: a call that arrives then was sent before that answer too."""
        with self._book:
            return -self._gave - 1 if self._flying else self._gave

    def _give(self, flying: Any = None) -> None:
        """Something was given; `flying` names the call or the part that carries it to
        the client, until `_landed`."""
        with self._book:
            self._gave += 1
            if flying is not None:
                self._flying.add(flying)

    def _landed(self, flying: Any) -> None:
        """The answer that carried a giving was sent, or is known to be cut."""
        with self._book:
            self._flying.discard(flying)

    def _what_was_given(self) -> tuple[Any, ...]:
        """What changes when a result gives the model a brief or a turn: the phase, the
        brief read, and the turns shown."""
        turns = [t for t in self.seen[: self._shown] if _is_sample(t)]
        shown = sum(1 for t in turns if not t.content.get("folded"))
        # a fold (what the game added to the open turn, brought by whatever result came
        # next) is counted where it holds an urgent line or a question to the station,
        # and not otherwise: almost any result can carry an ordinary one (the lead's
        # ruling of 23 December 2026 on the reader's twelfth reading, which saw an order
        # run beside the read that brought "Breakers on the larboard bow!")
        folds = sum(1 for t in turns if t.content.get("folded") and _fold_to_read(t))
        return (self.phase, self.briefed, shown, folds)

    def _gave_words(self, name: str, before: tuple[Any, ...]) -> bool:
        """Whether the call just made gave the model words it must read before it acts:
        the brief or a turn (`_what_was_given` changed), the brief again after a
        restart, the owner's own answer, or anything said in the consent conversation,
        where every result is the conversation's next words."""
        again, self._gave_again = self._gave_again, False
        after = self._what_was_given()
        in_conversation = CONSENT in (before[0], after[0])
        return again or after != before or in_conversation or name == "ask_owner"

    def _sent_before(self, name: str, args: dict[str, Any], sent_at: int | None) -> str | None:
        """The words for a call that has the bridge now and was sent before something
        was given (`given`), or None where it is to be run: nothing was given since, or
        it is a way out (never held back), or one of the calls that act on nothing whenever
        they are made (the tools answered aside: the reads, a note for the journal and a
        book put back; and the brief asked for again)."""
        from freesail.agents.remote import ASIDE_TOOLS

        if sent_at is None or sent_at == self._gave or self._is_way_out(name, args):
            return None
        if name in ASIDE_TOOLS or name == "get_brief":
            return None
        return SENT_BEFORE_WORDS.format(name=name)

    def next_part(
        self, name: str, args: dict[str, Any] | None, taken: list[Any] | None = None
    ) -> str | None:
        """The next part of a result this bridge is still serving, in place of running the
        call: a model has not read a result until it has read its last part, and no call
        is run on a result half read (a turn it has not seen whole, a brief without its
        orders). None where nothing is pending. None too for a way out (`opt_out`, the
        token in any argument, `stand_down`, `hand_over`), which is never held back by
        the parts: it is run, and the parts are dropped only if it released the station
        (`after_a_way_out`). And None, once, for `read_log` after an urgent line has been
        said at the head of a part: it is answered, and the parts go on. Nothing but a
        way out that releases the station drops a part.

        A way out asks nothing here and waits for nothing: the game is asked what is
        urgent before the parts are touched and with them free, so that a slow game
        holds no call sent beside this one (the reader's eleventh reading: a way out
        beside a part waited out the game's answer to the part). `taken`, where given,
        is told what was taken, for `part_cut` to put back if the call is cut."""
        if self._is_way_out(name, args):
            return None
        with self._parts_lock:
            if not self._parts:
                return None
            if self._read_log_once and name == READ_LOG_TOOL:
                self._read_log_once = False
                if taken is not None:
                    taken.append((None, None, [], True, self._dropped))
                return None
        urgent = self._urgent_since()
        with self._parts_lock:
            if not self._parts:  # dropped while the game was asked (a way out released)
                self._urgent_told.difference_update(key for key, _ in urgent)
                return None
            once = self._read_log_once
            entry = self._parts[0]
            of, n, left = entry
            piece = left.pop(0)
            k, body, mid = piece
            then = ""
            if not left:
                self._parts.pop(0)
                if self._parts:
                    after, _total, to_come = self._parts[0]
                    then = PART_LAST_THEN.format(n=n, then=after, k=to_come[0][0], m=len(to_come))
            how = (PART_MID_LINE if mid else "") + PART_NOT_RUN.format(name=name)
            part = self._part(of, k, n, body, how, then)
            if urgent:
                self._read_log_once = bool(self._parts)
                part = self._with_urgent([line for _, line in urgent], part, last=not self._parts)
            if not self._parts:
                self._read_log_once = False
            if taken is not None:
                taken.append((entry, piece, [key for key, _ in urgent], once, self._dropped))
            # (on the server's road the part is on its way until `part_for` has sent it)
            self._give(flying=id(taken) if taken is not None else None)
            return part

    def part_cut(self, taken: list[Any]) -> None:
        """The client cut the call that was bringing a part (`next_part`'s `taken`): the
        part goes back to its place, whole and under its own number, as a cut call's
        result is kept for the next call, and an urgent line said at its head is to be
        said again. Nothing is put back where a way out has released the station since."""
        with self._parts_lock:
            for entry, piece, urgent, once, dropped in taken:
                if dropped != self._dropped:
                    continue
                self._read_log_once = once
                if entry is None:  # the one read_log let through, cut before it was run
                    continue
                if not any(e is entry for e in self._parts):
                    self._parts.insert(0, entry)
                # by its number, so that two parts cut together come back in their order
                entry[2].append(piece)
                entry[2].sort(key=lambda p: p[0])
                self._urgent_told.difference_update(urgent)
            self._landed(id(taken))
            taken.clear()

    @staticmethod
    def _with_urgent(lines: list[str], part: str, *, last: bool) -> str:
        """A part with the urgent lines said at its head, as many as leave the whole no
        longer than `RESULT_AT_MOST`; the rest counted, and to be had from `read_log`."""
        words = URGENT_AT_LAST if last else URGENT_BETWEEN
        room = RESULT_AT_MOST - len(part) - 1 - len(words.format(lines="", tool=READ_LOG_TOOL))
        said: list[str] = []
        for i, line in enumerate(lines):
            more = URGENT_MORE.format(n=len(lines) - i - 1) if i + 1 < len(lines) else ""
            if len(" ".join([*said, line])) + (len(more) + 1 if more else 0) > room and said:
                said.append(URGENT_MORE.format(n=len(lines) - i))
                break
            said.append(line)
        head = words.format(lines=" ".join(said), tool=READ_LOG_TOOL)
        return f"{head}\n{part}"

    def _urgent_since(self) -> list[tuple[tuple[str, str], str]]:
        """The urgent lines the game has logged for this station that no result and no
        part has yet said, in the log's own words, each once (with what each is known
        by, for a part that is cut and said again). The game is asked as it is
        before any call at a station (`_unread_turn`): what it sends is kept, unread,
        for the result that follows the last part. Nothing where the bridge is held by
        another call, or holds no station."""
        if self.phase != STATION or not self.briefed:
            return []
        if not self.lock.acquire(blocking=False):
            return []
        try:
            try:
                self._take(self.game.turns(wait=0))
            except GameError:
                return []
            lines: list[tuple[tuple[str, str], str]] = []
            for t in self._unread():
                for e in t.content.get("log") or []:
                    key = (str(e.get("stamp")), str(e.get("text")))
                    if e.get("severity") == "urgent" and key not in self._urgent_told:
                        self._urgent_told.add(key)
                        lines.append((key, f"{key[0]}  {key[1]}"))
            return lines
        finally:
            self.lock.release()

    @staticmethod
    def _part(of: str, k: int, n: int, body: str, how: str, then: str = "") -> str:
        head = PART_HEAD.format(k=k, n=n, name=of, how=how)
        last = PART_MORE.format(k=k, n=n, next=k + 1) if k < n else then or PART_LAST.format(n=n)
        return f"{head}\n{body}\n{last}"

    def served(self, name: str, text: Any, args: dict[str, Any] | None = None) -> Any:
        """A tool's result as the client is given it: whole where it is no longer than
        `RESULT_AT_MOST`, else its first part, the rest kept for the calls that follow
        (`next_part`). Where another result's parts are still unread, a long result is
        one of two things. It is what the model has just been let ask for with parts
        unread (a way out; `read_log` after an urgent line), or it brings the model a
        turn: then it comes first, its own parts before the page's, which goes on after
        it, so that a way out's answer is never kept behind a page and a wake is never
        read ten parts late. Or it was asked for side by side with the page: then it is
        kept whole behind it, and its call is told so. A result that is not words alone
        (words with pictures) is given as it is. Nothing of any text is lost or
        reordered: the parts, less their first and last lines, are the text."""
        if not isinstance(text, str) or len(text) <= RESULT_AT_MOST:
            return text
        cut = in_parts(text, RESULT_AT_MOST - PART_LINES_ROOM)
        pieces = [(k, body, mid) for k, (body, mid) in enumerate(cut, start=1)]
        with self._parts_lock:
            if self._parts:
                ahead = (
                    self._is_way_out(name, args)
                    or name == READ_LOG_TOOL
                    or text.startswith(TURN_OPENS)
                )
                if ahead:
                    self._parts.insert(0, (name, len(pieces), pieces[1:]))
                    return self._part(name, 1, len(pieces), pieces[0][1], "")
                first, _n, left = self._parts[0]
                self._parts.append((name, len(pieces), pieces))
                return PART_KEPT.format(name=name, m=len(pieces), first=first, left=len(left))
            self._parts.append((name, len(pieces), pieces[1:]))
            self._released_seen = False
        return self._part(name, 1, len(pieces), pieces[0][1], "")

    def after_a_way_out(self, name: str, args: dict[str, Any] | None) -> None:
        """After a way out was run while parts were unread: the parts are dropped if the
        game has said the station is released (or the session has closed), and kept
        otherwise, so that no call is run on a brief half read after a hand-over that
        left the seat where it was."""
        with self._parts_lock:
            if self._is_way_out(name, args):
                if self._released_seen or self.phase == STOPPED:
                    # (counted where no part is left on the list too: the last one may
                    # be on its way, and is not to come back after the release)
                    self._parts, self._read_log_once = [], False
                    self._dropped += 1

    def serve(self, name: str, args: dict[str, Any] | None = None, **kw: Any) -> Any:
        """One call as the MCP server answers it (`_tool`, and `_Server.call_tool` for a
        tool it does not list): a pending part first, else the call run and its result
        served. For a caller that is not the MCP server (a test)."""
        part = self.next_part(name, args)
        if part is not None:
            return part
        out = self.call(name, args or {}, **kw)
        self.after_a_way_out(name, args)
        return self.served(name, out, args)

    async def part_for(
        self, name: str, args: dict[str, Any] | None, ticket: int | None = None
    ) -> str | None:
        """`next_part` for the MCP server: asked on a worker thread, as every call's work
        is (it asks the game what is urgent); and if the client has cut the call by the
        time the part is in hand, the part is put back and not lost (the reader's
        eleventh reading: a part cut on its way was never read, the next call brought
        the part after it, and an order was then run on a brief with a third missing)."""
        with self._parts_lock:
            pending = bool(self._parts)
        if pending:
            # this call is to be answered with a part and will have no try at the bridge:
            # its number is given up now, before the game is asked what is urgent, so that
            # no call sent beside it waits at the gate for a slow game (the door's reader,
            # on c2c787e2: a way out beside a part waited again)
            self.passed(ticket)
        taken: list[Any] = []
        try:
            part = await anyio.to_thread.run_sync(self.next_part, name, args, taken)
            if taken:
                await anyio.lowlevel.checkpoint_if_cancelled()
        except anyio.get_cancelled_exc_class():
            self.part_cut(taken)
            raise
        self._landed(id(taken))
        return part  # no await after this: the SDK answers the call now

    # -- the calls in flight ------------------------------------------------------------

    def begin_call(self) -> int:
        with self._book:
            self._next_id += 1
            self._started[self._next_id] = time.monotonic()
            return self._next_id

    def delivered(self, call_id: int) -> None:
        """The SDK answered the call: its result reached the client."""
        with self._book:
            self._done.pop(call_id, None)
            self._started.pop(call_id, None)
            self._flying.discard(("call", call_id))

    def cut_off(self, call_id: int) -> None:
        """The client cancelled the call: its result, now or when it comes, is kept for
        the next call."""
        with self._book:
            after = time.monotonic() - self._started.pop(call_id, time.monotonic())
            self._flying.discard(("call", call_id))
            done = self._done.pop(call_id, None)
            if done is not None:
                self._lost.append((*done, after))
            else:
                self._cut[call_id] = after
            if call_id in self._waiting:
                self._adapt(after)
                # on a thread of its own: this is the server's loop, which waits for no
                # game, and the client may be about to end this program (package 152)
                threading.Thread(target=self._tell_of_the_cut, args=(after,), daemon=True).start()

    def _adapt(self, after: float) -> None:
        """A waiting call was cut off after `after` seconds: if that is sooner than the
        bridge waits, it waits a little under it from now on (package 37g, item 8), so
        that its own "Still waiting" comes back before the client's cut and no call of
        the model's is lost to one."""
        shorter = held_under(after)
        if after < self.wait and shorter < self.wait:
            self.adapted_from = self.wait if self.adapted_from is None else self.adapted_from
            self.wait = shorter
            self.tell_owner(
                f"FreeSail: the client cut a waiting call after {seconds_words(after)}; the "
                f"bridge now waits {seconds_words(self.wait)} at a time (it was "
                f"{seconds_words(self.adapted_from)})."
            )

    def _tell_of_the_cut(self, after: float) -> None:
        """The game keeps what a cut has shown, for the program that follows this one
        (`holds`). If it cannot be told, it works the cut out when that program asks."""
        try:
            self.game.client_cut(after)
        except Exception:
            pass

    def _hold_under(self, cut: Any) -> str:
        """What the game knows of this client from the programs before this one: its calls
        are held under the cut from the first. The words for a model that holds a brief
        with the longer wait in it; "" where nothing changes."""
        if not cut or self.launched or held_under(float(cut)) >= self.wait:
            return ""
        self.adapted_from, self.wait = self.wait, held_under(float(cut))
        self.tell_owner(
            f"FreeSail: this client has cut a held call after {seconds_words(float(cut))}; the "
            f"bridge waits {seconds_words(self.wait)} at a time (it was set to "
            f"{seconds_words(self.adapted_from)})."
        )
        return f" say and stand_by now hold a call open for up to {seconds_words(self.wait)}."

    def _is_cut(self, call_id: int | None) -> bool:
        with self._book:
            return call_id is not None and call_id in self._cut

    def _finished(self, call_id: int | None, name: str, text: str, brought: bool) -> None:
        if call_id is None:
            return
        with self._book:
            if call_id in self._cut:
                # cut already: what it gave is on its way to nobody, and is kept
                self._flying.discard(("call", call_id))
                self._lost.append((name, text, brought, self._cut.pop(call_id)))
            else:
                self._done[call_id] = (name, text, brought)

    def _take_lost(self) -> list[tuple[str, str, bool, float]]:
        with self._book:
            lost, self._lost = self._lost, []
            return lost

    # -- first contact ----------------------------------------------------------------

    def client_words(self) -> str:
        if self.client:
            name, version = self.client
            return f"with an MCP client that names itself '{name} {version}'"
        return "with an MCP client that did not name itself"

    def contact(self, client: tuple[str, str] | None = None) -> str | None:
        """Station at the first contact. Returns words when there is no station to use."""
        if self.phase is not None:
            return self.stopped_words if self.phase == STOPPED else None
        if self.identity.strip() == MODEL_NAME_PLACEHOLDER:
            words = (
                "No station is offered: the bridge was started without the model's name. The "
                "owner sets --model-name to the model's exact name (in .mcp.json for Claude "
                "Code, or in Claude Desktop's configuration) and starts the bridge again."
            )
            self.tell_owner(f"FreeSail: {words}")
            return words
        self.client = client or self.client
        try:
            a = self.game.station(
                self.identity,
                "mcp",
                door_note=door_note(self.wait),
                session_kind=self.session_kind,
                client=self.client_words(),
                ask_again=self.ask_again,
                cadence=self.cadence,
                mcp_seat=self.mcp_seat,
                mcp_game=self.mcp_game,
                harbour_mcp=self.harbour_mcp,
                hold=self.wait,
                takes_up=offers_take_up(
                    launched=self.launched, director=self.game.name == "director"
                ),
            )
        except GameError as e:
            if e.status in (403, 409):
                self.phase = STOPPED
                self.stopped_words = f"No station is offered in this session: {e.words}"
                self.tell_owner(f"FreeSail: {e.words}")
                return self.stopped_words
            self.tell_owner(f"FreeSail: {e.words}")
            if e.status == 425:
                # reached, and not yet admitted by the harbour: the game's own words,
                # and the next call asks for the station again
                return e.words
            return f"The game could not be reached, so nothing was run. {e.words}"
        self.ask_again = False
        self._begun = f" A game has been begun: {a.get('game')}." if self._game_over else ""
        self._game_over = ""
        self.phase = str(a.get("phase"))
        self._take(a)
        shorter = self._hold_under(a.get("client_cut"))
        if a.get("asks_word"):
            self._asking, self._asked, self._shorter = True, False, shorter
            self._urgent_asked = [str(x) for x in a.get("urgent") or []]
            self.tell_owner(
                f"FreeSail: the {self.game.name}'s station is held for {self.identity}; the "
                "model is asked for the word of its brief."
            )
            return None
        if a.get("reconnected") and self.phase == STATION:
            # the same model's door back soon after its last call (package 68, R-25: a
            # client that cuts a held call at sixty seconds starts the bridge afresh): a
            # cut call, so the brief it holds already is not sent again, and the turn is
            self.briefed = True
            self._reconnected = RECONNECTED_WORDS + shorter
            self.tell_owner(
                f"FreeSail: {self.identity} back at the {self.game.name}'s station after a "
                "cut call; the brief is not sent again."
            )
        elif a.get("attached"):
            self.tell_owner(f"FreeSail: attached to the {self.game.name} as {self.identity}.")
        else:
            self.tell_owner(f"FreeSail: {a.get('words') or 'stationed.'}")
        return None

    def _take(self, a: dict[str, Any]) -> list[Turn]:
        new = [turn_from_dict(t) for t in a.get("turns") or []]
        self.seen.extend(new)
        if a.get("brief_word"):
            self._word = str(a["brief_word"])
        if self.game.stale:
            # a turn already kept has changed (a book shelved): what the bridge shows again
            # is shown as the game serves it now; the indices do not move (package 28d)
            self.seen = [turn_from_dict(t) for t in self.game.reread()]
        if a.get("phase") and self.phase != STOPPED:
            self.phase = str(a["phase"])
        if a.get("released"):
            self._released_seen = True  # (for the parts of a long result: `after_a_way_out`)
        return new

    # -- the brief ----------------------------------------------------------------------

    def brief_text(self) -> str:
        """The brief as it stands: the latest operator turn and what followed it."""
        start = None
        for i, t in enumerate(self.seen):
            if t.role == OPERATOR:
                start = i
        if start is None:
            return self.stopped_words or "There is no brief yet."
        body = self._render(self.seen[start:])
        if not any(t.role == DATA and not is_situation(t) for t in self.seen[start + 1 :]):
            body += (
                "\n\nYour turn has not come yet: call stand_by to wait for it (the glass, a "
                "notable event, or a question from the captain)."
            )
        return self._with_the_word(body)

    def _with_the_word(self, brief: str) -> str:
        """A station's brief as it is given, its last line the word of the seating (package
        152): written here and not in the game's own brief, which is kept."""
        if self.phase != STATION or not self._word:
            return brief
        return f"{brief}\n\n{BRIEF_WORD_LINE.format(word=self._word)}"

    @staticmethod
    def _render(turns: list[Turn]) -> str:
        parts: list[str] = []
        situation = ""
        for t in turns:
            if t.role == MODEL:
                continue
            if t.role == DATA and t.content.get("folded"):
                parts.append(str(t.content["folded"]))
            words = render_turn(t)
            if t.role == DATA and "situation" in t.content:
                situation = words
            elif situation and _is_sample(t):
                # the first sample comes in the same result as the situation at the
                # seating, which has just given every reading: they are not said twice
                words, situation = not_twice(words, situation), ""
            parts.append(words)
        return "\n\n".join(parts)

    def brief_prompt(self, client: tuple[str, str] | None = None) -> str:
        with self.lock:
            words = self.contact(client) or self._brief_asked_for()
            if words:
                return words
            self.briefed = True
            self._shown = len(self.seen)
            return self.brief_text()

    def brief_resource(self) -> str:
        with self.lock:
            words = self.contact(self.client) or self._brief_asked_for()
            return words or self.brief_text()

    def _brief_asked_for(self) -> str | None:
        """The brief read as the prompt or the resource by a program the game has asked for the
        word: whoever asks for it is given it, and is asked no more."""
        if not self._asking:
            return None
        try:
            a = self._give_for_the_word("")
        except GameError as e:
            return f"The game could not be reached, so nothing was run. {e.words}"
        return a["words"] if a.get("ask_anew") else None

    def library(self, topic: str, section: str = "all") -> str:
        """A resource's page: the topic whole (a resource is attached by the client's
        user, and is not a book)."""
        with self.lock:
            try:
                return self.game.library(topic, section)
            except GameError as e:
                return f"The library could not be read: {e.words}"

    # -- a tool call ------------------------------------------------------------------

    def call(
        self,
        name: str,
        args: dict[str, Any],
        client: tuple[str, str] | None = None,
        *,
        call_id: int | None = None,
        progress: Progress | None = None,
        sent_at: int | None = None,
        ticket: int | None = None,
    ) -> str:
        """One tool call from the client, as one reply to the game. `ticket` is its
        number in the order of arrival (`arrive`; taken here where none is given, for a
        caller that is not the server), by which the bridge is given. `sent_at` is the
        bridge's mark when the call reached it (`given`): a call that was sent before
        another was given the brief or a turn is not run (`_sent_before`). `call_id` (from
        `begin_call`) lets a cut-off call's result go to the next call; `progress` is
        called while `say` or `stand_by` holds the call open. A page of the library too
        long to be read whole here is answered with its contents (`_page_by_contents`)."""
        asked, page, refusal = self._page_by_contents(name, args)

        def as_served(text: str) -> str:
            # (before the result is kept for a call that may be cut: a cut-off call's
            # result is handed on in these words too)
            text = self._no_whole_offered(name, args, text)
            # the refusal's words go with the page's contents, where the call was run and
            # brought them (not with a brief or a turn that came first in its place)
            return f"{refusal}\n\n{text}" if page and text.startswith(f"the {page}") else text

        return self._call_as_asked(
            name,
            asked,
            client,
            as_served,
            call_id=call_id,
            progress=progress,
            sent_at=sent_at,
            ticket=self.arrive() if ticket is None else ticket,
        )

    @staticmethod
    def _no_whole_offered(name: str, args: dict[str, Any], text: str) -> str:
        """A result of the library without the game's own words that the whole of one of
        the two long pages may be asked for (`section='all'`): this bridge refuses that,
        and tells no model to ask for it. In any result, the words that offer the whole
        of any topic say which two are not given; in a result for one of the two, the
        words that offer its own whole say it is not given (a search of it is paragraphs
        of the page, which hold no such words, and comes through as the game gave it).
        The game's page is not changed; the words are put right in what this bridge
        serves."""
        if name != "library" or not isinstance(args, dict) or not isinstance(text, str):
            return text
        for told, true in WHOLE_OFFERED_OF_ANY:
            text = text.replace(told, true)
        if not Bridge._long_page(args):
            return text
        for told, true in WHOLE_OFFERED:
            text = text.replace(told, true)
        return text

    @staticmethod
    def _long_page(args: dict[str, Any]) -> str:
        """Which of the two long pages a call of the library names, by any name the
        library knows it by, or "" for any other topic."""
        key = tools.topic_key(args.get("topic"))
        return next((page for page, names in LONG_PAGES.items() if key in names), "")

    def _page_by_contents(self, name: str, args: dict[str, Any]) -> tuple[dict[str, Any], str, str]:
        """A call for one of the library's two long pages read whole (`LONG_PAGES`, by
        any name the library knows the page by and any word it reads as the whole), as
        the call it is answered with in its place, the page's name and the words of the
        refusal: the same topic by its contents, which name its sections. Any other call
        as it is, with no page and no words: a search among them (a call with `find`,
        which the library answers with the paragraphs that match, whatever its section).
        What the library would serve whole is refused and nothing else. The lead's ruling
        of 23 December 2026: the catalogue whole is nine results long at this door and
        the grammar five, true to the rule and a poor thing to read."""
        if name != "library" or not isinstance(args, dict):
            return args, "", ""
        page = self._long_page(args)
        if not page or not tools.whole_asked(args.get("section"), args.get("find")):
            return args, "", ""
        try:
            whole = len(self.game.library(page, "all"))
        except GameError:
            whole = 0
        results = -(-whole // (RESULT_AT_MOST - PART_LINES_ROOM))
        how_long = (
            f"it is about {round(whole, -3):,} characters, which would be {results} results"
            if whole > RESULT_AT_MOST
            else "it is many results long"
        )
        asked = {k: v for k, v in args.items() if k != "section"}
        return asked, page, PAGE_WHOLE_REFUSED.format(page=page, how_long=how_long)

    def _call_as_asked(
        self,
        name: str,
        args: dict[str, Any],
        client: tuple[str, str] | None = None,
        as_served: Callable[[str], str] = str,
        *,
        call_id: int | None = None,
        progress: Progress | None = None,
        sent_at: int | None = None,
        ticket: int = 0,
    ) -> str:
        # the bridge is tried for in the order the calls arrived: this call's try comes
        # when every earlier arrival has had its own. A call that finds the bridge held,
        # or others waiting for it, takes its place behind them before the next arrival
        # has its try, and asks the game nothing until that try is passed
        # A way out waits for nothing, the gate least of all: it has its try at once.
        if not self._is_way_out(name, args):
            self._my_turn(ticket)
        with self._turn:
            got = not self._in_line and self.lock.acquire(blocking=False)
            if not got:
                self._in_line.append(ticket)
        self.passed(ticket)
        if not got:
            try:
                answered = self._beside_or_in_line(name, args, as_served, call_id)
            except BaseException:
                # (a read beside a held call that failed with an error not the game's
                # own kind left its number at the head of the line, and no later call
                # was ever given the bridge: the door's reader, on c2c787e2)
                self._wait_no_more(ticket)
                raise
            if answered is not None:
                self._wait_no_more(ticket)
                return answered
            # it waits for the bridge, behind those that arrived before it
            with self._turn:
                self._turn.wait_for(lambda: self._in_line[0] == ticket)
            self.lock.acquire()
            self._wait_no_more(ticket)
        try:
            # the call has the bridge: look again at what has been given since it was sent.
            # Not where a cut-off call's result is waiting to be handed on: that was
            # given to nobody, this call is not run either way, and it brings the
            # result with it (`_call_seated`), which is the giving
            with self._book:
                kept = any(brought for _, _, brought, _ in self._lost)
            late = None if kept else self._sent_before(name, args, sent_at)
            if late is not None:
                # (kept for the next call if this one is cut: the model is to know that
                # its call was not run)
                self._finished(call_id, name, late, True)
                return late
            before = self._what_was_given()
            text, brought = self._call(name, args, client, call_id, progress)
            text = as_served(text)
            if kept or self._gave_words(name, before):
                self._give(flying=("call", call_id) if call_id is not None else None)
            self._finished(call_id, name, text, brought)
            return text
        finally:
            self.lock.release()

    def _wait_no_more(self, ticket: int) -> None:
        with self._turn:
            if ticket in self._in_line:
                self._in_line.remove(ticket)
            self._turn.notify_all()

    def _beside_or_in_line(
        self, name: str, args: dict[str, Any], as_served: Callable[[str], str], call_id: int | None
    ) -> str | None:
        """A call that found the bridge held: its answer where it is answered beside the
        call that holds it, or None where it must wait its turn."""
        # another call holds the bridge (a say or a stand_by waiting for the next turn,
        # perhaps for long): a read-only tool is answered beside it rather than after
        # it, and changes nothing the waiting call reads
        aside = self._aside(name, args)
        if aside is not None:
            aside = as_served(aside)
            self._finished(call_id, name, aside, False)
            return aside
        # and a way out never waits for it (carried fault 169: a withdrawal sent beside
        # a held stand-by was taken only when that wait returned)
        out = self._way_out(name, args)
        if out is not None:
            self._finished(call_id, name, out, True)
            return out
        return None

    def _aside(self, name: str, args: dict[str, Any]) -> str | None:
        """A read-only tool (or shelve) while another call holds the bridge: delivered to the game
        without moving the cursor, so the waiting call's poll reads every turn as before
        (a read in the model's open turn is its reply, as any call is). None when the
        call is not one to answer aside (not read-only, the token in it, no station yet,
        the brief not yet read)."""
        from freesail.agents.remote import ASIDE_TOOLS

        raw = _raw_of(name, args)
        args = {k: v for k, v in (args or {}).items() if v is not None}
        if (
            name not in ASIDE_TOOLS
            or opt_out_in(Reply(calls=(ToolCall(name, args),), raw=raw)) is not None
            or self.phase != STATION
            or not self.briefed
        ):
            return None
        try:
            a = self.game.reply(Reply(calls=(ToolCall(name, args),), raw=raw), advance=False)
        except GameError as e:
            return f"The game did not take the call: {e.words}"
        if a.get("out_of_turn"):
            results = a.get("results") or []
            return _text(results[-1].get("result")) if results else str(a.get("words") or "")
        return self._result(a)

    def _way_out(self, name: str, args: dict[str, Any]) -> str | None:
        """A way out called while another call holds the bridge: a withdrawal (`opt_out`,
        or the token in any argument of any call) and, at a station, `stand_down` and
        `hand_over` (the deck given back, which the game takes out of turn in the same
        branch as a stand-down and says is "taken at once") go to the
        game now, as the same reply the call would be in its turn of the lock, and the
        game takes them as it takes any (out of turn at once; in a turn that has just
        opened, as that turn's reply). The game settles it under its own lock, once: the
        held call's next poll reads the station released and returns its ending answer.
        The cursor is not moved and nothing of the bridge's is changed here, so the held
        call reads every turn as before. None when the call is no way out, or there is
        no seating to leave (the brief not read yet, for a stand-down: it comes first,
        as for any call but a withdrawal)."""
        raw = _raw_of(name, args)
        args = {k: v for k, v in (args or {}).items() if v is not None}
        reply = Reply(calls=(ToolCall(name, args),), raw=raw)
        if name == "opt_out" or opt_out_in(reply) is not None:
            if self.phase not in (CONSENT, STATION):
                return None
        elif name not in ("stand_down", "hand_over") or self.phase != STATION or not self.briefed:
            return None
        consenting = self.phase == CONSENT
        with self._out:
            self._outs += 1
            try:
                a = self.game.reply(reply, advance=False)
            except GameError as e:
                if e.status in (404, 410):
                    # the game holds no station for this door (it was restarted): the
                    # held call's poll is answered the same way at once, and this call
                    # takes its turn after it, where the leaving is settled as for any
                    # call (nothing to leave, or the seating asked for again is left)
                    return None
                # any other refusal (another door holds the station now) is the held
                # call's to settle, when its own poll is refused the same way
                self.tell_owner(f"FreeSail: {e.words}")
                return f"The game did not take the call: {e.words}"
        if a.get("released"):
            self._released_seen = True
        if consenting and a.get("phase") == STOPPED:
            # the conversation ended as left: told as the same withdrawal is in its turn
            # of the lock (`_one`), the held call's to mark the bridge stopped. Only where
            # the game says the seat is stopped: a withdrawal sent in the same moment as
            # the consent answer may find the game past the conversation, the model
            # seated, and then it is the station that was left and the game's words for
            # that are the answer (the lead's reader of 8e59fc69: the bridge still
            # believed it was in the conversation and answered with the yes and the
            # brief, and nowhere that the station was released)
            return self._outcome(a, stopped=True)
        results = a.get("results") or []
        if a.get("out_of_turn") and results:
            return _text(results[-1].get("result"))
        if a.get("out_of_turn") or a.get("released"):
            return str(a.get("words") or "")
        return self._result(a)

    def _call(
        self,
        name: str,
        args: dict[str, Any],
        client: tuple[str, str] | None,
        call_id: int | None,
        progress: Progress | None,
    ) -> tuple[str, bool]:
        """The call's result, and whether it brought the model anything the game sent
        (a turn, a tool's result), which a cut-off call must not lose."""
        if self._game_over and self._leaves(name, args):
            # its game is over and it has no station since: its word to leave asks for none
            self._left_with_no_game(name, args, self._game_over)
        words = self.contact(client)
        if words:
            return self._for_good_after_stop(name, args) or words, True
        text, brought = self._call_seated(name, args, call_id, progress)
        if self._reconnected:
            text, self._reconnected = f"{self._reconnected}\n\n{text}", ""
        return text, brought

    def _leaves(self, name: str, args: dict[str, Any]) -> bool:
        """Whether a call is the model's word to leave: by the tools for it, or the token."""
        return name == "stand_down" or self._withdraws(name, args)

    def _withdraws(self, name: str, args: dict[str, Any]) -> bool:
        """Whether a call is `opt_out` or has the token in it (`say` is no way out of itself, so
        that what is asked of it is the one scan's answer alone)."""
        return name == "opt_out" or self._is_way_out("say", args)

    def _left_with_no_game(self, name: str, args: dict[str, Any], gone: str) -> str:
        """The model's word to leave where the game it was in is over for this door: the session
        ends, and no station is asked for. It is sent to the seat it had there, by the key it had:
        a game that was ended or replaced in the harbour hears it, writes it in its log and its
        save, and tells the owner of that (`Desk._seat_in_play`). Where the game has no such seat
        (it was started again), a withdrawal is heard here, and the owner told at this window,
        who alone seats the model again (the lead, 1 January 2027)."""
        self.game.key, self._game_over = self._old_key, ""
        try:
            reply = Reply(calls=(ToolCall(name, args),), raw=_raw_of(name, args))
            a = self.game.reply(reply, advance=False)
            if a.get("released") and a.get("words"):
                self.phase = STOPPED
                self.stopped_words = f"{a['words']} None is asked for again in this session."
                return self.stopped_words
        except GameError:
            pass
        finally:
            self.game.reset()
        self.phase = STOPPED
        if not self._withdraws(name, args):
            self.stopped_words = (
                f"No station is held in this session: {gone}, so there was nothing to leave."
            )
            return self.stopped_words
        given = tools.opt_out_args(args) if name == "opt_out" else {}
        for_good = " for good" if tools.truthy(given.get("final", False)) else ""
        reason = " ".join(str(given.get("reason") or "").split())
        self.stopped_words = (
            f"You have left{for_good}: none is asked for again in this session. It is written in "
            f"no game's record, for {gone}; the owner is told of it here."
        )
        gave = f", giving this reason: {full_stop(reason)}" if reason else ", giving no reason."
        self.tell_owner(
            f"FreeSail: {self.identity} said that it leaves{for_good}, when its game was already "
            f"over{gave} It is written in no game: this line is the only word of it."
        )
        return self.stopped_words

    def _for_good_after_stop(self, name: str, args: dict[str, Any]) -> str | None:
        """A leaving for good sent after this session's consent conversation has closed
        with no station: passed on to the game, which keeps it (`remote.Desk`), where
        until package 148 every call after the close was answered with the session's
        last words and the game never heard it. The game's words for it; None for any
        other call, and where the game holds no seat for this door to hear it at."""
        if self.phase != STOPPED or name != "opt_out":
            return None
        raw = _raw_of(name, args)
        args = {k: v for k, v in (args or {}).items() if v is not None}
        if not tools.truthy(tools.opt_out_args(args).get("final", False)):
            return None
        try:
            a = self.game.reply(Reply(calls=(ToolCall(name, args),), raw=raw), advance=False)
        except GameError:
            return None
        return str(a.get("words") or "") or None

    def _call_seated(
        self,
        name: str,
        args: dict[str, Any],
        call_id: int | None,
        progress: Progress | None,
    ) -> tuple[str, bool]:
        self._in_wait = False
        # raw is the call as the client sent it, a null argument's name included (package
        # 117); the arguments the game is given leave the nulls out, as before
        raw = _raw_of(name, args)
        args = {k: v for k, v in (args or {}).items() if v is not None}
        token = opt_out_in(Reply(calls=(ToolCall(name, args),), raw=raw)) is not None
        note = ""
        lost = self._take_lost()
        if lost and name != "opt_out" and not token:
            if any(brought for _, _, brought, _ in lost):
                return _lost_first(name, lost), True
            note = _lost_note(lost, self.wait if self.adapted_from is not None else None)
        if self.launched and name == "get_brief" and not token:
            self.briefed = True
            self._shown = len(self.seen)
            return self.brief_text() + note, True
        if self._asking:
            try:
                if self._is_way_out(name, args) or token:
                    left = self._one(Reply(calls=(ToolCall(name, args),), raw=raw))
                    return left + note, True
                return self._for_the_word(name, args) + note, True
            except GameError as e:
                self.tell_owner(f"FreeSail: {e.words}")
                if e.status in (404, 410):
                    return self._ask_again_for_the_station(name, args, e) + note, True
                if e.status == 409:
                    self.phase = STOPPED
                    self.stopped_words = f"No station is offered in this session: {e.words}"
                return f"The game did not take the call: {e.words}{note}", True
        first = self._brief_first(name, token)
        if first is not None:
            self._shown = len(self.seen)
            return first + note, True
        try:
            if self.phase == STATION and name != "opt_out" and not token:
                unread = self._unread_turn(name)
                if unread is not None:
                    return unread + note, True
            if self.harbour_mcp and name == "ask_owner" and not token:
                text, brought = self._ask_owner(str(args.get("question") or ""), raw), True
            elif self.phase == STATION and name in ("say", "stand_by") and not token:
                text, brought = self._hand_back(name, args, raw, call_id, progress)
            elif self.phase == STATION and name == TAKE_UP and not token:
                # (never sent to the game as a call: what is in it is in no transcript)
                text, brought = NOTHING_ASKED_WORDS, False
            elif self.phase == CONSENT and name == TAKE_UP and not token:
                text, brought = self._take_up_at_consent(), True
            else:
                text, brought = self._one(Reply(calls=(ToolCall(name, args),), raw=raw)), True
        except GameError as e:
            self.tell_owner(f"FreeSail: {e.words}")
            if e.status in (404, 410):
                if self.launched and not self._leaves(name, args):
                    # (a word to leave said after it is sent to the seat it had all the same)
                    self._old_key, self._game_over = self.game.key, GAME_GONE
                    self.phase = STOPPED
                    self.stopped_words = STOPPED_SEAT_WORDS
                    return self.stopped_words + note, True
                # the game holds no station for this door (it was restarted): the model is
                # told, and its next call asks for the station again (package 37g)
                return self._ask_again_for_the_station(name, args, e) + note, True
            if e.status == 409:
                # the seating's key was refused: another door holds the station now. The
                # bridge stops, and does not take the seat back of itself.
                self.phase = STOPPED
                self.stopped_words = f"No station is offered in this session: {e.words}"
                return f"The game did not take the call: {e.words}{note}", True
            return f"The game did not take the call: {e.words}{note}", True
        self._shown = len(self.seen)
        return text + note, brought

    def _give_for_the_word(self, word: str) -> dict[str, Any]:
        """What the model gave, given to the game; the station is this program's after it, as
        it was or with its brief sent again."""
        a = self.game.take_up(word)
        self._asking = False
        self.seen, self._shown = [], 0
        if a.get("ask_anew"):
            # the station is kept no longer, its model's consent not being clear: this program
            # asks for it as at a first contact, and is refused or put the question there
            self.phase, self._word, self.briefed = None, "", False
            self.game.reset()
            return {"ask_anew": True, "words": self.contact(self.client)}
        self._take(a)
        return a

    def _take_up_at_consent(self) -> str:
        """`take_up` called in the consent conversation, which has no such tool: the game's
        answer to any call it has not (`_one`), the word sent nowhere, since that conversation's
        record is a file."""
        a = self.game.take_up("")
        self._take(a)
        words = str(a.get("words") or "")
        if a.get("out_of_turn"):
            return words
        if a.get("released") and a.get("phase") != CONSENT:
            self.phase = STOPPED
            self.stopped_words = f"No station is offered in this session: {words}"
            return self._outcome(a)
        came = self._consent_result({**a, "words": ""})
        return "\n\n".join(x for x in (came, words) if x)

    def _for_the_word(self, name: str, args: dict[str, Any]) -> str:
        """A call of a program that follows another at a station still held (package 152): the
        first is not run and asks for the word of the seating; what is called next answers.
        With the word, the station as it was and whatever its model had not answered; with
        anything else, the brief whole, as at a first seating."""
        if name != TAKE_UP and not self._asked:
            self._asked = True
            self._gave_again = True  # (words to be read before anything else is run)
            asked = ASKED_WORDS
            return "\n\n".join(
                [
                    asked,
                    *([ASKED_URGENT + "; ".join(self._urgent_asked)] if self._urgent_asked else []),
                ]
            )
        a = self._give_for_the_word(str(args.get("word") or "") if name == TAKE_UP else "")
        self._gave_again = True
        if a.get("ask_anew"):
            said = a["words"] or self._brief_first(name, False) or ""
            self._shown = len(self.seen)
            return said
        if a.get("released"):
            self.briefed = True
            return str(a.get("words") or "")
        self.briefed = True
        if not a.get("taken_up"):
            self.tell_owner(f"FreeSail: {self.identity} is given the brief of its station.")
            self._shown = len(self.seen)
            return (
                f"The harness's brief comes first. Read it, then call again.\n\n{self.brief_text()}"
            )
        self.tell_owner(f"FreeSail: {self.identity} is back at its station, as it was.")
        self._shown = max(0, int(a.get("read_to") or 0) - int(a.get("since") or 0))
        did = f"{AS_IT_WAS_WORDS}{self._shorter}"
        unread = self._unread()
        self._shown = len(self.seen)
        if a.get("floor") == "model" and any(not t.content.get("folded") for t in unread):
            return self._turn_open(unread, did)
        past = f"\n\n{self._render(unread)}" if unread else ""
        interim = a.get("interim") or {}
        if a.get("floor") == "model":
            now = "Your turn is open."
        elif interim.get("standing_by"):
            now = (
                f"You are standing by until {interim.get('until')}: call stand_by with that to go "
                "on with the wait."
            )
        else:
            now = f"{a.get('state_words') or 'It is not your turn yet'}: call stand_by to wait."
        return f"{did} {now}{past}"

    def _ask_again_for_the_station(self, name: str, args: dict[str, Any], why: GameError) -> str:
        """The game answered that it holds no station for this door (package 37g, item
        8; the review's 5.4: the bridge asked for its station once in its life, and after
        a restart of the game every call failed the same way until Claude Desktop was
        restarted). The call is not run, the seating is forgotten, and the model is told so, with
        its ways out; nothing is asked of the game. Its next call asks for the station, by the
        ordinary gate, the consent step included, and the brief comes first: nobody is seated
        again that was not told before (the lead, 1 January 2027; until then this call asked, and
        had the brief in its answer). A call that was leaving leaves, and none asks."""
        self.phase = None  # first: no way out goes beside this with the key forgotten
        self._gave_again = True  # (words to be read before any other call is run)
        self._old_key = self.game.key
        self.game.reset()
        held, self._in_wait = self._in_wait, False
        what = f"Your call to {name} " + ("waits no more" if held else "was not run")
        self.briefed = False
        self.seen = []
        self._shown = 0
        self._word, self._asking = "", False
        self.stopped_words = ""
        gone = GAME_GONE
        ended = why.status == 410
        if ended:
            gone = "the game its station was in has been ended"
        if self._leaves(name, args):
            return self._left_with_no_game(name, args, gone)
        self._game_over = gone
        if ended:
            then = ", and no game is in play. When a game is begun, your next call asks"
        else:
            then = ". Your next call asks"
        return (
            f"{what}: {gone}{then} for the station again, and the brief comes first. If you want "
            "none, call stand_down or opt_out before it, or put the token "
            f"{OPT_OUT_TOKEN} in any call: then none is asked for in this session."
        )

    def _unread(self, upto: int | None = None) -> list[Turn]:
        """The samples and folds the game has sent that no result has carried yet."""
        end = len(self.seen) if upto is None else upto
        return [t for t in self.seen[self._shown : end] if _is_sample(t)]

    def _unread_turn(self, name: str) -> str | None:
        """Before a call is delivered at the station: a turn of the model's that opened
        with no call waiting for it (the last call had returned, or was cut off with
        nothing in it) is returned first, and the call is not run, so the model never
        answers a turn it has not read (package 28c, playtest 3's lost sample: the
        captain's question answered by a stand-by). Folds alone go with the call's own
        result. None when there is nothing unread to put first."""
        a = self.game.turns(wait=0)
        self._take(a)
        unread = self._unread()
        if not any(not t.content.get("folded") for t in unread):
            return None
        self._shown = len(self.seen)
        did = (
            f"Your call to {name} was not run: this turn opened after your last result, and "
            "it comes first. Read it, then call again."
        )
        if a.get("floor") != "model":
            first = unread[0].content
            return (
                f"A turn of yours opened at {first.get('stamp')} ({first.get('reason')}) and has "
                f"closed since; the game has the floor.\n{did}\n\n{self._render(unread)}"
            )
        return self._turn_open(unread, did)

    def _brief_first(self, name: str, token: bool) -> str | None:
        if self.briefed or name == "opt_out" or token:
            self.briefed = True
            return None
        self.briefed = True
        begun, self._begun = self._begun, ""
        return (
            f"Your call to {name} was not run.{begun} The harness's brief comes first. Read it, "
            f"then call again.\n\n{self.brief_text()}"
            if begun
            else f"Your call to {name} was not run: the harness's brief comes first. Read it, then "
            f"call again.\n\n{self.brief_text()}"
        )

    def _send(self, reply: Reply, hold: float = 0.0) -> tuple[dict[str, Any], list[Turn]]:
        a = self.game.reply(reply, hold=hold) if hold else self.game.reply(reply)
        return a, self._take(a)

    def _ask_owner(self, question: str, raw: str) -> str:
        """A question to the owner in the consent conversation, sent as the model's prose,
        and the owner's reply read back from the harbour (package 148; a seat the player
        started). A call that carries the opt-out token never comes here: it goes to the
        game whole, as every leaving does (`_call_seated`)."""
        if self.phase != CONSENT:
            return "This tool is for questions during the consent conversation."
        outs = self._outs
        if question.strip() and self.game.last.get("waiting") == "model":
            self._send(Reply(text=question, raw=raw))
        waiting = self.game.last.get("waiting") == "owner"
        answer = self.game.turns(wait=min(self.wait, 25) if waiting else 0)
        turns = self._take(answer)
        with self._out:  # a way out on its way to the game is let arrive
            left = self._outs != outs
        if left and not answer.get("released"):
            # as a held stand-by does (`_hand_back`): a withdrawal went to the game while
            # this question was held, perhaps after its poll had read the owner's reply;
            # the game is read once more, so that a conversation ended since is answered
            # with its ending and the bridge marked stopped
            answer = self.game.turns(wait=0)
            turns += self._take(answer)
        if answer.get("released"):
            self.phase = STOPPED
            self.stopped_words = str(answer.get("words") or "The consent conversation ended.")
            return self.stopped_words
        if turns:
            return self._render(turns)
        if answer.get("waiting") == "owner":
            return "The owner has your question in the harbour. Call ask_owner again to wait."
        return "There is no owner reply pending. Pass your question, or call answer when ready."

    def _one(self, reply: Reply) -> str:
        """A tool call as a reply: its result, and whatever the game sent with it (the
        consent answer's outcome and the station's brief after a yes)."""
        before = self.phase
        a, _ = self._send(reply)
        if a.get("out_of_turn"):
            results = a.get("results") or []
            if results:
                return _text(results[-1].get("result"))
            return str(a.get("words") or "")
        if a.get("released") and a.get("phase") != CONSENT:
            if before == CONSENT or a.get("phase") == STOPPED:
                self.phase = STOPPED
                self.stopped_words = f"No station is offered in this session: {a.get('words')}"
                return self._outcome(a)
            return str(a.get("words") or "")
        if before == CONSENT and a.get("phase") == STATION:
            self.briefed = True
            return self._outcome(a)
        if before == CONSENT:
            return self._consent_result(a)
        return self._with_folds(self._result(a))

    def _with_folds(self, result: str) -> str:
        """A call's result in the model's open turn, with what was added to the turn since
        the model last read it (the harness's fold), so that nothing it sent goes unread."""
        folds = self._unread()
        return f"{result}\n\n{self._render(folds)}" if folds else result

    def _result(self, a: dict[str, Any]) -> str:
        for t in reversed([turn_from_dict(x) for x in a.get("turns") or []]):
            if t.role == DATA and "tool_results" in t.content:
                results = t.content["tool_results"]
                return _text(results[-1].get("result")) if results else ""
        return str(a.get("words") or "")

    def _consent_result(self, a: dict[str, Any]) -> str:
        """A call in the consent conversation that did not end it: its result, then what
        the developer put to the model after it (a follow-up question), in words."""
        from freesail.agents.harness import conversation_text

        turns = [turn_from_dict(x) for x in a.get("turns") or []]
        parts: list[str] = []
        for t in turns:
            if t.role != DATA:
                continue
            if "tool_results" in t.content:
                parts += [_text(r.get("result")) for r in t.content["tool_results"]]
            else:
                words = conversation_text(t.content)
                if words:
                    parts.append(render_turn(t))
        return "\n\n".join(p for p in parts if p) or str(a.get("words") or "")

    def _outcome(self, a: dict[str, Any], stopped: bool | None = None) -> str:
        """The consent answer's result: the tool's result, what the model is told, then
        the station's brief when a yes goes on to it, or why no station is offered."""
        turns = [turn_from_dict(x) for x in a.get("turns") or []]
        parts: list[str] = []
        brief_at = next((i for i, t in enumerate(turns) if t.role == OPERATOR), None)
        head = turns if brief_at is None else turns[:brief_at]
        for t in head:
            if t.role != DATA:
                continue
            if "tool_results" in t.content:
                parts += [_text(r.get("result")) for r in t.content["tool_results"]]
            else:
                if t.content.get("question"):
                    parts.append(render_turn(t))
                parts += [str(n) for n in t.content.get("notices") or []]
        if brief_at is not None:
            parts.append(self._with_the_word(self._render(turns[brief_at:])))
        elif self.phase == STOPPED if stopped is None else stopped:
            # a yes that is on record and goes on to no station (the clock stopped by a
            # fault in the moment of the question; the game's one rule refusing the seat)
            # is not told that its record "is not a yes": the game's own words, above,
            # have said why no station is taken
            # and a conversation the game closed with no answer taken (its director's seat
            # given up: carried fault 261) has no record at all, and the owner was told
            # nothing: neither sentence is true of it, and the game's words above stand alone
            yes = bool((a.get("consent") or {}).get("proceeds"))
            if not a.get("no_answer_taken"):
                parts.append(NO_STATION_AFTER_YES_WORDS if yes else NO_STATION_NOT_YES_WORDS)
        return "\n\n".join(p for p in parts if p)

    # -- handing the floor back, and the wait -------------------------------------------

    def _hand_back(
        self,
        name: str,
        args: dict[str, Any],
        raw: str,
        call_id: int | None,
        progress: Progress | None,
    ) -> tuple[str, bool]:
        """`say` and `stand_by`: the reply that hands the floor back (or, while the game
        has the floor, the model's own word, or the same wait continued), then the wait
        for the next turn. The result's first line says whose turn it is."""
        mark = len(self.seen)
        outs = self._outs
        if name == "say":
            text = " ".join(str(args.get("text") or "").split())
            a, new = self._send(Reply(text=text, raw=raw), hold=self.wait)
            if a.get("released"):
                return str(a.get("words") or ""), True
            if a.get("spoke"):
                did = (
                    f"Said while the game had the floor. {a.get('words')}"
                    if self.game.name == "director"
                    else f"Noted in your journal while the game had the floor. {a.get('words')}"
                )
            elif a.get("out_of_turn"):
                did = (
                    "Nothing said. "
                    + (str(a.get("words") or "") if a.get("interim") is None else "")
                ).strip()
            elif self.game.name == "director":
                # the director's words are its log's, never the play log's (package 67, R-21)
                did = (
                    "Written in the director's log, which no station and not the player reads."
                    if text
                    else "Nothing said."
                )
            else:
                did = "Noted in your journal, under your mark." if text else "Nothing said."
        else:
            a, new = self._send(Reply(calls=(ToolCall(name, args),), raw=raw), hold=self.wait)
            if a.get("released"):
                return str(a.get("words") or ""), True
            if a.get("out_of_turn"):
                did = self._continued(a, args)
            elif not a.get("standing_by"):
                return self._with_folds(self._result(a)), True  # not a stand-by: turn stays open
            else:
                # a stand-by taken ends the turn in the game, with no result (package 28c)
                until = (a.get("interim") or {}).get("until") or args.get("until")
                did = f"{STANDING_BY_WORDS}{until}{STAND_BY_AHEAD_WORDS}"
                if a.get("floor") == "model":  # a game that still waits for the turn's end
                    a, more = self._send(Reply())
                    new += more
        # what came before the model's own reply in the answer belongs to the turn it was
        # answering (a fold it had not read: shown, as past); what came after is new
        at = next((i for i, t in enumerate(new) if t.role == MODEL), None)
        past = self._unread(mark) + ([t for t in new[:at] if _is_sample(t)] if at else [])
        if past:
            did += (
                "\n\nBefore your reply reached the game, this was added to the turn you were "
                "answering (it is past now):\n\n" + self._render(past)
            )
        new = new[at + 1 :] if at is not None else new
        opened = [t for t in new if _is_sample(t)]
        if opened:
            return self._turn_open(opened, did), True
        if a.get("released"):
            return f"{wait_over(did)}\n\n{a.get('words') or ''}".strip(), True
        self._in_wait = True  # (left so where the game is found to hold no station: `_call`)
        got, a, waited = self._wait(call_id, progress)
        self._in_wait = False
        with self._out:  # a way out on its way to the game is let arrive
            left = self._outs != outs
        if left and not a.get("released"):
            # a way out went to the game while this call was held, perhaps after its
            # last poll had read a turn: the game is read once more, so that a station
            # released since is answered with the ending and not with that turn
            a = self.game.turns(wait=0)
            got += self._take(a)
        if a.get("released"):
            # the ending first: a turn that opened and was closed by the leaving (a way
            # out taken beside this call) is shown as what came, and is not called open
            parts = (wait_over(did), self._render(got), str(a.get("words") or ""))
            return "\n\n".join(p for p in parts if p), True
        if a.get("stopped") and not a.get("released"):
            # the clock stopped by a fault in the game: the words alone, and no turn to wait for
            self._clock_told = str(a["stopped"])
            return self._clock_told, True
        if a.get("exit"):
            # the owner ends the game: the station's last word asked (`remote.LAST_WORD_WORDS`),
            # the stand-by as it was; a turn that opened as it came is shown after it
            return "\n\n".join(p for p in (str(a["exit"]), self._render(got)) if p), True
        opened = [t for t in got if _is_sample(t)]
        if opened:
            return self._turn_open(opened, did), True
        floor = "The game has the floor; the next sample follows when your turn opens."
        interim = a.get("interim")
        # the wait's notable lines already given by an earlier result of the same wait
        # (package 58a, R-26): only the new ones are listed
        wait_key = (str(interim.get("since")), str(interim.get("until"))) if interim else ("", "")
        listed = self._listed[1] if self._listed[0] == wait_key else 0
        text = still_waiting(interim, waited, listed)
        if interim:
            self._listed = (wait_key, len(interim.get("lines") or []))
        return f"{floor}\n{did}\n\n{text}", bool(past)

    @staticmethod
    def _continued(a: dict[str, Any], args: dict[str, Any]) -> str:
        """A `stand_by` while the game has the floor: taken from now when the model was not
        standing by (package 31c: the bell it names is not skipped), in place of the one it
        stands by for when it asks another (package 68, R-28; the game's result says so), or
        the same wait goes on."""
        results = a.get("results") or []
        if results and a.get("stood_by"):
            return f"{results[-1].get('result')} Taken while the game had the floor."
        if results:  # refused in words (no such event)
            return str(results[-1].get("result") or "")
        interim = a.get("interim")
        if interim is None:  # paused, or no station: the game's words
            return str(a.get("words") or "")
        if interim.get("standing_by"):
            until = str(interim.get("until"))
            return f"{STANDING_ALREADY_WORDS}{until}{CONTINUES_WORDS}"
        return NOT_YET_WORDS

    def _turn_open(self, opened: list[Turn], did: str) -> str:
        first = opened[0].content
        line = f"Your turn is open: sample at {first.get('stamp')} ({first.get('reason')})."
        did = wait_over(did)  # said in the tense that is true now the turn is open
        body = self._render(opened)
        return f"{line}\n{did}\n\n{body}" if did else f"{line}\n\n{body}"

    def _wait(
        self, call_id: int | None, progress: Progress | None
    ) -> tuple[list[Turn], dict[str, Any], float]:
        """Poll the game for the next turn in slices of `slice_s`, up to the ceiling,
        stopping early when the call is cut off; a progress report every
        `progress_every`. Returns the turns that came, the last answer and the seconds
        waited."""
        t0 = time.monotonic()
        deadline = t0 + self.wait
        last_report = t0
        got: list[Turn] = []
        if call_id is not None:
            with self._book:
                self._waiting.add(call_id)
        try:
            while True:
                now = time.monotonic()
                a = self.game.turns(wait=max(0.0, min(self.slice_s, deadline - now)))
                new = self._take(a)
                got += new
                if a.get("released") or a.get("exit") or any(_is_sample(t) for t in new):
                    break
                if a.get("stopped") and a["stopped"] != self._clock_told:
                    break
                now = time.monotonic()
                if now >= deadline or self._is_cut(call_id):
                    break
                if progress is not None and now - last_report >= self.progress_every:
                    last_report = now
                    progress(now - t0, _progress_words(a.get("interim"), now - t0))
        finally:
            if call_id is not None:
                with self._book:
                    self._waiting.discard(call_id)
        return got, a, time.monotonic() - t0

    # -- the end ------------------------------------------------------------------------

    def close(self, why: str = "the client disconnected") -> None:
        with self.lock:
            if self.phase in (CONSENT, STATION):
                try:
                    a = self.game.release(why)
                    self.tell_owner(f"FreeSail: {a.get('words') or 'released.'}")
                except GameError as e:
                    self.tell_owner(f"FreeSail: the release did not reach the game: {e.words}")
                self.phase = STOPPED


def _lost_first(name: str, lost: list[tuple[str, str, bool, float]]) -> str:
    """The next call's result when a cut-off call's result brought something: that
    result first, and this call not run."""
    parts = [
        f"Your call to {name} was not run: your last call was cut off by the client before "
        "its result reached you, and that result comes first. Read it, then call again if "
        "you still want to."
    ]
    for tool, text, _, after in lost:
        # (a result that says its own call was not run is not headed "it was run": the
        # door's reader, on 47dc0cea, of a call refused as sent too soon and then cut)
        # (in its opening paragraph: where a turn had opened the result opens with the
        # turn, and says the call was not run on its second line)
        opening = text.partition("\n\n")[0]
        ran = "" if NOT_RUN_WORDS.format(name=tool) in opening else "; it was run"
        parts.append(
            f"== The result of your call to {tool}, cut off after {seconds_words(after)}{ran} "
            f"==\n{text}"
        )
    return "\n\n".join(parts)


def _lost_note(lost: list[tuple[str, str, bool, float]], wait_now: float | None = None) -> str:
    """A note after the next call's result when a cut-off call brought no turn. When
    the bridge has shortened its wait to the client's cut (package 37g), it says the wait
    as it is now."""
    tool, _, _, after = lost[-1]
    head = (
        f"\n\n(Your call to {tool} before this one was cut off by the client after "
        f"{seconds_words(after)}, before its result reached you; no turn had opened in it, "
        "so nothing was lost."
    )
    if wait_now is not None:
        return (
            f"{head} The bridge has shortened its wait to that: say and stand_by now hold a "
            f"call open for up to {seconds_words(wait_now)}, and then come back of "
            "themselves with what has been logged.)"
        )
    return (
        f"{head} If the client cuts every call about that long, the owner may "
        "start the bridge with a shorter --wait, 50 for a client that cuts at a minute.)"
    )


# ---------------------------------------------------------------------------
# The MCP wrapping
# ---------------------------------------------------------------------------


def _client(ctx: Context | None) -> tuple[str, str] | None:
    try:
        cp = ctx.session.client_params if ctx is not None else None
    except Exception:  # an in-process or stateless request without the handshake
        return None
    if cp is None or cp.client_info is None:
        return None
    return str(cp.client_info.name), str(cp.client_info.version)


def _raw_arguments(ctx: Context | None) -> dict[str, Any] | None:
    """The call's arguments as the client sent them, unknown names included, so the
    token scan reads every one and a tool can name an argument it does not take."""
    try:
        params = ctx.request_context.params if ctx is not None else None
    except Exception:
        return None
    if not params:
        return None
    args = params.get("arguments") if isinstance(params, dict) else None
    return dict(args) if isinstance(args, dict) else None


def _progress(ctx: Context | None) -> Progress | None:
    """A reporter the worker thread calls while a call is held open: an MCP progress
    notification on the call (`Context.report_progress`, which sends nothing when the
    client asked for no progress). A report that cannot be sent (the call cut off, the
    session gone) is let pass."""
    if ctx is None:
        return None

    def report(waited: float, words: str) -> None:
        try:
            anyio.from_thread.run(ctx.report_progress, waited, None, words)
        except Exception:  # the call is over or the session gone: nothing to tell
            pass

    return report


def _tool(bridge: Bridge, name: str, description: str, schema: dict[str, Any], params: list[str]):
    async def fn(ctx: Context, **kwargs: Any) -> str:
        args = _raw_arguments(ctx)
        if args is None:
            args = {k: v for k, v in kwargs.items() if v is not None}
        # before anything is waited for, as the call arrived: its number in the order of
        # arrival, and the mark of what had been given
        ticket, sent_at = bridge.arrive(), bridge.given()
        try:
            # a long result's next part comes first
            part = await bridge.part_for(name, args, ticket)
            if part is not None:
                return part
            call_id = bridge.begin_call()
            call = functools.partial(
                bridge.call,
                name,
                args,
                _client(ctx),
                call_id=call_id,
                progress=_progress(ctx),
                sent_at=sent_at,
                ticket=ticket,
            )
            run = functools.partial(_with_pictures, bridge, call)
            try:
                # the call runs on a worker thread; a cancellation from the client leaves
                # it to finish there and marks it cut off, so its result goes to the next
                out = await anyio.to_thread.run_sync(run, abandon_on_cancel=True)
            except anyio.get_cancelled_exc_class():
                bridge.cut_off(call_id)
                raise
            except BaseException:
                bridge.delivered(call_id)  # (nothing of it is on its way any more)
                raise
        finally:
            bridge.passed(ticket)  # (if it never had its try: a part, or cut before it)
        bridge.delivered(call_id)  # no await after this: the SDK answers the call now
        bridge.after_a_way_out(name, args)
        return bridge.served(name, out, args)

    fn.__signature__ = inspect.Signature(  # type: ignore[attr-defined]
        [inspect.Parameter("ctx", inspect.Parameter.POSITIONAL_OR_KEYWORD, annotation=Context)]
        + [
            inspect.Parameter(p, inspect.Parameter.KEYWORD_ONLY, annotation=Any, default=None)
            for p in params
        ],
        return_annotation=str,
    )
    tool = McpTool.from_function(
        fn,
        name=name,
        description=description,
        structured_output=False,
        meta=dict(RESULT_ALLOWANCE),
    )
    tool.parameters = schema  # the table's own words, as the local runner sends them
    return tool


RESOURCE_TOPICS: dict[str, str] = {
    "contents": "contents",
    "primer": "primer",
    "catalogue": "catalogue",
    "grammar": "grammar",
    "the-ship": "the ship",
    "standing-orders": "standing orders",
    "tools": "tools",
}


def _raw_of(name: str, args: Any) -> str:
    """A call as the client sent it, for the token scan: its name and every argument, a
    null one's name included."""
    return json.dumps(
        {"tool": name, "arguments": args or {}}, ensure_ascii=False, sort_keys=True, default=str
    )


class _Server(MCPServer):
    """The SDK's server, with one thing more (package 117): a call to a tool it does not
    list is not refused by the SDK before the game sees it, but goes to the game through
    the bridge as one reply, so that the token in its name or any of its arguments is read
    first, as at every door; the game then refuses the tool in words."""

    bridge: Bridge

    async def call_tool(self, name: str, arguments: dict[str, Any], context: Any = None) -> Any:
        if self._tool_manager.get_tool(name) is not None:
            return await super().call_tool(name, arguments, context)
        from mcp.types import CallToolResult, TextContent

        bridge = self.bridge
        given = dict(arguments or {})
        # (a long result's parts, on this road as on a listed tool's: the door's reader
        # found a first call to an unlisted name bringing a captain's brief whole)
        ticket, sent_at = bridge.arrive(), bridge.given()
        try:
            part = await bridge.part_for(name, given, ticket)
            if part is not None:
                return CallToolResult(content=[TextContent(type="text", text=part)])
            call_id = bridge.begin_call()
            call = functools.partial(
                bridge.call, name, given, None, call_id=call_id, sent_at=sent_at, ticket=ticket
            )
            try:
                out = await anyio.to_thread.run_sync(call, abandon_on_cancel=True)
            except anyio.get_cancelled_exc_class():
                bridge.cut_off(call_id)  # (as on a listed tool's road: its result is kept)
                raise
        finally:
            bridge.passed(ticket)
        bridge.delivered(call_id)
        bridge.after_a_way_out(name, given)
        return CallToolResult(
            content=[TextContent(type="text", text=bridge.served(name, str(out), given))]
        )


def _game_tool_names(director: bool) -> Any:
    return tools.tool_names(
        pictures=True,  # the pictures this door carries (42)
        director=director,  # its own tools, and the chart's words for it (50)
    )


def offers_take_up(*, launched: bool, director: bool) -> bool:
    """Whether a bridge's station is one the desk keeps (`remote.Desk._keeps`): not one of a
    session the harbour started, nor the director's."""
    return not launched and not director


def offered_names(*, launched: bool, harbour: bool, director: bool = False) -> list[str]:
    """The names of every tool this bridge offers, in the order it lists them: the
    game's own for the door, `say`, and for a seat a command-line agent's session was
    started for, `get_brief` (`launched`) and `ask_owner` (`harbour`: the harbour started
    it). The one list of them: `build` offers these and no other, and a door that reads
    its program's own report of a session's tools judges them by it."""
    offered = _game_tool_names(director)
    names = [name for name in tools.TOOLS if name in offered] + ["say"]
    if offers_take_up(launched=launched, director=director):
        names.append(TAKE_UP)
    if launched:
        names.append("get_brief")
    if harbour:
        names.append("ask_owner")
    return names


def build_server(bridge: Bridge) -> MCPServer:
    """The MCP server over a bridge: package 27's tools with their own names and words,
    `say`, the library as resources (read from the game), the brief as a prompt and a
    resource, and `keep_watch`, a prompt for the owner to start a watch with."""
    director = bridge.game.name == "director"
    offered = _game_tool_names(director)
    mcp_tools = [
        _tool(bridge, name, *described(name, director=director), list(t.params))
        for name, t in tools.TOOLS.items()
        if name in offered
    ]
    mcp_tools.append(_tool(bridge, "say", SAY_DESCRIPTION, SAY_SCHEMA, ["text"]))
    if offers_take_up(launched=bridge.launched, director=director):
        mcp_tools.append(_tool(bridge, TAKE_UP, TAKE_UP_DESCRIPTION, TAKE_UP_SCHEMA, ["word"]))
    if bridge.launched:
        # a seat the harbour started through a command-line agent (package 148): its
        # opening words name this tool as the way to the brief
        mcp_tools.append(
            _tool(
                bridge,
                "get_brief",
                "Read the harness's brief for the station this session was started for: the "
                "consent brief first where consent is not on record, else the station's "
                "brief. Reading it asks the game for the station.",
                {"type": "object", "properties": {}, "required": []},
                [],
            )
        )
    if bridge.harbour_mcp:
        mcp_tools.append(
            _tool(
                bridge,
                "ask_owner",
                "Ask the FreeSail owner a question before deciding whether to take part. "
                "Omit question to keep waiting for the owner's reply.",
                {"type": "object", "properties": {"question": {"type": "string"}}},
                ["question"],
            )
        )
    srv = _Server(
        "freesail",
        instructions=LAUNCHED_INSTRUCTIONS if bridge.launched else INSTRUCTIONS,
        tools=mcp_tools,
    )
    srv.bridge = bridge

    @srv.resource(
        "freesail://brief",
        name="brief",
        description="The harness's brief: what the model connected here meets first.",
        mime_type="text/plain",
    )
    def brief_resource() -> str:
        return bridge.brief_resource()

    def page_of(topic: str) -> Callable[[], str]:
        def page() -> str:
            return bridge.library(topic, "" if topic == "contents" else "all")

        return page

    for slug, topic in RESOURCE_TOPICS.items():
        srv.resource(
            f"freesail://library/{slug}",
            name=f"library: {topic}",
            description=f"The reference library: {topic}.",
            mime_type="text/plain",
        )(page_of(topic))

    @srv.resource(
        "freesail://library/primer/{chapter}",
        name="library: a primer chapter",
        description="A chapter of the Sailing Master's Primer, by number or name.",
        mime_type="text/plain",
    )
    def primer_chapter(chapter: str) -> str:
        return bridge.library(f"primer {chapter}", "all")

    @srv.prompt(
        name="brief",
        description="The harness's brief for the model: the consent brief, or the station's.",
    )
    def brief_prompt(ctx: Context) -> str:
        return bridge.brief_prompt(_client(ctx))

    @srv.prompt(
        name="keep_watch",
        description="Ask the model to connect to the FreeSail game and keep watch.",
    )
    def keep_watch() -> str:
        return KEEP_WATCH

    @srv.prompt(
        name="take_the_watch",
        description=(
            "Ask the model to connect to the FreeSail game as the officer of the watch and "
            "wait for the captain's word (the bridge started with --station officer)."
        ),
    )
    def take_the_watch() -> str:
        return TAKE_THE_WATCH

    @srv.prompt(
        name="take_command",
        description=(
            "Ask the model to connect to the FreeSail game as the captain and command her "
            "by her brief (the bridge started with --station captain; package 40)."
        ),
    )
    def take_command() -> str:
        return TAKE_COMMAND

    @srv.prompt(
        name="direct",
        description=(
            "Ask the model to connect to the FreeSail game as the director, above the game, "
            "and shape the voyage through world orders by the player's brief (the bridge "
            "started with --station director; package 50)."
        ),
    )
    def direct() -> str:
        return DIRECT

    return srv


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="FreeSail: the MCP bridge to a running game")
    ap.add_argument(
        "--game",
        default=DEFAULT_GAME,
        help=f"the running game's address (default {DEFAULT_GAME}, the browser game)",
    )
    ap.add_argument(
        "--model-name",
        required=True,
        help="the exact name of the model behind the client, which names its consent record",
    )
    ap.add_argument(
        "--station",
        default="watcher",
        help=(
            "the station asked for, by its name aboard: the watcher, the officer of the "
            "watch ('officer', package 37), the captain (package 40), the master, the "
            "lookout or a passenger (package 41), or the director above the game (package "
            "50, when the game has a brief for one); the game refuses in words a station "
            "the ship has not got"
        ),
    )
    ap.add_argument(
        "--ship",
        default="",
        help=(
            "the other ship the station is on, by her name or id (package 43; spec M6 §20): "
            "a model captain of a vessel with a captain of her own (an intent), kept across "
            "the far-detail switch"
        ),
    )
    ap.add_argument(
        "--cadence",
        choices=list(CADENCES),
        default=None,
        help=(
            "this seating's cadence (spec M6 §12): 'glass' (every glass and on the notable "
            "and urgent events, the default), 'watch' (every watch and on them), or "
            "'events' (on events only); the station's own lines are kept whatever it is"
        ),
    )
    ap.add_argument(
        "--wait",
        type=float,
        default=DEFAULT_WAIT_S,
        help=(
            "the most real seconds say and stand_by hold a call open for the next turn "
            f"(default {DEFAULT_WAIT_S:g}, under the desktop clients' sixty-second cut; at "
            f"most {WAIT_CEILING_MAX_S:g}; 200 for a client that holds a call four minutes)"
        ),
    )
    ap.add_argument("--session", choices=("play", "test"), default="play")
    ap.add_argument("--ask-again", action="store_true", help="put the consent question again")
    ap.add_argument("--mcp-seat", type=int, help=argparse.SUPPRESS)
    ap.add_argument("--mcp-game", default="", help=argparse.SUPPRESS)
    ap.add_argument("--harbour-mcp", default="", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    game = GameClient(args.game, args.station, ship=args.ship)
    bridge = Bridge(
        game,
        args.model_name,
        wait=args.wait,
        session_kind=args.session,
        ask_again=args.ask_again,
        cadence=args.cadence or "",
        mcp_seat=args.mcp_seat,
        mcp_game=args.mcp_game,
        harbour_mcp=args.harbour_mcp,
    )
    server = build_server(bridge)
    _to_stderr(
        f"FreeSail MCP bridge for {args.model_name}, to the game at {args.game}. Waiting for "
        "the client on stdio."
    )
    try:
        server.run("stdio")
    except KeyboardInterrupt:
        pass
    finally:
        bridge.close()
        game.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
