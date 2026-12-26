"""V33: the maker's page and the hints, in a browser, on a temporary folder. Prints; run from a tree's root."""
import sys, tempfile
from pathlib import Path
sys.path[:0] = ["tests", "."]
import test_harbour as T
from playwright.sync_api import sync_playwright
tmp = Path(tempfile.mkdtemp(prefix="v33m-")); port = T.Port(tmp); live = T.Live(port)
shots = Path(sys.argv[1])
port.place.mkdir(parents=True, exist_ok=True)
src = (T.SCENARIOS / "smack-falmouth.yaml").read_text(encoding="utf-8")
for n, l in (("always", "crewed: {stationed: always}"), ("bycap", "crewed: {cap: 4, stationed: by the cap}"), ("loud", "crewed: {cap: 4, stationed: Always}")):
    (port.place / f"{n}.yaml").write_text(src.rstrip("\n") + f"\n{l}\n", encoding="utf-8")
pw = sync_playwright().start(); b = pw.chromium.launch(headless=True, executable_path=T.chromium_path())
pg = b.new_page(viewport={"width": 1280, "height": 1000}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
READY = "window.freesailHarbour && window.freesailHarbour.ready"
try:
    pg.goto(live.url + "/harbour"); pg.wait_for_function(READY, timeout=60000)
    for tab in ("maker", "settings"):
        pg.click(f"nav.tabs button[data-tab={tab}]")
    pg.click("nav.tabs button[data-tab=maker]")
    sel = '#maker [data-field="crewed.stationed"]'
    for n in ("always", "bycap", "loud"):
        val = [o for o in pg.eval_on_selector_all("#m-pick option", "e=>e.map(x=>x.value)") if o.endswith(n + ".yaml")]
        pg.select_option("#m-pick", val[0]); pg.click("#btn-m-read")
        pg.wait_for_function(f"document.getElementById('m-source').textContent.indexOf('{n}') >= 0")
        pg.wait_for_timeout(500)
        print(n, "select:", repr(pg.eval_on_selector(sel, "e=>e.value")), "index", pg.eval_on_selector(sel, "e=>e.selectedIndex"), "|", pg.text_content("#maker fieldset[data-part=sea] [data-line=sea]"))
        pg.fill("#m-name", n + "-again"); T._save_in_the_maker(pg)
        out = port.place / f"{n}-again.yaml"
        print("   saved:", [l for l in out.read_text(encoding="utf-8").splitlines() if "crewed" in l or "stationed" in l] if out.exists() else pg.inner_text("#maker")[-400:], "same bytes", out.exists() and out.read_bytes() == (port.place / f"{n}.yaml").read_bytes())
    f = pg.locator("#maker fieldset[data-part=sea]")
    if not pg.locator(sel).is_visible(): pg.click("#maker fieldset[data-part=sea] > legend")
    pg.locator(sel).scroll_into_view_if_needed(); pg.hover(sel); pg.wait_for_timeout(900); pg.screenshot(path=str(shots / "maker.png"))
    pg.click("nav.tabs button[data-tab=settings]"); q = '#settings [data-set="game.crewed.stationed"]'
    pg.locator(q).scroll_into_view_if_needed(); pg.hover(q); pg.wait_for_timeout(900); pg.screenshot(path=str(shots / "settings.png"))
    # settings say always; the start's form put back to "as the scenario says"
    pg.select_option(q, "always"); pg.click("#btn-settings-save")
    pg.wait_for_function("document.getElementById('st-words').textContent.indexOf('Kept in') === 0")
    pg.reload(); pg.wait_for_function(READY, timeout=60000)
    st = "#s-crewed-stationed"; print("start form:", pg.input_value(st))
    pg.eval_on_selector(st, "e=>{let d=e.closest('details'); while(d){d.open=true; d=d.parentElement.closest('details')}}")
    if not pg.locator(st).is_visible(): print("start's select not seen yet")
    else:
        pg.locator(st).scroll_into_view_if_needed(); pg.hover(st); pg.wait_for_timeout(900); pg.screenshot(path=str(shots / "start.png"))
        pg.select_option(st, ""); print("   put to:", pg.eval_on_selector(st, "e=>e.selectedOptions[0].textContent"))
    print("errors", errs)
finally:
    b.close(); pw.stop(); live.close()
