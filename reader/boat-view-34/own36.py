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
for br in chromium():
    try:
        game.driver.hold(); order('heave to',240); ship0=W.own
        pg=open_page(br,game,'?view=webgl',width=1280,height=900)
        look(pg,'aboard',('orbit','deck'))
        order('go to the boat',60); look(pg,'in-the-boat',('orbit','deck'))
        order('out oars',20); order('give way',30); look(pg,'pulling',('orbit','deck'))
        order('step the mast',90); print('lug:',order('set the lug',240).text[:200]); look(pg,'lug-set',('orbit','deck'))
        b=math.degrees(ship0.ship.dyn.heading); print(order('steer south',1).text[:200]); game.driver.tick(1800); look(pg,'a-mile',('orbit','deck'))
        print(game.driver.submit('pull for the ship').text[:200]); 
        for _ in range(20):
            game.driver.tick(300)
            if W.own is ship0: break
            e=game.driver.submit('come alongside'); 
        print(e.text[:200] if W.own is not ship0 else 'aboard at',W.clock.tick); look(pg,'back',('orbit','deck'))
        print('errors',pg.errors)
    finally: game.close()
