"""The door probe (package 152, step 1; carried fault 376): a small MCP server that needs
no game and nothing but Python, which finds out how long a client lets a tool call run,
whether it takes a call as a task, and whether it brings its model back when the wait ends.

    python tools/door_probe.py [--as NAME] [--only-older]

A client starts it as it starts the game's own bridge, over stdio. It offers four tools:

- `hold(minutes)`: one call held open that long, with a progress notification every
  `BEAT_S` seconds where the client asks for progress. If the client cuts it, the log says
  after how long.
- `wait_as_task(minutes)`: the same wait as a task of the MCP tasks extension, if and only
  if the client declared tasks on that call; else a sentence saying that it did not.
- `woken(code)`: every wait's result holds a code and asks the model to pass it here at
  once. That call is how the program knows that the result reached a model, and how soon.
- `report()`: the last line of the log, in the chat.

**The log** is `door_probe_log.txt`, beside this file. It holds what the client declares
(the protocol revision, its name and version, the names of its capabilities) and the time
of each call, its end and any cancellation; never a word that anyone wrote. After every
change its **last line** says what has been seen so far, for each client and entry
(`verdict`): that line is all the owner reads. Several of these programs may write to one
log (a client may start one for each of its windows); the line is worked out from all.

**A program that is killed cannot say so.** While a call is held a `beat` is written every
`BEAT_S` seconds; a held call whose beats have stopped with no end is said to have been
stopped with its program, between its last beat and the next.

It speaks both of the protocol's eras: the `initialize` handshake (revisions to 2025-11-25)
and revision 2026-07-28, where each request carries what the client declares. It is written
on the standard library alone so that nothing stands between the log and what the client
sent. `--as` puts a short name in the log, to tell two entries of the same program apart.

**Two guises** (the lead, 25 December 2026: the desktop app's log judged the game's door
"legacy" at every start, seemingly before asking it anything). As it stands the program
speaks both eras; with `--only-older` it knows the handshake alone and answers a client that
asks for the later revision as an old server would, "Method not found". One trial in each
shows whether the app's judgement turns on what a server says. The log holds each of the
client's first messages by its method, and for the two that open a connection the revision
asked for and what was answered.

**Which road started it.** A desktop app may start a server by more than one road, and they
need not treat it alike. Each start writes the names of the programs above this one, the
names (never the values) of the environment's variables that a client or the protocol sets,
and the last part of the working folder's name; where that folder is the user's own home,
whose name is a person's, it says `(home)` instead.

`tests/test_door_probe.py` drives it with stand-in clients.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
import uuid
from collections.abc import Callable, Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

LOG = Path(__file__).resolve().with_name("door_probe_log.txt")
LAST = "SO FAR: "  # how the line the owner reads begins

HANDSHAKE = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")
MODERN = "2026-07-28"
META = "io.modelcontextprotocol/"
TASKS = META + "tasks"

# A progress notification and a beat in the log, this often while a call is held: the
# game's own bridge's interval (`mcp_server.PROGRESS_EVERY_S`), so that what is measured
# here is what the bridge would meet
BEAT_S = 15.0
# How long after a result was sent the program waits for `woken` before it says that no
# model has come back (judgement: a model that has been given a result calls within
# seconds, and a minute or two allows for a slow one)
SILENT_AFTER_S = 120.0
# A held call with no beat for this many intervals was stopped with its program
BEATS_MISSED = 3
MINUTES_AT_MOST = 600.0
# A finished task is kept an hour more than its wait, as the clients' own pages ask
TASK_KEPT_S = 3600.0
TASK_POLL_MS = 5000

# The environment's variables whose names are written at a start, by how they begin
VARIABLES = ("ANTHROPIC", "CLAUDE", "COWORK", "ELECTRON", "MCP")
ANCESTORS_AT_MOST = 8
FIRST_MESSAGES = 12  # how many of the client's first messages are written by their method

# The places of a desktop app a model may be seated from: a client may give one name from
# all of them, so the sentence the owner types says which it is typed in
PLACES = ("chat", "cowork", "code")
WAIT = {
    "type": "object",
    "properties": {
        "minutes": {"type": "number", "description": "how long to wait, in minutes"},
        "place": {
            "type": "string",
            "enum": list(PLACES),
            "description": "where in the app this conversation is, as the user says it",
        },
    },
    "required": ["minutes"],
}
TOOLS = [
    {
        "name": "hold",
        "description": "Hold this one call open for the given minutes, then answer. It "
        "measures how long the client lets a call run. Call it once and wait for it.",
        "inputSchema": WAIT,
    },
    {
        "name": "wait_as_task",
        "description": "Wait the given minutes as a background task, if this client "
        "declares MCP tasks; if it does not, answer at once saying so. Call it once.",
        "inputSchema": WAIT,
    },
    {
        "name": "woken",
        "description": "Call this as soon as you have the result of hold or wait_as_task, "
        "with the code that result gives. Never call it before.",
        "inputSchema": {
            "type": "object",
            "properties": {"code": {"type": "string", "description": "the code in the result"}},
            "required": ["code"],
        },
    },
    {
        "name": "report",
        "description": "What the probe has seen so far, in one line. Give it to the user as it is.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def length(seconds: float) -> str:
    """Seconds under ten minutes, minutes under two hours, else hours."""
    if seconds < 600:
        return f"{seconds:.0f} seconds"
    if seconds < 7200:
        return f"{seconds / 60:.0f} minutes"
    return f"{seconds / 3600:.1f} hours"


# ---------------------------------------------------------------------------
# What the log shows
# ---------------------------------------------------------------------------


def events_of(lines: Iterable[str]) -> list[dict[str, Any]]:
    """The log's events; a line that is not one (the lines for the owner, a line cut
    short by a kill) is passed over."""
    out = []
    for line in lines:
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def _outcome(call: dict[str, Any], now: float) -> str:
    """One wait in words, from what the log holds of it."""
    asked = length(call["minutes"] * 60)
    task = call["tool"] == "wait_as_task"
    what = f"a task of {asked}" if task else f"a call held for {asked}"
    how, after = call.get("how"), call.get("after", 0.0)
    if how == "no task":
        return "no task could be given, since the client did not declare tasks on the call"
    if how == "cut":
        return f"{what} was CUT by the client after {length(after)}"
    if how == "closed":
        return f"{what} was STOPPED after {length(after)}, when the client closed the program"
    if how is None:
        beat = call.get("beat", 0.0)
        if now - call["at"] - beat <= BEATS_MISSED * call["every"]:
            return f"{what} is still going, after {length(max(0.0, now - call['at']))}"
        if task:
            return (
                f"{what} was not asked after to its end: the client last asked after "
                f"{length(beat)}, or its program was stopped then"
            )
        return (
            f"{what} was STOPPED with its program, between {length(beat)} and "
            f"{length(beat + call['every'])}"
        )
    ran = f"{what} ran to its end"
    if "woken" in call:
        return f"{ran}, and the model CAME BACK {length(call['woken'])} after"
    if call.get("silent") or now - call["at"] - after > call["silent_after"]:
        return f"{ran}, but no model has come back with its code"
    return f"{ran}, and the model has not come back yet"


def verdict(events: list[dict[str, Any]], now: float) -> str:
    """What has been seen so far, in one line: for each client (its name, version,
    revision and entry, and the place it was told) the last of each kind of wait."""
    calls: dict[str, dict[str, Any]] = {}
    clients: dict[tuple[str, ...], dict[str, Any]] = {}
    connected: dict[tuple[str, ...], None] = {}
    for e in events:
        kind = e.get("event")
        if kind == "client":
            connected.setdefault((e["client"], e["revision"], e.get("entry", "")))
        elif kind == "call":
            calls[e["call"]] = dict(e)
            who = (e["client"], e["revision"], e.get("entry", ""))
            clients.setdefault((*who, e.get("place", "")), {})[e["tool"]] = e["call"]
        elif kind in ("beat", "end", "woken", "silent") and e.get("call") in calls:
            call = calls[e["call"]]
            if kind == "beat":
                call["beat"] = e["after"]
            elif kind == "end":
                call.setdefault("how", e["how"])
                call.setdefault("after", e["after"])
            else:
                call.setdefault(kind, e.get("after", True))
    for who in connected:  # (one that has tried no wait is still said)
        if not any(tried[:3] == who for tried in clients):
            clients[(*who, "")] = {}
    if not clients:
        return "no client has spoken to the probe yet."
    parts = []
    for (name, revision, entry, place), waits in clients.items():
        head = f"{place}: {name}" if place else name
        head += f", revision {revision}" + (f", entry '{entry}'" if entry else "")
        said = [_outcome(calls[waits[t]], now) for t in ("hold", "wait_as_task") if t in waits]
        parts.append(f"[{head}] {'; '.join(said) if said else 'connected, no wait tried yet'}.")
    return " ".join(parts)


def names_only(value: Any, depth: int = 4) -> Any:
    """What a client declares, as the names of its keys: no text it holds is kept."""
    if isinstance(value, dict) and depth:
        return {str(k)[:80]: names_only(v, depth - 1) for k, v in value.items()}
    return value if value is None or isinstance(value, bool | int | float) else "..."


# ---------------------------------------------------------------------------
# The server
# ---------------------------------------------------------------------------


def _processes() -> dict[int, tuple[int, str]]:
    """Every process this one may see: its parent's number and its program's name."""
    if sys.platform == "win32":
        return _windows_processes()
    listed = subprocess.run(
        ["ps", "-A", "-o", "pid=,ppid=,comm="], capture_output=True, text=True, timeout=5
    ).stdout
    rows = (line.split(None, 2) for line in listed.splitlines())
    return {int(r[0]): (int(r[1]), r[2].rsplit("/", 1)[-1]) for r in rows if len(r) == 3}


def _windows_processes() -> dict[int, tuple[int, str]]:
    import ctypes
    from ctypes import wintypes

    class Entry(ctypes.Structure):  # PROCESSENTRY32W
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", wintypes.LONG),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.WCHAR * 260),
        ]

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    for step in (k.Process32FirstW, k.Process32NextW):
        step.argtypes, step.restype = [wintypes.HANDLE, ctypes.POINTER(Entry)], wintypes.BOOL
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    shot = k.CreateToolhelp32Snapshot(2, 0)  # TH32CS_SNAPPROCESS
    out: dict[int, tuple[int, str]] = {}
    entry = Entry(dwSize=ctypes.sizeof(Entry))
    try:
        more = k.Process32FirstW(shot, ctypes.byref(entry))
        while more:
            out[entry.th32ProcessID] = (entry.th32ParentProcessID, entry.szExeFile)
            more = k.Process32NextW(shot, ctypes.byref(entry))
    finally:
        k.CloseHandle(shot)
    return out


def started_by() -> list[str]:
    """The programs above this one, nearest first, by name alone; empty where the system
    will not say (nothing the probe measures rests on it)."""
    try:
        seen, names, pid = _processes(), [], os.getppid()
        while pid in seen and len(names) < ANCESTORS_AT_MOST:
            above, name = seen.pop(pid)
            names.append(name[:60])
            pid = above
        return names
    except Exception:
        return []


def folder_name() -> str:
    """The last part of the working folder's name, never the user's own (their home)."""
    try:
        here = Path.cwd().resolve()
        if here == Path.home().resolve():
            return "(home)"
    except (OSError, RuntimeError):
        return "(not known)"
    return here.name or "(the root)"


class Refused(Exception):
    """A request answered with a JSON-RPC error."""

    def __init__(self, code: int, message: str, data: Any = None):
        super().__init__(message)
        self.error = {"code": code, "message": message} | ({"data": data} if data else {})


class Probe:
    """One run of the program: the requests it is sent, the waits it holds, its log.
    `send` writes one message to the client."""

    def __init__(
        self,
        send: Callable[[dict[str, Any]], None],
        log: Path = LOG,
        entry: str = "",
        beat_s: float = BEAT_S,
        silent_after_s: float = SILENT_AFTER_S,
        only_older: bool = False,
    ):
        self.send, self.log, self.entry = send, log, entry
        self.beat_s, self.silent_after_s = beat_s, silent_after_s
        self.only_older = only_older
        self.messages = 0
        self.run = uuid.uuid4().hex[:6]
        self.lock = threading.RLock()
        self.client, self.revision, self.caps = "a client that gave no name", "", {}
        self.told: Any = None  # the last `client` event written, so that each is once
        self.held: dict[Any, tuple[threading.Event, dict[str, Any]]] = {}  # by request id
        self.tasks: dict[str, dict[str, Any]] = {}

    def begin(self) -> None:
        """The program has started: by what road, and in which guise."""
        self.write(
            "started",
            entry=self.entry,
            guise="only older" if self.only_older else "both eras",
            pid=os.getpid(),
            started_by=started_by(),
            variables=sorted(k[:80] for k in os.environ if k.upper().startswith(VARIABLES)),
            folder=folder_name(),
        )
        # a wait of an earlier program that has no end yet: it may have been killed with it
        # a moment ago, which only the want of its next beats can show, so the line for the
        # owner is written again once they are missed
        events = self.events()
        ended = {e.get("call") for e in events if e["event"] == "end"}
        if any(e["event"] == "call" and e["call"] not in ended for e in events):
            again = threading.Timer((BEATS_MISSED + 1) * self.beat_s, self.write, ("looked again",))
            again.daemon = True
            again.start()

    # -- the log --------------------------------------------------------------------------

    def write(self, event: str, **fields: Any) -> None:
        """An event, and after it the line for the owner (not after a beat)."""
        at = time.time()
        stamp = datetime.fromtimestamp(at, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        line = json.dumps({"utc": stamp, "at": at, "run": self.run, "event": event, **fields})
        try:
            with self.lock, open(self.log, "a", encoding="utf-8") as f:
                f.write(line + "\n")
                if event != "beat":
                    f.flush()
                    f.write(f"{LAST}{self.so_far()}\n")
        except OSError:
            print("door probe: its log could not be written", file=sys.stderr, flush=True)

    def events(self) -> list[dict[str, Any]]:
        try:
            return events_of(self.log.read_text(encoding="utf-8").splitlines())
        except OSError:
            return []

    def so_far(self) -> str:
        return verdict(self.events(), time.time())

    # -- a message from the client -------------------------------------------------------

    def receive(self, message: Any) -> None:
        if not isinstance(message, dict) or "method" not in message:
            return
        method = str(message["method"])
        params = message.get("params") if isinstance(message.get("params"), dict) else {}
        self.messages += 1
        if self.messages <= FIRST_MESSAGES:
            self.write("message", n=self.messages, method=method[:60], sends=sorted(params))
        if "id" not in message:
            if method == "notifications/cancelled":
                self.cancelled(params.get("requestId"))
            return
        rid = message["id"]
        try:
            modern = self.who(method, params)
            result = self.answer(rid, method, params, modern)
        except Refused as e:
            if method in ("initialize", "server/discover"):
                self.opening(method, params, f"refused, {e.error['code']}")
            self.send({"jsonrpc": "2.0", "id": rid, "error": e.error})
            return
        if method in ("initialize", "server/discover"):
            self.opening(method, params, result.get("protocolVersion") or MODERN)
        if result is not None:  # (None: a held call, answered later or never)
            self.reply(rid, result, modern)

    def opening(self, method: str, params: dict[str, Any], answered: str) -> None:
        """How the client opened the connection: the revision it asked for, and the answer."""
        meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
        asked = params.get("protocolVersion") or meta.get(META + "protocolVersion")
        self.write("opening", method=method, asked=str(asked)[:40], answered=answered)

    def reply(self, rid: Any, result: dict[str, Any], modern: bool) -> None:
        if modern:
            result = {"resultType": "complete"} | result
        self.send({"jsonrpc": "2.0", "id": rid, "result": result})

    def who(self, method: str, params: dict[str, Any]) -> bool:
        """What the client declares, with this request or at the handshake, written when
        it is new; whether the request is of the later era."""
        meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
        later = META + "protocolVersion" in meta and method != "initialize"
        modern = later and not self.only_older
        if modern:
            revision = str(meta[META + "protocolVersion"])
            if revision != MODERN:
                raise Refused(
                    -32022,
                    "Unsupported protocol version",
                    {"supported": [MODERN], "requested": revision},
                )
            info, caps = meta.get(META + "clientInfo"), meta.get(META + "clientCapabilities")
            self.revision = revision
        elif method == "initialize":
            info, caps = params.get("clientInfo"), params.get("capabilities")
            asked = str(params.get("protocolVersion"))
            self.revision = asked if asked in HANDSHAKE else HANDSHAKE[-1]
        else:
            return False
        if isinstance(info, dict):
            self.client = f"{info.get('name')} {info.get('version')}"[:120]
        self.caps = caps if isinstance(caps, dict) else {}
        new = {
            "client": self.client,
            "revision": self.revision,
            "entry": self.entry,
            "declares": names_only(self.caps),
            "tasks": self.declares_tasks(),
        }
        if new != self.told:
            self.told = new
            self.write("client", **new)
        return modern

    def declares_tasks(self) -> bool:
        """The tasks extension, on revision 2026-07-28 alone (the older form of tasks, a
        capability named `tasks`, shows in the log under `declares`)."""
        extensions = self.caps.get("extensions")
        return self.revision == MODERN and isinstance(extensions, dict) and TASKS in extensions

    def answer(
        self, rid: Any, method: str, params: dict[str, Any], modern: bool
    ) -> dict[str, Any] | None:
        server = {"name": "door-probe", "version": "1"}
        if method == "initialize":
            return {
                "protocolVersion": self.revision,
                "capabilities": {"tools": {}},
                "serverInfo": server,
            }
        if method == "server/discover" and modern:
            return {
                "supportedVersions": [MODERN],
                "capabilities": {"tools": {}, "extensions": {TASKS: {}}},
                "ttlMs": 0,
                "cacheScope": "private",
                "_meta": {META + "serverInfo": server},
            }
        if method == "ping" and not modern:
            return {}
        if method == "tools/list":
            return {"tools": TOOLS} | ({"ttlMs": 0, "cacheScope": "private"} if modern else {})
        if method == "tools/call":
            return self.tool(rid, params, modern)
        if method in ("tasks/get", "tasks/update", "tasks/cancel") and modern:
            return self.task(method, str(params.get("taskId")))
        raise Refused(-32601, "Method not found")

    # -- the tools -----------------------------------------------------------------------

    def tool(self, rid: Any, params: dict[str, Any], modern: bool) -> dict[str, Any] | None:
        name = params.get("name")
        args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        if name == "report":
            return said(self.so_far())
        if name == "woken":
            return self.woken(str(args.get("code") or "").strip().lower())
        if name not in ("hold", "wait_as_task"):
            raise Refused(-32602, "Unknown tool")
        minutes = args.get("minutes")
        if (
            isinstance(minutes, bool)
            or not isinstance(minutes, int | float)
            or not 0 < minutes <= MINUTES_AT_MOST
        ):
            return said(f"Give minutes, a number above 0 and at most {MINUTES_AT_MOST:g}.", True)
        meta = params.get("_meta") if isinstance(params.get("_meta"), dict) else {}
        token = meta.get("progressToken")
        call = uuid.uuid4().hex[:6]
        tasks = modern and self.declares_tasks()
        self.write(
            "call",
            call=call,
            tool=name,
            minutes=minutes,
            place=args.get("place") if args.get("place") in PLACES else "",
            client=self.client,
            revision=self.revision,
            entry=self.entry,
            tasks=tasks,
            progress=token is not None,
            every=self.beat_s,
            silent_after=self.silent_after_s,
        )
        wait = {"call": call, "start": time.monotonic(), "seconds": minutes * 60.0}
        if name == "hold":
            stop = threading.Event()
            with self.lock:
                self.held[rid] = (stop, wait)
            threading.Thread(
                target=self.hold, args=(rid, token, stop, wait, modern), daemon=True
            ).start()
            return None
        if not tasks:
            self.write("end", call=call, how="no task", after=0.0)
            return said(
                "This client did not declare MCP tasks on this call, so no task was given and "
                "nothing was waited for. Tell the user so."
            )
        wait |= {"id": uuid.uuid4().hex, "created": time.time(), "polls": 0, "beat": 0.0}
        with self.lock:
            self.tasks[wait["id"]] = wait
        return self.told_of(wait) | {"resultType": "task"}

    def result(self, wait: dict[str, Any]) -> dict[str, Any]:
        return said(
            f"The wait is over: it lasted {length(wait['seconds'])}. Now, before anything "
            f"else, call the tool woken with the code {wait['call']}; then call report and "
            "give the user its line as it is."
        )

    def hold(
        self, rid: Any, token: Any, stop: threading.Event, wait: dict[str, Any], modern: bool
    ) -> None:
        """One held call, on a thread of its own: a beat and a progress notification
        every `beat_s`, until its time is up or it is stopped."""
        start, seconds = wait["start"], wait["seconds"]
        beats = 1
        while True:
            left = start + seconds - time.monotonic()
            to_beat = start + beats * self.beat_s - time.monotonic()
            if stop.wait(max(0.0, min(left, to_beat))):
                return  # (its end was written by what stopped it)
            after = time.monotonic() - start
            if after >= seconds:
                break
            beats += 1
            self.write("beat", call=wait["call"], after=round(after, 1))
            if token is not None:
                params = {
                    "progressToken": token,
                    "progress": round(after, 1),
                    "total": seconds,
                    "message": f"Waiting: {length(after)} so far.",
                }
                with self.lock:  # (nothing is sent of a call that has been cut)
                    if rid in self.held:
                        self.send(
                            {"jsonrpc": "2.0", "method": "notifications/progress", "params": params}
                        )
        with self.lock:
            if self.held.pop(rid, None) is None:
                return
        # written before it is sent, so that `woken` never comes before the end it is of
        self.ended(wait, "answered")
        self.reply(rid, self.result(wait), modern)

    def ended(self, wait: dict[str, Any], how: str) -> None:
        self.write(
            "end", call=wait["call"], how=how, after=round(time.monotonic() - wait["start"], 1)
        )
        if how in ("answered", "result taken"):
            timer = threading.Timer(self.silent_after_s, self.silent, (wait["call"],))
            timer.daemon = True
            timer.start()

    def silent(self, call: str) -> None:
        if not any(e["event"] == "woken" and e.get("call") == call for e in self.events()):
            self.write("silent", call=call)

    def woken(self, code: str) -> dict[str, Any]:
        """A model has read the result that held this code."""
        ends = {
            e["call"]: e["at"]
            for e in self.events()
            if e["event"] == "end" and e["how"] in ("answered", "result taken")
        }
        if code not in ends:
            return said("No finished wait has that code.", True)
        self.write("woken", call=code, after=round(time.time() - ends[code], 1))
        return said("Noted. Now call report and give the user its line as it is.")

    def cancelled(self, rid: Any) -> None:
        with self.lock:
            held = self.held.pop(rid, None) if isinstance(rid, str | int) else None
        if held is not None:
            held[0].set()
            self.ended(held[1], "cut")

    def closed(self) -> None:
        """The client closed the program's input."""
        with self.lock:
            held, self.held = list(self.held.values()), {}
            going = [t for t in self.tasks.values() if "ended" not in t]
        for stop, wait in held:
            stop.set()
            self.ended(wait, "closed")
        for wait in going:
            self.ended(wait, "closed")
        self.write("closed")

    # -- tasks ---------------------------------------------------------------------------

    def told_of(self, wait: dict[str, Any]) -> dict[str, Any]:
        """A task as the protocol tells of one."""
        over = time.monotonic() >= wait["start"] + wait["seconds"]
        status = wait.get("ended") or ("completed" if over else "working")
        stamp = "%Y-%m-%dT%H:%M:%SZ"
        out: dict[str, Any] = {
            "taskId": wait["id"],
            "status": status,
            "createdAt": datetime.fromtimestamp(wait["created"], UTC).strftime(stamp),
            "lastUpdatedAt": datetime.now(UTC).strftime(stamp),
            "ttlMs": int((wait["seconds"] + TASK_KEPT_S) * 1000),
            "pollIntervalMs": TASK_POLL_MS,
        }
        if status == "completed":
            out["result"] = self.result(wait)
        return out

    def task(self, method: str, task_id: str) -> dict[str, Any]:
        if not self.declares_tasks():
            needs = {"requiredCapabilities": {"extensions": {TASKS: {}}}}
            raise Refused(-32021, "Missing required client capability", needs)
        with self.lock:
            wait = self.tasks.get(task_id)
        if wait is None:
            self.write("unknown task", method=method)
            raise Refused(-32602, "Unknown task")
        after = time.monotonic() - wait["start"]
        if method == "tasks/cancel":
            if "ended" not in wait and after < wait["seconds"]:
                wait["ended"] = "cancelled"
                self.ended(wait, "cut")
            return {}
        if method == "tasks/update":
            return {}
        out = self.told_of(wait)
        wait["polls"] += 1
        if out["status"] == "completed" and "ended" not in wait:
            wait["ended"] = "completed"
            self.ended(wait, "result taken")
        elif "ended" not in wait and after - wait["beat"] >= self.beat_s:
            wait["beat"] = after
            self.write("beat", call=wait["call"], after=round(after, 1), polls=wait["polls"])
        return out


def said(words: str, error: bool = False) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": words}], "isError": error}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="FreeSail: the door probe, an MCP server over stdio")
    ap.add_argument("--as", dest="entry", default="", help="a short name for this entry in the log")
    ap.add_argument(
        "--only-older", action="store_true", help="speak the handshake's revisions alone"
    )
    ap.add_argument("--log", type=Path, default=LOG, help=argparse.SUPPRESS)
    ap.add_argument("--beat", type=float, default=BEAT_S, help=argparse.SUPPRESS)
    ap.add_argument("--silent-after", type=float, default=SILENT_AFTER_S, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.entry and not re.fullmatch(r"[A-Za-z0-9-]{1,20}", args.entry):
        ap.error("--as takes up to twenty letters, figures and dashes")
    out, writing = sys.stdout.buffer, threading.Lock()

    def send(message: dict[str, Any]) -> None:
        with writing:
            try:
                out.write(json.dumps(message, ensure_ascii=False).encode() + b"\n")
                out.flush()
            except (OSError, ValueError):
                pass  # the client has gone

    probe = Probe(send, args.log, args.entry, args.beat, args.silent_after, args.only_older)
    probe.begin()
    for line in sys.stdin.buffer:
        try:
            message = json.loads(line)
        except ValueError:
            continue
        probe.receive(message)
    probe.closed()
    return 0


if __name__ == "__main__":
    sys.exit(main())
