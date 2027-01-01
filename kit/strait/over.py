"""over.py FIT.json SHEET X0 Y0 X1 Y1 SCALE OUT [lev] [--chart REGION]: the land model's shore (red) laid on a piece of the sheet, and a grid in hundredths; --chart: the chart's datum line (blue)"""
import sys, math, os
import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit import Fit; import dempic
a = [x for x in sys.argv[1:] if not x.startswith('--')]; F = Fit(a[0], '--affine' in sys.argv); x0, y0, x1, y1 = map(int, a[2:6]); sc = float(a[6]); lev = float(a[8]) if len(a) > 8 else 0.5
OX, OY = (int(v) for v in __import__('os').environ.get('OFF', '0,0').split(','))
im = Image.open(a[1]).convert('RGB').crop((x0-OX, y0-OY, x1-OX, y1-OY)); im = im.resize((int(im.width*sc), int(im.height*sc)), Image.LANCZOS); d = ImageDraw.Draw(im)
def P(la, lo): x, y = F.px(la, lo); return ((x-x0)*sc, (y-y0)*sc)
c = [F.ll(x, y) for x in (x0, x1) for y in (y0, y1)]; s, n = min(q[0] for q in c), max(q[0] for q in c); w, e = min(q[1] for q in c), max(q[1] for q in c)
def draw(get, lev, col):
    st = 0.5/3600; la = np.arange(s, n, st); lo = np.arange(w, e, st); LA, LO = np.meshgrid(la, lo, indexing='ij'); z = get(LA, LO); m = z > lev
    for A, B, di, dj in ((m[:-1], m[1:], 1, 0), (m[:, :-1], m[:, 1:], 0, 1)):
        for i, j in zip(*np.nonzero(A != B)):
            p = P(la[i]+di*st/2, lo[j]+dj*st/2)
            if 0 <= p[0] < im.width and 0 <= p[1] < im.height: d.ellipse((p[0]-1, p[1]-1, p[0]+1, p[1]+1), fill=col)
draw(dempic.sample, lev, (230, 0, 0))
st = 0.01 if (n-s) > 0.02 else 0.005
for k in range(math.ceil(s/st), int(n/st)+1): p, q = P(k*st, w), P(k*st, e); d.line((*p, *q), fill=(0, 110, 200)); d.text((2, (p[1]+q[1])/2), f'{k*st:.3f}', fill=(0, 60, 200))
for k in range(math.ceil(w/st), int(e/st)+1): p, q = P(s, k*st), P(n, k*st); d.line((*p, *q), fill=(0, 110, 200)); d.text(((p[0]+q[0])/2+2, 2), f'{k*st:.3f}', fill=(0, 60, 200))
im.save(a[7]); print(im.size)
