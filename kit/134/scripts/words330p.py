import re,glob,yaml
import freesail.world.chart as C
rx=re.compile(r"\b(oar|cables?|boat's length|ship's length|yards|stone's throw|close (to|along|by|under|past)|berth|within half|half a mile|quarter of a mile)\b",re.I)
names={}
for p in sorted(glob.glob("data/charts/features/*.yaml")):
    d=yaml.safe_load(open(p)) or {}
    for f in (d.get("features") or [] if isinstance(d,dict) else d):
        if isinstance(f,dict) and "lat_deg" in f:
            g=C.Feature.from_dict(f)
            if g.is_ground: names[re.sub(r'^the ','',g.name,flags=re.I)]=g
def walk(x,path=''):
    if isinstance(x,dict):
        for k,v in x.items(): yield from walk(v,path+'/'+str(k))
    elif isinstance(x,list):
        for i,v in enumerate(x): yield from walk(v,path+f'[{i}]')
    elif isinstance(x,str): yield path,x
for p in sorted(glob.glob("data/ports/*.yaml")):
    d=yaml.safe_load(open(p))
    if not isinstance(d,dict): continue
    for path,x in walk(d):
        for sent in re.split(r'(?<=[.;])\s+',' '.join(x.split())):
            if rx.search(sent):
                hit=[n for n in names if re.search(r'\b'+re.escape(n)+r'\b',sent)]
                if hit: print(p.split('/')[-1][:-5],path,hit,'|',sent[:300])
