import sys,time,tempfile,pathlib,os,json
sys.path[:0]=[".","tests"]
import test_ship_gl as T
g=next(T.held_game(pathlib.Path(tempfile.mkdtemp())))
d=g.driver
for i in range(3):
    a=time.perf_counter(); s=d.ship_drawn(); b=time.perf_counter(); q=d.snapshot(); c=time.perf_counter(); l=d.shown_log(500); e=time.perf_counter()
    print("ship_drawn %.1f ms snapshot %.1f ms log %.1f ms hello %d kB"%((b-a)*1e3,(c-b)*1e3,(e-c)*1e3,len(json.dumps([s,q,l]))//1024),flush=True)
os._exit(0)
