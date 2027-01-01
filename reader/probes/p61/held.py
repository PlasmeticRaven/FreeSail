"""V58: by the page's own box and its `tick 60` button, the clock held: into the launch and back, the order typed and no tick given yet. OUT"""
import sys; t=open(__file__.rsplit("/",1)[0]+"/switch.py").read()
t=t.replace("S.ship,S.snapshot).figures","S.ship,S.snapshot).figures").replace("() => { const S=FreeSailApp.state; const F","() => { const S=FreeSailApp.state; if(!S.ship) return {undrawn:document.getElementById('ship-name').textContent}; const F")
i=t.index("    d.tick(5); o("); j=t.index("pg.close(); b.close()")
exec(t[:i]+'''    d.tick(5); o("set plain sail"); d.tick(300); o("heave to"); d.tick(600)
    def say(x): pg.fill("input[placeholder*='an order']",x); pg.keyboard.press("Enter"); pg.wait_for_timeout(700)
    def tick(): pg.click("text=tick 60"); pg.wait_for_timeout(2500)
    say("go to the launch"); shot("p0-held-3s"); pg.wait_for_timeout(5000); shot("p0-held-10s"); tick(); shot("p1-tick60"); say("hoist in the boat"); shot("q0"); say("come alongside"); shot("q1-said"); pg.wait_for_timeout(4000); shot("q2-held")
    '''+t[j:])
