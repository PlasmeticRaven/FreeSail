# the page's WebGL lost at each moment, before the first drawing among them, once, twice and always; and once with no context to be had again: what is handed, for the orbit, the deck and the thing in sight.  lose.py
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from freesail.ui.painter import Painter,Chromium,ORBIT
JS="""() => { const G=WebGL2RenderingContext.prototype, gone=new WeakSet(); let plan=null,seen={},times=0; window.__n={paints:0,contexts:0};
 const hit=(what,gl)=>{ if(!plan||plan[0]!==what||times>=plan[2]||gone.has(gl)) return; seen[what]=(seen[what]||0)+1; if(seen[what]!==plan[1]) return; seen={}; times++; gone.add(gl); gl.getExtension('WEBGL_lose_context').loseContext(); };
 const wrap=(n,what)=>{const was=G[n]; G[n]=function(...a){hit(what,this); return was.apply(this,a);};};
 wrap('compileShader','compile'); ['drawArrays','drawArraysInstanced','drawElements'].forEach(n=>wrap(n,'draw')); wrap('readPixels','read'); wrap('finish','finish');
 const lost=G.isContextLost; G.isContextLost=function(){return gone.has(this)&&!plan[4]?false:lost.call(this);};
 const get=HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext=function(k,...a){ if(k==='webgl2'){window.__n.contexts++; if(plan&&plan[3]&&times) return null;} return get.call(this,k,...a);};
 const gp=window.FreeSailPainter.paint; window.FreeSailPainter.paint=(r)=>{plan=r.lose; seen={}; times=0; window.__n={paints:1,contexts:0}; return gp(r).then(x=>{x.record.n=window.__n; return x;});}; }"""
class L(Chromium):
    lose=None
    def draw(self,r,w): return super().draw(r|{"lose":self.lose},w)
    def _serve(self,page): page.evaluate(JS); super()._serve(page)
w=world(pos=(37.0,-0.5)); put(w,"merchant brig","britain",at(w,90+40,1300),"patrolling off Cartagena within 5 miles",name="Brig"); w.run(61); c=L(); p=Painter(canvas=c,gl=True,wait_s=60.0,orbit=ORBIT)
from PIL import Image
n=0
for aim,face in (({},"220"),({"deck":True},""),({"focused_on":"the brig"},"")):
    print("==",aim or "orbit")
    for lose in (None,("compile",1,1,0,0),("compile",1,1,0,1),("compile",9,9,0,0),("draw",1,1,0,0),("draw",4,1,0,0),("draw",4,1,1,0),("draw",4,2,0,0),("draw",4,9,0,0),("read",1,1,0,0),("read",1,1,1,0),("finish",1,1,0,0)):
        c.lose=lose; t=time.time(); m=p.paint_for(w,seat(w),SHIP,face,"now","",aim or None)
        if isinstance(m,str): print(lose,"NO PICTURE:",m[:90],"|",c.last_error[:70]); continue
        a=np.asarray(Image.open(io.BytesIO(m.data)).convert("RGB"),dtype=float); r=p.record(m.id); g=r["gl"]; n+=1; open("%s/lose_%02d.png"%(sys.argv[1],n),"wb").write(m.data)
        print(lose,"png %02d"%n,"gl",{k:g.get(k) for k in ("drawn","why","lost")},"in_frame",(g.get("in_frame") or {}).get("shown"),"spread %.1f"%a[32:].mean(2).std(),"from_deck",m.from_deck,"about",m.about[:60],"caption",str(r.get("caption"))[:60],r.get("n"),"%.1f s"%(time.time()-t),flush=True)
