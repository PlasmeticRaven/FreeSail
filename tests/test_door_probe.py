"""The door probe (package 152, step 1; `tools/door_probe.py`), driven as a child process
over stdio by stand-in clients: one written here, message by message, which declares tasks
or does not, cuts a call, goes away or kills the program; and the MCP library's own client,
so that the probe is not judged only by this file's reading of the protocol. No real client,
no model, no game. The waits are a second or less, and what is asserted of a time is a bound
that a loaded machine cannot break."""

from __future__ import annotations

import importlib.util
import json
import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "tools" / "door_probe.py"
spec = importlib.util.spec_from_file_location("door_probe", PROBE)
D = importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)

META = "io.modelcontextprotocol/"
SECRET = "words-nobody-should-find-in-the-log"
PATIENCE_S = 60  # how long a test waits for what must come, on however slow a machine


class StandIn:
    """A client that speaks the protocol a line at a time. `modern`: revision 2026-07-28,
    each request with what it declares; else the handshake."""

    def __init__(
        self,
        log: Path,
        *,
        modern: bool = False,
        tasks: bool = False,
        beat: float = 0.2,
        silent: float = 60.0,
        entry: str = "",
        older: bool = False,
        **popen: Any,
    ):
        argv = [sys.executable, str(PROBE), "--log", str(log), "--beat", str(beat)]
        argv += ["--silent-after", str(silent)] + (["--as", entry] if entry else [])
        argv += ["--only-older"] if older else []
        self.p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, **popen)
        self.log, self.modern, self.tasks, self.n = log, modern, tasks, 0
        self.answers: dict[int, dict[str, Any]] = {}
        self.notes: list[dict[str, Any]] = []
        self.came: queue.Queue[None] = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()
        if modern:
            self.hello = self.ask("server/discover")
        else:
            info = {"name": "stand-in", "version": "1"}
            caps = {"roots": {"listChanged": True}, "experimental": {"x": {"y": SECRET}}}
            hello = {"protocolVersion": "2025-11-25", "capabilities": caps, "clientInfo": info}
            self.hello = self.ask("initialize", hello)
            self.send({"method": "notifications/initialized"})

    def _read(self) -> None:
        for line in self.p.stdout:
            m = json.loads(line)
            if "id" in m:
                self.answers[m["id"]] = m
            else:
                self.notes.append(m)
            self.came.put(None)

    def send(self, m: dict[str, Any]) -> None:
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", **m}).encode() + b"\n")
        self.p.stdin.flush()

    def begin(self, method: str, params: dict[str, Any] | None = None, **meta: Any) -> int:
        self.n += 1
        params = dict(params or {})
        if self.modern:
            extensions = {"extensions": {META + "tasks": {}}} if self.tasks else {}
            meta |= {
                META + "protocolVersion": "2026-07-28",
                META + "clientInfo": {"name": "stand-in", "version": "2"},
                META + "clientCapabilities": extensions,
            }
        if meta:
            params["_meta"] = meta
        self.send({"id": self.n, "method": method, "params": params})
        return self.n

    def wait(self, rid: int) -> dict[str, Any]:
        until(lambda: rid in self.answers)
        return self.answers[rid]

    def ask(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        return self.wait(self.begin(method, params))

    def call(self, tool: str, /, **args: Any) -> dict[str, Any]:
        return self.ask("tools/call", {"name": tool, "arguments": args})["result"]

    def hold(self, minutes: float) -> int:
        call = {"name": "hold", "arguments": {"minutes": minutes}}
        return self.begin("tools/call", call, progressToken="p")

    def cancel(self, rid: int) -> None:
        self.send(
            {"method": "notifications/cancelled", "params": {"requestId": rid, "reason": SECRET}}
        )

    def leave(self) -> None:
        self.p.stdin.close()
        assert self.p.wait(PATIENCE_S) == 0


def until(true: Any) -> None:
    end = time.monotonic() + PATIENCE_S
    while not true():
        assert time.monotonic() < end, "what was waited for never came"
        time.sleep(0.02)


def text(result: dict[str, Any]) -> str:
    return result["content"][0]["text"]


def code_in(words: str) -> str:
    return words.split("with the code ")[1][:6]


def events(log: Path, kind: str) -> list[dict[str, Any]]:
    return [e for e in D.events_of(log.read_text().splitlines()) if e["event"] == kind]


def last_line(log: Path) -> str:
    """The line the owner reads: the log's last, but for the beats of a held call. The probe
    writes an event, and the owner's line a moment after it: read between the two, or in the
    middle of a line, the log is read again."""
    last = ""

    def written() -> bool:
        nonlocal last
        whole = log.read_text(encoding="utf-8")
        lines = [ln for ln in whole.splitlines() if '"event": "beat"' not in ln]
        last = lines[-1] if lines else ""
        return whole.endswith("\n") and last.startswith(D.LAST)

    until(written)
    return last


@pytest.fixture
def log(tmp_path):
    return tmp_path / "log.txt"


@pytest.fixture
def client(log):
    begun = []

    def begin(**kw: Any) -> StandIn:
        begun.append(StandIn(log, **kw))
        return begun[-1]

    yield begin
    for c in begun:
        c.p.kill()
        c.p.wait()


def test_a_call_the_client_cuts_is_measured_and_answered_no_more(log, client):
    c = client(entry="app")
    rid = c.hold(1)
    until(lambda: any(n["method"] == "notifications/progress" for n in c.notes))
    time.sleep(0.5)
    c.cancel(rid)
    until(lambda: events(log, "end"))
    (end,) = events(log, "end")
    assert end["how"] == "cut" and end["after"] >= 0.5
    assert "a call held for 60 seconds was CUT by the client after" in last_line(log)
    assert "[stand-in 1, revision 2025-11-25, entry 'app']" in last_line(log)
    said, beats = len(c.notes), len(events(log, "beat"))
    assert c.call("report")["content"]  # the program is up and answers
    time.sleep(0.7)  # three beats and more
    assert rid not in c.answers and len(c.notes) == said
    assert len(events(log, "beat")) <= beats + 1  # (one may have been on its way)
    c.leave()
    assert len(events(log, "end")) == 1  # cut, and not then closed as well


def test_a_held_call_that_runs_to_its_end_and_the_model_that_comes_back(log, client):
    c = client()
    rid = c.hold(0.015)
    words = text(c.wait(rid)["result"])
    assert events(log, "end")[0]["after"] >= 0.9
    assert "the model has not come back yet" in last_line(log)
    assert text(c.call("woken", code=code_in(words))).startswith("Noted")
    assert "ran to its end, and the model CAME BACK" in last_line(log)
    assert c.call("report")["content"][0]["text"] == last_line(log).removeprefix(D.LAST)


def test_a_model_that_never_comes_back_is_said_and_a_made_up_code_is_not_believed(log, client):
    c = client(silent=0.3)
    c.wait(c.hold(0.002))
    assert c.call("woken", code="abc123")["isError"]
    until(lambda: events(log, "silent"))
    assert "ran to its end, but no model has come back with its code" in last_line(log)


def test_a_code_given_before_its_wait_is_over_is_not_believed(log, client):
    c = client()
    c.hold(1)
    until(lambda: events(log, "call"))
    assert c.call("woken", code=events(log, "call")[0]["call"])["isError"]
    assert not events(log, "woken")


def test_a_client_that_goes_away_and_a_program_that_is_killed_are_told_apart(log, client):
    c = client()
    c.hold(1)
    until(lambda: events(log, "beat"))
    c.leave()
    assert events(log, "end")[0]["how"] == "closed"
    assert "when the client closed the program" in last_line(log)
    killed = client(beat=0.1)
    killed.hold(1)
    until(lambda: len(events(log, "beat")) > 3)
    killed.p.kill()
    client(beat=0.1)  # started at once, and asked nothing: the last line comes right of itself
    until(lambda: "was STOPPED with its program, between" in last_line(log))


@pytest.mark.parametrize("modern", [False, True])
def test_no_task_is_given_to_a_client_that_did_not_declare_tasks(log, client, modern):
    c = client(modern=modern)
    got = c.call("wait_as_task", minutes=1)
    assert "taskId" not in got and "did not declare MCP tasks" in text(got)
    assert "no task could be given" in last_line(log)
    refused = c.ask("tasks/get", {"taskId": "x"})["error"]
    assert refused["code"] == (-32021 if modern else -32601)


def test_what_is_declared_on_one_call_is_not_remembered_for_the_next(log, client):
    c = client(modern=True, tasks=True)
    assert c.call("wait_as_task", minutes=1)["resultType"] == "task"
    c.tasks = False
    assert c.call("wait_as_task", minutes=1)["resultType"] == "complete"


def test_a_task_is_given_asked_after_and_its_result_taken(log, client):
    c = client(modern=True, tasks=True)
    assert META + "tasks" in c.hello["result"]["capabilities"]["extensions"]
    task = c.call("wait_as_task", minutes=0.01)
    assert (task["resultType"], task["status"]) == ("task", "working")
    assert {"createdAt", "lastUpdatedAt", "ttlMs", "pollIntervalMs"} <= set(task)
    got: dict[str, Any] = {}

    def over() -> bool:
        got.update(c.ask("tasks/get", {"taskId": task["taskId"]})["result"])
        assert got["resultType"] == "complete"
        return got["status"] == "completed"

    until(over)
    c.call("woken", code=code_in(text(got["result"])))
    assert "a task of 1 seconds ran to its end, and the model CAME BACK" in last_line(log)
    over()  # asked again, it is still known, and nothing is counted twice
    assert len(events(log, "end")) == 1
    assert c.ask("tasks/get", {"taskId": "another"})["error"]["code"] == -32602


def test_a_task_the_client_cancels_is_a_cut(log, client):
    c = client(modern=True, tasks=True)
    task = c.call("wait_as_task", minutes=1)["taskId"]
    assert c.ask("tasks/cancel", {"taskId": task})["result"] == {"resultType": "complete"}
    assert c.ask("tasks/get", {"taskId": task})["result"]["status"] == "cancelled"
    assert "a task of 60 seconds was CUT by the client" in last_line(log)


def test_the_log_keeps_what_is_declared_by_name_and_no_words_of_anyones(log, client):
    c = client()
    c.call("woken", code=SECRET)
    c.ask("tools/call", {"name": SECRET, "arguments": {"minutes": SECRET}})
    assert c.call("hold", minutes=SECRET)["isError"]
    c.cancel(c.hold(1))
    until(lambda: events(log, "end"))
    c.p.stdin.write(SECRET.encode() + b"\n")  # not a message: passed over
    c.leave()
    whole = log.read_text()
    assert SECRET not in whole and str(ROOT) not in whole and str(log.parent) not in whole
    (declared,) = events(log, "client")
    assert declared["declares"] == {
        "roots": {"listChanged": True},
        "experimental": {"x": {"y": "..."}},
    }


@pytest.mark.parametrize("minutes", [0, -1, 601, True, None, "ten"])
def test_a_wait_that_is_no_length_of_time_is_refused(log, client, minutes):
    assert client().call("hold", minutes=minutes)["isError"]
    assert not events(log, "call")


def test_each_start_says_by_what_road_and_no_value_of_the_environment(log, client, tmp_path):
    """The names of the programs above it and of the variables a client sets, and the last
    part of the working folder's name; the home folder's, which is a person's, never."""
    env = {**os.environ, "MCP_A_NAME": SECRET, "UNRELATED_NAME": SECRET}
    folder = tmp_path / "a-folder"
    folder.mkdir()
    client(env=env, cwd=folder)
    home = {**env, "HOME": str(folder), "USERPROFILE": str(folder)}
    client(env=home, cwd=folder, older=True)
    first, second = events(log, "started")
    assert "MCP_A_NAME" in first["variables"] and "UNRELATED_NAME" not in first["variables"]
    assert (first["folder"], second["folder"]) == ("a-folder", "(home)")
    assert (first["guise"], second["guise"]) == ("both eras", "only older")
    assert first["started_by"] and "python" in first["started_by"][0].lower()
    assert SECRET not in log.read_text() and str(tmp_path) not in log.read_text()


def test_the_older_guise_answers_the_later_revision_as_an_old_server_would(log, client):
    c = client(older=True)
    c.modern = c.tasks = True
    assert c.ask("server/discover")["error"]["code"] == -32601
    assert "taskId" not in c.call("wait_as_task", minutes=1)
    openings = [(e["method"], e["asked"], e["answered"]) for e in events(log, "opening")]
    assert openings == [
        ("initialize", "2025-11-25", "2025-11-25"),
        ("server/discover", "2026-07-28", "refused, -32601"),
    ]


def test_the_first_messages_and_the_revision_asked_for_are_in_the_log(log, client):
    client(modern=True, tasks=True).call("report")
    assert [e["method"] for e in events(log, "message")] == ["server/discover", "tools/call"]
    (opening,) = events(log, "opening")
    assert (opening["asked"], opening["answered"]) == ("2026-07-28", "2026-07-28")


def test_the_places_of_one_app_are_told_apart_and_only_known_ones_are_kept(log, client):
    c = client()
    for place in ("chat", "cowork", SECRET):
        c.call("wait_as_task", minutes=1, place=place)
    c.call("hold", minutes=0.001, place="chat")
    line = last_line(log)
    assert line.count("[chat: stand-in 1") == line.count("[cowork: stand-in 1") == 1
    assert "[stand-in 1, " in line and SECRET not in log.read_text()
    chat = line.split("[chat: ")[1].split("[")[0]
    assert "ran to its end" in chat and "no task could be given" in chat


def test_a_revision_nobody_knows_is_refused_with_the_one_served(log):
    sent: list[dict[str, Any]] = []
    meta = {META + "protocolVersion": "2099-01-01"}
    probe = D.Probe(sent.append, log)
    probe.receive({"id": 1, "method": "server/discover", "params": {"_meta": meta}})
    assert sent[0]["error"]["code"] == -32022
    assert sent[0]["error"]["data"]["supported"] == ["2026-07-28"]


@pytest.mark.parametrize("mode, older", [("legacy", False), ("auto", False), ("auto", True)])
def test_the_librarys_own_client_speaks_to_it_in_both_eras(log, mode, older):
    """The handshake (`legacy`), and the later revision found by asking (`auto`; an old
    server's answer sends the client back to the handshake), with the
    library's own reading of every answer: a plain result, a task, and `tasks/get`."""
    anyio = pytest.importorskip("anyio")
    pytest.importorskip("mcp")
    from typing import Literal

    from mcp import Client, StdioServerParameters
    from mcp.client.extension import ClientExtension, ResultClaim
    from mcp_types import CallToolResult, Result

    class Task(Result):
        result_type: Literal["task"] = "task"
        model_config = {"extra": "allow"}

    given: list[Any] = []

    async def resolve(task: Task, ctx: Any) -> CallToolResult:
        given.append(task)
        return CallToolResult(content=[])

    class Tasks(ClientExtension):
        identifier = META + "tasks"

        def claims(self) -> Any:
            return [ResultClaim(result_type="task", model=Task, resolve=resolve)]

    argv = [str(PROBE), "--log", str(log)] + (["--only-older"] if older else [])
    server = StdioServerParameters(command=sys.executable, args=argv)

    async def main() -> None:
        async with Client(server, mode=mode, extensions=[Tasks()]) as c:
            names = [t.name for t in (await c.list_tools()).tools]
            assert names == ["hold", "wait_as_task", "woken", "report"]
            held = await c.call_tool("hold", {"minutes": 0.002})
            assert held.content[0].text.startswith("The wait is over")
            await c.call_tool("wait_as_task", {"minutes": 1})

    anyio.run(main)
    assert bool(given) == (mode == "auto" and not older)
    assert events(log, "client")[0]["revision"] == ("2026-07-28" if given else "2025-11-25")
