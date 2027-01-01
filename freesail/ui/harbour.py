"""The harbour: a launcher in the browser, served by the game's own server (package 59; spec
M7b §21d and §21e; the owner, 2026-10-17: the terminals, the flags, the desktop client's
configuration and the scenarios by hand had become tedious).

`py -m freesail` (`freesail/__main__.py`) starts the server and opens the harbour at
`/harbour` (`client/harbour.html`, `harbour.js`). The page lists the scenarios (the game's
under `data/scenarios/` and the player's own under his scenarios place), the ships, the
seats and the doors; starts a game with the choices made, the server's flags as its
controls (`Harbour.start`, which builds the flags' namespace and calls the server's own
`prepare_game`, so that a game started here is the server's game as from the command line,
and takes it up in place with `Driver.replace_world`: one server process, the harbour
reachable while the game runs); shows which doors are up and which stations are held by
whom; writes the desktop client's MCP entries, one per station ticked
(`freesail-<station>`), the entry shown first and the player confirming; starts the API
door and the local runner as the server's subprocesses with their flags from the settings
(`Door`: the modules' own command lines, nothing re-implemented), their output in a pane,
each stoppable, a door that dies said so; holds the settings (`freesail.settings`); and
carries the scenario maker (spec M7b §21e): a scenario read into the form, proved by
loading it as the console would (`prove`), and written in the file's own form
(`scenarios.write_scenario`), unchanged where nothing was changed (truth 7b-109).

Routes (`harbour_routes`):

    GET  /harbour                          the page
    GET  /api/harbour/state                the game, the stations held, the doors, the
                                           saves in the saves place by name, the settings'
                                           place, the credential store's state
    GET  /api/harbour/catalogue            the scenarios (each with its shelf and its
                                           sentence, in the shelves' order), the shelves,
                                           the first game the page names,
                                           the ships, seats, stations, briefs, books, ports,
                                           regions and nations, and the words that name the
                                           sources of the chart's data
    POST /api/harbour/start                {scenario | ship | load, seed, seat, aboard,
                                           time, pace, crewed_cap, crewed_range, business,
                                           director_brief, standing_orders, wind, heading}
                                           -> the game
    GET  /api/harbour/settings             the settings and where they are kept
    POST /api/harbour/settings             {settings, replace} -> kept (no key, truth 7b-110);
                                           over a file that was refused, only with replace
    GET  /api/harbour/view                 the view's table alone, for the game's page
    POST /api/harbour/desktop              {stations: [...], ship?, write?} -> the entries
                                           and the client's file as it would be; written
                                           only with write: true
    POST /api/harbour/shortcut             {write?} -> the shortcut's path and text
    POST /api/harbour/doors                {door: api|local, station, ship?, model?} ->
                                           started (model: one the settings can call, for
                                           the API door)
    GET  /api/harbour/doors/{id}           ?since=N: its output from line N
    POST /api/harbour/doors/{id}/say       {text}: a line to its terminal (the owner's
                                           word in a consent conversation)
    POST /api/harbour/doors/{id}/stop      stopped, its station released
    GET  /api/harbour/scenario             ?path=: a scenario's text and fields, its lines
                                           as a driver says them, the ships to be aboard
    POST /api/harbour/scenario/prove       {fields, source?} -> the scenario's lines, or
                                           its refusal in words
    POST /api/harbour/scenario             {fields, source?, name, book?, overwrite?} ->
                                           proved and written in the player's place
    GET  /api/harbour/chart                ?region=: the coast simplified and the ports,
                                           for pricking a start on the chart

Nothing here writes the World's log but what the server's own start writes; a model's name
from the settings goes to the doors' command lines and the desktop client's file, never to
the repository, a save or a log (truth 7b-110).
"""

from __future__ import annotations

import collections
import contextlib
import functools
import itertools
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import yaml
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response

from freesail import settings as settings_mod
from freesail.settings import SettingsError
from freesail.ui.places import PlaceRefused, Places

ROOT = Path(__file__).resolve().parents[2]
CLIENT_DIR = ROOT / "client"
GAME_SCENARIOS = ROOT / "data" / "scenarios"
GAME_BOOKS = ROOT / "data" / "standing_orders"
SHIPS_DIR = ROOT / "data" / "ships"
# The page's shelves (package 96b, step 1; docs/design/Design-Harbour.md §3.2): which shelf
# each of the game's scenarios stands on, read by the page alone. With the page's own files
# and not under `data/`: that folder is the game's data, every dated key of which the
# range's audit classes (`tools/audit_range.py`) and every file of which is hashed into the
# rules' stamp a save carries (`core.world.fingerprint_of`), and a re-sorting of the page's
# list is no change of the rules.
SHELVES_FILE = CLIENT_DIR / "harbour-shelves.yaml"
# The two shelves the file never names: the player's own scenarios, first; and the game's
# scenarios no shelf names, last, so that none is hidden by being forgotten.
SHELF_OWN = {"id": "yours", "title": "Yours", "says": "Scenarios of your own.", "hidden": False}
SHELF_UNSORTED = {
    "id": "unsorted",
    "title": "Not yet sorted",
    "says": "Scenarios of the game that no shelf names yet.",
    "hidden": False,
}

# The player's seats at the start (the server's `--seat`): '' as the scenario says; the
# captain at the prompt; the stations below and above (`agents.seat.SEAT_STATIONS`).
SEATS = ("", "captain", "officer", "master", "lookout", "passenger", "director")
# The stations a door asks for (the doors' `--station`).
STATIONS = ("captain", "officer", "master", "lookout", "director", "watcher", "passenger")
# The doors the harbour starts as its own processes: the API door, the local runner, and a
# session of a command-line agent with the game's MCP bridge as its tools (package 148).
DOOR_KINDS = ("api", "local", "codex", "claude")
# What the second command-line agent's door says where the game is served to other
# devices: a warning and not a refusal, by the owner's word of 22 December 2026 ("The
# command-line door should start with a warning in the case given, for tablet use.").
OWN_PLAY_ONLY_WORDS = (
    "This game is served to other devices. A seat through this door is on your own "
    "subscription, for your own play: the other device is for you (a tablet of your own), "
    "and another person's questions to such a seat are outside what this door is for."
)
# The doors that are a session of an outside command-line agent: each leads a group (a job
# on Windows) of its own, and what its program started is ended with it.
AGENT_KINDS = ("codex", "claude")
DOOR_LINES_KEPT = 4000
STOP_WAIT_S = 6.0
# What a command-line agent's program started is given this long to go of itself, once the
# program's own process has ended, before it is ended (the game's bridge releases its
# station on its way out).
GROUP_GRACE_S = 2.0
# The longest the harbour's closing waits for its doors' stops, made all at once: one stop
# at its longest (the interrupt's wait, the kill's, the group's grace, the last lines').
CLOSE_WAIT_S = 3 * STOP_WAIT_S + GROUP_GRACE_S + 2.0
# A seat's door whose station the game released is given this long to end of itself before
# it is stopped (package 67; judgement: the door's poll returns within its wait, half a
# second in the doors' loop, and its last words take a moment more).
SEAT_DOOR_GRACE_S = 20.0
# A door whose process is gone is "running" to the page until its reader has its last line
# and its exit code; a reader that has not delivered this long after the process was first
# found gone is not waited for (package 128, step 3; judgement: the reader is a few
# milliseconds behind the process, a second on a loaded machine at its first door, and ten
# seconds is past any of that and short enough that a dead door is not shown live).
READ_OUT_WAIT_S = 10.0
COAST_STEP_DEG = 0.01  # the harbour's chart keeps a point about every half mile
SAVES_LISTED = 30  # the page lists this many saves, the newest first


class HarbourError(Exception):
    """A choice the harbour refuses, in words, with the status it answers with."""

    def __init__(self, words: str, status: int = 400):
        super().__init__(words)
        self.words = words
        self.status = status


def _rel(path: Path) -> str:
    """A path in the game's folder as the scenarios name one (`data/ships/smack.yaml`);
    another as it is."""
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return str(path)


# The keys of a scenario file the loader reads (`world.scenarios.load_scenario`, by its
# own reading: every `raw.get` and `raw[...]` of it): a key outside these is passed over by
# the game in silence, and the maker's proof says so (package 96b, step 8).
LOADER_KEYS = frozenset(
    """name start latitude_deg position region chart follows_history ship director knowledge
    wind glass papers epitome instrument chronometer nation nations people cargo ports ships
    things crewed squadrons weather_bound business world_orders current weather seed
    standing_orders intent orders stations""".split()
)


def year_words(year: int) -> str:
    """What the page says of a scenario that begins in another year than 1805 (the
    design's trap 3; the owner's answer to its question 5: said on the page)."""
    return (
        f"she begins in {year}. The ports are as they stood on that day; the wars are those "
        "of June 1805, whatever the year."
    )


# The most a box of the file's own words takes (the longest block of the game's scenarios,
# a day of systems, is under four thousand characters).
BLOCK_MAX_CHARS = 20_000


def _has_anchor_or_alias(text: str) -> bool:
    """Whether YAML text carries an anchor (`&name`) or an alias (`*name`), by its tokens
    alone: nothing is loaded, so a text of nested aliases costs its own length to refuse.
    Text that cannot be scanned raises the scanner's error, which the caller says."""
    return any(
        isinstance(token, yaml.tokens.AnchorToken | yaml.tokens.AliasToken)
        for token in yaml.scan(text)
    )


def _plain(value: Any) -> Any:
    """A value read from YAML as the scenario's fields carry one: a day or a time as its
    words (the fields are JSON, and the loader reads the words)."""
    import datetime as dt

    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_plain(v) for v in value]
    if isinstance(value, dt.datetime):
        return value.isoformat(timespec="minutes")
    if isinstance(value, dt.date):
        return value.isoformat()
    return value


_boats: dict[str, tuple[float, bool]] = {}


def _is_boat(path: Path) -> bool:
    """Whether a ship's file is a ship's boat (its `ship: rig: boat`): the boats are carried
    by the ships and are no ship to start a game in, so the page's list leaves them out
    (package 96b, step 1). A file that cannot be read is listed, as before."""
    key = str(path)
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return False
    cached = _boats.get(key)
    if cached is None or cached[0] != mtime:
        boat = False
        with contextlib.suppress(OSError):
            # her file's head alone (the ships' files are long, and the catalogue is asked
            # for at every opening of the page): the line `  rig: boat` under `ship:`
            with path.open(encoding="utf-8") as f:
                head = f.read(8000)
            boat = re.search(r"^  rig:[ \t]*boat[ \t]*$", head, re.M) is not None
        _boats[key] = (mtime, boat)
        cached = _boats[key]
    return cached[1]


# ---------------------------------------------------------------------------
# A door as the server's subprocess
# ---------------------------------------------------------------------------


def _exit_words() -> dict[int, str]:
    """The doors' exit codes in words (`agents.local`'s, which the API door shares)."""
    from freesail.agents import local

    return {
        0: "it ended of itself",
        1: "it failed (its last lines say why)",
        local.EXIT_UNREACHABLE: "it could not reach the game or its model, or would not "
        "start (its last lines say why)",
        local.EXIT_RELEASED: "its station was released",
        local.EXIT_NO_CONSENT: "no consent: the model did not consent, or the owner stopped "
        "the step",
    }


# What is said of a seat through a command-line agent that a save holds (package 148).
# What a director is told of a seat whose session opens with the consent conversation (the
# second command-line door; the owner, 26 December 2026): where it stands and never a word of
# it. These are the harbour's words to the director, not the conversation's.
_CONSENT_BEGUN_WORDS = (
    "Your seat ({where}) is in its consent conversation. It is the model's and the owner's: "
    "you are not asked and do not speak in it. The seat is admitted on the model's yes."
)
_CONSENT_ADMITTED_WORDS = "Your seat ({where}) is admitted: its budget is counted from now."
_CONSENT_REFUSED_WORDS = (
    "Your seat ({where}) was not admitted: its consent conversation ended, and the seat is not "
    "admitted by it. Its session is stopped. The seat is still held. Unseat it."
)
_CONSENT_OVER_WORDS = (
    "Your seat ({where}) is gone while its session was still in its consent conversation "
    "(its time ran out, or it was given up); the session is stopped."
)
_SEAT_STARTED_WORDS = (
    "FreeSail: the director's seat ({where}): a session of the second command-line agent is "
    "started on your own sign-in. It is in the harbour's doors."
)
# After the driver's words on what would be lost (`Driver.unsaved`), where another game is
# asked for while one is in play; the page shows its second button by the driver's words.
BEGIN_ALL_THE_SAME_WORDS = "Begin the other all the same, or save this one first."
# What a seated director is told when the owner turns its seats through a command-line door on
# or off (the harbour's words to the director).
_SWITCHED_ON_WORDS = (
    "Your seats through {door} are on now, by the owner's settings: add 'via {via}' to a seat "
    "order, after the budget and before any 'within'. The same grant and the same budgets "
    "apply, and such a seat costs the owner too."
)
_SWITCHED_OFF_WORDS = (
    "Your seats through {door} are off now, by the owner's settings: a seat asked 'via {via}' "
    "is refused until they are on again. Seats already held are as they were."
)
# The order that has a held seat's session started again, as the director is told of it
# wherever a seat is held with no session (carried fault 526; the owner's leave).
_AGAIN_WORDS = (
    "'{order}' has a fresh session started for this same seat: no seat of the voyage is "
    "counted, and its budget is counted on from where it stood ({used})."
)
_UNSEAT_WORDS = " 'unseat:' gives the seat up."
# What the director is told in the place of that order where the seat's station was left by a
# word (the model's own, the captain's, the owner's): the seat ends with it.
_LEFT_BY_A_WORD_WORDS = (
    "The seat's station was left by a word and not by its session's drop ({how}): the seat "
    "ends with that, and is not started again."
)
# What the director is told when the owner stops the session of one of its seats from the
# harbour's page: the owner's word, and not a drop the director may undo.
_OWNER_STOPPED_WORDS = (
    "The owner has stopped the session of your seat {where} from the harbour. That is the "
    "owner's word: the station is stood down by the owner, the seat ends with it, and it is "
    "not yours to start again. A new seat within the grant is 'seat:'."
)
_AS_SAVED_WORDS = (
    "The director's seat ({where}) was held through a command-line agent's session when "
    "this game was saved. A game read from a save starts no session: the seat is shown as "
    "it was, and it is unseated until it is given again. {again}" + _UNSEAT_WORDS
)


def _in_a_thread(fn: Callable[[], None]) -> None:
    threading.Thread(target=fn, daemon=True).start()


def _no_control_characters(what: str, name: str) -> None:
    """A name the harbour would put on a command line: refused in words where it holds a
    character no command line or configuration line carries (a NUL, which makes the
    platform refuse the launch; any other control character)."""
    if any(ord(c) < 32 or ord(c) == 127 for c in name):
        raise HarbourError(
            f"The {what} holds a control character, which no command line carries: "
            "type it again in plain letters."
        )


def _no_expansion(what: str, name: str) -> None:
    """A name on its way into a configuration another program reads: refused where it
    holds the mark by which such a program puts a variable's value in its place."""
    if "${" in name:
        raise HarbourError(
            f"The {what} holds '${{', which a program's configuration may read as a "
            "variable's name: this door does not carry it."
        )


def _exit_code_words(code: int | None) -> str:
    """How a session's program ended, for the director's word of it: its exit code, and for
    any code but 0 that the program may have refused what it was started with (a program
    that refuses a switch or a setting ends at once with such a code, the seat never
    taken)."""
    if code is None:
        return ""
    if code == 0:
        return " (exit code 0)"
    return f" (exit code {code}: its program may have refused what it was started with)"


JOB_LIMITS = 0x00000800 | 0x00002000


class _Job:
    """On Windows, the job a command-line agent's session is put in when it starts, so
    that what the session's program starts can be ended with it (package 148): a child of
    a process in a job is in the job. Made with leave to break away, so that a program
    which starts something outside any job on purpose is not refused by the platform; such
    a child is then not the job's and is not ended. The job and all it needs are made
    before the session's process is started, so that only the putting of the process in
    the job lies between its start and its being held. Anything here that the platform
    refuses leaves the session as it was before there was a job: started, and stopped by
    its own process alone (`handle` is then None)."""

    def __init__(self) -> None:
        import ctypes
        from ctypes import wintypes

        self.handle = None
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)  # type: ignore[attr-defined]
        self._k32 = k32
        k32.CreateJobObjectW.restype = wintypes.HANDLE
        k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        k32.OpenProcess.restype = wintypes.HANDLE
        k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        k32.AssignProcessToJobObject.restype = wintypes.BOOL
        k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        k32.TerminateJobObject.restype = wintypes.BOOL
        k32.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
        k32.SetInformationJobObject.restype = wintypes.BOOL
        k32.SetInformationJobObject.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            ctypes.c_void_p,
            wintypes.DWORD,
        ]
        k32.QueryInformationJobObject.restype = wintypes.BOOL
        k32.QueryInformationJobObject.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            ctypes.c_void_p,
            wintypes.DWORD,
            ctypes.c_void_p,
        ]
        k32.CloseHandle.restype = wintypes.BOOL
        k32.CloseHandle.argtypes = [wintypes.HANDLE]

        class Basic(ctypes.Structure):
            _fields_ = [
                ("PerProcessUserTimeLimit", ctypes.c_int64),
                ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD),
            ]

        class Extended(ctypes.Structure):
            _fields_ = [
                ("BasicLimitInformation", Basic),
                ("IoInfo", ctypes.c_uint64 * 6),
                ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t),
            ]

        class Accounting(ctypes.Structure):
            _fields_ = [
                ("Times", ctypes.c_int64 * 4),
                ("TotalPageFaultCount", wintypes.DWORD),
                ("TotalProcesses", wintypes.DWORD),
                ("ActiveProcesses", wintypes.DWORD),
                ("TotalTerminatedProcesses", wintypes.DWORD),
            ]

        self._accounting = Accounting
        self._byref, self._sizeof = ctypes.byref, ctypes.sizeof
        job = k32.CreateJobObjectW(None, None)
        if not job:
            return
        limits = Extended()
        # 0x0800: leave to break away. 0x2000: every process of the job is ended when
        # the job's last handle closes, which the platform does when the harbour itself
        # ends however it ends (killed outright among them), so that a session never
        # outlives the harbour that started it.
        limits.BasicLimitInformation.LimitFlags = JOB_LIMITS
        # 9: the extended limits
        if not k32.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits)):
            k32.CloseHandle(job)
            return
        self.handle = job

    def hold(self, pid: int) -> None:
        """The session's process put in the job; refused, the job is let go."""
        if self.handle is None:
            return
        # 0x0101: leave to end the process and to put it in a job
        process = self._k32.OpenProcess(0x0101, False, pid)
        ok = bool(process) and self._k32.AssignProcessToJobObject(self.handle, process)
        if process:
            self._k32.CloseHandle(process)
        if not ok:
            self._k32.CloseHandle(self.handle)
            self.handle = None

    def left(self) -> bool:
        """Whether a process of the job still runs (not known: said to be none, so that
        nothing waits on a question the platform will not answer)."""
        if self.handle is None:
            return False
        told = self._accounting()
        # 1: the job's accounting, the count of its running processes in it
        if not self._k32.QueryInformationJobObject(
            self.handle, 1, self._byref(told), self._sizeof(told), None
        ):
            return False
        return told.ActiveProcesses > 0

    def account(self) -> tuple[int, int] | None:
        """The platform's own account of the job: how many processes it has ever held,
        and how many of them run now. None where there is no job or it will not say."""
        if self.handle is None:
            return None
        told = self._accounting()
        if not self._k32.QueryInformationJobObject(
            self.handle, 1, self._byref(told), self._sizeof(told), None
        ):
            return None
        return int(told.TotalProcesses), int(told.ActiveProcesses)

    def terminate(self) -> None:
        """Every process still in the job asked of the platform to be ended."""
        if self.handle is not None:
            self._k32.TerminateJobObject(self.handle, 1)

    def end(self) -> None:
        """Every process still in the job ended, and the job let go."""
        if self.handle is not None:
            self._k32.TerminateJobObject(self.handle, 1)
            self._k32.CloseHandle(self.handle)
            self.handle = None


# The longest line of a session that reports itself that is read: a line with no end is
# never waited for, and the game may send a picture of two million characters in one
# line. And how long its process may run on after its output has ended before the seat
# is refused: a session whose output is shut is no longer watched.
LINE_AT_MOST = 5_000_000
STREAM_GRACE_S = 2.0
# The door's own account of what a session started, said in its pane when the session's
# program has ended: on Windows from the job's count kept by the platform, elsewhere of
# the session's process group. How long an ended job or group is given to be gone.
TALLY_WAIT_S = 2.0
JOB_TALLY_WORDS = (
    "== Of this session's processes, by the job the harbour held them in: {total} were "
    "started in it (the program, and what it started).{was} {now}. (A program that left "
    "the job of itself, or was started before the job held it, is not seen.) =="
)
JOB_ENDED_WORDS = (
    " {left} of them still ran after the program had ended, and the harbour ended them."
)
JOB_NO_TALLY_WORDS = (
    "== The harbour held no job for this session, so it cannot say what the session's "
    "program started or that all of it has ended; the program itself has ended. =="
)
JOB_NO_ANSWER_WORDS = (
    "== The harbour held this session's processes in a job and has ended the job, but the "
    "platform would not say how many it held{when}: so the harbour cannot say that all of "
    "them have ended. The program itself has ended. =="
)
GROUP_TALLY_WORDS = (
    "== Of what this session's program started, by the process group the harbour started "
    "it in: {was}; {now}. (A program that left the group of itself is not seen.) =="
)


def group_account(left_before: bool, left_after: bool) -> str:
    """The pane's account of a session's process group when its program has ended:
    whether anything of it was left and ended here, and whether anything is left now."""
    return GROUP_TALLY_WORDS.format(
        was="what was left of it was ended by the harbour" if left_before else "",
        now="some of it could not be ended and is still running"
        if left_after
        else "none of it is left running",
    ).replace(": ;", ":")


def job_account(job: Any, wait_s: float) -> str:
    """On Windows: a session's job ended, and its account in words, from the platform's
    own count (how many processes it held; how many still ran when the program had ended
    and were ended here; how many run now). Where there was no job, or the platform will
    not say, that is said, and nothing is claimed that is not known."""
    if job is None or job.handle is None:
        return JOB_NO_TALLY_WORDS
    before = job.account()
    if before is None:
        with contextlib.suppress(Exception):
            job.end()
        return JOB_NO_ANSWER_WORDS.format(when="")
    total, left = before
    now: int | None = left
    with contextlib.suppress(Exception):
        if left:
            job.terminate()
            until = time.monotonic() + wait_s
            while True:
                after = job.account()
                now = after[1] if after is not None else None
                if not now or time.monotonic() >= until:
                    break
                time.sleep(0.05)
    with contextlib.suppress(Exception):
        job.end()
    if now is None:
        return JOB_NO_ANSWER_WORDS.format(when=" after it was ended")
    return JOB_TALLY_WORDS.format(
        total=total,
        was=JOB_ENDED_WORDS.format(left=left) if left else "",
        now=f"{now} could not be ended and still run: end them in the Task Manager"
        if now
        else "None is left running",
    )


JOB_REFUSED_WORDS = (
    "== The platform would not put this session in a job of its own: what its program "
    "starts cannot be ended with it, and the session would outlive a harbour that is "
    "killed. Stop the session from here before you close the harbour. =="
)
# How long a session that reports itself is waited for its first report before the seat
# is refused in words (the reader of package 148's second part: without end, before).
REPORT_WAIT_S = 90.0


# A door's program started so that it HEARS the harbour's Ctrl-C (carried fault 640). A process
# whose own Ctrl-C is ignored hands that on to every program it starts: so does any job a
# shell starts in the background, and so would a harbour started that way. Its doors then
# never heard the stop, were ended when the stop's wait ran out, and went without their last
# line (a station's "released the station" among them). Where the harbour's own Ctrl-C is
# ignored, the door's program is started through one line that takes the default back and
# becomes the program (the same process, the same number); elsewhere it is started as it was.
_HEARS_CTRL_C = (
    "import os, signal, sys; signal.signal(signal.SIGINT, signal.SIG_DFL); "
    "os.execvp(sys.argv[1], sys.argv[1:])"
)


def _hearing_ctrl_c(
    argv: list[str], env: dict[str, str] | None = None, cwd: Any = None
) -> list[str]:
    if sys.platform.startswith("win") or not argv:
        return argv
    try:
        ignored = signal.getsignal(signal.SIGINT) is signal.SIG_IGN
    except (ValueError, OSError):
        ignored = False
    if not ignored:
        return argv
    # A program that is not there is started as it was, so that the start is refused in
    # words as it was (the door's reader's finding: through the line above it "started" and
    # ended with a traceback of that line's own). Found as the start itself would find it:
    # a bare name on the path the program is given, a path from where it is started.
    prog = str(argv[0])
    if os.sep in prog or (os.altsep and os.altsep in prog):
        there = os.path.join(str(cwd), prog) if cwd is not None else prog
        found = os.path.isfile(there) and os.access(there, os.X_OK)
    else:
        found = shutil.which(prog, path=os.pathsep.join(os.get_exec_path(env))) is not None
    return [sys.executable, "-c", _HEARS_CTRL_C, *argv] if found else argv


class Door:
    """The API door or the local runner, started with its own command line as a subprocess
    of the server (package 59, item 3): its output kept for the harbour's pane, a line
    given to its terminal when the owner has the word, stopped at the owner's word."""

    def __init__(
        self,
        ident: str,
        kind: str,
        station: str,
        argv: list[str],
        ship: str = "",
        env: dict[str, str] | None = None,
        cwd: Path = ROOT,
        by: str = "",
        seat: str = "",
        seat_number: int | None = None,
        harbour_mcp: str = "",
        watch: Any = None,
        stdin_text: str = "",
        on_admit: Callable[[], None] | None = None,
        on_refuse: Callable[[], None] | None = None,
        scratch: Path | None = None,
        first_line: str = "",
        asked_line: str = "",
    ):
        self.id = ident
        self.kind = kind
        # a session whose program reports itself (`claude_cli.Watch`): each line it writes
        # is read by the watch and none is shown as it came; `on_admit` is called once
        # when its first report is exactly what was asked; a refusal, then or later, is
        # final: `on_refuse` is called at once (the game closes to the session before its
        # process is asked to stop) and the session is stopped
        self.watch = watch
        self._on_admit = on_admit
        self._on_refuse = on_refuse
        self._admitted = False
        self._refused = False
        self._watching = threading.Lock()
        self._report_timer: threading.Timer | None = None
        self.scratch = scratch  # an empty folder made for the session, removed after it
        self.station = station
        self.ship = ship
        # whose door: "" the owner's, started from the page; "the director" for a seat's
        # (package 67), with the seat's key on the World
        self.by = by
        self.seat = seat
        self.seat_number = seat_number
        self.harbour_mcp = harbour_mcp
        self.argv = list(argv)
        self.lines: collections.deque[str] = collections.deque(maxlen=DOOR_LINES_KEPT)
        self.count = 0  # lines ever written, so that a pane asks from where it left off
        self.code: int | None = None
        self.stopped = False
        self.started = time.time()
        self._lock = threading.Lock()
        self._closing = threading.Lock()
        self._gone_at: float | None = None  # when a look first found her process gone
        kw: dict[str, Any] = {}
        if sys.platform.startswith("win"):
            kw["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        elif kind in AGENT_KINDS:
            # a command-line agent's session leads a group of its own, so that what its
            # program starts can be ended with it (`_end_group`); the server stops its
            # doors as it closes, so the terminal's Ctrl-C still ends the session
            kw["process_group"] = 0
        self._job: _Job | None = None
        if kind in AGENT_KINDS and sys.platform.startswith("win"):
            with contextlib.suppress(Exception):  # no job: the session as before one
                self._job = _Job()
        try:
            self.proc = subprocess.Popen(
                _hearing_ctrl_c(self.argv, env, cwd),
                cwd=str(cwd),
                stdin=subprocess.DEVNULL if kind == "codex" else subprocess.PIPE,
                stdout=subprocess.PIPE,
                # a session that reports itself has its error output on a pipe of its
                # own, so that a warning of the program's cannot run into a line the
                # watch must read whole
                stderr=subprocess.PIPE if watch is not None else subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                env=env,
                **kw,
            )
        except BaseException:
            if self._job is not None:  # it holds nothing: let go, and not kept open
                with contextlib.suppress(Exception):
                    self._job.end()
            raise
        if self._job is not None:
            with contextlib.suppress(Exception):
                self._job.hold(self.proc.pid)
        self.takes_lines = kind not in AGENT_KINDS
        if stdin_text and self.proc.stdin is not None:
            # the session's opening words, given once on its standard input, which is
            # then closed: it takes no line from the harbour after them
            with contextlib.suppress(OSError, ValueError):
                self.proc.stdin.write(stdin_text)
            with contextlib.suppress(OSError, ValueError):
                self.proc.stdin.close()
        if first_line:
            self._add(first_line)  # before anything the session says
        if asked_line:
            self._add(asked_line)
        if kind in AGENT_KINDS and sys.platform.startswith("win"):
            if self._job is None or self._job.handle is None:
                # said, and not passed over in silence: what the session's program
                # starts cannot then be ended with it, nor the session with the harbour
                self._add(JOB_REFUSED_WORDS)
        self._stop_asked = False
        self._errors: threading.Thread | None = None
        if watch is not None:
            self._errors = threading.Thread(target=self._read_errors, daemon=True)
            self._errors.start()
        if watch is not None:
            # a first report that never comes is not waited for without end
            self._report_timer = threading.Timer(REPORT_WAIT_S, self._no_report)
            self._report_timer.daemon = True
            self._report_timer.start()
        self._reader = threading.Thread(target=self._read, daemon=True)
        # what the session's program started is ended when the program itself ends, and
        # once (`_end_group`): by a waiter on the process, never by the reader of its
        # output, which a child of the program can hold open
        self._group_lock = threading.Lock()
        self._group_done = kind not in AGENT_KINDS
        self._waiter: threading.Thread | None = None
        if kind in AGENT_KINDS:
            self._waiter = threading.Thread(target=self._wait_out, daemon=True)
            self._waiter.start()
        # the reader last: it looks at the waiter when the output has ended
        self._reader.start()

    def _wait_out(self) -> None:
        self.proc.wait()
        self._end_group()

    def _add(self, line: str) -> None:
        with self._lock:
            self.lines.append(line)
            self.count += 1

    def _read(self) -> None:
        assert self.proc.stdout is not None
        if self.watch is None:
            for line in self.proc.stdout:
                self._add(line.rstrip("\n"))
            self._close(self.proc.wait())
            return
        # a session that reports itself is read in bounded pieces: a line with no end
        # is never waited for, and is a refusal
        while True:
            piece = self.proc.stdout.readline(LINE_AT_MOST + 1)
            if not piece:
                break
            if len(piece) > LINE_AT_MOST and not piece.endswith("\n"):
                self._refuse_as(lambda: self.watch.too_long(LINE_AT_MOST))
                continue  # read on, so that the program is not held at a full pipe
            self._watched(piece)
        # the output has ended. A program that shut its output and runs on is no longer
        # watched: unless it ends at once, the seat is refused and the game closed to it
        try:
            code = self.proc.wait(timeout=STREAM_GRACE_S)
        except subprocess.TimeoutExpired:
            self._refuse_as(self.watch.stream_closed)
            code = self.proc.wait()
        if self._errors is not None:
            # what is told of the error output comes before the closing line
            self._errors.join(timeout=STOP_WAIT_S)
        if self._waiter is not None:
            # and so does the account of what the session started: the closing line is
            # the pane's last, on every machine (the order was whichever thread came
            # first: the account came after it wherever the program runs through a
            # launcher of its own, as on the owner's machine)
            self._waiter.join(timeout=GROUP_GRACE_S + TALLY_WAIT_S + STOP_WAIT_S)
        self._close(code)

    def _read_errors(self) -> None:
        """The error output of a session that reports itself: nothing of it is shown.
        When it has ended the pane says, once, how many lines were written there, and
        which of the door's own switches they name (`claude_cli.Watch.error_lines`): a
        program that ends with an error may write dozens."""
        assert self.proc.stderr is not None
        lines: list[str] = []
        with contextlib.suppress(OSError, ValueError):
            while True:
                piece = self.proc.stderr.readline(LINE_AT_MOST + 1)
                if not piece:
                    break
                if piece.strip():
                    lines.append(piece)
        for said in self.watch.error_lines(lines):
            self._add(said)

    def _refuse_as(self, refuse: Callable[[], None]) -> None:
        with self._watching:
            if self._refused or self._stop_asked or self.code is not None:
                return
            refuse()
            self._judged()

    def _watched(self, line: str) -> None:
        """A line of a session that reports itself: what the watch makes of it is shown,
        never the line as it came. The first report admits the seat or refuses it; a
        refusal, then or later, is final. A line the watch cannot read, for whatever
        reason, is a refusal: the reading fails shut."""
        with self._watching:
            if self._refused or self._stop_asked:
                # nothing is read after a refusal, and nothing admits after one; nor
                # after the owner has asked the session to stop
                return
            try:
                shown = self.watch.line(line)
            except Exception:
                shown = []
                self.watch.unread()
            for said in shown:
                self._add(said)
            self._judged()

    def _no_report(self) -> None:
        with self._watching:
            if self._refused or self.watch.reported or self.code is not None:
                return
            self.watch.never_reported(REPORT_WAIT_S)
            self._judged()

    def _judged(self) -> None:
        """What the watch has decided, acted on once (the watch's lock held): the refusal
        is looked at before the admission, so that no seat is admitted that was refused."""
        if self.watch.refusal:
            self._refused = True
            if self._on_refuse is not None:
                # the game closes to the session now, and does not wait for its process
                with contextlib.suppress(Exception):
                    self._on_refuse()
            self._add(f"== The seat is refused and the session stopped: {self.watch.refusal} ==")
            # off this thread: a stop waits for this reader
            threading.Thread(target=self.stop, daemon=True).start()
        elif self.watch.admitted and not self._admitted and not self._stop_asked:
            # (nothing is admitted once the owner has asked the session to stop)
            self._admitted = True
            if self._on_admit is not None:
                self._on_admit()

    def _close(self, code: int) -> None:
        """Her closing line and then her exit code, once: the code after the line, never
        before it, so "ended" is never said with the code and without the last line."""
        why = _exit_words().get(code, "it died")
        if self.watch is not None and code != 0:
            # the other doors' codes are not this program's, and its last lines are not
            # shown: said as what is known
            why = f"its program ended with code {code}; to see why, run it yourself in a terminal"
        with self._closing:
            if self.code is not None:
                return
            if self.stopped and self.watch is not None:
                # a stop from the harbour is no fault of the program's, and its code
                # after one reads as a fault (package 148, the first real seat): the
                # code is shown only where the harbour did not stop it
                self._add(f"== The {self.words()} has ended: stopped from the harbour. ==")
            else:
                self._add(
                    f"== The {self.words()} has ended (exit code {code}): "
                    f"{'stopped from the harbour' if self.stopped else why}. =="
                )
            self.code = code
        if self._report_timer is not None:
            self._report_timer.cancel()
        if self.scratch is not None:
            # the empty folder made for the session; what cannot be removed yet is left
            shutil.rmtree(self.scratch, ignore_errors=True)

    @property
    def running(self) -> bool:
        """Whether her process lives: what stopping her, saying a line to her and the
        seats' tending ask."""
        return self.proc.poll() is None

    def _now(self) -> float:
        return time.monotonic()

    @property
    def read_out(self) -> bool:
        """Whether she has ended and the harbour has her exit code and her last line: what
        her state says to the page (package 128, step 3; truth 7b-130 saw "ended" with no
        code on a busy machine). Her reader gives both when it has read her output out. A
        reader that never does (it died, or something she started holds her pipe open) is
        waited for `READ_OUT_WAIT_S` from the first look that finds her process gone, and
        then she is closed with what is known, so that a dead door never shows as live."""
        code = self.proc.poll()
        if code is None:
            return False
        if self.code is not None:
            return True
        if self._gone_at is None:
            self._gone_at = self._now()
        if self._now() - self._gone_at < READ_OUT_WAIT_S:
            return False
        self._close(code)
        return True

    def words(self) -> str:
        door = {
            "api": "API door",
            "codex": "Codex session",
            "claude": "Claude Code session",
            "local": "local runner",
        }[self.kind]
        aboard = f" of {self.ship}" if self.ship else ""
        whose = "director's seat's " if self.by else ""
        return f"{whose}{door} at the {self.station}{aboard}"

    def output(self, since: int = 0) -> tuple[list[str], int]:
        """The lines from the `since`-th on (those still kept), and the count now."""
        with self._lock:
            first = self.count - len(self.lines)
            start = max(0, since - first)
            return list(self.lines)[start:], self.count

    def say(self, text: str) -> None:
        if not self.running:
            # her process is gone: said as the page will say it, also in the moment
            # before she is read out, when her pane still reads "running"
            raise HarbourError(f"The {self.words()} has ended.", 409)
        if self.proc.stdin is None or not self.takes_lines:
            # a session started with nothing to read (a command-line agent's): said so,
            # and not that it does not run
            raise HarbourError(f"The {self.words()} takes no line from the harbour.", 409)
        self._add(f"owner> {text}")
        try:
            self.proc.stdin.write(text + "\n")
            self.proc.stdin.flush()
        except OSError as e:
            raise HarbourError(f"The {self.words()} took no line ({e}).", 409) from None

    def _group_left(self) -> bool:
        """Whether anything a command-line agent's program started is still running and is
        the session's own to end. Elsewhere than Windows that is asked of the session's
        process group, and first whether the group's number is the session's still: once
        the program's own process has been reaped, a living process that holds the number
        is another's (the platform gave the number out again), and so is its group. This
        is asked only between the program's end and the group's being found empty or
        ended, once (`_end_group`): after that the number may be anybody's, also a
        group's whose own leader has gone, and is never asked about again."""
        if sys.platform.startswith("win"):
            return self._job is not None and self._job.left()
        pid = self.proc.pid
        if self.proc.returncode is not None:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                pass  # nobody has the number: a group of it is what the session left
            except OSError:
                return False  # held by a process this one may not signal: not ours
            else:
                return False  # held by a living process: not ours
        try:
            os.killpg(pid, 0)
        except OSError:
            return False
        return True

    def _end_group(self) -> None:
        """What a command-line agent's program started and left running, ended, once:
        when the program's own process has ended (`_wait_out`), not at whatever stop
        comes later. What is left is first given `GROUP_GRACE_S` to go of itself (the
        game's bridge releases its station on its way out), and only then ended.
        Elsewhere than Windows the session's process group, which a child that made a
        group or a session of its own has left; on Windows the session's job (`_Job`).
        Once the group has been found empty or has been ended it is done with
        (`_group_done`): no later stop, and not the harbour's closing, asks about the
        number or signals it again, since the platform may by then have given it to
        another. The other doors are the game's own programs and start nothing: they
        are as they were."""
        with self._group_lock:
            if self._group_done:
                return
            until = time.monotonic() + GROUP_GRACE_S
            while self._group_left() and time.monotonic() < until:
                time.sleep(0.05)
            said = ""
            try:
                if sys.platform.startswith("win"):
                    said = self._end_job()
                else:
                    left = self._group_left()
                    if left:
                        with contextlib.suppress(OSError):
                            os.killpg(self.proc.pid, signal.SIGKILL)
                        until = time.monotonic() + TALLY_WAIT_S
                        while self._group_left() and time.monotonic() < until:
                            time.sleep(0.05)
                    said = group_account(left, self._group_left())
            finally:
                self._group_done = True
            if said and self.watch is not None:
                # the door's own account of what the session started, in its pane: the
                # stop is proved by what the door holds, not by a count of names
                self._add(said)

    def _end_job(self) -> str:
        """On Windows: the job ended, and its account in words (`job_account`)."""
        return job_account(self._job, TALLY_WAIT_S)

    def stop(self) -> None:
        """The door's own Ctrl-C where the platform has one (it releases its station and
        says so), else ended; either way within `STOP_WAIT_S`. A command-line agent's
        session is stopped with whatever its program started: that is ended when the
        program's own process ends (`_wait_out`), which the stop waits for, before the
        session's last lines are waited for, since what it started may hold its pipe."""
        self._stop_asked = True
        self._stop()

    def _group_ended(self) -> None:
        """The stop's wait for the ending of what the program started (the program's own
        process has ended by now): the grace and a little more, and no longer."""
        if self._waiter is not None:
            self._waiter.join(timeout=GROUP_GRACE_S + STOP_WAIT_S)
            if self.proc.returncode is not None:
                self._end_group()  # the waiter's own, had it not come to it: once only

    def _stop(self) -> None:
        if not self.running:
            # gone of herself: nothing to stop, and she is not marked stopped. But a stop
            # asked of a door not yet read out (her reader behind, or held by something
            # she started) closes her now, the reader given the stop's own wait first, so
            # that the answer to the stop is "ended" and not "running" for ten seconds
            self._group_ended()
            if self.code is None:
                self._reader.join(timeout=STOP_WAIT_S)
                code = self.proc.poll()
                if code is not None and self.code is None:
                    self._close(code)
            return
        self.stopped = True
        with contextlib.suppress(OSError, ValueError):
            if sys.platform.startswith("win"):
                self.proc.terminate()
            elif self.kind in AGENT_KINDS:
                # the ask goes to the group under the ending's own lock, and only while
                # the program is not yet reaped and its group not done with: a program
                # that ended a moment ago is not asked through a number that may by now
                # be another's (the lead's reader of aa6c7220)
                with self._group_lock:
                    if not self._group_done and self.proc.returncode is None:
                        try:
                            # the session and what it started
                            os.killpg(self.proc.pid, signal.SIGINT)
                        except ProcessLookupError:
                            # the program has left the group it was started in
                            self.proc.send_signal(signal.SIGINT)
            else:
                self.proc.send_signal(signal.SIGINT)
        try:
            self.proc.wait(timeout=STOP_WAIT_S)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait(timeout=STOP_WAIT_S)
        self._group_ended()
        self._reader.join(timeout=STOP_WAIT_S)
        # a reader that has not come back by now (something she started holds her pipe)
        # is not waited for longer: she is closed with what is known, and said stopped
        code = self.proc.poll()
        if code is not None and self.code is None:
            self._close(code)

    def state(self) -> dict[str, Any]:
        # "running" until her code and her last line are there (`read_out`), not only
        # until her process is gone
        state = "running" if not self.read_out else ("stopped" if self.stopped else "ended")
        out = {
            "id": self.id,
            "door": self.kind,
            "station": self.station,
            "ship": self.ship,
            "state": state,
            "code": self.code,
            # (the code after a stop from the harbour is not the program's own word and
            # reads as a fault: left out of this door's heading as of its closing line)
            "words": f"The {self.words()}: {state}"
            + (
                ""
                if self.code is None or (self.stopped and self.watch is not None)
                else f" (exit code {self.code})"
            )
            + ".",
            "lines": self.count,
            "by": self.by,
        }
        return out


# ---------------------------------------------------------------------------
# The harbour
# ---------------------------------------------------------------------------


class Harbour:
    """The launcher around one server's driver (`ui.server.Driver`). `started` is whether a
    game is in play (False for `py -m freesail` with no game asked for, when `/` leads to
    the harbour); `game_url` the address the doors reach the game at."""

    def __init__(
        self,
        driver: Any,
        *,
        settings_path: Path | str | None = None,
        consent_records: Path | str | None = None,
        saves_dir: Path | str | None = None,
        started: bool = False,
        game_url: str = "http://localhost:8000",
    ):
        self.driver = driver
        self.settings_path = Path(settings_path) if settings_path else None
        self.consent_records = consent_records
        self.saves_dir = saves_dir
        self.started = started
        self.game_url = game_url
        self.client_dir = CLIENT_DIR
        # the page as served: the server's guard puts the game's mark in it (package 115)
        self.page: Any = lambda path, host="": FileResponse(path, media_type="text/html")
        # the server's folders (package 115, part A): the app gives the driver's
        self.places = Places(saves_dir, self.scenarios_place)
        self.doors: dict[str, Door] = {}
        self._player_codex: set[str] = set()
        self._ids = itertools.count(1)
        self.game: dict[str, Any] = {}  # what the harbour started, in words
        # the games begun and ended from this harbour, counted: a page tells one game from
        # the next by it (the stations' table keeps a row's choice of door within a game)
        self.games = 0
        self._ports: list[dict[str, Any]] | None = None
        self._charts: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()
        # the director's seats' doors (package 67): the seat's key to its door's id (None
        # where no door could be started: the settings call no such model) and, for a seat
        # through a command-line agent (package 148), the seat's number, for the World
        # they were started in
        self.seat_doors: dict[str, tuple[str | None, int | None]] = {}
        self._seat_world: Any = None
        # package 148: the agent's readiness (its program found, its sign-in good) is asked
        # of the program itself and may take seconds, so it is asked off the clock's thread:
        # the seat's key to its number and the answer's box, empty until the answer is in
        self._seat_checks: dict[str, tuple[int | None, dict[str, Any]]] = {}
        self.off_the_clock: Callable[[Callable[[], None]], None] = _in_a_thread
        # the address the server was started to answer at (`server.create_app`): none for
        # a game served to this machine alone by default
        self.served_hosts: tuple[str, ...] = ()
        # the seats through a command-line agent that a World read from a save held when it
        # was taken up, by key and number: a replay starts no session for them
        self._seats_as_saved: dict[str, int | None] = {}
        # what the director was last told of each seat whose session reports itself (the
        # second command-line door): the phase and the seat in words
        self._seat_phases: dict[str, tuple[str, str]] = {}
        # the seats whose earlier session (of that door) is being stopped, by the door's id
        self._seat_stopping: dict[str, str] = {}
        # the sessions being stopped for whose station another seat is already waiting: they
        # are given no time to end of themselves (`_stop_seat_door`)
        self._no_grace: set[str] = set()
        from freesail.agents import director as director_mod

        director_mod.set_seat_doors(driver.world, self)
        self.view_to_driver()
        on_replace = getattr(driver, "on_replace", None)
        if callable(on_replace):
            on_replace(self._taken_up)
        on_tend = getattr(driver, "on_tend", None)
        if callable(on_tend):
            on_tend(self.tend_seats)
        # the ships' fits are read from their files, two seconds of reading for the
        # seventeen: begun here, so that the page's first catalogue seldom waits for it
        threading.Thread(target=self.fits, daemon=True).start()

    def _taken_up(self, old: Any, new: Any) -> None:
        """A new game in place: the seats' doors are the new World's to ask for."""
        from freesail.agents import director as director_mod

        director_mod.set_seat_doors(old, None)
        director_mod.set_seat_doors(new, self)
        self.view_to_driver()
        for ident in tuple(self._player_codex):
            door = self.doors[ident]
            self._release(door)
            threading.Thread(target=door.stop, daemon=True).start()

    # -- settings ------------------------------------------------------------------

    def view_to_driver(self) -> bool:
        """The most ships the view draws (`view.ships_most`), given to the driver that serves
        them: at the start, at each new game and as the settings are kept. Whether it changed."""
        s, _error = self.settings_or_defaults()
        most = s["view"][settings_mod.SHIPS_MOST]
        changed = getattr(self.driver, "ships_most", None) != most
        self.driver.ships_most = most
        return changed

    @property
    def path(self) -> Path:
        return self.settings_path or settings_mod.settings_path()

    def settings(self) -> dict[str, Any]:
        return settings_mod.load_settings(self.path)

    def settings_passed_over(self) -> str:
        """What of the settings' file this build passes over, in words, or "": a section or a
        field a later build knows (`settings.load_settings`). A file that cannot be read says so
        elsewhere."""
        said: list[str] = []
        try:
            settings_mod.load_settings(self.path, said)
        except SettingsError:
            return ""
        return " ".join(said)

    def settings_or_defaults(self) -> tuple[dict[str, Any], str]:
        try:
            return self.settings(), ""
        except SettingsError as e:
            import copy

            return copy.deepcopy(settings_mod.DEFAULTS), str(e)

    def scenarios_place(self) -> Path:
        s, _ = self.settings_or_defaults()
        return settings_mod.place(s, "scenarios", self.path)

    def callable_models(self) -> dict[str, str]:
        """The models the settings can call through the API door, by name to the dialect
        (package 67: the director's seats are for these); none where the settings cannot
        be read."""
        try:
            return settings_mod.callable_models(self.settings())
        except SettingsError:
            return {}

    def api_model(self) -> str:
        s, _ = self.settings_or_defaults()
        return str(((s.get("doors") or {}).get("api") or {}).get("model") or "")

    def _program_set(self, config: Mapping[str, Any]) -> str:
        """The door's program as its settings name it. Under a test run a path in the
        person's own settings file is not taken (`codex.searching`): a harbour a test
        left at its default settings would otherwise start the program the person
        installed. A settings file the test itself named is read as ever."""
        from freesail.agents import codex

        own = settings_mod.settings_path(
            environ={k: v for k, v in os.environ.items() if k != settings_mod.SETTINGS_ENV}
        )
        if not codex.searching() and self.path == own:
            return ""
        return str(config["executable"])

    def codex_seat_refusal(self) -> str | None:
        from freesail.agents.codex import seat_refusal

        # on by the owner's tick on the door's card or by the server's variable, either one
        config = self.settings_or_defaults()[0]["doors"]["codex"]
        return seat_refusal(
            self._program_set(config), switched=config.get("director_seats") is True
        )

    def claude_seat_refusal(self) -> str | None:
        """Why a director's seat through the second command-line door is not given here, in
        words for the director; None where it is. The owner's switch is the door's own, in
        the harbour's settings, off until the owner turns it on: a scenario that carries a
        grant starts no session on the owner's account by that alone."""
        from freesail.agents import claude_cli

        config = self.settings_or_defaults()[0]["doors"][claude_cli.DOOR]
        if config.get("director_seats") is not True:
            return (
                "the owner has not enabled the director's seats through that door here (the "
                "harbour's settings)"
            )
        if claude_cli.executable(self._program_set(config)) is None:
            return "that door's program was not found (its executable is in the harbour's settings)"
        return None

    # -- what there is -------------------------------------------------------------

    def catalogue(self) -> dict[str, Any]:
        from freesail.agents import director as director_mod
        from freesail.world.chart import load_manifest
        from freesail.world.nations import load_nations
        from freesail.world.scenarios import STATION_HOLDERS
        from freesail.world.ships import DESCRIPTIONS

        scenarios = [
            self._scenario_entry(p, own=False) for p in sorted(GAME_SCENARIOS.glob("*.yaml"))
        ]
        own = self.scenarios_place()
        if own.is_dir():
            scenarios += [self._scenario_entry(p, own=True) for p in sorted(own.glob("*.yaml"))]
        shelves = self._shelve(scenarios)
        manifest = load_manifest()
        books = [_rel(p) for p in sorted(GAME_BOOKS.glob("*.orders"))]
        if own.is_dir():
            books += [str(p) for p in sorted(own.glob("*.orders"))]
        briefs = {}
        for name in director_mod.starter_briefs():
            with contextlib.suppress(OSError, yaml.YAMLError):
                briefs[name] = yaml.safe_load(
                    (director_mod.BRIEFS_DIR / f"{name}.yaml").read_text(encoding="utf-8")
                )
        return {
            "scenarios": scenarios,
            "shelves": shelves,
            "first_game": self.first_game(scenarios),
            "ships": [_rel(p) for p in sorted(SHIPS_DIR.glob("*.yaml")) if not _is_boat(p)],
            "seats": list(SEATS),
            "stations": list(STATIONS),
            "holders": list(STATION_HOLDERS),
            "doors": list(DOOR_KINDS),
            "paces": list(settings_mod.PACES),
            "briefs": briefs,
            "books": books,
            "descriptions": list(DESCRIPTIONS),
            "kinds": self.kinds(),
            "squadrons": self.squadron_words(),
            "posts": self.posts(),
            # the signal books a ship may hold beside her own: a nation's root. `basic`, the
            # foundation every nation's books stand on, is left out: it is not shown to be a
            # book a ship holds apart (the lead's ruling: not guessed)
            "signal_books": sorted(
                p.name
                for p in (ROOT / "data" / "signals").iterdir()
                if p.is_dir() and p.name != "basic"
            ),
            "fits": self.fits(),
            "nations": list(load_nations().nations),
            "regions": self.regions(manifest),
            # the sources of the chart's data in the manifest's words, for the credits' tab
            # where the game in play has no chart to name them, or none is in play: the
            # scenario maker draws its coasts from the same data (carried fault 179)
            "chart_sources": str(manifest.get("attribution") or ""),
            "ports": self.ports(),
            "scenarios_place": str(own),
        }

    _names: dict[str, tuple[float, str, int | None]] = {}

    def _scenario_entry(self, path: Path, own: bool) -> dict[str, Any]:
        """A scenario for the lists: its path as a driver takes it and its name (read once
        a change of the file)."""
        key = str(path)
        try:
            mtime = path.stat().st_mtime
        except OSError:
            mtime = 0.0
        cached = Harbour._names.get(key)
        if cached is None or cached[0] != mtime:
            name = path.stem
            year: int | None = None
            with contextlib.suppress(OSError, yaml.YAMLError, AttributeError):
                doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
                name = str(doc.get("name") or path.stem)
                with contextlib.suppress(ValueError, TypeError):
                    year = int(str(doc.get("start"))[:4]) if doc.get("start") else None
                if doc.get("follows_history") is True:
                    # decision 69: said on the harbour's page in the world's words
                    name += ", keeping to the course of history"
            Harbour._names[key] = (mtime, name, year)
            cached = Harbour._names[key]
        return {
            "path": _rel(path) if not own else str(path),
            "name": cached[1],
            "own": own,
            # the year she begins in (package 96b, step 8), where the file says a day
            "year": cached[2],
        }

    def shelves(self) -> list[dict[str, Any]]:
        """The shelves as the file has them (`client/harbour-shelves.yaml`): each its id, its
        title, its line, whether it is shown only when asked for, and its scenarios in
        order, each `{file, says}`. A file that is missing or cannot be read gives no
        shelves, and every scenario then stands unsorted: the list is never lost to it."""
        try:
            mtime = SHELVES_FILE.stat().st_mtime
        except OSError:
            return []
        cached = Harbour._shelves
        if cached is None or cached[0] != mtime:
            out: list[dict[str, Any]] = []
            with contextlib.suppress(OSError, yaml.YAMLError, AttributeError, TypeError):
                doc = yaml.safe_load(SHELVES_FILE.read_text(encoding="utf-8")) or {}
                for shelf in doc.get("shelves") or []:
                    if not isinstance(shelf, dict) or not str(shelf.get("id") or "").strip():
                        continue
                    out.append(
                        {
                            "id": str(shelf["id"]).strip(),
                            "title": str(shelf.get("title") or shelf["id"]).strip(),
                            "says": " ".join(str(shelf.get("says") or "").split()),
                            "hidden": shelf.get("hidden") is True,
                            "scenarios": [
                                {
                                    "file": str(s.get("file") or "").strip(),
                                    "says": " ".join(str(s.get("says") or "").split()),
                                    "seat": " ".join(str(s.get("seat") or "").lower().split()),
                                }
                                for s in shelf.get("scenarios") or []
                                if isinstance(s, dict)
                            ],
                        }
                    )
                first = doc.get("first_game")
                if isinstance(first, dict) and str(first.get("file") or "").strip():
                    says = first.get("says") or []
                    says = [says] if isinstance(says, str) else list(says)
                    Harbour._first = {
                        "file": str(first["file"]).strip(),
                        "says": [" ".join(str(x).split()) for x in says if str(x).strip()],
                    }
                else:
                    Harbour._first = None
            Harbour._shelves = (mtime, out)
            cached = Harbour._shelves
        return cached[1]

    _shelves: tuple[float, list[dict[str, Any]]] | None = None
    _first: dict[str, Any] | None = None

    def first_game(self, scenarios: list[dict[str, Any]]) -> dict[str, Any] | None:
        """The game the first panel names (package 96b, step 2): the shelves' file's
        `first_game`, as `{path, name, says: [lines]}`; None where the file names none or
        names a scenario that is not there (the panel then offers the lessons alone)."""
        self.shelves()
        first = Harbour._first
        if first is None:
            return None
        for entry in scenarios:
            if not entry["own"] and Path(entry["path"]).stem == first["file"]:
                return {"path": entry["path"], "name": entry["name"], "says": first["says"]}
        return None

    def saves(self) -> dict[str, Any]:
        """The saves in the saves place, newest first (package 96b, step 2: the first
        panel's "take up a saved game"): each by its name as `save NAME` wrote it and the
        time its file was written. Their names alone: no save is opened."""
        place = self.places.saves
        found: list[tuple[float, str]] = []
        with contextlib.suppress(OSError):
            for p in place.glob("*.json"):
                with contextlib.suppress(OSError):
                    if p.is_file():
                        found.append((p.stat().st_mtime, p.stem))
        found.sort(reverse=True)
        return {
            "place": str(place),
            "saves": [
                {"name": name, "written": time.strftime("%Y-%m-%d %H:%M", time.localtime(at))}
                for at, name in found[:SAVES_LISTED]
            ],
        }

    def _shelve(self, scenarios: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Each scenario of the list given its shelf, its place on it and its sentence
        (`shelf`, `order`, `says`), and the list put in the shelves' order: the player's
        own first, then the file's shelves, then the game's scenarios no shelf names.
        Returns the shelves that hold a scenario, in that order, each `{id, title, says,
        hidden}`."""
        named: dict[str, tuple[int, int, str, str, str]] = {}
        file_shelves = self.shelves()
        for i, shelf in enumerate(file_shelves, start=1):
            for j, s in enumerate(shelf["scenarios"]):
                named.setdefault(s["file"], (i, j, shelf["id"], s["says"], s["seat"]))
        last = len(file_shelves) + 1
        for n, entry in enumerate(scenarios):
            entry["seat"] = ""
            if entry["own"]:
                at, entry["shelf"], entry["says"] = (0, n), SHELF_OWN["id"], ""
            else:
                stem = Path(entry["path"]).stem
                i, j, shelf_id, says, seat = named.get(
                    stem, (last, n, SHELF_UNSORTED["id"], "", "")
                )
                at, entry["shelf"], entry["says"], entry["seat"] = (i, j), shelf_id, says, seat
            entry["order"] = at
        scenarios.sort(key=lambda e: e["order"])
        for n, entry in enumerate(scenarios):
            entry["order"] = n
        used = {e["shelf"] for e in scenarios}
        every = [SHELF_OWN, *file_shelves, SHELF_UNSORTED]
        return [
            {k: shelf[k] for k in ("id", "title", "says", "hidden")}
            for shelf in every
            if shelf["id"] in used
        ]

    # -- the ships' kinds, fits and roles (package 96b, step 5) -------------------------

    _kinds: list[dict[str, Any]] | None = None
    _fits: dict[str, dict[str, Any]] | None = None
    _fits_lock = threading.Lock()

    def kinds(self) -> list[dict[str, Any]]:
        """What another ship may be (`world.ships.DESCRIPTIONS`), each with her ship file,
        her rig and what she is in the file's words, the fit she carries as that kind and
        the roles her file gives her (package 75; "" and [] where the file gives none): the
        ship's card fills its blanks from these and invents nothing."""
        if Harbour._kinds is None:
            from freesail.world.ships import DESCRIPTIONS, description

            out = []
            for key in DESCRIPTIONS:
                d = description(key)
                out.append(
                    {
                        "id": key,
                        "file": str(d.get("file") or ""),
                        "rig": str(d.get("rig") or ""),
                        "what": str(d.get("what") or ""),
                        "fit": str(d.get("fit") or ""),
                        "roles": [str(r) for r in d.get("roles") or []],
                    }
                )
            Harbour._kinds = out
        return Harbour._kinds

    _posts: dict[str, list[str]] | None = None

    def posts(self) -> dict[str, list[str]]:
        """The posts of each ship file's wardroom (package 96b, step 7): the roles of
        `data/people/<her file's name>.yaml`, by her ship file, in the file's order; none
        for a ship with no wardroom file. A person the scenario names by one of these is
        the officer of her muster at that post; by any other role, a person added."""
        if Harbour._posts is None:
            out: dict[str, list[str]] = {}
            for p in sorted(SHIPS_DIR.glob("*.yaml")):
                if _is_boat(p):
                    continue
                roles: list[str] = []
                with contextlib.suppress(OSError, yaml.YAMLError, AttributeError, TypeError):
                    doc = yaml.safe_load(
                        (ROOT / "data" / "people" / p.name).read_text(encoding="utf-8")
                    )
                    for entry in (doc or {}).get("wardroom") or []:
                        role = " ".join(str(entry.get("role") or "").lower().split())
                        if role and role not in roles:
                            roles.append(role)
                out[_rel(p)] = roles
            Harbour._posts = out
        return Harbour._posts

    @staticmethod
    def squadron_words() -> dict[str, Any]:
        """What a squadron's card chooses from (package 96b, step 6): the game's own kinds
        and formations (`world.squadrons.KINDS`, `FORMATIONS`), the books a set may sail by
        (`data/squadrons/`), and the words that name the player's ship among the members."""
        from freesail.world.squadrons import FORMATIONS, KINDS, PLAYER_ID

        books = sorted(p.stem for p in (ROOT / "data" / "squadrons").glob("*.yaml"))
        return {
            "kinds": list(KINDS),
            "formations": list(FORMATIONS),
            "books": books,
            "player": PLAYER_ID,
        }

    def fits(self) -> dict[str, dict[str, Any]]:
        """Each ship file's fits of guns by name and the one she carries when none is said
        (`armament.fits`, `armament.default`; a file with no armament has none): what the
        player's `ship.fit` and another ship's `fit` may be. Read once (the ships' files
        are long)."""
        with Harbour._fits_lock:
            if Harbour._fits is not None:
                return Harbour._fits
            from freesail.ship.loader import load_spec
            from freesail.ship.schema import sweeps_options

            out: dict[str, dict[str, Any]] = {}
            for p in sorted(SHIPS_DIR.glob("*.yaml")):
                if _is_boat(p):
                    continue
                names: list[str] = []
                default = ""
                with contextlib.suppress(Exception):  # a file that does not load has none
                    spec = load_spec(_rel(p))
                    armament = spec.armament
                    if armament is not None:
                        names = [str(n) for n in armament.fits]
                        default = str(armament.default or "")
                        names += sweeps_options(spec)
                out[_rel(p)] = {"fits": names, "default": default}
            Harbour._fits = out
        return Harbour._fits

    def ship_warnings(self, fields: dict[str, Any]) -> list[str]:
        """What the loader takes of the other ships and the game would refuse or pass over
        later, said at the proof (the design's traps 4 and 5): a fit her kind's file has
        not (refused only when she is promoted to a full crew), and a heading (read by
        nothing: she heads for her first mark)."""
        from freesail.ship.schema import UNARMED
        from freesail.world.ships import description, description_key

        out: list[str] = []
        fits = self.fits()
        ships = fields.get("ships") if isinstance(fields.get("ships"), list) else []
        for s in ships:
            if not isinstance(s, dict):
                continue
            name = str(s.get("name") or s.get("id") or s.get("description") or "a ship")
            key = description_key(str(s.get("description") or s.get("kind") or ""))
            fit = " ".join(str(s.get("fit") or "").split())
            if key is not None and fit and fit != UNARMED:
                known = fits.get(str(description(key).get("file") or ""), {}).get("fits") or []
                if fit not in known:
                    has = ", ".join(known) if known else "none"
                    out.append(
                        f"  To know: {name}'s fit '{fit}' is none of her file's ({has}, or "
                        f"{UNARMED}); the game takes it now and refuses her when she comes "
                        "close and is given her full crew."
                    )
            if s.get("heading_deg") is not None:
                out.append(
                    f"  To know: {name}'s heading is read by nothing; another ship heads along "
                    "the first leg of her goal."
                )
        return out

    def regions(self, manifest: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """The chart's regions, from the manifest given or else read here."""
        from freesail.world.chart import load_manifest

        if manifest is None:
            manifest = load_manifest()
        return [
            {"id": rid, "title": str(spec.get("title") or rid), "bounds": spec.get("bounds")}
            for rid, spec in (manifest.get("regions") or {}).items()
        ]

    def ports(self) -> list[dict[str, Any]]:
        """Every port with its road (the anchorage the port's file names, placed by the
        chart's feature) and the region it lies in: a start the maker offers."""
        if self._ports is not None:
            return self._ports
        from freesail.world.chart import ChartError, load_chart
        from freesail.world.ports import load_port, port_files

        try:
            chart = load_chart("atlantic-east")
        except ChartError:
            chart = None
        regions = self.regions()
        out = []
        for pid, path in port_files().items():
            try:
                port = load_port(path, chart)
                spot = port.anchorage
            except Exception:  # noqa: BLE001  (a port the chart cannot place is left out)
                continue
            lat, lon = spot.position.lat_deg, spot.position.lon_deg
            region = next(
                (
                    r["id"]
                    for r in regions
                    if r.get("bounds")
                    and r["bounds"]["south"] <= lat <= r["bounds"]["north"]
                    and r["bounds"]["west"] <= lon <= r["bounds"]["east"]
                ),
                "",
            )
            out.append(
                {
                    "id": pid,
                    "name": port.name,
                    "road": spot.name,
                    "lat_deg": round(lat, 4),
                    "lon_deg": round(lon, 4),
                    "region": region,
                    "nation": port.nation,
                }
            )
        self._ports = out
        return out

    def chart(self, region: str) -> dict[str, Any]:
        """A region's coast, simplified, its bounds and the ports in it: the maker's chart,
        for pricking a start (no truth's depth, nothing a player would not see on the
        game's own chart)."""
        if region in self._charts:
            return self._charts[region]
        from freesail.world.chart import ChartError, load_chart

        try:
            chart = load_chart(region)
        except (ChartError, KeyError) as e:
            raise HarbourError(f"There is no chart of '{region}' ({e}).", 404) from None
        south, north, west, east = chart.bounds

        def thinned(lines: list[list[list[float]]]) -> list[list[list[float]]]:
            kept_lines = []
            for line in lines:
                kept: list[list[float]] = []
                for lon, lat in line:
                    if (
                        kept
                        and abs(lon - kept[-1][0]) < COAST_STEP_DEG
                        and abs(lat - kept[-1][1]) < COAST_STEP_DEG
                    ):
                        continue
                    kept.append([round(lon, 4), round(lat, 4)])
                if len(kept) >= 2:
                    kept_lines.append(kept)
            return kept_lines

        coast = thinned(chart.coast_lines())
        out = {
            "region": region,
            "title": chart.spec.get("title", region) if hasattr(chart, "spec") else region,
            "bounds": {"south": south, "north": north, "west": west, "east": east},
            "coast": coast,
            "ports": [p for p in self.ports() if p["region"] == region],
        }
        self._charts[region] = out
        return out

    # -- the game ------------------------------------------------------------------

    def start(self, choices: dict[str, Any]) -> dict[str, Any]:
        """A new game from the page's choices, made by the server's own `prepare_game` and
        taken up in place of the one in play (the clock held, as at every start: the
        driver's `go` runs it). Refused in words."""
        from freesail.ui import server

        s, _ = self.settings_or_defaults()
        args = server.server_parser().parse_args([])
        scenario = str(choices.get("scenario") or "").strip()
        ship = str(choices.get("ship") or "").strip()
        load = str(choices.get("load") or "").strip()
        if not (scenario or ship or load):
            raise HarbourError("Choose a scenario, a ship or a save to load.")
        # every file the start names lies in the server's folders (package 115, part A),
        # a save in the saves place or the game's folder; refused in words, unopened
        try:
            args.scenario = str(self.places.readable(scenario, "scenario")) if scenario else None
            args.ship = str(self.places.readable(ship, "ship's file")) if ship else None
            args.load = str(self.places.save_to_load(load)) if load else None
            book = str(choices.get("standing_orders") or "").strip()
            args.standing_orders = str(self.places.book(book)) if book else None
            brief = str(choices.get("director_brief") or "").strip()
            args.director_brief = self.places.brief(brief) if brief else None
        except PlaceRefused as e:
            raise HarbourError(str(e), 403) from None

        def number(name: str, kind: type, default: Any = None) -> Any:
            value = choices.get(name)
            if value in (None, ""):
                return default
            try:
                return kind(value)
            except (TypeError, ValueError):
                raise HarbourError(
                    f"The {name.replace('_', ' ')} is a number, not '{value}'."
                ) from None

        args.seed = number("seed", int)
        game = s.get("game") or {}
        args.time = number("time", float, float(game.get("compression") or 1.0))
        seat = str(
            choices.get("seat") if choices.get("seat") is not None else game.get("seat") or ""
        )
        args.seat = seat.strip() or None
        pace = str(choices.get("pace") or game.get("pace") or "rule")
        if pace not in settings_mod.PACES:
            raise HarbourError(f"The pace is one of {', '.join(settings_mod.PACES)}.")
        args.lockstep = pace == "lockstep"
        args.free_running = pace == "free"
        crewed = game.get("crewed") or {}
        args.crewed_cap = number("crewed_cap", int, crewed.get("cap"))
        args.crewed_range = number("crewed_range", float, crewed.get("range_nm"))
        args.crewed_stationed = choices.get("crewed_stationed") or crewed.get("stationed") or None
        business = str(choices.get("business") or "").strip().lower()
        if business not in ("", "on", "off"):
            raise HarbourError("The business is on, off, or as the scenario says.")
        args.business = business or None
        args.ease_on_station = bool(choices.get("ease_on_station"))
        # package 96b, step 3: the ship the player is aboard (the server's `--ship`), and
        # the wind and the heading of a bare ship (`--wind`, `--heading`), as the command
        # line has always taken them
        args.aboard = " ".join(str(choices.get("aboard") or "").split()) or None
        wind = str(choices.get("wind") or "").replace(" ", "")
        if wind:
            parts = wind.split(",")
            try:
                if len(parts) != 2:
                    raise ValueError
                from_deg, knots = float(parts[0]), float(parts[1])
            except ValueError:
                raise HarbourError(
                    "The wind is where it blows from in degrees and its knots, as '225,15'."
                ) from None
            if not (0.0 <= from_deg <= 360.0 and 0.0 <= knots <= 100.0):
                raise HarbourError(
                    "The wind is from 0 to 360 degrees and of 0 to 100 knots, as '225,15'."
                )
            args.wind = f"{from_deg:g},{knots:g}"
        args.heading = number("heading", float)
        if args.heading is not None and not 0.0 <= args.heading <= 360.0:
            raise HarbourError("The heading is from 0 to 360 degrees.")
        if self.started and not choices.get("lose_unsaved"):
            # the same question as *end the game* asks (`end`), at the other place where a
            # game in play is let go: what was played since its last save is lost only on
            # the player's word (carried fault 493: another game begun threw the running
            # one away, eighteen minutes past its save, without a word). Asked before
            # anything is made or replaced, and after every refusal of the choices themselves
            # (a name out of the game's folders, a number that is none): a start that is refused
            # anyway asks nothing first
            lost = self.driver.unsaved()
            if lost:
                raise HarbourError(f"{lost} {BEGIN_ALL_THE_SAME_WORDS}", 409)
        lines: list[str] = []
        try:
            world = server.prepare_game(args, say=lines.append)
        except SystemExit as e:
            raise HarbourError(str(e) or "The game could not be started.") from None
        except (OSError, ValueError, KeyError) as e:
            raise HarbourError(f"The game could not be started: {e}") from None
        except Exception as e:  # noqa: BLE001  (an OrderError of the seat, and the like)
            raise HarbourError(f"The game could not be started: {e}") from None
        from freesail.ui.console import PACE_FREE, PACE_LOCKSTEP, PACE_RULE

        rule = {"rule": PACE_RULE, "lockstep": PACE_LOCKSTEP, "free": PACE_FREE}[pace]
        # who the scenario says holds each station (step 9: the page offers the doors of those
        # it gives to a model), read before the game is taken up
        plan = self.plan(scenario)
        # the driver's lock held from the world's replacing to the game's words: `game_state`
        # reads under it, not under the harbour's, and a page that asks between must find one
        # whole game. Without it a first start could be found started with its plan not yet
        # said (the stations' table then showed the officer with no model asked for, and the
        # browser's test of it failed once in many runs beside other workers; found by package
        # 90's engine builder at A1d's tiers), and a second start the new world beside the
        # last game's words and plan (the lead's checker). The harbour's lock first, then the
        # driver's, as everywhere; nothing takes them the other way round.
        with self._lock, self.driver.lock:
            self.driver.replace_world(
                world, compression=args.time, pace=rule, ease_on_station=args.ease_on_station
            )
            self.game = {
                "scenario": scenario,
                "ship": ship,
                "load": load,
                "seat": args.seat or "",
                "aboard": args.aboard or "",
                "pace": pace,
                "director_brief": args.director_brief or "",
                "lines": lines,
                "plan": plan,
            }
            if load:
                self.driver.taken_up_from_a_save()
                # package 148: a seat through a command-line agent the save holds is shown
                # as it was and said to be unseated; a replay starts no session
                lines.extend(self.seats_as_saved_lines(self.driver.world))
            self.started = True
            self.games += 1
        return {"lines": lines, "game": self.game_state()}

    def no_game(self) -> str:
        """Why no game is in play, "" while one is (`Desk.no_game`)."""
        if self.started:
            return ""
        return "the harbour's game was ended" if self.games else "the harbour has begun none yet"

    def end(self, lose_unsaved: bool = False) -> dict[str, Any]:
        """The game in play ended, the harbour kept (the owner's note 2 of gate M7): the
        doors of the models' stations closed as the harbour closes one (`stop_door`), the
        clock stopped and the World let go for one with no game in it, as the harbour
        begins with none; nothing saved is touched. Refused in words while what was played
        since the last save would be lost, until the player says so (`lose_unsaved`)."""
        from freesail.core.world import Scenario, World
        from freesail.ui.console import DEFAULT_SEED
        from freesail.ui.server import last_words

        before: dict[int, int] = {}
        games = self.games  # the game this asking is of
        if self.started and (lose_unsaved or not self.driver.unsaved(stations_saved=True)):
            # the stations' last word before their doors are closed (the owner, 30 December
            # 2026), with no lock held: a model writing in its journal asks the game for it
            for seat in list(getattr(self.driver.desk, "seats", {}).values()):
                before[id(seat)] = len(getattr(seat, "saves", []) or [])
            if last_words(self.driver):
                # the player's word to end is had, and nothing of the play was unsaved, or he said
                # to lose it: what the stand-downs wrote in the log since is no play of his, and
                # is in the saves they left (VERDICT-50: the end was refused, the stations gone)
                lose_unsaved = True
        # the harbour's lock held throughout, so that no start or door begun from another
        # page comes between the asking and the end; the driver's only for the World's
        # replacing (the start's order: the harbour's first, then the driver's), so that a
        # page that asks while a game ends finds the whole game or none
        with self._lock:
            if not self.started:
                raise HarbourError("No game is in play to end.", 409)
            if self.games != games:
                # another was begun while the stations were waited for, and is not touched: it
                # was ended in its place, with its play not saved (VERDICT-52)
                raise HarbourError(
                    "That game is ended already; the game now in play is another.", 409
                )
            lost = self.driver.unsaved()
            seated = [d for d in self.doors.values() if d.running]
            if lost and not lose_unsaved:
                words = lost + " End it all the same, or save it first."
                if seated:
                    # the stand-down of a seated station saves the game as it stands then,
                    # among the player's own saves: said before, and named after
                    words += (
                        " The models' stations are stood down first, and each stand-down saves "
                        "the game as it stands then, among your saves."
                    )
                raise HarbourError(words, 409)
            desk = self.driver.desk
            seats = list(getattr(desk, "seats", {}).values()) if desk is not None else []
            for seat in seats:
                before.setdefault(id(seat), len(getattr(seat, "saves", []) or []))
            # the doors first, the driver's lock not held: a door stopping asks the game to
            # release its station, and the release saves the station's record as it always has
            self._sessions_close()
            for door in list(self.doors.values()):
                # (and one whose session has ended and whose station is kept: package 152)
                if door.running or self._keeps_for(door):
                    with contextlib.suppress(Exception):
                        self.stop_door(door.id)
            with self.driver.lock:
                self.driver.replace_world(
                    World(seed=DEFAULT_SEED, scenario=Scenario()),
                    compression=self.driver.compression,
                    pace=self.driver.pace.rule,
                )
                self.game = {}
                self.started = False
                self.games += 1
                self.seat_doors, self._seat_world = {}, None
            # a door begun from a page while the doors stopped (`start_door` takes no lock:
            # the clock's tending starts the director's under the driver's) is stopped too;
            # with no game in play none can begin after
            self._sessions_close()
            for door in list(self.doors.values()):
                # (and one whose session has ended and whose station is kept: package 152)
                if door.running or self._keeps_for(door):
                    with contextlib.suppress(Exception):
                        self.stop_door(door.id)
            # the saves the stand-downs wrote, by the seats' own record of them (not by the
            # saves place's names, which a save of the same name would hide), each once: those
            # who leave in one second leave one game, and it is one file
            written = list(
                dict.fromkeys(
                    Path(path).stem
                    for seat in seats
                    for path in (getattr(seat, "saves", []) or [])[before.get(id(seat), 0) :]
                )
            )
        lines = ["The game is ended."]
        if written:
            lines.append(
                "The models' stations were stood down, and the game as it stood then was saved "
                f"as {', '.join(written)}, among your saves."
            )
        return {"lines": lines, "game": self.game_state()}

    def game_state(self) -> dict[str, Any]:
        from freesail.agents import director as director_mod

        d = self.driver
        with d.lock:
            w = d.world
            seat = getattr(w, "player_seat", None)
            brief = director_mod.brief_of(w)
            ship = getattr(w, "ship", None)
            name = getattr(ship, "name", "") or getattr(getattr(ship, "spec", None), "name", "")
            chart = getattr(w, "chart", None)
            out = {
                "started": self.started,
                "title": getattr(getattr(w, "scenario", None), "name", "") or "",
                "seed": w.seed,
                "tick": w.clock.tick,
                "stamp": w.clock.stamp(),
                "running": d.running,
                "compression": d.compression,
                "pace": d.pace.rule,
                "ship": str(name or ""),
                "seat": (
                    f"the player at the {seat.station.name}'s station"
                    if seat is not None and not seat.agent.released
                    else "the player at the captain's prompt"
                ),
                "director": brief.name if brief is not None else "",
                "chosen": dict(self.game),
                "games": self.games,
                # the stations' table (package 96b, step 9): the other ships with a captain
                # of their own, whose captain's station a door may ask for
                "captains": self._captains(w) if self.started else [],
                # the chart's sources in the words the chart names them by, for the credits'
                # tab (the lead's nudge 241, A1 and B2): None where the world has no chart,
                # which is the world's own to say (a position alone is no chart)
                "chart_sources": chart.attribution() if chart is not None else None,
            }
        return out

    @staticmethod
    def _captains(world: Any) -> list[str]:
        """The other ships on the sea with a captain of their own (an intent or a free
        intent: a brain), by name: those whose captain's station a model's door may ask for
        (the doors' `--ship`).

        ONLY THOSE WHOSE NAME THE PLAYER's DECK HAS FOR CERTAIN (`lookout.name_sure`; carried
        faults 636 and 649): the harbour's page draws a row for each, and it named an enemy
        under false colours whom the lookout had only as "a frigate". For certain, and not by
        her own word: a ship under the player's orders or of the player's own company, a
        prize, a friend who answered the private signal right. A NAME HAILED ACROSS THE WATER
        LISTS NOBODY (649): an honest stranger hailed was listed by her name and a liar, who
        gives a name that is not hers, was not, so the list told the one from the other where
        the deck cannot. AT THE OPENING the rule is the same, with one thing more (the door's
        reader's should: the clock stands at tick 0 until the player starts it, and the page
        may be read at leisure, so nothing is listed there by her nation): a ship whom an
        order of the scenario's, due and not yet given because the clock has not run, puts
        under the player's ship's orders is hers already (the tender a scenario gives is
        seated before the clock runs). A ship not listed is seated by the director's own
        order, or by a door that names her by hand: the game admits or refuses that as it
        did."""
        from freesail.world.lookout import name_sure

        deck = str(getattr(getattr(world, "own", None), "id", "") or "")
        tick = int(getattr(getattr(world, "clock", None), "tick", 0) or 0)
        due = [
            " ".join(str(text).lower().split())
            for at, text in (getattr(world, "_scenario_orders", None) or [])[
                int(getattr(world, "_scenario_order_i", 0) or 0) :
            ]
            if int(at) <= tick
        ]

        def ordered(name: str) -> bool:
            return f'ship "{name.lower()}": under the orders of the ship' in due

        out: list[str] = []
        vessels = getattr(getattr(world, "vessels", None), "vessels", None) or []
        own = getattr(getattr(world, "vessel", None), "id", None)
        for v in vessels:
            if getattr(v, "brain", None) is None or getattr(v, "done", False):
                continue
            if own is not None and getattr(v, "id", None) == own:
                continue
            name = str(getattr(v, "name", "") or "")
            if name and name not in out and (name_sure(world, v, deck) or ordered(name)):
                out.append(name)
        return out

    def plan(self, scenario: str) -> dict[str, str]:
        """Who the scenario says holds each station of the player's ship (its `stations:`;
        package 59, read by the page from step 9 of package 96b: the game itself reads only
        the player's seat): the station's name to player, model or rules; {} where the
        scenario says none or cannot be read."""
        if not scenario:
            return {}
        from freesail.world.scenarios import ScenarioError, read_scenario_text

        try:
            _text, fields = read_scenario_text(self.scenario_path(scenario))
        except (HarbourError, OSError, ScenarioError):
            return {}
        stations = fields.get("stations")
        if not isinstance(stations, dict):
            return {}
        return {
            " ".join(str(k).lower().split()): " ".join(str(v).lower().split())
            for k, v in stations.items()
        }

    def stations(self) -> list[dict[str, Any]]:
        """The stations held and by whom: the agent API's (a model's, through a door) and
        the player's seat."""
        d = self.driver
        out: list[dict[str, Any]] = []
        with d.lock:
            if d.desk is not None:
                # the desk lists, beside the stations held, the seats still in their consent
                # conversation and the seats stopped (a consent declined, a door stopped
                # before an answer), and those without their ship: each is passed on with
                # its phase ("station": seated; "consent": asked, not yet answered;
                # "stopped": nobody's), and an unseated seat's ship is had from the desk's
                # own seat (package 96b, step 9's mend: the table counts only a seated
                # station as held)
                unseated = [s for s in d.desk.seats.values() if s.phase != "station"]
                for st in d.desk.stations():
                    phase = str(st.get("phase") or "station")
                    if st.get("state") == "released":
                        phase = "stopped"
                    ship = str(st.get("ship") or "")
                    if phase != "station" and not ship:
                        seat = next(
                            (
                                s
                                for s in unseated
                                if s.station == st.get("station")
                                and s.model_name == st.get("model_name")
                                and s.phase == phase
                            ),
                            None,
                        )
                        if seat is not None:
                            unseated.remove(seat)
                            ship = str(seat.ship or "")
                    out.append(
                        {
                            "station": st.get("station"),
                            "ship": ship,
                            "holder": st.get("model_name") or "",
                            "door": st.get("door") or "",
                            "line": st.get("line") or "",
                            "phase": phase,
                        }
                    )
            seat = getattr(d.world, "player_seat", None)
            if seat is not None and not seat.agent.released:
                name = seat.station.name
                out = [x for x in out if x["station"] != name or x["ship"]]
                out.append(
                    {
                        "station": name,
                        "ship": "",
                        "holder": "the player",
                        "door": "the browser",
                        "line": f"The {name}: the player, at the browser.",
                        "phase": "station",
                    }
                )
        return out

    def state(self) -> dict[str, Any]:
        s, error = self.settings_or_defaults()
        desktop = self.desktop_path(s)
        present: list[str] = []
        with contextlib.suppress(OSError, ValueError):
            import json

            doc = json.loads(desktop.read_text(encoding="utf-8"))
            present = sorted(
                k for k in (doc.get("mcpServers") or {}) if k.startswith(settings_mod.ENTRY_PREFIX)
            )
        return {
            "game": self.game_state(),
            "stations": self.stations(),
            "doors": [self.door_state(door) for door in tuple(self.doors.values())],
            "saves": self.saves(),
            "settings": {"path": str(self.path), "error": error},
            "credential": settings_mod.credential_words(),
            "desktop": {
                "path": str(desktop),
                "entries": present,
                "clients_own": settings_mod.not_the_clients_own(desktop),
                "place_by": self.desktop_place_by(s),
            },
            "url": self.game_url,
            # said on the page beside the door that is for the player's own play, where
            # the game is served to other devices; "" otherwise
            "own_play_warning": OWN_PLAY_ONLY_WORDS if self.served_beyond_this_machine() else "",
        }

    # -- the doors -----------------------------------------------------------------

    def desktop_path(self, s: dict[str, Any] | None = None) -> Path:
        s = s if s is not None else self.settings_or_defaults()[0]
        given = str((s.get("places") or {}).get("desktop_config") or "")
        return Path(given).expanduser() if given else settings_mod.desktop_config_path()

    def desktop_place_by(self, s: dict[str, Any] | None = None) -> str:
        """Whether the desktop client's file is named by the settings' place ("settings":
        a player may have set it because their client's file is there, which the game
        cannot know) or not (""): the page says less where it knows less."""
        s = s if s is not None else self.settings_or_defaults()[0]
        return "settings" if str((s.get("places") or {}).get("desktop_config") or "") else ""

    def desktop(self, stations: list[str], ship: str = "", write: bool = False) -> dict[str, Any]:
        """The desktop client's entries for the stations ticked, one each, and the client's
        file as it would read with them (shown first); written, with the old file kept
        beside it, only when `write` (the player's confirmation)."""
        s, error = self.settings_or_defaults()
        if error:
            raise HarbourError(error)
        chosen = [" ".join(str(x).lower().split()) for x in stations if str(x).strip()]
        if not chosen:
            raise HarbourError("Tick a station or more for the desktop client's entries.")
        entries = {
            settings_mod.entry_name(st, ship): settings_mod.desktop_entry(
                st, s, self.game_url, ship=ship
            )
            for st in chosen
        }
        path = self.desktop_path(s)
        existing = path.read_text(encoding="utf-8") if path.exists() else None
        try:
            doc = settings_mod.merged_desktop_config(existing, entries)
        except SettingsError as e:
            raise HarbourError(str(e)) from None
        import json

        out: dict[str, Any] = {
            "path": str(path),
            # the client's own file, where this is another: the client reads only its
            # own, and the page must not say that starting it again will serve
            "clients_own": settings_mod.not_the_clients_own(path),
            "place_by": self.desktop_place_by(s),
            "entries": entries,
            "text": json.dumps(doc, indent=2, ensure_ascii=False) + "\n",
            "written": False,
            "named": bool(((s.get("doors") or {}).get("desktop") or {}).get("model_name")),
            "long_wait": settings_mod.long_wait_words(s),
        }
        if write:
            try:
                backup = settings_mod.write_desktop_config(path, entries)
            except (SettingsError, OSError) as e:
                raise HarbourError(f"The client's file was not written: {e}") from None
            out["written"] = True
            out["backup"] = str(backup) if backup else ""
        return out

    def shortcut(self, write: bool = False) -> dict[str, Any]:
        path = settings_mod.shortcut_path()
        text = settings_mod.shortcut_text(root=ROOT)
        out = {"path": str(path), "text": text, "written": False}
        if write:
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8", newline="")
                if not sys.platform.startswith("win"):
                    path.chmod(0o755)
            except OSError as e:
                raise HarbourError(f"The shortcut was not written: {e}") from None
            out["written"] = True
        return out

    def door_argv(
        self, kind: str, station: str, ship: str = "", seat_model: str = "", model: str = ""
    ) -> list[str]:
        """A door's command line from the settings: the module's own flags, nothing more.
        `seat_model` is a director's seat's model (package 67): one of the models the
        settings can call, with its dialect, and the seated door's fold where the settings
        name one (`--budget-tokens`). `model` is the owner's own choice for a door he starts
        from the stations' table (package 96b, step 9): one of the same models the settings
        can call, with its dialect, and nothing more (no seat's fold: it is no seat of the
        director's); "" is the API door's own model, as before."""
        chosen = seat_model or model
        s, error = self.settings_or_defaults()
        if error:
            raise HarbourError(error)
        doors = s.get("doors") or {}
        station = " ".join(str(station).lower().split())
        if not station:
            raise HarbourError("Name the station the door asks for.")
        if kind == "api":
            d = doors.get("api") or {}
            if chosen:
                known = settings_mod.callable_models(s)
                if chosen not in known:
                    raise HarbourError(
                        "The settings call no model by that name (the API door's model and "
                        "the models beside it, doors.api.models)."
                    )
                model, dialect = chosen, known[chosen]
            else:
                model, dialect = str(d.get("model") or ""), str(d.get("dialect") or "")
            if not model:
                raise HarbourError(
                    "Name the API door's model in the settings (doors, the API door's model), "
                    "exactly as the API knows it: it has no default."
                )
            argv = [sys.executable, "-m", "freesail.agents.api", "--game", self.game_url]
            argv += ["--model", model, "--station", station]
            if dialect:
                argv += ["--dialect", dialect]
            if d.get("effort"):
                argv += ["--effort", str(d["effort"])]
            if seat_model and d.get("seat_budget_tokens") not in (None, ""):
                argv += ["--budget-tokens", str(d["seat_budget_tokens"])]
        elif kind == "local":
            if model:
                raise HarbourError(
                    "The local runner serves the one model its settings name; a model is "
                    "chosen for the API door alone."
                )
            d = doors.get("local") or {}
            argv = [sys.executable, "-m", "freesail.agents.local", "--game", self.game_url]
            argv += ["--endpoint", str(d.get("endpoint") or "http://127.0.0.1:8080")]
            if d.get("model"):
                argv += ["--model", str(d["model"])]
            argv += ["--station", station]
        else:
            raise HarbourError(
                f"There is no door '{kind}'; the harbour starts {', '.join(DOOR_KINDS)}."
            )
        if ship:
            argv += ["--ship", ship]
        return argv + [str(f) for f in d.get("flags") or []]

    def agent_ready(self, seat_model: str = "", *, seat: bool = False) -> dict[str, Any]:
        """What a session of the command-line agent is started with, or the refusal in
        words: the program, the model and the environment its process is given, the agent's
        own sign-in asked of the program (up to five seconds: never under the driver's
        lock, never on the clock's thread). `seat` for a director's seat, which needs the
        owner's switch and takes the seat's model; else the player's own, by the settings."""
        from freesail.agents import codex

        settings = self.settings_or_defaults()[0] if seat else self.settings()
        config = settings["doors"]["codex"]
        cli = codex.executable(self._program_set(config))
        if seat:
            if why := self.codex_seat_refusal():
                raise HarbourError(why)
            model = seat_model
        else:
            model = config["model"]
        if not model:
            raise HarbourError("Enter the exact Codex model ID in the harbour's settings.")
        if cli is None:
            raise HarbourError("Codex CLI was not found. Set its executable in Settings.")
        _no_control_characters("model's name", model)
        try:
            # the bridge the session starts, read here: its first import is not light,
            # and here is never under the driver's lock nor on the clock's thread
            import freesail.agents.mcp_server  # noqa: F401
        except ImportError as e:
            raise HarbourError(f"The game's MCP bridge cannot be started here ({e}).") from None
        # the environment the harbour has, less the keys of the game's other doors (the
        # session is not theirs to hold) and less what would put the session on a key
        # of its own maker's and not on the owner's sign-in; nothing else is taken out
        from freesail.agents import api

        env = dict(os.environ)
        for name in (*api.OTHER_DOORS_KEY_ENV, *codex.WITHHELD_ENV):
            env.pop(name, None)
        if not codex.signed_in_to_chatgpt(cli, env):
            raise HarbourError("Sign Codex CLI in to ChatGPT before seating a Codex model.")
        return {"cli": cli, "model": model, "env": env, "effort": config["effort"]}

    def served_beyond_this_machine(self) -> bool:
        """Whether the game was started to answer at an address other than this machine's
        own (a `--host` that is not the machine's loopback). The address is given at the
        server's start and no road changes it while the server runs."""
        from freesail.ui.guard import _loopback

        return any(not _loopback(h) for h in self.served_hosts)

    def claude_ready(self, seat_model: str = "", seat: bool = False) -> dict[str, Any]:
        """What a session of the second command-line agent is started with, or the
        refusal in words (`agents/claude_cli.py`): the program (found without leaning on
        the PATH), the model by its exact name, and the environment its process is given,
        less every key and every variable that could put the session elsewhere than on
        the player's own sign-in. The sign-in is asked of the program itself and read for
        three fields; nothing else of its answer is kept. Up to ten seconds: never under
        the driver's lock, never on the clock's thread. `seat` for a director's seat, which
        needs the owner's switch and takes the model its order named (`seat_model`, one the
        owner's grant names); else the player's own, by the settings."""
        from freesail.agents import api, claude_cli

        settings = self.settings_or_defaults()[0] if seat else self.settings()
        config = settings["doors"][claude_cli.DOOR]
        if seat and (why := self.claude_seat_refusal()):
            raise HarbourError(why)
        model = seat_model if seat else config["model"]
        if not model:
            raise HarbourError(
                "Enter the model's exact name, as the Claude Code program knows it, in the "
                "harbour's settings: consent is kept by that name."
            )
        _no_control_characters("model's name", model)
        if model.startswith("-"):
            raise HarbourError("A model's name does not begin with a dash.")
        _no_expansion("model's name", model)
        cli = claude_cli.executable(self._program_set(config))
        if cli is None:
            raise HarbourError(claude_cli.not_found_words(self._program_set(config)))
        try:
            import freesail.agents.mcp_server  # noqa: F401  (as `agent_ready`)
        except ImportError as e:
            raise HarbourError(f"The game's MCP bridge cannot be started here ({e}).") from None
        env = claude_cli.seat_env(os.environ)
        for name in api.OTHER_DOORS_KEY_ENV:
            env.pop(name, None)
        if why := claude_cli.signed_in(cli, env):
            raise HarbourError(why)
        return {"cli": cli, "model": model, "env": env, "effort": config["effort"]}

    def start_door(
        self,
        kind: str,
        station: str,
        ship: str = "",
        *,
        seat: str = "",
        seat_model: str = "",
        by: str = "",
        model: str = "",
        seat_number: int | None = None,
        ready: dict[str, Any] | None = None,
        effort: str = "",
    ) -> dict[str, Any]:
        """A door started as the server's subprocess: the owner's from the page, or a
        director's seat's (package 67: `seat` its key, `seat_model` its model, `by` "the
        director"), shown in the doors tab beside the owner's and marked so. A session of
        a command-line agent (package 148) is started with what `agent_ready` answered:
        `ready` where the clock's tending asked it beforehand, off its own thread."""
        if not self.started:
            raise HarbourError("Start a game first: a door is a client of the game in play.")
        launch = ""
        desk = self.driver.desk
        if kind == "codex":
            from freesail.agents import codex

            if desk is None:
                raise HarbourError("A Codex session needs a running game.")
            station = " ".join(station.lower().split())
            ship = " ".join(ship.split())
            if not station:
                raise HarbourError("Name the station the Codex session should join.")
            # a name the launch cannot carry is refused in words before anything is
            # reserved or started (a NUL makes the platform refuse the whole command line)
            _no_control_characters("station's name", station)
            _no_control_characters("ship's name", ship)
            if ready is None:
                ready = self.agent_ready(seat_model, seat=seat_number is not None)
            cli, model, env = ready["cli"], ready["model"], dict(ready["env"])
            try:
                # this session's own effort where one was chosen at its start, else the
                # settings' (medium where they say nothing)
                effort = settings_mod.codex_effort(effort, default=ready["effort"])
            except SettingsError as e:
                raise HarbourError(str(e)) from None
        elif kind == "claude":
            from freesail.agents import claude_cli

            if desk is None:
                raise HarbourError("A Claude Code session needs a running game.")
            if (seat_number is None) != (not seat) or (by and not seat):
                # a director's seat has its key and its number both, as the tending gives them
                raise HarbourError("A director's seat at this door is started by its number.")
            station = " ".join(station.lower().split())
            ship = " ".join(ship.split())
            if not station:
                raise HarbourError("Name the station the Claude Code session should join.")
            _no_control_characters("station's name", station)
            _no_control_characters("ship's name", ship)
            # the names go into the configuration the program reads, which may expand
            # a variable's name written so
            _no_expansion("station's name", station)
            _no_expansion("ship's name", ship)
            if ready is None:
                ready = self.claude_ready(seat_model, seat=seat_number is not None)
            cli, model, env = ready["cli"], ready["model"], dict(ready["env"])
            try:
                # this session's own effort where one was chosen at its start, else the
                # settings' (medium where they say nothing)
                effort = settings_mod.claude_effort(effort, default=ready["effort"])
            except SettingsError as e:
                raise HarbourError(str(e)) from None
        else:
            env = dict(os.environ)
            argv = self.door_argv(kind, station, ship, seat_model=seat_model, model=model)
        env["PYTHONUTF8"] = "1"
        env["PYTHONUNBUFFERED"] = "1"
        env["PYTHONPATH"] = os.pathsep.join(
            [str(ROOT)] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else [])
        )
        from freesail.agents.remote import DeskError

        with self.driver.lock:
            if not self.started:
                raise HarbourError("Start a game first: a door is a client of the game in play.")
            ident = f"d{next(self._ids)}"
            made: Path | None = None
            if kind == "codex":
                try:
                    if seat_number is None:
                        launch = desk.reserve_harbour_mcp(station, ship, model)
                    else:
                        # a director's seat: the game's one rule before its session is
                        # started, so that a model that left this game for good is sent
                        # no invitation in it
                        desk.check_seating(station, ship, model)
                except DeskError as e:
                    raise HarbourError(e.words, e.status) from None
            elif kind == "claude":
                try:
                    # reserved, and not admitted: the game gives this launch no station
                    # until the program's own first report has been read and is exactly
                    # what was asked (`Door._watched`)
                    launch = desk.reserve_harbour_mcp(
                        station, ship, model, admitted=False, director_seat=seat
                    )
                except DeskError as e:
                    raise HarbourError(e.words, e.status) from None
                # the station by the one name the desk bound the launch to, for the watch
                # and for the bridge alike: a name that only resolves to a station (a
                # person's, 'Mr Fox' brought aboard as director) was judged, and its
                # bridge started, by the name as typed, and so by a ship's list of tools
                # at the director's station (the door's reader, on 8fa45ef6)
                station = desk.harbour_mcp_station(launch) or station
            try:
                if kind == "codex":
                    if seat_number is not None and (why := self.codex_seat_refusal()):
                        # the switch or the program changed while the agent was asked
                        raise HarbourError(why)
                    key = desk.mcp_game_key(self.driver.world) if seat_number is not None else ""
                    argv = codex.seat_command(
                        cli,
                        ROOT,
                        self.game_url,
                        station,
                        ship,
                        model,
                        seat_number,
                        key,
                        harbour_mcp=launch,
                        effort=effort,
                    )
                more: dict[str, Any] = {}
                if kind == "claude":
                    if seat_number is not None and (why := self.claude_seat_refusal()):
                        # the switch or the program changed while the agent was asked
                        raise HarbourError(why)
                    argv = claude_cli.seat_command(
                        cli,
                        ROOT,
                        self.game_url,
                        station,
                        ship,
                        model,
                        harbour_mcp=launch,
                        effort=effort,
                    )
                    scratch = made = Path(tempfile.mkdtemp(prefix="freesail-seat-"))
                    more = {
                        "watch": claude_cli.Watch(model, claude_cli.game_tools(station)),
                        "stdin_text": claude_cli.seat_words(launch),
                        "on_admit": functools.partial(desk.admit_harbour_mcp, launch),
                        "on_refuse": functools.partial(desk.close_harbour_mcp, launch),
                        "scratch": scratch,
                        "cwd": scratch,
                        # what was asked of the program, said in the pane: never what is
                        # in force, which the program does not report
                        "asked_line": claude_cli.effort_words(effort),
                    }
                    if self.served_beyond_this_machine():
                        # the door's limit said in the session's pane, its first line,
                        # there for as long as the session runs
                        more["first_line"] = f"== {OWN_PLAY_ONLY_WORDS} =="
                door = Door(
                    ident,
                    kind,
                    " ".join(station.lower().split()),
                    argv,
                    ship=ship,
                    env=env,
                    by=by,
                    seat=seat,
                    seat_number=seat_number,
                    harbour_mcp=launch,
                    **more,
                )
            except BaseException as e:
                # whatever stopped the launch, its reservation is given up and never left
                # to the voyage; OSError and ValueError (an argument or a variable the
                # platform will not carry: a NUL) are said in words
                if launch:
                    desk.close_harbour_mcp(launch)
                if made is not None:  # the session's empty folder, with no session
                    shutil.rmtree(made, ignore_errors=True)
                if isinstance(e, OSError):
                    # the platform's words without the path it names (a folder of the
                    # person's own): a refusal is pasted back to the project
                    said = e.strerror or type(e).__name__
                    raise HarbourError(f"The door could not be started: {said}.") from None
                if isinstance(e, ValueError):
                    raise HarbourError(f"The door could not be started: {e}") from None
                raise
            self.doors[ident] = door
            if launch and not seat:
                self._player_codex.add(ident)
            return self.door_state(door)

    # -- the director's seats' doors (package 67; spec M7b §2a) ---------------------------

    def tend_seats(self) -> None:
        """The game starts the director's door (package 67): every seat held on the World
        in play and not yet served has the API door started for it as the harbour starts
        one from its page (its model one the settings can call, its key from the credential
        store in the door's own process, never the game's), marked the director's; a door
        whose seat is gone (unseat:, the spent budget, a lapse, a new game) is stopped if it
        still runs. Called by the driver's clock every tenth of a second, running or not;
        the stops are made off the clock's thread, since a stopping door asks the game to
        release its station.

        A seat through a command-line agent (package 148) has a session of that agent
        started for it instead. The agent's readiness is asked of its own program and may
        take five seconds, so it is asked off the clock's thread (`off_the_clock`) and the
        session is started at a later tending, when the answer is in: the clock never waits
        for it. A seat of that kind that a World read from a save already held has no
        session started for it: the director is told so, in words."""
        if not self.started:
            return
        from freesail.world import seats as seats_mod
        from freesail.world.orders import director_seats

        d = self.driver
        with d.lock:
            for ident in tuple(self._player_codex):
                door = self.doors[ident]
                if not door.running:
                    self._release(door)
            world = d.world
            if world is not self._seat_world:
                stale = [ident for ident, _ in self.seat_doors.values() if ident]
                self.seat_doors, self._seat_world = {}, world
                self._seat_checks = {}
                self._seat_phases = {}
                self._seat_stopping = {}
                self._seats_as_saved = self.seats_as_saved(world)
            else:
                stale = []
            seats = {k: dict(v) for k, v in director_seats(world).items()}
            for key, (ident, number) in list(self.seat_doors.items()):
                door = self.doors.get(ident or "")
                if key in seats and number == seats[key].get("number"):
                    if key in self._seat_phases and door is not None and door.running:
                        self._tell_consent(world, key, door)
                    if number is not None and door is not None and not door.running:
                        self._release(door)
                        self.seat_doors[key] = None, number
                        self._seat_phases.pop(key, None)
                        self._tell_director(
                            world,
                            f"The session started for MCP seat {door.seat_number} ended"
                            f"{_exit_code_words(door.proc.returncode)}. "
                            "Its status and output are in the harbour. "
                            + self._again_words(world, key),
                        )
                    continue
                self.seat_doors.pop(key)
                told = self._seat_phases.pop(key, None)
                if ident:
                    stale.append(ident)
                    if getattr(door, "harbour_mcp", ""):
                        self._seat_stopping[key] = ident
                    if key in seats:
                        # another seat is given at that station and waits for this session's
                        # end: the grace is for a program that may end of itself with nobody
                        # waiting, and here it would only keep the new seat's start back
                        self._no_grace.add(ident)
                    if told is not None and told[0] == "consent" and key not in seats:
                        # the seat went (its time ran out, or it was given up) while its
                        # session was still in its consent conversation
                        self._tell_director(world, _CONSENT_OVER_WORDS.format(where=told[1]))
            for key, (number, _box) in list(self._seat_checks.items()):
                if key not in seats or seats[key].get("number") != number:
                    del self._seat_checks[key]  # the seat went while its answer was awaited
            for key, seat in seats.items():
                if key in self.seat_doors:
                    continue
                kind = seat.get("door", "api")
                number = seat.get("number")
                if seats_mod.left_by_a_word(world, key, seat):
                    # its station was left by a word, and the minute's keeping of the seats
                    # has not yet ended it (the clock may be held): no door is started for it
                    self.seat_doors[key] = None, number
                    continue
                station, ship = self._seat_station(world, key, seat)
                model = str(seat.get("model") or "")
                where = f"{model} at {station}{' of ' + ship if ship else ''}"
                options: dict[str, Any] = {}
                refused: HarbourError | None = None
                if key in self._seat_stopping:
                    # a seat given again at a station whose earlier session is still being
                    # stopped: its start waits for that session's end and does not fail on it
                    old = self.doors.get(self._seat_stopping[key])
                    if old is not None and (
                        old.running
                        or (d.desk is not None and d.desk.harbour_mcp_held(old.harbour_mcp))
                    ):
                        continue
                    del self._seat_stopping[key]
                if kind in AGENT_KINDS:
                    if key in self._seats_as_saved and self._seats_as_saved[key] == number:
                        # a replay starts no session (package 148): the seat is as the
                        # save had it, unseated, until it is given again
                        # marked once the director has been told: a director whose
                        # door has not come back yet is told at a later tending
                        words = _AS_SAVED_WORDS.format(
                            where=where, again=self._again_words(world, key)
                        )
                        if self._tell_director(world, words):
                            self.seat_doors[key] = None, number
                        continue
                    # The desk addresses other ships by their canonical id for these seats.
                    ship = str(seat.get("ship") or (key if "station" not in seat else ""))
                    if key not in self._seat_checks:
                        self._seat_checks[key] = number, {}
                        self.off_the_clock(
                            functools.partial(
                                self._ask_agent, self._seat_checks[key][1], model, kind
                            )
                        )
                    box = self._seat_checks[key][1]
                    if not box:
                        continue  # the answer is not in yet: a later tending starts it
                    del self._seat_checks[key]
                    refused = box.get("refused")
                    options = {"seat_number": number, "ready": box.get("ready")}
                try:
                    if refused is not None:
                        raise refused
                    started = self.start_door(
                        kind,
                        station,
                        ship,
                        seat=key,
                        seat_model=model,
                        by="the director",
                        **options,
                    )
                except Exception as e:  # noqa: BLE001  (the seat is never asked for twice)
                    if not isinstance(e, HarbourError):
                        e = HarbourError(f"The door could not be started ({e}).")
                    self.seat_doors[key] = None, number
                    recovery = (
                        "The seat is still held. " + self._again_words(world, key) + _UNSEAT_WORDS
                        if kind in AGENT_KINDS
                        else "The seat is held as a record; a door started by hand for it is "
                        "admitted under its budget."
                    )
                    self._tell_director(
                        world, f"No door was started for your seat ({where}): {e.words} {recovery}"
                    )
                    continue
                self.seat_doors[key] = started["id"], number
                label = "a command-line agent's session" if kind in AGENT_KINDS else "the API door"
                self._tell_director(
                    world,
                    f"The harbour has started {label} for your seat ({where}); it is admitted "
                    "under the seat's budget when it comes.",
                )
                if kind == "claude":
                    self._seat_phases[key] = "started", where
                    if d.desk is not None:
                        # one line where the game runs: a session on the owner's own account
                        # was started by the director's order and not by the owner's hand
                        d.desk.say(_SEAT_STARTED_WORDS.format(where=where))
        for ident in stale:
            door = self.doors.get(ident or "")
            if door is not None and door.running:
                threading.Thread(target=self._stop_seat_door, args=(door,), daemon=True).start()
            elif door is not None and getattr(door, "harbour_mcp", ""):
                # ended of itself, and its seat gone before a tending saw it end: nobody else
                # gives its launch up, and the station was kept for a session that was gone,
                # from the player's own and from the seat given again, the director told
                # nothing (carried fault 548; the door's reader's VERDICT-49, its branch)
                self._release(door)

    def seat_switches(self) -> dict[str, bool]:
        """Whether a director's seat through each command-line door would be started now."""
        out = {}
        for kind, asked in (
            ("codex", self.codex_seat_refusal),
            ("claude", self.claude_seat_refusal),
        ):
            try:
                out[kind] = asked() is None
            except Exception:  # noqa: BLE001  (settings that cannot be read turn nothing on)
                out[kind] = False
        return out

    def tell_switches(self, before: dict[str, bool]) -> None:
        """The director told when the owner turns its seats through a command-line door on or
        off while it is seated (`before`: how the doors stood before the settings were kept):
        its brief speaks of such a door only from the brief's next saying, so a director seated
        before the switch was turned did not know that it might now ask (the owner's wish of 31
        December 2026). Told where the settings are kept from the page, which is where the
        owner turns it; nothing is told of how a door stood when the game began."""
        if not self.started:
            return
        # (whose door, said: the harbour's. And "on now, by the owner's settings", since the
        # tick is one way of it and the program's path newly set is another: player B's edges)
        words = {
            "codex": "the harbour's first command-line agent",
            "claude": "the harbour's second command-line agent",
        }
        for kind, on in self.seat_switches().items():
            if before.get(kind) == on:
                continue
            told = _SWITCHED_ON_WORDS if on else _SWITCHED_OFF_WORDS
            self._tell_director(self.driver.world, told.format(door=words[kind], via=kind))

    def _tell_consent(self, world: Any, key: str, door: Door) -> None:
        """The director told where its seat's session stands, once each: in its consent
        conversation, then admitted, or ended without a yes (the session is then stopped: its
        seat is the director's to unseat). Never a word of the conversation, which is the
        model's and the owner's: a question the model asks waits for the owner in the
        harbour, and the director is not asked."""
        from freesail.agents.remote import CONSENT, STATION, STOPPED

        desk = self.driver.desk
        told = self._seat_phases.get(key)
        seat = desk.harbour_mcp_seat(door.harbour_mcp) if desk is not None else None
        if told is None or seat is None or seat.phase == told[0]:
            return
        where = told[1]
        if seat.phase == CONSENT:
            if seat.conv is None:
                return  # asked for, and its question not yet begun
            words = _CONSENT_BEGUN_WORDS
        elif seat.phase == STATION:
            words = _CONSENT_ADMITTED_WORDS
        elif seat.phase == STOPPED and told[0] in ("started", CONSENT):
            words = _CONSENT_REFUSED_WORDS
            threading.Thread(target=self._stop_seat_door, args=(door,), daemon=True).start()
        else:
            return
        self._seat_phases[key] = seat.phase, where
        self._tell_director(world, words.format(where=where))

    def _ask_agent(self, box: dict[str, Any], model: str, kind: str = "codex") -> None:
        """The agent's readiness for a director's seat, put in `box` (never raised: this
        runs on a thread of its own)."""
        try:
            if kind == "claude":
                # a record that cannot be read is not "none": no session is started for a
                # model that may have answered, and may have said no (asked here too, for a
                # seat held by any road and for a file that went bad after the order)
                from freesail.world import seats as seats_mod

                # and a record that is there and is no yes with its drill passed starts no
                # session either: a no written between the order and the start (the second
                # reader's third must on 51448efb). Read again here, where the session starts
                try:
                    record = seats_mod.record_or_refusal(self.driver.world, model)
                except Exception as e:  # noqa: BLE001  (the order's own refusal, in its words)
                    raise HarbourError(str(e)) from None
                if record is not None and not record.proceeds:
                    raise HarbourError(seats_mod.NO_YES_WORDS.format(model=model))
                box["ready"] = self.claude_ready(model, seat=True)
            else:
                box["ready"] = self.agent_ready(model, seat=True)
        except HarbourError as e:
            box["refused"] = e
        except Exception as e:  # noqa: BLE001  (whatever the asking met, the seat is told)
            box["refused"] = HarbourError(f"The agent could not be asked ({e}).")

    @staticmethod
    def seats_as_saved(world: Any) -> dict[str, int | None]:
        """The seats through a command-line agent held on a World that was read from a save
        (`loaded_from`, the loader's mark), by key and number; {} for a World begun new."""
        from freesail.world.hulls import world_of
        from freesail.world.orders import director_seats

        if not getattr(world_of(world), "loaded_from", None):
            return {}
        return {
            key: seat.get("number")
            for key, seat in director_seats(world).items()
            if seat.get("door") in AGENT_KINDS
        }

    def seats_as_saved_lines(self, world: Any) -> list[str]:
        """The same in words for the one who loaded the save, a line a seat."""
        from freesail.world.orders import director_seats

        seats = director_seats(world)
        out = []
        for key in self.seats_as_saved(world):
            station, ship = self._seat_station(world, key, seats[key])
            where = f"{seats[key].get('model')} at {station}{' of ' + ship if ship else ''}"
            again = self._again_words(world, key)
            out.append(_AS_SAVED_WORDS.format(where=where, again=again))
        return out

    @staticmethod
    def _again_words(world: Any, key: str) -> str:
        """`_AGAIN_WORDS` for a seat held: its own order and what it has used."""
        from freesail.world import seats as seats_mod
        from freesail.world.orders import director_seats

        seat = director_seats(world).get(key)
        if seat is None:
            return ""
        how = seats_mod.left_by_a_word(world, key, seat)
        if how:
            # never offered for a station left by a word: said truly, and nothing to order
            return _LEFT_BY_A_WORD_WORDS.format(how=how)
        return _AGAIN_WORDS.format(
            order=seats_mod.again_order(world, key, seat),
            used=seats_mod.used_words(world, key, seat),
        )

    def seat_session_running(self, key: str) -> bool:
        """Whether a session started for this seat runs now, or is being started (its
        readiness asked): `seat again:` starts no second beside it (`director.
        uncallable_seat`)."""
        ident, _number = self.seat_doors.get(key, (None, None))
        door = self.doors.get(ident or "")
        return bool(door is not None and door.running) or key in self._seat_checks

    def _stop_seat_door(self, door: Door) -> None:
        """A seat's door whose seat is gone: one whose station the game has released ends
        of itself (the door says its station was released) and is given the time to; one
        still waiting (no admission yet, a consent conversation) is stopped."""
        desk = self.driver.desk
        with self.driver.lock:
            seat = desk.seat_at(door.station, door.ship) if desk is not None else None
            released = bool(seat is not None and seat.released)
        # (asked of whatever stands for the harbour and the door: other packages' tests call
        # this with stand-ins that know nothing of a seat waiting)
        hurried = getattr(self, "_no_grace", None)
        ident = getattr(door, "id", None)
        if released and not (hurried and ident in hurried):
            with contextlib.suppress(subprocess.TimeoutExpired):
                door.proc.wait(timeout=SEAT_DOOR_GRACE_S)
        if hurried:
            hurried.discard(ident)
        door.stop()
        if getattr(door, "harbour_mcp", ""):
            # its launch given up at the desk, or the station is kept for a session that is
            # gone, from every door and from the player, for the rest of the game (the
            # door's reader's first must on 51448efb)
            self._release(door)

    @staticmethod
    def _seat_station(world: Any, key: str, seat: dict[str, Any]) -> tuple[str, str]:
        """The station and the ship (her name; "" for the player's own) a seat's door asks
        for."""
        from freesail.agents.agent import CAPTAIN

        ship_id = str(seat.get("ship") or "") if "station" in seat else key
        station = str(seat.get("station") or CAPTAIN)
        if not ship_id:
            return station, ""
        vessel = world.vessels.find(ship_id)
        return station, (vessel.name if vessel is not None else ship_id)

    @staticmethod
    def _tell_director(world: Any, text: str) -> bool:
        """A notice for the director's next sample (never a line of any log); whether a
        director was there to be told."""
        from freesail.agents import director as director_mod

        held = director_mod.seated(world)
        notices = getattr(getattr(held, "agent", None), "notices", None)
        if isinstance(notices, list):
            notices.append(text)
            return True
        return False

    def door(self, ident: str) -> Door:
        door = self.doors.get(ident)
        if door is None:
            raise HarbourError(f"There is no door {ident} started from the harbour.", 404)
        return door

    def _keeps_for(self, door: Door) -> bool:
        """Whether the desk keeps the station of this door's session, which has ended."""
        desk, launch = self.driver.desk, getattr(door, "harbour_mcp", "")
        seat = desk.harbour_mcp_seat(launch) if desk is not None and launch else None
        return seat is not None and desk._is_kept(seat)

    def _sessions_close(self) -> None:
        """The sessions of the models' stations are about to be stopped with the game, and not by
        the owner's hand on one of them: said to the desk first, which lets each station go in
        those words and keeps what it held (package 152)."""
        desk = self.driver.desk
        for door in list(self.doors.values()):
            if desk is not None and (launch := getattr(door, "harbour_mcp", "")):
                desk.harbour_mcp_stops(launch, closing=True)

    def stop_door(self, ident: str, by_owner: bool = False) -> dict[str, Any]:
        """A door stopped. `by_owner`: from the harbour's page, by the owner's own hand. The
        session of a director's seat stopped so is the owner's word, as a standing down by the
        owner is (the lead's ruling of 1 January 2027 on carried fault 526): its station is
        stood down BY THE OWNER before its session is closed, so that the seat that ends
        with it is not kept for the director to start again, and the director is told."""
        door = self.door(ident)
        if by_owner and door.seat and door.by == "the director":
            self._owner_stops(door)
        if door.watch is not None:
            # a session that reports itself: the game is closed to it first, as at a
            # refusal, and not when its process has gone
            door._stop_asked = True
        if door.harbour_mcp and self.driver.desk is not None:
            self.driver.desk.harbour_mcp_stops(door.harbour_mcp)
        if door.watch is not None:
            self._release(door)
        door.stop()
        self._release(door)
        return self.door_state(door)

    def _owner_stops(self, door: Door) -> None:
        desk = self.driver.desk
        if desk is None:
            return
        with self.driver.lock:
            world = self.driver.world
            seat = (
                desk.harbour_mcp_seat(door.harbour_mcp)
                if door.harbour_mcp
                else desk.seat_of_door(door.station, door.ship, door.seat)
            )
            if seat is not None:
                desk.owner_stops(seat)
            where = f"at {door.station}{' of ' + door.ship if door.ship else ''}"
            self._tell_director(world, _OWNER_STOPPED_WORDS.format(where=where))

    def door_state(self, door: Door) -> dict[str, Any]:
        out = door.state()
        desk = self.driver.desk
        if not door.harbour_mcp or desk is None:
            return out
        from freesail.agents.consent import OWNER_TURN
        from freesail.agents.remote import CONSENT

        with self.driver.lock:
            seat = desk.harbour_mcp_seat(door.harbour_mcp)
            conv = seat.conv if seat is not None and seat.phase == CONSENT else None
            if conv is not None and conv.waiting == OWNER_TURN:
                out["consent_question"] = conv.model_words
            if out["state"] == "running":
                status = (
                    # her process is gone and she is not yet read out: not said to be
                    # released (or anything else of a session) while her state says running
                    "ending"
                    if not door.running
                    else "starting"
                    if seat is None
                    else "released"
                    if seat.released
                    else "consent conversation"
                    if conv is not None
                    else "seated"
                )
                out["words"] = f"The {door.words()}: {status}."
        return out

    def say_to_door(self, ident: str, text: str) -> dict[str, Any]:
        from freesail.agents.remote import DeskError

        door = self.door(ident)
        if door.harbour_mcp:
            desk = self.driver.desk
            with self.driver.lock:
                seat = desk.harbour_mcp_seat(door.harbour_mcp) if desk is not None else None
                if not door.running or seat is None or seat.parent is not self.driver.world:
                    raise HarbourError(f"The {door.words()} is not waiting for a reply.", 409)
                try:
                    desk.owner(seat.station, text, seat.key, seat.ship)
                except DeskError as e:
                    raise HarbourError(e.words, e.status) from None
                door._add(f"owner> {text}")
        else:
            door.say(text)
        return self.door_state(door)

    def _release(self, door: Door) -> None:
        """A station its stopped door held is released at the game, as the door's own
        Ctrl-C releases it (Windows has none to send: the door is ended there)."""
        desk = self.driver.desk
        if desk is None:
            return
        from freesail.agents.remote import DeskError

        with self.driver.lock:
            if door.harbour_mcp:
                self._player_codex.discard(door.id)
                desk.close_harbour_mcp(
                    door.harbour_mcp, by_itself=not (door._stop_asked or door._refused)
                )
                return
            seat = desk.seat_of_door(door.station, door.ship, door.seat)
            if seat is None or seat.released:
                return
            if door.kind == "codex":
                from freesail.world.orders import director_seats

                reservation = director_seats(self.driver.world).get(door.seat, {})
                if (
                    self.seat_doors.get(door.seat) != (door.id, door.seat_number)
                    or seat.parent is not self.driver.world
                    or reservation.get("number") != door.seat_number
                    or seat.director_seat != door.seat
                ):
                    return
            with contextlib.suppress(DeskError):
                desk.release(
                    door.station, "its door was stopped from the harbour", seat.key, door.ship
                )

    def close(self) -> None:
        """Every door stopped, all at once and not one after another, so that the closing
        takes about the longest single stop and not their sum (each stop is bounded, and
        so is the wait for it here); then the stations a player's sessions held released,
        in the doors' order."""
        doors = list(self.doors.values())
        self._sessions_close()

        def stop(door: Door) -> None:
            with contextlib.suppress(Exception):
                door.stop()

        stops = [threading.Thread(target=stop, args=(door,), daemon=True) for door in doors]
        for thread in stops:
            thread.start()
        until = time.monotonic() + CLOSE_WAIT_S
        for thread in stops:
            thread.join(timeout=max(0.0, until - time.monotonic()))
        for door in doors:
            with contextlib.suppress(Exception):
                if door.harbour_mcp:
                    self._release(door)

    # -- the scenario maker ----------------------------------------------------------

    def scenario_path(self, path: str) -> Path:
        """A scenario the harbour may read: the game's or the player's own, by the path the
        lists give."""
        p = Path(path)
        if not p.is_absolute():
            p = ROOT / p
        p = p.resolve()
        allowed = [GAME_SCENARIOS.resolve(), self.scenarios_place().resolve()]
        if not any(p == a or a in p.parents for a in allowed):
            raise HarbourError(
                f"{path} is neither the game's scenario nor one of yours; the harbour reads "
                "those under data/scenarios and your scenarios place.",
                403,
            )
        if p.suffix not in (".yaml", ".yml"):
            raise HarbourError(f"{path} is not a scenario file (.yaml).")
        return p

    def read_scenario(self, path: str) -> dict[str, Any]:
        from freesail.world.scenarios import ScenarioError, read_scenario_text

        p = self.scenario_path(path)
        try:
            text, fields = read_scenario_text(p)
        except (OSError, ScenarioError) as e:
            raise HarbourError(str(e), 404 if isinstance(e, OSError) else 400) from None
        own = self.scenarios_place().resolve() in p.parents
        where = None
        if fields.get("position") is not None:
            from freesail.world.geo import Position

            with contextlib.suppress(TypeError, ValueError):
                pos = Position.from_dict(fields["position"])
                where = [round(pos.lat_deg, 4), round(pos.lon_deg, 4)]
        return {
            "path": _rel(p) if not own else str(p),
            "own": own,
            "name": p.stem,
            "text": text,
            "fields": fields,
            "position_deg": where,  # for the form's latitude and longitude
            **self._said(p, fields),
            "blocks": self.blocks_of(fields),
        }

    # -- what is offered as the file's own words (package 96b, step 8; the design's §2.5) --

    BLOCKS = ("systems", "ports")

    @staticmethod
    def blocks_of(fields: dict[str, Any]) -> dict[str, str]:
        """The two blocks of a scenario the sheet shows as the file's own words and not as
        fields: the weather's systems (`weather: systems`: a low, its fronts and its track
        by the hour) and the ports' state (`ports` as a mapping: a port closed, blockaded,
        its letters and its news). Each as YAML text, "" where the scenario has none."""
        weather = fields.get("weather")
        systems = weather.get("systems") if isinstance(weather, dict) else None
        ports = fields.get("ports")

        def text(value: Any) -> str:
            return yaml.safe_dump(
                value, sort_keys=False, allow_unicode=True, default_flow_style=None, width=92
            )

        if isinstance(ports, list):
            # a list of ports is each of them with nothing said of it: the box comes up
            # holding that, so that a port's state added there keeps the other ports
            ports = {str(p): {} for p in ports}
        return {
            "systems": text(systems) if systems else "",
            "ports": text(ports) if isinstance(ports, dict) and ports else "",
        }

    def with_blocks(self, fields: Any, blocks: Any) -> Any:
        """The fields with the blocks the page sent as words read into them (only the
        blocks it sent: an untouched block is not sent, and the scenario's own is kept).
        The systems' words are a list of systems, laid under `weather: systems` ("" takes
        them out); the ports' words a mapping of each port to its state, which becomes
        `ports` whole ("" leaves `ports` as the fields have it). Refused in words when the
        text is no YAML or not of that shape; what each system and each port's state may
        say is the loader's to refuse, at the proof."""
        if not isinstance(blocks, dict) or not isinstance(fields, dict):
            return fields
        import copy

        out = copy.deepcopy(fields)
        for name, words in blocks.items():
            if name not in self.BLOCKS:
                raise HarbourError(f"There is no block '{name}'; the sheet has systems and ports.")
            text = str(words or "")
            # refused before any load: a box's words longer than a scenario's block ever is,
            # and any anchor or alias (a few hundred bytes of nested aliases load as
            # gigabytes: the tokens are scanned, which builds nothing)
            if len(text) > BLOCK_MAX_CHARS:
                raise HarbourError(
                    f"The {name}' words are {len(text)} characters; the box takes "
                    f"{BLOCK_MAX_CHARS} at most."
                )
            try:
                if _has_anchor_or_alias(text):
                    raise HarbourError(
                        "The box's words use an anchor or an alias (& or *), which the sheet "
                        "does not take: write each thing out where it is said."
                    )
                value = yaml.safe_load(text) if text.strip() else None
            except yaml.YAMLError as e:
                where = getattr(e, "problem_mark", None)
                at = f", line {where.line + 1}" if where is not None else ""
                raise HarbourError(
                    f"The {name}' words could not be read{at}: {getattr(e, 'problem', e)}."
                ) from None
            value = _plain(value)
            if name == "systems":
                weather = out.get("weather")
                if isinstance(weather, list):  # the old form, the pinned wind alone
                    weather = {"wind": weather}
                weather = dict(weather) if isinstance(weather, dict) else {}
                if value is None:
                    weather.pop("systems", None)
                elif isinstance(value, list):
                    weather["systems"] = value
                else:
                    raise HarbourError(
                        "The weather's systems are a list, each beginning '- name:' with its "
                        "kind, radius_km, fronts and track."
                    )
                if weather:
                    out["weather"] = weather
                else:
                    out.pop("weather", None)
            elif value is not None:
                if not isinstance(value, dict):
                    raise HarbourError(
                        "The ports' state is each port's id and under it what is said of it "
                        "(closed_to, state, blockade, letters, news), as 'brest: {closed_to: "
                        "[britain]}'."
                    )
                out["ports"] = value
        return out

    def unread_warnings(self, fields: dict[str, Any]) -> list[str]:
        """What a scenario says that the game reads nowhere, said at the proof (the
        design's traps 1, 2, 3 and 6): a key the loader does not know; the chart's year
        and the almanac; the `nations:` block; a station held by "model" or "rules"; and,
        of a scenario that begins in another year than 1805, that its ports are that day's
        and its wars June 1805's."""
        out: list[str] = []
        for key in fields:
            if str(key) not in LOADER_KEYS:
                out.append(
                    f"  To know: '{key}' is no key the game reads; it is kept in the file and "
                    "does nothing (a key misspelt is passed over in silence)."
                )
        papers = fields.get("papers") if isinstance(fields.get("papers"), dict) else {}
        unread = [
            w for k, w in (("chart", "the chart's year"), ("almanac", "the almanac")) if k in papers
        ]
        if unread:
            out.append(
                f"  To know: {' and '.join(unread)} in her papers "
                f"{'are' if len(unread) > 1 else 'is'} read by nothing in the game."
            )
        if fields.get("nations") is not None:
            out.append(
                "  To know: the nations' block (the wars and the letters of marque of this "
                "scenario's day) is checked and kept, and read by nothing yet: the wars in "
                "play are those of June 1805."
            )
        stations = fields.get("stations") if isinstance(fields.get("stations"), dict) else {}
        idle = [str(k) for k, v in stations.items() if str(v).lower().strip() in ("model", "rules")]
        if idle:
            out.append(
                f"  To know: the game itself reads only the station you hold; 'model' and "
                f"'rules' ({', '.join(idle)}) seat nobody when the game starts. The harbour's "
                "stations tab offers the door of each station given to a model."
            )
        ports = fields.get("ports")
        if isinstance(ports, list | dict):
            # the ports in play named, and a port the scenario leans on left out of them:
            # the port a ship is leaving, and a price list aboard (the two that name a port
            # by its id; the start is a place and a goal is words, neither a plain read)
            play = {str(p) for p in ports}
            ships = fields.get("ships") if isinstance(fields.get("ships"), list) else []
            for s in ships:
                port = str(s.get("departing") or "") if isinstance(s, dict) else ""
                if port and port not in play:
                    out.append(
                        f"  To know: {s.get('name') or s.get('id') or 'a ship'} is leaving "
                        f"{port}, which is not among the ports in play ({', '.join(sorted(play))})."
                    )
            lists = papers.get("price_lists") if isinstance(papers.get("price_lists"), list) else []
            for port in [str(p) for p in lists if str(p) not in play]:
                out.append(
                    f"  To know: the price list of {port} is aboard, and {port} is not among "
                    "the ports in play: a list counts only for a port in play."
                )
        with contextlib.suppress(ValueError, TypeError):
            year = int(str(fields.get("start"))[:4]) if fields.get("start") else 1805
            if year != 1805:
                out.append("  To know: " + year_words(year))
        return out

    @staticmethod
    def _said(p: Path, fields: dict[str, Any]) -> dict[str, Any]:
        """What a scenario is, for the page to say before it is started (package 96b, step
        3): the scenario's own lines as a driver prints them at the load (`lines`: the
        author's view, the file's path left out), or the loader's refusal in words
        (`refusal`); and the other ships the player may be aboard at the start (`aboard`:
        those with a captain of their own, an intent or a free intent, by name), which is
        what the server's `--ship` takes."""
        from freesail.world.scenarios import ScenarioError, load_scenario

        lines: list[str] = []
        refusal = ""
        try:
            lines = [ln.replace(f" ({p})", "") for ln in load_scenario(p).lines()]
        except (ScenarioError, OSError, ValueError, KeyError, yaml.YAMLError) as e:
            refusal = _scenario_words(str(e), p)
        ships = fields.get("ships") if isinstance(fields.get("ships"), list) else []
        aboard = [
            str(s.get("name") or s.get("id"))
            for s in ships
            if isinstance(s, dict)
            and (s.get("intent") or s.get("free_intent"))
            and (s.get("name") or s.get("id"))
        ]
        return {"lines": lines, "refusal": refusal, "aboard": aboard}

    def _original(self, source: str) -> tuple[str | None, str]:
        if not source:
            return None, "\n"
        from freesail.world.scenarios import newline_of

        p = self.scenario_path(source)
        try:
            return p.read_text(encoding="utf-8"), newline_of(p)
        except OSError as e:
            raise HarbourError(f"{source} could not be read ({e.strerror}).") from None

    def prove(self, fields: dict[str, Any], source: str = "") -> dict[str, Any]:
        """The scenario's text, proved by loading it as the console would: read by the
        loader, its World made, its standing orders and first orders given (an order refused
        is a refusal), the player's seat taken. The scenario's lines, or `HarbourError` in
        the loader's words."""
        from freesail.world.scenarios import (
            ScenarioError,
            begin,
            guard_lines,
            load_scenario,
            make_scenario_world,
            scenario_text,
        )

        if not isinstance(fields, dict):
            raise HarbourError("A scenario is a mapping of fields.")
        found, said = self._fields_in_places(fields)
        original, _ = self._original(source)
        try:
            text = scenario_text(fields, original)  # the player's own words, as written
            proved_text = scenario_text(found, original)  # each file as it was found
        except ScenarioError as e:
            raise HarbourError(f"The scenario was not written: {e}") from None
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "scenario.yaml"
            p.write_text(proved_text, encoding="utf-8")
            try:
                sf = load_scenario(p)
                world = make_scenario_world(sf)
                begin(world, sf)
            except (ScenarioError, OSError, ValueError, KeyError) as e:
                raise HarbourError(self._in_their_words(_scenario_words(str(e), p), said)) from None
            refused = [e for e in world.log if e.kind == "order.rejected"]
            if refused:
                raise HarbourError(
                    self._in_their_words(
                        "A first order or standing order was refused: "
                        + "; ".join(e.text for e in refused[:3]),
                        said,
                    )
                )
            seat = sf.player_seat
            if seat:
                from freesail.agents.seat import seat_station

                try:
                    seat_station(world, seat)
                except Exception as e:  # noqa: BLE001  (OrderError, in words)
                    raise HarbourError(f"stations: {e}") from None
            lines = [
                self._in_their_words(ln.replace(str(p), "this scenario"), said)
                for ln in sf.lines() + guard_lines(world)
            ]
            lines += self.ship_warnings(fields) + self.unread_warnings(fields)
        return {"text": text, "lines": lines}

    def _fields_in_places(self, fields: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
        """The files a scenario's fields name (her ship's file, the books, a director's
        brief) lie in the server's folders (package 115, part A), or the maker refuses them
        in words before the scenario is loaded and any of them opened. The fields to prove,
        each such file given by the path it was found at (the path checked is the path
        opened, whatever folder the server was started from); the fields written are the
        player's own words, unchanged."""
        import copy

        out = copy.deepcopy(fields)
        said: dict[str, str] = {}  # each path as found -> the player's own words for it

        def found(given: str, path: Any) -> str:
            said[str(path)] = given
            return str(path)

        try:
            ship = out.get("ship")
            if isinstance(ship, dict) and ship.get("file"):
                given = str(ship["file"])
                ship["file"] = found(given, self.places.readable(given, "ship's file"))
            if out.get("standing_orders"):
                out["standing_orders"] = [
                    found(str(b), self.places.book(str(b)))
                    for b in out.get("standing_orders") or []
                ]
            director = out.get("director")
            if isinstance(director, dict) and isinstance(director.get("brief"), str):
                given = director["brief"]
                director["brief"] = found(given, self.places.brief(given))
        except PlaceRefused as e:
            raise HarbourError(str(e), 403) from None
        return out, said

    @staticmethod
    def _in_their_words(text: str, said: dict[str, str]) -> str:
        """The proof's words with each file named as the player named it, not as it was
        found (its whole path), however the words spell that path: the ship loader says a
        path with forward slashes on every platform, where Windows finds it with backward
        ones (package 128, step 3: "D:/a/.../data/ships/nope.yaml: no such ship file." was
        said there, the whole path, for "data/ships/nope.yaml: ...")."""
        for path, given in sorted(said.items(), key=lambda kv: -len(kv[0])):
            if path != given:
                text = text.replace(path, given).replace(path.replace("\\", "/"), given)
        return text

    def save_scenario(
        self,
        fields: dict[str, Any],
        name: str,
        source: str = "",
        book: str = "",
        overwrite: bool = False,
    ) -> dict[str, Any]:
        """Proved, then written under the player's scenarios place as `<name>.yaml` (with a
        drafted book beside it as `<name>.orders`, named in its standing orders), in the
        file's own form; the text it was read from kept where nothing changed."""
        from freesail.world.scenarios import write_scenario

        stem = "".join(c if c.isalnum() or c in "-_" else "-" for c in str(name).strip()).strip("-")
        if not stem:
            raise HarbourError("Name the scenario's file (letters, figures and dashes).")
        place = self.scenarios_place()
        if settings_mod.inside_repository(place):
            raise HarbourError(
                f"The scenarios place {place} is inside the game's folder; the maker writes "
                "your scenarios in your own place (the settings name it)."
            )
        target = place / f"{stem}.yaml"
        src = self.scenario_path(source) if source else None
        if target.exists() and not overwrite and (src is None or src != target.resolve()):
            raise HarbourError(
                f"{target} is there already; say to write over it, or give another name.", 409
            )
        fields = dict(fields)
        made_book = None
        if book.strip():
            made_book = place / f"{stem}.orders"
            place.mkdir(parents=True, exist_ok=True)
            made_book.write_text(book.strip() + "\n", encoding="utf-8")
            books = [str(x) for x in fields.get("standing_orders") or []]
            if str(made_book) not in books:
                fields["standing_orders"] = books + [str(made_book)]
        proved = self.prove(fields, source)
        original, newline = self._original(source)
        try:
            write_scenario(fields, target, original, newline=newline)
        except OSError as e:
            raise HarbourError(f"{target} was not written ({e.strerror}).") from None
        Harbour._names.pop(str(target), None)
        return {
            "path": str(target),
            "text": target.read_text(encoding="utf-8"),
            "lines": proved["lines"],
            "book": str(made_book) if made_book else "",
        }


def _scenario_words(words: str, tmp: Path) -> str:
    """The loader's refusal in the form's words: the temporary file's name left out."""
    return words.replace(f"{tmp}, ", "").replace(f"{tmp}: ", "").replace(str(tmp), "the scenario")


# ---------------------------------------------------------------------------
# The routes
# ---------------------------------------------------------------------------


def harbour_routes(h: Harbour) -> APIRouter:
    router = APIRouter()

    def call(fn: Any, *args: Any, **kw: Any) -> JSONResponse:
        try:
            return JSONResponse(fn(*args, **kw))
        except HarbourError as e:
            raise HTTPException(status_code=e.status, detail=e.words) from None
        except SettingsError as e:
            raise HTTPException(status_code=400, detail=str(e)) from None

    @router.get("/harbour", response_model=None)
    def harbour_page(request: Request) -> Response:
        return h.page(h.client_dir / "harbour.html", request.headers.get("host", ""))

    @router.get("/api/harbour/state")
    def api_state() -> JSONResponse:
        return call(h.state)

    @router.get("/api/harbour/catalogue")
    def api_catalogue() -> JSONResponse:
        return call(h.catalogue)

    @router.post("/api/harbour/start")
    def api_start(body: dict[str, Any]) -> JSONResponse:
        return call(h.start, body)

    @router.post("/api/harbour/end")
    def api_end(body: dict[str, Any]) -> JSONResponse:
        return call(h.end, bool(body.get("lose_unsaved")))

    @router.get("/api/harbour/settings")
    def api_settings() -> JSONResponse:
        s, error = h.settings_or_defaults()
        return JSONResponse(
            {
                "path": str(h.path),
                "settings": s,
                "error": error,
                "passed_over": h.settings_passed_over(),
                "credential": settings_mod.credential_words(),
                "defaults": {
                    "scenarios": str(settings_mod.place(s, "scenarios", h.path)),
                    "saves": str(settings_mod.place(s, "saves", h.path)),
                    "desktop_config": str(settings_mod.desktop_config_path()),
                },
            }
        )

    @router.get("/api/harbour/view")
    def api_view() -> JSONResponse:
        """The view's table alone, for the game's page (package 135, step 3b): each part on or
        off, and the hull's light. It names no place and no other setting."""
        s, _error = h.settings_or_defaults()
        return JSONResponse(settings_mod.view_table(s))

    @router.post("/api/harbour/settings")
    def api_settings_save(body: dict[str, Any]) -> JSONResponse:
        """The page's settings kept. Over a file that was refused they are kept only on the
        player's word (`replace`): 409 before it, with what would be lost, in words."""

        def save() -> dict[str, Any]:
            said: list[str] = []
            switches = h.seat_switches()
            try:
                path = settings_mod.save_settings(
                    body.get("settings") or {}, h.path, bool(body.get("replace")), said
                )
            except settings_mod.SettingsNotRead as e:
                raise HarbourError(str(e), 409) from None
            h.tell_switches(switches)  # a seated director told of a door turned on or off
            if h.view_to_driver() and h.started:
                h.driver.emit_snapshot()  # the open pages drawn anew, the clock held or not
            kept = h.settings()
            long_wait = settings_mod.long_wait_words(kept)
            said += [long_wait] if long_wait else []
            return {"path": str(path), "settings": kept, "said": said}

        return call(save)

    @router.post("/api/harbour/desktop")
    def api_desktop(body: dict[str, Any]) -> JSONResponse:
        return call(
            h.desktop,
            list(body.get("stations") or []),
            str(body.get("ship") or ""),
            bool(body.get("write")),
        )

    @router.post("/api/harbour/shortcut")
    def api_shortcut(body: dict[str, Any]) -> JSONResponse:
        return call(h.shortcut, bool(body.get("write")))

    @router.post("/api/harbour/doors")
    def api_door_start(body: dict[str, Any]) -> JSONResponse:
        return call(
            h.start_door,
            str(body.get("door") or ""),
            str(body.get("station") or ""),
            str(body.get("ship") or ""),
            # a model's name as the settings have it: its ends stripped, nothing within
            model=str(body.get("model") or "").strip(),
            # a command-line agent's session: its own reasoning effort, where one is chosen
            effort=str(body.get("effort") or ""),
        )

    @router.get("/api/harbour/doors/{ident}")
    def api_door(ident: str, since: int = 0) -> JSONResponse:
        def read() -> dict[str, Any]:
            door = h.door(ident)
            lines, count = door.output(since)
            return {**h.door_state(door), "output": lines, "count": count}

        return call(read)

    @router.post("/api/harbour/doors/{ident}/say")
    def api_door_say(ident: str, body: dict[str, Any]) -> JSONResponse:
        return call(h.say_to_door, ident, str(body.get("text") or ""))

    @router.post("/api/harbour/doors/{ident}/stop")
    def api_door_stop(ident: str) -> JSONResponse:
        return call(h.stop_door, ident, True)

    @router.get("/api/harbour/scenario")
    def api_scenario(path: str) -> JSONResponse:
        return call(h.read_scenario, path)

    @router.post("/api/harbour/scenario/prove")
    def api_scenario_prove(body: dict[str, Any]) -> JSONResponse:
        def prove() -> dict[str, Any]:
            fields = h.with_blocks(body.get("fields") or {}, body.get("blocks"))
            return h.prove(fields, str(body.get("source") or ""))

        return call(prove)

    @router.post("/api/harbour/scenario")
    def api_scenario_save(body: dict[str, Any]) -> JSONResponse:
        def save() -> dict[str, Any]:
            return h.save_scenario(
                h.with_blocks(body.get("fields") or {}, body.get("blocks")),
                str(body.get("name") or ""),
                str(body.get("source") or ""),
                str(body.get("book") or ""),
                bool(body.get("overwrite")),
            )

        return call(save)

    @router.get("/api/harbour/chart")
    def api_chart(region: str = "channel-west") -> JSONResponse:
        return call(h.chart, region)

    return router
