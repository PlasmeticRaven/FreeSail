import sys; src=open("/tmp/probes/p15/page.py").read().split("T=\"\"\"")[0]; exec(src)
pg.click("#btn-view-deck"); b=pg.locator("#ship-gl").bounding_box(); cx,cy=b["x"]+b["width"]/2,b["y"]+b["height"]/2
for i in range(9): pg.mouse.move(cx,cy); pg.mouse.down(); pg.mouse.move(cx,cy-60,steps=3); pg.mouse.up()
print(pg.evaluate(DECK)["deck"]); pg.locator("#ship-panel").screenshot(path=O+sys.argv[1]+".png"); s=pg.evaluate("window.FreeSailApp.state.snapshot.seaway"); print(str(s)[:200]); import os; os._exit(0)
