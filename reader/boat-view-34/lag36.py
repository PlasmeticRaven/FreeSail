# own36.py TREE : the owner's check in the page, a picture at each step
import sys,os,math,json,pathlib,tempfile,time
S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path[:0]=[os.getcwd(),os.getcwd()+'/tests']
from test_ship_gl import chromium,open_page
from test_pictures import LiveGame
from freesail.world.geo import bearing_and_distance
O=pathlib.Path(f'{S}/out36/{t}'); O.mkdir(parents=True,exist_ok=True)
game=LiveGame(pathlib.Path(tempfile.mkdtemp(dir=f'{S}/out36'))); W=game.world
STATE="""() => {const A=window.FreeSailApp,S=A.state,n=S.snapshot; const F=S.ship&&!S.ship.undrawn?window.Projection.buildSkeleton(S.ship,n).figures:[];
 const k=(f)=>f.length; return {name:S.ship&&S.ship.name, undrawn:S.ship&&S.ship.undrawn, title:document.getElementById('ship-name').textContent, caption:document.getElementById('ship-caption').textContent,
 gl:!document.getElementById('ship-gl').hidden, stand:n.stand, oars:n.oars, oarsDrawn:k(F.filter(f=>f.kind==='spar'&&f.cls==='oar')), sails:F.filter(f=>f.kind==='sail'&&f.state==='set').map(f=>f.id),
 drawnShips:A.shipsDrawn?A.shipsDrawn().length:null, ships:(n.ships||[]).map(s=>({name:s.name,at:s.at,range:s.range_m,lvl:s.made_out,oars:s.snap&&s.snap.oars})), where:document.getElementById('i-knowledge').textContent.slice(0,160)};}"""
def order(l,n):
    e=game.driver.submit(l); game.driver.tick(n); return e
n=0
def look(pg,tag,views=('orbit',)):
    global n; n+=1; time.sleep(2.5)
    st=pg.evaluate(STATE); own=W.own; ship=ship0
    b,d=bearing_and_distance(own.position,ship.position); rel=math.radians(b)-own.ship.dyn.heading
    print(f'-- {n} {tag}:',json.dumps({k:v for k,v in st.items() if k!='ships'})[:620]); print('   ships',json.dumps(st['ships'])[:400]); print('   truth: the ship lies',[round(d*math.cos(rel),1),round(d*math.sin(rel),1)],'range',round(d,1),'boat speed kn',round(own.ship.dyn.speed*1.944,2),flush=True)
    for v in views:
        if v=='deck': pg.click('#btn-view-deck')
        if v=='eye': pg.click('#btn-view-eye')
        time.sleep(1.5); pg.locator('#ship-gl').screenshot(path=str(O/f'{n:02d}-{tag}-{v}.png')) if st['gl'] else pg.screenshot(path=str(O/f'{n:02d}-{tag}.png'))
        if v=='deck': print('   caption from her deck view:',pg.evaluate("document.getElementById('ship-caption').textContent")); pg.click('#btn-view-deck')
import hashlib
def shots(pg,tag,secs):
    t0=time.time()
    for s_ in secs:
        while time.time()-t0<s_: time.sleep(.1)
        f=O/f'lag-{tag}-{s_:03d}.png'; pg.locator('#ship-gl').screenshot(path=str(f)); print(tag,s_,'s',round(time.time()-t0,1),hashlib.md5(f.read_bytes()).hexdigest()[:8],pg.evaluate("window.FreeSailApp.state.ship.name+' | '+document.getElementById('ship-caption').textContent.slice(0,40)"),flush=True)
for br in chromium():
    try:
        game.driver.hold(); order('heave to',240); ship0=W.own
        pg=open_page(br,game,'?view=webgl',width=1280,height=900); shots(pg,'aboard',(2,))
        order('go to the boat',60); shots(pg,'boat-held',(1,3,8,20,45))
        game.driver.tick(1); shots(pg,'boat-one-tick',(1,4,10))
        order('come alongside',400); print(W.own is ship0); shots(pg,'back-held',(1,3,8,20,45)); game.driver.tick(1); shots(pg,'back-one-tick',(1,4,10)); print(pg.errors)
    finally: game.close()
