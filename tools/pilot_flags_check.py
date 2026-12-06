"""V-g24's check for the WebGL pilot (package 90; on the pilot's branch alone, never merged):
her served flags drawn in the WebGL view under every combination of its switches.

The game is served with the ships in sight (`freesail.ui.pilot_ships`) in a thread of this
process on a free port, its consent records and saves in a folder of its own; the page is
opened in the pre-installed Chromium with every switch on; the clock is advanced `--ticks`
and held; and the page's own check is run (`FreeSailApp.flagsDrawn`, `client/app.js`): for
each combination of the switches the view is drawn as it stands and once more with each
served flag left out, and the canvas's pixels that differ are counted. A flag that shows in
the view of its camera alone and in no pixel under a combination is a fault. Prints each
flag's fewest pixels over the combinations and every fault; exits 1 on a fault.

    python tools/pilot_flags_check.py [--scenario FILE] [--ticks N] [--switches a,b,...]

With no scenario, the owner's pose of V-g24 (the frigate off Cartagena on the evening of
14 June 1805, the merchant brig to the northward, plain sail set), with a French brig-sloop a
cable and a half off as well, so that another ship's flags are cloth too. The check is the
browser's: this one draws with its software card; the page's `FreeSailApp.flagsDrawn()` runs
the same in any browser, from its console, with the clock held.
"""

from __future__ import annotations

import argparse
import json
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

SWITCHES = "light,scene,coast,orbit,flash,smoke,cloth,ships,aback,shadow"
QUERY = "view=webgl&orbit=1&light=1&shadow=1&aback=1&coast=1&ships=1&flash=1&smoke=1&cloth=1"

POSE = """\
# V-g24's pose for the pilot's flags check (tools/pilot_flags_check.py): the frigate off
# Cartagena, the merchant brig to the northward, a French brig-sloop a cable and a half off.
name: Off Cartagena (the pilot's flags check)
seed: 7
start: 1805-06-14T17:30
position: 37 31.8 N 0 59.1 W
region: mediterranean-west
nation: britain
ports: [cartagena]
ship:
  file: data/ships/frigate-36.yaml
  heading_deg: 90
  speed_kn: 4
wind:
  gustiness: 0.2
  variability: 0.2
weather:
  wind:
    - {at: 1805-06-14T00:00, from_deg: 0, knots: 8, air_mass: neutral}
  background:
    {hpa: 1018, gradient_hpa_per_100km: 0.4, high_toward_deg: 200}
  systems:
    - name: a summer high
      kind: high
      radius_km: 900
      track:
        - {at: 1805-06-13T12:00, x_km: 300, y_km: -500, hpa: 1024}
        - {at: 1805-06-15T12:00, x_km: 500, y_km: -600, hpa: 1022}
  sky: {sky: clear, weather: fine, visibility: the horizon}
  sea: true
ships:
  - {id: railleur, description: brig-sloop, name: Railleur, nation: france,
     position: 37 31.65 N 0 59.05 W, goal: "cruising off Cartagena within 5 miles",
     intent: "cruise for prizes off Cartagena within 5 miles", colours: shown}
  - {id: two-brothers, description: merchant brig, name: Two Brothers, nation: britain,
     position: 37 33.3 N 0 59.4 W, goal: "cruising off Cartagena within 5 miles",
     intent: "cruise off Cartagena within 5 miles", colours: shown}
orders:
  - set plain sail
"""


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class PilotGame:
    """The scenario served with the pilot's ships in sight, in a thread on a free port."""

    def __init__(self, scenario: Path, scratch: Path):
        import uvicorn

        from freesail.ui.pilot_ships import ships_routes
        from freesail.ui.server import Driver, create_app, prepare_game, server_parser

        records, saves = scratch / "consent", scratch / "saves"
        records.mkdir(parents=True, exist_ok=True)
        saves.mkdir(parents=True, exist_ok=True)
        self.port = _free_port()
        argv = ["--scenario", str(scenario), "--port", str(self.port)]
        argv += ["--consent-records", str(records), "--saves", str(saves)]
        args = server_parser().parse_args(argv)
        world = prepare_game(args, say=lambda _line: None)
        self.driver = Driver(world, compression=args.time)
        app = create_app(
            self.driver,
            game="FreeSail's browser game (the pilot's flags check)",
            consent_records=records,
            saves_dir=saves,
        )
        app.include_router(ships_routes(self.driver))
        self.url = f"http://127.0.0.1:{self.port}"
        config = uvicorn.Config(app, host="127.0.0.1", port=self.port, log_level="warning")
        self.server = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.server.run, daemon=True)
        self.thread.start()
        deadline = time.monotonic() + 60
        while not self.server.started:
            if time.monotonic() > deadline or not self.thread.is_alive():
                raise RuntimeError("the game's server did not start")
            time.sleep(0.05)

    def close(self) -> None:
        self.server.should_exit = True
        self.thread.join(timeout=15)


DRIVER = """([action, value]) => fetch("/api/driver", {method: "POST",
  headers: {"Content-Type": "application/json"},
  body: JSON.stringify({action: action, value: value})}).then((r) => r.status)"""

READY = """(tick) => {
  const A = window.FreeSailApp, s = A && A.state.snapshot, P = A && A.pilotShips;
  const c = document.getElementById("ship-gl");
  return !!(s && s.tick >= tick && c && c.__shipgl && P.data
    && P.data.ships.every((x) => P.graphs[x.id]) && A.glView.coastData);
}"""

CHECK = """(names) => {
  const r = FreeSailApp.flagsDrawn(names);
  if (!r) return null;
  const least = r.flags.map((_, i) => Math.min(...r.rows.map((x) => x.px[i])));
  return {flags: r.flags, combinations: r.combinations, alone: r.alone, least: least,
    faults: r.faults, ms: Math.round(r.ms), renderer: r.renderer,
    tick: FreeSailApp.state.snapshot.tick};
}"""


def run(scenario: Path, ticks: int, switches: list[str]) -> dict:
    import browser_probe as B

    with tempfile.TemporaryDirectory(prefix="pilot-flags-") as tmp:
        game = PilotGame(scenario, Path(tmp))
        pw, browser = B.launch_browser()
        try:
            page = browser.new_page(viewport={"width": 1400, "height": 900})
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"{game.url}/?{QUERY}")
            page.wait_for_function(
                "document.getElementById('status').textContent === 'connected'", timeout=60000
            )
            page.evaluate(DRIVER, ["hold", None])
            if ticks:
                page.evaluate(DRIVER, ["tick", ticks])
            page.wait_for_function(READY, arg=ticks, timeout=120000)
            page.wait_for_timeout(2000)
            result = page.evaluate(CHECK, switches)
            if result is None:
                raise RuntimeError("the page's WebGL view was not drawn")
            result["page_errors"] = errors
            return result
        finally:
            browser.close()
            pw.stop()
            game.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scenario", help="the scenario (else V-g24's pose)")
    ap.add_argument("--ticks", type=int, default=600, help="seconds sailed before the check")
    ap.add_argument("--switches", default=SWITCHES, help="the switches combined")
    args = ap.parse_args(argv)
    switches = [s for s in args.switches.split(",") if s]
    with tempfile.TemporaryDirectory(prefix="pilot-pose-") as pose:
        scenario = Path(args.scenario) if args.scenario else Path(pose) / "pose.yaml"
        if not args.scenario:
            scenario.write_text(POSE, "utf-8")
        r = run(scenario, args.ticks, switches)
    print(f"{r['combinations']} combinations of {', '.join(switches)}, at tick {r['tick']}")
    print(f"drawn by {r['renderer']} in {r['ms'] / 1000:.0f} s")
    for name, least in zip(r["flags"], r["least"], strict=True):
        print(f"  {name}: {least} pixels at the fewest")
    print("each camera alone: " + json.dumps(r["alone"]))
    for f in r["faults"]:
        print(f"FAULT: {f['flag']} not drawn with {', '.join(f['on']) or 'no switch'}")
    if r["page_errors"]:
        print("page errors: " + " | ".join(r["page_errors"][:3]))
    return 1 if r["faults"] or r["page_errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
