"""The tests' own read of a page's socket (`tests/own_page.py`, `receive_json`; package 128,
step 3, line 6): its deadline held by a test of its own. The lead's reader took the
deadline out and every test that reads a socket through it still passed, as they must
where the game sends what is awaited; what the deadline is for is the game that does not."""

from __future__ import annotations

import sys
import threading
import time
from pathlib import Path

from fastapi import FastAPI, WebSocket
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent))
import own_page  # noqa: E402


def _a_page_that_says_one_thing_and_no_more() -> FastAPI:
    app = FastAPI()

    @app.websocket("/ws")
    async def ws(socket: WebSocket) -> None:
        await socket.accept()
        await socket.send_json({"said": 1})
        await socket.receive_text()  # and then waits on the page, for ever
        await socket.send_json({"said": 2})
        await socket.receive_text()

    return app


def test_a_socket_that_sends_nothing_fails_the_read_at_its_deadline_and_loses_no_message():
    assert own_page.SOCKET_READ_S == 60.0  # a minute, the report's figure
    assert own_page.receive_json.__defaults__ == (own_page.SOCKET_READ_S,)
    with TestClient(_a_page_that_says_one_thing_and_no_more()).websocket_connect("/ws") as ws:
        # this version of the test client is one the deadline is kept on: were its queue
        # named otherwise the read would be the client's own, with no deadline, unseen
        assert all(hasattr(ws, name) for name in ("_send_rx", "portal", "_raise_on_close"))
        assert own_page.receive_json(ws, timeout_s=5.0) == {"said": 1}
        # the read is made on a thread and given ten seconds by this test, so that a read
        # with no deadline (the fault held here) fails the test now and not at the run's hour
        failed: list[BaseException] = []
        waited: list[float] = []

        def read() -> None:
            began = time.monotonic()
            try:
                own_page.receive_json(ws, timeout_s=1.0)
            except BaseException as e:  # noqa: BLE001
                failed.append(e)
            waited.append(time.monotonic() - began)

        reader = threading.Thread(target=read, daemon=True)
        reader.start()
        reader.join(10.0)
        assert not reader.is_alive(), "the read of a silent socket did not come back"
        assert len(failed) == 1 and isinstance(failed[0], AssertionError), failed
        assert str(failed[0]) == (
            "the socket sent nothing in 1 seconds: the awaited message never came"
        )
        # not before its time, and not long after it: a deadline five times late is a
        # failure (the lead's reader, 2026-12-18: with a quarter of a second asked, a
        # deadline twenty times late passed, the ten-second join being the only bound).
        # Four seconds over one is room for a loaded machine and none for a late deadline.
        assert 1.0 <= waited[0] < 5.0, waited
        # the read that failed took nothing from the socket: the next message is the next
        ws.send_text("go on")
        assert own_page.receive_json(ws, timeout_s=5.0) == {"said": 2}
        ws.send_text("done")
