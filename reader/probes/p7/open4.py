import faulthandler; faulthandler.dump_traceback_later(38,exit=True)
import sys,time,threading,tempfile,pathlib,os
sys.path[:0]=[".","tests"]
import own_page, test_ship_gl as T
which=sys.argv[1]; T.PAGE_OPEN_MS=int(sys.argv[2]) if len(sys.argv)>2 else 8000
_h=T._page_has
def _ph(pg):
    print("asking %.1f"%(time.time()-t),flush=True); r=_h(pg); print("asked %.1f"%(time.time()-t),r,flush=True); return r
T._page_has=_ph
def routes(pg):
    pass
gb=T.chromium(); b=next(gb); gg=T.held_game(pathlib.Path(tempfile.mkdtemp())); g=next(gg)
class B:
    def new_page(self,**k):
        pg=b.new_page(**k)
        never=lambda r: None
        if which=="settings": pg.route("**/api/harbour/view",never)
        if which=="coast": pg.route("**/api/coast*",never); pg.route("**/api/coast/**",never)
        if which=="graphs": pg.route("**/api/sail/**",never)
        if which=="allapi": pg.route("**/api/**",never)
        if which=="nohello": pg.route_web_socket("**/ws*",lambda ws: None)
        if which=="noview": pg.add_init_script("Object.defineProperty(HTMLCanvasElement.prototype,'hidden',{get(){return true},set(v){}})")
        if which=="throw": pg.add_init_script("addEventListener('DOMContentLoaded',()=>{ShipGL.render=()=>{throw new Error('planted')}})")
        if which=="spin": pg.add_init_script("addEventListener('DOMContentLoaded',()=>{ShipGL.render=()=>{for(;;);}})")
        for n in ("goto","wait_for_function","close"):
            f=getattr(pg,n)
            def w(*a,_f=f,_n=n,**k):
                print(_n,"begun %.1f"%(time.time()-t),flush=True)
                try: return _f(*a,**k)
                finally: print(_n,"ended %.1f"%(time.time()-t),flush=True)
            setattr(pg,n,w)
        return pg
if which=="lock":
    def hold():
        with g.driver.lock: time.sleep(float(sys.argv[3]))
    orig=g.driver.ship_drawn
    # the lock taken by another thread as the socket opens
    import freesail.ui.server as SV
    threading.Thread(target=hold,daemon=True).start(); time.sleep(.2)
t=time.time()
try:
    pg=T.open_page(B(),g,"?view=webgl"); print(which,"OPENED %.2f s"%(time.time()-t),"errors",pg.errors, "drawn canvas", pg.evaluate("()=>!document.getElementById('ship-gl').hidden"),flush=True)
except BaseException as e: print(which,"FAILED %.1f s: "%(time.time()-t),type(e).__name__,str(e)[:420],flush=True)
os._exit(0)
