# plants, in a throwaway copy of the stage: python3 pl14.py NAME BASE_TREE (run from the copy)
import sys,shutil,re
n,base=sys.argv[1:3]
def sub(f,a,b): s=open(f).read(); assert s.count(a)==1,(n,s.count(a)); open(f,'w').write(s.replace(a,b))
F='data/charts/features/channel-mid.yaml'; PO='data/ports/dartmouth.yaml'; ST='data/tides/streams.yaml'; T='data/charts/tiles/3/'
def back(*x): [shutil.copy(f'{base}/{i}',i) for i in x]
{'stream-upper':lambda: sub(ST,'[50.390, -3.542], [50.390, -3.62]','[50.346, -3.542], [50.346, -3.62]'),
 'black-120m':lambda: sub(F,'lat_deg: 50.3341\n    lon_deg: -3.5620','lat_deg: 50.3341\n    lon_deg: -3.5603'),
 'home-old':lambda: sub(F,'lat_deg: 50.3275\n    lon_deg: -3.5642','lat_deg: 50.33293\n    lon_deg: -3.56062'),
 'river-fine-upper':lambda: back(T+'181344_-13120.npz'),
 'river-fine-lower':lambda: back(T+'181088_-12864.npz',T+'181088_-13120.npz'),
 'torbay-fine':lambda: back(T+'181344_-12608.npz',T+'181344_-12864.npz',T+'181600_-12608.npz',T+'181600_-12864.npz'),
 'coarse':lambda: back('data/charts/tiles/2/179808_-13632.npz','data/charts/tiles/2/181344_-13632.npz'),
 'road-old':lambda: sub(PO,'lat_deg: 50.3503\n  lon_deg: -3.5744','lat_deg: 50.3490\n  lon_deg: -3.5712'),
 'tracks-old':lambda: sub(PO,re.search(r'  to_sea: \[50 20.88.*\n',open(PO).read()).group(0),'  to_sea: [50 20.80 N 3 34.08 W, 50 20.44 N 3 33.84 W, 50 20.14 N 3 33.14 W, 50 20.07 N 3 32.94 W, 50 19.48 N 3 28.33 W]\n'),
 'mooring-old':lambda: sub(PO,'lat_deg: 50.3528','lat_deg: 50.3485'),
}[n]()
