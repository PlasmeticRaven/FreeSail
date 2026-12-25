import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
import statistics,os,time
import tests.test_picture_gl as T
n=int(sys.argv[2]); cap=int(sys.argv[3])
p=T.Painter(gl=True,wait_s=60.0); w=T._world(12); w.run(60); fleet(w,n,cap=cap,where="Cartagena"); w.run(121)
from freesail.world import crews; print("awake",len(crews.crewed(w)),"in sight",len(w.readings.value("strangers")["items"]),end=" ")
T._paint(p,w); ts=[];wall=[]
for f in ("90","135","270","90","135","270"):
    a=time.time(); _,r=T._paint(p,w,f); wall.append(time.time()-a); g=r["gl"]; ts.append(g["total_ms"])
print(os.path.basename(os.getcwd()),"n",n,"cap",cap,"drawn",g["ships"],"first3 median %.0f"%statistics.median(ts[:3]),"all",[round(x) for x in ts],"wall med %.2f s"%statistics.median(wall),flush=True); os._exit(0)
