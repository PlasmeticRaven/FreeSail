import sys,hashlib,pickle,os
sys.path[:0]=["tests","."]
import test_picture_gl as Q
from tests.test_seaway_aboard import _pose
f=sys.argv[1]; p=Q.Painter(gl=True,wait_s=60.0,orbit=Q.ORBIT)
if not os.path.exists(f):
    real=p.canvas.draw; got=[]
    p.canvas.draw=lambda r,w:(got.append(pickle.dumps(r)),real(r,w))[1]
    w=_pose()
    for i in range(3): Q._paint(p,w); w.run(7)
    pickle.dump(got,open(f,"wb")); p.canvas.draw=real
for r in pickle.load(open(f,"rb")):
    m=p.canvas.draw(pickle.loads(r),60.0); print(hashlib.sha256(m["png"].encode()).hexdigest()[:20],m["record"]["gl"].get("heel"))
p.close()
