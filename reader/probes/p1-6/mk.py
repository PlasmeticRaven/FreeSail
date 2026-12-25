import sys,pathlib,json,time
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.core import replay as R
name,n,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]
sf=load_scenario(pathlib.Path(f"data/scenarios/{name}.yaml")); 
if len(sys.argv)>4:
    import re; p=pathlib.Path(out+".yaml"); p.write_text(re.sub(r"(?m)^start:.*$","start: "+sys.argv[4],pathlib.Path(f"data/scenarios/{name}.yaml").read_text(),count=1)); sf=load_scenario(p)
w=make_scenario_world(sf); begin(w,sf)
for i in range(n):
    w.tick()
    if i==300: print(w.submit("hoist french colours" if name!="lugger-roscoff" else "hoist the colours").text[:90])
json.dump(w.save(),open(out,"w"),default=str); R.write_checkpoint(w,out+".checkpoint")
json.dump([[e.tick,e.kind,e.severity.value,e.text] for e in w.log],open(out+".log","w"))
print(name,"made",w.clock.tick,len(w.log),w.log.digest()[:12],"beside",[x.name for x in pathlib.Path(out).parent.glob(pathlib.Path(out).name+"*")])
