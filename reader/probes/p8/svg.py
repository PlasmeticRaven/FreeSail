import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
import tests.test_picture_gl as T, hashlib
from freesail.ui.painter import Painter
p=Painter(gl=False,wait_s=60.0); w=T._world(12); w.run(60); fleet(w,6,cap=12,where="Cartagena"); w.run(121)
pic=p.paint_for(w,T._seat(w),T.SHIP,"90","now"); print(type(pic),(p.record(pic.id) or {}).get("gl"))
open(sys.argv[2],"wb").write(pic.data); import os; sys.stdout.flush(); os._exit(0)
