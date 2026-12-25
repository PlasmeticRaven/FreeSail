import sys, math
sys.path[:0] = ["/home/user/FreeSail", "/home/user/FreeSail/tools"]
import numpy as np, build_heights as bh, dem_reader
from pathlib import Path
from freesail.world.chart import load_chart
S = "/scratch/p147/"
mosaic = dem_reader.DemMosaic.read([f"{sys.argv[1]}/{n}.tif" for n in bh.PIECES["cartagena"]["tiles"]])
raise_m = 0.34
# Roldan's summit as one cell of 30" and of 15", by the mean and by the highest sample
lat, lon = 37.5878, -1.0406
for step in (30, 15, 3):
    r = math.floor(lat * 3600 / step) * step; c = math.floor(lon * 3600 / step) * step
    la, lo = np.meshgrid(np.arange(r, r + step + 1e-9, 1.0)[:step] + 0.5 if False else np.arange(r, r + step), np.arange(c, c + step), indexing="ij")
    v = mosaic.at(la.astype(float), lo.astype(float))
    print(f'{step}" cell at {r/3600:.4f},{c/3600:.4f}: mean {v.mean()+raise_m:.1f}  highest {v.max()+raise_m:.1f}')
# the layer's 3" cells against its 1" samples: Cartagena's five highest summits
ch = load_chart("mediterranean-west")
one = [x for x in ch.heights if x.key == "1s"][0]; two = [x for x in ch.heights if x.key == "2"][0]
box = bh.PIECES["cartagena"]["box"]
r0, r1 = int((box["south"]+90)*3600), int((box["north"]+90)*3600)+1; c0, c1 = int((box["west"]+180)*3600), int((box["east"]+180)*3600)+1
w = np.nan_to_num(one.window(r0, r1, c0, c1), nan=-1)
picked = []
order = np.argsort(-w, axis=None)
for k in order:
    i, j = divmod(int(k), w.shape[1])
    if any(math.hypot((i-a)*30.9, (j-b)*24.5) < 800 for a, b, _ in picked): continue
    picked.append((i, j, float(w[i, j])))
    if len(picked) == 5: break
for i, j, h in picked:
    la_s, lo_s = r0 + i, c0 + j   # global 1" rows: lat = row/3600 - 90
    gr = math.floor(la_s / 3.0); gc = math.floor(lo_s / 3.0)  # the 3" cell (offset .5: cell k spans 3k..3k+3)
    v2 = two.value(gr, gc)
    print(f"summit {la_s/3600-90:.5f} N {lo_s/3600-180:.5f}: 1\" {h:.1f}  level-2 cell {v2}  lower by {h-(v2 or 0):.1f}")
# what holding the highest at level 2 would cost: Murcia's five tiles, nine points mean vs highest
la = 37*3600 + (np.arange(1200) + 0.5) * 3.0; lo = -2*3600 + (np.arange(2400) + 0.5) * 3.0
mean = np.zeros((1200, 2400)); high = np.full((1200, 2400), -1e9)
for k in range(0, 1200, 100):
    LA, LO = np.meshgrid(la[k:k+100], lo, indexing="ij")
    vs = [mosaic.at(LA + i, LO + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    mean[k:k+100] = sum(vs) / 9.0; high[k:k+100] = np.max(vs, axis=0)
def rate(x):
    tot_b = tot_n = 0
    for a in range(0, 1024, 512):
        for b in range(0, 2048, 512):
            blk = x[a:a+512, b:b+512]
            dm = np.where(blk > 0.5, np.clip(np.rint(blk*10), 1, 65535), 0).astype(np.uint16)
            p = Path(S + "max-rate.npz"); bh.save_layer_tile(p, "2", dm, 0, 0)
            tot_b += p.stat().st_size; tot_n += int((dm > 0).sum())
    return tot_n, tot_b, tot_b / tot_n
print("level 2 by the mean:", rate(mean)); print("level 2 by the highest:", rate(high))
for step, k in ((15, 5), (30, 10)):
    m2 = mean.reshape(1200//k, k, 2400//k, k); h2 = high.reshape(1200//k, k, 2400//k, k)
    print(f'{step}" by the mean:', rate(m2.mean(axis=(1,3))[:512,:512] if False else m2.mean(axis=(1,3))), f'{step}" by the highest:', rate(h2.max(axis=(1,3))))
