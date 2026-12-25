import sys,time,math,pathlib,tempfile,json; sys.path[:0]=[".","tests"]
from tests.test_ship_gl import *
from tests.test_ship_gl import chromium,held_game,open_page
from tests.test_ship_gl_frame import DECK_WATCH,DECK
O="/tmp/probes/p15/"
bg=chromium(); br=next(bg); gg=held_game(pathlib.Path(tempfile.mkdtemp())); gm=next(gg)
pg=open_page(br,gm,"?view=webgl"); pg.evaluate(DECK_WATCH)
T="""(n)=>{const A=window.FreeSailApp,t=[];const gl=document.getElementById('ship-gl').getContext('webgl2');for(let i=0;i<n;i++){const a=performance.now();A.drawShip();const p=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,p);t.push(performance.now()-a);}t.sort((a,b)=>a-b);return t[n>>1].toFixed(1)}"""
def st(n):
    d=pg.evaluate(DECK); print(n,{k:d[k] for k in("deck","button","tube","band")},"errors",pg.errors,flush=True); return d
print("orbit frame ms",pg.evaluate(T,15)); st("orbit"); pg.screenshot(path=O+"pg0.png")
pg.click("#btn-view-deck"); st("deck"); print("deck frame ms",pg.evaluate(T,15)); pg.screenshot(path=O+"pg1.png")
b=pg.locator("#ship-gl").bounding_box(); cx,cy=b["x"]+b["width"]/2,b["y"]+b["height"]/2
def drag(dx,dy):
    pg.mouse.move(cx,cy); pg.mouse.down(); pg.mouse.move(cx+dx,cy+dy,steps=3); pg.mouse.up()
for i in range(8): drag(0,b["height"]/2-5)
st("straight up"); pg.mouse.wheel(0,-120); pg.wait_for_timeout(100); pg.mouse.wheel(0,-120); pg.wait_for_timeout(200); st("up, 20x"); print("20x frame ms",pg.evaluate(T,15)); pg.screenshot(path=O+"pg2.png")
pg.keyboard.press("\\"); st("backslash"); 
pg.mouse.move(cx,cy); pg.mouse.wheel(0,-120); pg.wait_for_timeout(100); pg.mouse.wheel(0,-120); pg.wait_for_timeout(150); pg.keyboard.press("]"); st("20x and a point"); pg.screenshot(path=O+"pg3.png")
pg.mouse.dblclick(cx,cy); st("double click")
pg.click("#btn-view-deck"); st("left"); print("orbit again",pg.evaluate("window.__orbit"))
pg.click("#btn-view-eye"); st("fixed"); pg.click("#btn-view-deck"); st("deck from fixed"); pg.click("#btn-view-deck"); st("left to fixed"); print("eye button",pg.inner_text("#btn-view-eye"),"orbit",pg.evaluate("window.__orbit"))
# the context lost while on deck
pg.click("#btn-view-deck"); pg.evaluate("()=>{const g=document.getElementById('ship-gl').getContext('webgl2').getExtension('WEBGL_lose_context');window.__x=g;g.loseContext()}"); pg.wait_for_timeout(600); print("lost: canvas hidden",pg.is_hidden("#ship-gl"),"tube hidden",pg.is_hidden("#ship-glass"),"deck button hidden",pg.is_hidden("#btn-view-deck"),"notice",pg.inner_text("#ship-notice")[:120],"svg parts",pg.evaluate("document.querySelectorAll('#ship-view g.rig > *').length")); pg.keyboard.press("]"); pg.evaluate("window.FreeSailApp.drawShip()"); pg.screenshot(path=O+"pg4.png")
pg.evaluate("window.__x.restoreContext()"); pg.wait_for_timeout(1200); st("restored")
print("errors",pg.errors); pg.close()
p2=open_page(br,gm,"?view=webgl&deck=1"); p2.evaluate(DECK_WATCH); print("deck=1",p2.evaluate(DECK)["button"]); p2.close()
p3=open_page(br,gm,""); print("today's view: deck button hidden",p3.is_hidden("#btn-view-deck"),"canvas hidden",p3.is_hidden("#ship-gl")); p3.screenshot(path=O+"pg5.png"); f=p3.evaluate("window.FreeSailApp.state.facingOverride"); p3.keyboard.press("]"); print("facing",f,p3.evaluate("window.FreeSailApp.state.facingOverride"),p3.errors); p3.close()
