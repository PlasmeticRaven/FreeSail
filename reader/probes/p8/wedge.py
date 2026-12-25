import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
import tests.test_picture_gl as T,time,os
w=T._world(12); w.run(60); fleet(w,14,cap=12,where="Cartagena"); w.run(121)
p=T.Painter(gl=True,wait_s=60.0); T._paint(p,w); T._paint(p,w)
p.wait_s=1.2
for i in range(3):
    a=time.time(); r=p.paint_for(w,T._seat(w),T.SHIP,"90","now"); print("%.1f s"%(time.time()-a),r if isinstance(r,str) else "came",flush=True); time.sleep(4)
os._exit(0)
