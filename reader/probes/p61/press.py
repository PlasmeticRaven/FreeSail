"""V58: by the page's own box and its `tick 60` button, the clock held: into the launch and back, a picture after each press. OUT"""
import sys; t=open(__file__.rsplit("/",1)[0]+"/switch.py").read()
t=t.replace("S.ship,S.snapshot).figures","S.ship,S.snapshot).figures").replace("() => { const S=FreeSailApp.state; const F","() => { const S=FreeSailApp.state; if(!S.ship) return {undrawn:document.getElementById('ship-name').textContent}; const F")
i=t.index("    d.tick(5); o("); j=t.index("pg.close(); b.close()")
exec(t[:i]+'''    d.tick(5); o("set plain sail"); d.tick(300); o("heave to"); d.tick(600)
    def say(x): pg.fill("input[placeholder*='an order']",x); pg.keyboard.press("Enter"); pg.wait_for_timeout(700)
    def tick(): pg.click("text=tick 60"); pg.wait_for_timeout(2500)
    say("go to the launch")
    for k in range(3): tick(); shot(f"p{k+1}-down")
    say("out oars"); say("give way"); tick(); say("come alongside")
    for k in range(6):
        tick(); shot(f"q{k+1}-back")
        if w.own is own: pg.wait_for_timeout(5000); shot("r-back-held-5s"); tick(); shot("s-next"); break
    '''+t[j:])
