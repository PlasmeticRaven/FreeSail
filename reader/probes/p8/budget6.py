import sys; sys.path.insert(0,sys.argv[1]); from fleet import *
import tests.test_picture_gl as T
real=T._world
def world(h,*a,**k):
    w=real(h,*a,**k); w.run(60); fleet(w,int(sys.argv[2]),cap=int(sys.argv[3]),where="Cartagena"); w.run(121); return w
T._world=world
p=T.Painter(gl=True,wait_s=60.0)
try: T.test_the_picture_is_drawn_within_its_budget(p); print(sys.argv[2:],"PASSES")
except AssertionError as e: print(sys.argv[2:],"FAILS",str(e)[:120])
import os; sys.stdout.flush(); os._exit(0)
