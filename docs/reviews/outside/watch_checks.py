"""Observe the MCP bridge with the game clock stopped. Run from the repository root.

Use the project's test environment. Every case builds a fresh in-process game
and a fictional watcher. All records are temporary. No live service or save is used.
"""

import argparse
import logging
import sys
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory


def run_case(case):
    from tests.test_mcp_server import (
        A_GLASS_S,
        OPT_OUT_TOKEN,
        WEIGHTS,
        Game,
        M,
        anyio,
        session,
        text,
        yes_on_record,
    )

    requests = {
        "release": ("stand_down", {"note": "Synthetic relief."}),
        "withdraw": ("opt_out", {}),
        "token": ("journal", {"note": OPT_OUT_TOKEN}),
    }

    with TemporaryDirectory() as td:
        folder = Path(td)
        game = Game(folder)
        yes_on_record(folder / "consent")
        seat = game.driver.desk.reserve_harbour_mcp("watcher", "", WEIGHTS)
        watch = case == "pause"
        bridge = game.bridge(
            wait=M.WAIT_CEILING_MAX_S if watch else 2.5,
            slice_s=2.0 if watch else 0.1,
            harbour_mcp=seat,
        )
        polls = []
        reports = []
        original = bridge.game.turns

        def observe(wait=0):
            polls.append(wait)
            return original(wait=wait)

        bridge.game.turns = observe

        async def progress(seconds, total, message):
            reports.append(round(seconds, 1))

        async def script(client):
            await client.call_tool("get_brief", {})
            polls.clear()
            start = time.monotonic()

            def log(*words):
                print(case, round(time.monotonic() - start, 2), *words, flush=True)

            async def call(name, args):
                log("request", name)
                result = text(
                    await client.call_tool(
                        name, args, read_timeout_seconds=120, progress_callback=progress
                    )
                )
                log(
                    "return",
                    name,
                    "released",
                    game.harness.agent.released,
                    "still waiting",
                    "Still waiting" in result,
                )
                return result

            if watch:

                def bell():
                    log(
                        "advance",
                        game.world.clock.tick,
                        "standing by",
                        game.harness.agent.standing_by,
                    )
                    game.driver.tick(A_GLASS_S)

                timer = threading.Timer(75, bell)
                timer.start()
                try:
                    result = await call("stand_by", {"until": "a glass"})
                    log(
                        "turn opened",
                        result.startswith("Your turn is open:"),
                        "polls",
                        len(polls),
                        "progress",
                        reports,
                        "adapted",
                        bridge.adapted_from,
                    )
                finally:
                    timer.cancel()
                    timer.join()
                return

            async with anyio.create_task_group() as group:
                group.start_soon(call, "stand_by", {"until": "a glass"})
                with anyio.fail_after(10):
                    while not game.harness.agent.standing_by:
                        await anyio.sleep(0.01)
                group.start_soon(call, *requests[case])
                await anyio.sleep(0.5)
                log(
                    "sample",
                    "standing by",
                    game.harness.agent.standing_by,
                    "released",
                    game.harness.agent.released,
                )

        session(bridge, script)


if __name__ == "__main__":
    if not Path("tests/test_mcp_server.py").is_file():
        raise SystemExit("Run from the repository root.")
    sys.path[:0] = [str(Path.cwd()), str(Path.cwd() / "tests")]
    logging.disable(logging.CRITICAL)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "case",
        nargs="?",
        choices=["release", "withdraw", "token", "pause", "exits"],
        default="exits",
    )
    selected = parser.parse_args().case
    for item in ("release", "withdraw", "token") if selected == "exits" else (selected,):
        run_case(item)
