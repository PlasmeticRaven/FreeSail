# the builder's table counted from the tree: indexes, counts, fingerprint, blockade, names, bottoms, what lies about each new mark
import sys,os,json,hashlib,yaml,importlib.util,subprocess; sys.path.insert(0,os.getcwd())
from pathlib import Path; from collections import Counter
C=Path('data/charts'); sp=importlib.util.spec_from_file_location('bt','tools/build_charts.py'); bt=importlib.util.module_from_spec(sp); sys.modules['bt']=bt; sp.loader.exec_module(bt)
L=getattr(yaml,'CSafeLoader',yaml.SafeLoader); y=lambda p:yaml.load(open(p,encoding='utf-8'),L)
m=y(C/'manifest.yaml'); bad=[];mid={}
for r,e in m['regions'].items():
    if not e.get('features'): print('no features file:',r); continue
    F=y(C/e['features'])['features']; I=json.load(open(C/e['index']))
    own={}
    for f in F: own.setdefault(bt.index_cell(float(f['lat_deg']),float(f['lon_deg'])),[]).append(f['id'])
    if I['cells']!=own or list(I['cells'])!=sorted(own) or e['feature_count']!=len(F) or e['features_by_kind']!=dict(Counter(f['kind'] for f in F)): bad.append(r)
    if json.dumps(I)and r in('channel-west','strait'): print(r,len(F))
    for f in F: mid[f['id']]=(r,f)
print('regions',sum(bool(e.get('features')) for e in m['regions'].values()),'of which wrong:',bad)
disk={p.name for p in (C/'features').glob('*.yaml')}; used={Path(e['features']).name for e in m['regions'].values() if e.get('features')}; print('features files on disk no region names:',disk-used)
h=hashlib.sha256(Path('tools/build_charts.py').read_bytes())
for p in sorted((C/'features').glob('*.yaml'))+sorted((C/'overrides').glob('*/*.yaml'))+sorted((C/'ground').glob('*.yaml'))+[bt.TIDES_CONSTITUENTS]: h.update(Path(p).read_bytes())
for s in bt.SOURCES:
    for f in m['sources'][s].get('fetched') or []: h.update(str(f['sha256']).encode())
print('fingerprint',h.hexdigest()[:16],'manifest',m['build_hash'])
old=set()
for p in (C/'features').glob('*.yaml'):
    try: old|={f['id'] for f in yaml.load(subprocess.check_output(['git','show','9fad0fe9:'+str(p)]),L)['features']}
    except subprocess.CalledProcessError: print('new file',p)
new=[i for i in mid if i not in old]; print('new marks',len(new)); 
from freesail.world.chart import load_chart
from freesail.world.ports import load_port,port_files
c=load_chart('atlantic-east')
for i in new:
    r,f=mid[i]; g=c.feature(i); print('  ',i,r,f['kind'],'bottom:',f.get('bottom'),'| found by place',any(x.id==i for x in c.nearby(g.position,100)) ,'| names',1+len(f.get('aka') or f.get('names') or []))
b=0;w=[]
for k,p in port_files().items():
    P=load_port(p,c);o=P.outer_road; ok=o is not None and ((c.feature(o.feature_id) if o.feature_id else None) or c.find_feature(o.name)); b+=bool(ok); 
    if not ok: w.append(k)
print('outer roads marked',b,'not:',w)
