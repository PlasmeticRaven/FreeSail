"""ir.py SCENE TICKS [PATCH]: settle, then count the processor's instructions over TICKS ticks (under valgrind's callgrind, off till then)"""
import sys, os, ctypes, gc
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import scene
cg = ctypes.CDLL(D + '/cg.so'); w = scene.build(sys.argv[1])
if len(sys.argv) > 3:
    import patches; getattr(patches, sys.argv[3])(w)
gc.collect(); gc.disable()
w.run(5); cg.cg_on(); w.run(int(sys.argv[2])); cg.cg_off(); cg.cg_dump()
try: print(w.log.digest()[:12], flush=True)
except Exception as e: print(type(e).__name__)
