"""rd.py NAME FIT.json SHEET REGION-ROOT OUT.png [S N W E]: a harbour's reading (rd_NAME.py) put on the ground, drawn over the sheet's own fit, each sounding beside the chart's water today; writes rd_NAME.json"""
import sys, os, json, math, importlib, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit import Fit
name, fitf = sys.argv[1:3]; R = importlib.import_module('rd_'+name); F = Fit(fitf, '--affine' in sys.argv)
FS = {}
def at(o, x, y):
    if o == 'll': return (x, y)
    if o == 'px': return F.ll(x, y)
    g = F if len(o) < 4 else FS.setdefault(o[3], Fit(o[3])); return g.ll(o[0]+x/o[2], o[1]+y/o[2])
def place(blocks):
    out = []
    for o, pts in blocks:
        for p in pts: out.append(at(o, *p[:2]))
    return out
unit = getattr(R, 'UNIT', 1.8288)
snd = [(*at(o, p[0], p[1]), p[2]) for o, pts in R.SND for p in pts]
shore = place(R.SHORE); sea = place(R.SEA); ring = shore+sea; land = [ring[0]] and place(R.LAND)
def inside(la, lo, poly):
    c = False; n = len(poly)
    for i in range(n):
        (a1, b1), (a2, b2) = poly[i], poly[(i+1) % n]
        if (a1 > la) != (a2 > la) and lo < (b2-b1)*(la-a1)/(a2-a1)+b1: c = not c
    return c
def clip(p, lon):
    out = []
    for (a1, b1), (a2, b2) in zip(p, p[1:]+p[:1]):
        if b1 <= lon: out.append((a1, b1))
        if (b1 <= lon) != (b2 <= lon): t = (lon-b1)/(b2-b1); out.append((a1+t*(a2-a1), lon))
    return out
frame = shore + land
if hasattr(R, 'EAST'): ring, frame = clip(ring, R.EAST), clip(frame, R.EAST)
ins = [s for s in snd if inside(s[0], s[1], ring)]
print(len(snd), 'soundings read,', len(ins), 'inside the ring of', len(ring), 'points')
json.dump({'shore': [[round(a, 5), round(b, 5)] for a, b in ring], 'frame': [[round(a, 5), round(b, 5)] for a, b in frame], 'soundings': [[round(a, 5), round(b, 5), c] for a, b, c in ins], 'all': snd}, open(f'rd_{name}.json', 'w'))
