# plants in a throwaway copy: python plants15.py NAME BASE_TREE
import sys,shutil,re
n,base=sys.argv[1:3]; T='data/charts/tiles/3/'; PO='data/ports/dartmouth.yaml'; F='data/charts/features/channel-mid.yaml'; M='data/ports/st-malo.yaml'
def sub(f,a,b): s=open(f).read(); assert s.count(a)==1,(n,s.count(a)); open(f,'w').write(s.replace(a,b))
{'tracks-old':lambda: sub(PO,re.search(r'  to_sea: \[50 20.88.*\n',open(PO).read()).group(0),'  to_sea: [50 20.80 N 3 34.08 W, 50 20.44 N 3 33.84 W, 50 20.14 N 3 33.14 W, 50 20.07 N 3 32.94 W, 50 19.48 N 3 28.33 W]\n'),
 'torbay-fine':lambda: [shutil.copy(f'{base}/{T}{x}.npz',f'{T}{x}.npz') for x in('181344_-12608','181344_-12864','181600_-12608','181600_-12864')],
 'berry-only':lambda: [shutil.copy(f'{base}/{T}{x}.npz',f'{T}{x}.npz') for x in('181344_-12608',)],
 'mark-by-strand':lambda: sub(F,'lat_deg: 48.64532\n    lon_deg: -2.04358','lat_deg: 48.64560\n    lon_deg: -2.03702'),
 'mark-depth':lambda: sub(F,'    depth_fathoms: 6\n    bottom: "sand"\n    fix: "the anchorage of','    depth_fathoms: 4.5\n    bottom: "sand"\n    fix: "the anchorage of'),
 'mark-150m':lambda: sub(F,'lat_deg: 48.64532\n    lon_deg: -2.04358','lat_deg: 48.64532\n    lon_deg: -2.04150'),
}[n]()
