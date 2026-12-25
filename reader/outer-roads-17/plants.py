# plants in a throwaway copy: python plants17.py NAME
import sys,re
n=sys.argv[1]
def sub(f,a,b,k=1): s=open(f).read(); assert s.count(a)==k,(n,s.count(a)); open(f,'w').write(s.replace(a,b))
B='data/charts/features/biscay-north.yaml'; ST='data/charts/features/strait.yaml'
def re_name(f):
    s=open(f).read(); i=s.index('mooring:'); j=s.index('name:',i); k=s.index('\n',j); open(f,'w').write(s[:j]+'name: the quay of nowhere'+s[k:])
def shift(f):
    s=open(f).read(); i=s.index('\nmooring:'); m=re.compile(r'lat_deg: ([0-9.]+)').search(s,i); open(f,'w').write(s[:m.start(1)]+str(float(m[1])+0.0025)+s[m.end(1):])
{'mark-of-a-mooring-250m':lambda: sub(B,'lon_deg: -1.1530','lon_deg: -1.1563'),
 'file-of-a-mooring-250m':lambda: shift('data/ports/lorient.yaml'),
 'mooring-name-unknown':lambda: sub('data/ports/la-rochelle.yaml','  feature: la-rochelle-harbour\n','') or re_name('data/ports/la-rochelle.yaml'),
 'mooring-wrong-feature':lambda: sub('data/ports/la-rochelle.yaml','feature: la-rochelle-harbour','feature: la-rochelle-harbur'),
 'road-no-mark':lambda: sub(ST,'id: gibraltar-bay-mouth','id: gibraltar-bay-moth') or sub(ST,'name: the mouth of the bay off Europa','name: the mouth off Europa'),
 'road-no-feature-line':lambda: sub('data/ports/tarifa.yaml','  feature: tarifa-offing\n','')or sub('data/ports/tarifa.yaml','off the Isle of Tarifa','the offing of the Isle'),
 'road-mark-250m':lambda: sub(ST,'lat_deg: 35.8\n','lat_deg: 35.8023\n'),
 'two-of-one-name':lambda: sub(ST,'name: the mouth of Tangier Bay','name: the mouth of the bay off Europa'),
 'anchorage-depth-removed':lambda: sub('data/ports/st-malo.yaml','  lon_deg: -2.04358\n  depth_fathoms: 6\n','  lon_deg: -2.04358\n')}[n]()
