"""wall.py SCENE: processor time of each hundred of the 3,000 ticks the truth times; the garbage collector's share; the objects alive; and the log's digest"""
import sys, time, os, json, gc
sys.path.insert(0, os.path.dirname(__file__)); import scene
w = scene.build(sys.argv[1]); out = []; g = [[0, 0.0], [0, 0.0], [0, 0.0]]; t0 = [0.0]
def cb(phase, info):
    if phase == 'start': t0[0] = time.process_time()
    else:
        a = g[info['generation']]; a[0] += 1; a[1] += time.process_time() - t0[0]
if len(sys.argv) > 2:
    import patches; getattr(patches, sys.argv[2])(w)
gc.callbacks.append(cb)
for _ in range(30):
    t = time.process_time(); w.run(100); out.append(round(time.process_time() - t, 5))
gc.callbacks.clear()
try: d = w.log.digest()[:12]
except Exception as e: d = type(e).__name__
print(json.dumps({'scene': sys.argv[1], 't': out, 'gc': [[n, round(s, 4)] for n, s in g], 'alive': len(gc.get_objects()), 'log': d}))
