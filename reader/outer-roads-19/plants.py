import sys,json
from pathlib import Path
n=sys.argv[1]; C=Path('data/charts'); F=C/'features'
def I(r,fn): p=F/f'{r}.index.json'; raw=p.read_text(); d=json.loads(raw); fn(d['cells']); p.write_text(json.dumps(d,indent=1 if raw[1]=='\n' else None))
def sub(f,a,b): s=open(f).read(); assert s.count(a)==1,(n,s.count(a)); open(f,'w').write(s.replace(a,b))
def drop(c):
    for k,l in list(c.items()):
        if 'tangier-bay-mouth' in l: l.remove('tangier-bay-mouth'); 
def man(a,b):
    s=(C/'manifest.yaml').read_text(); j=s.index('\n  strait:'); t=s[j:]; assert a in t; (C/'manifest.yaml').write_text(s[:j]+t.replace(a,b,1))
def ceuta():
    p=F/'strait.yaml'; s=p.read_text(); j=s.index('  - id: tangier-bay-mouth'); p.write_text(s[:j]+'  - id: ceuta-off-the-almina\n    kind: road\n    name: off the Almina\n    lat_deg: 35.91\n    lon_deg: -5.305\n    height_m: 0\n    source: "x"\n    says: "x"\n\n'+s[j:])
def moved():
    p=F/'strait.yaml'; s=p.read_text(); j=s.index('  - id: tangier-bay-mouth'); i=s.index('lat_deg: ',j)+9; k=s.index('\n',i); p.write_text(s[:i]+str(float(s[i:k].split()[0])+0.3)+s[k:])
{'mark-left-out-of-index':lambda:I('strait',drop),'mark-moved-index-not':moved,'mark-added-no-build':ceuta,'count-behind':lambda:man('feature_count: 101','feature_count: 100'),'kind-count-behind':lambda:man('road: 1\n','road: 2\n')}[n]()
