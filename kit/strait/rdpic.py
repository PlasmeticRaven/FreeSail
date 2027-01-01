"""rdpic.py NAME S N W E H OUT: today's chart coloured by depth, the reading's ring (red), frame (green) and soundings in metres; the model's shore (black). cwd = a tree"""
import sys, os, math, json
sys.path.insert(0, os.getcwd()); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw
import dempic, statistics as st
from freesail.world.chart import load_chart
from freesail.world.geo import Position
name = sys.argv[1]; s, n, w, e = map(float, sys.argv[2:6]); H = int(sys.argv[6]); k = math.cos(math.radians(s)); W = int(H*(e-w)*k/(n-s)); C = load_chart('strait'); d = json.load(open(f'{HERE}/rd_{name}.json')); U = float(os.environ.get('UNIT', 1.8288)); UP = float(os.environ.get('UP', .3))
im = np.zeros((H, W, 3), np.uint8); Z = np.full((H, W), np.nan); q = 2
for i in range(0, H, q):
    for j in range(0, W, q):
        z = C.elevation_at(Position(n-(i+1)*(n-s)/H, w+(j+1)*(e-w)/W)); im[i:i+q, j:j+q] = (255, 0, 255) if z is None else (200, 180, 130) if z >= 1.2 else (160, 160, 80) if z >= 0 else (225, 240, 250) if z > -3 else (190, 220, 245) if z > -6 else (150, 195, 235) if z > -10 else (110, 165, 220) if z > -20 else (70, 125, 195)
p = Image.fromarray(im); D = ImageDraw.Draw(p); X = lambda lo: (lo-w)/(e-w)*W; Y = lambda la: (n-la)/(n-s)*H
la, lo = np.meshgrid(n-(np.arange(0, H, 2)+1)*(n-s)/H, w+(np.arange(0, W, 2)+1)*(e-w)/W, indexing='ij'); m = dempic.sample(la, lo) > 0.5
for i, j in zip(*np.nonzero((m[:-1, :-1] != m[1:, :-1]) | (m[:-1, :-1] != m[:-1, 1:]))): D.point((2*j+1, 2*i+1), fill=(0, 0, 0))
for key, col in (('frame', (0, 140, 0)), ('shore', (220, 0, 0))): r = d[key]; D.line([(X(b), Y(a)) for a, b in r+r[:1]], fill=col, width=2)
wet = []
for a, b, f in d['all']:
    mm = f*U+UP; D.text((X(b)-6, Y(a)-5), f'{mm:.0f}' if mm >= 3 else f'{mm:.1f}', fill=(120, 0, 120)); t = C.depth_at(Position(a, b)); wet.append((mm, t))
ok = [(a, b) for a, b in wet if b is not None and b > 1]; dd = [a-b for a, b in ok]
print(len(wet), 'soundings;', len(wet)-len(ok), "on today's land or drying; elsewhere sheet less chart: median %.1f, quartiles %.1f to %.1f" % (st.median(dd), *[st.quantiles(dd, n=4)[i] for i in (0, 2)]))
p.save(sys.argv[7]); print(p.size)
