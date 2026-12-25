import sys,os,json; sys.path.insert(0,"/home/user/wt-roads"); os.chdir("/home/user/wt-roads")
from freesail.world.chart import load_chart; from freesail.world.geo import bearing_and_distance as bd; from freesail.core.world import Position
h=json.load(open("/tmp/claude-0/s/090418368502/scratchpad/p147/f359/hollow.json")); c=load_chart("atlantic-east")
h.sort(key=lambda x:(-x["level"],-x["pool_m2"])); keep=[]
for x in h:
    p=Position(x["lat"],x["lon"])
    if any(bd(p,Position(y["lat"],y["lon"]))[1]<600 for y in keep): continue
    if c.level_at(p)>x["level"]: x["shadow"]=True
    keep.append(x)
print(len(keep))
for x in keep:
    p=Position(x["lat"],x["lon"]); n=sorted((bd(p,f.position)[1],k,f.kind) for k,f in c.features.items())[:2]
    print(f"L{x['level']}{' under a finer tile' if x.get('shadow') else ''} {x['lat']:.4f} {x['lon']:.4f} body {x['whole_m2']/1e6:.2f} km2 pool {x['pool_m2']/1e6:.3f} deepest {x['deepest']} top {x['top']}; near "+", ".join(f"{k} ({kd}) {d:.0f} m" for d,k,kd in n))
