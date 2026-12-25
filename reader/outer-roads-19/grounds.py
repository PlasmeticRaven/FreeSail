# every mark whose ground (or place, or kind) differs between two trees, by the features files; and every index entry
import sys,yaml,json; from pathlib import Path
L=getattr(yaml,'CSafeLoader',yaml.SafeLoader); K={'bottom','anchorage','road'}
def g(t):
    o={};x={}
    for p in sorted(Path(t,'data/charts/features').glob('*.yaml')):
        for f in yaml.load(p.read_text(encoding='utf-8'),L)['features']: o[p.stem+'/'+f['id']]=f
        for c,l in json.loads(p.with_suffix('').with_suffix('.index.json').read_text())['cells'].items():
            for i in l: x[p.stem+'/'+i]=c
    return o,x
(a,ax),(b,bx)=g(sys.argv[1]),g(sys.argv[2])
for i in sorted(set(a)|set(b)):
    p,q=a.get(i),b.get(i); w=lambda f,x:None if f is None else (f['kind'],f.get('bottom'),f['lat_deg'],f['lon_deg'],i in x)
    if w(p,ax)!=w(q,bx): print(i,w(p,ax),'->',w(q,bx), '<<< GROUND' if (p or {}).get('bottom')!=(q or {}).get('bottom') or ((q or {}).get('bottom') and w(p,ax)!=w(q,bx)) else '')
