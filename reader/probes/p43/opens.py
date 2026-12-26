"""V42: what a player's page opens in, by each settings file (none, one of before with parts off, the key off, on, odd), with WebGL2 and with none; the words;
and that the page works without it: an order given, the chart, the log. Also what the painter's default is with the box unticked. `opens.py OUT`"""
import os, sys, tempfile
from pathlib import Path
sys.path[:0] = ["tests", "."]
os.environ["FREESAIL_SETTINGS"] = str(Path(tempfile.mkdtemp()) / "none.yaml")
import test_harbour as T
from playwright.sync_api import sync_playwright
from freesail import settings as S
out = Path(sys.argv[1]); FILES = {"none": None, "of before, nothing said": "view: {}\n", "of before, two parts off": "view:\n  light: false\n  seaway: false\n", "the new view off": "view:\n  new_view: false\n", "the new view on": "view:\n  new_view: true\n", "odd": "view:\n  new_view: 'no'\n"}
NOGL = "(() => { const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (k, ...a) { return k === 'webgl2' ? null : g.call(this, k, ...a); }; })()"
SEE = """() => ({canvas: !document.getElementById('ship-gl').hidden, band: !document.getElementById('ship-caption').hidden, figures: document.querySelectorAll('#ship-view polygon, #ship-view path, #ship-view line').length, notice: document.getElementById('ship-notice').hidden ? '' : document.getElementById('ship-notice').textContent, deck: document.getElementById('btn-view-deck').hidden, hint: document.querySelector('#ship-panel .panel-head').textContent.replace(/\\s+/g,' ').trim().slice(0,260)})"""
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, executable_path=T.chromium_path())
    for name, text in FILES.items():
        tmp = Path(tempfile.mkdtemp()); port = T.Port(tmp)
        if text is None: port.settings_path.unlink()
        else: port.settings_path.write_text(text, encoding="utf-8")
        try: v = S.load_settings(port.settings_path)["view"]; print("==", name, "| read as", {k: x for k, x in v.items() if x is not True})
        except Exception as e: print("==", name, "| refused:", str(e)[:200])
        port.harbour.start({"scenario": "data/scenarios/smack-falmouth.yaml"}); live = T.Live(port)
        for gl in (True, False) if name in ("none", "the new view off") else (True,):
            pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            if not gl: pg.add_init_script(NOGL)
            pg.goto(live.url + "/"); pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.snapshot", timeout=60000); pg.wait_for_timeout(1500)
            print("   WebGL" if gl else "   no WebGL", pg.evaluate(SEE), errs, flush=True)
            if name in ("none", "the new view off"): pg.screenshot(path=str(out / f"{name.replace(' ', '-')}-{'gl' if gl else 'nogl'}.png"))
            if not gl:
                pg.fill("#command", "set plain sail"); pg.press("#command", "Enter"); pg.wait_for_timeout(1500); pg.keyboard.press("Tab")
                pg.evaluate("document.activeElement.blur()"); f = pg.evaluate("FreeSailApp.state.facingOverride"); pg.keyboard.press("]"); pg.wait_for_timeout(400)
                print("      works: order said", "plain sail" in pg.inner_text("body").lower(), "| turned", f, pg.evaluate("FreeSailApp.state.facingOverride"), "| chart", pg.evaluate("document.getElementById('map').width > 0"), errs)
            pg.close()
        live.close()
    b.close()
from freesail.ui.server import server_parser
print("the models' picture by default:", server_parser().parse_args([]).picture, "whatever the box says")
